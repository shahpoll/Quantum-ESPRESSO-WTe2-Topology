# Physical spin on an ideal long edge of monolayer WTe₂

At +1% short-axis strain, states on the same edge at opposite momenta have approximately reversed spin and group velocity over the tested intervals. **33 of 35 lower-branch and 14 of 17 upper-branch momentum magnitudes** pass the full comparison at both edges and both ribbon widths. This supports a local helical spin texture in the model. Ordinary spin-split pairs can also show this reversal. Connectivity through the bulk continuum, protection against backscattering and quantized transport remain open.

![Full-state spin components versus signed momentum for each edge and branch of the 64-cell ribbon. Marks at the bottom flag failures of the combined test.](spin-texture.png)

The 64-cell curves show the full spin expectation in units of ħ/2 along the short axis (x), long edge (y) and sheet normal (z). Momentum q is a fraction of the long-axis reciprocal vector. The lower branch covers magnitudes from 1/12 to 1/6 and the upper from 1/8 to 1/6. Each line joins samples of one sign only. Black marks flag magnitudes that fail the combined 40-cell and 64-cell test. The two closest marks in the upper row are offset vertically.

For example, the left edge of the 64-cell ribbon gives the following [lower-branch pair](pairs.json) at momentum numerator 36864. The spin axis changes along the branch.

| q | Spin x | Spin y | Spin z | Group velocity (m/s) |
|---|---:|---:|---:|---:|
| +3/32 | −0.0208 | +0.8739 | +0.1777 | −117,550 |
| −3/32 | +0.0207 | −0.8739 | −0.1778 | +117,555 |

## How the comparison works

The [strain-matched ribbon](../../docs/edge-study.md) uses 44 spinor Wannier functions. The physical spin matrices come from the Pauli matrices applied to the two components of the Quantum ESPRESSO spinors on the 72-point training mesh. The calculation transforms them and the time-reversal sewing matrices into the fitted basis, interpolates them using the same translations as the Hamiltonian and applies the same edge cut. The velocity comes from the expectation of the momentum derivative of the ribbon Hamiltonian.

Independent diagonalizations at +q and −q give the two sets of eigenstates. The partner assignment maximizes overlap with the time-reversed wavefunctions before comparing spins or velocities. The [208 paired observations](pairs.json) cover two edges and two widths for each branch and momentum magnitude. Each record contains both signs. The positive magnitude is `tick / 393216`.

The [replay](spin_checks.py) compares each pair using the following criteria.

* Forward and reverse squared overlaps must exceed 0.95, the partner energy mismatch must stay below 1 meV and the norm of the residual after two time reversals must stay below 0.1. The same edge must dominate at both signs.
* Spin magnitudes must exceed 0.10 and the cosine between opposite-momentum spin vectors must be below −0.95. Apply this to both the full state and the normalized part in its outer three cells. The full spin sum must have norm below 0.05.
* Velocities must reverse sign. Both speeds must exceed 1,000 m/s and differ by less than 10% of the larger speed. Adjacent tracking overlaps squared must exceed 0.85.
* Each state needs at least 50% weight in its outer three cells, at most 5% in the middle third and more than 1.34737 meV clearance from the projected bulk bands. The code uses the full [empirical margin](../long_edge/diagnostics/checks.json). At each sign, matching sides across widths must agree within 2 meV and five percentage points of edge weight.

Clearance uses the projected model spectrum with additional DFT constraints at eight lower and two upper momentum magnitudes. The negative side uses the time-reversal counterpart of the positive DFT slice. The [49-point localization scan](../long_edge/diagnostics/localization.tsv) is a separate, finer positive-momentum scan.

## Which samples failed?

| Branch | Magnitude of q | Failed checks |
|---|---:|---|
| Lower | 1/12 | Outer weight below 50% at both widths |
| Lower | 0.08426666 | Outer weight below 50% at 40 cells |
| Upper | 1/8 | 40-cell partner overlap squared about 0.937 |
| Upper | 0.140625 | 40-cell overlap squared about 0.936, spin-sum norm 0.114 and negative-momentum step overlap squared 0.825 |
| Upper | 0.14322917 | 40-cell spin-sum norm 0.058 |

The lower branch passes the partner, spin and velocity tests at all 35 magnitudes. For the three upper-branch exceptions, the [two-state comparisons](subspace.json) give minimum squared subspace overlaps above 0.99999998. The partner can mix across nearly degenerate levels. The individual failures remain in the count.

## Dispersion and velocity

![Lower branch on the left edge of a 64-cell ribbon. Energy, spin along the edge and group velocity at matched momenta.](../results/spin-velocity.png)

Each panel uses the same 33 momentum magnitudes that passed the combined tests on the lower branch. Blue and rust distinguish opposite signs of q. Circles and dashed guides identify ±3/32. The plots use the full-state spin along the edge and the +1% energy reference of 1.9745585571 eV. No line joins the two disjoint intervals.

The saved velocities come from the expectation of the derivative of the ribbon Hamiltonian. Since q is a fraction of the reciprocal lattice length, the velocity is the slope of the dispersion multiplied by b/(2πħ), where b = 6.292419 Å. The [plot script](../../scripts/spin_velocity.py) also differentiates the tabulated energies on the nonuniform grid of 35 magnitudes for each sign separately. These estimates agree with the recorded velocities to within 0.1% for this branch, width and edge. The derivative calculation uses the same eigenvalues and tests the units and sign convention.

The [connectivity analysis](../connectivity/README.md) follows pairs beyond these momentum intervals and checks the time-reversal partners near Y.

## Reproduce the figures

From the repository root with the [project dependencies](../../requirements.txt) installed, run

```sh
python3 -B benchmark/spin/replay.py --output build/benchmark/spin-texture.png
python3 -B scripts/spin_velocity.py --output build/benchmark/spin-velocity.png
python3 -B -m unittest discover -s benchmark/spin -v
```

The [manifest](SHA256SUMS) covers the paired observations, [operator diagnostics](operators.json) and two-state comparisons. The [tests](test_spin.py) check the component arithmetic, thresholds, partner decisions and agreement with 14 survey levels and 28 shared localization records. The original matching also checked agreement with independent same-sign tracking. The replay can check step overlaps and the recorded decisions, but the alternate assignment indices are unavailable. Overlaps, projected clearances and subspace singular values are saved inputs. Regenerating those quantities requires the full wavefunctions and operators.
