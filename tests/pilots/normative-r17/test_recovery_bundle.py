"""Synthetic archive rejection tests; no private data is used by CI."""
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
import warnings

from audit_recovery_bundle import audit_bundle, sha, PREFIX


class RecoveryBundleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'fixture.zip'

    def archive(self, names):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            with ZipFile(self.path, 'w') as archive:
                for name in names:
                    archive.writestr(name, '{}')
        return sha(self.path.read_bytes())

    def test_wrong_digest_rejected(self):
        self.archive([PREFIX+'registry/manifest.json'])
        with self.assertRaisesRegex(ValueError, 'BUNDLE_HASH'):
            audit_bundle(self.path, '0'*64)

    def test_duplicate_entry_rejected(self):
        pin = self.archive([PREFIX+'a', PREFIX+'a'])
        with self.assertRaisesRegex(ValueError, 'BUNDLE_LIMITS'):
            audit_bundle(self.path, pin)

    def test_unsafe_paths_rejected(self):
        for name in ('outside', PREFIX+'../outside', PREFIX+'bad\\name'):
            pin = self.archive([name])
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'BUNDLE_PATH'):
                audit_bundle(self.path, pin)

    def test_missing_manifest_rejected(self):
        pin = self.archive([PREFIX+'a'])
        with self.assertRaises(KeyError):
            audit_bundle(self.path, pin)


if __name__ == '__main__':
    unittest.main()
