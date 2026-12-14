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
        response = self.client.put("/api/progress/halil", json=body, headers={"If-Match": '"0"'})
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

    # ---- toegangscontrole (bevinding 5) ----
    def api_routes(self):
        for route in self.server.app.routes:
            path = getattr(route, "path", "")
            if path.startswith("/api/"):
                for method in sorted(route.methods - {"HEAD"}):
                    yield method, path.replace("{name}", "thomas").replace("{user}", "thomas")

    def test_every_api_route_needs_login_when_accounts_exist(self):
        self.make_users(halil=True, thomas=False)
        c = TestClient(self.server.app)
        checked = 0
        for method, path in self.api_routes():
            if path == "/api/login":
                continue
            r = c.request(method, path, params={"t": "salam"}, json={})
            self.assertEqual(r.status_code, 401, f"{method} {path}")
            checked += 1
        self.assertGreaterEqual(checked, 12)

    def test_admin_routes_refuse_normal_user(self):
        self.make_users(halil=True, thomas=False)
        c = self.login("thomas")
        for method, path in (("GET", "/api/users"), ("POST", "/api/users"), ("POST", "/api/users/halil/password"),
                             ("DELETE", "/api/users/halil"), ("GET", "/api/progress-all"), ("GET", "/api/progress/halil")):
            self.assertEqual(c.request(method, path, json={"name": "x", "password": "abcdef"}).status_code, 403, path)

    def test_tts_token_only_opens_tts_routes(self):
        from unittest import mock
        self.make_users(halil=True)
        with mock.patch.object(self.server, "TTS_CHECK_TOKEN", "geheim-token"):
            c = TestClient(self.server.app, headers={"Authorization": "Bearer geheim-token"})
            for method, path in self.api_routes():
                if path in ("/api/login", "/api/tts", "/api/tts-check"):
                    continue
                self.assertEqual(c.request(method, path, json={}).status_code, 401, f"{method} {path}")
            self.assertEqual(c.get("/index.html", follow_redirects=False).status_code, 303)
            bad = TestClient(self.server.app, headers={"Authorization": "Bearer fout"})
            self.assertEqual(bad.post("/api/tts-check").status_code, 401)

    def test_melding_saved_and_audio_removed(self):
        self.make_users(halil=True, thomas=False)
        c = self.login("thomas")
        self.server.HABIBI.mkdir(parents=True, exist_ok=True)
        self.server.ECHT.mkdir(parents=True, exist_ok=True)
        self.server.MELD_F.unlink(missing_ok=True)
        hf = self.server.habibi_file("أنا")
        hf.write_bytes(b"x")
        r = c.post("/api/melding", json={"soort": "audio", "key": "pron|ana", "ar": "أنا", "lat": "ana", "nl": "Ik", "uitleg": "brabbelt"})
        self.assertEqual(r.json()["audio"], "opnieuw")
        self.assertFalse(hf.exists())
        self.server.echt_file("لا").write_bytes(b"x")
        self.server.habibi_file("لا").write_bytes(b"x")
        self.assertEqual(c.post("/api/melding", json={"soort": "audio", "ar": "لا"}).json()["audio"], "echte opname weggezet")
        self.assertFalse(self.server.echt_file("لا").exists())
        self.assertTrue(self.server.echt_file("لا").with_suffix(".mp3.fout").exists())
        self.assertTrue(self.server.habibi_file("لا").exists())
        self.assertEqual(c.post("/api/melding", json={"soort": "vertaling", "key": "greet|bslama", "nl": "Doei"}).json()["id"], 3)
        self.assertEqual(c.post("/api/melding", json={"soort": "hack"}).status_code, 400)
        self.assertEqual(c.get("/api/meldingen").status_code, 403)
        self.assertEqual(TestClient(self.server.app).post("/api/melding", json={"soort": "anders"}).status_code, 401)
        a = self.login("halil")
        lijst = a.get("/api/meldingen").json()
        self.assertEqual([m["soort"] for m in lijst], ["audio", "audio", "vertaling"])
        self.assertEqual(lijst[0]["wie"], "thomas")
        self.assertEqual(a.post("/api/meldingen/1/klaar").json()["status"], "klaar")
        self.assertEqual(a.get("/api/meldingen").json()[0]["status"], "klaar")
        hf.write_bytes(b"x")
        x = a.post("/api/meldingen/1/nogfout").json()
        self.assertEqual((x["status"], x["nogfout"], x["audio"]), ("open", 1, "opnieuw"))
        self.assertFalse(hf.exists())
        self.assertEqual(len(a.get("/api/meldingen").json()), 3)
        self.assertEqual(c.post("/api/meldingen/1/nogfout").status_code, 403)

    def test_melding_becomes_github_issue_without_name(self):
        from unittest import mock
        self.make_users(halil=True)
        c = self.login("halil")
        self.server.MELD_F.unlink(missing_ok=True)
        calls = []

        async def fake(method, path, body):
            calls.append((method, path, body))
            return {"number": 42}
        with mock.patch.object(self.server, "GH_TOKEN", "t"), mock.patch.object(self.server, "gh_api", fake):
            c.post("/api/melding", json={"soort": "vertaling", "key": "greet|bslama", "lat": "bslama", "nl": "Doei", "uitleg": "klopt niet"})
            self.assertEqual(calls[0][0:2], ("POST", "/issues"))
            self.assertIn("greet|bslama", calls[0][2]["body"])
            self.assertNotIn("halil", calls[0][2]["body"])
            self.assertEqual(c.get("/api/meldingen").json()[0]["issue"], 42)
            c.post("/api/meldingen/1/klaar")
            self.assertEqual(calls[1], ("PATCH", "/issues/42", {"state": "closed"}))

    def test_tts_token_not_in_web_files(self):
        import re
        web = ROOT / "app" / "web"
        for f in web.rglob("*"):
            if f.is_file() and f.suffix in (".html", ".js"):
                self.assertNotRegex(f.read_text(encoding="utf-8", errors="ignore"), re.compile("TTS_CHECK_TOKEN|Bearer "), str(f))

    def test_funnel_without_accounts_refuses_everything(self):
        self.server.USERS_F.unlink()
        c = TestClient(self.server.app, headers={"Tailscale-Funnel-Request": "?1"})
        for path in ("/", "/index.html", "/api/config", "/api/progress/halil", "/login.html"):
            self.assertEqual(c.get(path).status_code, 403, path)
        self.assertEqual(TestClient(self.server.app).get("/api/config").status_code, 200)  # thuisnetwerk: open

    def test_session_cookie_is_secure_via_funnel(self):
        self.make_users(halil=True)
        c = TestClient(self.server.app, headers={"Tailscale-Funnel-Request": "?1"})
        r = c.post("/api/login", json={"name": "halil", "password": self.PW})
        self.assertEqual(r.status_code, 200)
        self.assertIn("secure", r.headers["set-cookie"].lower())
        r = TestClient(self.server.app).post("/api/login", json={"name": "halil", "password": self.PW})
        self.assertNotIn("secure", r.headers["set-cookie"].lower())

    # ---- versiecontrole voortgang (bevinding 8) ----
    def test_progress_version_control(self):
        c = self.client
        r = c.get("/api/progress/halil")
        self.assertIsNone(r.json())
        self.assertEqual(r.headers["etag"], '"0"')
        r = c.put("/api/progress/halil", json={"xp": 1}, headers={"If-Match": '"0"'})
        self.assertEqual(r.status_code, 200)
        v1 = r.headers["etag"]
        self.assertEqual(c.get("/api/progress/halil").headers["etag"], v1)
        # apparaat B slaat op met de juiste versie
        r = c.put("/api/progress/halil", json={"xp": 2}, headers={"If-Match": v1})
        self.assertEqual(r.status_code, 200)
        v2 = r.headers["etag"]
        # apparaat A heeft nog v1: conflict, er wordt niets overschreven
        r = c.put("/api/progress/halil", json={"xp": 99}, headers={"If-Match": v1})
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.headers["etag"], v2)
        self.assertEqual(c.get("/api/progress/halil").json(), {"xp": 2})
        # zonder versie (oud tabblad) mag een bestaand bestand niet overschreven worden
        r = c.put("/api/progress/halil", json={"xp": 0})
        self.assertEqual(r.status_code, 428)
        self.assertEqual(c.get("/api/progress/halil").json(), {"xp": 2})

    def test_first_save_without_version_still_works(self):
        r = self.client.put("/api/progress/nieuw", json={"xp": 5})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get("/api/progress/nieuw").json(), {"xp": 5})


if __name__ == "__main__":
    unittest.main()
