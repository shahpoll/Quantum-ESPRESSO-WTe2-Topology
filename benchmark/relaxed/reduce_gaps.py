"""Reduce the +1.75% strain tables on identical fractional momenta."""

import csv
import hashlib
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
TICKS = 393216
CASES = {
    ("18x9", 0.005): "18x9-005.tsv",
    ("18x9", 0.010): "18x9-010.tsv",
    ("24x12", 0.005): "24x12-005.tsv",
    ("24x12", 0.010): "24x12-010.tsv",
}


def _check_files(folder):
    """Verify the complete data inventory before parsing any tables."""
    names = set(CASES.values()) | {"geometries.tsv"}
    for line in (folder / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        if name not in names:
            raise ValueError(f"Unexpected or duplicate manifest entry: {name}")
        names.remove(name)
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch: {name}")
    if names:
        raise ValueError(f"Missing manifest entries: {sorted(names)}")


def _read_edges(lines):
    rows = csv.reader(lines, delimiter="\t")
    if next(rows, None) != ["x_tick", "y_tick", "band124_eV", "band125_eV"]:
        raise ValueError("Unexpected band table header")
    table = {}
    for x, y, lower, upper in rows:
        k = int(x), int(y)
        if k in table or not all(0 <= tick <= TICKS // 2 for tick in k):
            raise ValueError(f"Duplicate or out-of-range momentum: {k}")
        v, c = float(lower), float(upper)
        if not (math.isfinite(v) and math.isfinite(c) and v <= c):
            raise ValueError(f"Invalid pair of energies at {k}")
        table[k] = v, c
    return table


def _common_points(tables):
    """Keep the intersection and verify the recorded sampling design."""
    grids = [set(table) for table in tables]
    common = set.intersection(*grids)
    if (len(common) != 1370 or grids[0] != common or len(grids[1]) != 1387
            or not grids[1] == grids[2] == grids[3]):
        raise ValueError("Unexpected coverage of the four momentum grids")
    uniform = {(i * TICKS // 24, j * TICKS // 12)
               for i in range(13) for j in range(7)}
    shifted = {((2*i + 1) * TICKS // 192, (2*j + 1) * TICKS // 96)
               for i in range(48) for j in range(24)}
    if not (uniform | shifted) <= common:
        raise ValueError("Missing uniform or shifted grid point")
    return common


def _gaps(table, points):
    """Return signed indirect and minimum direct gaps in meV."""
    vbm = max(table[k][0] for k in points)
    cbm = min(table[k][1] for k in points)
    direct = min(table[k][1] - table[k][0] for k in points)
    return 1000 * (cbm - vbm), 1000 * direct


def calculate():
    """Return one comparison row per mesh and width, ordered mesh first."""
    _check_files(HERE)
    tables = []
    for name in CASES.values():
        with (HERE / name).open(encoding="ascii", newline="") as stream:
            tables.append(_read_edges(stream))
    common = _common_points(tables)
    result = []
    for (mesh, width), table in zip(CASES, tables):
        indirect, direct = _gaps(table, common)
        if (indirect, direct) != _gaps(table, table):
            raise ValueError(f"Extra points change the extrema for {mesh} at {width} Ry")
        result.append(dict(mesh=mesh, width=width, indirect_meV=indirect,
                           direct_meV=direct))
    return result


if __name__ == "__main__":
    print(json.dumps(calculate(), indent=2, allow_nan=False))
