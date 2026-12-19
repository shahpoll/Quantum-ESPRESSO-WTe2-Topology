# ICAP 2025 archive for monolayer WTe₂

[Return to the strain study](../README.md)

How closely can a spinor Hamiltonian reproduce the bands used to study monolayer WTe₂? This archive revisits the six-atom calculation presented at ICAP 2025. It includes the archived Quantum ESPRESSO (QE) band energies, the 44-orbital Wannier90 model, and Python code to test both.

The structure, pseudopotentials and number of valence electrons differ from those in the strain study. The archived path cannot supply its zero-strain reference.

**The Hamiltonian reproduces all 14,300 saved Wannier energies within 0.0127 meV.** Comparing the same model with QE at 75 path momenta outside the input mesh gives a **29.81 meV RMS difference** for the two ranks around neutral filling. The first result checks how we read the Hamiltonian. The second measures how the two archived spectra differ between mesh points.

> **Correction to the original release.** The claims of a verified Z₂ index, helical edge states, a quantized spin Hall plateau and a 5 meV fit are withdrawn. The original QE and Wannier runs carry convergence warnings. The [correction record](corrections.md) traces each claim to its source, including the reports and talk.

![QE and reconstructed Wannier bands along Γ → X → M → Γ → Y, with the signed differences below. The largest discrepancy is on Γ to X.](../figures/bands.png)

The displayed zero is the archived non-self-consistent (NSCF) mesh reference, −2.8364 eV. Open symbols show QE ranks 52 and 53. Solid lines connect Wannier ranks 26 and 27 evaluated at the same momenta. The lower panel uses the unshifted difference in each pair. [Every plotted value](../results/path.tsv) · [Rank assignment and uncertainty](methods.md)

## What the archive supports

- **Bulk bands.** The closest same-momentum separation on the recorded QE path is 92.9 meV. The upper band reaches its minimum on Γ to X and the lower band reaches its maximum on Γ to Y, giving a signed indirect gap of −298.2 meV. These describe the printed path. The full-zone minimum direct gap and the numerical uncertainty of the physical gap remain open.
- **Interpolation.** Dividing each hopping block by its multiplicity and using the shortest periodic images for each orbital pair changes the reconstruction substantially. The maximum discrepancy drops from 714.18 to 175.93 to 0.0127 meV as those corrections are applied. [Comparison script](../scripts/calc_rms.py) · [Numerical results](../results/metrics.json)
- **Ribbon.** An energy crossing selected a state spread across about 28 of 30 cells. Corrected hoppings yield examples with strong boundary weight, but a necessary time-reversal check fails away from the input mesh. [Eigenvector and symmetry checks](corrections.md)
- **Optical response.** The archived Kubo file gives a symmetric optical response versus photon energy. Its nonzero xy component conflicts with the mirror symmetry of the recorded cell. [Corrected real and imaginary components](../figures/optical.png)

## Reproduce the analysis

Use Python 3.13 from the repository root. The replay uses the bundled public data and runs locally on a CPU. The dependency installation is the only step that needs package downloads.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/reproduce.py
python -m unittest discover -s tests -v
```

The replay verifies the source checksums, recalculates the spectra and ribbon eigenvectors, compares the numerical outputs with [the reference tables](../results/metrics.json), and writes fresh tables and plots under `build/`. For the energy comparisons alone, run `python scripts/calc_rms.py`. The [archived inputs](../inputs/README.md) document what the original calculations requested. The [methods](methods.md) include instructions for independently extracting the QE tables.

## Conference record

Shahriar Pollob presented the ICAP 2025 contribution with Apu Das, Mohammad Dilwar Ali Alvee and M. Shahnoor Rahman. The abstract describes a workflow for preparing a model for topological diagnostics. This repository correction is a subsequent reanalysis by the maintainer using public files. [Abstract 171, p. 144](https://icap2025.sust.edu/ICAP_2025_Abstract_Book_Final.pdf#page=144) · [Conference programme](https://icap2025.sust.edu/schedule.pdf#page=12) · [MIT license](../LICENSE)
