import tempfile
import unittest
from pathlib import Path
import zipfile
import hashlib
import telebackup


class TestTeleBackup(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.archive = self.root / "sample.zip"
        with zipfile.ZipFile(self.archive, "w") as z:
            z.writestr("sample.txt", "synthetic fixture")

    def test_hash(self):
        self.assertEqual(telebackup.fingerprint(self.archive)["sha256"],
                         hashlib.sha256(self.archive.read_bytes()).hexdigest())

    def test_zip(self):
        self.assertEqual(telebackup.check_zip(self.archive), "passed")

    def test_bad_zip(self):
        self.archive.write_bytes(b"invalid")
        with self.assertRaises(zipfile.BadZipFile):
            telebackup.check_zip(self.archive)

    def test_manifest_restore(self):
        manifest = telebackup.create_manifest([self.archive])
        new = self.root / "restore"
        new.mkdir()
        (new / self.archive.name).write_bytes(self.archive.read_bytes())
        self.assertEqual(telebackup.verify_manifest(manifest, new), 1)
        (new / self.archive.name).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            telebackup.verify_manifest(manifest, new)

    def test_traversal(self):
        with self.assertRaises(ValueError):
            telebackup.verify_manifest({"schema":1,"files":[{"name":"../sample.zip"}]}, self.root)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            telebackup.create_manifest([self.archive,self.archive])

    def test_malformed_top_level(self):
        for manifest in ([], None, 1, "text", True):
            with self.subTest(manifest=manifest):
                with self.assertRaises(ValueError):
                    telebackup.verify_manifest(manifest, self.root)

    def test_missing_split_part(self):
        first = self.root / "archive.7z.001"
        second = self.root / "archive.7z.002"
        first.write_bytes(b"part one")
        second.write_bytes(b"part two")
        manifest = telebackup.create_manifest([first, second])
        second.unlink()
        with self.assertRaises(FileNotFoundError):
            telebackup.verify_manifest(manifest, self.root)

    def test_symlink(self):
        manifest = telebackup.create_manifest([self.archive])
        restore = self.root / "restore"
        restore.mkdir()
        (restore / self.archive.name).symlink_to(self.archive)
        with self.assertRaises(ValueError):
            telebackup.verify_manifest(manifest, restore)

    def test_malformed_record(self):
        with self.assertRaises(ValueError):
            telebackup.verify_manifest({"schema": 1, "files": [None]}, self.root)
