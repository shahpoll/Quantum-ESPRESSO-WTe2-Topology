# Bulk topology of the +1% strained monolayer

Plane-wave inversion parities and Wilson loops of the fitted model both support **ν = 1** for the lower band manifold of monolayer 1T′-WTe₂ at +1% short-axis strain. The [2,175 sampled DFT momenta](../data/matched-band-edges.tsv) give a minimum direct separation of **135.109 meV** between spinor bands 124 and 125. The signed indirect gap is **−47.568 meV**. The two bands overlap in energy at different momenta, so the index describes a fixed number of bands at each momentum even though the neutral sheet lacks a global insulating gap.

![Wilson phases for loops along the short and long axes. A horizontal reference at 0.47 cycles crosses one curve in each panel.](wilson.png)

The panels follow loops along the short axis x and long axis y, respectively. The horizontal coordinate is the transverse momentum in fractional reciprocal units, with a and b the short and long lattice lengths. Each blue dot is a phase in cycles, with 0 and 1 equivalent. Lines connect nearby phases on the circle. Each panel has a single crossing of the dashed reference at 0.47 cycles. The open circles mark the interpolated intersections.

## Plane-wave inversion check

The calculation used the [relaxed six-atom cell](../inputs/final.tsv) with PBE, spin-orbit coupling, a 12 × 6 × 1 density mesh and 90/360 Ry cutoffs. The long vector stayed fixed. The inversion operation maps each position r to t − r, where t is the sum of the W positions modulo lattice vectors. The largest site mismatch was 2.72 × 10⁻⁶ bohr or less.

At each time-reversal invariant momentum, inversion pairs plane waves G and −G − 2k. The calculation included the translation phase and both spin components, then diagonalized inversion projected into the lowest 124 states. All reciprocal partners were present. The [parity record](parity.json) gives the number of negative eigenvalues. Divide by two to count odd Kramers pairs. Each such pair contributes one factor of −1 to the [Fu and Kane parity product](https://arxiv.org/abs/cond-mat/0611341).

| Fractional momentum | Odd states | Odd pairs | Factor |
|---|---:|---:|---:|
| (0, 0) | 60 | 30 | +1 |
| (½, 0) | 62 | 31 | −1 |
| (0, ½) | 62 | 31 | −1 |
| (½, ½) | 62 | 31 | −1 |

The product is −1. The 96 deeper bands contribute +1 at each momentum. The remaining 28 bands recover the full product.

## Wilson loops in the fitted basis

The [44-state Wannier model](../long_edge/README.md) supplies the lowest 28 eigenvectors at each step. The calculation formed overlaps of their coefficients between adjacent momenta, closing the loop in the periodic model basis. For each overlap matrix with singular value decomposition UΣV†, the unitary link was UV†. The eigenphases of the ordered link product give the plotted phases. Direct Wilson loops from plane-wave overlaps with reciprocal-space closure remain a separate check.

Both directions gave odd crossing parity at 48, 96 and 144 points per loop. The [six summaries](wilson-checks.json) record endpoint pair splittings below 0.000003 cycles. Full phase tables survive for the finest grid, with 73 transverse slices per direction.

| Loop direction | Largest-gap count | Counts at 0.11, 0.29, 0.47, 0.63 and 0.81 cycles |
|---|---:|---|
| [Along x](wilson-0.json) | 13 | 1, 1, 1, 1, 1 |
| [Along y](wilson-1.json) | 1 | 1, 5, 1, 1, 1 |

The [largest-gap method](https://z2pack.greschd.ch/en/latest/_modules/z2pack/invariant.html) counts phases of the next slice between consecutive largest-gap midpoints. For fixed references, the replay instead matches sorted phases between slices by the circular shift with the smallest sum of squared displacements. Every count is odd.

## Replay and limits

From the repository root, run the [replay](replay.py) and tests with Python 3.13. Only the figure needs the [plot dependencies](../../requirements.txt).

```sh
python3 -B benchmark/topology/replay.py --output build/benchmark/wilson.png
python3 -B -m unittest discover -s benchmark/topology -v
```

Omit `--output` for a standard-library numerical check. The replay verifies the [four archived files](SHA256SUMS), compares the four direct gaps with DFT, recomputes the parity products and recounts the finest Wilson flows. The two coarser grids have summary checks only.

Regenerating these records requires the original spinors and fitted Hamiltonian. The model preserves the expected endpoint pairing only approximately. Finite sampling leaves the direct separation between points unverified. This result concerns the strained structure alone. The index of the earlier conference geometry and protected edge transport remain open.
