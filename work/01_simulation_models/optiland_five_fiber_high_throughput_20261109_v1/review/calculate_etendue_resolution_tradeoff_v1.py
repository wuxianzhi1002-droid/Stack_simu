from pathlib import Path
import json,hashlib,platform,sys,numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[4];R=Path(__file__).resolve().parent
S=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a/effective_config_v2.json';j=json.loads(S.read_text());p=j['spectral_system'];a=np.deg2rad(p['blaze_deg']);g=np.deg2rad(p['gamma_deg']);d=1/p['line_density_per_mm'];si=np.array([-np.sin(a)*np.cos(g),np.sin(g),-np.cos(a)*np.cos(g)]);ai=np.array([-np.cos(a),0,np.sin(a)]);ci=np.cross(si,ai);ci/=np.linalg.norm(ci);th=np.deg2rad(-15);Q=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]);basis=np.column_stack([ai,ci])@Q
NA=.22;diam=.2;A=np.pi*(diam/2)**2;G_one=A*np.pi*NA**2;K=2e6*d*np.sin(a)*np.cos(g);orders=[]
for m in range(44,132):
 lo=max(200,K/(m+.5));hi=min(600,K/(m-.5));orders.extend((m,float(wl)) for wl in np.linspace(lo,hi,17))

def gradient(l,m,source,fc,M):
 # Ideal collimator direction model only, frozen entrance rotation applied exactly once.
 v=si+basis@source*M/fc;vin=v/np.linalg.norm(v);Jin=(np.eye(3)-np.outer(vin,vin))@basis*M/(fc*np.linalg.norm(v));x=vin[0]+m*l*1e-6/d;y=vin[1];z=np.sqrt(1-x*x-y*y);Jout=np.array([[1,0],[0,1],[-x/z,-y/z]]);der_l=Jout[:,0]*m*1e-6/d;der_s=Jout@Jin[:2];lamgrad=der_l@der_s/(der_l@der_l);return lamgrad

def acceptance(fc,D,M):
 ni_sin=min(D/(2*fc),1.);ni_tan=(D/2)/np.hypot(fc,D/2);return dict(image_NA_sine_condition=ni_sin,image_NA_thin_lens_cone=ni_tan,source_NA_sine_condition=min(M*ni_sin,NA),source_NA_thin_lens_cone=min(M*ni_tan,NA),angular_fraction_sine_condition=min((M*ni_sin/NA)**2,1),angular_fraction_thin_lens_cone=min((M*ni_tan/NA)**2,1))
rows=[];profiles=[]
for tag,M,fc,D in [('old',.1,300,25),('no_compression_same_size',1,300,25),('wide_fast_short',1,300,105),('large_1800_750',1,1800,750),('large_2400_1000',1,2400,1000)]:
 vals=[]
 for m,l in orders:
  for center in np.arange(-2,3)*.8:
   gg=gradient(l,m,np.array([center,0.]),fc,M);span=diam*np.linalg.norm(gg);vals.append((l,m,center,span,span*np.sqrt(3)/2))
 vals=np.array(vals);k=int(np.argmax(vals[:,4]));ac=acceptance(fc,D,M);row=dict(candidate=tag,M=M,f_col_mm=fc,beam_diameter_mm=D,**ac,max_projected_core_FWHM_nm=float(vals[k,4]),full_core_diameter_spectral_span_at_worst_nm=float(vals[k,3]),worst_wavelength_nm=float(vals[k,0]),worst_order=int(vals[k,1]),worst_physical_fiber_center_du_mm=float(vals[k,2]),illuminated_grating_ellipse_long_axis_mm=D/abs(si[2]),grating_diffraction_R_at_600nm=44*(D/abs(si[2]))/d,grating_diffraction_Rayleigh_delta_600nm=600/(44*(D/abs(si[2]))/d));rows.append(row);profiles.append((tag,vals));print(json.dumps(row),flush=True)
thresholds=[]
for eta in [.6,.75,.8,.9,1.]:
 na=NA*np.sqrt(eta);theta=np.arcsin(na);thresholds.append(dict(target_angular_fraction=eta,source_NA_min=na,half_angle_deg=float(np.rad2deg(theta)),minimum_isotropic_M_in_air=na,diameter_per_f_sine_condition=2*na,diameter_per_f_thin_lens_cone=2*np.tan(theta)))
