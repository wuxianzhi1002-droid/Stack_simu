import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

CODE = Path(__file__).resolve().parents[1] / "code"
sys.path.insert(0, str(CODE))
import run_p1_p2 as runner

class PackageIdentityTests(unittest.TestCase):
    def make_package(self, folder, manifest_version="vX"):
        folder.mkdir(parents=True, exist_ok=True)
        payload = folder / "payload.txt"
        payload.write_text("frozen\n", encoding="utf-8")
        digest = hashlib.sha256(payload.read_bytes()).hexdigest()
        (folder / "receiver_package_identity.json").write_text(json.dumps({"task_id": runner.TASK, "package_version": "vX"}), encoding="utf-8")
        (folder / "receiver_package_manifest.json").write_text(json.dumps({"task_id": runner.TASK, "version": manifest_version, "files": {"payload.txt": {"sha256": digest, "size_bytes": payload.stat().st_size}}}), encoding="utf-8")
        return payload

    def test_matching_identity_manifest_and_file_pass(self):
        with tempfile.TemporaryDirectory() as td:
            self.make_package(Path(td))
            runner.PACKAGE_VERSION = None
            self.assertEqual(runner.validate_package(Path(td))["version"], "vX")
            self.assertEqual(runner.PACKAGE_VERSION, "vX")

    def test_identity_manifest_version_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as td:
            self.make_package(Path(td), manifest_version="vOld")
            with self.assertRaisesRegex(RuntimeError, "package identity mismatch"):
                runner.validate_package(Path(td))

    def test_manifest_file_hash_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as td:
            payload = self.make_package(Path(td))
            payload.write_text("changed\n", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "package file identity mismatch"):
                runner.validate_package(Path(td))

if __name__ == "__main__":
    unittest.main()
