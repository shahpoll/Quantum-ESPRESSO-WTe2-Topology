#!/bin/bash
# run_bands_hailmary.sh

echo "Waiting for SCF to complete..."
grep "JOB DONE" wte2.scf.out
if [ $? -ne 0 ]; then echo "SCF not done yet!"; exit 1; fi

echo "Running Bands (Hail Mary)..."
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw.x < wte2.bands.in > wte2.bands.out

echo "Checking for Parity Results..."
grep -A 100 "Band Structure" wte2.bands.out | grep -v "k ="
