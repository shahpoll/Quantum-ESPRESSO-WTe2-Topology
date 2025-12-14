#!/bin/bash
# run_wte2_master.sh
# Autonomous script for WTe2 calculation (Phase 1b: True VC-RELAX)

INPUT="wte2.vc-relax.in"
OUTPUT="wte2.vc-relax.out"
MAX_RETRIES=5

echo "Starting Autonomous Master Script for WTe2 (Step 1b: VC-RELAX)..."
echo "Input: $INPUT"
echo "Output: $OUTPUT"
echo "Retries: $MAX_RETRIES"

for i in $(seq 1 $MAX_RETRIES); do
    echo "========================================"
    echo "Starting Phase 1b (VC-Relaxation) - Attempt #$i"
    echo "========================================"
    
    /opt/nvidia/hpc_sdk/Linux_x86_64/25.3/comm_libs/12.8/hpcx/hpcx-2.22.1/ompi/bin/mpirun -np 1 /opt/qe741/bin/pw.x < $INPUT > $OUTPUT
    EXIT_CODE=$?
    
    echo "Run finished with exit code $EXIT_CODE"
    
    # Check for Divergence (Safe-Mode)
    LAST_ENERGY_LINE=$(grep "total energy" $OUTPUT | tail -n 1)
    if [ -n "$LAST_ENERGY_LINE" ]; then
        ENERGY_VAL=$(echo "$LAST_ENERGY_LINE" | awk '{print $4}')
        echo "Final Energy: $ENERGY_VAL"
        if [[ "$ENERGY_VAL" != -* ]]; then
            echo "CRITICAL: POSITIVE ENERGY DETECTED ($ENERGY_VAL). DIVERGENCE! STOPPING."
            exit 1
        fi
    fi

    # Check for Success
    if grep -q "JOB DONE" $OUTPUT; then
        echo "SUCCESS: VC-Relaxation step completed (JOB DONE)."
        exit 0
    fi
    
    # Check for Timeout
    if grep -q "Convergence NOT achieved" $OUTPUT; then
        echo "WARNING: Timeout detected. Restarting..."
        if ! grep -q "restart_mode = 'restart'" $INPUT; then
             sed -i "/&CONTROL/a \    restart_mode = 'restart'" $INPUT
        fi
        continue
    else
        echo "ERROR: Unknown crash. Tail log:"
        tail -n 10 $OUTPUT
        exit 1
    fi

done

echo "Max retries reached. Exiting."
exit 1
