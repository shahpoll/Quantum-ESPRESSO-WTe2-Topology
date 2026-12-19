"""Regression tests for the archived table and the checked analysis workflow."""
import csv
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import analyze
import replay


def fixture():
    """A synthetic state in a real DFT slice, independent of the original fit."""
    row = analyze.checked_rows(replay.MAP, analyze.MAP_HASH)[10]
    v, c = float(row["valence_eV"]), float(row["conduction_eV"])
    energy = (v+c)/2
    state = dict(ky=float(row["ky_frac"]), edge="right", width=64, weight=.65,
                 middle=.01, localized=True, isolated=True, energy_eV=energy,
                 width_shift_meV=.02, weight_at_40=.63, model_v_eV=v, model_c_eV=c,
                 dft_v_eV=v, dft_c_eV=c, transverse_change_meV=.03,
                 clearance_meV=1000 * min(energy - v, c - energy))
    return dict(widths=[24, 40, 64], stations=15, termination_short_fraction=-.25,
                energy_window_eV=[analyze.EF-.30, analyze.EF+.30],
                converged_isolated_states=[state])


class ReplayTests(unittest.TestCase):
    def test_checked_pipeline_rejects_stale_table_and_hamiltonian(self):
        # Exercise actual files and receipts without invoking the physical solver.
        def fake_validate(*args):
            analyze.save("validation.json", dict(passed=True, checks=dict.fromkeys("abcdef", True),
                                                 reference_fermi_eV=analyze.EF))
            Path("validation-points.tsv").write_text("synthetic\n")

        def fake_ribbon(*args):
            analyze.save("ribbon.json", dict(fixture(), state_records=1))
            Path("ribbon-states.tsv").write_text("synthetic\n")

        cwd = Path.cwd()
        with TemporaryDirectory() as tmp, \
                patch.object(analyze, "read_hoppings", return_value={(0, 0): analyze.np.eye(44)}), \
                patch.object(analyze, "validate", side_effect=fake_validate), \
                patch.object(analyze, "ribbons", side_effect=fake_ribbon):
            try:
                os.chdir(tmp)
                win = replay.MODEL[0]
                Path(win).write_bytes((replay.HERE / win).read_bytes())
                for name in replay.MODEL[1:]:
                    Path(name).write_text("synthetic\n")
                replay.run("validate")
                replay.run("ribbon")
                self.assertEqual(replay.verified_table(), replay.table_bytes(fixture()))
                Path(replay.TABLE).write_text("stale\n")
                with self.assertRaisesRegex(ValueError, "stale"):
                    replay.verified_table()
                Path("p010_long_hr.dat").write_text("different model\n")
                with self.assertRaisesRegex(ValueError, "stale"):
                    replay.run("ribbon")
            finally:
                os.chdir(cwd)

    def test_fixed_snapshot(self):
        rows = list(csv.DictReader(io.StringIO(replay.checked_snapshot().decode()), delimiter="\t"))
        self.assertEqual(len(rows), 14)
        self.assertEqual(len({row["ky"] for row in rows}), 5)
        self.assertEqual(tuple(rows[0]), replay.FIELDS)

    def test_exact_export_and_mismatch(self):
        result = fixture()
        state = result["converged_isolated_states"][0]
        tsv = replay.table_bytes(result)
        self.assertEqual(tsv.decode().splitlines()[1].split("\t"),
                         [str(state[key]) for key in replay.FIELDS])
        with patch.object(replay, "checked_snapshot", return_value=tsv):
            replay.compare_snapshot(result)
            state["weight"] += 1e-12
            with self.assertRaisesRegex(ValueError, "differ"):
                replay.compare_snapshot(result)

    def test_invalid_candidates(self):
        for field, bad in [("energy_eV", float("nan")), ("localized", False), ("edge", "both"),
                           ("clearance_meV", 50), ("dft_v_eV", 0), ("width_shift_meV", 3)]:
            with self.subTest(field=field):
                result = fixture()
                result["converged_isolated_states"][0][field] = bad
                with self.assertRaises(ValueError):
                    replay.table_bytes(result)

    def test_changed_inputs_and_outputs_block_reuse(self):
        receipt = json.dumps({"inputs": {"hr": "old"}, "outputs": {"report": "old"}})
        with patch.object(Path, "read_text", return_value=receipt):
            for model, report in [("new", "old"), ("old", "new")]:
                with patch.object(replay, "input_hashes", return_value={"hr": model}), \
                        patch.object(replay, "digest", return_value=report):
                    with self.assertRaisesRegex(ValueError, "stale"):
                        replay.verify("receipt", ("report",))

    def test_failed_gate_blocks_use(self):
        report = dict(passed=True, checks=dict.fromkeys("abcdef", True),
                      reference_fermi_eV=analyze.EF)
        report["checks"]["c"] = False
        with patch.object(replay, "verify", return_value={}), \
                patch.object(Path, "read_text", return_value=json.dumps(report)):
            with self.assertRaisesRegex(ValueError, "bulk checks"):
                replay.validated_inputs()


if __name__ == "__main__":
    unittest.main()
