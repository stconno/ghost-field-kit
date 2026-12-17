"""Check the published builder against its sources independently of compression."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from tools.build import build

ROOT = Path(__file__).resolve().parents[1]


class Download(unittest.TestCase):
    def test_download_matches_source(self):
        package = ROOT / "downloads/Ghost-Link.pyz"
        digest = hashlib.sha256(package.read_bytes()).hexdigest()
        self.assertEqual(package.with_suffix(".sha256").read_text(),
                         f"{digest}  Ghost-Link.pyz\n")
        with TemporaryDirectory() as tmp:
            rebuilt = build(Path(tmp) / "Ghost-Link.pyz")
            with ZipFile(package) as actual, ZipFile(rebuilt) as expected:
                self.assertEqual(actual.namelist(), expected.namelist())
                for name in expected.namelist():
                    with self.subTest(member=name):
                        self.assertEqual(hashlib.sha256(actual.read(name)).digest(),
                                         hashlib.sha256(expected.read(name)).digest())
