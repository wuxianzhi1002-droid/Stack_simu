"""Engineering inputs. M=catalogue; U=user; D=design; P=unverified proxy.

The catalogue-to-optical-datum offsets that are not published remain P, never M.
No allowance here constitutes a manufacturing or vacuum-safety release.
"""
from dataclasses import dataclass, asdict, replace
import json
from pathlib import Path

REVISION = "v003"
ASSEMBLY_NUMBER = "FS-RF-ASM-001"

@dataclass(frozen=True)
class Parameters:
    gap_mm: float = 0.100                         # B: geometric RF to PR
    gap_incidence_deg: float = 0.1               # B: inside near-vacuum gap
    rf_diameter_mm: float = 25.4                 # M: 10Q20-NL
    rf_center_thickness_mm: float = 6.1          # P: catalogue thickness datum unknown
    rf_wedge_deg: float = 0.5                    # M nominal, not cavity tilt
    layout_fused_silica_index: float = 1.47      # D: one-wavelength layout only
    wafer_diameter_mm: float = 300.0             # U
    wafer_proxy_thickness_mm: float = 0.775     # P: not a known sample thickness
    illumination_diameter_mm: float = 4.0
    field_stop_diameter_mm: float = 0.050
    receive_object_na: float = 0.0125
    m1_efl_mm: float = 203.2                     # M: 50332AL
    m2_efl_mm: float = 203.2                     # M: 50332AL
    m3_efl_mm: float = 50.8                      # M: 50329AL
    oap_diameter_mm: float = 38.1                # M
    oap_back_from_optical_center_mm: float = 20.32  # P: datum mapping still unverified
    oap_mount_pcd_mm: float = 22.225             # M: 0.875 inch
    oap_thread_proxy_diameter_mm: float = 2.8448 # M: 4-40 major diameter; no helix
    oap_thread_depth_mm: float = 6.35            # M: minimum drawing depth
    oap_mount_clocking_deg: float = 90.0         # P: holes vs optical off-axis direction
    upa_thickness_mm: float = 12.7               # M
    upa_envelope_diameter_mm: float = 50.8       # P: circumscribed envelope, not full profile
    upa_clearance_hole_mm: float = 3.2           # D: proxy clearance, not vendor tolerance
    upa_post_thread_depth_mm: float = 7.6        # M
    m4_proxy_diameter_mm: float = 4.0
    m4_clearance_mm: float = 4.5                 # D custom
    m6_clearance_mm: float = 6.6                 # D custom
    rf_cell_inner_diameter_mm: float = 26.2     # D
    rf_cell_outer_diameter_mm: float = 50.0     # D
    rf_cell_bottom_z_mm: float = 0.8            # D: entirely above RF plane
    rf_cell_height_mm: float = 8.0
    rf_hanger_radius_mm: float = 36.0
    rf_ear_width_mm: float = 12.0
    rf_ear_thickness_mm: float = 4.0
    rf_contact_z_mm: float = 3.0
    rf_contact_pad_diameter_mm: float = 3.0
    rf_contact_pad_length_mm: float = 3.0
    hanger_diameter_mm: float = 8.0
    chamber_inner_diameter_mm: float = 340.0    # D, not pressure validated
    chamber_wall_mm: float = 10.0
    chamber_bottom_z_mm: float = -55.0
    chamber_floor_mm: float = 10.0
    chamber_lid_bottom_z_mm: float = 65.0
    chamber_lid_thickness_mm: float = 10.0
    chamber_flange_width_mm: float = 18.0
    chamber_lid_bolt_count: int = 12
    chamber_lid_bolt_clearance_mm: float = 6.6
    chamber_pump_bore_mm: float = 25.0
    chamber_gauge_bore_mm: float = 16.0
    viewport_flange_diameter_mm: float = 69.85  # M: VPZL-275DU
    viewport_clear_diameter_mm: float = 35.6    # M
    viewport_glass_thickness_mm: float = 3.2    # M
    viewport_proxy_flange_thickness_mm: float = 10.0 # P
    viewport_proxy_glass_inset_mm: float = 3.0       # P
    bs_center_z_mm: float = 130.0             # D
    illumination_m1_to_bs_mm: float = 190.0   # D
    source_width_mm: float = 83.0             # M
    source_height_mm: float = 83.0            # M
    source_depth_mm: float = 92.0             # M
    source_proxy_front_from_focus_mm: float = 20.1  # P: not true optical datum certificate
    aperture_housing_diameter_mm: float = 30.5 # M: K1
    aperture_proxy_housing_length_mm: float = 6.0   # P
    aperture_foil_thickness_mm: float = 0.050  # M
    sm1_major_diameter_mm: float = 26.289       # M: 1.035 inch
    shutter_diameter_mm: float = 25.4
    shutter_thickness_mm: float = 7.3
    shutter_aperture_mm: float = 6.4
    lmr_optic_diameter_mm: float = 25.4
    lmr_clear_diameter_mm: float = 22.9
    lmr_max_optic_thickness_mm: float = 7.1
    lmr_base_to_axis_mm: float = 22.1
    lmr_proxy_outer_diameter_mm: float = 34.0   # P
    lmr_proxy_depth_mm: float = 10.0           # P
    iris_proxy_diameter_mm: float = 35.5       # P: not frozen drawing
    iris_proxy_depth_mm: float = 12.0         # P
    spectrometer_width_mm: float = 200.0      # M: excluding detector
    spectrometer_height_mm: float = 232.0     # M
    spectrometer_length_mm: float = 438.0     # M
    spectrometer_proxy_front_setback_mm: float = 35.0 # P: entrance plane datum unknown
    detector_keepout_mm: tuple = (160.0,160.0,120.0)  # P: reservation only
    base_length_mm: float = 1000.0
    base_width_mm: float = 1050.0
    base_thickness_mm: float = 20.0
    base_center_xy_mm: tuple = (120.0,140.0)
    base_top_z_mm: float = -90.0
    pedestal_foot_size_mm: float = 44.0
    pedestal_foot_thickness_mm: float = 8.0
    pedestal_post_radius_mm: float = 8.0
    support_plate_thickness_mm: float = 6.0
    support_plate_width_mm: float = 60.0
    support_plate_depth_mm: float = 55.0
    cantilever_width_mm: float = 18.0
    source_controller_dimensions_mm: tuple = (112.0,301.0,108.0)
    shutter_controller_proxy_dimensions_mm: tuple = (70.0,100.0,40.0)
    camera_envelope_mm: tuple = (29.0,48.2,29.0)
    monitor_envelope_mm: tuple = (44.5,33.5,44.5)
    pump_envelope_mm: tuple = (432.0,282.0,302.0)
    gauge_proxy_envelope_mm: tuple = (50.0,50.0,100.0)
    source_controller_position_mm: tuple = (-260.0,290.0,-84.0)
    shutter_controller_position_mm: tuple = (-120.0,300.0,-84.0)
    camera_park_position_mm: tuple = (-240.0,470.0,-84.0)
    monitor_park_position_mm: tuple = (-150.0,470.0,-84.0)
    pump_park_position_mm: tuple = (650.0,-320.0,-90.0)
    gauge_park_position_mm: tuple = (0.0,240.0,-84.0)
    detector_reservation_position_mm: tuple = (510.0,440.0,100.0)
    receive_ap_support_y_mm: float = -250.0
    support_anchor_x_mm: tuple = (300.0,-300.0,500.0,-240.0,-240.0,-300.0,480.0)
    thread_pitch_4_40_mm: float = 0.635
    preview_ray_radius_mm: float = 0.35        # display only; NOT optical beam diameter
    collision_volume_tolerance_mm3: float = 1e-5

    def validate(self):
        for name in ("gap_mm", "rf_diameter_mm", "wafer_diameter_mm", "m1_efl_mm", "m2_efl_mm", "m3_efl_mm"):
            if getattr(self,name) <= 0: raise ValueError(f"{name} must be positive")
        if self.rf_cell_bottom_z_mm <= 0: raise ValueError("RF cell must stay above RF datum")
        if self.rf_cell_inner_diameter_mm <= self.rf_diameter_mm: raise ValueError("RF cell radial interference")
        if self.chamber_inner_diameter_mm <= self.wafer_diameter_mm: raise ValueError("wafer does not fit")
        if self.rf_center_thickness_mm <= self.rf_diameter_mm/2*__import__('math').tan(__import__('math').radians(self.rf_wedge_deg)):
            raise ValueError("RF wedge has nonpositive edge thickness")
        return self

    @property
    def receive_magnification(self): return self.m3_efl_mm/self.m2_efl_mm
    @property
    def roi_diameter_mm(self): return self.field_stop_diameter_mm/self.receive_magnification
    @property
    def receive_pupil_mm(self): return 2*self.m2_efl_mm*self.receive_object_na

