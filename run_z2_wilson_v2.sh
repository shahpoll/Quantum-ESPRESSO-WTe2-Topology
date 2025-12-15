#!/bin/bash
echo "GOD MODE: Wilson Loop Z2 Calculation (v3.1 Syntax)"

cat >> wte2.win <<EOF

! --- Correct Z2 / Wilson Loop Block ---
berry = true
berry_task = wilson_loop
berry_kmesh = 50 50 1
EOF

echo "Running Z2 Analysis..."
/opt/bin/postw90.x wte2
if [ $? -ne 0 ]; then echo "Z2 Failed"; exit 1; fi

echo "Z2 Analysis Done. Checking output..."
ls -l wte2_*.dat
