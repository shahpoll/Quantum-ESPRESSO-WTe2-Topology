"""Print one reconstructed QE input. Never run QE or write to a run directory."""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def key(row):
    return row["strain_percent"], row["density_mesh"], row["ecutwfc_Ry"]


CASES = {r["case"]: r for r in rows(ROOT / "cases.tsv")}
TAGS = {key(r): tag for tag, r in CASES.items()}
FINAL = rows(ROOT / "final.tsv")


def geometry(tag):
    return [r for r in FINAL if TAGS[key(r)] == tag]


def points(sample):
    lines = (ROOT / "points" / (sample + ".txt")).read_text().splitlines()
    return [tuple(map(int, line.split())) for line in lines]


def restart(tag):
    source = (ROOT / CASES[tag]["input"]).read_text()
    old, new = (180, 1800) if tag == "s0" else (900, 2400)
    return source.replace("'from_scratch'", "'restart'").replace(
        f"max_seconds = {old}\n", f"max_seconds = {new}\n")


def bands(sample, batch):
    tag = sample.removesuffix("-matched")
    pts = points(sample)
    count = (len(pts) + 15) // 16
    if not 1 <= batch <= count:
        raise ValueError(f"{sample} requires batch numbers 1 through {count}")
    part = pts[(batch - 1)*16:batch*16]
    header = (ROOT / "pilot/edge24.in").read_text().split("CELL_PARAMETERS")[0]
    header = (header.replace("'nscf'", "'bands'").replace("'medium'", "'nowf'")
              .replace("'wte2_s0'", f"'wte2_{tag}'")
              .replace("../../inputs/pseudo", "../../../inputs/pseudo"))
    cutoff = int(CASES[tag]["ecutwfc_Ry"])
    header = header.replace("ecutwfc = 90", f"ecutwfc = {cutoff}").replace(
        "ecutrho = 360", f"ecutrho = {4*cutoff}")
    atoms = geometry(tag)
    a, b, c = (atoms[0][k + "_bohr"] for k in "abc")
    coords = [" ".join(r[k] for k in ("atom", "x_bohr", "y_bohr", "z_bohr")) for r in atoms]
    klist = [f"{x/3072:.14f} {y/3072:.14f} 0.0 1.0" for x, y in part]
    return header + "\n".join(["CELL_PARAMETERS (bohr)", f"{a} 0 0", f"0 {b} 0",
                               f"0 0 {c}", "ATOMIC_POSITIONS (bohr)", *coords,
                               "K_POINTS crystal", str(len(part)), *klist, ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("restart").add_argument("tag", choices=CASES)
    band = commands.add_parser("bands")
    band.add_argument("sample", choices=[*CASES, "p010-matched", "p0175-matched"])
    band.add_argument("batch", type=int, help="1-based, up to 16 points each")
    args = parser.parse_args()
    try:
        print(restart(args.tag) if args.command == "restart" else bands(args.sample, args.batch), end="")
    except ValueError as exc:
        parser.error(str(exc))
