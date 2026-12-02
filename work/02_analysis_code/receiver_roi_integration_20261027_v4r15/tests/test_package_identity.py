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


class AngularFrequencyGridTests(unittest.TestCase):
    def test_demodulated_grid_is_centered_and_axis_is_added_back_once(self):
        import numpy as np
        from receiver_fourf import angular_frequency_grids
        n, dx, wl = 16, 2.0e-6, 400.0
        ux, uy = 0.001, -0.002
        qx, qy, kx, ky = angular_frequency_grids(np, n, dx, wl, (ux, uy))
        self.assertEqual(float(qx[0, 0]), 0.0)
        self.assertEqual(float(qy[0, 0]), 0.0)
        self.assertAlmostEqual(float(kx[0, 0]), ux / (wl * 1e-9), places=8)
        self.assertAlmostEqual(float(ky[0, 0]), uy / (wl * 1e-9), places=8)
        mask = (qx*qx + qy*qy) <= (2.0e4)**2
        self.assertTrue(bool(mask[0, 0]))
        self.assertTrue(bool(mask[0, 1]) == bool(mask[0, -1]))

if __name__ == "__main__":
    unittest.main()

class FrequencyVariableReferenceTests(unittest.TestCase):
    def test_receiver_uses_defined_frequency_grid_names(self):
        source=(CODE / "receiver_fourf.py").read_text(encoding="utf-8")
        self.assertNotIn("fx_rel", source)
        self.assertNotIn("fy_rel", source)

    def test_launcher_points_to_its_own_package_root(self):
        source=(CODE / "launch_receiver.sh").read_text(encoding="utf-8")
        self.assertIn("SCRIPT_DIR=", source)
        self.assertIn('ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"', source)
        self.assertNotIn("receiver_roi_integration_20261027_v4r10", source)
        self.assertNotIn("receiver_roi_integration_20261027_v4r9", source)
        self.assertNotIn("receiver_roi_integration_20261027_v4r5", source)
        self.assertNotIn("receiver_roi_integration_20261027_v4r4", source)
        self.assertNotIn("receiver_roi_integration_20261027_v4r3", source)

class FluxConventionDiagnosticTests(unittest.TestCase):
    def test_production_defaults_to_physical_flux(self):
        import inspect
        from receiver_fourf import receiver_power
        self.assertEqual(inspect.signature(receiver_power).parameters["flux_convention"].default, "physical")

    def test_legacy_comparison_is_explicit_diagnostic(self):
        source=(CODE / "run_p1_p2.py").read_text(encoding="utf-8")
        self.assertIn("flux_convention='legacy_dual'", source)
        self.assertIn("legacy_dual_convention_ratio_max_abs", source)

class ReturnPathSemanticsTests(unittest.TestCase):
    def test_thirteen_return_fields_are_summed_without_reference(self):
        import numpy as np
        from receiver_eval import coherent_return_field
        paths=np.ones((13,2,2,2),dtype=np.complex128)
        got=coherent_return_field(np,paths,0.0)
        self.assertTrue(np.array_equal(got,np.full((2,2,2),13,dtype=np.complex128)))

    def test_reference_is_not_added_to_sample_in_p1_or_p2_builder(self):
        runner_source=(CODE/"run_p1_p2.py").read_text(encoding="utf-8")
        eval_source=(CODE/"receiver_eval.py").read_text(encoding="utf-8")
        self.assertNotIn("coeff[12]*c.incident",runner_source)
        self.assertNotIn("coeff[12]*c.incident",eval_source)
        self.assertIn("Expected 13 return fields",eval_source)
        self.assertIn("reference_field':c.incident.copy()",eval_source)


class LegacyRelayGeometryTests(unittest.TestCase):
    def test_comparison_uses_frozen_4f_magnification_and_image_fiber(self):
        source=(CODE / 'run_p1_p2.py').read_text(encoding='utf-8')
        self.assertIn("ideal_settings={**cfg['receiver'],'pupil_diameter_m':0.00508,'image_side_na':0.05}", source)
        self.assertNotIn("'f3_m':0.2032", source)
        self.assertIn("fiber_diameter_m=ideal_fiber_diameter", source)
        self.assertIn("ideal_object_fiber_diameter", source)
        self.assertIn("'legacy_relay_geometry'", source)


class FrozenReceiverConfigFieldTests(unittest.TestCase):
    def test_legacy_fiber_diameter_uses_config_core_field_fallback(self):
        source=(CODE / 'run_p1_p2.py').read_text(encoding='utf-8')
        config=(CODE / 'config.json').read_text(encoding='utf-8')
        receiver=(CODE.parent / 'receiver_config.json').read_text(encoding='utf-8')
        self.assertIn("fiber_core_diameter_m", receiver)
        self.assertIn("ideal_settings.get('fiber_diameter_m',ideal_settings['fiber_core_diameter_m'])", source)
        self.assertNotIn("ideal_settings['fiber_diameter_m']", source)


class PoyntingConventionTests(unittest.TestCase):
    def test_legacy_dual_vector_contraction_equals_physical_poynting(self):
        import numpy as np
        from receiver_fourf import _spectral_flux
        rng=np.random.default_rng(109)
        n=8; wl=400.0; n_phase=1.47
        fx,fy=np.meshgrid(np.fft.fftfreq(n,d=2e-6),np.fft.fftfreq(n,d=2e-6))
        ex=rng.normal(size=(n,n))+1j*rng.normal(size=(n,n))
        ey=rng.normal(size=(n,n))+1j*rng.normal(size=(n,n))
        physical=_spectral_flux(np,ex,ey,fx,fy,wl,'physical',n_phase)
        legacy=_spectral_flux(np,ex,ey,fx,fy,wl,'legacy_dual',n_phase)
        self.assertLess(float(np.max(np.abs(physical-legacy))),1e-14)

    def test_cavity_medium_index_is_carried_into_sample_receiver_calls(self):
        source=(CODE/"run_p1_p2.py").read_text(encoding='utf-8')
        eval_source=(CODE/"receiver_eval.py").read_text(encoding='utf-8')
        self.assertIn("n_phase=float(c.nr)",source)
        self.assertIn("'n_phase':float(c.nr)",eval_source)
        self.assertIn("n_phase=row['n_phase']",eval_source)
