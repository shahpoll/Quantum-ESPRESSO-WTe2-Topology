"""Check the two-width spin comparison and plot the 64-cell full-state spin vectors."""
import argparse
from pathlib import Path
import sys

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from spin_checks import BRANCHES, SIDES, SIGNS, load

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import plotstyle as style


def figure(records, failures):
    style.apply()
    fig = Figure(figsize=(7.2, 4.95))
    FigureCanvasAgg(fig)
    axes = fig.subplots(2, 2, sharey=True)
    fig.subplots_adjust(left=.096, bottom=.114, top=.872, right=.974, wspace=.068, hspace=.32)
    colors = [style.BLUE, style.RUST, style.TEAL]
    for i, branch in enumerate(BRANCHES):
        for j, edge in enumerate(SIDES):
            ax = axes[i, j]
            rows = sorted((r for r in records
                           if (r["branch"], r["edge"], r["width"]) == (branch, edge, 64)),
                          key=lambda r: r["tick"])
            ax.axhline(0, lw=.6, color="#AAB3BB", zorder=0)
            for sign, factor in zip(SIGNS, (1, -1)):
                q = [factor * r["k"] for r in rows]
                for k, color in enumerate(colors):
                    ax.plot(q, [r[sign]["spin"][k] for r in rows], marker="o", ms=1.95,
                            mec=color, mfc=color, mew=.25, color=color, lw=.86)
                excluded = [factor*r["k"] for r in rows if failures[branch, r["tick"]]]
                # Separate the two closest failure marks vertically, preserving q.
                for index, x in enumerate(excluded):
                    lo, hi = (.037, .095)
                    if i == 0:
                        lo, hi = ((.03, .061), (.072, .103))[index]
                    ax.vlines(x, lo, hi, transform=ax.get_xaxis_transform(),
                              color=style.INK, lw=.63)
            ax.set(ylim=(-1.2, 1.23), yticks=[-1, -.5, 0, .5, 1],
                   title=f"{branch.capitalize()} branch, {edge} edge")
            ax.title.set_fontsize(10.5)
            endpoint = 12 if i == 0 else 8
            ax.set(xlim=(-.177, .177), xticks=[-1/6, -1/endpoint, 0, 1/endpoint, 1/6],
                   xticklabels=["−1/6", f"−1/{endpoint}", "0", f"1/{endpoint}", "1/6"])
            ax.tick_params(axis="x", length=2.5)
            style.minor(ax, x=None)
            style.panel(ax, "abcd"[2*i+j], x=.035, y=.967)
    handles = [Line2D([], [], color=c, lw=1.5, label=rf"$\langle S_{name}\rangle$")
               for c, name in zip(colors, "xyz")]
    handles.append(Line2D([], [], color=style.INK, marker="|", ms=6, ls="none",
                          label="Failed combined checks"))
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(.534, 1), ncol=4,
               columnspacing=1.65, fontsize=9)
    fig.supxlabel(r"Long-edge momentum $q$", fontsize=10.5, x=.533, y=.014)
    fig.supylabel(r"64-cell spin expectation ($\hbar/2$)", fontsize=10.5, x=.012, y=.49)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="PNG destination")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".png":
        parser.error("Expected an output filename ending in .png")
    records, failures = load()
    for branch in BRANCHES:
        decisions = [not f for (label, _), f in failures.items() if label == branch]
        print(f"{branch} branch passed at {sum(decisions)} of {len(decisions)} momentum magnitudes")
    fig = figure(records, failures)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, format="png", dpi=style.DPI)


if __name__ == "__main__":
    main()
