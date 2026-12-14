"""Regressietests voor het accountcommando darija-users (tools/users.py)."""
import io
import json
import pathlib
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import users  # noqa: E402


class UsersCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = pathlib.Path(self.tmp.name)
        self.patches = [
            mock.patch.object(users, "USERS_F", d / "users.json"),
            mock.patch.object(users, "SESS_F", d / "sessions.json"),
            mock.patch.object(users, "ask_pw", lambda: "een-lang-wachtwoord"),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = users.main(list(args))
        return code, out.getvalue() + err.getvalue()

    def test_corrupt_users_file_is_never_overwritten(self):
        raw = b'{"halil": {"pw": "abc$def", "admin": true}'  # afgekapt, ongeldige JSON
        users.USERS_F.write_bytes(raw)
        for args in (("add", "thomas"), ("passwd", "halil"), ("admin", "halil"), ("del", "halil")):
            code, out = self.run_cli(*args)
            self.assertEqual(code, 2, args)
            self.assertIn("niets veranderd", out)
            self.assertEqual(users.USERS_F.read_bytes(), raw, args)

    def test_non_object_users_file_is_refused(self):
        users.USERS_F.write_text("[]")
        code, _ = self.run_cli("add", "thomas")
        self.assertEqual(code, 2)
        self.assertEqual(users.USERS_F.read_text(), "[]")

    def test_missing_file_still_creates_first_admin(self):
        code, _ = self.run_cli("add", "halil")
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(users.USERS_F.read_text())["halil"]["admin"])

    def write_users(self, **spec):
        users.USERS_F.write_text(json.dumps({n: {"pw": "x$y", "admin": a} for n, a in spec.items()}))

    def test_del_refuses_last_account(self):
        self.write_users(halil=True)
        code, _ = self.run_cli("del", "halil")
        self.assertEqual(code, 1)
        self.assertIn("halil", json.loads(users.USERS_F.read_text()))

    def test_del_refuses_last_admin(self):
        self.write_users(halil=True, thomas=False)
        code, _ = self.run_cli("del", "halil")
        self.assertEqual(code, 1)
        self.assertIn("halil", json.loads(users.USERS_F.read_text()))

    def test_del_revokes_sessions(self):
        self.write_users(halil=True, thomas=False)
        users.SESS_F.write_text(json.dumps({"a": {"user": "thomas", "t": 1}, "b": {"user": "halil", "t": 1}}))
        code, _ = self.run_cli("del", "thomas")
        self.assertEqual(code, 0)
        self.assertEqual(list(json.loads(users.SESS_F.read_text())), ["b"])
        self.assertNotIn("thomas", json.loads(users.USERS_F.read_text()))


if __name__ == "__main__":
    unittest.main()
