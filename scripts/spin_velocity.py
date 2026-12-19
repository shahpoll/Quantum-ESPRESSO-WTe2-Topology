"""Compare spin, velocity and dispersion for the same left-edge eigenstates."""
from pathlib import Path
import sys
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np

import plotstyle as style

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/"benchmark"/"spin"))
from spin_checks import load

EF = 1.9745585571368112  # eV
B = 6.292419e-10         # m, fixed long axis
HBAR = 6.582119569e-16   # eV s


def series():
    records, excluded = load()
    rows = sorted((r for r in records if (r["width"], r["edge"], r["branch"]) == (64, "left", "lower")),
                  key=lambda r: r["tick"])
    keep = np.array([not excluded.get(("lower", r["tick"])) for r in rows])
    if len(rows) != 35 or keep.sum() != 33:
        raise ValueError("Unexpected lower branch selection")
    result = []
    for sign, field in [(-1, "negative"), (1, "positive")]:
        q = sign * np.array([r["k"] for r in rows])
        e = np.array([r[field]["energy_eV"] for r in rows])
        velocity = np.array([r[field]["velocity_m_s"] for r in rows])
        sy = np.array([r[field]["spin"][1] for r in rows])
        # Differentiate each sampled segment independently. No points across q = 0.
        slope = np.gradient(e, q, edge_order=2)*B/(2*np.pi*HBAR)
        if not np.allclose(slope, velocity, atol=0, rtol=.001):
            raise ValueError("Saved velocities differ from the local energy slopes by more than 0.1%")
        result.append((q[keep], 1000*(e[keep]-EF), sy[keep], velocity[keep]/1e5))
    return result


def draw(values, path):
    style.apply()
    fig, axes = plt.subplots(1, 3, figsize=(8.4, 2.92))
    fig.subplots_adjust(left=.074, bottom=.202, right=.98, top=.945, wspace=.353)
    labels = (r"$E-E_{\mathrm{ref}}$ (meV)", r"$\langle S_y \rangle$ ($\hbar/2$)",
              r"$v_y$ ($10^5$ m s$^{-1}$)")
    for i, a in enumerate(axes):
        a.set(xlim=(-.189, .189), xlabel=r"Long-edge momentum $q$", ylabel=labels[i],
              ylim=((-104, -12), (-1.16, 1.16), (-1.82, 1.82))[i])
        a.set_xticks(np.arange(-2, 3)/12, ["−1/6", "−1/12", "0", "1/12", "1/6"])
        a.xaxis.set_minor_locator(MultipleLocator(1/48))
        a.yaxis.set_major_locator(MultipleLocator((20, .5, .5)[i]))
        style.minor(a, x=None)
        if i:
            a.axhline(0, lw=.55, color=style.GRAY)
        style.panel(a, "abc"[i], x=.035, y=.965)
        for data, color in zip(values, (style.BLUE, style.RUST)):
            q, y = data[0], data[i+1]
            k = np.flatnonzero(abs(q) == 3/32).item()
            a.axvline(q[k], color=style.GRAY, lw=.5, ls=(0, (3, 3)), alpha=.64)
            a.plot(q, y, color=color, lw=1, marker="o", ms=2.05, mew=0)
            a.plot(q[k], y[k], color=color, marker="o", ms=5.2,
                   mfc="white", mew=1.12, zorder=3)
            if i == 0:
                continue
            txt = f"{y[k]:+.3f}".replace("-", "−")
            a.annotate(txt, xy=(q[k], y[k]), xytext=(0, -19 if y[k]>0 else 19),
                       ha="center", va="center", color=color, textcoords="offset points",
                       bbox=dict(fc="white", ec="none", pad=.5), fontsize=9)
    at_pair = np.flatnonzero(values[0][0] == -3/32).item()
    axes[0].annotate(f"{values[0][1][at_pair]:.2f}".replace("-", "−"),
                     (0, -35), ha="center", va="center", fontsize=9.3)
    axes[0].text(0, -58, r"$|q|=3/32$", ha="center", va="center", fontsize=9)
    for m in (-1, 1):
        axes[0].annotate("", xy=(m*3/32, -51), xytext=(m*.045, -56),
                         arrowprops=dict(arrowstyle="->", color=style.GRAY, lw=.6))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    draw(series(), parser.parse_args().output)
