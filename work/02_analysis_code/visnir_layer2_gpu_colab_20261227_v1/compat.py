import sys
sys.dont_write_bytecode = True

import ast
from functools import lru_cache
from types import SimpleNamespace

from inputs import ANALYSIS, OPTICS, STAGE, np, trapezoid

sys.path.insert(1, str(ANALYSIS / STAGE))
import stage_b_config as stage
import csv_response_kernel as csv_kernel


def definitions(path, names, namespace):
    """Extract selected definitions from the frozen files without their host bootstrap."""
    parsed = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    nodes = [node for node in parsed.body if getattr(node, "name", None) in names]
    if {node.name for node in nodes} != set(names):
        raise ValueError(f"Frozen interface changed: {path}")
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)
    return [namespace[name] for name in names]


@lru_cache
def response_class():
    optics = ANALYSIS / OPTICS
    scope = {name: getattr(csv_kernel, name) for name in (
        "PRIMARY", "_segments", "_gauss_edges", "_chebyshev_basis", "load_csv_calibration_tables")}
    scope.update({name: getattr(stage, name) for name in (
        "INPUTS_DIR", "WAVELENGTHS", "design_matrix", "opd_nominal", "optical_model", "pb")})
    scope.update(np=np, cb=SimpleNamespace(c79_refractive_index=stage.cb4.c79_refractive_index))
    definitions(optics / "config_and_base.py", ("n_fs7980", "dn_dt_fs7980_ppm_per_k"), scope)
    return definitions(optics / "layer2_contract_adapter.py", ("SpectralResponse",), scope)[0]


class NumPyCompatibility:
    def __getattr__(self, name):
        return trapezoid if name == "trapz" else getattr(np, name)
