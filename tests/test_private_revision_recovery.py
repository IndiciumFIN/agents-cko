import hashlib
import tempfile
import unittest
from pathlib import Path
from private_revision_recovery import ident, list_revisions, verify_bytes, recover, private_dir, ROOT


class PrivateRevisionRecoveryTests(unittest.TestCase):
    def test_identifier_rejects_path(self):
        for value in ("../x", "a/b", "a?x", ""):
            with self.assertRaises(ValueError):
                ident(value)

    def test_paginated_history(self):
        def get(path, params):
            if path == "files/f":
                return {"id":"f","headRevisionId":"head","mimeType":"application/json","trashed":False}
            if "pageToken" not in params:
                return {"revisions":[{"id":"old"}],"nextPageToken":"page2"}
            return {"revisions":[{"id":"head"}]}
        head, rows = list_revisions(get, "f")
        self.assertEqual((head,rows), ("head",[{"id":"old"}]))

    def test_hash_validation(self):
        data = b"synthetic"
        row = {"size":len(data),"md5":hashlib.md5(data, usedforsecurity=False).hexdigest()}
        self.assertTrue(verify_bytes(data,row)["provider_md5_match"])
        with self.assertRaises(ValueError):
            verify_bytes(b"invalid",row)
        with self.assertRaises(ValueError):
            verify_bytes(data,dict(row,md5="0"*32))

    def test_holds_never_download(self):
        rows = [{"screening_hold":True,"keep_forever":True},
                {"screening_hold":False,"keep_forever":False}]
        def fail(*args, **kwargs):
            self.fail("held revision downloaded")
        recover(fail,rows,Path("/unused"),download=True)
        self.assertEqual([r["status"] for r in rows],
                         ["HOLD_SCREENING_PRIVATE_REVIEW","HOLD_KEEP_FOREVER_REQUIRED"])

    def test_metadata_mode_never_downloads(self):
        def fail(*args, **kwargs):
            self.fail("metadata mode downloaded")
        rows = [{"screening_hold":False,"keep_forever":True}]
        recover(fail,rows,Path("/unused"))
        self.assertEqual(rows[0]["status"],"READY_READ_ONLY")

    def test_private_outside_git(self):
        with self.assertRaises(ValueError):
            private_dir(ROOT/"unused-private-fixture")
        with tempfile.TemporaryDirectory() as parent:
            path = private_dir(Path(parent)/"custody")
            self.assertTrue(path.is_dir())
            with self.assertRaises(ValueError):
                private_dir(path)


if __name__ == "__main__":
    unittest.main()
