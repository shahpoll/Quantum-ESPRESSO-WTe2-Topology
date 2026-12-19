"""Check the eight input cases offline. Optional data and UPF checks need external files."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

from decks import CASES, FINAL, ROOT, TAGS, bands, geometry, key, points, restart, rows
from search import initial


def require(ok, label):
    if not ok:
        raise ValueError(label)


def manifest(name):
    entries = [line.split() for line in (ROOT / name).read_text().splitlines()]
    counts = {"SHA256SUMS": 31, "restart.sha256": 4, "pseudo.sha256": 2, "data.sha256": 5}
    require(len(entries) == len({f for _, f in entries}) == counts[name], name + " inventory")
    return entries


def check_hashes(name, directory):
    for digest, filename in manifest(name):
        require(sha256((directory / filename).read_bytes()).hexdigest() == digest,
                f"SHA-256 mismatch for {filename}")


def check_case(tag, case):
    text = (ROOT / case["input"]).read_text()
    settings = dict(re.findall(r"^\s*(\w+) = (\S+)$", text, re.M))
    cutoff = int(case["ecutwfc_Ry"])
    expected = dict(calculation="'scf'" if tag == "s0" else "'relax'", prefix=f"'wte2_{tag}'",
                    nbnd="148", lspinorb=".true.", noncolin=".true.", smearing="'mv'",
                    degauss="0.01", ecutwfc=str(cutoff), ecutrho=str(4*cutoff))
    if tag != "s0":
        expected.update(conv_thr="1.0d-11", forc_conv_thr="1.0d-4", ion_dynamics="'bfgs'")
    require(expected.items() <= settings.items(), f"{tag} settings")
    require(text.split("K_POINTS automatic\n")[1].split() ==
            case["density_mesh"].split("x") + ["1", "0", "0", "0"], f"{tag} mesh")
    atoms = geometry(tag)
    parent = geometry(case["geometry_parent"]) if tag != "s0" else atoms
    length = 6.583938420 * (1 + float(case["strain_percent"])/100)
    expected_cell = (length, 11.890948714, 37.794522493)
    cell = text.split("CELL_PARAMETERS (bohr)\n")[1].splitlines()[:3]
    start = text.split("ATOMIC_POSITIONS (bohr)\n")[1].split("K_POINTS")[0].splitlines()
    require(len(start) == len(parent) == len(atoms) == 6, f"{tag} atom count")
    for i, line in enumerate(cell):
        require(len(line.split()) == 3 and all(abs(float(v)-(expected_cell[i] if j == i else 0)) < 1e-11
                                               for j, v in enumerate(line.split())), f"{tag} cell")
    for row, source, site, name in zip(atoms, parent, start, ["W"]*2 + ["Te"]*4):
        symbol, *xyz = site.split()
        require(row["atom"] == source["atom"] == symbol == name, f"{tag} species")
        require(all(abs(float(row[axis + "_bohr"]) - size) < 1e-11
                    for axis, size in zip("abc", expected_cell)), f"{tag} final cell")
        ref = [float(source[k + "_bohr"]) for k in "xyz"]
        ref[0] *= length / float(source["a_bohr"])
        require(len(xyz) == 3 and all(abs(float(v)-x) < 1e-10 for v, x in zip(xyz, ref)),
                f"{tag} starting positions")
    if tag == "p0175":
        saved = json.loads((ROOT / "p0175.json").read_text())
        require(saved["density_sha256"] == case["density_sha256"] and
                saved["max_force"] == float(case["max_force_component_Ry_bohr"]) and
                saved["cell_bohr"] == [list(map(float, line.split())) for line in cell] and
                saved["positions_bohr"] == [[r["atom"], [float(r[k + "_bohr"]) for k in "xyz"]]
                                             for r in atoms], "Final +1.75% record")
    uniform = {(128*i, 256*j) for i in range(13) for j in range(7)}
    shifted = {(16+32*i, 32+64*j) for i in range(48) for j in range(24)}
    if tag == "s0":
        pilot = uniform.copy()
        for file in ("local-patches.in", "minima-zoom.in"):
            deck = (ROOT / "pilot" / file).read_text()
            n, *lines = deck.split("K_POINTS crystal\n")[1].splitlines()
            require(int(n) == len(lines), file + " point count")
            pilot.update(tuple(round(3072*float(v)) for v in line.split()[:2]) for line in lines)
        require(pilot == set(points("s0")), "Pilot search union")
    for suffix, field in [("", "original_points"), ("-matched", "matched_points")]:
        if not int(case[field]):
            continue
        label = tag + suffix
        sample = points(label)
        require(len(sample) == len(set(sample)) == int(case[field]) and uniform <= set(sample)
                and all(0 <= x <= 1536 and 0 <= y <= 1536 for x, y in sample), label)
        if suffix:
            require(shifted | set(points(tag)) <= set(sample), label + " coverage")
        rendered = []
        for batch in range(1, (len(sample)+15)//16 + 1):
            deck = bands(label, batch)
            require(f"ecutwfc = {cutoff}\n" in deck and f"ecutrho = {4*cutoff}\n" in deck
                    and f"prefix = 'wte2_{tag}'" in deck, label + " band settings")
            n, *lines = deck.split("K_POINTS crystal\n")[1].splitlines()
            require(1 <= len(lines) == int(n) <= 16, label + " batch")
            rendered.extend(tuple(round(3072*float(v)) for v in line.split()[:2]) for line in lines)
        require(rendered == sample, label + " rendered points")


def check_tables(directory):
    check_hashes("data.sha256", directory)
    require(FINAL[:-6] == rows(directory / "geometries.tsv"), "Seven published geometries")
    tables = defaultdict(dict)
    for file in ("eigenvalues.tsv", "matched-band-edges.tsv"):
        for r in rows(directory / file):
            label = r["strain_tag"] + "-matched" if "strain_tag" in r else TAGS[key(r)]
            k = tuple(round(3072*float(r[v])) for v in ("kx_frac", "ky_frac"))
            require(k not in tables[label], label + " duplicate")
            tables[label][k] = float(r["band124_eV"]), float(r["band125_eV"])
    for label, data in tables.items():
        require(data.keys() == set(points(label)), label + " coordinate mismatch")
    for tag in CASES:
        source = tables["p0175-matched" if tag == "p0175" else tag]
        require(initial(source) == set(points(tag)), tag + " search replay")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, help="benchmark data directory")
    parser.add_argument("--pseudo", type=Path, help="directory with both external UPFs")
    args = parser.parse_args()
    check_hashes("SHA256SUMS", ROOT)
    require(len(CASES) == 8 and len(FINAL) == 48, "Case inventory")
    for tag, case in CASES.items():
        check_case(tag, case)
    for digest, filename in manifest("restart.sha256"):
        deck = restart(filename.removesuffix("-resume.in"))
        require(sha256(deck.encode()).hexdigest() == digest, filename)
    print("PASS  8 cases, 48 final positions, 4 restart hashes, 10 band point sets")
    if args.data:
        check_tables(args.data)
        print("PASS  5 table hashes, 7 geometry matches, 9 exported point sets, 8 initial searches")
    if args.pseudo:
        check_hashes("pseudo.sha256", args.pseudo)
        print("PASS  Both supplied UPF hashes")
    else:
        print("SKIP  External UPFs were not supplied")


if __name__ == "__main__":
    main()
