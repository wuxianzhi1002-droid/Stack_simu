"""v008 design parameters, mm / degrees. Internal optics are NOT factory CAD."""
import sys
from pathlib import Path
from dataclasses import dataclass

PREVIOUS = Path(__file__).resolve().parents[2] / 'free_space_v005' / 'beam_states'
sys.path.append(str(PREVIOUS))
# Import by path so this module cannot shadow the earlier parameters module.
import importlib.util
spec = importlib.util.spec_from_file_location('v005_parameters', PREVIOUS / 'parameters.py')
prior = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = prior
spec.loader.exec_module(prior)

@dataclass(frozen=True)
class BeamParameters(prior.BeamParameters):
    illumination_radius_mm: float = .5  # REAL nominal bundle radius, not display stroke
    pupil_samples: int = 24
    envelope_opacity: float = .80
    marginal_ray_display_radius_mm: float = .015
    chief_ray_display_radius_mm: float = .025
    # Below reference coordinates describe the verified v006 downstream optical
    # block BEFORE rigid rotation, not final assembly coordinates. Final named
    # interfaces are exported in spectrometer_prescription_PROXY.json.
    spec_fold_deflection_deg: float = 90.0
    spec_downstream_roll_deg: float = 180.0  # Keep dispersers beyond the fold, away from the entrance stop
    spec_collimator_x_mm: float = -65.0
    spec_prism_center_mm: tuple = (35., -20., 135.)
    spec_camera_target_mm: tuple = (80., 85., 25.)
    spec_camera_distance_from_prism_mm: float = 280.0
    spec_prism_to_grating_mm: float = 70.0  # Clear the finite tilted grating body
    spec_mirror_radius_of_curvature_mm: float = 800.0
    spec_mirror_back_thickness_mm: float = 5.0
    spec_fold_width_mm: float = 36.0
    spec_fold_height_mm: float = 24.0
    spec_fold_thickness_mm: float = 3.0
    spec_pupil_ring_samples: int = 8
    line_radius_mm: float = .12  # DISPLAY width, never used in optical calculations
    illumination_opacity: float = .88
    acceptance_opacity: float = 0.0  # Acceptance volumes intentionally NOT exported
    beam_outline_radius_mm: float = .10  # DISPLAY width
    cad_clearance_trim_mm: float = .005
