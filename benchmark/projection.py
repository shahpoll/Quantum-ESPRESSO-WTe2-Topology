"""Rebuild the long-edge projection from the sampled transverse extrema."""
import csv
import math
import sys
from pathlib import Path
from collections import defaultdict
from dataclasses import dataclass

import matplotlib.pyplot as plt
sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
import plotstyle as style


@dataclass(frozen=True)
class Slice:
    ky: float
    gap: float


def read_map(path):
    curves = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            strain, ky = float(row["strain_percent"]), float(row["ky_frac"])
            valence, conduction = float(row["valence_eV"]), float(row["conduction_eV"])
            gap = 1000 * (conduction - valence)
            if (not math.isfinite(gap)
                    or not math.isclose(gap, float(row["gap_meV"]), rel_tol=0, abs_tol=1e-7)
                    or not 0 <= ky <= 1/6 or int(row["n_kx"]) < 2):
                raise ValueError(f"Inconsistent projected energies or sampling at {strain}%, ky={ky}")
            curves[strain].append(Slice(ky, gap))
    counts = {-0.5: 14, 0.0: 14, 0.5: 14, 1.0: 15}
    if set(curves) != set(counts):
        raise ValueError("Incomplete strain map")
    for strain, slices in curves.items():
        slices.sort(key=lambda s: s.ky)
        if (len(slices) != counts[strain] or len({s.ky for s in slices}) != len(slices)
                or slices[0].ky != 0 or slices[-1].ky != 1/6):
            raise ValueError(f"Incomplete or duplicated sampling at {strain}%")
    return curves


def boundary(slices):
    changes = [(a, b) for a, b in zip(slices, slices[1:]) if (a.gap < 0) != (b.gap < 0)]
    if len(changes) != 1:
        raise ValueError("Expected one resolved boundary on the sampled positive side")
    left, right = changes[0]
    if not left.gap < 0 < right.gap or not math.isclose(right.ky - left.ky, 1/384):
        raise ValueError("Unexpected boundary signs or sampling interval")
    return left, right


def plot_map(curves, path):
    """Compare the projected gaps and adjacent samples of opposite sign."""
    style.apply()
    styles = [(style.PURPLE, "o"), (style.BLUE, "s"),
              (style.RUST, "^"), (style.TEAL, "D")]
    fig, (ax, detail) = plt.subplots(1, 2, figsize=(7.2, 2.98),
                                    gridspec_kw={"width_ratios": [1.38, 1]})
    fig.subplots_adjust(left=.105, right=.983, wspace=.32, bottom=.18, top=.965)
    ax.axhspan(-190, 0, color="#F0F3F6", zorder=0)
    ax.axhline(0, color=style.GRAY, lw=.7, ls="--")
    for (eps, slices), (color, marker) in zip(sorted(curves.items()), styles):
        label = f"{eps:+g}%".replace("-", "−") if eps else "0%"
        ax.plot([s.ky for s in slices], [s.gap for s in slices],
                marker=marker, color=color, ms=3.6, mew=.8,
                mfc=color if marker in "o^" else "white", label=label)
        left, right = boundary(slices)
        detail.plot([eps, eps], [left.ky, right.ky], color=color, lw=1.25,
                    marker="_", ms=8.2, mew=1.1)
        detail.annotate(f"{left.ky:.4f} to {right.ky:.4f}", (eps, left.ky),
                        xytext=(0, -8), textcoords="offset points", ha="center",
                        va="top", fontsize=8.0, color=color)
    style.panel(ax, "a")
    style.panel(detail, "b")
    ax.set(xlim=(-.005, .172), ylim=(-190, 415), yticks=range(-100, 401, 100),
           xticks=[0, 1/24, 1/12, 1/8, 1/6],
           xticklabels=[r"$\Gamma$", "1/24", "1/12", "1/8", "1/6"],
           xlabel=r"$q=k_y/|\mathbf{b}_y|$", ylabel="Projected bulk gap (meV)")
    style.minor(ax, 4, 4)
    ax.text(.94, .085, "Bulk overlap", ha="right", va="center", transform=ax.transAxes,
            color=style.GRAY, fontsize=9)
    ax.legend(ncol=2, loc="upper left", bbox_to_anchor=(.12, .985),
              columnspacing=.95, handlelength=1.45)
    detail.set(xlim=(-.96, 1.46), ylim=(.032, .109),
               xticks=[-.5, 0, .5, 1], xticklabels=["−0.5", "0", "0.5", "1.0"],
               yticks=[.04, .06, .08, .10], ylabel=r"Zero-crossing interval in $q$",
               xlabel=r"Short-axis strain, $\varepsilon$ (%)")
    style.minor(detail, 2, 4)
    fig.savefig(path)
    plt.close(fig)
