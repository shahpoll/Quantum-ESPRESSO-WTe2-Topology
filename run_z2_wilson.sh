#!/bin/bash
echo "GOD MODE: Wilson Loop Z2 Calculation"

# Modify wte2.win for Z2
# ensuring we reuse the chk file from minimization
# Adding kmesh for interpolation
sed -i 's/search_shells = 36/search_shells = 36\nberry = .true.\nberry_task = kubo\nknots = 100\nkmesh = 50 50 1/g' wte2.win

echo "Running Z2 Analysis..."
/opt/bin/wannier90.x wte2
if [ $? -ne 0 ]; then echo "Z2 Failed"; exit 1; fi

echo "Z2 Analysis Done. Checking output..."
grep "Anomalous Hall Conductivity" wte2.wout
