"""Regression checks for the gap definitions and released numbers."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from geometry import SIZE, structure, reference, tile, oblique_basis
import json

from reproduce import BASE, CUTOFF, DENSE, HERE, METHODS, Sample, central_slopes, matched_search, measure, read_samples, summary
from projection import boundary, read_map


class StrainBenchmarkTests(unittest.TestCase):
    def test_reference_structure(self):
        atoms, positions, lengths = structure(HERE / "inputs" / "final.tsv")
        self.assertEqual(atoms.count("W"), 2)
        self.assertEqual(atoms.count("Te"), 4)
        for length, expected in zip(lengths, (3.484070, 6.292419, 20.0)):
            self.assertAlmostEqual(length * .529177210903, expected, places=5)
        self.assertTrue(((positions >= 0) & (positions < lengths)).all())

    def test_cell_in_lattice_figure(self):
        motif = reference(HERE / "inputs" / "final.tsv")
        names, xyz, cell = motif
        self.assertTrue(np.all(np.abs(xyz[:, :2]) < cell[:2]/2))
        self.assertAlmostEqual(np.ptp(xyz[names == "Te", 2]), 4.212753, places=5)
        self.assertAlmostEqual(np.ptp(xyz[names == "W", 2]), .204920, places=5)
        species, sites, links = tile(motif, 5, 3)
        inside = np.all(np.abs(sites[:, :2]) < cell[:2]/2, axis=1)
        self.assertEqual(sorted(species[inside]), ["Te"]*4 + ["W"]*2)
        for i in np.flatnonzero(inside & (species == "W")):
            near = links[links[:, 0] == i, 1]
            self.assertEqual(len(near), 6)
            self.assertTrue(all(species[near] == "Te"))
            distances = np.linalg.norm(sites[near] - sites[i], axis=1)
            self.assertTrue(np.all((distances > 2.726) & (distances < 2.839)))
            self.assertFalse(np.all(inside[near]))
            self.assertGreater(sorted(np.linalg.norm(sites[species == "Te"] - sites[i],
                                                      axis=1))[6], 4.05)

    def test_oblique_view_is_orthographic(self):
        rotation = oblique_basis(10, 34)
        np.testing.assert_allclose(rotation @ rotation.T, np.eye(3), atol=1e-12)
        self.assertAlmostEqual(np.linalg.det(rotation), 1.)
        sample = tile(reference(HERE / "inputs" / "final.tsv"), 5, 2)
        symbols, xyz, _ = sample
        positions = xyz @ rotation.T
        radii = np.array([SIZE[name] for name in symbols])
        self.assertTrue(np.all(abs(positions[:, :2]) + radii[:, None] < [18.65/2, 10.55/2]))
        # No pair of atomic silhouettes obscures another in the oblique panel.
        dist = np.linalg.norm(positions[:, None, :2] - positions[None, :, :2], axis=2)
        np.fill_diagonal(dist, np.inf)
        self.assertTrue(np.all(dist > radii[:, None] + radii[None, :]))

    def test_projection_rejects_nonfinite_records(self):
        rows = (HERE / "data" / "projected-extrema.tsv").read_text().splitlines()
        first = rows[1].split("\t")
        first[2] = first[7] = "inf"
        rows[1] = "\t".join(first)
        with TemporaryDirectory() as scratch:
            path = Path(scratch) / "extrema.tsv"
            path.write_text("\n".join(rows))
            with self.assertRaisesRegex(ValueError, "Inconsistent"):
                read_map(path)

    def test_matched_band_searches(self):
        searches = matched_search(HERE / "data" / "matched-band-edges.tsv")
        for tag, expected in [("p010", (-47.56823025, 135.10884240, 474, 404)),
                              ("p0175", (5.49183934, 129.86182120, 462, 405))]:
            indirect, direct, cbm_tick, direct_tick = expected
            g = searches[tag]
            self.assertAlmostEqual(g.indirect, indirect, places=7)
            self.assertAlmostEqual(g.direct, direct, places=7)
            self.assertEqual((g.vbm, g.cbm, g.closest),
                             ((0, 0, 0), (cbm_tick / 3072, 0, 0), (direct_tick / 3072, 0, 0)))

    def test_long_edge_boundaries_and_tensile_search(self):
        curves = read_map(HERE / "data" / "projected-extrema.tsv")
        intervals = {-0.5: (288, 296), 0.0: (240, 248), 0.5: (192, 200), 1.0: (136, 144)}
        for strain, slices in curves.items():
            self.assertEqual(tuple(round(s.ky * 3072) for s in boundary(slices)), intervals[strain])
        history = json.loads((HERE / "data" / "tensile-search.json").read_text())["history"]
        self.assertEqual(len(history), 7)
        for stage in history:
            self.assertAlmostEqual(stage["indirect_meV"], 5.491839, places=6)
            self.assertAlmostEqual(stage["direct_meV"], 129.861821, places=6)
            self.assertEqual([stage[k] for k in ("vbm", "cbm", "direct_k")],
                             [[0, 0], [462, 0], [405, 0]])

    def test_direct_difference_uses_one_momentum(self):
        points = [Sample((0, 0, 0), 0.10, 0.30, True),
                  Sample((0.2, 0, 0), -0.04, 0.02, True)]
        result = measure(points)
        self.assertAlmostEqual(result.indirect, -80)
        self.assertAlmostEqual(result.direct, 60)
        self.assertNotEqual(result.vbm, result.cbm)

    def test_released_slopes_and_cutoff_delta(self):
        cases = read_samples(HERE / "data" / "eigenvalues.tsv")
        gaps = {}
        for (settings, strain), samples in cases.items():
            gaps[settings, strain, "refined"] = measure(list(samples.values()))
            gaps[settings, strain, "uniform"] = measure([p for p in samples.values() if p.uniform])
        self.assertEqual(sum(map(len, cases.values())), 2391)
        slopes = [central_slopes(gaps, setting, stage) for _, setting, stage in METHODS]
        for pair, expected in zip(slopes, [(83.98521, -1.71637), (80.81486, -6.25699), (81.81528, -6.59587)]):
            for actual, reference in zip(pair, expected):
                self.assertAlmostEqual(actual, reference, places=5)
        self.assertAlmostEqual(gaps[BASE, 1.0, "refined"].indirect, -47.56823, places=5)
        self.assertEqual(gaps[CUTOFF, -0.5, "refined"].cbm, gaps[DENSE, -0.5, "refined"].cbm)
        self.assertIn("-0.02769 meV indirect and +0.00139 meV minimum direct", summary(gaps, slopes))


if __name__ == "__main__":
    unittest.main()
