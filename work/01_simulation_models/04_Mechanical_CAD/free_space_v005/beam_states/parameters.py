"""mm / degrees. M=catalogue; D=design; P=unconfirmed functional proxy."""
from dataclasses import dataclass

@dataclass(frozen=True)
class BeamParameters:
    source_fwhm_short_mm: float = .100  # M EQ99X, contour not a hard source edge
    source_fwhm_long_mm: float = .180
    illumination_radius_mm: float = 2.0
    roi_radius_mm: float = .100
    wavelength_reference_nm: float = 400.0
    external_index: float = 1.47  # P inherited v003 chief-ray layout, fixed-index geometry
    pupil_samples: int = 16
    line_radius_mm: float = .045  # display only
    acceptance_opacity: float = .12
    illumination_opacity: float = .32
    spec_focal_length_mm: float = 400.0  # M
    spec_f_number: float = 10.0  # M acceptance, not assumed actual beam filling
    spec_slit_width_mm: float = .050  # M
    spec_slit_height_mm: float = .050  # P square functional aperture
    ccd_active_width_mm: float = 27.6  # M current Setup 3 webpage
    ccd_active_height_mm: float = 27.6  # M
    ccd_pixels_x: int = 2048  # M
    ccd_pixels_y: int = 2048  # M
    ccd_proxy_thickness_mm: float = .5  # P no camera model specified
    spec_fold_z_mm: float = 60.0  # P all internal positions are functional design, not LTB CAD
    spec_collimator_x_mm: float = 60.0
    spec_prism_center_mm: tuple = (-10., -20., 135.)
    spec_prism_apex_deg: float = 15.0  # P
    spec_prism_width_mm: float = 60.0  # P
    spec_prism_height_mm: float = 60.0  # P
    spec_prism_center_thickness_mm: float = 22.0  # P
    spec_prism_to_grating_mm: float = 52.0  # P
    spec_grooves_per_mm: float = 31.6  # P not vendor grating prescription
    spec_incidence_deg: float = 63.434948823  # P illustrative R2 grating
    spec_conical_tangent: float = .10  # P separates collimator/camera branches
    spec_grating_width_mm: float = 108.0  # P
    spec_grating_height_mm: float = 50.0  # P
    spec_mirror_diameter_mm: float = 52.0  # P
    spec_ccd_local_z_mm: float = 25.0  # P detector may project beyond body
    spectral_orders: tuple = (95, 140, 200, 240)  # representative, not all orders; CaF2 model >=230 nm
    fractional_order_samples: tuple = (-.35, 0., .35)
