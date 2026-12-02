from pathlib import Path
import json, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path.cwd()
TASK=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1'
EX=TASK/'executor'
AUDIT1=EX/'checkpoints/power_metadata_layout_audit_v1.json'
AUDIT2=EX/'checkpoints/power_metadata_layout_audit_v2.json'
CAL=EX/'calibration/dense_track_calibration_v1.npz'
FRAME=EX/'raw/ccd_science0025_v2_simultaneous_frame.npz'
MARGIN_PX=24

v1=json.loads(AUDIT1.read_text(encoding='utf-8'))
z=np.load(CAL)
cent=z['centroid_uv_mm']
cent_min=cent.min(axis=(0,1)).astype(float).tolist()
cent_max=cent.max(axis=(0,1)).astype(float).tolist()
frame_npz=np.load(FRAME)
img=frame_npz['geometric_W_per_pixel']
ny,nx=img.shape
ys,xs=np.nonzero(img)
if len(xs)==0:
    raise RuntimeError('science CCD frame has no nonzero pixels; refuse to fabricate a crop')
x0=max(0,int(xs.min())-MARGIN_PX); x1=min(nx,int(xs.max())+1+MARGIN_PX)
y0=max(0,int(ys.min())-MARGIN_PX); y1=min(ny,int(ys.max())+1+MARGIN_PX)
pitch=float(json.loads((TASK/'dispatch/frozen_baseline_v1.json').read_text(encoding='utf-8'))['detector']['pixel_um'])/1000
fig,ax=plt.subplots(figsize=(12,8))
view=np.log10(np.maximum(img[y0:y1,x0:x1].astype(np.float64),1e-30))
im=ax.imshow(view,origin='lower',extent=[(x0-nx/2)*pitch,(x1-nx/2)*pitch,(y0-ny/2)*pitch,(y1-ny/2)*pitch],aspect='auto',cmap='magma')
ax.set_xlabel('Detector-local u (mm)'); ax.set_ylabel('Detector-local v (mm)')
ax.set_title('Science 0.0025 nm CCD crop: nonzero-pixel bounding box + 24 px margin; log10 W/pixel')
fig.colorbar(im,ax=ax,label='log10 W/pixel'); fig.tight_layout()
crop=EX/'figures/ccd_science0025_v2_track_crop_v2.png'
fig.savefig(crop,dpi=180); plt.close(fig)

# Mark the original report as deprecated while retaining its original erroneous coordinates and all other content.
v1['status']='DEPRECATED_METADATA_COORDINATE_ERROR'
v1['deprecated_by']='power_metadata_layout_audit_v2.json'
v1['deprecation_note']='The former sampled_track_bounds_uv_mm values were copied from a baseline estimate and are not the measured CCD centroid range; they conflict with the CCD half-width. Do not use them to define CCD crops.'
AUDIT1.write_text(json.dumps(v1,indent=2,ensure_ascii=False),encoding='utf-8')

v2=dict(v1)
v2.pop('deprecated_by',None); v2.pop('deprecation_note',None); v2.pop('sampled_track_bounds_uv_mm',None)
v2['status']='CURRENT_AUDIT'
v2['supersedes']='power_metadata_layout_audit_v1.json'
v2['layout_reference']={
 'baseline':'dispatch/frozen_baseline_v1.json',
 'detector_center_mm':json.loads((TASK/'dispatch/frozen_baseline_v1.json').read_text(encoding='utf-8'))['detector']['center_design_mm'],
 'detector_normal':json.loads((TASK/'dispatch/frozen_baseline_v1.json').read_text(encoding='utf-8'))['detector']['normal_design'],
 'detector_pixels_xy':json.loads((TASK/'dispatch/frozen_baseline_v1.json').read_text(encoding='utf-8'))['detector']['pixels'],
 'pixel_um':json.loads((TASK/'dispatch/frozen_baseline_v1.json').read_text(encoding='utf-8'))['detector']['pixel_um'],
 'physical_extent_uv_mm':json.loads((TASK/'dispatch/frozen_baseline_v1.json').read_text(encoding='utf-8'))['detector']['physical_extent_u_v_mm'],
 'centroid_uv_mm_source':'calibration/dense_track_calibration_v1.npz:centroid_uv_mm',
 'centroid_uv_mm_shape':list(cent.shape),
 'centroid_range_min_uv_mm':cent_min,
 'centroid_range_max_uv_mm':cent_max,
 'range_semantics':'min/max of the 440 x 17 calibrated CCD centroid curves only; not the full beam footprint or beam-edge extent.'
}
v2['crop_source']='raw/ccd_science0025_v2_simultaneous_frame.npz:geometric_W_per_pixel'
v2['crop_pixel_bbox_xy_inclusive']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
v2['crop_margin_pixels_each_side']=MARGIN_PX
v2['crop_output']='figures/ccd_science0025_v2_track_crop_v2.png'
v2['original_v1_coordinates_retained_in_deprecated_file']=True
AUDIT2.write_text(json.dumps(v2,indent=2,ensure_ascii=False),encoding='utf-8')

