"""Orthographic crystal views calculated from the force-checked reference geometry."""
import csv
import sys
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from matplotlib import patheffects

sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
import plotstyle as style


def structure(source):
    with source.open(encoding="utf-8") as stream:
        rows = [r for r in csv.DictReader(stream, delimiter="\t")
                if float(r["strain_percent"]) == 0 and r["density_mesh"] == "12x6"]
    species = [r["atom"] for r in rows]
    if sorted(species) != ["Te"]*4 + ["W"]*2:
        raise ValueError("Expected a single W2Te4 reference cell")
    cells = np.array([[float(r[c+"_bohr"]) for c in "abc"] for r in rows])
    pos = np.array([[float(r[c+"_bohr"]) for c in "xyz"] for r in rows])
    if not np.isfinite(pos).all() or not np.all(cells == cells[0]) or np.any(cells <= 0):
        raise ValueError("Inconsistent reference structure")
    return species, pos, cells[0]


BOHR = .529177210903
SIZE = {"W": .56, "Te": .405}
COLORS = {"W": np.array([32., 91., 153.]), "Te": np.array([232., 153., 43.])}
LINK = np.array([148., 161., 174.])
ACCENT = "#A93419"


def reference(source):
    """Return one periodic motif in angstroms, centered on the W pair."""
    labels, p, cell = structure(source)
    p, cell = p * BOHR, cell * BOHR
    a, b, _ = cell
    sites = p[np.array(labels) == "W"]
    p -= np.array([a/4, sites[:, 1].mean(), sites[:, 2].mean()])
    p[:, :2] -= np.round(p[:, :2]/cell[:2])*cell[:2]
    return np.array(labels), p, cell


def tile(motif, nx, ny):
    """Generate complete cells and determine contacts in 3D before projection."""
    symbols, motif_xyz, cell = motif
    offsets = np.array(list(product(range(nx), range(ny), [0.])), float)
    offsets -= offsets.mean(axis=0)
    xyz = (motif_xyz + offsets[:, None, :]*cell).reshape(-1, 3)
    species = np.tile(symbols, nx*ny)
    tungsten, tellurium = (np.flatnonzero(species == s) for s in ("W", "Te"))
    dist = np.linalg.norm(xyz[tungsten, None, :] - xyz[tellurium], axis=2)
    i, j = np.where(dist < 3.0)
    return species, xyz, np.column_stack((tungsten[i], tellurium[j]))


def oblique_basis(azimuth, elevation):
    az, el = np.deg2rad([azimuth, elevation])
    u = np.array([np.cos(az), np.sin(az), 0])
    v = np.array([-np.sin(az)*np.sin(el), np.cos(az)*np.sin(el), np.cos(el)])
    return np.array([u, v, np.cross(u, v)])


@dataclass
class View:
    """Orthographic sphere and cylinder surfaces with a common depth buffer."""
    width: float
    height: float
    sampling: int = 78

    def __post_init__(self):
        nx, ny = (max(2, round(span*self.sampling)) for span in (self.width, self.height))
        self.x = ((np.arange(nx)+.5)/nx-.5)*self.width
        self.y = ((np.arange(ny)+.5)/ny-.5)*self.height
        self.z = np.full((ny, nx), -np.inf)
        self.rgb = np.full((ny, nx, 3), 255, dtype=np.uint8)

    def bounds(self, p, q, radius):
        def span(axis, lo, hi):
            return slice(*np.searchsorted(axis, [lo-radius, hi+radius]))
        return (span(self.y, min(p[1], q[1]), max(p[1], q[1])),
                span(self.x, min(p[0], q[0]), max(p[0], q[0])))

    def surface(self, block, mask, depth, normals, color, gloss):
        mask = mask & (depth > self.z[block])
        if not np.any(mask):
            return
        self.z[block][mask] = depth[mask]
        x, y, z = (np.broadcast_to(value, mask.shape)[mask] for value in normals)
        light = np.clip(-.45*x+.56*y+.695*z, 0., 1.)
        specular = np.clip(-.245*x+.304*y+.921*z, 0., 1.)**29
        rim = np.clip(.55*x-.8*y, 0., 1.)**4
        shade = (.43 + .72*light + .16*rim)*(.72+.28*z)
        col = color * shade[:, None] + (gloss*specular + 15*rim)[:, None]
        self.rgb[block][mask] = np.clip(col, 0, 255).astype(np.uint8)

    def ball(self, center, radius, color):
        area = self.bounds(center, center, radius)
        x = (self.x[area[1]][None, :]-center[0])/radius
        y = (self.y[area[0]][:, None]-center[1])/radius
        h = 1-x*x-y*y
        z = np.sqrt(np.maximum(0, h))
        self.surface(area, h >= 0, center[2]+radius*z, (x, y, z), color, 92)

    def stick(self, p, q, radius=.108):
        delta = q - p
        length = np.hypot(*delta[:2])
        if length < 1e-6:
            return
        dx, dy = delta[:2]/length
        slope = delta[2]/length
        scale = np.hypot(1, slope)
        area = self.bounds(p, q, radius)
        x = self.x[area[1]][None, :]-p[0]
        y = self.y[area[0]][:, None]-p[1]
        u, v = dx*x + dy*y, (-dy*x + dx*y)/radius
        front = np.sqrt(np.maximum(0, 1-v*v))
        t = u + radius*slope*front/scale
        z = p[2] + u*slope + radius*front*scale
        normals = (-dy*v - dx*slope*front/scale, dx*v - dy*slope*front/scale, front/scale)
        self.surface(area, (abs(v) <= 1) & (t >= 0) & (t <= length), z, normals, LINK, 34)

    def plot(self, ax):
        ax.imshow(self.rgb, origin="lower", interpolation="lanczos", aspect="equal",
                  extent=(-self.width/2, self.width/2, -self.height/2, self.height/2))
        ax.set_axis_off()