# Quantify the ideal full-band source-spread bounds independently of aperture sizes.
base=profiles[1][1];coef=float(base[:,4].max()*300);minimum_f=coef/.04
scan=[]
for blaze in [46,63.43494882,75.96375653]:
 alpha=np.deg2rad(blaze);fc_min=600*diam*np.sqrt(3)/2/(2*np.tan(alpha)*.025);NA80=NA*np.sqrt(.8);beam=2*fc_min*np.tan(np.arcsin(NA80));scan.append(dict(blaze_deg=blaze,source_FWHM_budget_nm=.025,fcol_required_mm_near_Littrow=fc_min,beam_diameter_mm_80pct_thin_lens=beam,grating_footprint_long_mm_near_Littrow=beam/np.cos(alpha),scope='2D Littrow comparison only; reselect orders and physically redesign; not current 3D native optical model'))
out=dict(task_id='TASK_OPTILAND_FIVE_FIBER_HIGH_THROUGHPUT_20261109_03A',inputs=dict(source=str(S.relative_to(ROOT)).replace('\\','/'),sha256=hashlib.sha256(S.read_bytes()).hexdigest(),fiber_count=5,core_diameter_mm=diam,outer_diameter_mm=.4,NA=NA,pitch_mm=.8,minus15deg_once=True),model='Projected angular LSF of uniform circular incoherent core at native grating-output direction, ideal collimator; exact first-order 3D Jacobian. No prism/camera/wavefront/physical collimator has been constructed in this calculation.',etendue_mm2_sr_per_fiber=G_one,etendue_mm2_sr_five=5*G_one,required_60pct_etendue_mm2_sr_five=.6*5*G_one,old_M0p1_absolute_air_angular_fraction_bound=(.1/NA)**2,thresholds=thresholds,candidates=rows,minimum_fcol_M1_for_projected_core_FWHM_0p04_mm=minimum_f,high_blaze_comparison_not_current_prescription=scan,limits=['Uniform radiance across entire NA disk and circular core assumed; actual near/far-field measurements required.','60% means angular/geometric photon throughput relative to full fiber emission, not QE-weighted electrons or unknown grating/coating efficiency.','FWHM is marginal projection along the wavelength angular tangent; a real 2D extraction and cross-disperser can change the instrumental LSF.','Thin-lens and sine-condition diameters are sizing estimates, not verification of an OAP acceptance cone.','No all-band geometric CCD throughput or instrumental FWHM qualification.'],environment=dict(python=platform.python_version(),numpy=np.__version__))
(R/'etendue_resolution_tradeoff_v1.json').write_text(json.dumps(out,indent=2),encoding='utf8')
fig,ax=plt.subplots(1,2,figsize=(11,4.6),dpi=180)
M=.1;NAi=np.linspace(0,1,400);ax[0].plot(NAi,100*np.minimum((M*NAi/NA)**2,1),label='M=0.1');ax[0].plot(NAi,100*np.minimum((NAi/NA)**2,1),label='M=1');ax[0].axhline(60,ls='--',color='k',label='60% target');ax[0].set(xlabel='Image-side acceptance NA (air)',ylabel='Angular fraction of full NA=0.22 input (%)',title='Uniform-radiance invariant limit',ylim=(0,105));ax[0].legend();ax[0].grid(alpha=.2)
for tag,vals in profiles:
 if tag not in ['no_compression_same_size','large_1800_750','large_2400_1000']:continue
 unique=np.unique(vals[:,0]);mx=np.array([vals[vals[:,0]==x,4].max() for x in unique]);ax[1].plot(unique,mx,label={'no_compression_same_size':'M=1, fcol=300 mm','large_1800_750':'M=1, fcol=1800 mm','large_2400_1000':'M=1, fcol=2400 mm'}[tag])
ax[1].axhline(.04,ls='--',color='k',label='0.04 nm target');ax[1].set(xlabel='Wavelength (nm)',ylabel='Projected circular-core FWHM (nm)',title='Source-spread estimate only; no PSF/camera');ax[1].legend(fontsize=8);ax[1].grid(alpha=.2);fig.tight_layout();fig.savefig(R/'etendue_resolution_tradeoff_v1.png');plt.close(fig)
