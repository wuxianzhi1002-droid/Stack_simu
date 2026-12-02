"""Local static/location/cache identity tests, never a scientific GPU claim."""
import ast
import hashlib
import json
import unittest
from pathlib import Path
import build


class ContractTests(unittest.TestCase):
    def test_location_ast_only(self):
        text=b"from pathlib import Path\nROOT=Path('/data/run01/scxl838/a')\nx=3.14\n"
        changed=build.relocated(text)
        self.assertIn(build.NEW_ROOT.encode(),changed)
        self.assertIn(b'x=3.14',changed)

    def test_config_exact_seed(self):
        old=build.ROOT/'work/02_analysis_code'/build.MODES/'config.json'
        saved=build.SNAPSHOT/'output/configuration.json'
        self.assertEqual(json.loads(old.read_text()),json.loads(saved.read_text()))
        self.assertEqual(json.loads(old.read_text())['mode_quadrature_max_abs'],2e-5)

    def test_actual_seed_readback(self):
        report=json.loads((build.SNAPSHOT/'mode_readback.json').read_text())
        self.assertEqual(report['mode_cache_entries'],2519)
        self.assertEqual(len(report['groups']),95)
        self.assertTrue(report['all_shapes_inputs_hash_verified'])

    def test_science_ast_parses(self):
        for name in build.RUNTIME:
            if name.endswith('.py'):ast.parse((build.HERE/name).read_text(encoding='utf-8'))

    def test_no_hot_edit_original(self):
        manifest=build.ROOT/'work/04_results_and_datasets'/build.MODES/'deployment_manifest.json'
        self.assertEqual(hashlib.sha256(manifest.read_bytes()).hexdigest(),
                         '2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6')

    def test_compute_gate_precedes_continuation(self):
        driver=(build.HERE/'driver.py').read_text()
        self.assertLess(driver.index('MIGRATION_CONTROL_PASSED'),driver.index('mode.main()'))
        self.assertIn('getDeviceCount()==1',driver)


if __name__=='__main__':unittest.main(verbosity=2)
