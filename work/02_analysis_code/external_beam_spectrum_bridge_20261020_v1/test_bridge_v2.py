"""Local input-contract and exact plane-interface controls, no GPU/web writes."""
from pathlib import Path
from contextlib import contextmanager
import argparse,json

TEST_ROOT=None
TEST_NUMBER=0

@contextmanager
def retained_directory():
    global TEST_NUMBER
    TEST_NUMBER+=1
    path=TEST_ROOT/f'fixture_{TEST_NUMBER:02d}'
    path.mkdir()
    yield str(path)
    # Deliberately retain every synthetic fixture; no recursive cleanup.
import unittest
import numpy as np
from rf_field_file import SCHEMA,read_field,write_field,validate
from convert_zbf import transmit,spectral_flux


def fixture():
    x=(np.arange(16)-8)*1e-5;e=np.ones((2,16,16),dtype=np.complex128);e[1]*=1j
    meta={'schema':SCHEMA,'wavelength_nm':400.,'medium_index':1.47,'frame':'RF_z0_global_xy_tangential',
          'time_convention':'exp(-i_omega_t)','z_m':0.,'units':'V/m_peak_phasor',
          'carrier_k_over_k0_xy':[0.,0.],'mode_probability_included':False,'spectral_source_weight_included':False}
    return meta,x,e


class Contracts(unittest.TestCase):
    def test_roundtrip_exact(self):
        m,x,e=fixture()
        with retained_directory() as d:
            p=Path(d)/'field.npz';write_field(p,m,x,x.copy(),e);mm,xx,yy,ee=read_field(p)
            self.assertEqual(mm,m);np.testing.assert_array_equal(xx,x);np.testing.assert_array_equal(yy,x);np.testing.assert_array_equal(ee,e)

    def test_bare_ray_file_rejected(self):
        with retained_directory() as d:
            p=Path(d)/'ray.npz';np.savez(p,position=np.zeros((49,3)),direction=np.ones((49,3)),power=np.ones(49))
            with self.assertRaisesRegex(ValueError,'phase contract'):read_field(p)

    def test_wrong_sign_medium_frame_and_double_weight_rejected(self):
        m,x,e=fixture()
        for changes in ({'time_convention':'exp(+iwt)'},{'frame':'native_beam_xy'},{'z_m':.01},
                        {'medium_index':-1.},{'wavelength_nm':np.nan},{'mode_probability_included':True},
                        {'spectral_source_weight_included':True},{'units':'unknown'}):
            with self.assertRaises(ValueError):validate({**m,**changes},x,x,e)

    def test_dtype_nonfinite_and_irregular_grid_rejected(self):
        m,x,e=fixture();bad=e.copy();bad[0,0,0]=complex(np.nan)
        for xx,ee in ((x.astype(np.float32),e),(x,e.astype(np.complex64)),(x,bad),(x*x,e)):
            with self.assertRaises(ValueError):validate(m,xx,xx,ee)

    def test_zero_field_rejected(self):
        m,x,e=fixture()
        with self.assertRaises(ValueError):validate(m,x,x,np.zeros_like(e))

    def test_plane_fresnel_coefficient_and_energy(self):
        m,x,e=fixture();out,p=transmit(e,1.,1.47,400.,1e-5)
        np.testing.assert_allclose(out,e*2/2.47,rtol=2e-15,atol=1e-15)
        self.assertLess(p['energy_relative_error'],1e-12)

    def test_vector_interface_all_grid_frequencies_energy(self):
        m,x,e=fixture();rng=np.random.default_rng(20261020)
        e=(rng.normal(size=e.shape)+1j*rng.normal(size=e.shape)).astype(np.complex128)
        out,p=transmit(e,1.,1.47,400.,1e-5);self.assertLess(p['energy_relative_error'],1e-12)
        self.assertGreater(p['reflected_W'],0.);self.assertLess(p['transmitted_W'],p['incident_W'])

    def test_attenuation_not_renormalized(self):
        m,x,e=fixture();out,p=transmit(e,1.,1.47,400.,1e-5);half,h=transmit(e*.5,1.,1.47,400.,1e-5)
        np.testing.assert_array_equal(half,out*.5);self.assertAlmostEqual(h['transmitted_W']/p['transmitted_W'],.25)


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    TEST_ROOT=args.output.resolve();TEST_ROOT.mkdir(parents=True,exist_ok=False)
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Contracts))
    (TEST_ROOT/'tests.json').write_text(json.dumps({'tests':result.testsRun,'pass':result.wasSuccessful(),'fixture_cleanup':False},indent=2),encoding='utf-8')
    raise SystemExit(0 if result.wasSuccessful() else 1)


