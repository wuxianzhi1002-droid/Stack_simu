"""Deterministic assembly using named datum frames, never face-number constraints."""
from dataclasses import dataclass,field
import math
import cadquery as cq
from .parameters import REVISION,ASSEMBLY_NUMBER,PROXY_WARNINGS
from .core import Part,Frame,xyz,vec,unit,along_axis,cylinder,polar
from .layout import layout
from .parts import base_plate,rf_cell,rf_contact_pad,hanger_post,vacuum_body,vacuum_lid,pedestal,support_plate,entrance_adapter,cantilever
from .vendor_models import optics,oap,envelopes
from .vendor_models.loader import official_or_proxy

@dataclass
class Instance:
    name:str
    part:Part
    pose:Frame
    group:str
    def shape(self): return self.part.shape.moved(self.pose.location())
    def world_frames(self): return {k:self.pose.compose(v) for k,v in self.part.frames.items()}

@dataclass
class Model:
    instances:list=field(default_factory=list)
    paths:dict=field(default_factory=dict)
    layout_checks:dict=field(default_factory=dict)
    warnings:dict=field(default_factory=lambda:dict(PROXY_WARNINGS))
    def add(self,name,part,pose=Frame(),group='structure'):
        if any(i.name==name for i in self.instances): raise ValueError('duplicate instance name')
        self.instances.append(Instance(name,part,pose,group)); return self.instances[-1]
    def get(self,name): return next(i for i in self.instances if i.name==name)
    def cadquery(self,groups=None):
        a=cq.Assembly(name=f'{ASSEMBLY_NUMBER}__{REVISION}')
        sub={}
        for i in self.instances:
            if groups is not None and i.group not in groups: continue
            if i.group not in sub: sub[i.group]=cq.Assembly(name=i.group)
            sub[i.group].add(i.part.shape,name=f'{i.name}__{i.part.number}__{i.part.revision}',
                              loc=i.pose.location(),color=cq.Color(*i.part.color),
                              metadata={'evidence':i.part.evidence,'notes':i.part.notes})
        for group in sub.values(): a.add(group)
        return a

