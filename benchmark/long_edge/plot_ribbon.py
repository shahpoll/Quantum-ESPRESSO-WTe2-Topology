"""Plot the +1% long-edge survey and the archived localization scan."""
import argparse
from collections import defaultdict
import csv
import io
from pathlib import Path
import sys

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

import analyze
import replay

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import plotstyle as style

TRACK = replay.HERE / "diagnostics" / "localization.tsv"
TRACK_HASH = "b8c3a9b2dab4fba3ba4d2c5b9bebec7b899dd7ed1601df045dfe9c4ef1d9de2d"
Q_SCALE = 393216


def weights():
    """Retain the smaller side weight per width, since both sides must qualify."""
    samples = defaultdict(dict)
    for row in analyze.checked_rows(TRACK, TRACK_HASH):
        key = int(row["width"]), row["side"]
        entry = samples[int(row["q_num"])]
        if key in entry:
            raise ValueError("Repeated side and width at a tracked momentum")
        entry[key] = 100 * float(row["weight"])
    expected = {(w, side) for w in (40, 64) for side in ("left", "right")}
    if len(samples) != 49 or any(set(v) != expected for v in samples.values()):
        raise ValueError("The tracked scan must have four observations at each of 49 momenta")
    ticks = sorted(samples)
    curves = {w: [min(samples[t][w, s] for s in ("left", "right")) for t in ticks]
              for w in (40, 64)}
    return [t / Q_SCALE for t in ticks], curves


def spectrum(ax, edge):
    bulk = analyze.checked_rows(replay.MAP, analyze.MAP_HASH)
    q = [float(r["ky_frac"]) for r in bulk]
    for key, label, color in [("conduction_eV", "DFT conduction minimum", style.BLUE),
                              ("valence_eV", "DFT valence maximum", style.RUST)]:
        energies = [1000 * (float(r[key]) - analyze.EF) for r in bulk]
        ax.plot(q, energies, "o-", color=color, ms=2.5, label=label)
    # Plot every passing state at its own energy. Opposite edges nearly coincide.
    ax.scatter([float(r["ky"]) for r in edge],
               [1000 * (float(r["energy_eV"]) - analyze.EF) for r in edge],
               marker="D", s=17, color=style.INK, edgecolors="white", linewidths=0.65,
               zorder=4, label="Ribbon levels")
    ax.axhline(0, color=style.GRAY, ls=":", lw=0.7, zorder=0)
    ax.set(xticks=[0, 1/24, 1/12, 1/8, 1/6],
           xticklabels=[r"$\Gamma$", "1/24", "1/12", "1/8", "1/6"],
           xlim=(-.006, .173), ylim=(-155, 275), yticks=[-100, 0, 100, 200],
           xlabel=r"Long-edge momentum $q$", ylabel=r"$E-E_{\mathrm{ref}}$ (meV)")
    style.minor(ax)
    ax.legend(loc="upper left", bbox_to_anchor=(0.015, 0.88))


def localization(ax):
    q, series = weights()
    zoom = ax.inset_axes([0.555, 0.295, 0.4, 0.28])
    for target in (ax, zoom):
        for width, color, ls in [(40, style.RUST, "-"), (64, style.BLUE, (0, (4, 2)))]:
            target.plot(q, series[width], color=color, ls=ls, lw=1.25,
                        label=f"{width} cells")
        target.axhline(50, color=style.GRAY, ls=(0, (3, 2)), lw=0.85,
                       zorder=0, label="50% criterion")
    ax.set(xlim=(.08295, .09412), ylim=(47, 62.5), yticks=[48, 50, 52, 54, 56, 58, 60, 62],
           xticks=[1/12, .086, .089, .092, 3/32],
           xticklabels=["1/12", "0.086", "0.089", "0.092", "3/32"],
           xlabel=r"Long-edge momentum $q$", ylabel="Weight in outer three cells (%)")
    style.minor(ax, x=None)
    ax.legend(loc="upper left", bbox_to_anchor=(0.015, 0.88))
    zoom.set(xlim=(.08410, .08435), ylim=(49.6, 50.4), yticks=[49.7, 50, 50.3],
             xticks=[.08415, .0843], xticklabels=["0.08415", "0.08430"])
    zoom.tick_params(labelsize=7.4, length=2, pad=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--snapshot", action="store_true", help="Use the three saved tables")
    source.add_argument("--run", action="store_true", help="Plot only the verified rerun survey")
    parser.add_argument("--output", type=Path, required=True, help="New output PNG path")
    args = parser.parse_args()
    data = replay.checked_snapshot() if args.snapshot else replay.verified_table()
    edge = list(csv.DictReader(io.StringIO(data.decode("utf-8")), delimiter="\t"))
    style.apply()
    fig = Figure(figsize=(7.2 if args.snapshot else 3.6, 3.05), layout="constrained")
    FigureCanvasAgg(fig)
    if args.snapshot:
        left, right = fig.subplots(1, 2)
        localization(right)
        style.panel(left, "a")
        style.panel(right, "b")
    else:
        # A new run contains the 15 survey slices only. Never mix it with saved tracks.
        left = fig.subplots()
    spectrum(left, edge)
    with args.output.open("xb") as out:
        fig.savefig(out, format="png", dpi=style.DPI)


if __name__ == "__main__":
    main()
