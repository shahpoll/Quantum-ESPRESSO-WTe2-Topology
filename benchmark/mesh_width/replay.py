"""Recompute the +1.75% fixed-ion mesh and occupation-width comparison."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = "f8c74f2adc5e1dfbcf735b456c675c956813400dba1c4af134d7f9df8fb4bdaa"
N = 393216
UNIT = N // 3072
BASE = "12x6-010"
# Increasing density mesh at 0.010 Ry, then at 0.005 Ry.
SIZES = {BASE: 1679, "18x9-010": 190, "12x6-005": 193, "18x9-005": 193}
UNIFORM = {(N*i//24, N*j//12) for i in range(13) for j in range(7)}
SHIFTED = {(N*(2*i+1)//192, N*(2*j+1)//96) for i in range(48) for j in range(24)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checked(path, expected):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == expected, f"Changed file {path.name}")
    return data.decode("utf-8")


def initial_design():
    """Rebuild the three new searches before adaptive placement of neighbors."""
    points = UNIFORM | {(UNIT*i, 0) for i in range(368, 513, 8)}
    for center in (0, 462, 405):
        for step in (1, 2, 4, 8, 16, 32, 64):
            for dx in (-step, 0, step):
                for dy in (0, step):
                    if not (dx and dy) or step in (8, 32):
                        points.add((UNIT*abs(center+dx), UNIT*dy))
    return points


def read_pairs(text, tag=None):
    """Read the local integer ticks or the earlier fractional-coordinate export."""
    pairs = {}
    for r in csv.DictReader(text.splitlines(), delimiter="\t"):
        if tag is None:
            key = int(r["x_tick"]), int(r["y_tick"])
        else:
            if r["strain_tag"] != tag:
                continue
            raw = [N*float(r[k]) for k in ("kx_frac", "ky_frac")]
            require(all(abs(x-round(x)) < 1e-6 for x in raw), "Off-grid fractional coordinate")
            key = tuple(round(x) for x in raw)
        v, c = float(r["band124_eV"]), float(r["band125_eV"])
        require(key not in pairs and all(0 <= x <= N//2 for x in key), "Duplicate or invalid point")
        require(math.isfinite(v) and math.isfinite(c) and v <= c, "Invalid band ranks")
        pairs[key] = (v, c)
    return pairs


def measure(pairs, keys=None):
    keys = sorted(pairs if keys is None else keys)
    require(keys and set(keys) <= pairs.keys(), "Missing band samples")
    v = max(keys, key=lambda k: pairs[k][0])
    c = min(keys, key=lambda k: pairs[k][1])
    d = min(keys, key=lambda k: pairs[k][1] - pairs[k][0])
    return dict(n=len(keys), indirect_meV=1000*(pairs[c][1] - pairs[v][0]),
                direct_meV=1000*(pairs[d][1] - pairs[d][0]),
                vbm=[x/N for x in v], cbm=[x/N for x in c], direct_k=[x/N for x in d])


def contrasts(a, b, c, d):
    """Each subtraction compares gaps that were formed within individual densities."""
    values = (a, b, c, d)
    return dict(mesh_at_010=b-a, mesh_at_005=d-c, width_at_12x6=c-a, width_at_18x9=d-b,
                difference_of_differences=(d-c)-(b-a), observed_range=max(values)-min(values),
                all_positive=min(values)>0)


def check_control(tag, case, info):
    text = checked(ROOT / (tag+".in"), case["scf_input_sha256"])
    flags = ("calculation='scf'", "nbnd=148", "ecutwfc=90,ecutrho=360",
             "noncolin=.true.,lspinorb=.true.", "occupations='smearing',smearing='mv'",
             "conv_thr=1.0d-11", "W_nc_stringent.upf", "Te_nc_stringent.upf")
    require(all(flag in text for flag in flags), "Unexpected SCF settings")
    mesh = [int(v) for v in text.split("K_POINTS automatic")[1].split()]
    width = float(text.split("degauss=")[1].splitlines()[0])
    require(mesh == case["mesh"] + [0, 0, 0] and width == case["mv_Ry"], "Wrong mesh or width")
    cell = text.split("CELL_PARAMETERS (bohr)")[1].split("ATOMIC_POSITIONS")[0]
    lengths = info["cell_bohr"]
    require(list(map(float, cell.split())) == [lengths[i] if i == j else 0
                                             for i in range(3) for j in range(3)], "Mismatched cell")
    atoms = text.split("ATOMIC_POSITIONS (bohr)")[1].split("K_POINTS")[0]
    coords = [line.split() for line in atoms.strip().splitlines()]
    require([[s, list(map(float, xyz))] for s, *xyz in coords] == info["atoms_bohr"], "Mismatched ions")
    forces = case["force_Ry_bohr"]
    require(len(forces) == 18 and all(map(math.isfinite, forces)) and
            max(map(abs, forces)) == case["max_force_Ry_per_bohr"], "Force summary mismatch")
    require(max(case["max_repeat_meV"], case["max_scf_diff_meV"]) <= .1, "Anchor check failed")


def replay(source=None):
    info = json.loads(checked(ROOT / "cases.json", MANIFEST))
    cases = info["cases"]
    require(set(cases) == set(SIZES) and info["k_denominator"] == N, "Case or coordinate mismatch")
    require(len({r["density_sha256"] for r in cases.values()}) == 4, "Duplicate density")
    fresh = info["fresh_12x6_005_check"]
    require(fresh["fresh_density_sha256"] == cases["12x6-005"]["density_sha256"] and
            fresh["fresh_warnings"] == fresh["final_warnings"] == 0 and
            fresh["max_rank124_125_delta_meV"] <= .1 and
            fresh["max_force_delta_Ry_bohr"] <= 1e-5 and
            abs(fresh["energy_delta_Ry"]) <= 1e-6, "Missing or inconsistent clean 12x6 rerun")
    design, tables = initial_design(), {}
    for tag, n in SIZES.items():
        case = cases[tag]
        data = read_pairs(checked(ROOT / (tag+".tsv"), case["table_sha256"]))
        require(len(data) == n and UNIFORM <= data.keys(), f"Incomplete search {tag}")
        if tag != BASE:
            check_control(tag, case, info)
            require(design <= data.keys(), f"Incomplete initial sample {tag}")
        tables[tag] = data

    common = set.intersection(*(set(p) for p in tables.values()))
    planned = design & common
    require((len(design), len(planned), len(common)) == (175, 167, 177), "Shared set mismatch")
    groups = {"uniform": UNIFORM, "shared_design": planned, "shared_refined": common,
              "all_available": None}
    report = {"cases": {}, "changes_meV": {}}
    for tag, pairs in tables.items():
        row = {name: measure(pairs, keys) for name, keys in groups.items()}
        # Check how well the two neighboring direct minima are separated.
        neighboring = [measure(pairs, [(i*UNIT, 0)])["direct_meV"] for i in (404, 405)]
        row["direct_404_minus_405_meV"] = neighboring[0] - neighboring[1]
        peak = cases[tag]["max_force_Ry_per_bohr"]
        row.update(max_force_Ry_per_bohr=peak, meets_original_force_threshold=peak <= .0001)
        report["cases"][tag] = row
    for group in ("shared_design", "shared_refined", "all_available"):
        report["changes_meV"][group] = {
            k: contrasts(*(report["cases"][t][group][k] for t in SIZES))
            for k in ("indirect_meV", "direct_meV")
        }
    report["shifted_only_p0175"] = measure(tables[BASE], SHIFTED)
    if source is not None:
        text = checked(source, info["baseline_source_sha256"])
        require(read_pairs(text, "p0175") == tables[BASE], "Mismatch against the original union")
        reference = read_pairs(text, "p010")
        report["p010"] = dict(uniform=measure(reference, UNIFORM),
                              shifted_only=measure(reference, SHIFTED), cumulative=measure(reference))
    report["scope"] = ("Fixed ions at +1.75%. The range measures sensitivity within sampled choices. "
                       "Relaxed-ion convergence and a crossover strain remain unresolved.")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Also verify the original matched-band-edges.tsv")
    print(json.dumps(replay(parser.parse_args().source), indent=2, allow_nan=False))
