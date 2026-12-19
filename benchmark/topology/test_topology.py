"""Checks on the saved +1% topology observables and the circular phase arithmetic."""

import unittest
from unittest.mock import patch

import replay


class TopologyTest(unittest.TestCase):
    def test_bulk_gaps_and_parities(self):
        result = replay.calculate()
        self.assertEqual(result["parity"]["odd_pairs"], [30, 31, 31, 31])
        self.assertEqual(result["parity"]["products"],
                         {"full": -1, "deep": 1, "active": -1})
        self.assertEqual(result["parity"]["nu"], 1)
        self.assertAlmostEqual(result["dft_direct_meV"], 135.108842, places=6)
        self.assertAlmostEqual(result["dft_indirect_meV"], -47.568230, places=6)

    def test_two_crossing_methods(self):
        x, y = replay.calculate()["wilson_144"]
        self.assertEqual([x["largest_gap_count"], y["largest_gap_count"]], [13, 1])
        self.assertEqual(x["fixed_counts"], [1, 1, 1, 1, 1])
        self.assertEqual(y["fixed_counts"], [1, 5, 1, 1, 1])
        self.assertEqual((x["nu"], y["nu"]), (1, 1))

    def test_phase_wrap(self):
        self.assertAlmostEqual(replay.midpoint([.4, .6]), 0)
        self.assertAlmostEqual(replay.pair_error([.01, .4, .41, .99]), .02)
        flow = {"transverse": [0, 1], "centres": [[.3, .99], [.01, .3]]}
        self.assertEqual(list(replay.intersections(replay.segments(flow), .5)), [])
        hits = list(replay.intersections(replay.segments(flow), 0))
        self.assertEqual(len(hits), 1)
        self.assertAlmostEqual(hits[0], .5)

    def test_odd_multiplicity_rejected(self):
        saved = replay.records()
        saved["parity.json"]["rows"][0]["full"]["odd_states"] = 61
        with self.assertRaisesRegex(ValueError, "odd-parity"):
            replay.calculate(saved)

    def test_trim_gap_mismatch(self):
        saved = replay.records()
        saved["parity.json"]["rows"][1]["direct_meV"] += .1
        with self.assertRaisesRegex(ValueError, "Direct gap"):
            replay.calculate(saved)

    def test_bad_phase_records(self):
        for key, value in (("centres", [0.1] * 27 + [float("nan")]),
                           ("largest_gap", .111), ("transverse", .05)):
            with self.subTest(key=key):
                saved = replay.records()
                saved["wilson-1.json"][key][20] = value
                with self.assertRaises(ValueError):
                    replay.calculate(saved)

    def test_invalid_grid(self):
        saved = replay.records()
        saved["wilson-checks.json"].pop()
        with self.assertRaisesRegex(ValueError, "Missing Wilson grid"):
            replay.calculate(saved)

    def test_wrong_parity_on_one_grid(self):
        saved = replay.records()
        saved["wilson-checks.json"][0]["z2"] = 0
        with self.assertRaisesRegex(ValueError, "Wilson diagnostics"):
            replay.calculate(saved)

    def test_bad_hash(self):
        with patch.object(replay.Path, "read_bytes", return_value=b"altered"):
            with self.assertRaisesRegex(ValueError, "checksum"):
                replay.records()


if __name__ == "__main__":
    unittest.main()
