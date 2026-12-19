"""Regression tests for the historical discrepancies and the correction."""
import json
from pathlib import Path
import re
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from calc_rms import metrics, unique_path
from hamiltonian import apply_images, read_blocks, reference_path, spectrum
from reproduce import check_sources
from ribbon import legacy_example


class ArchiveTests(unittest.TestCase):
    def test_input_integrity(self):
        check_sources()

    def test_rms_uses_actual_differences(self):
        self.assertAlmostEqual(metrics([0.003, -0.004])["rms_meV"], np.sqrt(12.5))
        self.assertEqual(metrics([0, 0])["rms_meV"], 0)
        for values in ([], [np.nan]):
            with self.assertRaises(ValueError):
                metrics(values)

    def test_replay_all_ranks_and_images(self):
        blocks = read_blocks()
        points, saved = reference_path()
        corrected = spectrum(apply_images(blocks), points)
        self.assertEqual(saved.size, 14300)
        self.assertLess(metrics(corrected - saved)["max_abs_meV"], 0.013)
        weights_only = {r[:2]: h / weight for r, (h, weight) in blocks.items()}
        self.assertGreater(metrics(spectrum(weights_only, points) - saved)["max_abs_meV"], 175)

    def test_off_mesh_selection(self):
        path, unique = unique_path()
        self.assertEqual(unique.sum(), 80)
        self.assertEqual(np.unique(path[unique, :2], axis=0).shape[0], 80)
        mesh = np.loadtxt(ROOT / "data/qe-mesh.tsv", skiprows=1)
        overlap = np.any(np.all(np.isclose(path[:, None, :2], mesh[None, :, :2]), axis=2), axis=1)
        self.assertEqual(np.sum(unique & ~overlap), 75)
        table = np.loadtxt(ROOT / "results/path.tsv", skiprows=1)
        np.testing.assert_array_equal(table[:, 3], overlap)
        np.testing.assert_array_equal(table[:, 4], unique)
        diff = table[unique & ~overlap, 7:9] - path[unique & ~overlap, 2:]
        self.assertAlmostEqual(metrics(diff)["rms_meV"], 29.807285, places=5)

    def test_zero_crossing_can_select_a_spread_state(self):
        row = legacy_example()
        self.assertTrue(row["passes_old_rule"])
        self.assertGreater(row["stations"][1]["participation_cells"], 27)

    def test_status_and_units(self):
        report = json.loads((ROOT / "results/metrics.json").read_text())
        self.assertTrue(report["qe"]["scf_unconverged"])
        self.assertTrue(report["wannier"]["disentanglement_warning"])
        self.assertAlmostEqual(report["wannier"]["total_A2"] / 44, report["wannier"]["mean_A2"])
        self.assertGreater(report["opposite_k_path"]["max_abs_meV"], 66)
        np.testing.assert_allclose(np.loadtxt(ROOT / "data/wte2-kubo_S_xy.dat")[0, :2],
                                   [0, -223.26787])

    def test_document_targets(self):
        docs = [ROOT / "README.md"]
        for folder in ("docs", "inputs", "benchmark"):
            docs.extend((ROOT / folder).rglob("*.md"))
        for doc in docs:
            for target in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                if target.startswith(("https://", "http://")):
                    continue
                name, _, anchor = target.partition("#")
                path = (doc.parent / name).resolve() if name else doc
                self.assertTrue(path.is_relative_to(ROOT), (doc, target))
                if name.endswith("/"):
                    self.assertTrue(path.is_dir() and any(path.iterdir()), (doc, target))
                    continue
                self.assertTrue(path.is_file(), (doc, target))
                if anchor:
                    headings = re.findall(r"^#+ (.+)$", path.read_text(), re.MULTILINE)
                    ids = [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings]
                    self.assertIn(anchor, ids, (doc, target))


if __name__ == "__main__":
    unittest.main()
