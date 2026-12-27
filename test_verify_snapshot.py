import hashlib, io, json, tarfile, tempfile, unittest
from pathlib import Path
from verify_snapshot import PIN, verify

def hash_bytes(contents):
    return hashlib.sha256(contents).hexdigest()

class PreflightTests(unittest.TestCase):
    def make_archive(self, entries, manifest=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name)/"snapshot.tar.gz"
        if manifest is None:
            manifest = hash_bytes(b"hello") + "  ./sample\n"
        with tarfile.open(path,"w:gz") as tar:
            for name, contents, kind in entries + [("SHA256SUMS", manifest.encode(), "file")]:
                info = tarfile.TarInfo(name)
                if kind == "link":
                    info.type = tarfile.SYMTYPE
                    info.linkname = "../escape"
                    tar.addfile(info)
                else:
                    info.size = len(contents)
                    tar.addfile(info,io.BytesIO(contents))
        return path, hash_bytes(path.read_bytes())
    def test_correct(self):
        path, pin = self.make_archive([("sample",b"hello","file")])
        self.assertEqual(verify(path,pin)["verified_payload_files"],1)
    def test_bad_outer_pin(self):
        path, _ = self.make_archive([("sample",b"hello","file")])
        with self.assertRaisesRegex(ValueError,"trusted pin"): verify(path,PIN)
    def test_changed_payload(self):
        path, pin = self.make_archive([("sample",b"bad","file")])
        with self.assertRaisesRegex(ValueError,"changed"): verify(path,pin)
    def test_unlisted_file(self):
        path, pin = self.make_archive([("sample",b"hello","file"),("extra",b"x","file")])
        with self.assertRaisesRegex(ValueError,"extra"): verify(path,pin)
    def test_missing(self):
        path, pin = self.make_archive([])
        with self.assertRaisesRegex(ValueError,"missing"): verify(path,pin)
    def test_duplicate_path(self):
        path, pin = self.make_archive([("sample",b"hello","file"),("./sample",b"hello","file")])
        with self.assertRaisesRegex(ValueError,"duplicate archive"): verify(path,pin)
    def test_path_escape(self):
        path, pin = self.make_archive([("../sample",b"hello","file")])
        with self.assertRaisesRegex(ValueError,"unsafe archive"): verify(path,pin)
    def test_symlink(self):
        path, pin = self.make_archive([("sample",b"","link")])
        with self.assertRaisesRegex(ValueError,"non-regular"): verify(path,pin)
    def test_duplicate_manifest(self):
        line = hash_bytes(b"hello")+"  ./sample\n"
        path,pin=self.make_archive([("sample",b"hello","file")],line+line)
        with self.assertRaisesRegex(ValueError,"duplicate or self"): verify(path,pin)
if __name__ == "__main__": unittest.main()
