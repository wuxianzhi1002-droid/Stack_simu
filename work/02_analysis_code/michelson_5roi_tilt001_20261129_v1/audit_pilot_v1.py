"""Read existing pilot checkpoints and preserve angular support diagnostics."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PILOT = ((199.0, ("0_0", "2_2", "4_4")),
         (400.0, ("0_0", "2_2", "4_4")),
         (600.0, ("0_0", "2_2", "4_4")))

def main():
    rows = []
    for wavelength, modes in PILOT:
        tag = f"{wavelength:09.3f}".replace(".", "p")
        for mode in modes:
            directory = ROOT / "output/gpu_fullband_01" / f"wave_{tag}" / mode
            report = json.loads((directory / "report.json").read_text())
            if report["wavelength_nm"] != wavelength or report["mode"] != mode:
                raise ValueError(f"Pilot identity mismatch: {directory}")
            for pol in (0, 1):
                record = json.loads((directory / f"pol{pol}.json").read_text())
                checksum = hashlib.sha256()
                with (directory / f"pol{pol}.npz").open("rb") as payload:
                    for block in iter(lambda: payload.read(1 << 20), b""):
                        checksum.update(block)
                digest = checksum.hexdigest()
                checks = (digest == record["checkpoint_sha256"],
                          record["polarization"] == pol,
                          record["attempts"][-1]["max_error"] < 1e-3)
                if not all(checks):
                    raise ValueError(f"Failed pilot checkpoint: {directory}, pol {pol}")
                rows.append({"wavelength_nm": wavelength, "mode": mode, "pol": pol,
                             "sha256": digest, "noise_free_nominal": True,
                             "angular_outside_q006": record["p0_outside_q006_fraction"],
                             "p0_spatial_edge": record["p0_edge_E2_fraction"],
                             "scan_error": record["attempts"][-1]["max_error"]})
    summary = {"rows": rows, "count": len(rows),
               "max_sample_p0_outside_q006": max(x["angular_outside_q006"]["sample"] for x in rows),
               "scope": "Sampled P0 pre-Jones energy diagnostic on nominal 16 mm grid; not a larger-support convergence test."}
    with (ROOT / "output/pilot_polarizations.json").open("x") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps({k: x for k, x in summary.items() if k != "rows"}, indent=2))

if __name__ == "__main__":
    main()
