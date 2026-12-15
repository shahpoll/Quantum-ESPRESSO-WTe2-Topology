"""Optional import from the three public QE 7.4.1 logs. Never runs QE."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import numpy as np

# The exact sources are linked in docs/methods.md. Check before parsing.
SHA256 = {
    "wte2.dft_bands.out": "fdfcdb89f67eb37812ccb174755240daecb24c33c2dea370783be3e0a2daa0ec",
    "wte2.nscf.out": "917a91ca20643aa8f4eeefa511e6a7f30a6eb8640e9008420f21381c41e35291",
    "wte2.scf.out": "853532becbea2e8a5fdb00129034b631387de399adeb2e17834e79f066605ae3",
}


def read_log(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256[path.name]:
        raise ValueError(f"Unexpected source revision for {path.name}")
    return raw.decode("utf-8")


def extract_pair(log, kpoints, nbands):
    """Check each printed Cartesian momentum before extracting spinor ranks 52/53."""
    if "Non magnetic calculation with spin-orbit" not in log:
        raise ValueError("Expected nonmagnetic SOC calculation")
    electrons = float(re.search(r"number of electrons\s*=\s*([\d.]+)", log)[1])
    if electrons != 52:
        raise ValueError("Unexpected spinor filling")
    axes = np.array([row.split() for row in re.findall(r"b\([123]\) = \(\s*([^)]+)\)", log)], float)
    final = log.split("End of band structure calculation")[1]
    blocks = re.findall(r"k =\s*([ .\d-]+)\(\s*\d+ PWs\)\s*bands \(ev\):\n\n(.*?)\n\s*\n",
                        final, flags=re.S)
    cart = np.array([coord.split() for coord, _ in blocks], float)
    bands = np.array([values.split() for _, values in blocks], float)
    if bands.shape != (len(kpoints), nbands) or not np.isfinite(bands).all():
        raise ValueError("Incomplete spectrum")
    if not np.allclose(cart, kpoints @ axes, atol=5.1e-5, rtol=0):
        raise ValueError("Inconsistent momentum order")
    return np.column_stack((kpoints[:, :2], bands[:, 51:53]))


def extract(source, destination):
    logs = {name: read_log(source / name) for name in SHA256}
    path_log = logs["wte2.dft_bands.out"]
    mesh_log = logs["wte2.nscf.out"]
    crystal_list = path_log.split("cryst. coord.\n")[-1]
    coords = re.findall(r"k\(\s*\d+\) = \(\s*([^)]+)\), wk", crystal_list)
    path = np.array([line.split() for line in coords], float)
    if path.shape != (81, 3):
        raise ValueError("Incomplete fractional path")
    mesh = np.array([(i/12, j/6, 0) for i in range(12) for j in range(6)])
    tables = {"qe-path": extract_pair(path_log, path, 72),
              "qe-mesh": extract_pair(mesh_log, mesh, 70)}
    info = {
        "nscf_fermi_eV": float(re.search(r"the Fermi energy is\s+([-\d.]+)", mesh_log)[1]),
        "scf_unconverged": "convergence NOT achieved after 100 iterations" in logs["wte2.scf.out"],
        "bands_no_inversion": "(no inversion) found" in path_log,
        "path_warning_lines": path_log.count("eigenvalues not converged"),
        "mesh_warning_lines": mesh_log.count("eigenvalues not converged"),
    }
    destination.mkdir(exist_ok=True, parents=True)
    for name, rows in tables.items():
        np.savetxt(destination / f"{name}.tsv", rows, delimiter="\t",
                   fmt=["%.10f", "%.10f", "%.4f", "%.4f"],
                   header="kx_frac\tky_frac\tband52_eV\tband53_eV", comments="")
    (destination / "qe.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Directory with original QE outputs")
    parser.add_argument("destination", type=Path, help="Directory for compact tables")
    args = parser.parse_args()
    extract(args.source, args.destination)
