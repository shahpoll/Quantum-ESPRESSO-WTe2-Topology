"""Offline checks of the fixed-ion comparison, with optional baseline regressions."""
import json
import unittest
from unittest.mock import Mock

import replay as r

SOURCE = r.ROOT.parent / "data" / "matched-band-edges.tsv"
GEOMETRY = r.ROOT.parent / "inputs" / "p0175.json"


class ArithmeticTests(unittest.TestCase):
    def test_indirect_overlap_and_direct_separation(self):
        for offset in (0, 12.5):
            sample = {(0, 0): (offset + .10, offset + .30),
                      (12, 0): (offset - .04, offset + .02)}
            gap = r.measure(sample)
            self.assertAlmostEqual(gap["indirect_meV"], -80)
            self.assertAlmostEqual(gap["direct_meV"], 60)
            self.assertNotEqual(gap["vbm"], gap["cbm"])

    def test_missing_point(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            r.measure({(0, 0): (0, 1)}, {(0, 0), (0, 1)})

    def test_reject_corrupt_table(self):
        header = "x_tick\ty_tick\tband124_eV\tband125_eV\n"
        for lines in ("0\t0\t0\t1\n" * 2, "0\t0\t0\tinf", "0\t0\tnan\t1",
                      "0\t0\t1\t0", "-1\t0\t0\t1"):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                r.read_pairs(header + lines)
        path = Mock()
        path.read_bytes.return_value = b"unverified"
        with self.assertRaisesRegex(ValueError, "Changed file"):
            r.checked(path, "0" * 64)

    def test_zero_and_sign_flip(self):
        for x in (0, -1):
            self.assertFalse(r.contrasts(4, 3, 2, x)["all_positive"])
        self.assertEqual(r.contrasts(4, 3, 2, 1)["difference_of_differences"], 0)


class FixedIonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = r.replay()

    def test_samples_forces_and_extrema(self):
        expected = {
            "12x6-010": (1679, 5.4918393445, 129.8618212021, 405, .7946024),
            "18x9-010": (190, 5.0499689087, 130.0987385918, 405, 3.1537011),
            "12x6-005": (193, 5.1175597400, 130.2111532869, 404, 3.3371654),
            "18x9-005": (193, 4.5428901485, 130.3717749621, 404, 7.0458554),
        }
        self.assertEqual(len(r.initial_design()), 175)
        for tag, (total, indirect, direct, direct_tick, factor) in expected.items():
            row = self.report["cases"][tag]
            self.assertEqual(row["uniform"]["n"], 91)
            self.assertEqual(row["meets_original_force_threshold"], tag == "12x6-010")
            self.assertAlmostEqual(row["max_force_Ry_per_bohr"] / 1e-4, factor, places=6)
            for group, n in (("shared_design", 167), ("shared_refined", 177),
                             ("all_available", total)):
                with self.subTest(tag=tag, group=group):
                    result = row[group]
                    self.assertEqual(result["n"], n)
                    self.assertAlmostEqual(result["indirect_meV"], indirect, places=8)
                    self.assertAlmostEqual(result["direct_meV"], direct, places=8)
                    self.assertEqual(result["vbm"], [0, 0])
                    self.assertEqual(result["cbm"], [462/3072, 0])
                    self.assertEqual(result["direct_k"], [direct_tick/3072, 0])

    def test_contrasts(self):
        changes = self.report["changes_meV"]["shared_refined"]
        for name, expected in [
            ("indirect_meV", (-.4418704, -.5746696, -.3742796, -.5070788, -.1327992, .9489492)),
            ("direct_meV", (.2369174, .1606217, .3493321, .2730364, -.0762957, .5099538)),
        ]:
            self.assertTrue(changes[name]["all_positive"])
            fields = ("mesh_at_010", "mesh_at_005", "width_at_12x6", "width_at_18x9",
                      "difference_of_differences", "observed_range")
            for key, value in zip(fields, expected):
                self.assertAlmostEqual(changes[name][key], value, places=6)

    def test_near_tied_direct_minima(self):
        rows = self.report["cases"]
        self.assertAlmostEqual(rows["18x9-010"]["direct_404_minus_405_meV"], .0000464477, places=9)
        self.assertAlmostEqual(rows["12x6-005"]["direct_404_minus_405_meV"], -.0002626571, places=9)

    def test_shifted_grid_alone_excludes_gamma(self):
        grid = self.report["shifted_only_p0175"]
        self.assertEqual(grid["n"], 1152)
        self.assertTrue(all(y > 0 for x, y in r.SHIFTED))
        self.assertAlmostEqual(grid["indirect_meV"], 8.59604896)
        self.assertAlmostEqual(grid["direct_meV"], 135.55008380)
        uniform = self.report["cases"][r.BASE]["uniform"]
        self.assertAlmostEqual(uniform["indirect_meV"], 16.68842989)
        self.assertAlmostEqual(uniform["direct_meV"], 143.50803263)

    @unittest.skipUnless(SOURCE.is_file(), "Optional matched-band table unavailable")
    def test_original_matched_table(self):
        matched = r.replay(SOURCE)["p010"]
        for group, n, indirect, direct in (("uniform", 91, -41.46037642, 147.11719652),
                                           ("shifted_only", 1152, -44.08174238, 139.79264537),
                                           ("cumulative", 2175, -47.56823025, 135.10884240)):
            self.assertEqual(matched[group]["n"], n)
            self.assertAlmostEqual(matched[group]["indirect_meV"], indirect)
            self.assertAlmostEqual(matched[group]["direct_meV"], direct)

    @unittest.skipUnless(GEOMETRY.is_file(), "Optional original geometry unavailable")
    def test_original_relaxed_geometry(self):
        original = json.loads(GEOMETRY.read_text())
        supplement = json.loads((r.ROOT / "cases.json").read_text())
        case = supplement["cases"][r.BASE]
        self.assertEqual(original["density_sha256"], case["density_sha256"])
        self.assertAlmostEqual(original["max_force"], case["max_force_Ry_per_bohr"], places=9)
        self.assertEqual(original["positions_bohr"], supplement["atoms_bohr"])
        lengths = supplement["cell_bohr"]
        self.assertEqual(original["cell_bohr"],
                         [[v if i == j else 0 for j, v in enumerate(lengths)] for i in range(3)])


if __name__ == "__main__":
    unittest.main()