def build_assembly(p,registry_path=None):
    p.validate(); m=Model(); poses,m.paths,m.layout_checks=layout(p)
    def vendor(id,part): return official_or_proxy(id,part,registry_path)
    m.add('RF',vendor('RF-A',optics.reference_flat(p)),group='measurement_head')
    wafer=Part('SAMPLE-300MM-ENVELOPE',REVISION,cylinder(p.wafer_diameter_mm,p.wafer_proxy_thickness_mm,(0,0,-p.wafer_proxy_thickness_mm)),
               {'top':Frame()},'sample_envelope_assumption',['No chuck or loading design. Thickness proxy only.'],(.18,.23,.3,1),'sample')
    m.add('WAFER',wafer,Frame((0,0,-p.gap_mm)),group='measurement_head')
    cell=m.add('RF_CELL',rf_cell.build(p),group='measurement_head')
    for j,a in enumerate((0,120,240),1):
        contact=cell.part.frames[f'radial_clamp_{j}']
        m.add(f'RF_PAD_{j}',rf_contact_pad.build(p),contact,'measurement_head')
        top=cell.part.frames[f'hanger_{j}'].origin
        m.add(f'RF_HANGER_{j}',hanger_post.build(p,p.chamber_lid_bottom_z_mm-top[2]),Frame(top),'measurement_head')
    m.add('CHAMBER',vacuum_body.build(p),group='vacuum')
    m.add('LID',vacuum_lid.build(p),Frame((0,0,p.chamber_lid_bottom_z_mm)),'vacuum')
    flange,glass=optics.viewport(p)
    flange_pose=Frame((0,0,p.chamber_lid_bottom_z_mm+p.chamber_lid_thickness_mm))
    m.add('VIEWPORT_FLANGE',vendor('VP-A',flange),flange_pose,'vacuum')
    m.add('VIEWPORT_GLASS',glass,flange_pose.compose(flange.frames['glass_lower']),'vacuum')
    for name,id,efl,model in [('M1','M1-A',p.m1_efl_mm,'50332AL'),('M2','M2-A',p.m2_efl_mm,'50332AL'),('M3','M3-A',p.m3_efl_mm,'50329AL')]:
        mirror=vendor(id,oap.build(p,efl,model)); inst=m.add(name,mirror,poses[name],'optics')
        m.add(f'{name}_UPA',vendor('OAP-MNT',oap.adapter(p)),inst.world_frames()['back'],'optics')
    m.add('SOURCE',vendor('SRC-A',envelopes.source(p)),poses['SOURCE'],'instruments')
    m.add('BS',vendor('BS-A',optics.reference_flat(p)),poses['BS'],'optics')
    # The lens mount's retaining lip lies behind the optic; reverse local axis.
    bs_back=poses['BS'].compose(Frame((0,0,p.rf_center_thickness_mm+1),(1,0,0),(0,0,-1),'proxy'))
    m.add('BS_MOUNT',vendor('BS-MNT',optics.lmr(p)),bs_back,'optics')
    m.add('ILLUM_AP',vendor('AP-A',optics.aperture(p,p.illumination_diameter_mm,'P4000K1')),poses['ILLUM_AP'],'optics')
    m.add('SHUTTER',vendor('SH-A',optics.shutter(p)),poses['SHUTTER'],'optics')
    m.add('RECEIVE_AP',vendor('RX-AP',optics.aperture(p,p.receive_pupil_mm,'SM1D12',True)),poses['RECEIVE_AP'],'optics')
    m.add('FIELD_STOP',vendor('FS-A',optics.aperture(p,p.field_stop_diameter_mm,'P50K1')),poses['FIELD_STOP'],'optics')
    m.add('ENTRANCE_ADAPTER',entrance_adapter.build(p),poses['FIELD_STOP'],'unresolved_interfaces')
    m.add('SPECTROMETER',vendor('SP-A',envelopes.spectrometer(p)),poses['FIELD_STOP'],'instruments')
    # Catalogue detector is unspecified: keepout is not represented as an actual detector.
    m.add('CCD_RESERVATION',envelopes.equipment('RESERVATION-CCD',p.detector_keepout_mm,['Unverified keepout, not a selected camera.']),
          Frame(p.detector_reservation_position_mm),'unresolved_interfaces')
    m.add('SOURCE_CONTROLLER',envelopes.equipment('VENDOR-EQ99X-CONTROLLER',p.source_controller_dimensions_mm,['Catalogue H108 W112 D301; mounting/cable locations omitted.']),Frame(p.source_controller_position_mm),'parked_accessories')
    m.add('SHUTTER_CONTROLLER',envelopes.equipment('RESERVATION-SC22',p.shutter_controller_proxy_dimensions_mm,['UNKNOWN envelope explicitly reserved; not vendor dimensions.']),Frame(p.shutter_controller_position_mm),'parked_accessories')
    m.add('CAMERA',envelopes.equipment('VENDOR-ACA1920-40UM',p.camera_envelope_mm,['Catalogue envelope; diagnostic relay absent, parked.']),Frame(p.camera_park_position_mm),'parked_accessories')
    m.add('MONITOR',envelopes.equipment('VENDOR-918D-UV-OD3R-ENVELOPE',p.monitor_envelope_mm,['Bounding box of cylindrical detector; parked, no invented optical tap.']),Frame(p.monitor_park_position_mm),'parked_accessories')
    m.add('PUMP',vendor('PUMP-A',envelopes.equipment('VENDOR-NXDS6I-A73501983',p.pump_envelope_mm,['Separate floor-mounted envelope; hoses and KF flange datums unknown.'])),Frame(p.pump_park_position_mm),'off_table_equipment')
    m.add('GAUGE_RESERVATION',envelopes.equipment('RESERVATION-PSG500',p.gauge_proxy_envelope_mm,['UNKNOWN envelope; pressure port known KF16 only.']),Frame(p.gauge_park_position_mm),'parked_accessories')

    base_points=[]
    def post(name,x,y,top):
        h=top-p.base_top_z_mm
        inst=m.add(f'POST_{name}',pedestal.build(p,h,name),Frame((x,y,p.base_top_z_mm)),'supports')
        for key,f in inst.world_frames().items():
            if key.startswith('mount_'): base_points.append((f.origin[0]-p.base_center_xy_mm[0],f.origin[1]-p.base_center_xy_mm[1]))
    # Known envelopes plus provisional carrier surfaces; no guessed vendor holes.
    names=('M1_UPA','M2_UPA','M3_UPA','BS_MOUNT','ILLUM_AP','SHUTTER','FIELD_STOP')
    for name,anchor in zip(names,p.support_anchor_x_mm):
        bb=m.get(name).shape().BoundingBox()
        x=(bb.xmin+bb.xmax)/2; y=(bb.ymin+bb.ymax)/2; top=bb.zmin
        if name=='FIELD_STOP': top=min(top,m.get('ENTRANCE_ADAPTER').shape().BoundingBox().zmin)
        arm=cantilever.build(p,x-anchor,name)
        m.add(f'ARM_{name}',arm,Frame((anchor,y,top)),'supports')
        post(name,anchor,y,top-p.support_plate_thickness_mm)
    bb=m.get('RECEIVE_AP').shape().BoundingBox()
    x=(bb.xmin+bb.xmax)/2; y=(bb.ymin+bb.ymax)/2
    m.add('ARM_RECEIVE_AP',cantilever.build(p,y-p.receive_ap_support_y_mm,'RECEIVE_AP'),
          Frame((x,p.receive_ap_support_y_mm,bb.zmin),(0,1,0),(0,0,1)),'supports')
    post('RECEIVE_AP',x,p.receive_ap_support_y_mm,bb.zmin-p.support_plate_thickness_mm)
    for name in ('SOURCE','SPECTROMETER'):
        bb=m.get(name).shape().BoundingBox(); x=(bb.xmin+bb.xmax)/2; y=(bb.ymin+bb.ymax)/2; top=bb.zmin
        shelf=support_plate.build(p,bb.xlen+12,bb.ylen+12,name,[(0,sign*bb.ylen*.30) for sign in (-1,1)])
        m.add(f'SHELF_{name}',shelf,Frame((x,y,top)),'supports')
        for sign in (-1,1): post(f'{name}_{sign}',x,y+sign*bb.ylen*.30,top-p.support_plate_thickness_mm)
    for a in (45,135,225,315):
        x,y,_=polar(p.chamber_inner_diameter_mm/2+p.chamber_wall_mm/2,a)
        post(f'VAC_{a}',x,y,p.chamber_bottom_z_mm)
    m.add('BASE',base_plate.build(p,base_points),Frame((*p.base_center_xy_mm,p.base_top_z_mm)),'base')
    return m
