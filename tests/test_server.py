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


if __name__ == "__main__":
    unittest.main()
