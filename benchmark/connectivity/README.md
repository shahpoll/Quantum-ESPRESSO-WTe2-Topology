# Where the edge branches meet the projected bulk

At +1% short-axis strain, two groups of edge levels are resolved at Y. The lower group approaches the valence bands on both of its visible arms. The upper group approaches the conduction bands on both arms. Near Γ the bulk projections overlap. We cannot follow an isolated state continuously from valence to conduction through that region.

![Full projected bulk spectrum with accepted lower and upper edge tracks and a close view of the overlap near the zone center.](connectivity.png)

**(a)** The full half-zone runs from Γ to Y. **(b)** The same calculation near Γ shows the projected overlap in grey violet. The continua come from the fitted model, with the valence edge in blue and conduction edge in tan. Dots in grey show selected 64-cell eigenvalues. Filled circles follow pairs selected at *q* = 1/8. Open diamonds follow their companion pairs back from Y. Blue and rust symbols represent the lower and upper groups. The two large circles at Y mark the means of four levels per group in the 64-cell calculation.

Here *q* is momentum along the long edge in units of its reciprocal lattice vector. The reference energy is 1.9745585571 eV from the +1% calculation. The two reference energies used in this study and in the [ICAP archive](../../docs/icap.md) belong to different calculations.

## What was tracked

The [bulk projection](projection.json) uses 512 transverse momenta at each of 97 equally spaced parallel momenta from 0 through 1/2. The largest recorded change from the 256-point subset was 0.164 meV to three decimal places. The [level table](levels.tsv) contains the levels inside each projected gap and other levels in the search window with more than 18% weight on either outer three-cell region. It omits most bulk-like states.

The original tracking followed two-dimensional subspaces on the [ideal ribbon](../long_edge/README.md) at widths of 40 and 64 cells. The [seed tracks](tracks.tsv) start at tick 24 and run in both directions. The [return tracks](companions.tsv) start at tick 95 and run back towards Γ using a coarser grid over part of the path. Divide each tick by 192. Tracking uses adjacent subspace overlaps in the same orbital basis. Within a pair, diagonalizing left weight minus right weight gives the two side-resolved combinations. The plotted energy is their mean in the wider ribbon.

| Group | Seed samples passing, out of 97 | Return samples passing, out of 66 | Mean at Y (meV) |
|---|---:|---:|---:|
| Lower | 79 | 28 | −594.43 |
| Upper | 73 | 31 | +310.89 |

For both widths, the outer three cells must carry at least 50% of the probability on the designated side, and the middle third at most 5%. The pair splitting must be at most 1 meV. The minimum squared overlap between adjacent subspaces must be at least 0.85 and the competing score below 0.25. At the starting points the overlap comparison is initialized by construction. Between widths, each side must agree within 2 meV and five percentage points of outer weight.

The energy clearance uses **both edges and both widths**. Each must lie more than 1.347373 meV from either projected band. This filter comes from the observed near-edge interpolation error. Its use farther from the reference, especially near Y, gives no error bound. Replacing the original left-only clearance test changed none of the 132 return decisions.

The first upper seed sample to pass, 23/192, illustrates why the choice of basis matters. Its [two-state subspace can be localized](../../docs/edge-study.md#individual-eigenstates-and-localizable-pairs), while the individual eigenstates fall below 50% at both widths. At 24/192 individual states also pass. The [spin analysis](../spin/README.md) uses the eigenstates themselves.

## Time reversal at the zone boundary

The earlier comparison at a single momentum near Y mixed up continuity in a fixed basis with time reversal. The [corrected calculation](boundary.json) compared 95/192 with 97/192 in both directions. They represent opposite momenta modulo a reciprocal vector. It applied the sewing matrix at the target momentum to the complex conjugate of the source coefficients. The comparison covers both arms, both groups and both widths.

- The smallest squared overlap with the target subspace exceeded 0.99999984. The same-side overlaps also exceeded this value.
- The largest partner energy mismatch was below 0.000504 meV. The largest transformed-state residual was below 0.01995 meV. The residual includes components outside the identified partners.
- At Y itself the within-group spread was below 0.00909 meV. The same-side subspace overlap squared exceeded 0.999999998. At this momentum the two sorted energy lists are identical by construction, so their difference alone carries no information.

Time reversal relates the partners locally. It does not determine the identity of a branch that mixes with extended states. The [bulk index](../topology/README.md) and the [local spin texture](../spin/README.md) therefore leave protected transport unresolved. The conclusion concerns this particular cut. [Lau et al., Fig. 5](https://arxiv.org/pdf/1812.05693#page=5) illustrate how termination changes a WTe₂ edge spectrum.

## Numerical limits and replay

The [symmetry table](symmetry.tsv) covers the 72 training points and 72 points shifted by half a step along both axes. It reports the pair splittings of ranks 27 to 30, spectral differences under reflection and time reversal, the time-reversal covariance residual restricted to these four input states and the dimensionless defect after two applications of time reversal.

| Mesh | Maximum mirror difference (meV) | Maximum opposite-momentum difference (meV) | Maximum covariance residual (meV) |
|---|---:|---:|---:|
| Training | 0.01104 | 0.00549 | 0.01752 |
| Shifted | 0.35269 | 0.01366 | 0.05934 |

The fit preserves these symmetries approximately. Fine splittings on these scales require additional checks. A different termination or a new density could also change the ribbon spectrum.

From the repository root, with the [project dependencies](../../requirements.txt) installed, run the following commands.

```sh
python3 -B benchmark/connectivity/replay.py --output build/benchmark/connectivity.png
python3 -B -m unittest discover -s benchmark/connectivity -v
```

The [replay](replay.py) verifies the [input hashes](SHA256SUMS), recomputes selection from both sides and widths and checks the corrected signed-momentum records. The tabulated overlaps and projections come from the saved calculation. Rebuilding eigenstates and sewing matrices requires the original Hamiltonian and operators.
