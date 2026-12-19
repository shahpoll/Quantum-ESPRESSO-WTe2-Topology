# Localization tests for the +1% long-edge model

These exported quantities support the [edge study](../../../docs/edge-study.md). They test the effect of changing the weight threshold and the basis used for a nearly degenerate pair.

From the repository root, run the following standard-library checks with Python 3.10 or later.

```sh
python3 -B -m unittest discover -s benchmark/long_edge/diagnostics -v
```

The [figure](../localized-p010.png) reports the smaller of the two side weights per width at each momentum. The tests recalculate the classifications from exported observables. Rebuilding the eigenvectors requires the full fitted model.

## Reading the tables

The ribbon is periodic along the long axis. Momentum q runs in fractions of its reciprocal vector. The transverse coordinate kx uses the short-axis reciprocal vector. Energies in eV use the saved energy zero. The reference is 1.9745585571368112 eV. Energy differences are in meV. Probabilities range from zero to one. Binary decisions use one for a pass.

| File | Denominator of q_num | Meaning |
|---|---:|---|
| [localization.tsv](localization.tsv) | 393216 | One lower-branch state per side at 49 momenta and two widths (196 rows). Weight covers the outer three cells. Middle covers the central third. Clearance uses the common projected gap where a DFT endpoint was available and the model elsewhere. The two additional DFT slices are reported separately. |
| [upper-pair.tsv](upper-pair.tsv) | 192 | Individual eigenstates and left/right combinations from diagonalizing edge imbalance within the upper pair. Sigma is the energy standard deviation. Pair clearance is the smaller distance of the two energy expectations to either model edge. |

[checks.json](checks.json) gives the reference energy, empirical isolation margin and two additional DFT projections that bracket the 40-cell crossings. These two momentum numerators also use denominator 393216.
