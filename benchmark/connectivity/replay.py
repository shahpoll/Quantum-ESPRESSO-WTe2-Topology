"""Recheck the signed boundary comparison and the two-width ribbon tracks."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parents[1] / "scripts"))
import plotstyle as style

REF = 1.9745585571368112
DEN = 192
EDGE = ("lower", "upper")
WIDTHS = (40, 64)
MARGIN = 1.347373  # meV, a screening rule derived from the near-edge validation
TICKS = sorted({95, *range(94, 33, -2), *range(34)})


def read_table(name):
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def matches(a, b, projected):
    """Use both edges of each two-state subspace, even on the return arm."""
    energies = [row[key] for row in (a, b) for key in ("E_left", "E_right")]
    clearance = 1000 * min(min(energies) - projected["v"], projected["c"] - max(energies))
    isolated = clearance > MARGIN
    local = all(min(row["left"], row["right"]) >= .50
                and max(row["core_left"], row["core_right"]) <= .05
                and row["split_meV"] <= 1 and row["overlap2_min"] >= .85
                and row["rival"] < .25 for row in (a, b))
    consistent = all(abs(a[k] - b[k]) <= tol for k, tol in
                     (("left", .05), ("right", .05), ("E_left", .002), ("E_right", .002)))
    return clearance, isolated and local and consistent


def tracks(name, ticks, projection, reference=None):
    table = {}
    for r in read_table(name):
        key = int(r["tick"]), r["branch"], int(r["width"])
        values = {k: float(v) for k, v in r.items() if k != "branch"}
        if key in table or not all(map(math.isfinite, values.values())):
            raise ValueError(f"Bad track at {key}")
        table[key] = values
    if set(table) != {(i, b, w) for i in ticks for b in EDGE for w in WIDTHS}:
        raise ValueError("Unexpected ribbon sample set")
    accepted = {b: {} for b in EDGE}
    for i in ticks:
        for branch in EDGE:
            a, z = (table[i, branch, w] for w in WIDTHS)
            clearance, ok = matches(a, z, projection[i])
            if reference is not None:
                saved = reference[i, branch]
                if abs(clearance - saved["both_meV"]) > 1e-6 or ok != saved["both_pass"]:
                    raise ValueError("Companion check differs from the two-sided verification")
            if ok:
                # The mean is invariant under rotations inside the tracked pair.
                accepted[branch][i] = (z["E_left"] + z["E_right"])/2 - REF
    return accepted


def signed_pairs(data):
    captures, mismatch, centers = [], [], {}
    if sorted(item["width"] for item in data["widths"]) != list(WIDTHS):
        raise ValueError("Missing ribbon width")
    for w in data["widths"]:
        pairs = w["pairs"]
        expected = {(i, DEN-i, b, arm) for i in (95, 97)
                    for b in EDGE for arm in ("seed", "companion")}
        if len(pairs) != len(expected) or {
                (r["source"], r["target"], r["branch"], r["arm"]) for r in pairs} != expected:
            raise ValueError("Expected both signs across Y, for each arm")
        for r in pairs:
            captures += [r["capture"], *r["same_side_capture"]]
            mismatch.append(r["energy_mismatch_meV"])
            if not (r["max_rival_capture"] < 1.5e-7 and r["TR_residual_meV"] < .01995
                    and r["T2"] < 3.72e-10 and r["continuity_to_other_arm"] > .99298):
                raise ValueError("Signed-momentum comparison failed")
        for b in EDGE:
            row = w["Y"][b]
            if not (min(row["same_edge_capture"]) > .999999998 and row["spread_meV"] < .00909):
                raise ValueError("Boundary subspace discrepancy")
            centers[w["width"], b] = row["mean_eV"] - REF
    if not all(x > .99999984 for x in captures) or not all(0 <= x < .000504 for x in mismatch):
        raise ValueError("Unexpected partner matching result")
    return centers, min(captures), max(mismatch)


def calculate():
    hashed = {}
    for line in (HERE / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        hashed[name] = hashlib.sha256((HERE / name).read_bytes()).hexdigest()
        if hashed[name] != digest:
            raise ValueError(f"Changed source {name}")
    if set(hashed) != {"tracks.tsv", "companions.tsv", "levels.tsv", "projection.json",
                       "boundary.json", "symmetry.tsv"}:
        raise ValueError("Missing evidence")
    report = json.loads((HERE / "boundary.json").read_text())
    for name in ("projection.json", "tracks.tsv", "companions.tsv"):
        if report["inputs"]["pinned"]["connect-01/" + name] != hashed[name]:
            raise ValueError("Inconsistent model records")
    centers, capture, mismatch = signed_pairs(report)
    projection = json.loads((HERE / "projection.json").read_text())
    if len(projection) != 97 or any(abs(p["ky"] - i/DEN) > 1e-12
                                    for i, p in enumerate(projection)):
        raise ValueError("Missing projected slices")
    ref = {(v["tick"], v["branch"]): v for v in report["companions"]["rows"]}
    if len(ref) != 132:
        raise ValueError("Missing verification rows")
    seed = tracks("tracks.tsv", range(97), projection)
    other = tracks("companions.tsv", TICKS, projection, ref)
    return projection, seed, other, centers, capture, mismatch


def draw(result, output):
    projection, seed, other, centers, _, _ = result
    style.apply()
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.65),
                             gridspec_kw={"width_ratios": [1.38, 1]})
    fig.subplots_adjust(left=.091, right=.979, bottom=.156, top=.877, wspace=.206)
    ax, zoom = axes
    val, cond = "#DCE7F1", "#F2E4D8"
    q = np.arange(97)/DEN
    v, c = (np.array([p[key] - REF for p in projection]) for key in ("v", "c"))
    levels = np.array([(int(r["tick"])/DEN, float(r["E_eV"])-REF)
                       for r in read_table("levels.tsv") if r["width"] == "64"])
    for j, a in enumerate(axes):
        lb, ub = [(-.75, .51), (-.15, .265)][j]
        a.fill_between(q, lb, v, color=val, lw=0)
        a.fill_between(q, c, ub, color=cond, lw=0)
        a.fill_between(q, v, c, where=v >= c, interpolate=True, color="#B9B2BC", lw=0)
        a.plot(q, v, color="#718EA8", lw=.65)
        a.plot(q, c, color="#B38A6E", lw=.65)
        a.axhline(0, lw=.55, ls=(0, (3, 3)), color=style.GRAY)
        a.scatter(*levels.T, color="#7B838B", s=4 if not j else 8, lw=0, alpha=.6)
        for b, color in zip(EDGE, (style.BLUE, style.RUST)):
            for is_return, series in enumerate((seed[b], other[b])):
                a.scatter(np.array(list(series))/DEN, list(series.values()),
                          s=(10 if is_return else 8)*(1.9 if j else 1),
                          marker="D" if is_return else "o", zorder=4,
                          facecolor="white" if is_return else color,
                          edgecolor=color, linewidth=.8 if is_return else .2)
        a.set(ylim=(lb, ub), xlim=(0, .1695 if j else .5), xlabel=r"Long-edge momentum $q$")
        style.minor(a, x=4)
        style.panel(a, "ab"[j], x=.037, y=.95)
    ax.set_xticks([0, .125, .25, .375, .5], ["Γ", "1/8", "1/4", "3/8", "Y"])
    zoom.set_xticks(np.arange(5)/24, ["Γ", "1/24", "1/12", "1/8", "1/6"])
    zoom.set_yticks([-.1, 0, .1, .2])
    ax.set_ylabel(r"$E-E_{\mathrm{ref}}$ (eV)")
    for b, color, shift in zip(EDGE, (style.BLUE, style.RUST), (37, -32)):
        y = centers[64, b]
        ax.scatter(.5, y, s=24, facecolor="white", edgecolor=color,
                   linewidth=1.05, zorder=5, clip_on=False)
        ax.annotate(f"{y*1000:+.1f} meV".replace("-", "−"), xy=(.5, y),
                    xytext=(-13, shift), textcoords="offset points",
                    ha="right", va="center", color=color, fontsize=9,
                    arrowprops=dict(arrowstyle="-", shrinkB=4, color=color, lw=.65))
    zoom.annotate("Overlap", xy=(.013, 0), xytext=(.012, .085),
                  arrowprops=dict(arrowstyle="->", lw=.7, color=style.INK), fontsize=9)
    handles = [Patch(facecolor=val, label="Projected valence"),
               Patch(facecolor=cond, label="Projected conduction"),
               Line2D([], [], marker="o", ls="", ms=3.5, color=style.INK, label="Seed arm"),
               Line2D([], [], marker="D", mfc="white", ls="", ms=3.6,
                      color=style.INK, label="Return arm"),
               Line2D([], [], marker=".", ls="", color="#7B838B", label="Ribbon levels")]
    fig.legend(handles=handles, loc="upper center", ncols=5, bbox_to_anchor=(.525, 1),
               handlelength=1.25, columnspacing=1.35, fontsize=9)
    output.parent.mkdir(exist_ok=True, parents=True)
    fig.savefig(output)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    result = calculate()
    print("Passing arm samples (seed, return)", {b: (len(result[1][b]), len(result[2][b])) for b in EDGE})
    print("Minimum signed capture and maximum mismatch (meV)", result[4:])
    draw(result, parser.parse_args().output)
