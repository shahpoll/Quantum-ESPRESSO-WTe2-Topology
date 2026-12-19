# Ideal long edge at +1% strain

This separate follow-up by Shahriar Pollob examines a ribbon cut from a strained monolayer of 1T′-WTe₂. It combines a survey at 15 momenta with a finer scan of two states. The [edge study](../../docs/edge-study.md) explains the projected bulk gap, the selection criteria and how the edge-weight threshold changes the result.

![Survey of projected bulk bands and discrete ribbon levels, with a finer scan of the probability in the outer three cells.](localized-p010.png)

The horizontal coordinate q is momentum along the edge in units of the long-axis reciprocal vector. Panel (a) overlays the [DFT projection](projected-p010.tsv) with [64-cell levels](localized-p010.tsv) that also qualify at 40 cells. Fourteen levels appear as seven diamonds because opposite sides nearly coincide. Panel (b) uses [49 momenta](diagnostics/localization.tsv). Within each width the smaller of the two side weights determines when both sides reach the dashed 50% line.

## Replay the saved figure

From the repository root, use the [project dependencies](../../requirements.txt) and choose a new output name. The plotter checks the SHA-256 digests of all three tables before drawing the figure. It performs no electronic structure calculation.

```sh
python3 -B benchmark/long_edge/plot_ribbon.py --snapshot --output ribbon-snapshot.png
python3 -B -m unittest discover -s benchmark/long_edge -v
python3 -B -m unittest discover -s benchmark/long_edge/diagnostics -v
```

The [diagnostic tests](diagnostics/README.md) also check how the first passing momentum changes at 49%, 50%, 51% and 55% weight. The commands below concern a separate calculation of the 15 survey slices.

## Recalculate from a matching model

The original density, QE schema, pseudopotentials, wavefunctions, Wannier model files, full validation arrays and complete ribbon state records are absent from this package. A fresh calculation requires independently obtaining or regenerating those inputs. The digest below identifies one saved density. A new converged run can give a different file digest. Check the geometry, band ranks, potential reference and numerical agreement explicitly. The analysis uses the original energy reference and DFT tables throughout. Do not apply it unchanged to another strain, cell, reference or fit.

Use the converged charge density of the relaxed +1.0% cell (12 × 6 × 1 density mesh, 90/360 Ry, 0.01 Ry Marzari-Vanderbilt smearing). Its SHA-256 is `6f6a9383054119c27ac4f85413e19318ecd225451827b628674f90bb74068c42`. Stage its density, schema and matching fully relativistic W and Te pseudopotentials in a new scratch save directory under the prefix in [nscf.in](nscf.in). Point the pseudopotential directory at those files. Use the same relaxed coordinates, cell and saved energy reference throughout.

1. Run the full-mesh NSCF and verify all 72 portable spinor wavefunctions against the ordered training momenta. [QE input](nscf.in)
2. Generate the neighbour list with `wannier90.x -pp p010_long`. Run `pw2wannier90.x -in interface.in`, then `wannier90.x p010_long`. Preserve the input, convergence log, real-space Hamiltonian, pair translations and Wannier90 band path. [Spinor projection and windows](p010_long.win) · [Interface input](interface.in)
3. Use a separate run directory with the matching `p010_long.win`, `.wout`, `_hr.dat`, `_wsvec.dat`, `_band.kpt` and `_band.dat` files. Set `BENCHMARK` to the absolute path of this repository's `benchmark` directory. Run the commands there with NumPy, SciPy and Matplotlib installed. Use a new directory for each attempt so that prior evidence is preserved.

```sh
python3 "$BENCHMARK/long_edge/replay.py" validate
python3 "$BENCHMARK/long_edge/replay.py" ribbon
python3 "$BENCHMARK/long_edge/plot_ribbon.py" --run --output ribbon-rerun.png
python3 "$BENCHMARK/long_edge/replay.py" check
```

The [checked runner](replay.py) wraps the [original numerical implementation](analyze.py). Calling the implementation directly skips provenance checks. Validation saves the metrics and per-momentum errors. All six tests must pass. The runner binds the result to model files, analyzer code and DFT references using SHA-256. The ribbon stage checks those files, computes the spectra and writes `ribbon.json`, `ribbon-states.tsv` and a fresh `localized-p010.tsv`. Plotting with `--run` verifies both receipts and regenerates the table in memory. It draws only the survey in panel (a). The 49-point scan came from a separate calculation and is available here as an archived table. The plotter refuses to overwrite a file.

The optional final `check` command can also operate on an original `ribbon.json` without receipts. It requires byte-for-byte identity between the exported rows and the bundled table, including ordering and printed digits. It checks table reproduction only. Tiny solver differences can break exact identity. Inspect any discrepancies in physical units and review state assignments before drawing scientific conclusions.

The projection input is the original 15-row +1.0% export, with the integer reciprocal-coordinate ticks retained for its checksum. The same energies appear in the [four-strain table](../data/projected-extrema.tsv). The full ribbon calculation records projected bulk edges, side weights and middle-third weights. The compact table keeps only the qualifying states and their width comparisons. The ideal termination and sampled energy and momentum windows bound any localization claim.

The reference input uses a preconditioned localization search with 100 conjugate-gradient steps between resets. It converged in 303 iterations at the original tolerance of 10⁻⁷ Å² over eight iterations. The table gives every qualifying 64-cell eigenstate, its same-side 40-cell match, and the clearance from the nearer projected bulk edge. Energies use the QE reference. The edge weight covers the outer three cells on the named side. [Qualifying states](localized-p010.tsv) · [Results and interpretation](../../docs/edge-study.md#results-for-the-ideal-long-edge)
