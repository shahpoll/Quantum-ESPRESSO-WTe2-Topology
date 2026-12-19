"""Reclassify the saved physical spin and velocity records of the +1% long edge."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from math import dist, hypot, isclose, isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEN = 393216
WIDTHS = (40, 64)
SIDES = ("left", "right")
SIGNS = ("positive", "negative")
BRANCHES = ("lower", "upper")
MARGIN = 1.3473721281433981  # maximum observed bulk interpolation error in meV


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_tables(root=HERE):
    tables = {}
    for line in (root / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        require(name in ("pairs.json", "operators.json", "subspace.json") and name not in tables,
                "Unexpected entry in the spin manifest")
        payload = (root / name).read_bytes()
        require(sha256(payload).hexdigest() == digest, f"Checksum mismatch for {name}")
        tables[name] = json.loads(payload)
    require(len(tables) == 3, "Incomplete spin manifest")
    return tables["pairs.json"], tables["operators.json"], tables["subspace.json"]


def cosine(a, b):
    return sum(x*y for x, y in zip(a, b)) / (hypot(*a) * hypot(*b))


def compare(x, y, label):
    require(isclose(x, y, rel_tol=1e-12, abs_tol=1e-11), f"Inconsistent {label}")


def evaluate(row):
    """Return decisions from the archived observables, without reading the flags."""
    a, b = (row[key] for key in SIGNS)
    for state in (a, b):
        weights = [state[key] for key in ("weight", "opposite", "middle")]
        require(min(weights) >= 0 and sum(weights) <= 1 + 1e-9, "Invalid cell weights")
        for key in ("spin", "edge_spin"):
            require(len(state[key]) == 3 and 0 < hypot(*state[key]) <= 1.01, "Invalid spin")
    p, n = a["spin"], b["spin"]
    u, v = a["edge_spin"], b["edge_spin"]
    vp, vn = a["velocity_m_s"], b["velocity_m_s"]
    gap = 1000 * abs(a["energy_eV"] - b["energy_eV"])
    total = dist(p, [-x for x in n])
    c, ce = cosine(p, n), cosine(u, v)
    compare(gap, row["energy_difference_meV"], "partner energy difference")
    compare(total, row["spin_sum_norm"], "spin sum")
    compare(c, row["spin_cosine"], "spin cosine")
    compare(ce, row["edge_spin_cosine"], "edge spin cosine")
    require(isfinite(row["clearance_meV"]), "Nonfinite clearance")
    return {
        "partner": (min(row["overlap2"], row["back_overlap2"]) > .95
                    and row["T2_error"] < .1 and gap < 1),
        "spin": min(hypot(*p), hypot(*n)) > .1 and c < -.95 and total < .05,
        "edge_spin": min(hypot(*u), hypot(*v)) > .1 and ce < -.95,
        "velocities": (vp * vn < 0 and min(abs(vp), abs(vn)) > 1000
                       and abs(vp + vn) < .1 * max(abs(vp), abs(vn))),
        # The archive stores step overlaps but omits the alternate assignment indices.
        "continuous": min(row["positive_step_overlap2"], row["negative_step_overlap2"]) > .85,
        "same_edge": all(s["weight"] > s["opposite"] for s in (a, b)),
    }


def classify(records):
    """Group by branch and |q|. A station must pass on both edges at both widths."""
    stations = defaultdict(dict)
    reasons = defaultdict(set)
    for row in records:
        station = row["branch"], row["tick"]
        key = row["edge"], row["width"]
        require(key not in stations[station], f"Repeated observation at {station}")
        stations[station][key] = row
        require(row["k"] == row["tick"] / DEN, "Wrong momentum scale")
        checks = evaluate(row)
        require(checks == row["checks"] and all(checks.values()) == row["local_helical_signature"],
                f"Mismatch with original partner or spin checks at {station}, {key}")
        localized = all(row[s]["weight"] >= .5 and row[s]["middle"] <= .05 for s in SIGNS)
        require(localized == row["localized"], "Mismatch with original spatial test")
        checks.update(localized=localized, isolated=row["clearance_meV"] > MARGIN)
        reasons[station].update(name for name, passed in checks.items() if not passed)

    grid = set(range(32768, 65537, 1024)) | {33135, 33137}
    expected = {(b, t) for b in BRANCHES for t in grid if b == "lower" or t >= 49152}
    require(set(stations) == expected, "Unexpected momentum coverage")
    for station, rows in stations.items():
        require(set(rows) == set(product(SIDES, WIDTHS)), f"Incomplete observation at {station}")
        for side, sign in product(SIDES, SIGNS):
            a, b = (rows[side, width][sign] for width in WIDTHS)
            if abs(a["energy_eV"] - b["energy_eV"]) > .002 or abs(a["weight"] - b["weight"]) > .05:
                reasons[station].add("width")
    return {key: sorted(value) for key, value in reasons.items()}


def verify_subspaces(records, subspaces):
    """Check the diagonal captures and both splittings against signed state data."""
    lookup = {(r["branch"], r["tick"], r["width"], r["edge"]): r for r in records}
    expected = {("lower" if t < 49152 else "upper", t, w)
                for t in (33137, 36864, 49152, 55296, 56320) for w in WIDTHS}
    for row in subspaces:
        key = row["branch"], row["tick"], row["width"]
        require(key in expected and row["k"] == row["tick"]/DEN, "Unexpected subspace")
        expected.remove(key)
        left, right = (lookup[key + (s,)] for s in SIDES)
        for sign in SIGNS:
            split = 1000 * abs(left[sign]["energy_eV"] - right[sign]["energy_eV"])
            compare(split, row[sign + "_splitting_meV"], "pair splitting")
        matrix = row["negative_eigenstate_overlap2"]
        for i, state in enumerate((left, right)):
            compare(matrix[i][i], state["overlap2"], "single-state capture")
        require(.9999999 < row["min_subspace_overlap2"] <= 1 + 1e-9, "Low subspace capture")
    require(not expected, "Missing subspace check")


def load():
    pairs, operators, spaces = read_tables()
    require(operators["mesh"] == 72 and operators["max_bulk_T2_defect_norm"] < 1e-5
            and operators["max_bulk_spin_odd_error"] < 1e-4, "Operator checks failed")
    records = pairs["records"]
    failures = classify(records)
    require(sorted(pairs["stations"]) == sorted({tick for branch, tick in failures}),
            "Station list differs from the records")
    verify_subspaces(records, spaces)
    return records, failures
