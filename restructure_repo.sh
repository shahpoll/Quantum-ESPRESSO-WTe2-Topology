#!/bin/bash

# 1. Create Directory Hierarchy
mkdir -p repo/{inputs,scripts,data,figures,docs}

# 2. Move Input Decks (Reproducibility)
cp *.in *.win repo/inputs/
# (Optional: Copy pseudo-potentials if legally allowed, or just link them in docs)

# 3. Move Python Scripts (Tools)
cp *.py repo/scripts/

# 4. Move Raw Data (Lightweight text data only)
# We avoid moving the massive .wfc or .save folders
cp *_band.dat *_hr.dat *_wilson.dat repo/data/ 2>/dev/null
cp *.wout repo/data/ 2>/dev/null

# 5. Move Final Artifacts (The "Money" Plots)
cp Fig*.png validation*.png repo/figures/

# 6. Move Documentation
cp walkthrough.md methods_table.md seeds_table.md limitations.md feasibility_table.md presentation_defense_notes.md repo/docs/
# Also copy the Tier 2 docs created earlier if they exist
cp docs/*.md repo/docs/ 2>/dev/null

# 7. Create a clean README in the new repo folder
echo "# See docs/walkthrough.md for details" > repo/README.md

echo "Repo structure created in ./repo/"
echo "You can now 'cd repo' and initialize git there."
