"""Transport/attestation safety only; no SSH, GPU or physical evaluation."""
import json
import unittest
import collect
import resume


class RecoveryGuards(unittest.TestCase):
    def text(self,job='123',marker='same'):
        return 'REMOTE_METADATA='+json.dumps(dict(job_id=job,continuation_sha256=marker,manifest_sha256=collect.MANIFEST))+'\nREMOTE_COMPLETE='+json.dumps(dict(job_id=job,continuation_sha256=marker))
    def test_complete_attestation(self):self.assertEqual(collect.parse_attestation(self.text(),'123')['job_id'],'123')
    def test_partial_archive_rejected(self):
        with self.assertRaises(AssertionError):collect.parse_attestation(self.text().splitlines()[0],'123')
    def test_changed_output_rejected(self):
        with self.assertRaises(AssertionError):collect.parse_attestation(self.text().replace('"same"','"changed"',1),'123')
    def test_wrong_job_rejected(self):
        with self.assertRaises(AssertionError):collect.parse_attestation(self.text(),'456')
    def test_wrong_manifest_rejected(self):
        with self.assertRaises(AssertionError):collect.parse_attestation(self.text().replace(collect.MANIFEST,'wrong'),'123')
    def test_scientific_sources_unchanged(self):
        receipt=collect.OUT/'submission_chunk_004.json'
        self.assertEqual(collect.validate_receipt(receipt)['job_id'],'1716673')
    def test_original_guards_preserved(self):
        self.assertEqual(resume.sha(resume.BASE),resume.BASE_SHA)
        self.assertIs(resume.ReliableFlow.submit,resume.base.Flow.submit)
        self.assertIs(resume.ReliableFlow.wait,resume.base.Flow.wait)
    def test_bounded_longer_transfer(self):
        self.assertGreater(collect.TRANSFER_TIMEOUT,120)
        self.assertGreater(collect.OUTER_TIMEOUT,collect.TRANSFER_TIMEOUT+60)
        self.assertIn("'COMPLETED','0:0'",collect.REMOTE)
        self.assertIn('sha(out/\'continuation.json\')==marker',collect.REMOTE)


if __name__=='__main__':unittest.main()
