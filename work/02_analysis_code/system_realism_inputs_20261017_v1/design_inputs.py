"""Reproducible paraxial feasibility calculations, NOT a propagated field model."""
from pathlib import Path
import json,math,platform
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_inputs_20261017_v1'
out=OUT/'design_feasibility.json'
if out.exists():raise RuntimeError('Preserve historical design calculation')
oap=[]
for f in [101.6,152.4,203.2]:
    oap.append(dict(focal_length_mm=f,source_FWHM_um=[100,180],
        angular_FWHM_rad=[.100/f,.180/f],
        stopped_beam_diameter_mm=1.,paraxial_accepted_source_half_angle_rad=.5/f,
        status='Ideal single-collimator, source at focus, 1 mm pupil design assumption; not measured source coherence or full vendor assembly'))
data=dict(environment=dict(python=platform.python_version(),platform=platform.platform()),
     source_url='https://www.energetiq.com/eq99x-high-brightness-broadband-light-source',
     oap_url='https://www.energetiq.com/faq',source_NA=.47,oap_candidates=oap,
     receiving_design=dict(architecture='Five UV multimode fibers at a sample-conjugate image, reformatted to a spectrograph slit',
       magnification=1.,fiber_core_um=200.,fiber_NA=.22,object_receive_NA=.0125,
       fiber_url='https://www.thorlabs.com/item/FG200AEA',
       image_relay_stop=dict(focal_length_mm=100.,diameter_mm=2.5),
       airy_first_zero_radius_um=[dict(wavelength_nm=w,radius_um=.61*w/1000/.0125) for w in [200,400,600]],
       status='Candidate only. Requires angular/mode overlap, transmission, FRD, registration, polarization, slit/ILS and crosstalk qualification. No single-mode or ideal-ROI equivalence assumed.'),
     detector_candidate=dict(model='S7031-1006S',spectral_pixels=1024,pixel_um=24.,cross_dispersion_pixels=58,
       spectral_range_nm=[200,1100],read_noise_e_rms_typical=8.,dark_e_per_pixel_s_typical_at_25C=100.,
       url='https://www.hamamatsu.com/us/en/product/optical-sensors/image-sensor/ccd-cmos-nmos-image-sensor/line-sensor/for-spectrophotometry/S7031-1006S.html',
       uniform_200_600_single_frame_nm_per_pixel=400/1024,
       max_uniform_span_nm_at_two_pixels_per_0p02nm_FWHM=1024*.02/2,
       qualification='Cannot support .02 nm full-band simultaneous readout; detector specs do not define ILS. No assumption that dark current applies at cooled temperature.'),
     stage2_release=False,limitations=['Paraxial dimensional feasibility only, not simulation results','Actual RF and splitter complex coating data absent','Physical reception architecture remains a design candidate','No parameters inferred from inversion truth or old recovered estimates'])
out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(data,ensure_ascii=True,indent=2))
