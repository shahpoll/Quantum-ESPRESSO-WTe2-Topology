# Reproducing the archive comparisons

## Data and provenance

The [ICAP snapshot](https://github.com/shahpoll/Quantum-ESPRESSO-WTe2-Topology/tree/4b915e4ac724cb99342bb848f8b02bf6eaabc625) supplies the Wannier90 log, Hamiltonian, band export, label file and the [input records](../inputs/README.md). The [public migration snapshot](https://github.com/shahpoll/Quantum-ESPRESSO-WTe2-Topology/tree/50a6583912087e5af571cef1b5db5184cd6cb260) supplies the orbital-pair translations, k-point list, optical spectrum and QE source logs. The Hamiltonian, band export and label file have identical Git blob IDs in the two snapshots. The [checksum manifest](../SHA256SUMS) covers every data file and the five retained input decks.

| Bundled record | Meaning |
| --- | --- |
| [Hamiltonian](../data/wte2_hr.dat) and [orbital images](../data/wte2_wsvec.dat) | Complex hopping matrices, real-space multiplicities and the images of each orbital pair |
| [Bands](../data/wte2_band.dat), [labels](../data/wte2_band.labelinfo.dat) and [momenta](../data/wte2_band.kpt) | All 44 Wannier energy ranks at 325 path stations |
| [Wannier log](../data/wte2.wout) | Lattice, mesh, localization history, spreads and the disentanglement warning |
| [QE path](../data/qe-path.tsv), [mesh](../data/qe-mesh.tsv) and [metadata](../data/qe.json) | Fractional k coordinates, spinor eigenvalues in eV, NSCF reference and convergence flags |
| [Optical spectrum](../data/wte2-kubo_S_xy.dat) | 401 samples of the complex symmetric xy component |

### Optional independent extraction

The bundled tables allow a complete offline replay after installing the dependencies. To check their derivation, place the three unmodified [SCF](https://github.com/shahpoll/Quantum-ESPRESSO-WTe2-Topology/blob/50a6583912087e5af571cef1b5db5184cd6cb260/wte2.scf.out), [NSCF](https://github.com/shahpoll/Quantum-ESPRESSO-WTe2-Topology/blob/50a6583912087e5af571cef1b5db5184cd6cb260/wte2.nscf.out) and [bands](https://github.com/shahpoll/Quantum-ESPRESSO-WTe2-Topology/blob/50a6583912087e5af571cef1b5db5184cd6cb260/wte2.dft_bands.out) outputs in `build/logs/` with their original names. Run from the repository root.

```sh
python scripts/extract_qe.py build/logs build/extracted
diff data/qe-path.tsv build/extracted/qe-path.tsv
diff data/qe-mesh.tsv build/extracted/qe-mesh.tsv
diff data/qe.json build/extracted/qe.json
```

The [extractor](../scripts/extract_qe.py) verifies SHA-256 before parsing. It checks the electron count and spin-orbit flag, reads the final eigenvalue blocks, and reconciles the printed Cartesian momenta with the path's crystal coordinates or the ordered 12 × 6 mesh. The archive prints eigenvalues to 0.0001 eV, with a rounding half-step of 0.05 meV. This is a precision limit on the files, separate from physical convergence.

## Internal reconstruction

For fractional k, each matrix element of H(R) contributes Hᵢⱼ(R) / (d(R) mᵢⱼ(R)) multiplied by the sum of exp[2πi k · (R + T)] over the mᵢⱼ(R) images T. Here d(R) is the multiplicity in the Hamiltonian header. Each image is specific to the translation **and** the orbital pair. All points have k_z = 0. The [reader](../scripts/hamiltonian.py) checks translation coverage and Hermiticity. It reconstructs the exact fractional points by interpolating each segment separately between label indices 1, 101, 156, 270 and 325, then checks the rounded coordinates against the saved k list. [Wannier90 file formats](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/files/)

Each row below compares all 44 sorted eigenvalues at all 325 stations with Wannier90's saved export. This includes Γ twice because both rows belong to the exported file.

| Reconstruction | RMS difference (meV) | Maximum absolute difference (meV) |
| --- | ---: | ---: |
| Original unweighted convention | 58.88073 | 714.18398 |
| Divide by real-space multiplicity | 17.52061 | 175.93023 |
| Also average orbital-pair images | 0.00337 | 0.01268 |

## Comparison with first-principles energies

Both QE calculations report a nonmagnetic, spin–orbit-coupled system with 52 electrons. Counting spinors once places the neutral-filling boundary between ranks 52 and 53. The reduced 44-dimensional Wannier subspace has different rank numbers. At Γ, Wannier ranks 26 and 27 match this QE pair. We use these fixed energy ranks across the path, checking the correspondence first at all 72 mesh points. Agreement on those input points is a calibration. At crossings, a sorted rank can change orbital character. The calculation measures energy differences and makes no wavefunction-identity assignment.

For each comparison, Δ = E(Wannier) − E(QE) at the same k, and RMS = √[Σ Δ² / N]. Both spectra use their archived energy scales with no fitted shift. Only the plot subtracts the common NSCF reference −2.8364 eV. This choice cancels in the differences. The saved logs identify matching cells and pseudopotential checksums, while the original density lineage and convergence remain uncertain.

| Comparison of two ranks per k | Number of energies | RMS (meV) | Maximum absolute difference (meV) |
| --- | ---: | ---: | ---: |
| Input mesh | 144 | 0.0293 | 0.0536 |
| All distinct QE path momenta | 160 | 28.86 | 220.43 |
| Path momenta outside the input mesh | 150 | 29.81 | 220.43 |
| Off-mesh QE rank 52 alone | 75 | 15.95 | 71.03 |
| Off-mesh QE rank 53 alone | 75 | 39.02 | 220.43 |

The QE path has 81 rows. Station 61 repeats Γ, leaving 80 distinct momenta. Five lie on the input mesh. We evaluate the reconstructed Hamiltonian directly at each QE point. The [row table](../results/path.tsv) marks mesh membership and which rows entered the unique count. The [metrics](../results/metrics.json) also include the earlier nearest-level comparison at the 32 distinct momenta common to both printed exports. Its 20.91 meV RMS uses a different sample and permits repeated use of the same model level.

For path gaps the definitions are minₖ[E₅₃(k) − E₅₂(k)] and minₖ E₅₃(k) − maxₖ E₅₂(k). The former is smallest at station 78. The latter combines −3.0910 eV at station 2 with −2.7928 eV at station 78. Extending the sampled set can only decrease either minimum gap for a fixed Hamiltonian.

## Ribbon and symmetry checks

The [ribbon calculation](../scripts/ribbon.py) uses open boundaries along y and Bloch phases exp(2πi kₓ Rₓ) along x. The original rule is tested on its original 30-cell matrix with unweighted hopping blocks. The corrected test uses 30 and 40 cells, with kₓ = ±0.20, ±0.30 and ±0.40 in fractional units. Each cell probability pⱼ sums squared eigenvector amplitudes over its 44 Wannier orbitals. The participation number is 1 / Σ pⱼ². These orbital-cell probabilities depend on the basis and cut.

We save all levels within ±0.30 eV of the NSCF reference. At each positive k, we select the level with the largest weight on either outer three-cell region. We compare with **every** opposite-momentum level in a wider ±0.60 eV interval and check the nearest distance is smaller than the 0.30 eV margin. This gives a necessary energy test only. The [correction record](corrections.md) explains why physical partner identification remains unresolved.

## Reproduction checks

The [driver](../scripts/reproduce.py) compares regenerated JSON fields and both numeric TSV tables to the checked-in values using absolute and relative tolerances of 10⁻⁷ in the table units. These tolerances measure reproducibility across eigensolvers. They carry no estimate of DFT accuracy. The three plots are redrawn from the verified data. [Return to the repository](../README.md)
