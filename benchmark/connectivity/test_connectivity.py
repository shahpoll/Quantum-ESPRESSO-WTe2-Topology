"""Regression and negative checks for the edge evidence."""
import hashlib
import json
from pathlib import Path
import unittest

from replay import EDGE, HERE, calculate, matches, read_table, signed_pairs


class ConnectivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p, cls.first, cls.second, cls.y, cls.capture, cls.error = calculate()
        cls.reference = json.loads((HERE / "boundary.json").read_text())

    def test_model_identity(self):
        hashes = self.reference["inputs"]["pinned"]
        operators = (HERE.parent / "spin" / "operators.json").read_bytes()
        self.assertEqual(hashlib.sha256(operators).hexdigest(), hashes["spin-01/operators.json"])
        for name, digest in json.loads(operators)["files"].items():
            self.assertEqual(digest, hashes["refit-01/" + name])

    def test_accepted_segments(self):
        self.assertEqual(list(self.first["lower"]), list(range(17, 96)))
        self.assertEqual(list(self.first["upper"]), list(range(23, 96)))
        for b, start, n in [("lower", 42, 28), ("upper", 36, 31)]:
            self.assertEqual(len(self.second[b]), n)
            self.assertEqual(list(self.second[b]), [*range(start, 95, 2), 95])
        self.assertLess(self.p[0]["c"], self.p[0]["v"])
        self.assertLess(self.p[8]["c"], self.p[8]["v"])
        self.assertGreater(self.p[9]["c"], self.p[9]["v"])
        self.assertLess(max(r["mesh_delta_meV"] for r in self.p), .164)

    def test_both_sides_must_clear_the_projection(self):
        row = dict(left=.64, right=.64, core_left=.02, core_right=.01,
                   split_meV=.5, overlap2_min=.99, rival=.01, E_left=.0017, E_right=.0012)
        margin, ok = matches(row, row, {"v": 0, "c": .5})
        self.assertAlmostEqual(margin, 1.2)
        self.assertFalse(ok)
        self.assertEqual(self.reference["companions"]["changed_joint"], 0)

    def test_signed_momentum_and_y(self):
        self.assertGreater(self.capture, .99999984)
        self.assertLess(self.error, .000504)
        for w in (40, 64):
            self.assertAlmostEqual(self.y[w, "lower"], -.594431, places=6)
            self.assertAlmostEqual(self.y[w, "upper"], .310889, places=6)
        bad = json.loads((HERE / "boundary.json").read_text())
        row = bad["widths"][0]["pairs"][0]
        row["target"] = row["source"]
        with self.assertRaisesRegex(ValueError, "both signs"):
            signed_pairs(bad)

    def test_rotation_caveat(self):
        onset = self.reference["summary"]["onset"]
        self.assertFalse(onset["23_upper"]["individual"])
        self.assertTrue(onset["23_upper"]["subspace"])
        self.assertTrue(onset["24_upper"]["individual"])

    def test_model_symmetry_scale(self):
        table = read_table("symmetry.tsv")
        self.assertEqual(len(table), 144)
        for key, mirror, tr in (("training", .011036, .00549), ("shifted", .352694, .01366)):
            rows = [r for r in table if r["mesh"] == key]
            self.assertEqual(len({(r["kx"], r["q"]) for r in rows}), 72)
            self.assertAlmostEqual(max(float(r["mirror_levels_meV"]) for r in rows), mirror, places=6)
            self.assertAlmostEqual(max(float(r["TR_levels_meV"]) for r in rows), tr, places=5)


if __name__ == "__main__":
    unittest.main()
