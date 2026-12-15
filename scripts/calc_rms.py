"""Compute independent archive comparisons in meV. Run from any directory."""
import argparse
import json
from pathlib import Path
import re

import numpy as np

from hamiltonian import DATA, ROOT, apply_images, read_blocks, reference_path, spectrum

# Rank convention checked on the NSCF mesh. Equal-energy partners may mix.
PAIR = slice(25, 27)  # one-based Wannier ranks 26 and 27


def metrics(delta_eV):
    residual = 1000 * np.asarray(delta_eV)
    if not residual.size or not np.isfinite(residual).all():
        raise ValueError("Residuals must be nonempty and finite")
    return {"count": residual.size, "rms_meV": float(np.sqrt(np.mean(residual**2))),
            "max_abs_meV": float(np.max(np.abs(residual)))}


def unique_path():
    path = np.loadtxt(DATA / "qe-path.tsv", skiprows=1)
    corners = np.array([[0, 0], [.5, 0], [.5, .5], [0, 0], [0, .5]])
    expected = np.vstack([np.linspace(a, b, 20, endpoint=False)
                          for a, b in zip(corners, corners[1:])] + [corners[-1]])
    if path.shape != (81, 4) or not np.allclose(path[:, :2], expected, atol=1e-8, rtol=0):
        raise ValueError("Unexpected QE path")
    if np.any(path[:, 2] > path[:, 3]) or not np.array_equal(path[0], path[60]):
        raise ValueError("Unordered QE bands or inconsistent repeated Gamma")
    return path, np.arange(len(path)) != 60


def wannier_status():
    log = (DATA / "wte2.wout").read_text()
    tail = log.rsplit("Final State", 1)[1]
    total = float(re.search(r"Omega Total\s*=\s*([\d.]+)", tail)[1])
    count = len(re.findall(r"WF centre and spread", tail))
    if count != 44:
        raise ValueError("Incomplete final spreads")
    return {"disentanglement_warning": "Disentanglement convergence criteria not satisfied" in log,
            "total_A2": total, "mean_A2": total / count}


def compare(output):
    blocks = read_blocks()
    corrected = apply_images(blocks)
    points, native = reference_path()
    methods = {
        "unweighted": {r[:2]: h for r, (h, weight) in blocks.items()},
        "multiplicity": {r[:2]: h / weight for r, (h, weight) in blocks.items()},
        "multiplicity_and_images": corrected,
    }
    replay = {name: metrics(spectrum(hops, points) - native) for name, hops in methods.items()}

    mesh = np.loadtxt(DATA / "qe-mesh.tsv", skiprows=1)
    expected = np.array([(i/12, j/6) for i in range(12) for j in range(6)])
    if mesh.shape != (72, 4) or not np.allclose(mesh[:, :2], expected, atol=1e-9, rtol=0):
        raise ValueError("Unexpected NSCF mesh")
    mesh_bands = spectrum(corrected, expected)
    mesh_match = metrics(mesh_bands[:, PAIR] - mesh[:, 2:])
    # The printed QE levels have four decimals in eV. Larger deviations on
    # the input mesh invalidate the use of this fixed rank correspondence.
    if mesh_match["max_abs_meV"] > 0.1:
        raise ValueError("NSCF rank check failed. Inspect the band correspondence.")

    path, unique = unique_path()
    k, qe = path[:, :2], path[:, 2:]
    scaled = k * [12, 6]
    on_mesh = np.all(np.abs(scaled - np.rint(scaled)) < 1e-8, axis=1)
    off_mesh = unique & ~on_mesh
    levels = spectrum(corrected, k)
    model = levels[:, PAIR]
    delta = model - qe
    reverse = spectrum(corrected, -k)[:, PAIR]
    tr_delta = model - reverse
    worst, column = np.unravel_index(np.abs(delta).argmax(), delta.shape)
    # Secondary, deliberately optimistic comparison. A nearest match may reuse a band.
    nearest = np.min(np.abs(levels[:, :, None] - qe[:, None, :]), axis=1)
    match = np.max(abs(k[:, None, :] - points[None, :, :]), axis=2) < 1e-9
    shared = unique & match.any(axis=1)
    native_shared = native[match[shared].argmax(axis=1)]
    native_nearest = np.min(abs(native_shared[:, :, None] - qe[shared, None, :]), axis=1)

    result = {
        "qe": json.loads((DATA / "qe.json").read_text()),
        "wannier": wannier_status(),
        "internal_replay": replay,
        "qe_path": {
            "minimum_direct_meV": float(1000 * np.min(qe[:, 1] - qe[:, 0])),
            "signed_indirect_meV": float(1000 * (qe[:, 1].min() - qe[:, 0].max())),
            "valence_max_station": int(qe[:, 0].argmax() + 1),
            "conduction_min_station": int(qe[:, 1].argmin() + 1),
        },
        "nscf_mesh": mesh_match,
        "qe_distinct_path": metrics(delta[unique]),
        "qe_off_mesh": metrics(delta[off_mesh]),
        "qe_off_mesh_52": metrics(delta[off_mesh, 0]),
        "qe_off_mesh_53": metrics(delta[off_mesh, 1]),
        "nearest_energy_off_mesh": metrics(nearest[off_mesh]),
        "nearest_energy_shared_export": metrics(native_nearest),
        "worst_rank_difference": {"qe_station": int(worst+1), "fractional_k": k[worst].tolist(),
                                  "qe_rank": int(52+column), "wannier_rank": int(26+column),
                                  "qe_eV": float(qe[worst, column]),
                                  "wannier_eV": float(model[worst, column])},
        "opposite_k_mesh": metrics(mesh_bands[:, PAIR] - spectrum(corrected, -expected)[:, PAIR]),
        "opposite_k_path": metrics(tr_delta[unique]),
    }
    output.mkdir(exist_ok=True, parents=True)
    table = np.column_stack((np.arange(1, len(k)+1), k, on_mesh, unique, qe, model,
                             1000*delta, 1000*tr_delta))
    np.savetxt(output / "path.tsv", table, delimiter="\t", comments="",
               fmt=["%d", "%.6f", "%.6f", "%d", "%d"] + ["%.9f"]*8,
               header="station\tkx\tky\ton_mesh\tcounted\tqe52_eV\tqe53_eV\tw26_eV\tw27_eV"
                      "\tdelta52_meV\tdelta53_meV\tplus_minus26_meV\tplus_minus27_meV")
    (output / "metrics.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    return result, corrected


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "build")
    report, _ = compare(parser.parse_args().out)
    print(json.dumps(report, indent=2, allow_nan=False))
