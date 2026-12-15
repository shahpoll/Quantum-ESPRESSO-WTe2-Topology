"""Verify sources, replay the archived model and compare with the published tables."""
import hashlib
import json
import os

# Bound parallelism for the dense finite-ribbon eigensolves.
for variable in ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(variable, "2")

import numpy as np

from calc_rms import compare
from figures import render
from hamiltonian import ROOT
from ribbon import inspect_ribbon


def check_sources():
    for row in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, filename = row.split()
        if hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Source checksum mismatch for {filename}")


def check_report(actual, expected, key):
    """Allow roundoff from eigensolvers while checking every saved field."""
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise ValueError(f"Fields changed in {key}")
        for name, value in expected.items():
            check_report(actual[name], value, f"{key}.{name}")
    elif isinstance(expected, list):
        for i, (item, reference) in enumerate(zip(actual, expected, strict=True)):
            check_report(item, reference, f"{key}[{i}]")
    elif isinstance(expected, float):
        np.testing.assert_allclose(actual, expected, rtol=1e-7, atol=1e-7, err_msg=key)
    elif type(actual) is not type(expected) or actual != expected:
        raise ValueError(f"Mismatch in {key}")


def check_tables(output):
    for stem in ("metrics", "ribbon"):
        name = stem + ".json"
        check_report(json.loads((output / name).read_text()),
                     json.loads((ROOT / "results" / name).read_text()), stem)
    for name in ("path.tsv", "ribbon.tsv"):
        actual, reference = output / name, ROOT / "results" / name
        if actual.read_text().splitlines()[0] != reference.read_text().splitlines()[0]:
            raise ValueError(f"Unexpected columns in {name}")
        np.testing.assert_allclose(np.loadtxt(actual, skiprows=1), np.loadtxt(reference, skiprows=1),
                                   rtol=1e-7, atol=1e-7, err_msg=name)


def main():
    check_sources()
    output = ROOT / "build"
    results = output / "results"
    report, hops = compare(results)
    reference = report["qe"]["nscf_fermi_eV"]
    print("Computed the band comparisons. Checking ribbon eigenvectors...", flush=True)
    inspect_ribbon(hops, results, reference)
    check_tables(results)
    render(results, output / "figures", reference)
    replay = report["internal_replay"]["multiplicity_and_images"]
    print(f"Maximum internal discrepancy {replay['max_abs_meV']:.5f} meV")
    print(f"Off-mesh fixed-rank RMS difference {report['qe_off_mesh']['rms_meV']:.2f} meV")
    print("Verified source checksums and both sets of numerical tables. Figures in build/figures.")


if __name__ == "__main__":
    main()
