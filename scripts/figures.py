"""Plots of stored quantities with explicit energy references and units."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hamiltonian import DATA

INK = "#192e46"
BLUE = "#126d89"
RUST = "#b94f2c"
GREY = "#647385"


def clean_axes(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#afbdc7")
    ax.tick_params(length=3, colors=INK)
    ax.grid(axis="y", color="#e6ebee", linewidth=0.7)
    ax.set_axisbelow(True)


def bands(table, reference, destination):
    k = table[:, 1:3]
    # Reciprocal distances between the corners are stored in inverse angstroms.
    corners = np.loadtxt(DATA / "wte2_band.labelinfo.dat", usecols=2)
    anchors = np.arange(0, 81, 20)
    x = np.interp(np.arange(len(k)), anchors, corners)
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(9.4, 6.1), sharex=True,
                                     gridspec_kw={"height_ratios": [2.15, 1]},
                                     layout="constrained")
    for ax in (top, bottom):
        clean_axes(ax)
        for tick in corners[1:-1]:
            ax.axvline(tick, lw=0.8, color="#bdcad5", zorder=0)
        ax.set_xlim(0, x[-1])
        ax.axhline(0, lw=0.8, color=GREY, ls="--")
    for i, color in enumerate((BLUE, RUST)):
        top.plot(x, table[:, 5+i]-reference, color=color, lw=1.6, marker="o",
                 ms=3.2, label=f"QE {52+i}")
        top.plot(x, table[:, 7+i]-reference, color=color, lw=1.2, ls=(0, (3, 2)),
                 label=f"Wannier {26+i}")
        bottom.plot(x, table[:, 9+i], color=color, lw=1.3, marker="o", ms=3)
    top.set_title("Monolayer WTe₂   /   Neutral-filling band ranks", loc="left",
                  weight="bold", pad=12, color=INK)
    top.set_ylabel("Energy relative to NSCF reference (eV)")
    top.legend(frameon=False, ncols=2, loc="upper right", fontsize=9, columnspacing=1.2)
    top.set_ylim(top.get_ylim()[0], top.get_ylim()[1] + 0.24)
    bottom.set_ylabel("Wannier − QE (meV)")
    bottom.set_xticks(corners, ["Γ", "X", "M", "Γ", "Y"], fontsize=12)
    bottom.set_xlabel("Wave vector along the archived path")
    idx = np.argmax(abs(table[:, 10]))
    bottom.annotate(f"{table[idx, 10]:.1f} meV at ({k[idx, 0]:g}, {k[idx, 1]:g})",
                    xy=(x[idx], table[idx, 10]), xytext=(24, 4), textcoords="offset points",
                    fontsize=9, color=RUST, arrowprops={"arrowstyle": "-", "color": RUST})
    fig.savefig(destination, dpi=180)
    plt.close(fig)


def optical(destination):
    values = np.loadtxt(DATA / "wte2-kubo_S_xy.dat")
    if (values.shape != (401, 3) or not np.isfinite(values).all()
            or values[0, 0] != 0 or np.any(np.diff(values[:, 0]) <= 0)):
        raise ValueError("Expected the three-column complex optical spectrum")
    energy, real, imag = values.T
    fig, ax = plt.subplots(figsize=(7.7, 3.85), layout="constrained")
    clean_axes(ax)
    ax.axhline(0, lw=0.8, color=GREY)
    ax.plot(energy, real, lw=2, color=BLUE, label="Real")
    ax.plot(energy, imag, lw=2, color=RUST, label="Imaginary", ls="--")
    ax.set_title("Symmetric optical conductivity   /   xy component", loc="left",
                 weight="bold", color=INK, pad=12)
    ax.set(xlim=(0, energy[-1]), xlabel="Photon energy ℏω (eV)", ylabel="Conductivity (S/cm)")
    ax.legend(loc="lower right", frameon=False)
    fig.savefig(destination, dpi=180)
    plt.close(fig)


def ribbon(records, destination):
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(8, 3.9), layout="constrained")
    for ax, width in zip(axes, (30, 40)):
        clean_axes(ax)
        subset = records[(records[:, 0] == width) & (abs(records[:, 1]) == .3)]
        for direction, color in [(1, BLUE), (-1, RUST)]:
            data = subset[direction * subset[:, 1] > 0]
            ax.scatter(data[:, 2]*1000, data[:, 3]*100, facecolor="none", edgecolor=color,
                       s=25, label=f"{direction*.3:+.2f}", marker="o" if direction == 1 else "s")
        ax.set_title(f"{width} cells", loc="left", color=INK, weight="bold")
        ax.set(xlim=(-305, 305), ylim=(-3, 105), xticks=[-300, -150, 0, 150, 300])
        ax.legend(title="Fractional kₓ", loc="upper right", frameon=False)
    axes[0].set_ylabel("Weight in first three cells (%)")
    fig.supxlabel("Energy relative to NSCF reference (meV)", fontsize=10)
    fig.savefig(destination, dpi=180)
    plt.close(fig)


def render(results, destination, reference):
    destination.mkdir(exist_ok=True, parents=True)
    bands(np.loadtxt(results / "path.tsv", skiprows=1), reference, destination / "bands.png")
    optical(destination / "optical.png")
    ribbon(np.loadtxt(results / "ribbon.tsv", skiprows=1), destination / "ribbon.png")
