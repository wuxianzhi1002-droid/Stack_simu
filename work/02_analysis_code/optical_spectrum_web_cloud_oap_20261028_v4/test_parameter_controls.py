"""L1 contract tests for editable v4 controls; no GPU/model execution."""
import unittest,sys,types
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
cloud=types.ModuleType('cloud_runtime');cloud.initialize=lambda:None;cloud.Detector=object;sys.modules.setdefault('cloud_runtime',cloud)
from settings import DEFAULT,validate,validate_bounds,validate_inverse_options,roi_centers
from engine import apply_parameters

class ParameterContractTests(unittest.TestCase):
    def test_default_roundtrip(self):
        self.assertEqual(validate(DEFAULT),DEFAULT)
    def test_roi_and_quadrature_are_routed_parameters(self):
        p=validate({**DEFAULT,'roi_L_x_um':-300.,'roi_R_x_um':300.,'roi_um':180.,
            'na':.01,'pupil_radial':64,'pupil_azimuthal':256,'roi_radial':48,'roi_azimuthal':192,
            'source_order':7,'source_fwhm_x_um':120.,'source_fwhm_y_um':190.,'node_step_nm':10.,'ils_nm':.03,'output_step_nm':.04})
        self.assertEqual(roi_centers(p)[1],[ -300.,0.])
        self.assertEqual(p['source_order'],7)
        self.assertEqual(p['pupil_radial']*p['pupil_azimuthal'],16384)
        cfg=apply_parameters({'case':{},'spatial':{},'source':{}},p)
        self.assertEqual(cfg['spatial']['roi_radial'],48)
        self.assertEqual(cfg['spatial']['roi_centers_m'][1][0],-.0003)
        self.assertEqual(cfg['source']['fwhm_um'],[120.,190.])
        self.assertEqual(cfg['web']['node_step_nm'],10.)
    def test_grid_change_requires_matching_native_field(self):
        with self.assertRaisesRegex(ValueError,'匹配的原生光场数据包'):
            validate({**DEFAULT,'grid':1024})
    def test_quadrature_choices_reject_fractional_counts(self):
        with self.assertRaisesRegex(ValueError,'必须是整数选项'):
            validate({**DEFAULT,'pupil_radial':16.5})
    def test_resource_caps(self):
        with self.assertRaisesRegex(ValueError,'单GPU安全上限'):
            validate({**DEFAULT,'pupil_radial':256,'pupil_azimuthal':1024})
    def test_inverse_controls(self):
        self.assertEqual(validate_inverse_options({'seed':7,'population':64,'generations':60,'local_nfev':200})['generations'],60)
        with self.assertRaises(ValueError):validate_inverse_options({'seed':7,'population':4,'generations':60,'local_nfev':200})
    def test_bounds_remain_separate_from_generation_parameters(self):
        b=validate_bounds()
        self.assertEqual(len(b),7)

if __name__=='__main__':unittest.main(verbosity=2)
