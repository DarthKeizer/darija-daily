import json
import os
import pathlib
import sys
import tempfile
import unittest

from fastapi.testclient import TestClient


ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))


class ServerSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        os.environ["DATA_DIR"] = cls.tmp.name
        import server

        cls.server = server
        cls.client = TestClient(server.app)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        for path in (self.server.USERS_F, self.server.SESS_F, self.server.PROG):
            if path.is_dir():
                for item in path.iterdir():
                    item.unlink()
            elif path.exists():
                path.unlink()
        self.server.PROG.mkdir(parents=True, exist_ok=True)
        self.server.USERS_F.write_text("{}", encoding="utf-8")
        self.server.LOGIN_FAILURES.clear()

    # ---- hulpjes ----
    PW = "een-lang-wachtwoord"

    def make_users(self, **spec):
        """make_users(halil=True, thomas=False): naam -> beheerder ja/nee."""
        us = {n: {"pw": self.server.hash_pw(self.PW), "admin": a} for n, a in spec.items()}
        self.server.USERS_F.write_text(json.dumps(us), encoding="utf-8")

    def login(self, name, pw=None):
        c = TestClient(self.server.app)
        r = c.post("/api/login", json={"name": name, "password": pw or self.PW})
        self.assertEqual(r.status_code, 200, r.text)
        return c

    def sessions_of(self, name):
        return [v for v in self.server.load_sessions().values() if v.get("user") == name]

    def test_corrupt_sessions_is_treated_as_empty(self):
        self.server.SESS_F.write_text("[]", encoding="utf-8")
        self.assertEqual(self.server.load_sessions(), {})

    def test_progress_rejects_non_object_json(self):
        response = self.client.put("/api/progress/halil", content='["not", "an", "object"]')
        self.assertEqual(response.status_code, 400)
        self.assertFalse((self.server.PROG / "halil.json").exists())

    def test_progress_accepts_object_json(self):
        body = {"xp": 10, "done": {}, "srs": {}, "days": [], "mine": []}
        response = self.client.put("/api/progress/halil", json=body)
        self.assertEqual(response.status_code, 200)
        saved = json.loads((self.server.PROG / "halil.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, body)

    def test_login_is_limited_after_five_failures(self):
        self.server.LOGIN_FAILURES.clear()
        for _ in range(5):
            response = self.client.post(
                "/api/login",
                json={"name": "onbekend", "password": "fout"},
            )
            self.assertIn(response.status_code, (401, 429))
        response = self.client.post(
            "/api/login",
            json={"name": "onbekend", "password": "fout"},
        )
        self.assertEqual(response.status_code, 429)


    # ---- accounts verwijderen (review 2026-12-14, bevinding 1 en 2) ----
    def test_delete_user_revokes_sessions(self):
        self.make_users(halil=True, thomas=False)
        thomas = self.login("thomas")
        admin = self.login("halil")
        self.assertEqual(len(self.sessions_of("thomas")), 1)
        self.assertEqual(admin.delete("/api/users/thomas").status_code, 200)
        self.assertEqual(self.sessions_of("thomas"), [])
        self.assertEqual(len(self.sessions_of("halil")), 1)
        self.assertEqual(thomas.get("/api/progress/thomas").status_code, 401)

    def test_recreated_name_does_not_revive_old_session(self):
        self.make_users(halil=True, thomas=False)
        thomas = self.login("thomas")
        admin = self.login("halil")
        admin.delete("/api/users/thomas")
        r = admin.post("/api/users", json={"name": "thomas", "password": "nieuw-en-lang-genoeg"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(thomas.get("/api/me").status_code, 401)
        self.assertEqual(thomas.get("/api/progress/thomas").status_code, 401)

    def test_last_account_and_last_admin_are_protected(self):
        blocked = self.server.delete_blocked
        self.assertTrue(blocked({"halil": {"admin": True}}, "halil"))
        self.assertTrue(blocked({"halil": {"admin": True}, "thomas": {}}, "halil"))
        self.assertEqual(blocked({"halil": {"admin": True}, "thomas": {}}, "thomas"), "")
        self.assertEqual(blocked({"halil": {"admin": True}, "piet": {"admin": True}}, "piet"), "")

    def test_admin_cannot_delete_self(self):
        self.make_users(halil=True, thomas=False)
        admin = self.login("halil")
        self.assertEqual(admin.delete("/api/users/halil").status_code, 400)
        self.assertIn("halil", json.loads(self.server.USERS_F.read_text()))

    # ---- loginlimiet en wachtwoordlengte (bevinding 4) ----
    def fail_login(self, name, ip="1.2.3.4"):
        from unittest import mock
        with mock.patch.object(self.server.asyncio, "sleep", self._nosleep):
            async def met_ip(scope, receive, send):  # dit Starlette kent TestClient(client=...) nog niet
                scope["client"] = (ip, 5000)
                await self.server.app(scope, receive, send)

            c = TestClient(met_ip)
            return c.post("/api/login", json={"name": name, "password": "fout"}).status_code

    @staticmethod
    async def _nosleep(_):
        return None

    def test_login_limit_per_ip_over_many_names(self):
        codes = [self.fail_login(f"naam{i}") for i in range(21)]
        self.assertNotIn(429, codes[:20])
        self.assertEqual(codes[20], 429)
        self.assertEqual(self.fail_login("nogeen", ip="5.6.7.8"), 401)  # ander IP mag nog

    def test_login_limit_per_account_over_many_ips(self):
        codes = [self.fail_login("halil", ip=f"10.0.0.{i}") for i in range(31)]
        self.assertNotIn(429, codes[:30])
        self.assertEqual(codes[30], 429)

    def test_login_failures_expire_and_are_pruned(self):
        from unittest import mock
        t = [1000.0]
        with mock.patch.object(self.server, "_now", lambda: t[0]):
            for _ in range(5):
                self.fail_login("halil")
            self.assertEqual(self.fail_login("halil"), 429)
            t[0] += self.server.LOGIN_WINDOW + 1
            self.assertEqual(self.fail_login("halil"), 401)
            t[0] += self.server.LOGIN_WINDOW + 1
            self.server.prune_login_failures(t[0])
            self.assertEqual(self.server.LOGIN_FAILURES, {})

    def test_login_failure_store_is_bounded(self):
        from unittest import mock
        with mock.patch.object(self.server, "LOGIN_MAX_KEYS", 50):
            for i in range(40):
                self.fail_login(f"n{i}", ip=f"10.1.0.{i}")
            self.assertLessEqual(len(self.server.LOGIN_FAILURES), 50)

    def test_passwords_need_six_characters(self):
        self.make_users(halil=True, thomas=False)
        admin = self.login("halil")
        self.assertEqual(admin.post("/api/users", json={"name": "piet", "password": "x" * 5}).status_code, 400)
        self.assertEqual(admin.post("/api/users", json={"name": "piet", "password": "x" * 6}).status_code, 200)
        self.assertEqual(admin.post("/api/users/thomas/password", json={"password": "y" * 5}).status_code, 400)
        r = admin.post("/api/password", json={"old": self.PW, "new": "z" * 5})
        self.assertEqual(r.status_code, 400)
        r = admin.post("/api/password", json={"old": self.PW, "new": "z" * 6})
        self.assertEqual(r.status_code, 200)


if __name__ == "__main__":
    unittest.main()
