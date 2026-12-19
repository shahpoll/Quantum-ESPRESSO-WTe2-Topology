"""Standard-library checks of compact +1% edge diagnostics, with no eigensolver."""
import csv
import itertools
import json
from pathlib import Path
import unittest


BASE = Path(__file__).resolve().parent
CHECKS = json.loads((BASE / "checks.json").read_text())
WIDTHS = ("40", "64")
SIDES = ("left", "right")


def read(name):
    with (BASE / name).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def groups(rows, *keys):
    result = {}
    for row in rows:
        key = tuple(row[k] for k in keys)
        result.setdefault(key, []).append(row)
    return result


def same_side_widths(rows, energy, weight):
    for side in SIDES:
        a, b = [r for r in rows if r["side"] == side]
        if {a["width"], b["width"]} != set(WIDTHS):
            raise ValueError("Expected one state at each width")
        if abs(float(a[energy])-float(b[energy])) > .002 or abs(float(a[weight])-float(b[weight])) > .05:
            return False
    return True


class EdgeResults(unittest.TestCase):
    def test_localization_rule(self):
        stations = groups(read("localization.tsv"), "q_num")
        self.assertEqual(len(stations), 49)
        for cutoff, expected in [(.49,(32896,33024)), (.5,(33136,33137)),
                                 (.51,(33280,33408)), (.55,(34304,34432))]:
            passed, failed = [], []
            for (tick,), rows in stations.items():
                self.assertEqual(len(rows), 4)
                ok = same_side_widths(rows, "energy_eV", "weight") and all(
                    float(r["weight"]) >= cutoff and float(r["middle"]) <= .05 and
                    float(r["clearance_meV"]) > max(CHECKS["near_edge_margin_meV"], float(r["mesh_change_meV"]))
                    for r in rows)
                (passed if ok else failed).append(int(tick))
            self.assertEqual((max(failed), min(passed)), expected)
        for r in CHECKS["bracket_projections"]:
            self.assertGreater(r["min_dft_clearance_meV"] - CHECKS["near_edge_margin_meV"], .49)

    def test_rotation_changes_the_weight_decision(self):
        pair = groups(read("upper-pair.tsv"), "q_num", "basis")
        self.assertEqual(set(pair), set(itertools.product(("23","24"), ("individual","subspace"))))
        for key, rows in pair.items():
            self.assertEqual(len(rows), 4)
            self.assertTrue(all(float(r["split_meV"]) > .0001 for r in rows))
            self.assertTrue(all((float(r["sigma_meV"]) > 0) == (key[1]=="subspace") for r in rows))
            self.assertTrue(all(float(r["pair_clearance_meV"]) > 9.96 for r in rows))
            ok = same_side_widths(rows, "mean_eV", "weight") and all(
                float(r["weight"]) >= .5 and float(r["middle"]) <= .05 for r in rows)
            self.assertEqual(ok, key != ("23","individual"))
            if key == ("23","individual"):
                self.assertLess(max(float(r["weight"]) for r in rows), .5)

    def test_side_order_and_extent(self):
        by_width = groups(read("localization.tsv"), "width", "side")
        self.assertEqual(set(by_width), set(itertools.product(WIDTHS, SIDES)))
        crossing = {}
        for key, rows in by_width.items():
            values = sorted((int(r["q_num"]), float(r["weight"])) for r in rows)
            self.assertEqual(len(values), 49)
            self.assertEqual((values[0][0], values[-1][0]), (32768, 36864))
            self.assertTrue(all(0 < a[1] < b[1] < 1 for a, b in zip(values, values[1:])))
            crossing[key] = next(q for q, weight in values if weight >= .5)
        self.assertLess(max(crossing["64", side] for side in SIDES),
                        min(crossing["40", side] for side in SIDES))
        for side in SIDES:
            self.assertTrue(33135 <= crossing["40", side] <= 33137)


if __name__ == "__main__":
    unittest.main()
