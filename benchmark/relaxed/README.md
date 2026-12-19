# Relaxing the ions again at +1.75% short-axis strain

The sampled indirect gap stays positive in all four calculations. Increasing the smearing width from 0.005 to 0.010 Ry reduces it by 3.66 to 3.84 meV. Refining the density mesh at either width changes it by less than 0.30 meV. Each calculation relaxes the ions separately, so the width comparison includes changes in both the electronic potential and the geometry.

| Density mesh | MV width (Ry) | Signed indirect gap (meV) | Minimum direct gap (meV) |
|---|---:|---:|---:|
| 18 × 9 × 1 | 0.005 | +11.047 | 128.691 |
| 18 × 9 × 1 | 0.010 | +7.384 | 129.421 |
| 24 × 12 × 1 | 0.005 | +11.336 | 128.570 |
| 24 × 12 × 1 | 0.010 | +7.497 | 129.273 |

## Recompute the gaps

Run from the repository root with Python 3.10 or newer. Both commands use only the standard library.

```sh
python3 -B benchmark/relaxed/reduce_gaps.py
python3 -B -m unittest discover -s benchmark/relaxed -v
```

The four band tables preserve the December 2026 Quantum ESPRESSO 7.5 exports. Filenames give the density mesh and the smearing width in thousandths of a Ry. The [checksums](SHA256SUMS) cover these tables and the [final Cartesian positions and forces](geometries.tsv) in bohr and Ry/bohr. The orthogonal cell lengths are 6.69915734235, 11.890948714 and 37.794522493 bohr. The long axis and cell height stayed fixed.

Each six-atom calculation used PBE with spin-orbit coupling, the [same pseudopotentials](../inputs/pseudo.sha256), 90/360 Ry cutoffs, 124 electrons, 148 spinor bands and Marzari-Vanderbilt (MV) smearing. The largest final force component in each cell was below 0.0001 Ry/bohr.

Divide both integer coordinates by 393216 to obtain fractional reciprocal coordinates at zero out-of-plane momentum. The intersection contains 1,370 momenta, including 1,152 representatives of a half-shifted 96 × 48 grid. Only the 18 × 9 calculation at 0.005 Ry lacks the 17 additional points. The script verifies that including them where available leaves both gaps unchanged.

For each potential, take the minimum of band 125 minus the maximum of band 124 for the signed indirect gap. For the direct gap, subtract at each momentum first and then take the minimum. Multiply eV differences by 1000 to obtain meV.

## Limits

Both narrow-width relaxations produced BFGS curvature warnings. The denser one also reported a large force correction. The band calculations reported IEEE invalid, divide-by-zero and inexact flags after `JOB DONE`. The exported levels are finite and ordered. The cause of the flags remains unresolved.

The replay checks saved tables. It does not repeat the electronic structure calculations. Unsampled pockets could reduce the gaps, and the four settings do not establish convergence in force tolerance, cutoffs or cell height. The width is an integration parameter. These results determine neither a transition temperature nor a critical strain.
