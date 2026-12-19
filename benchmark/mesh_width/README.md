# How sensitive is the +1.75% gap to mesh and smearing?

**The sampled indirect gap stays positive at fixed positions.** The smallest value is +4.543 meV. Only the original calculation meets the ionic force tolerance. The [separately relaxed controls](../relaxed/README.md) explore a second pair of meshes with the same two widths.

| Density mesh | MV width (Ry) | Indirect (meV) | Min direct (meV) | Max force component (Ry/bohr) | Total distinct band points |
|---|---:|---:|---:|---:|---:|
| 12 × 6 × 1 | 0.010 | +5.49184 | 129.86182 | 0.00007946 | 1,679 |
| 18 × 9 × 1 | 0.010 | +5.04997 | 130.09874 | 0.00031537 | 190 |
| 12 × 6 × 1 | 0.005 | +5.11756 | 130.21115 | 0.00033372 | 193 |
| 18 × 9 × 1 | 0.005 | +4.54289 | 130.37177 | 0.00070459 | 193 |

## What was held fixed

The first row uses the [original relaxed +1.75% geometry and density record](../inputs/p0175.json). The other three rows use independent self-consistent calculations at those same final coordinates. All use PBE with spin-orbit coupling, 124 electrons, 148 spinor bands, 90/360 Ry cutoffs and the same [pseudopotentials](../inputs/pseudo.sha256). Marzari-Vanderbilt (MV) smearing sets the integration width. The 0.0001 Ry/bohr limit applies to the largest absolute force component. The new settings exceed it by factors of 3.15, 3.34 and 7.05 respectively.

Each gap uses energies from one potential. The signed indirect gap is min E₁₂₅ − max E₁₂₄. The minimum direct separation is minₖ [E₁₂₅(k) − E₁₂₄(k)]. Energies in the tables are in eV. The replay converts differences to meV.

- The comparison uses **177 momenta shared by all four densities** after local refinement. The initial design for the three additional densities had 175 points, including 91 symmetry representatives of a 24 × 12 × 1 grid. The baseline contains **167** of those 175 points. Refinement contributed ten more points common to all four.
- For each density the 167 shared starting points, the full 177-point intersection and its own complete search all give the same two extrema values. Only the baseline includes the extra 96 × 48 × 1 half-shifted grid. Its [standalone result differs from the cumulative result](../../docs/validation.md#the-small-positive-gap-at-175).
- The sampled valence maximum is at Γ and the conduction minimum at (462/3072, 0, 0). The closest sampled direct approach occurs at (405/3072, 0, 0) at the wider smearing and (404/3072, 0, 0) at the narrower smearing. These are fractional reciprocal coordinates. The direct gaps at those neighbors differ by just 0.000046 meV for 18 × 9 × 1 at 0.010 Ry and 0.000263 meV for 12 × 6 × 1 at 0.005 Ry. Their ordering gives little evidence for a physically resolved shift.

## Sensitivity on the same 177 momenta

| Change | Δ indirect (meV) | Δ min direct (meV) |
|---|---:|---:|
| Denser mesh at 0.010 Ry | −0.442 | +0.237 |
| Denser mesh at 0.005 Ry | −0.575 | +0.161 |
| Halve width on 12 × 6 × 1 | −0.374 | +0.349 |
| Halve width on 18 × 9 × 1 | −0.507 | +0.273 |
| Mesh change at 0.005 minus mesh change at 0.010 Ry | −0.133 | −0.076 |
| Observed maximum minus minimum | 0.949 | 0.510 |

The difference between the two mesh changes measures how much the mesh effect depends on width. No change reached the 1 meV threshold chosen to flag large shifts for further study. The ranges describe these four choices only. They give neither a bound on the residual error nor a statistical interval. A missed pocket could lower either sampled gap. The relaxed study uses 1,370 common momenta. Tensile cutoff, force tolerance, cell height and functional sensitivity remain open. These four results cannot locate a critical strain.

## Offline replay

From the repository root with Python 3.10 or later, run

```sh
python3 -B benchmark/mesh_width/replay.py
python3 -B -m unittest discover -s benchmark/mesh_width -v
python3 -B benchmark/mesh_width/replay.py --source benchmark/data/matched-band-edges.tsv
```

The first command needs only this directory. It prints JSON. Tests include two checks against adjacent benchmark files when available. The last command additionally verifies the baseline against the original table and separates uniform, shifted-only and cumulative results at +1.0%.

File names give the mesh and the width in thousandths of a Ry. Each TSV contains unique momenta in integer ticks with (kₓ, kᵧ, k_z) = (x_tick, y_tick, 0) / 393216. [cases.json](cases.json) records the geometry, table and input hashes, density identifiers and force checks. The three SCF inputs retain relative paths. For the 12 × 6 × 1, 0.005 Ry case, a restart had penultimate-step eigenvalue warnings. Only the clean fresh calculation supplied the released bands. Across 28 SCF momenta the largest difference in ranks 124 and 125 between the two SCF solutions was 0.000695 meV.

The replay checks records and recomputes sampled gaps. Force and SCF comparisons rely on the saved summaries. Density hashes identify the source runs. The directory omits the raw densities, wavefunctions and UPFs and runs no QE calculations.
