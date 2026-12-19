#!/bin/sh
# Rebuild the study without modifying the published tables and figures.
set -eu
cd "$(dirname "$0")/.."
python_bin="${PYTHON:-python3}"
"$python_bin" -B benchmark/reproduce.py --output build/benchmark
scratch="$(mktemp -d build/benchmark/replay.XXXXXXXX)"
trap 'rmdir "$scratch" 2>/dev/null || true' EXIT
"$python_bin" -B benchmark/long_edge/plot_ribbon.py --snapshot --output "$scratch/localized-p010.png"
mv "$scratch/localized-p010.png" build/benchmark/localized-p010.png
"$python_bin" -B benchmark/topology/replay.py --output build/benchmark/wilson.png
"$python_bin" -B benchmark/spin/replay.py --output build/benchmark/spin-texture.png
"$python_bin" -B scripts/spin_velocity.py --output build/benchmark/spin-velocity.png
"$python_bin" -B benchmark/connectivity/replay.py --output build/benchmark/connectivity.png
