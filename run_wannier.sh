#!/bin/bash
# run_wannier.sh

echo "Starting Wannier90 Workflow..."

# 1. Verification of NSCF
if grep -q "JOB DONE" wte2.nscf.out; then
    echo "NSCF verified."
else
    echo "NSCF not done or failed. Exiting."
    exit 1
fi

# 2. Wannier90 Pre-process
echo "Running Wannier90 -pp..."
/opt/bin/wannier90.x -pp wte2
if [ $? -ne 0 ]; then echo "Wannier90 -pp failed"; exit 1; fi

# 3. PW2Wannier90
echo "Running PW2Wannier90..."
/opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw2wannier90.x < wte2.pw2wan.in > wte2.pw2wan.out
if [ $? -ne 0 ]; then echo "PW2Wannier90 failed"; exit 1; fi

# 4. Wannier Minimization
echo "Running Wannier90 Minimization..."
/opt/bin/wannier90.x wte2
if [ $? -ne 0 ]; then echo "Wannier90 Minimization failed"; exit 1; fi

echo "Wannier90 Workflow Completed."
