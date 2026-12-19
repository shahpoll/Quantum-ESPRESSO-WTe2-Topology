"""Check the signed observables and their agreement with the long-edge survey."""
import csv
import unittest

from spin_checks import HERE, DEN, MARGIN, classify, evaluate, load, read_tables, verify_subspaces


class SpinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.reasons = load()
        cls.by_key = {(r["branch"], r["tick"], r["edge"], r["width"]): r for r in cls.rows}

    def test_complete_signed_results(self):
        self.assertEqual(len(self.rows), 208)
        self.assertEqual(len(self.by_key), 208)
        for branch, counts in [("lower", (33, 35)), ("upper", (14, 17))]:
            found = [not why for (label, tick), why in self.reasons.items() if label == branch]
            self.assertEqual((sum(found), len(found)), counts)
        self.assertEqual({k: v for k, v in self.reasons.items() if v}, {
            ("lower", 32768): ["localized"], ("lower", 33135): ["localized"],
            ("upper", 49152): ["partner"],
            ("upper", 55296): ["continuous", "partner", "spin"],
            ("upper", 56320): ["spin"],
        })
        for r in self.rows:
            self.assertEqual(r["dft_anchor"], r["tick"] in
                             {32768, 33135, 33137, 36864, 40960, 45056, 49152, 65536})
            if r["branch"] == "lower" or r["width"] == 64:
                self.assertTrue(all(evaluate(r).values()))
            self.assertGreater(r["clearance_meV"], MARGIN)

    def test_lower_pair_example(self):
        r = self.by_key["lower", 36864, "left", 64]
        self.assertEqual(r["k"], 3 / 32)
        for sign, spin, velocity in [("positive", [-.0208, .8739, .1777], -117550),
                                      ("negative", [.0207, -.8739, -.1778], 117555)]:
            self.assertEqual([round(x, 4) for x in r[sign]["spin"]], spin)
            self.assertEqual(round(r[sign]["velocity_m_s"]), velocity)

    def test_two_state_capture(self):
        _, _, spaces = read_tables()
        upper = [s for s in spaces if s["branch"] == "upper"]
        self.assertEqual(len(upper), 6)
        self.assertGreater(min(s["min_subspace_overlap2"] for s in upper), .99999998)
        spaces[0]["positive_splitting_meV"] += .01
        with self.assertRaisesRegex(ValueError, "pair splitting"):
            verify_subspaces(self.rows, spaces)

    def test_duplicate_or_missing_records(self):
        for data in (self.rows + self.rows[:1], self.rows[1:]):
            with self.assertRaises(ValueError):
                classify(data)

    def test_corrupt_vectors_and_antiparallel_velocity(self):
        r = self.rows[0]
        bad = dict(r, negative=dict(r["negative"], spin=r["positive"]["spin"]))
        with self.assertRaisesRegex(ValueError, "spin"):
            evaluate(bad)
        same = dict(r, negative=dict(r["negative"], velocity_m_s=r["positive"]["velocity_m_s"]))
        self.assertFalse(evaluate(same)["velocities"])
        self.assertFalse(evaluate(dict(r, back_overlap2=.95))["partner"])
        self.assertFalse(evaluate(dict(r, T2_error=.1))["partner"])

    def test_width_and_clearance_thresholds(self):
        r = self.rows[0]
        changed = dict(r, clearance_meV=MARGIN)
        for s in ("positive", "negative"):
            changed[s] = dict(r[s], energy_eV=r[s]["energy_eV"] + .003)
        self.assertEqual(classify([changed] + self.rows[1:])[r["branch"], r["tick"]],
                         ["isolated", "width"])

    def test_consistency_with_localization_scan(self):
        path = HERE.parent / "long_edge" / "diagnostics" / "localization.tsv"
        matches = 0
        with path.open() as stream:
            for item in csv.DictReader(stream, delimiter="\t"):
                key = ("lower", int(item["q_num"]), item["side"], int(item["width"]))
                if key in self.by_key:
                    matches += 1
                    state = self.by_key[key]["positive"]
                    for field in ("weight", "middle", "energy_eV"):
                        self.assertAlmostEqual(float(item[field]), state[field], places=12)
        self.assertEqual(matches, 28)

    def test_consistency_with_survey(self):
        path = HERE.parent / "long_edge" / "localized-p010.tsv"
        seen = set()
        with path.open() as stream:
            for item in csv.DictReader(stream, delimiter="\t"):
                tick = round(float(item["ky"]) * DEN)
                choices = [r for r in self.rows if r["width"] == 64 and r["edge"] == item["edge"]
                           and r["tick"] == tick and abs(float(item["energy_eV"]) -
                                                         r["positive"]["energy_eV"]) < 1e-11]
                self.assertEqual(len(choices), 1)
                selected = choices[0]
                seen.add((tick, item["edge"], selected["branch"]))
                for field in ("weight", "middle"):
                    self.assertAlmostEqual(float(item[field]), selected["positive"][field], places=12)
        self.assertEqual(len(seen), 14)
