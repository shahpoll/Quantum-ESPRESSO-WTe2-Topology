#!/bin/bash
# run_god_mode.sh

echo "GOD MODE ACTIVATED: Running on RTX 4090 + 57GB Mem"
date

# 0. Clean start
# rm -rf tmp/*  <-- SKIPPING: Preserving successful SCF data

# 1. SCF (Required for Charge Density)
echo "1. SCF - SKIPPING (Already Done)"
# /opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw.x < wte2.scf.in > wte2.scf.out
# if [ $? -ne 0 ]; then echo "SCF Failed"; exit 1; fi
# echo "SCF Done."

# 2. Parity Check (Bands)
echo "2. Starting Parity Check (Bands)..."
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw.x < wte2.bands.in > wte2.bands.out
if [ $? -ne 0 ]; then echo "Bands Failed (Proceeding anyway...)"; else echo "Bands Done."; fi

# 3. NSCF (For Wannier)
echo "3. Starting NSCF..."
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw.x < wte2.nscf.in > wte2.nscf.out
if [ $? -ne 0 ]; then echo "NSCF Failed"; exit 1; fi
echo "NSCF Done."

# 4. Wannier Generation
echo "4. Starting Wannier90..."
/opt/bin/wannier90.x -pp wte2
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw2wannier90.x < wte2.pw2wan.in > wte2.pw2wan.out
/opt/bin/wannier90.x wte2
echo "Wannier90 Done."

echo "GOD MODE COMPLETE"
date