repro=EX/'REPRODUCE.md'
s=repro.read_text(encoding='utf-8')
s += '\n\n## Archive-only correction (2026-11-10)\n\n- `power_metadata_layout_audit_v1.json` is retained and marked deprecated: its former `sampled_track_bounds_uv_mm` values were not CCD centroid coordinates and conflict with the detector half-width. Use `power_metadata_layout_audit_v2.json`, derived from all `centroid_uv_mm` values in `calibration/dense_track_calibration_v1.npz` (440 curves x 17 nodes); these are centroid extrema, not full-beam edges.\n- `figures/ccd_science0025_v2_track_crop_v2.png` is post-processing only: it crops the unchanged fine science frame to the raw nonzero-pixel bounding box plus 24 pixels per side. No CCD pixels were modified, and no rendering, flat, extraction, or optical computation was run for this correction.\n- The independent-flat NPZ `source_psd_W_per_nm` metadata defect remains documented in audit v2; its original NPZ is preserved, and the run checkpoint remains the authority for the actual 1e-12 W/nm/fiber setting.\n'
repro.write_text(s,encoding='utf-8')
state=EX/'TASK_STATE.md'
s=state.read_text(encoding='utf-8')
s += '\n\n## Archive-only correction\n- Corrected the audit coordinate source using the saved 440 x 17 `centroid_uv_mm` array. Its min/max are recorded in `power_metadata_layout_audit_v2.json` and refer to centroid curves, not beam edges. Audit v1 remains intact in content and is marked deprecated due to the incorrect prior bounds.\n- Regenerated only the CCD crop from the unchanged fine frame nonzero-pixel bbox plus 24 px margin. No optical, render, flat, or extraction computation ran; all spectrum CSVs remain unchanged. The independent-flat NPZ source-PSD metadata defect remains explicitly documented.\n'
state.write_text(s,encoding='utf-8')

# Deterministic SHA256 inventory of executor files plus frozen task inputs; manifest excludes itself.
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
 return h.hexdigest()
manifest=EX/'checkpoints/final_manifest_v3.json'
items=[]
for p in sorted(EX.rglob('*')):
 if p.is_file() and '__pycache__' not in p.parts and p!=manifest:
  items.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
for rel in ['work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/dispatch/frozen_baseline_v1.json','work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/dispatch/frozen_inputs_v1.json','wiki/01_Projects/Optiland_Five_Fiber_Spectrum_Review_20261110/prompts/STAGE4_FIVE_FIBER_SPECTRUM.md']:
 p=ROOT/rel; items.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
items.sort(key=lambda x:x['path'])
manifest.write_text(json.dumps({'task_id':'TASK_OPTILAND_FIVE_FIBER_SPECTRUM_20261110_04','scope':'archive-only centroid-bound and crop correction; scientific results unchanged','hash_algorithm':'SHA256','manifest_excludes_itself':True,'artifact_count':len(items),'artifacts':items},indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({'audit_v2':str(AUDIT2),'centroid_shape':cent.shape,'centroid_min':cent_min,'centroid_max':cent_max,'raw_nonzero_bbox_xy_inclusive':[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],'crop_bbox_xy_exclusive':[x0,y0,x1,y1],'margin_px':MARGIN_PX,'crop':str(crop),'manifest':str(manifest),'manifest_count':len(items)},ensure_ascii=False))
