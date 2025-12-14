import matplotlib.pyplot as plt
import numpy as np

# --- HARDCODED COORDINATES FROM YOUR SUCCESSFUL RELAXATION ---
# (Extracted from your logs: Energy -2982.40 Ry)
lattice = np.array([
    [3.510, 0.000, 0.000],
    [0.000, 6.316, 0.000],
    [0.000, 0.000, 20.00]
])

# Atom positions (Crystal coordinates)
atoms = [
    ('W',  [0.50000, 0.95715, 0.50000]),
    ('W',  [0.00000, 0.60184, 0.50000]),
    ('Te', [0.00000, 0.20622, 0.45532]),
    ('Te', [0.50000, 0.69853, 0.43805]),
    ('Te', [0.00000, 0.86046, 0.55660]),
    ('Te', [0.50000, 0.35277, 0.53933])
]

# Setup Plot
fig, ax = plt.subplots(figsize=(6, 8))
ax.set_aspect('equal')
ax.set_title("Relaxed 1T'-WTe2 Monolayer\n(Top View - The Zigzag Chain)")

# Plot Atoms (Replicating to show connectivity)
colors = {'W': 'blue', 'Te': 'gold'}
sizes  = {'W': 300, 'Te': 150}

# Expand 2x2 supercell for visual clarity
for ix in range(2):
    for iy in range(2):
        shift = ix * lattice[0] + iy * lattice[1]
        for species, pos in atoms:
            # Convert crystal to cartesian
            cart = pos[0]*lattice[0] + pos[1]*lattice[1] + pos[2]*lattice[2]
            final = cart + shift
            ax.scatter(final[0], final[1], c=colors[species], s=sizes[species], 
                       edgecolors='black', zorder=10)

# Draw Zigzag bonds (W-W)
# Visual check: W atoms at y~0.6 and y~0.95 form the chain
ax.text(1.5, 3.0, "W-W Zigzag Chain", fontsize=12, color='blue', rotation=90)
ax.set_xlim(-1, 8)
ax.set_ylim(-1, 13)
ax.set_xlabel("a (Angstrom)")
ax.set_ylabel("b (Angstrom)")

plt.grid(True, linestyle='--', alpha=0.3)
plt.savefig("wte2_structure.png", dpi=150)
print("Image saved as wte2_structure.png")
