import math

# --- HARDCODED COORDINATES FROM SUCCESSFUL RELAXATION ---
# Lattice (Angstroms)
lat_a = 3.510
lat_b = 6.316
# c is vacuum (20.0), ignored for 2D plot

# Atom positions (Crystal coordinates: u, v, w)
# 1T' structure has 2 W and 4 Te in the unit cell
atoms = [
    ('W',  0.50000, 0.95715),
    ('W',  0.00000, 0.60184),
    ('Te', 0.00000, 0.20622),
    ('Te', 0.50000, 0.69853),
    ('Te', 0.00000, 0.86046),
    ('Te', 0.50000, 0.35277)
]

# Visualization Settings
scale = 100  # pixels per Angstrom
radius = {'W': 20, 'Te': 12}
colors = {'W': '#4169E1', 'Te': '#FFD700'} # RoyalBlue and Gold
stroke = 'black'
stroke_width = 2

# Canvas setup
width = 800
height = 1200
margin_x = 100
margin_y = 100

svg_content = [f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" style="background-color:white">']
svg_content.append(f'<rect width="100%" height="100%" fill="white"/>')

# Title
svg_content.append(f'<text x="{width/2}" y="50" font-family="Arial" font-size="24" text-anchor="middle">Relaxed 1T\'-WTe2 Monolayer (Top View)</text>')
svg_content.append(f'<text x="{width/2}" y="80" font-family="Arial" font-size="18" fill="#555" text-anchor="middle">Corrected Z2 Structure (Zigzag W Chains)</text>')

# Draw 2x2 Supercell
for ix in range(3): # 0, 1, 2
    for iy in range(3): # 0, 1, 2
        # Shift in Angstroms
        shift_x = ix * lat_a
        shift_y = iy * lat_b
        
        for species, u, v in atoms:
            # Cartesian position in Angstroms
            x_ang = (u * lat_a) + shift_x
            y_ang = (v * lat_b) + shift_y
            
            # Map to pixels
            cx = margin_x + x_ang * scale
            cy = height - (margin_y + y_ang * scale) # Invert Y for SVG coords
            
            # Draw atom
            r = radius[species]
            fill = colors[species]
            
            # Only draw if within bounds (rough clipping)
            if 0 < cx < width and 0 < cy < height:
                svg_content.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>')

# Legend
svg_content.append(f'<circle cx="100" cy="{height-50}" r="{radius["W"]}" fill="{colors["W"]}" stroke="black" stroke-width="2"/>')
svg_content.append(f'<text x="130" y="{height-45}" font-family="Arial" font-size="16">Tungsten (W)</text>')
svg_content.append(f'<circle cx="300" cy="{height-50}" r="{radius["Te"]}" fill="{colors["Te"]}" stroke="black" stroke-width="2"/>')
svg_content.append(f'<text x="330" y="{height-45}" font-family="Arial" font-size="16">Tellurium (Te)</text>')

svg_content.append('</svg>')

# Undo the previous move to Final_Results to overwrite carefully, or write directly
file_path = "wte2_structure.svg"
with open(file_path, "w") as f:
    f.write("\n".join(svg_content))

print(f"Generated {file_path}")
