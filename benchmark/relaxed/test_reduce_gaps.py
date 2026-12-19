"""Regression checks and negative controls for the four relaxed structures."""

import csv
import io
import math
import unittest
from unittest.mock import patch

import reduce_gaps as gaps


class RelaxedGaps(unittest.TestCase):
    def test_four_matched_results(self):
        reference = {
            ("18x9", 0.005): (11.046748, 128.690624),
            ("18x9", 0.010): (7.383884, 129.420753),
            ("24x12", 0.005): (11.336381, 128.569619),
            ("24x12", 0.010): (7.497205, 129.272860),
        }
        result = gaps.calculate()
        self.assertEqual([(r["mesh"], r["width"]) for r in result], list(reference))
        for row in result:
            indirect, direct = reference[row["mesh"], row["width"]]
            self.assertAlmostEqual(row["indirect_meV"], indirect, places=6)
            self.assertAlmostEqual(row["direct_meV"], direct, places=6)

    def test_extrema_on_shared_grid(self):
        tables = []
        for name in gaps.CASES.values():
            with (gaps.HERE / name).open(encoding="ascii") as stream:
                tables.append(gaps._read_edges(stream))
        sample = gaps._common_points(tables)
        step = gaps.TICKS // 3072
        for table, x in zip(tables, (460, 461, 460, 461)):
            self.assertEqual(max(sample, key=lambda k: table[k][0]), (0, 0))
            self.assertEqual(min(sample, key=lambda k: table[k][1]), (x * step, 0))
            k_direct = min(sample, key=lambda k: table[k][1] - table[k][0])
            self.assertEqual(k_direct, (405 * step, 0))
        del tables[-1][(0, 0)]
        with self.assertRaisesRegex(ValueError, "coverage"):
            gaps._common_points(tables)

    def test_direct_requires_same_momentum(self):
        table = {(0, 0): (0.08, 0.20), (1, 0): (-0.02, 0.04)}
        indirect, direct = gaps._gaps(table, table)
        self.assertAlmostEqual(indirect, -40)
        self.assertAlmostEqual(direct, 60)

    def test_geometries_and_residual_forces(self):
        structures = {key: [] for key in gaps.CASES}
        with (gaps.HERE / "geometries.tsv").open(encoding="ascii") as stream:
            for row in list(csv.reader(stream, delimiter="\t"))[1:]:
                mesh, width, atom, *values = row
                xyz_force = tuple(map(float, values))
                self.assertEqual(len(xyz_force), 6)
                self.assertTrue(all(map(math.isfinite, xyz_force)))
                self.assertLess(max(map(abs, xyz_force[3:])), 1e-4)
                structures[mesh, float(width)].append((atom, xyz_force[:3]))
        for sites in structures.values():
            self.assertEqual([atom for atom, _ in sites], ["W", "W"] + ["Te"] * 4)
        self.assertEqual(len({tuple(sites) for sites in structures.values()}), 4)

    def test_bad_energy_tables(self):
        header = "x_tick\ty_tick\tband124_eV\tband125_eV\n0\t0\t0.1\t0.2\n"
        for bad in ("0\t0\t1\t2", "1\t0\t2\t1", "1\t0\tnan\t2",
                    "1\t0\t1\tinf", "-1\t0\t1\t2"):
            with self.subTest(row=bad), self.assertRaises(ValueError):
                gaps._read_edges(io.StringIO(header + bad))

    def test_data_corruption(self):
        with patch.object(gaps.Path, "read_bytes", return_value=b"bad data"):
            with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
                gaps.calculate()


if __name__ == "__main__":
    unittest.main()
