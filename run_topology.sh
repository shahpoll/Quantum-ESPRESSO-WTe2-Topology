#!/bin/bash
# run_topology.sh

# Task 1: Parity Check (Bands)
echo "Running Bands (Parity)..."
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw.x < wte2.bands.in > wte2.bands.out
if [ $? -ne 0 ]; then echo "Bands failed"; exit 1; fi

# Task 2: NSCF for Wannier
echo "Running NSCF (cg/60)..."
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw.x < wte2.nscf.in > wte2.nscf.out
if [ $? -ne 0 ]; then echo "NSCF failed"; exit 1; fi

# Task 3: Wannier Workflow
echo "Running Wannier90 -pp..."
/opt/bin/wannier90.x -pp wte2
if [ $? -ne 0 ]; then echo "Wannier -pp failed"; exit 1; fi

echo "Running PW2Wannier90..."
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw2wannier90.x < wte2.pw2wan.in > wte2.pw2wan.out
if [ $? -ne 0 ]; then echo "PW2Wannier90 failed"; exit 1; fi

echo "Running Wannier90 Minimization..."
/opt/bin/wannier90.x wte2
if [ $? -ne 0 ]; then echo "Wannier Minimization failed"; exit 1; fi

echo "Topology Recovery Workflow Completed."
