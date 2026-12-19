"""Calculate gaps and slopes from the released QE band-edge samples."""
import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
import plotstyle as style
from geometry import draw as draw_cell
from relaxed.reduce_gaps import calculate as relaxed_gaps
from matplotlib.ticker import MultipleLocator
from projection import boundary, plot_map, read_map

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "results"
BASE = ("12x6", 90)
DENSE = ("18x9", 90)
CUTOFF = ("18x9", 110)
CASES = {
    BASE: {-0.5: 347, 0.0: 331, 0.5: 331, 1.0: 357},
    DENSE: {-0.5: 347, 0.5: 331},
    CUTOFF: {-0.5: 347},
}
METHODS = (
    ("Uniform bands, baseline density", BASE, "uniform"),
    ("Refined bands, baseline density", BASE, "refined"),
    ("Refined bands, denser density", DENSE, "refined"),
)


@dataclass(frozen=True)
class Sample:
    k: tuple
    valence: float
    conduction: float
    uniform: bool


@dataclass(frozen=True)
class Gap:
    indirect: float
    direct: float
    vbm: tuple
    cbm: tuple
    closest: tuple


def read_samples(path):
    cases = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            settings = row["density_mesh"], int(row["ecutwfc_Ry"])
            strain = float(row["strain_percent"])
            k = tuple(float(row[a + "_frac"]) for a in ("kx", "ky", "kz"))
            v, c = float(row["band124_eV"]), float(row["band125_eV"])
            if strain not in CASES.get(settings, {}) or row["sampling"] not in ("uniform", "patch"):
                raise ValueError(f"Unexpected case or sampling label at {k}")
            if not all(map(math.isfinite, (*k, v, c))) or c < v or k[2] != 0:
                raise ValueError(f"Invalid energy or momentum at {k}")
            if k in cases[settings, strain]:
                raise ValueError(f"Duplicate momentum for {settings}, {strain}, {k}")
            cases[settings, strain][k] = Sample(k, v, c, row["sampling"] == "uniform")

    uniform_grid = {(round(i / 24, 12), round(j / 12, 12), 0.0)
                    for i in range(13) for j in range(7)}
    for settings, counts in CASES.items():
        for strain, count in counts.items():
            points = cases[settings, strain]
            if len(points) != count or {k for k, p in points.items() if p.uniform} != uniform_grid:
                raise ValueError(f"Incomplete sampling for {settings}, {strain}")
    return cases


def measure(points):
    vbm = max(points, key=lambda p: p.valence)
    cbm = min(points, key=lambda p: p.conduction)
    closest = min(points, key=lambda p: p.conduction - p.valence)
    return Gap(1000 * (cbm.conduction - vbm.valence),
               1000 * (closest.conduction - closest.valence),
               vbm.k, cbm.k, closest.k)


def matched_search(path):
    cases = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            k = float(row["kx_frac"]), float(row["ky_frac"]), 0.0
            v, c = float(row["band124_eV"]), float(row["band125_eV"])
            points = cases[row["strain_tag"]]
            if k in points or not all(map(math.isfinite, (*k, v, c))) or c < v:
                raise ValueError(f"Invalid matched-search row at {k}")
            points[k] = Sample(k, v, c, False)
    counts = {"p010": 2175, "p0175": 1679}
    if {tag: len(points) for tag, points in cases.items()} != counts:
        raise ValueError("Incomplete matched strain searches")
    shifted = {((i + 0.5) / 96, (j + 0.5) / 48, 0.0) for i in range(48) for j in range(24)}
    if any(not shifted.issubset(points) for points in cases.values()):
        raise ValueError("Missing shifted-grid momenta")
    return {tag: measure(points.values()) for tag, points in cases.items()}


def central_slopes(gaps, settings, sampling):
    lower, upper = -0.5, 0.5
    left, right = gaps[settings, lower, sampling], gaps[settings, upper, sampling]
    return ((right.indirect - left.indirect) / (upper - lower),
            (right.direct - left.direct) / (upper - lower))


def point_text(k):
    return "(" + ", ".join(f"{v:.7f}".rstrip("0").rstrip(".") for v in k) + ")"


