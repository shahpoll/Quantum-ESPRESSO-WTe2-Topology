"""Replay inversion products and Wilson crossing counts at +1% short-axis strain."""

import argparse
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TABLE = HERE.parent / "data" / "matched-band-edges.tsv"
TABLE_HASH = "214483548ea737da88e86f633cebce4145039620671d5a3a907730700c54720e"
TRIM = ((0, 0), (0.5, 0), (0, 0.5), (0.5, 0.5))
REFERENCES = (0.11, 0.29, 0.47, 0.63, 0.81)
PLOT_REF = 0.47


def require(ok, message):
    if not ok:
        raise ValueError(message)


def records():
    names = {"parity.json", "wilson-checks.json", "wilson-0.json", "wilson-1.json"}
    saved = {}
    for line in (HERE / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split()
        require(name in names, f"Unexpected or repeated file: {name}")
        names.remove(name)
        data = (HERE / name).read_bytes()
        require(sha256(data).hexdigest() == digest, f"Bad checksum: {name}")
        saved[name] = json.loads(data)
    require(not names, f"Incomplete manifest: {names}")
    return saved


def dft_pairs():
    require(sha256(TABLE.read_bytes()).hexdigest() == TABLE_HASH, "Changed DFT table")
    pairs = {}
    with TABLE.open(encoding="ascii", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if row["strain_tag"] == "p010":
                k = float(row["kx_frac"]), float(row["ky_frac"])
                v, c = float(row["band124_eV"]), float(row["band125_eV"])
                require(k not in pairs and math.isfinite(c - v) and c > v,
                        f"Bad rank separation or duplicate momentum: {k}")
                pairs[k] = (v, c)
    require(len(pairs) == 2175 and set(TRIM) <= pairs.keys(), "Incomplete +1% sample")
    return pairs


def parity_index(record, pairs):
    """Count one inversion eigenvalue per Kramers pair at each invariant momentum."""
    require(0 <= record["inversion_residual_bohr"] < 1e-5, "Inversion mismatch")
    require(len(record["rows"]) == 4, "Need four inversion records")
    products = dict(full=1, deep=1, active=1)
    odd_pairs = []
    for k, row in zip(TRIM, record["rows"]):
        require(tuple(row["k"]) == (*k, 0), "Incorrect invariant momentum")
        require(row["matched"] == row["total"] > 0, "Unmatched plane waves")
        require(all(0 <= row[key] < 1e-8 for key in ("hermitian_error", "norm_error")),
                "Projection check failed")
        v, c = pairs[k]
        require(abs(row["direct_meV"] - 1000 * (c - v)) < 1e-5,
                f"Direct gap disagrees with DFT at {k}")
        for group, rank in (("full", 124), ("deep", 96), ("active", 28)):
            block = row[group]
            n = block["odd_states"]
            require(type(n) is int and 0 <= n <= rank and n % 2 == 0 and block["paired"],
                    f"Invalid odd-parity count at {k}")
            sign = (-1) ** (n // 2)
            require(sign == block["delta"] and 0 <= block["parity_residual"] < 1e-8
                    and abs(block["min_abs"] - 1) < 1e-8, f"Invalid parity at {k}")
            products[group] *= sign
        require(row["full"]["odd_states"] ==
                row["deep"]["odd_states"] + row["active"]["odd_states"],
                f"Band groups disagree at {k}")
        odd_pairs.append(row["full"]["odd_states"] // 2)
    require(products == record["products"], "Stored parity products disagree")
    return {"odd_pairs": odd_pairs, "products": products, "nu": (1 - products["full"]) // 2}


def spacings(row):
    return [b - a for a, b in zip(row, row[1:] + [row[0] + 1])]


def midpoint(row):
    gaps = spacings(row)
    j = gaps.index(max(gaps))
    return (row[j] + gaps[j] / 2) % 1


def pair_error(row):
    gaps = spacings(row)
    return min(max(gaps[::2]), max(gaps[1::2]))


def match(a, b):
    """Find the least squared displacement among order-preserving circular matches."""
    shifts = ([(v - u + .5) % 1 - .5 for u, v in zip(a, b[j:] + b[:j])]
              for j in range(len(a)))
    return min(shifts, key=lambda ds: sum(d * d for d in ds))


def segments(flow):
    x, phases = flow["transverse"], flow["centres"]
    for x0, x1, a, b in zip(x, x[1:], phases, phases[1:]):
        for u, d in zip(a, match(a, b)):
            yield x0, x1, u, u + d


def intersections(paths, ref):
    """Locate crossings on the phase circle, including copies of the reference."""
    for x0, x1, u, v in paths:
        if math.floor(u - ref) != math.floor(v - ref):
            level = ref + math.floor(max(u, v) - ref)
            yield x0 + (x1 - x0) * (level - u) / (v - u)


def check_flow(flow, summary):
    phases, x = flow["centres"], flow["transverse"]
    require(len(phases) == 73 and x == [i / 144 for i in range(73)],
            "Incomplete transverse sampling")
    for row in phases:
        require(len(row) == 28 and sorted(row) == row and all(0 <= p < 1 for p in row),
                "Expected 28 ordered phases per slice")
    gaps = [midpoint(row) for row in phases]
    require(len(flow["largest_gap"]) == 73 and
            all(abs(a - b) < 1e-12 for a, b in zip(gaps, flow["largest_gap"])),
            "Incorrect largest-gap midpoint")
    errors = [pair_error(row) for row in (phases[0], phases[-1])]
    require(all(abs(a - b) < 1e-12 for a, b in zip(errors, summary["endpoint_pair_error"])),
            "Endpoint pairing disagrees with the diagnostic")
    # Either arc gives the same parity because each slice contains 28 phases.
    count = sum(min(a, b) < p < max(a, b)
                for a, b, row in zip(gaps, gaps[1:], phases[1:]) for p in row)
    paths = list(segments(flow))
    counts = [len(list(intersections(paths, ref))) for ref in REFERENCES]
    require(all(n % 2 == count % 2 == summary["z2"] for n in counts),
            "Crossing parities disagree")
    return {"axis": summary["axis"], "largest_gap_count": count,
            "fixed_counts": counts, "nu": count % 2}


def calculate(saved=None):
    if saved is None:
        saved = records()
    pairs = dft_pairs()
    parity = parity_index(saved["parity.json"], pairs)
    checks = saved["wilson-checks.json"]
    by_grid = {(row["axis"], row["n"]): row for row in checks}
    expected = {(axis, n) for axis in (0, 1) for n in (48, 96, 144)}
    require(len(checks) == 6 and set(by_grid) == expected, "Missing Wilson grid")
    for row in checks:
        require(row["z2"] == parity["nu"] and 0 < row["min_link"] <= 1 and
                0 < row["refined_direct_meV"] <= row["sampled_direct_meV"] and
                len(row["endpoint_pair_error"]) == 2 and
                all(0 <= e < 1e-4 for e in row["endpoint_pair_error"]),
                "Wilson diagnostics disagree or fail quality checks")
    flows = [check_flow(saved[f"wilson-{axis}.json"], by_grid[axis, 144]) for axis in (0, 1)]
    v, c = zip(*pairs.values())
    return {"parity": parity, "wilson_144": flows, "references": REFERENCES,
            "dft_indirect_meV": 1000 * (min(c) - max(v)),
            "dft_direct_meV": 1000 * min(b - a for a, b in pairs.values())}


def plot(saved, output):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.collections import LineCollection
    from matplotlib.figure import Figure
    sys.path.insert(0, str(HERE.parents[1] / "scripts"))
    import plotstyle as style

    style.apply()
    fig = Figure(figsize=(7.15, 3.32), layout="constrained")
    FigureCanvasAgg(fig)
    axes = fig.subplots(1, 2, sharey=True)
    for axis, ax in enumerate(axes):
        flow = saved[f"wilson-{axis}.json"]
        paths = list(segments(flow))
        # Split trajectories at the phase seam to avoid vertical wraparound lines.
        lines = []
        for x0, x1, u, v in paths:
            if 0 <= v < 1:
                lines.append(((x0, u), (x1, v)))
            else:
                seam = 0 if v < 0 else 1
                at = x0 + (x1 - x0) * (seam - u) / (v - u)
                lines.extend([((x0, u), (at, seam)),
                              ((at, 1 - seam), (x1, v + 1 - 2*seam))])
        ax.add_collection(LineCollection(lines, colors=style.BLUE, linewidths=.65))
        ax.plot(flow["transverse"], flow["centres"], "o", ms=1.25, mew=0,
                color=style.BLUE)
        ax.axhline(PLOT_REF, color=style.RUST, lw=.9, ls=(0, (4, 2.5)))
        hits = list(intersections(paths, PLOT_REF))
        ax.scatter(hits, [PLOT_REF] * len(hits), s=34, lw=1.1, edgecolors=style.RUST,
                   facecolors="none", zorder=4)
        ax.set(xlim=(0, .5), ylim=(-.025, 1.025),
               xlabel=(r"$k_y b/(2\pi)$" if axis == 0 else r"$k_x a/(2\pi)$"),
               xticks=[0, .1, .2, .3, .4, .5], yticks=[0, .2, .4, .6, .8, 1])
        ax.set_title(r"Loop along $k_x$" if axis == 0 else r"Loop along $k_y$",
                     fontsize=10.5, pad=5)
        style.panel(ax, "ab"[axis], x=0, y=1.07)
        style.minor(ax)
    axes[0].set_ylabel(r"Wilson phase $\theta/(2\pi)$")
    from matplotlib.lines import Line2D
    fig.legend(handles=[
        Line2D([], [], color=style.BLUE, marker="o", ms=2.4, lw=.8,
               label=r"1T$^\prime$-WTe$_2$, $\varepsilon_{xx}=+1\%$"),
        Line2D([], [], color=style.RUST, marker="o", markerfacecolor="none",
               lw=.9, ls="--", label=r"Crossing at $\theta/(2\pi)=0.47$")
    ], loc="outside lower center", ncol=2, fontsize=9, columnspacing=2.5)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, format="png", dpi=style.DPI)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Save the Wilson phase plot as a PNG")
    args = parser.parse_args()
    saved = records()
    result = calculate(saved)
    if args.output is not None:
        require(args.output.suffix.lower() == ".png", "Specify a PNG output")
        plot(saved, args.output)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
