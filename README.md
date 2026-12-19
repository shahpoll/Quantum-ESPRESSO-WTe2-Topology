# Strain, topology and edge spin in monolayer 1T′-WTe₂

At **+1% short-axis strain**, two bulk calculations support **ν = 1** for the lower bands of monolayer WTe₂. The bands still overlap in energy. In an ideal ribbon, states on the same edge at opposite momenta show a **local helical spin texture**.

[Bulk topology](#bulk-topology-at-1-strain) · [Edge localization](#edge-localization) · [Helical spin texture](#local-helical-spin-texture) · [Ribbon connectivity](#ribbon-connectivity) · [ICAP corrections](docs/corrections.md)

## Strain and band overlap

In these PBE calculations with spin-orbit coupling, the **signed indirect gap** rises from **−124.16 meV** at zero strain to **−47.57 meV** at +1.0% and **+5.49 meV** at +1.75%. The **minimum direct gap decreases** over the same interval, from 141.52 to 129.86 meV.

![The indirect gap increases with short-axis strain while the minimum direct gap decreases. At +1.75% four separate ionic relaxations give positive sampled indirect gaps.](benchmark/results/strain-response.png)

**(a)** The indirect gap compares the conduction minimum and valence maximum anywhere in the sampled zone. Negative values mean band overlap. **(b)** The direct gap compares both bands at the same momentum before taking the minimum. **(c)** Each point uses a separate relaxation at +1.75%. Lines connect calculated points as a guide to the eye. [Numerical tables](benchmark/results/summary.md) · [Methods](benchmark/README.md) · [Convergence checks](docs/validation.md)

> **ICAP 2025 correction.** The [conference calculation](docs/icap.md) used a different structure and pseudopotentials. Its −298.2 meV path gap belongs to that archive. The original claims of a verified Z₂ index, helical edge states, quantized spin Hall conductivity and a 5 meV fit are [withdrawn](docs/corrections.md).

### Which axis is stretched?

The short lattice vector *a* has a reference length of 3.484070 Å. The applied strain is the fractional change in this length. The long vector *b* stays at 6.292419 Å and the cell height at 20 Å. The strained cells relax internally. The zero-strain coordinates pass the same force criterion. This constraint matters because a free sheet could contract in the transverse direction.

![Three views of unstrained monolayer WTe₂. The dashed cell contains two tungsten and four tellurium atoms. Strain is applied along the short axis a.](benchmark/results/structure.png)

**(a)** The dashed rectangle encloses one unstrained W₂Te₄ cell. The red arrow marks the repeat length along the strain direction. **(b, c)** The oblique and side views show the tungsten sites (blue) between the two tellurium layers (gold). [Reference coordinates](benchmark/inputs/final.tsv) · [Drawing code](benchmark/geometry.py)

The sampled valence maximum stays at Γ. The conduction minimum lies away from Γ and moves towards it under tension. The smallest direct separation occurs at a third momentum. This is why a single gap at Γ misses both trends.

| Self-consistent mesh | Indirect response | Minimum direct response |
|---|---:|---:|
| 12 × 6 × 1 | +80.81 | −6.26 |
| 18 × 9 × 1 | +81.82 | −6.60 |

Responses are in meV per percentage point of short-axis strain, calculated from the difference between +0.5% and −0.5% with local refinement of the band extrema.

**How robust is the positive value at +1.75%?** The four [separately relaxed cases](benchmark/relaxed/README.md) give +7.38 to +11.34 meV on 1,370 common momenta. Changing the smearing width has a larger effect than changing the density mesh in these tests. A [fixed-position control](benchmark/mesh_width/README.md) uses 177 common momenta and a different pair of meshes. Its range is +4.54 to +5.49 meV.

A missed pocket can reduce a sampled gap. The narrow-width relaxations also reported optimization warnings, and the band runs printed [floating point flags](benchmark/relaxed/README.md#limits) after completion. **The calculations leave the critical strain unresolved.**

## Bulk topology at +1% strain

At +1% the sampled minimum direct separation between bands 124 and 125 is **135.11 meV**. The valence maximum lies **47.57 meV above** the conduction minimum at a different momentum. A gap between the two bands at every momentum would allow the lower 124 states to be classified together even in this semimetallic regime.

**Inversion parity.** Projecting inversion onto the lower 124 Quantum ESPRESSO spinors gives 30, 31, 31 and 31 odd-parity pairs at Γ, X, Y and M. The four factors multiply to −1, giving **ν = 1**. The 96 deeper bands omitted from the Wannier model contribute a factor of +1 at each point.

**Wilson loops.** The lowest 28 states of the 44-state Wannier model give odd crossing parity along both reciprocal directions at all three resolutions, with 48, 96 and 144 points per loop.

![Wilson phases on the finest mesh for loops along each reciprocal axis. The dashed line crosses the phase curves once in each panel.](benchmark/topology/wilson.png)

Each panel shows 28 phases over 73 transverse slices. Circles mark the crossings at 0.47 cycles. Changing the reference can change the count while leaving its parity odd. [Parity table, phase data and checks](benchmark/topology/README.md)

The index applies to this +1% structure. The sign change of the sampled indirect gap by +1.75% leaves the topology at that strain undetermined.

## Edge localization

At +1.0% the bulk bands still overlap, but an ideal long edge preserves momentum along the edge. At a fixed parallel momentum *q*, a ribbon level can lie between the projected bulk bands. Here *q* is measured in units of the long-axis reciprocal vector.

![Projected bulk gaps at four short-axis strains and the sampled intervals where each projected gap changes sign.](benchmark/results/overlap-map.png)

At zero strain the projected gap changes sign between *q* = 0.0781 and 0.0807. At +1.0% the crossing lies closer to Γ, between 0.0443 and 0.0469. The capped lines in (b) mark adjacent sampled momenta with opposite signs. [Projected extrema](benchmark/data/projected-extrema.tsv) · [Gap definition and analysis](docs/edge-study.md)

![Fourteen ribbon levels at five surveyed momenta. The lower pair gains boundary weight smoothly across 49 momenta, with a close view near 50 percent.](benchmark/long_edge/localized-p010.png)

**(a)** At +1.0%, 14 levels at five of 15 sampled momenta meet the localization and isolation criteria in both 40-cell and 64-cell ribbons. The two sides nearly coincide in energy, so the levels appear as seven diamonds.

**(b)** Following the lower pair over 49 momenta shows how the classification changes. In the 64-cell ribbon the smaller of the two outer-three-cell weights grows smoothly from 48.19% to 61.26%. The 50% cutoff defines a selection rule. The scan alone cannot establish protected conduction or a helical branch. [Threshold tests](docs/edge-study.md#how-the-localization-rule-changes-the-result) · [Saved states and replay](benchmark/long_edge/README.md)

## Local helical spin texture

For each momentum pair, the calculation identifies the time-reversed partner by wavefunction overlap before comparing spin and velocity. The spin operators come from the underlying Quantum ESPRESSO spinors. The graphs show all three components in the 64-cell ribbon, with *y* along the long edge and *z* normal to the sheet.

![Spin components at positive and negative momenta on the two edges of the 64-cell ribbon for the lower and upper branches.](benchmark/spin/spin-texture.png)

The black marks flag samples that miss at least one requirement when both widths and both edges are tested. The blank central intervals were outside the spin scan.

| Branch | Sampled momentum magnitudes | Passed all checks | What limited the count |
|---|---|---:|---|
| Lower | 1/12 to 1/6 | **33 of 35** | Two samples fell below the localization threshold |
| Upper | 1/8 to 1/6 | **14 of 17** | Three samples in the 40-cell ribbon failed partner, spin or tracking checks |

On the lower branch, spin and velocity reverse at all 35 sampled magnitudes. The 49-point localization scan above covers a smaller interval and answers a separate question. [All 208 paired observations, tests and exceptions](benchmark/spin/README.md)

![Lower branch on the left edge. Two states with nearly equal energy at opposite momenta have reversed longitudinal spin and group velocity.](benchmark/results/spin-velocity.png)

On the **left edge at q = ±3/32**, both levels lie 33.61 meV below the reference. From negative to positive momentum the longitudinal spin changes from −0.874 to +0.874 in units of ħ/2, while the group velocity changes from +117,555 to −117,550 m/s. Circles mark the same pair in all three panels. [Dispersion and velocity check](benchmark/spin/README.md#dispersion-and-velocity)

## Ribbon connectivity

Can we follow either localized branch continuously from the valence bands to the conduction bands? The calculation resolves two groups of states at Y. Both visible arms of the lower group approach the valence continuum. Both arms of the upper group approach the conduction continuum.

![Full spectrum from Γ to Y with a close view of the projected overlap near Γ. Filled and open symbols denote the two tracked arms.](benchmark/connectivity/connectivity.png)

**(a)** Blue and rust symbols show lower and upper pairs that meet the criteria at both widths. **(b)** Near Γ the shaded projected continua overlap. The identity of the tracked states through this region remains unresolved.

The corrected time-reversal test near Y compares opposite momenta, 95/192 and 97/192. It supports local pairing on the same edge. We have yet to demonstrate a continuous localized path between the bands, protection against backscattering or quantized spin Hall conductivity. [Tracking, corrected partner test and symmetry limits](benchmark/connectivity/README.md)

## Reproduce the results

Use Python 3.13 from the repository root. The checks run locally on a CPU after dependency installation.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/check_study.py
```

The [driver](scripts/check_study.py) checks the input records, recomputes gaps and projections, recounts the finest Wilson flows, tests the spin and ribbon records and rebuilds the archive comparisons. It writes the study figures to `build/benchmark/` and the ICAP figures to `build/figures/`.

This replay starts from saved band energies, parity records, Wilson phases and ribbon observables. Fresh Quantum ESPRESSO and Wannier90 calculations require [additional inputs](benchmark/inputs/README.md) and [model files](benchmark/long_edge/README.md#recalculate-from-a-matching-model).
