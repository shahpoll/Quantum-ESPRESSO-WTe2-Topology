# Reproducing the relaxed-ion strain benchmark

From the repository root, install the [pinned dependencies](../requirements.txt) in a Python 3.13 environment. Run `sh benchmark/reproduce.sh` to regenerate the table and all eight study figures under `build/benchmark/`. The command uses the active Python environment and the saved energy and ribbon tables. [Computed gaps, slopes and momenta](results/summary.md) · [Numerical checks](../docs/validation.md)

At +1% strain, see the [bulk invariant](topology/README.md), [spin and velocity data](spin/README.md) and [ribbon connectivity](connectivity/README.md). Each supplement separates checks on the saved quantities from the original electronic structure calculation.

## Baseline calculations

**Reproducibility boundary.** The tables reproduce the numerical reductions and plots below. The [eight-case source supplement](inputs/README.md) includes the pilot SCF and force check, seven relaxation inputs, all final geometries and a fixed-density band input generator. From the repository root, run `python3 -B benchmark/inputs/verify.py --data benchmark/data` to check the inputs against the tables. Fresh DFT calculations require independently obtained, hash-matched pseudopotentials. The precise UPF distribution source, raw band outputs and full transverse samples for every projected extremum remain unavailable in the package. The older repository-root `inputs/` directory uses a different geometry and pseudopotential family. See the [long-edge case](long_edge/README.md) for additional model dependencies.

| Density mesh | Wavefunction / density cutoffs (Ry) | Short-axis strains (%) | Purpose |
|---|---|---|---|
| 12 × 6 × 1 | 90 / 360 | −0.5, 0, +0.5, +1.0 | Baseline strain dependence |
| 18 × 9 × 1 | 90 / 360 | −0.5, +0.5 | Paired density-mesh and ionic-relaxation sensitivity |
| 18 × 9 × 1 | 110 / 440 | −0.5 | Compression cutoff sensitivity |
| 12 × 6 × 1 | 90 / 360 | +1.75 | Separate relaxed tensile extension, saved extrema from the band search |

Quantum ESPRESSO 7.5 treated a neutral six-atom W₂Te₄ cell with fully relativistic PBE norm-conserving pseudopotentials, noncollinear spin-orbit coupling, 124 electrons and 148 spinor bands. All density meshes are unshifted. Marzari-Vanderbilt smearing was 0.01 Ry. The long vector was fixed at 6.292419 Å and the out-of-plane **cell height** at 20.000000 Å. The reference short vector was 3.484070 Å. Strained cells used fixed-cell BFGS ionic relaxation and a force threshold of 0.0001 Ry/bohr per component. The reference geometry passed a fixed-cell force check at an electronic threshold of 10⁻¹¹ Ry. [Original seven geometries](data/geometries.tsv) · [Cell lengths and Cartesian coordinates in bohr including +1.75%](inputs/final.tsv)

| Pseudopotential | SHA-256 |
|---|---|
| W_nc_stringent.upf | `68e492ecba57697e6235fc2b1d2cac1bcffe37db5ac52654abda63037e923fb9` |
| Te_nc_stringent.upf | `7f292f052290a83a693bc6a4058f4829c25ad27bc226316d2956c38efedb2bc6` |

## From band energies to gaps

Each row of `data/eigenvalues.tsv` represents one sampled momentum in one calculation. The case is identified by strain in percent, density mesh and wavefunction cutoff. Energies were extracted from the QE XML, converted from Hartree to eV, and kept in each cell's own potential reference. Cross-strain comparisons use energy **differences within each cell**. The density mesh sets the self-consistent potential. The separate, fixed-density band search starts from a 24 × 12 × 1 grid.