def summary(gaps, slopes):
    lines = ["# Strain benchmark results", "",
             "Gaps in meV. All momenta are fractional reciprocal coordinates. "
             "Refined results include the uniform grid and local patches.", "",
             "| Density mesh | Cutoffs (Ry) | Strain (%) | Points | Indirect | Min direct | VBM k | CBM k | Min direct k |",
             "|---|---:|---:|---:|---:|---:|---|---|---|"]
    for (mesh, cutoff), counts in CASES.items():
        for strain, count in counts.items():
            g = gaps[(mesh, cutoff), strain, "refined"]
            lines.append(f"| {mesh}x1 | {cutoff}/{cutoff * 4} | {strain:+.1f} | {count} | "
                         f"{g.indirect:.5f} | {g.direct:.5f} | {point_text(g.vbm)} | "
                         f"{point_text(g.cbm)} | {point_text(g.closest)} |")
    lines.extend(["", "## Central difference across ±0.5%", "",
                  "| Sampling and density | Indirect (meV per 1%) | Min direct (meV per 1%) |",
                  "|---|---:|---:|"])
    for (name, _, _), (indirect, direct) in zip(METHODS, slopes):
        lines.append(f"| {name} | {indirect:+.5f} | {direct:+.5f} |")
    a, b = (gaps[settings, -0.5, "refined"] for settings in (DENSE, CUTOFF))
    lines.extend(["", "At −0.5%, the 110/440 minus 90/360 Ry comparison on the denser density mesh "
                  f"gives {b.indirect - a.indirect:+.5f} meV indirect and "
                  f"{b.direct - a.direct:+.5f} meV minimum direct.", ""])
    return "\n".join(lines)


