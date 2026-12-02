"""Frozen GH5 cavity fields and integration with the independent coherent receiver."""
import math
import numpy as np
from model import base_cavity, mode_cavity, source_field
from receiver_fourf import DEFAULTS, al_two_mirror_jones, receiver_power, receiver_power_polar, splitter_jones
ROI_CENTERS=np.asarray([[0.,0.],[-250e-6,0.],[250e-6,0.],[0.,-250e-6],[0.,250e-6]],dtype=np.float64)

def coherent_return_field(xp, paths, phase):
    """Sum the 13 cavity return fields coherently; never include the incident reference."""
    paths=xp.asarray(paths,dtype=xp.complex128)
    if paths.ndim!=4 or paths.shape[0]!=13 or paths.shape[1]!=2:
        raise ValueError(f'Expected 13 return fields shaped (13,2,N,N); received {paths.shape}')
    coeff=xp.exp(1j*xp.arange(13,dtype=xp.float64)*phase).astype(xp.complex128)
    return xp.einsum('p,pcyx->cyx',coeff,paths)

def case_definitions():
    cases=[{"id":"A00","kind":"A","fiber_diameter_m":50e-6,"pupil_diameter_m":5.08e-3,"offset_xy_m":[0.,0.],"defocus_m":0.}]
    for d_um in (47,53): cases.append({"id":f"A_D{d_um}","kind":"A","fiber_diameter_m":d_um*1e-6,"pupil_diameter_m":5.08e-3,"offset_xy_m":[0.,0.],"defocus_m":0.})
    for axis in ('X','Y'):
        for sign,label in ((-1,'m'),(1,'p')):
            off=[0.,0.];off[0 if axis=='X' else 1]=sign*1.25e-6
            cases.append({"id":f"A_{axis}{label}","kind":"A","fiber_diameter_m":50e-6,"pupil_diameter_m":5.08e-3,"offset_xy_m":off,"defocus_m":0.})
    for sign,label in ((-1,'m'),(1,'p')): cases.append({"id":f"A_Z{label}","kind":"A","fiber_diameter_m":50e-6,"pupil_diameter_m":5.08e-3,"offset_xy_m":[0.,0.],"defocus_m":sign*50e-6})
    for d_mm,label in ((4.064,'Plo'),(6.096,'Phi')): cases.append({"id":f"A_{label}","kind":"A","fiber_diameter_m":50e-6,"pupil_diameter_m":d_mm*1e-3,"offset_xy_m":[0.,0.],"defocus_m":0.})
    cases.extend([{"id":"B0","kind":"B0"},{"id":"B1","kind":"B1"}])
    return cases

def node_fields(xp,eq,transform,host_envelope,metadata,config,quadrature_order=5):
    """Return source-mode coherent sample fields and independent reference fields."""
    w=float(metadata['wavelength_nm']);base=base_cavity(eq,xp,w,metadata['carrier'],config)
    env_fft=xp.fft.fft2(xp.asarray(host_envelope,dtype=xp.complex128));source=metadata['source_tables']['5']
    if len(source)!=25:raise ValueError('GH5 must contain exactly 25 source positions')
    rows=[]
    for point in source:
        for pol,pw in enumerate(config['source']['polarization_probabilities']):
            field=source_field(xp,base,env_fft,point,pol);c=mode_cavity(base,xp,point['carrier'],field)
            paths=c.paths(returns=12)
            sample=coherent_return_field(xp,paths,c.phi)
            rows.append({'sample_field':sample,'reference_field':c.incident.copy(),'cavity_context':{'x':c.x,'y':c.y,'side':float(c.side),'dx':float(c.dx),'k':float(c.k),'nr':float(c.nr)},'source_weight':float(point['weight']*pw),
                         'source_id':point['id'],'polarization':pol,'carrier':point['carrier'],'n_phase':float(c.nr)})
    return rows

def channel_matrices(xp,wave,case,settings=None):
    al=al_two_mirror_jones(xp,wave,settings)
    if case['kind']=='A':return xp.broadcast_to(al,(5,2,2)).copy()
    return xp.stack([al@splitter_jones(xp,wave,case['kind'],j,settings)[0] for j in range(5)])

def evaluate_a_mode(xp,wave,row,case,dx_m,settings=None,transform=None,disk=None,spatial=None):
    mats=channel_matrices(xp,wave,case,settings)
    kw={'pupil_diameter_m':case['pupil_diameter_m'],'fiber_diameter_m':case['fiber_diameter_m'],
        'image_offset_xy_m':case['offset_xy_m'],'defocus_image_m':case['defocus_m']}
    s=receiver_power(xp,row['sample_field'],wave,dx_m,ROI_CENTERS,channel_jones=mats,settings=settings,n_phase=row['n_phase'],**kw)
    r=receiver_power(xp,row['reference_field'],wave,dx_m,ROI_CENTERS,channel_jones=mats,settings=settings,n_phase=row['n_phase'],**kw)
    if transform is None or disk is None: raise ValueError('Polar receiver dependencies are required')
    pk=dict(settings=settings,spatial=spatial,channel_jones=mats,pupil_diameter_m=case['pupil_diameter_m'],fiber_diameter_m=case['fiber_diameter_m'],image_offset_xy_m=case['offset_xy_m'],defocus_image_m=case['defocus_m'],n_phase=row['n_phase'])
    s['roi_power']=receiver_power_polar(xp,transform,disk,row['cavity_context'],row['sample_field'],wave,ROI_CENTERS,**pk)
    r['roi_power']=receiver_power_polar(xp,transform,disk,row['cavity_context'],row['reference_field'],wave,ROI_CENTERS,**pk)
    return s,r

def evaluate_b_mode(xp,wave,row,kind,dx_m,settings=None,transform=None,disk=None,spatial=None):
    case={'kind':kind};mats=channel_matrices(xp,wave,case,settings)
    s=receiver_power(xp,row['sample_field'],wave,dx_m,ROI_CENTERS,channel_jones=mats,settings=settings,n_phase=row['n_phase'])
    r=receiver_power(xp,row['reference_field'],wave,dx_m,ROI_CENTERS,channel_jones=mats,settings=settings,n_phase=row['n_phase'])
    if transform is None or disk is None: raise ValueError('Polar receiver dependencies are required')
    pk=dict(settings=settings,spatial=spatial,channel_jones=mats,n_phase=row['n_phase'])
    s['roi_power']=receiver_power_polar(xp,transform,disk,row['cavity_context'],row['sample_field'],wave,ROI_CENTERS,**pk)
    r['roi_power']=receiver_power_polar(xp,transform,disk,row['cavity_context'],row['reference_field'],wave,ROI_CENTERS,**pk)
    return {'sample':s['roi_power'],'reference':r['roi_power'],'input_power':s['input_power'],'pupil_power':s['pupil_power']}

def legacy_operator(eq,xp,transform,c,receiver,*,config):
    """Compatibility route to the byte-preserved frozen-v3 raw_receiver."""
    from receiver_port import raw_receiver
    p=config['spatial']
    return raw_receiver(xp,transform,eq.disk,c,c.paths(returns=12),receiver,
       pupil_radial=p['pupil_radial'],pupil_azimuthal=p['pupil_azimuthal'],
       roi_radial=p['roi_radial'],roi_azimuthal=p['roi_azimuthal'],roi_diameter_m=p['roi_diameter_m'],
       roi_centers_m=tuple(map(tuple,p['roi_centers_m'])),focus_depth_m=0.)
