"""Offline harness checks. Never loads or starts VirtualLab; retains fixtures."""
from pathlib import Path
import json
import time
import unittest
import probe_logo as probe


class HarnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = probe.ROOT / "selftests" / str(time.time_ns())
        cls.root.mkdir(parents=True)

    def folder(self, name):
        p = self.root / name
        p.mkdir()
        return p

    def test_exact_batch_engine_and_sample(self):
        command = probe.make_command("batch", self.root)
        self.assertEqual(command[1], "-performLPD")
        self.assertEqual(command[2], str(probe.SAMPLE))
        self.assertEqual(command[-2:], ["-engine", "0"])

    def test_no_results_is_not_pass(self):
        r = probe.inspect_outputs(self.folder("empty"), "batch", 0, "exited")
        self.assertEqual(r["status"], "no_results")

    def test_xml_requires_further_review(self):
        p = self.folder("xml")
        (p / "results.xml").write_text("<results><document>field.hf</document></results>", encoding="utf-8")
        r = probe.inspect_outputs(p, "batch", 0, "exited")
        self.assertEqual(r["status"], "xml_returned_needs_review")
        self.assertFalse(r["numerically_validated"])
        r = probe.inspect_outputs(p, "batch", 1, "timeout")
        self.assertEqual(r["status"], "process_failed_or_timed_out")

    def test_invalid_xml(self):
        p = self.folder("badxml")
        (p / "results.xml").write_text("<broken", encoding="utf-8")
        self.assertEqual(probe.inspect_outputs(p, "batch", 0, "exited")["status"], "invalid_xml")

    def test_api_objects_are_not_numerical_validation(self):
        p = self.folder("api")
        (p / "api_result.json").write_text(json.dumps({"status": "detector_objects_returned"}), encoding="utf-8")
        r = probe.inspect_outputs(p, "api", 0, "exited")
        self.assertEqual(r["status"], "detector_objects_returned")
        self.assertFalse(r["numerically_validated"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
