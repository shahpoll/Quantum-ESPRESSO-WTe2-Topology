# What the strain calculations establish

## Numerical checks

| Change | Signed indirect response | Minimum direct response |
|---|---:|---:|
| Refine the band grid at fixed 12 × 6 × 1 density | +83.99 to +80.81 | −1.72 to −6.26 |
| Refine the density from 12 × 6 × 1 to 18 × 9 × 1 and relax again | +80.81 to +81.82 | −6.26 to −6.60 |

Units are meV per percentage point of short-axis strain. Each row compares both ±0.5% endpoints under the indicated settings. The denser calculation includes the effect of any additional ionic relaxation. Its changes of +1.00 and −0.34 describe the observed mesh sensitivity. [Recomputed values](../benchmark/results/summary.md)

At −0.5% on the 18 × 9 × 1 density mesh, raising the cutoffs from 90/360 to 110/440 Ry changed the indirect gap by −0.02769 meV and the minimum direct gap by +0.00139 meV. The relaxed geometries agreed at the recorded precision and the sampled edge positions were identical. A single endpoint cannot give a cutoff uncertainty on a two-endpoint slope. The seven original cases share a Marzari-Vanderbilt smearing width of 0.010 Ry. This width controls integration over the Brillouin zone. It gives neither a physical temperature nor an error bar.

An initial unstrained force check had an SCF correction of 0.000214 Ry/bohr, comparable to its total force norm. Restarting from the saved density at 10⁻¹¹ Ry reduced the correction to 0.000019 Ry/bohr. The largest final force component satisfied the ionic criterion. Strain is relative to this 3.484070 Å short-axis reference. An ionic force check leaves the in-plane stress undetermined. Testing the strain origin requires a stress calculation or energies bracketing that length. The 20 Å cell height leaves about 15.8 Å between outer Te planes in adjacent images. A larger repeat height remains to be tested.

## Physical interpretation

The valence maximum occurs at Γ in these samples. On the denser density mesh, the conduction minimum moves from (0.1643880, 0, 0) under compression to (0.1572266, 0, 0) under tension. The direct-gap minima occur at different momenta from those conduction minima. These positions explain why a high-symmetry plot or a single Γ-point gap does not reproduce the two reported responses. The positive representatives are shown. [Edge locations for all seven cases](../benchmark/results/summary.md)

A negative signed indirect gap establishes overlap for that Hamiltonian. Finite sampling gives upper bounds on both the true indirect gap and the minimum direct separation of the fixed-density bands. The modeled mechanical condition fixes the transverse lattice length. A sample free to contract has a different strain path.

For the slopes, the +0.5% endpoint still needs the 110/440 Ry cutoff test, and both inner endpoints need a paired lower-width test. These checks address numerical sensitivity within PBE. The exchange-correlation approximation, possible substrate effects, and experimental conditions remain separate physical questions. No total uncertainty interval or gap-opening strain is assigned here.

## The small positive gap at +1.75%

Each row uses one baseline potential. Each pair gives the signed indirect gap and minimum direct separation in meV.

| Strain | Uniform 24 × 12 alone (91 points) | Half-shifted 96 × 48 alone (1,152 points) | Cumulative search | Distinct points in union |
|---|---:|---:|---:|---:|
| +1.0% | −41.46 / 147.12 | −44.08 / 139.79 | −47.57 / 135.11 | 2,175 |
| +1.75% | +16.69 / 143.51 | +8.60 / 135.55 | +5.49 / 129.86 | 1,679 |

The half-shifted grid excludes Γ and the lines at kₓ = 0 and kᵧ = 0. Adding that grid and five rounds of local refinement retained the earlier extrema at both strains. The cumulative searches include earlier samples, including additional projection points at +1.0%. An unchanged result gives no bound on missed pockets. [Earlier +1.0% control](../benchmark/results/summary.md#matched-10-control) · [Cumulative +1.75% stages](../benchmark/data/tensile-search.json)

At +1.75%, the [fixed-ion comparison](../benchmark/mesh_width/README.md) crosses two density meshes (12 × 6 × 1 and 18 × 9 × 1) with two widths (0.010 and 0.005 Ry). On 177 shared momenta, the signed indirect gaps span +4.543 to +5.492 meV and the minimum direct separations span 129.862 to 130.372 meV. The observed 0.949 meV and 0.510 meV ranges describe sensitivity at this geometry only. Each calculation finds the valence maximum at Γ and conduction minimum at (462/3072, 0, 0). The sampled direct minima lie at neighboring points (405/3072, 0, 0) and (404/3072, 0, 0). In two cases the two values differ by less than 0.001 meV.

The baseline maximum force component was 0.00007946 Ry/bohr. The three other settings give 0.000315 to 0.000705 Ry/bohr, all above the 0.0001 Ry/bohr criterion. This motivates a second comparison that allows each structure to relax.

In the [separately relaxed calculations](../benchmark/relaxed/README.md), the 18 × 9 × 1 and 24 × 12 × 1 meshes each use both widths. All four final geometries meet the force criterion. On 1,370 common momenta, narrowing the smearing increases the indirect gap from +7.384 to +11.047 meV on the first mesh and from +7.497 to +11.336 meV on the second. The largest change between meshes at fixed width is below 0.30 meV. Both the self-consistent potential and the geometry can contribute. The different mesh pairs and k samples prevent isolating the effect of relaxation by subtracting the two comparisons.

The narrow-width optimizations reported BFGS warnings. The band runs printed floating point flags after completion. The [run notes](../benchmark/relaxed/README.md#limits) record the outstanding checks. Separate variations of tensile cutoffs, force tolerance and cell height remain open. Intermediate strains could narrow the sampled interval of sign change. The compressed-endpoint cutoff shift cannot bound the tensile gap.

## Comparison with Zhao and colleagues

In supplementary Fig. S5(b), Zhao et al. vary the **short** lattice constant, which they call *b*. Their closest PBE curve holds the **long** axis, which they call *a*, at 6.30 Å. Here these same physical directions are called *a* and *b*, respectively, and the long axis is 6.292419 Å. Both calculations show the signed gap increasing under short-axis tension. [Zhao et al., supplementary Fig. S5(b)](https://arxiv.org/pdf/2009.11472#page=23)

| Our short-axis length (Å) | 3.466650 | 3.484070 | 3.501491 | 3.518911 |
|---|---:|---:|---:|---:|
| Short-axis strain (%) | −0.5 | 0 | +0.5 | +1.0 |
| Baseline signed indirect gap (meV) | −165.70 | −124.16 | −84.89 | −47.57 |

The paper uses lattice lengths in flat regions for its percentage scale. Comparing absolute lengths avoids conflating its strain origin with the relaxed reference here. The supplement does not specify an identical internal-relaxation protocol. Agreement is assessed for the direction of the calculated PBE trend. Its main-text Fig. 1 uses HSE03. The tunneling measurements on supported films probe a different observable from the signed PBE band overlap. [Paper and supplement](https://doi.org/10.1103/PhysRevLett.125.046801)

For the earlier Wannier fit, conductivity figure and ribbon captions, see the [historical evidence review](corrections.md).
