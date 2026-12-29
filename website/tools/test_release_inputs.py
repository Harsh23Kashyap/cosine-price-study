"""Check the release-copy boundary without changing study files or executing a study."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("project_data", Path(__file__).parents[1] / "build/project_data.py")
pd = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pd)


def digest(body):
    return hashlib.sha256(body).hexdigest()


class ReleaseInputs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.old_root = pd.PKG
        self.addCleanup(setattr, pd, "PKG", self.old_root)
        pd.PKG = str(self.root)
        self.rel = "results/extension/main-1/continua/workload-A/workload.json"
        self.path = self.root / self.rel
        self.path.parent.mkdir(parents=True)
        self.expected = digest(b"original")
        self.record = {"schema": 1, "scope": "publication-path-redaction", "files": {}, "withheld_inputs": {}}

    def save_mapping(self):
        (self.root / "RELEASE_COPY_PROVENANCE.json").write_text(json.dumps(self.record))

    def check(self, rel=None, expected=None):
        pd.check_input_hash(rel or self.rel, expected or self.expected, "fixture validation")

    def map_copy(self):
        self.path.write_bytes(b"release")
        self.record["files"][self.rel] = {"original_sha256": self.expected, "release_sha256": digest(b"release")}
        self.save_mapping()

    def test_original_bytes_need_no_mapping(self):
        self.path.write_bytes(b"original")
        self.check()

    def test_exact_release_copy(self):
        self.map_copy()
        self.check()

    def test_changed_release_bytes_fail(self):
        self.map_copy()
        self.path.write_bytes(b"changed")
        with self.assertRaises(AssertionError): self.check()

    def test_wrong_original_hash_fails(self):
        self.map_copy()
        with self.assertRaises(AssertionError): self.check(expected=digest(b"other"))

    def test_missing_unlisted_input_fails(self):
        self.save_mapping()
        with self.assertRaises(AssertionError): self.check()

    def test_missing_mapped_copy_fails(self):
        self.map_copy()
        self.path.unlink()
        with self.assertRaises(AssertionError): self.check()

    def test_wrong_scope_fails(self):
        self.map_copy()
        self.record["scope"] = "unrelated"
        self.save_mapping()
        with self.assertRaises(AssertionError): self.check()

    def test_wrong_schema_fails(self):
        self.map_copy()
        self.record["schema"] = 2
        self.save_mapping()
        with self.assertRaises(AssertionError): self.check()

    def test_only_exact_listed_receipt_can_be_withheld(self):
        rel = self.rel.replace("workload.json", "receipt.json.gz")
        self.record["withheld_inputs"][rel] = {"original_sha256": self.expected, "reason": "execution-receipt-workstation-paths"}
        self.save_mapping()
        self.check(rel)
        with self.assertRaises(AssertionError): self.check(rel, digest(b"other"))
        (self.root / rel).write_bytes(b"changed")
        with self.assertRaises(AssertionError): self.check(rel)

    def test_nonreceipt_cannot_use_withheld_rule(self):
        self.record["withheld_inputs"][self.rel] = {"original_sha256": self.expected, "reason": "execution-receipt-workstation-paths"}
        self.save_mapping()
        with self.assertRaises(AssertionError): self.check()


if __name__ == "__main__":
    unittest.main()
