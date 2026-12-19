# Strain benchmark results

Gaps in meV. All momenta are fractional reciprocal coordinates. Refined results include the uniform grid and local patches.

| Density mesh | Cutoffs (Ry) | Strain (%) | Points | Indirect | Min direct | VBM k | CBM k | Min direct k |
|---|---:|---:|---:|---:|---:|---|---|---|
| 12x6x1 | 90/360 | -0.5 | 347 | -165.70159 | 144.85652 | (0, 0, 0) | (0.164388, 0, 0) | (0.1295573, 0, 0) |
| 12x6x1 | 90/360 | +0.0 | 331 | -124.16418 | 141.52218 | (0, 0, 0) | (0.1608073, 0, 0) | (0.1305339, 0, 0) |
| 12x6x1 | 90/360 | +0.5 | 331 | -84.88673 | 138.59953 | (0, 0, 0) | (0.1572266, 0, 0) | (0.1308594, 0, 0) |
| 12x6x1 | 90/360 | +1.0 | 357 | -47.56823 | 135.10884 | (0, 0, 0) | (0.1542969, 0, 0) | (0.1315104, 0, 0) |
| 18x9x1 | 90/360 | -0.5 | 347 | -165.57452 | 144.88403 | (0, 0, 0) | (0.164388, 0, 0) | (0.1295573, 0, 0) |
| 18x9x1 | 90/360 | +0.5 | 331 | -83.75924 | 138.28816 | (0, 0, 0) | (0.1572266, 0, 0) | (0.1311849, 0, 0) |
| 18x9x1 | 110/440 | -0.5 | 347 | -165.60221 | 144.88542 | (0, 0, 0) | (0.164388, 0, 0) | (0.1295573, 0, 0) |

## Central difference across ±0.5%

| Sampling and density | Indirect (meV per 1%) | Min direct (meV per 1%) |
|---|---:|---:|
| Uniform bands, baseline density | +83.98521 | -1.71637 |
| Refined bands, baseline density | +80.81486 | -6.25699 |
| Refined bands, denser density | +81.81528 | -6.59587 |

At −0.5%, the 110/440 minus 90/360 Ry comparison on the denser density mesh gives -0.02769 meV indirect and +0.00139 meV minimum direct.

## Sampled long-edge overlap boundaries

Fractional positive parallel momenta bracket adjacent opposite-sign slices.

| Strain (%) | Last overlap | First separation | Left gap (meV) | Right gap (meV) |
|---:|---:|---:|---:|---:|
| -0.5 | 0.093750 | 0.096354 | -7.438 | +0.886 |
| +0.0 | 0.078125 | 0.080729 | -6.665 | +0.847 |
| +0.5 | 0.062500 | 0.065104 | -3.825 | +2.684 |
| +1.0 | 0.044271 | 0.046875 | -2.904 | +2.233 |

## +1.75% baseline extension

Sampled indirect gap **+5.492 meV** and minimum direct gap **129.862 meV** on the relaxed 12 × 6 × 1 density.
The [fixed-ion control](../mesh_width/README.md) changes the electronic settings at those same coordinates. The rows below instead use separately relaxed geometries.

## Relaxed controls at +1.75%

All four cases share 1,370 sampled momenta. The spread measures sensitivity to the settings. A higher tensile cutoff still needs testing. [Data and protocol](../relaxed/README.md)

| SCF mesh | Smearing (Ry) | Indirect (meV) | Min direct (meV) |
|---|---:|---:|---:|
| 18x9x1 | 0.005 | +11.04675 | 128.69062 |
| 18x9x1 | 0.010 | +7.38388 | 129.42075 |
| 24x12x1 | 0.005 | +11.33638 | 128.56962 |
| 24x12x1 | 0.010 | +7.49720 | 129.27286 |

## Matched +1.0% control

| Band search | Indirect (meV) | Min direct (meV) | VBM k | CBM k | Min direct k |
|---|---:|---:|---|---|---|
| Earlier refined search | -47.56823025 | 135.10884238 | (0, 0, 0) | (0.1542969, 0, 0) | (0.1315104, 0, 0) |
| Cumulative search | -47.56823025 | 135.10884240 | (0, 0, 0) | (0.1542969, 0, 0) | (0.1315104, 0, 0) |

Both searches use the same +1.0% density. The cumulative search retains earlier points and adds the half-shifted 96 × 48 × 1 grid and five rounds of local refinement.