def plot(gaps, extension, checks, path):
    """Only connect points that vary a single plotted control parameter."""
    style.apply()
    fig = plt.figure(figsize=(8.45, 2.84))
    axes = fig.subplots(1, 3, gridspec_kw={"width_ratios": [1, 1, .98]})
    fig.subplots_adjust(left=.076, right=.988, bottom=.185, top=.964, wspace=.386)
    xs = sorted(CASES[BASE]) + [1.75]
    for i, (key, ylabel, color, marker) in enumerate([
        ("indirect", r"$E_{\mathrm{g}}^{\mathrm{ind}}$ (meV)", style.BLUE, "o"),
        ("direct", r"$E_{\mathrm{g}}^{\mathrm{dir}}$ (meV)", style.RUST, "s"),
    ]):
        a = axes[i]
        vals = [getattr(gaps[BASE, x, "refined"], key) for x in xs[:-1]]
        vals.append(getattr(extension, key))
        a.set(xlim=(-.73, 1.98), xlabel=r"Short-axis strain, $\varepsilon$ (%)",
              ylabel=ylabel, xticks=[-.5, 0, .5, 1, 1.75],
              xticklabels=["−0.5", "0", "0.5", "1.0", "1.75"])
        if i == 0:
            a.set(ylim=(-190, 36), yticks=[-150, -100, -50, 0])
            a.axhline(0, lw=.7, color=style.GRAY, ls=(0, (4, 3)))
            a.annotate(f"+{vals[-1]:.2f}", (xs[-1], vals[-1]), xytext=(.94, 17),
                       color=color, ha="center", va="center", fontsize=9,
                       arrowprops=dict(arrowstyle="-", lw=.68, color=color,
                                       shrinkA=1, shrinkB=3))
            for j in [1, 3]:
                a.annotate(f"−{abs(vals[j]):.2f}", (xs[j], vals[j]),
                           xytext=(4, -8), textcoords="offset points",
                           fontsize=8.4, color=color, va="top")
        else:
            a.set(ylim=(127.6, 148.9), yticks=[130, 135, 140, 145])
            for j in [1, 3, 4]:
                a.annotate(f"{vals[j]:.2f}", (xs[j], vals[j]),
                           xytext=(7, 8.8) if j < 4 else (-5, 18.5), textcoords="offset points",
                           ha="center", fontsize=8.4, color=color)
        style.panel(a, "ab"[i])
        a.xaxis.set_minor_locator(MultipleLocator(.125))
        a.yaxis.set_minor_locator(MultipleLocator(10 if i == 0 else 1))
        a.plot(xs, vals, color=color, marker=marker, ms=4.5, mew=.8,
               mfc=color if i == 0 else "white", zorder=4)
    a = axes[2]
    style.panel(a, "c")
    a.text(.58, .955, r"$\varepsilon = +1.75\%$", ha="center", va="top",
           transform=a.transAxes, fontsize=10)
    a.set(xlim=(-.37, 1.37), ylim=(6.15, 13.3), yticks=list(range(7, 14)),
          xticks=[0, 1], xticklabels=[r"$18\times 9\times 1$", r"$24\times 12\times 1$"],
          ylabel=r"$E_{\mathrm{g}}^{\mathrm{ind}}$ (meV)", xlabel="SCF mesh")
    a.yaxis.set_minor_locator(MultipleLocator(.5))
    series = {(r["mesh"], r["width"]): r["indirect_meV"] for r in checks}
    for width, color, marker, ls, offset in [
        (.005, style.BLUE, "o", "-", 7.7), (.010, style.RUST, "s", "--", -9.0)
    ]:
        vals = [series[(mesh, width)] for mesh in ("18x9", "24x12")]
        a.plot([0, 1], vals, ls=ls, marker=marker, mfc="white" if width == .005 else color,
               color=color, ms=4.8, mew=1, label=f"{width:.3f} Ry")
        for j, val in enumerate(vals):
            a.annotate(f"{val:.2f}", (j, val), xytext=(0, offset),
                       textcoords="offset points", ha="center", va="center", fontsize=8.7)
    a.legend(loc="center", bbox_to_anchor=(.50, .435), fontsize=9)
    fig.savefig(path)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT, help="Destination for tables and plots")
    output = parser.parse_args().output
    cases = read_samples(HERE / "data" / "eigenvalues.tsv")
    gaps = {}
    for (settings, strain), points in cases.items():
        gaps[settings, strain, "refined"] = measure(list(points.values()))
        gaps[settings, strain, "uniform"] = measure([p for p in points.values() if p.uniform])
    slopes = [central_slopes(gaps, settings, sampling) for _, settings, sampling in METHODS]
    curves = read_map(HERE / "data" / "projected-extrema.tsv")
    history = json.loads((HERE / "data" / "tensile-search.json").read_text())["history"]
    if len(history) != 7:
        raise ValueError("Expected the initial tensile search, shifted grid and five refinements")
    tensile = history[-1]
    matched = matched_search(HERE / "data" / "matched-band-edges.tsv")
    earlier = gaps[BASE, 1.0, "refined"]
    control = matched["p010"]
    extension = matched["p0175"]
    if any(not math.isclose(getattr(earlier, key), getattr(control, key),
                            abs_tol=1e-6, rel_tol=0) for key in ("indirect", "direct")):
        raise ValueError("The matched +1.0% search changed the earlier sampled extrema")
    if (abs(extension.indirect - tensile["indirect_meV"]) > 1e-6
            or abs(extension.direct - tensile["direct_meV"]) > 1e-6):
        raise ValueError("Tensile search history and energy export disagree")
    for strain, slices in curves.items():
        if not math.isclose(slices[0].gap, gaps[BASE, strain, "refined"].indirect, abs_tol=1e-6):
            raise ValueError(f"Zone-center projection and bulk gap disagree at {strain}%")
    output.mkdir(parents=True, exist_ok=True)
    checks = relaxed_gaps()
    table = summary(gaps, slopes)
    lines = ["", "## Sampled long-edge overlap boundaries", "",
             "Fractional positive parallel momenta bracket adjacent opposite-sign slices.", "",
             "| Strain (%) | Last overlap | First separation | Left gap (meV) | Right gap (meV) |",
             "|---:|---:|---:|---:|---:|"]
    for strain, slices in sorted(curves.items()):
        left, right = boundary(slices)
        lines.append(f"| {strain:+.1f} | {left.ky:.6f} | {right.ky:.6f} | "
                     f"{left.gap:+.3f} | {right.gap:+.3f} |")
    lines.extend(["", "## +1.75% baseline extension", "",
                  f"Sampled indirect gap **{tensile['indirect_meV']:+.3f} meV** and minimum "
                  f"direct gap **{tensile['direct_meV']:.3f} meV** on the relaxed 12 × 6 × 1 density.",
                  "The [fixed-ion control](../mesh_width/README.md) changes the electronic settings "
                  "at those same coordinates. The rows below instead use separately relaxed geometries.", "",
                  "## Relaxed controls at +1.75%", "",
                  "All four cases share 1,370 sampled momenta. The spread measures sensitivity "
                  "to the settings. A higher tensile cutoff still needs testing. "
                  "[Data and protocol](../relaxed/README.md)", "",
                  "| SCF mesh | Smearing (Ry) | Indirect (meV) | Min direct (meV) |",
                  "|---|---:|---:|---:|"])
    for r in checks:
        lines.append(f"| {r['mesh']}x1 | {r['width']:.3f} | {r['indirect_meV']:+.5f} | "
                     f"{r['direct_meV']:.5f} |")
    lines.extend(["",
                  "## Matched +1.0% control", "",
                  "| Band search | Indirect (meV) | Min direct (meV) | VBM k | CBM k | Min direct k |",
                  "|---|---:|---:|---|---|---|"])
    for label, g in [("Earlier refined search", earlier), ("Cumulative search", control)]:
        lines.append(f"| {label} | {g.indirect:+.8f} | {g.direct:.8f} | {point_text(g.vbm)} | "
                     f"{point_text(g.cbm)} | {point_text(g.closest)} |")
    lines.extend(["", "Both searches use the same +1.0% density. The cumulative search retains "
                  "earlier points and adds the half-shifted 96 × 48 × 1 grid and five rounds "
                  "of local refinement.", ""])
    table += "\n".join(lines)
    (output / "summary.md").write_text(table, encoding="utf-8")
    plot(gaps, extension, checks, output / "strain-response.png")
    plot_map(curves, output / "overlap-map.png")
    draw_cell(HERE / "inputs" / "final.tsv", output / "structure.png")
    print(table)


if __name__ == "__main__":
    main()
