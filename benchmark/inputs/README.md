# Source inputs for eight WTe₂ bulk calculations

The eight original cases comprise the unstrained pilot, six strain and sensitivity runs through +1.0%, and the +1.75% extension. [cases.tsv](cases.tsv) connects each input to its coordinate parent, density mesh, cutoff, largest final force component, point counts and recorded charge-density SHA-256. [final.tsv](final.tsv) gives all 48 Cartesian positions and orthogonal cell lengths in bohr. The first seven cases retain the original geometry table's 12 decimal places. The final six rows come directly from the [relaxed +1.75% record](p0175.json). Its first W atom has y = 11.50108118850368 bohr. The +1.75% **starting** input has y = 11.50318131229814 bohr.

Four [separately relaxed controls](../relaxed/README.md) at +1.75% have their own final geometries, force records and band energies. The eight input cases here exclude those controls.

## Check a standalone copy

Run these commands from this directory with Python 3.10 or later. All commands are offline. None runs Quantum ESPRESSO.

```sh
python3 -B verify.py
python3 -B verify.py --data ../data
python3 -B decks.py restart p010
python3 -B decks.py bands p0175-matched 1
```

The first command needs only this directory. It checks the [file manifest](SHA256SUMS), input settings, affine starting coordinates, final cells, +1.75% structure, four reconstructed restart hashes, and the point lists in every rendered band batch. It also compares the zero-strain point set with the original pilot stages. The second command additionally requires the five benchmark tables listed in [data.sha256](data.sha256). It checks the seven shared geometries and nine exported point sets, then [replays the initial searches](search.py) using the saved band pairs. The last two commands print example inputs to standard output.

### External pseudopotentials

Supply both UPFs independently. Check them with `python3 -B verify.py --pseudo PATH_TO_UPFS`. Without this option the verifier explicitly skips the UPF check.

| File | SHA-256 | Header fields `atsym z nc nv iexc psfile` |
|---|---|---|
| W_nc_stringent.upf | `68e492ecba57697e6235fc2b1d2cac1bcffe37db5ac52654abda63037e923fb9` | W 74.00 10 4 4 both |
| Te_nc_stringent.upf | `7f292f052290a83a693bc6a4058f4829c25ad27bc226316d2956c38efedb2bc6` | Te 52.00 6 5 4 both |

The UPF 2.0.1 headers identify fully relativistic ONCVPSP 3.3.0 (08/16/2017), cite the [generator site](http://www.mat-simresearch.com/) and recommend [D. R. Hamann, Phys. Rev. B 88, 085117 (2013)](https://doi.org/10.1103/PhysRevB.88.085117). The citation instructions mention the GNU GPL. The available headers do not establish an exact download URL or unambiguous redistribution terms for either UPF. The files are omitted. A matching name or generator version alone cannot establish identity. Use [both hashes](pseudo.sha256).

## Reconstruct the density sequence

These are source inputs for QE 7.5. Keep each independent case and each fixed-density batch in separate scratch. The source inputs retain relative paths. For example, from a fresh run root, place verified UPFs in `inputs/pseudo/`, run the pilot SCF in `s0/`, its force check and each pilot band stage in separate subdirectories of `s0/`, and each strained relaxation in `CASE/relax/`. For rendered bands use `CASE/bands/BATCH/`. The paths resolve from the working directory of QE.

1. **Reference.** [scf.in](pilot/scf.in) starts at the endpoint of an earlier six-atom relaxation. Seed a fresh scratch for [force.in](pilot/force.in) with the completed SCF save tree including wavefunctions. This second SCF tightens the electronic threshold from 10⁻⁹ to 10⁻¹¹ Ry and supplies the band density. Zero strain was force-checked at fixed positions. Its earlier relaxation history is absent.
2. **Strains.** The [seven relaxation inputs](strains/) start independent densities. For ±0.5% scale the reference x positions with the short vector. Start +1.0% from relaxed +0.5% and +1.75% from relaxed +1.0%, scaling x at each step. Keep y and z initially unchanged. The 18 × 9 cases start from their corresponding 12 × 6 relaxed geometries. The 110/440 Ry compression starts at the 18 × 9, 90/360 Ry geometry. The two dense compression runs accepted their starting positions at the force tolerance. No tensile 110/440 Ry result is included.
3. **Restarts.** The recorded 180 s SCF and 900 s relaxation limits can stop an unfinished stage. Check electronic convergence, BFGS convergence where applicable, and the final force components. A successful process exit alone is insufficient. After a clean timed stop, preserve the checkpoint and reuse its scratch, prefix, executable and parallel layout. `decks.py restart CASE` reconstructs the restart input with limits of 1,800 s for the pilot or 2,400 s for relaxation. Four regenerated files match [archived SHA-256 digests](restart.sha256). For other cases this is the workflow recipe. It does not certify that a restart occurred.

## Fixed-density searches

Use the completed density of the corresponding case and check the geometry, SOC, 124 electrons, 148 spinor bands and cutoffs. Each band batch needs a fresh copy of the case's saved density, XML and UPFs under `scratch/PREFIX.save/`. Keep the original density unchanged. Its recorded hash identifies the historical file. A newly generated density needs its own provenance and numerical comparison.

- **Pilot.** The exact source files are [edge24.in](pilot/edge24.in), [local-patches.in](pilot/local-patches.in) and [minima-zoom.in](pilot/minima-zoom.in). The first uses a 24 × 12 × 1 NSCF grid. The other two request explicit points. Their union has 331 representatives.
- **Initial strain searches.** Mirror symmetry and time reversal reduce the same uniform grid to 91 representatives. Around the valence maximum, conduction minimum and minimum direct gap, add outer and inner patches. Refine around the noncentral extrema of the inner search in four steps. Fill missing neighborhoods in up to three passes. [search.py](search.py) gives the offsets. The initial 338 points at +1.75% were **reconstructed** from the matched energy table and those rules. The other seven initial sets came from the original energy table.
- **Matched searches.** At +1.0% and +1.75% add the 1,152 symmetry representatives of a half-shifted 96 × 48 × 1 mesh. Include competing local extrema within 10 meV. Use 5 × 5 neighborhoods with step sizes 16, 8, 4, 2 and 1 in units of 1/3072 of either reciprocal vector, updating candidate sites after each refinement. The +1.0% search also inherited earlier projection samples. The exported unions contain 2,175 and 1,679 points respectively.
- **Replay.** Each [point list](points/) contains integer x and y ticks with divisor 3072 and zero z. `decks.py bands SAMPLE BATCH` prints a reconstructed QE band input for a one-based batch of up to 16 sorted points. Use the case name or `p010-matched` or `p0175-matched`. The batch count is the point count rounded up after division by 16. These are new groupings of the unique points. The historical ordering, repeated anchors and every intermediate candidate list are unavailable. The rendered pilot band inputs also use this regrouping. Use the three source files above for the original pilot stages.

The supplement omits raw XML, densities, wavefunctions, checkpoints, complete transverse projection samples, build environment and fitted edge-model files. Its checks establish consistency of the input record. Independent convergence, full DFT reproduction and topology remain open.
