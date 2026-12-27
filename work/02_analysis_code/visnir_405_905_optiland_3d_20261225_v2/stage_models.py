"""Import only the read-only Stage B optical and calibration APIs."""
from runtime_lock import ANALYSIS, STAGE, bootstrap, pin_site
import sys
bootstrap()
sys.path.insert(1,str(ANALYSIS/STAGE))
from stage_b_config import (LO, HI, SCALE, WAVELENGTHS, INPUTS_DIR, A01_MODEL_FLOOR,
                            design_matrix, opd_nominal, optical_model, pb)
from csv_response_kernel import (
    TableCalibratedResponse, PRIMARY, REFINE, _segments, _gauss_edges, _chebyshev_basis,
    load_csv_calibration_tables,
)
pin_site()
