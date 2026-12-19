# Historical calculation settings

These five decks document the calculation behind the archive. Use the [replay instructions](../README.md) to reproduce the numerical comparisons. A new electronic-structure calculation would require a newly converged density, saved wavefunctions, compatible pseudopotentials and a consistent Wannier export.

| Stage | Recorded settings | Interpretation |
| --- | --- | --- |
| [SCF](wte2.scf.in) | 64 spinor states, 12 × 6 × 1 automatic mesh, 0.001 Ry smearing, 10⁻⁸ Ry electronic threshold | The available log failed to converge within 100 iterations. |
| [NSCF](wte2.nscf.in) | 70 spinor states, 72 explicit points, 0.001 Ry smearing, 10⁻⁵ Ry input threshold | This mesh supplies the −2.8364 eV reference. Six eigenvalue warning lines occur. |
| [Band path](wte2.dft_bands.in) | 72 spinor states, 20 intervals per segment, 0.010 Ry smearing, 10⁻⁸ Ry input threshold | 81 printed points including the second Γ and 26 eigenvalue warning lines. |
| [QE interface](wte2.pw2wan.in) | Spinor export of overlaps and projections | The archive does not supply the physical spin operator in the final gauge. |
| [Wannier90](wte2.win) | 70 input states, 44 functions, W d and Te p projections, 12 × 6 × 1 mesh, outer window [−15, 40] eV, inner window [−10, 2] eV | Disentanglement used 200 iterations and missed its target. Localization ran for 100 iterations. |

The six-atom W₂Te₄ calculation used QE 7.4.1, nonmagnetic PBE with spin-orbit coupling, relativistic PAW datasets and 60/720 Ry wavefunction/density cutoffs. The original QE output identifies the W and Te datasets by MD5 as `51235a9978e123729cef7a6d558439d4` and `6ffde90f16471d786941b44326de665d`. The cell height is 20 Å including the layer.

The bands input lists in-plane lengths of 3.495047 and 6.331407 Å. The [bands output](https://github.com/shahpoll/Quantum-ESPRESSO-WTe2-Topology/blob/50a6583912087e5af571cef1b5db5184cd6cb260/wte2.dft_bands.out#L50-L115) explicitly reads the atomic positions and cell from saved data. The printed lattice parameter and axes agree to their precision with the [Wannier log](../data/wte2.wout) at 3.493893 and 6.328959 Å. We compare the output coordinates. No inference about the identity of the charge-density file follows from a shared prefix.

The QE decks retain their public contents. The Wannier deck preserves the active options of the [archived file](https://github.com/shahpoll/Quantum-ESPRESSO-WTe2-Topology/blob/4b915e4ac724cb99342bb848f8b02bf6eaabc625/inputs/wte2.win) with misleading inactive comments removed. Its plotting options were commented out. The exported band files are supplied separately. This deck alone cannot reproduce the full sequence of historical exports.

[Sources and table extraction](../docs/methods.md) · [Correction record](../docs/corrections.md)
