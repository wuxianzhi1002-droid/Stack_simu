"""Independent unit tests. Run with: python -m unittest test_models -v"""
import hashlib,json,os,unittest,uuid
from dataclasses import replace
from pathlib import Path
import cadquery as cq
from src.parameters import Parameters
from src.core import Frame,vec,Part
from src.layout import layout
from src.parts import rf_cell
from src.vendor_models import oap,optics
from src.vendor_models.loader import official_or_proxy
from src.validation import parameter_regression

class TestModels(unittest.TestCase):
    def test_coordinate_composition(self):
        parent=Frame((10,20,30),(0,1,0),(1,0,0))
        child=Frame((1,2,3))
        self.assertEqual(parent.compose(child).origin,(13.,21.,32.))
        self.assertAlmostEqual(vec(parent.x).cross(vec(parent.to_dict()['y_axis'])).dot(vec(parent.z)),1)

    def test_wedge_dimensions_and_gap_origin(self):
        p=Parameters(); rf=optics.reference_flat(p)
        bb=rf.shape.BoundingBox()
        self.assertAlmostEqual(bb.zmin,0)
        self.assertAlmostEqual(bb.xlen,p.rf_diameter_mm)
        self.assertGreater(bb.zmax,p.rf_center_thickness_mm)
        self.assertGreater(rf_cell.build(p).shape.BoundingBox().zmin,0)

    def test_oap_mounts_and_focus(self):
        p=Parameters(); mirror=oap.build(p,p.m1_efl_mm,'50332AL'); adapter=oap.adapter(p)
        for i in (1,2,3):
            f=mirror.frames[f'mount_{i}']; a=adapter.frames[f'mount_{i}']
            self.assertAlmostEqual((f.origin[0]**2+f.origin[1]**2)**.5,p.oap_mount_pcd_mm/2)
            self.assertEqual(f.origin[:2],a.origin[:2])
        self.assertEqual(mirror.frames['focus'].origin,(-p.m1_efl_mm,0,0))
        self.assertTrue(mirror.shape.isValid())

    def test_parameter_regeneration(self):
        self.assertEqual(len(parameter_regression(Parameters())),3)

    def test_reject_unknown_parameter(self):
        with self.assertRaises(TypeError): replace(Parameters(),invented_dimension=1)

    def test_ray_layout_changes_with_incidence(self):
        a,_,ca=layout(Parameters()); b,_,cb=layout(replace(Parameters(),gap_incidence_deg=.2))
        self.assertGreater((vec(a['BS'].origin)-vec(b['BS'].origin)).Length,.01)
        self.assertLess(ca['bs_reflection_vector_error'],1e-12)
        self.assertLess(cb['bs_reflection_vector_error'],1e-12)

    def test_registered_step_import_and_integrity_rejection(self):
        # Synthetic fixture tests importer only, never installed as a real vendor model.
        root=Path(os.environ.get('LOCALAPPDATA','.'))/'Temp'/'.ansys'/'cq4'/'tests'/uuid.uuid4().hex[:8]
        root.mkdir(parents=True)
        file=root/'SYNTHETIC_TEST_NOT_VENDOR.step'
        cq.exporters.export(cq.Workplane('XY').box(2,3,4),str(file))
        entry={'file':file.name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),
          'manufacturer_url':'https://cadquery.readthedocs.io/','alignment_verified':True,
          'native_to_part_translation_mm':[10,0,0],'native_to_part_rotation_deg':[0,0,0]}
        registry=root/'registry.json'; registry.write_text(json.dumps({'models':{'TEST':entry}}))
        part=Part('TEST','test',cq.Workplane('XY').box(1,1,1).val())
        imported=official_or_proxy('TEST',part,registry)
        self.assertAlmostEqual(imported.shape.Volume(),24)
        self.assertAlmostEqual(imported.shape.Center().x,10)
        entry['sha256']='bad'; registry.write_text(json.dumps({'models':{'TEST':entry}}))
        with self.assertRaises(ValueError): official_or_proxy('TEST',part,registry)

if __name__=='__main__': unittest.main()
