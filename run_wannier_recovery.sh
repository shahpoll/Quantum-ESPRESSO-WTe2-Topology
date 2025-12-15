#!/bin/bash
echo "Starting Wannier Recovery (Skipping NSCF)..."

echo "1. Pre-Processing (wannier90 -pp)..."
/opt/bin/wannier90.x -pp wte2
if [ $? -ne 0 ]; then echo "W90 -pp Failed"; exit 1; fi

echo "2. Projection (pw2wannier90)..."
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw2wannier90.x < wte2.pw2wan.in > wte2.pw2wan.out
if [ $? -ne 0 ]; then echo "PW2WAN Failed"; exit 1; fi

echo "3. Wannierization (wannier90)..."
/opt/bin/wannier90.x wte2
if [ $? -ne 0 ]; then echo "Wannier Failed"; exit 1; fi

echo "4. Z2 Calculation (postw90 - if available, else done)..."
# Check if postw90 exists, otherwise wannier90 handles it if 'berry=true' is set (not yet)
# We will do Z2 in next step if this succeeds.

echo "WANNIER RECOVERY COMPLETE"
