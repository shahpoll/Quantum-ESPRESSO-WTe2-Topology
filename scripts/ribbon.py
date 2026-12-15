"""Test the archived ribbon color rule and a necessary time-reversal condition."""
import json

import numpy as np
from scipy.linalg import eigh

from hamiltonian import N, read_blocks


def ribbon_matrix(hops, width, kx):
    """As in the original script, retain x periodicity and cut between y cells."""
    slab = np.zeros((width, N, width, N), complex)
    for (x, y), block in hops.items():
        cells = np.arange(max(0, -y), min(width, width-y))
        slab[cells, :, cells+y, :] += np.exp(2j * np.pi * kx*x) * block
    matrix = slab.reshape(width*N, width*N)
    if np.max(abs(matrix - matrix.conj().T)) > 1e-9:
        raise ValueError("Non-Hermitian ribbon")
    return matrix


def cell_probabilities(matrix, energy, states):
    """Sum over all 44 orbitals in each cell. Columns correspond to states."""
    if not len(energy) or np.max(abs(matrix @ states - states * energy)) > 1e-9:
        raise ValueError("Missing or inaccurate eigenvectors")
    probability = (abs(states)**2).reshape(-1, N, len(energy)).sum(axis=1)
    if not np.allclose(probability.sum(axis=0), 1, rtol=0, atol=1e-10):
        raise ValueError("Inconsistent normalization")
    return probability


def legacy_example():
    """Two stations suffice to witness a sign change in the old sorted-rank rule."""
    hops = {r[:2]: block for r, (block, _) in read_blocks().items()}
    width, rank = 30, 1104
    rows = []
    for station in (60, 75):  # zero-based indices on linspace(0, 1, 150)
        matrix = ribbon_matrix(hops, width, station / 149)
        energy, state = eigh(matrix, subset_by_index=(rank-1, rank-1))
        p = cell_probabilities(matrix, energy, state)[:, 0]
        rows.append({"grid_index": station, "raw_eV": float(energy[0]),
                     "first_three": float(p[:3].sum()), "last_three": float(p[-3:].sum()),
                     "participation_cells": float(1 / (p @ p))})
    highlighted = rows[0]["raw_eV"] * rows[1]["raw_eV"] < 0 and abs(rows[1]["raw_eV"]) < 0.15
    return {"rank": rank, "width": width, "passes_old_rule": highlighted, "stations": rows}


def inspect_ribbon(hops, output, reference):
    """Check the same finite termination at both signs of k. No spin labels assumed."""
    report = {"original_unweighted": legacy_example(), "corrected": [],
              "physical_spin": "unavailable", "time_reversal_sewing": "unavailable"}
    table = []
    for width in (30, 40):
        for k in (0.20, 0.30, 0.40):
            spectra = []
            for sign in (1, -1):
                matrix = ribbon_matrix(hops, width, sign*k)
                # Solve a wider window to avoid truncating the nearest-energy search.
                energy, states = eigh(matrix, subset_by_value=(reference-0.6, reference+0.6))
                p = cell_probabilities(matrix, energy, states)
                spectra.append((energy, p))
                for index in np.flatnonzero(abs(energy-reference) <= 0.3):
                    table.append([width, sign*k, energy[index]-reference,
                                  p[:3, index].sum(), p[-3:, index].sum(),
                                  1 / np.sum(p[:, index]**2)])
            forward, weights = spectra[0]
            reverse, _ = spectra[1]
            window = np.flatnonzero(abs(forward-reference) <= 0.3)
            edge = np.maximum(weights[:3].sum(axis=0), weights[-3:].sum(axis=0))
            selected = window[np.argmax(edge[window])]
            distance = np.min(abs(reverse - forward[selected]))
            if distance >= 0.3:
                raise ValueError("Increase opposite-momentum energy range")
            report["corrected"].append({
                "width": width, "kx": k, "relative_eV": float(forward[selected]-reference),
                "first_three": float(weights[:3, selected].sum()),
                "last_three": float(weights[-3:, selected].sum()),
                "nearest_minus_k_meV": float(1000*distance),
            })
    np.savetxt(output / "ribbon.tsv", table, fmt=["%d", "%.3f"] + ["%.9f"]*4,
               delimiter="\t", comments="",
               header="cells\tkx\tE_minus_mesh_EF_eV\tfirst_three\tlast_three\tparticipation_cells")
    (output / "ribbon.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return report