- `kx_frac`, `ky_frac`, `kz_frac` are fractional reciprocal coordinates. Each case contains the 91 representatives of its uniform band grid, using nonmagnetic time reversal and the verified mirror symmetry. They have `sampling=uniform`.
- `sampling=patch` marks the additional distinct momenta sampled around candidate extrema, including off-axis neighbors. The refined estimate uses the union of both sets. The full-zone grid is coarse relative to the final local patches.
- `band124_eV` and `band125_eV` are the two ordered spinor eigenvalues at neutral filling. With overlap and smearing, energy-reference crossings are a poor way to assign these two band ranks.
- The signed indirect gap is `1000 × (min E125 − max E124)`. The minimum sampled direct gap is `1000 × min(E125(k) − E124(k))`. Both are in meV. The central response divides the difference between the +0.5% and −0.5% values by one percentage point.

The analysis checks the case inventory, all 91 uniform momenta, unique coordinates, finite energies and band ordering before generating the outputs. The upstream runs also checked SOC, stoichiometry, electronic and ionic convergence, agreement at repeated momenta, and the local minima's neighbors. The tables suffice to repeat the band-edge analysis.

## Projection and tensile extension

The [projected gap map](results/overlap-map.png) uses 57 positive-side and zone-center slices at four strains, all on the 12 × 6 × 1 density at 90/360 Ry. Each row gives the parallel momentum (`ky_frac`), number of sampled transverse momenta (`n_kx`), the transverse momenta of the two extrema and their energies in eV. At fixed parallel momentum the script computes 1000 times the difference between the conduction minimum and valence maximum. It checks the result against the stored gap and finds adjacent negative and positive slices. Extra transverse samples can lower the separation. At both ±0.5% endpoints the same boundary brackets were recovered on common momenta with the 18 × 9 × 1 density. [Projected extrema](data/projected-extrema.tsv) · [Boundary intervals](results/summary.md#sampled-long-edge-overlap-boundaries)

The [strain figure](results/strain-response.png) uses the matched energy table for +1.75%. A separate search history records seven stages, comprising the initial 338-point search, the union with a half-shifted 96 × 48 × 1 grid, and five successive refinements around competing extrema. The coordinate pairs in this record are integer multiples of 1/3072 of the short- and long-axis reciprocal vectors, with zero out-of-plane momentum. Each entry summarizes all momenta accumulated up to that stage. [Tensile search history](data/tensile-search.json)

The matched energy table contains the union of sampled momenta for each fixed density, including earlier points and local refinements. It carries 2,175 distinct momenta at +1.0% (`p010`) and 1,679 at +1.75% (`p0175`). Both include the same 1,152 independent shifted-grid points. The +1.0% search also inherited points from the projection study. Coordinates in this table are fractional reciprocal coordinates, and the two energies are in eV. The reproduction script calculates both gaps and their momenta directly from these rows, compares the +1.0% control with its earlier 357-point result and checks the +1.75% gaps against the saved search history. [Matched band energies](data/matched-band-edges.tsv) · [Control comparison](results/summary.md#matched-10-control)

## Additional controls at +1.75%

The [fixed-ion calculations](mesh_width/README.md) retain the baseline geometry and compare 177 common momenta. The [four additional relaxations](relaxed/README.md) vary the density mesh and smearing width, relax each geometry and compare 1,370 common momenta. Panel (c) of the strain figure uses this second set. The two sets answer different questions.

The [crystal structure](results/structure.png) uses the force-checked zero-strain coordinates in [final.tsv](inputs/final.tsv). The [drawing code](geometry.py) translates the cell origin to center the W pair, repeats the cell in the plane and projects the resulting lattice along z, at an oblique angle and along x. The dashed outline encloses one six-atom cell. The paler sites in the top view are periodic copies. The panel scales differ, with equal length scales along both axes within each view.

Sticks join W and Te sites less than 3.0 Å apart in three dimensions. Each W in the central cell has six such neighbors, at distances of 2.727 to 2.838 Å. Some contacts coincide in projection. The finite drawings end at the outermost displayed sites. They represent periodic bulk structure. The sphere radii are illustrative.
