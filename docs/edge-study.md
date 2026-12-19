# How does a ribbon state become concentrated at an edge?

At **+1.0% short-axis strain** the sampled bulk bands overlap by 47.57 meV. A state on an ideal long edge can still lie between the projected bulk bands at a particular momentum. At q = 3/32, two such states carry about 61% of their probability in the outer three cells of their respective edges. Each clears the nearer bulk band by about 5.62 meV.

![Projected DFT extrema and discrete ribbon levels at five momenta. The lower pair's edge weight rises smoothly from about 48% to 61%, crossing the 50% criterion at slightly different momenta for the two widths.](../benchmark/long_edge/localized-p010.png)

**(a)** The colored curves join [15 sampled DFT extrema per band](../benchmark/long_edge/projected-p010.tsv) as a guide to the eye. The black diamonds show [14 qualifying levels](../benchmark/long_edge/localized-p010.tsv) at their calculated energies. They appear as seven marks because the two edges differ by less than 0.005 meV in each pair. A missing diamond means that no state qualified at that sampled momentum within the energy window. The discrete levels alone leave branch connectivity unresolved.

**(b)** The scan follows the lower pair, one state on each side at [49 momenta](../benchmark/long_edge/diagnostics/localization.tsv) from 1/12 to 3/32. Each curve shows the smaller of the two side weights for a given ribbon width. Both sides must pass, and the two weights differ by less than 0.006 percentage points. The inset magnifies the same samples near 50%. The 64-cell ribbon crosses first. The 40-cell ribbon sets the [joint threshold](#how-the-localization-rule-changes-the-result). [Figure source](../benchmark/long_edge/plot_ribbon.py)

Shahriar Pollob examined the long edge as part of the strain study. The strain-matched model is separate from the [ICAP 2025 ribbon](corrections.md#what-the-ribbon-colors-measured), which conserved short-axis momentum and used a different structure and hopping convention.

## Computed bulk reference

The valence maximum and conduction minimum occur at different crystal momenta. The ribbon conserves momentum parallel to the long edge. Here q is that momentum as a fraction of the long-axis reciprocal vector. At fixed q, the projected gap is the minimum conduction energy minus the maximum valence energy over the transverse momentum. The global indirect gap can be negative even where the projected gap is positive.

The [four-strain map](../benchmark/results/overlap-map.png) shows these **bulk projections**. At q = 1/12 the projected gap changes from −39.18 meV under −0.5% short-axis compression to +53.78 meV under +0.5% tension. At +1.0% the last negative and first positive samples are at 0.04427 and 0.046875. Additional transverse samples can only decrease the inferred gap or leave it unchanged. The two samples describe numerical coverage. They do not bound all sources of uncertainty.

The map preserves the [original slice energies](../benchmark/data/projected-extrema.tsv). For example, at +1.0% and q = 5/96 it gives +13.436 meV from 39 transverse points. The [later band table](../benchmark/data/matched-band-edges.tsv) gives +13.267 meV from 70. Both results retain the same sign.

## Model and selection criteria

The DFT reference uses the relaxed six-atom +1.0% PBE cell with the long vector fixed, spin-orbit coupling, a 12 × 6 × 1 density mesh, 90/360 Ry cutoffs and 0.01 Ry Marzari-Vanderbilt smearing. The sampled DFT indirect and minimum direct gaps are −47.568 and +135.109 meV. Both spectra use the same DFT energy reference of 1.97456 eV. [DFT comparison](../benchmark/results/summary.md)

The 44 spinor Wannier functions use W d and Te p projections. QE levels 97 to 148 enter the fit on the full 12 × 6 × 1 mesh, with outer and frozen windows of −7 to 9 eV and −6 to 3.5 eV. Excluding 96 deeper spinor bands maps model levels 28 and 29 to QE levels 124 and 125 within the frozen window. Of 2,175 reference momenta, 28 coincide with the training mesh and 2,147 are off mesh.

| Off-mesh energies within 0.30 eV of the reference | Levels | RMS difference (meV) | Maximum absolute difference (meV) |
|---|---:|---:|---:|
| Valence | 722 | 0.553 | 1.243 |
| Conduction | 648 | 0.533 | 1.347 |

The preselected limits were 5 meV RMS and 10 meV maximum for each band and 10 meV for each gap difference. The fitted sampled gaps were −47.720 and +135.424 meV. Both minimizations converged in the accepted fit. Reconstructing the 44-band Wannier90 path Γ to X to Y to Γ with real-space degeneracies and orbital-pair translations gave a maximum difference of 0.0162 meV against a 0.1 meV limit. These checks constrain bulk interpolation on this density. Boundary potentials and spin matrix elements need separate tests. [Inputs and replay instructions](../benchmark/long_edge/README.md) · [Wannier90 interpolation conventions](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/notes_interpolations/)

The model is periodic along the long axis and open along the short axis. The cut lies at short-axis fractions −1/4 and width minus 1/4. The fitted Wannier centres assign orbitals to cells. The weights sum squared coefficients in those cells. The left and right sides belong to one ideal cut. Atomic relaxation and edge chemistry could alter the results.

The original survey covers widths of 24, 40 and 64 cells, 15 momenta from Γ to 1/6 and energies within 0.30 eV of the reference. It compares 1,024 transverse momenta with a 512-point subset and the DFT slices.

1. At least 50% of the weight must be in the outer three cells on one side, with at most 5% in the middle third.
2. The energy must clear both sets of bulk edges by more than the largest of 1 meV, the maximum observed near-edge interpolation error and the transverse refinement change. DFT and model edges must agree within 10 meV each. The transverse change must be at most 1 meV.
3. A same-side candidate at both 40 and 64 cells must agree within 2 meV in energy and five percentage points in edge weight.

## Results for the ideal long edge

**Fourteen 64-cell states at five of the original 15 momenta** passed with same-side matches at 40 cells. This counts seven observations on each edge, including successive samples of a branch. For these 14 matches, the energy shifts were below 0.00045 meV and the edge weights changed by less than 0.73 percentage points.

| Sampled q | Projected DFT gap (meV) | Qualifying 64-cell states | Weight in three cells on one edge |
|---|---:|---:|---:|
| Γ | −47.57 | 0 | None |
| 1/12 | 96.92 | 0 | At most 48.20% among two isolated levels |
| 3/32 | 130.31 | 2 | 61.26% |
| 5/48 | 165.72 | 2 | 66.36% |
| 11/96 | 202.14 | 2 | 69.26 to 69.27% |
| 1/8 | 238.11 | 4 | 57.21 to 71.33% |
| 1/6 | 379.25 | 4 | 77.24 to 83.15% |

The other eight stations below 1/12 had no qualifying states. At 3/32, the first passing sample in this survey, the levels lie about 33.61 meV below the DFT reference. [Individual state energies and weights](../benchmark/long_edge/localized-p010.tsv)

## How the localization rule changes the result

We followed the lower pair between 1/12 and 3/32. The [49 sampled momenta](../benchmark/long_edge/diagnostics/localization.tsv) give the following results when both sides and both larger widths must pass. Only the 50% criterion received adaptive refinement.

| Required weight | Last sampled failure | First sampled pass |
|---|---:|---:|
| 49% | 0.083659 | 0.083984 |
| 50% | 0.084269 | 0.084272 |
| 51% | 0.084635 | 0.084961 |
| 55% | 0.087240 | 0.087565 |

Changing the cutoff shifts the first passing sample even as the probability varies smoothly. The extra digits describe the grid resolution. These weights measure the probability in a fixed region. Extracting a localization length would require the spatial decay profile. Both [additional DFT slices](../benchmark/long_edge/diagnostics/checks.json) bracketing the two sides' crossings in the 40-cell ribbon have projected gaps near 100 meV. The ribbon levels already clear the valence edge by about 1.84 meV, roughly 0.49 meV beyond the empirical filter. The smooth increase in boundary weight determines the classification here.

## Additional model diagnostics

The following checks use the same fitted model. The [diagnostic tables and tests](../benchmark/long_edge/diagnostics/README.md) let readers check the reported decisions. Reconstructing these checks from wavefunctions requires additional model files and operators.

### Individual eigenstates and localizable pairs

At 23/192 the upper pair clears the model continuum by over 9.96 meV. Individual eigenstates fail the 50% rule at both widths. Diagonalizing the left-minus-right weight in the pair gives two combinations that pass. The energy standard deviation measures how much a combination departs from a stationary state.

| Cells | Pair splitting (meV) | Best individual weight | Weaker side after rotation | Energy standard deviation after rotation (meV) |
|---|---:|---:|---:|---:|
| 40 | 0.000309 | 34.745% | 51.419% | 0.000145 |
| 64 | 0.000113 | 49.709% | 51.373% | 0.000020 |

Both splittings exceed the original 0.0001 meV rotation threshold. At **23/192 the upper subspace is localizable**. At **24/192 the individual levels also pass**, with at least 56.48% weight. The 23/192 comparison uses the projected model bands. Only 24/192 coincides with the original DFT map here. [Side-resolved data](../benchmark/long_edge/diagnostics/upper-pair.tsv)

The survey uses the original eigenstates throughout. Neither a large boundary weight nor a change of basis establishes a helical branch, a topological invariant or a transport coefficient.

## How this relates to the spin calculation

The [physical spin scan](../benchmark/spin/README.md) solves both momentum signs on the same cut. It adds partner, spin and velocity checks to the spatial criteria. The [connectivity analysis](../benchmark/connectivity/README.md) follows subspaces to Y, beyond the spin scan. These calculations test different properties of the same model. The [bulk invariant](../benchmark/topology/README.md) follows from the lower-band subspace of the periodic sheet.

## What would strengthen a material prediction?

[Zhao et al., Fig. 4 and supplementary Figs. S11 and S12](https://arxiv.org/pdf/2009.11472) studied strained islands and measured penetration lengths around 3.0 and 3.6 nm on two edges of an insulating island. [Lau et al.](https://doi.org/10.1103/PhysRevMaterials.3.054206) showed that atomic termination can move the edge Dirac point into the bulk bands.

A useful next comparison would hold the transverse lattice size fixed and vary strain for two chemically distinct terminations. Test the bulk response and a symmetry-preserving fit first. Then compare decay profiles and two-, three- and four-cell edge weights as width increases. The four-strain data here cover bulk projections. Only +1.0% has this edge calculation.