def project(ax, sample, basis, spans, highlight=None):
    species, positions, links = sample
    points = positions @ basis.T
    view = View(*spans)
    for i, j in links:
        view.stick(points[i], points[j])
    for name, p in zip(species, points):
        view.ball(p, SIZE[name], COLORS[name])
    if highlight is not None:
        a, b = highlight
        # Attenuate surrounding repeats so the reference cell remains distinct.
        outside = (abs(view.x[None, :]) > a/2) | (abs(view.y[:, None]) > b/2)
        view.rgb[outside] = 255 - .69*(255 - view.rgb[outside])
    view.plot(ax)


def title(fig, x, y, letter, text):
    fig.text(x, y, f"({letter})", va="center", ha="left", fontsize=11.2, weight="bold")
    fig.text(x+.035, y, text, va="center", ha="left", fontsize=11.1)


def dimension(ax, p, q, color=style.INK):
    ax.annotate("", xy=p, xytext=q, annotation_clip=False,
                arrowprops=dict(arrowstyle="<->", lw=.88, mutation_scale=9, color=color,
                                shrinkA=0, shrinkB=0))


def draw(source, output):
    motif = reference(source)
    a, b, _ = motif[2]
    style.apply()
    fig = plt.figure(figsize=(8.1, 4.73))
    plan = fig.add_axes([.012, .114, .408, .782])
    tilt = fig.add_axes([.480, .462, .516, .433])
    side = fig.add_axes([.48, .116, .506, .252])
    title(fig, .023, .948, "a", "Top view")
    title(fig, .49, .948, "b", "Oblique view")
    title(fig, .49, .414, "c", "Side view along $x$")
    for x, label in [(.277, "W"), (.357, "Te")]:
        marker = View(1.28, 1.28)
        marker.ball([0, 0, 0], SIZE[label], COLORS[label])
        marker.plot(fig.add_axes([x-.014, .924, .028, .048]))
        fig.text(x+.018, .948, label, va="center", fontsize=10)

    project(plan, tile(motif, 5, 3), np.eye(3), (5*a+.4, 3*b+.65), (a, b))
    border = Rectangle((-a/2, -b/2), a, b, fill=False, ls=(0, (3.7, 2.2)),
                       color=style.INK, lw=1.14, zorder=5)
    border.set_path_effects([patheffects.Stroke(linewidth=2.05, foreground="white"),
                             patheffects.Normal()])
    plan.add_patch(border)
    # Dimension arrows span one repeat and share the cell's in-plane origin.
    y = -1.5*b-1
    x = 2.5*a+.99
    for sign in (-1, 1):
        plan.plot([sign*a/2]*2, [y-.19, y+.39], color=ACCENT, lw=.68, clip_on=False)
        plan.plot([x-.39, x+.19], [sign*b/2]*2, color=style.INK, lw=.68, clip_on=False)
    dimension(plan, (-a/2, y), (a/2, y), ACCENT)
    dimension(plan, (x, -b/2), (x, b/2))
    plan.text(0, y-.53, r"$a_0 = 3.484$ Å   (strain direction)", color=ACCENT,
              va="top", ha="center", fontsize=9.75)
    plan.text(x+.48, 0, r"$b = 6.292$ Å   (fixed)", va="center", rotation=90,
              ha="left", fontsize=9.75)

    project(tilt, tile(motif, 5, 2), oblique_basis(10, 34), (18.65, 10.55))
    project(side, tile(motif, 1, 3), np.eye(3)[[1, 2, 0]], (3*b+.75, 6.0))
    for sign in (-1, 1):
        side.plot([sign*b/2]*2, [-3.23, -2.6], color=style.INK, lw=.6, clip_on=False, scaley=False)
    dimension(side, (-b/2, -3.05), (b/2, -3.05))
    side.text(0, -3.38, r"$b$", fontsize=10.5, ha="center", va="top")
    fig.savefig(output)
    plt.close(fig)
