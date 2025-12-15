# Computational Study of Topological Semimetal 1T'-WTe2

**Author:** Shahriar Pollob  
**Date:** December 2025  
**Status:** Geometry Stabilized | Benchmarking Completed

## Project Goal
To establish a reproducible Quantum ESPRESSO workflow for extracting the Z2 topological invariant of the 1T'-WTe2 monolayer using PBE+SOC functionals.

## Key Outcomes

### 1. Structural Phase Stability (Success)
We successfully relaxed the monolayer structure using a robust Variable-Cell Relaxation (`vc-relax`) protocol. 
- **Final Energy:** -2982.40 Ry
- **Lattice Parameters:** a = 3.51 Å, b = 6.32 Å
- **Symmetry:** Preserved `P2_1/m` (Inversion Symmetry maintained).
- **Visualization:** 
  - `wte2_structure.svg`: Crystal structure (Zigzag Chains).
  - `convergence_plot.svg`: Energy minimization history.
  - *Note:* Both are zero-dependency SVGs viewable in any browser.

### 2. Computational Benchmarking (The Hardware Wall)
A significant portion of this study focused on defining the hardware requirements for heavy-fermion topological simulations.
- **Problem:** WTe2 requires high density cutoffs (`ecutrho > 480 Ry`) for PAW stability and >56 spinor bands for Wannierization.
- **Finding:** This combination requires **>16 GB of Dynamic RAM** per MPI rank.
- **Conclusion:** Simulation of the Z2 invariant (Wannier/Parity) is not feasible on <16GB nodes. The workflow has been validated but is paused pending migration to an HPC cluster.

## Repository Structure
- `/01_Geometry`: Relaxed coordinates and input files.
- `/02_Electronic_State`: Converged SCF electronic density.
- `/03_Topology_Attempt`: The optimized NSCF/Wannier inputs ready for Cluster execution.
