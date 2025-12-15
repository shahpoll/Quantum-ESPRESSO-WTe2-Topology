#!/bin/bash
echo "GOD MODE: Supervisor K-Point Fix Execution"
echo "Starting workflow from NSCF (Required for consistent wavefunctions)..."

# 1. NSCF (Re-run to match new fractional k-points)
echo "1. Running NSCF..."
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 2 /opt/qe741/bin/pw.x < wte2.nscf.in > wte2.nscf.out
if [ $? -ne 0 ]; then echo "NSCF Failed"; exit 1; fi
echo "NSCF Done."

# 2. Wannier90 Pre-processing
echo "2. Running wannier90 -pp..."
/opt/bin/wannier90.x -pp wte2
if [ $? -ne 0 ]; then echo "W90 -pp Failed"; exit 1; fi
echo "W90 -pp Done."

# 3. PW2WAN
echo "3. Running pw2wannier90..."
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw2wannier90.x < wte2.pw2wan.in > wte2.pw2wan.out
if [ $? -ne 0 ]; then echo "PW2WAN Failed"; exit 1; fi
echo "PW2WAN Done."

# 4. Wannier Minimization
echo "4. Running wannier90..."
/opt/bin/wannier90.x wte2
if [ $? -ne 0 ]; then echo "Wannier Failed"; exit 1; fi
echo "Wannier Done."

echo "SUPERVISOR FIX COMPLETE"
