#!/bin/bash
# run_surgical.sh

echo "Starting Surgical Optimization Run..."
echo "Step 1: SCF (ecutwfc=60, ecutrho=300)"
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw.x < wte2.scf.in > wte2.scf.out
if [ $? -ne 0 ]; then echo "SCF Failed"; exit 1; fi

echo "Step 2: Bands (Parity Check)"
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw.x < wte2.bands.in > wte2.bands.out
if [ $? -ne 0 ]; then echo "Bands Failed"; exit 1; fi

echo "Checking Results..."
grep "Estimated max dynamical RAM" wte2.bands.out
grep "JOB DONE" wte2.bands.out