def load_parameters(overrides=None):
    p=Parameters()
    if overrides:
        values=json.loads(Path(overrides).read_text(encoding='utf-8-sig'))
        p=replace(p,**values)  # Unknown names deliberately fail, never silently ignored.
    return p.validate()

PROXY_WARNINGS = {
 'OAP_DATUM':'Back-to-optical-centre and clocking mapping unverified; known mounting PCD is preserved.',
 'RF_THICKNESS':'6.1 mm treated as centre thickness for proxy only; manufacturer thickness datum pending.',
 'WAFER':'0.775 mm is only a sample envelope assumption; no chuck, clamp, loading or XY system.',
 'VACUUM':'Chamber dimensions are concept design; seals, stress, buckling, feedthroughs and pressure safety NOT released.',
 'VIEWPORT':'Only flange diameter, clear aperture and glass thickness verified; CF knife edge/bolt pattern intentionally omitted.',
 'SOURCE':'Lamp envelope known; focus-to-body and mounting footprint unverified. No guessed mounting holes.',
 'SPECTROMETER':'Envelope excludes CCD; free-space input and slit-to-body offsets unverified. No claim of optical coupling closure.',
 'THREADS':'Threads represented by nominal cylindrical bores and explicit thread metadata, not helical manufacture geometry.',
 'LAYOUT':'Central rays at assumed n=1.47 only; M2 reduced distance is paraxial. No broadband aberration or TMM validation.',
 'PROXY_SUPPORT':'Commercial supports and instrument trays are concept interfaces, not vendor-approved footprints.',
}
