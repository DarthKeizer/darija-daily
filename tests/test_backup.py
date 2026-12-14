"""Regressietests voor tools/backup.sh (review 2026-12-14, bevinding 12)."""
import os
import pathlib
import subprocess
import tarfile
import tempfile
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools" / "backup.sh"


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = pathlib.Path(self.tmp.name)
        self.data = base / "data"
        self.b = self.data / "backups"
        (self.data / "progress").mkdir(parents=True)
        (self.data / "users.json").write_text('{"halil": {"pw": "x$y", "admin": true}}')
        (self.data / "sessions.json").write_text("{}")
        (self.data / "progress" / "halil.json").write_text('{"xp": 10}')
        (self.data / "progress" / "halil.tmp").write_text("half")
        for d in ("audio", "audio-habibi", "audio-echt"):
            (self.data / d).mkdir()
            (self.data / d / "abc.mp3").write_bytes(b"ID3" + b"\0" * 100)
        self.bin = base / "bin"
        self.bin.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_backup(self, env_extra=None):
        env = dict(os.environ, **(env_extra or {}))
        return subprocess.run(["bash", str(SCRIPT), str(self.data), str(self.b)], env=env,
                              capture_output=True, text=True)

    def test_backup_has_data_and_no_audio(self):
        r = self.run_backup()
        self.assertEqual(r.returncode, 0, r.stderr)
        archives = list(self.b.glob("darija-*.tar.gz"))
        self.assertEqual(len(archives), 1)
        names = tarfile.open(archives[0]).getnames()
        self.assertIn("./users.json", names)
        self.assertIn("./progress/halil.json", names)
        self.assertFalse([n for n in names if "audio" in n or n.endswith(".tmp") or "backups" in n], names)
        # audio is niet aangeraakt
        for d in ("audio", "audio-habibi", "audio-echt"):
            self.assertTrue((self.data / d / "abc.mp3").exists())

    def make_old_backups(self, n):
        self.b.mkdir(parents=True, exist_ok=True)
        for i in range(n):
            f = self.b / f"darija-2026-01-{i + 1:02d}.tar.gz"
            f.write_bytes(b"oud")
            t = time.time() - (n - i) * 86400
            os.utime(f, (t, t))

    def test_keeps_eight_newest(self):
        self.make_old_backups(10)
        r = self.run_backup()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(list(self.b.glob("darija-*.tar.gz"))), 8)

    def test_broken_archive_keeps_old_backups(self):
        self.make_old_backups(10)
        fake = self.bin / "tar"  # een tar die rommel schrijft maar 'gelukt' zegt
        fake.write_text('#!/bin/sh\nfor a; do case "$p" in -czf) echo rommel > "$a";; esac; p="$a"; done\n'
                        'case "$1" in -tzf) exit 2;; esac\nexit 0\n')
        fake.chmod(0o755)
        r = self.run_backup({"PATH": f"{self.bin}:{os.environ['PATH']}"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("niet aangeraakt", r.stderr)
        self.assertEqual(len(list(self.b.glob("darija-*.tar.gz"))), 10)
        self.assertEqual(list(self.b.glob(".darija-nieuw-*")), [])

    def test_tar_error_keeps_old_backups(self):
        self.make_old_backups(3)
        fake = self.bin / "tar"
        fake.write_text("#!/bin/sh\nexit 2\n")
        fake.chmod(0o755)
        r = self.run_backup({"PATH": f"{self.bin}:{os.environ['PATH']}"})
        self.assertEqual(r.returncode, 1)
        self.assertEqual(len(list(self.b.glob("darija-*.tar.gz"))), 3)


if __name__ == "__main__":
    unittest.main()
