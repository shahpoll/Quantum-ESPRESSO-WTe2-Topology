"""Checked entry point for the archived +1% analysis and its plotted table."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

import analyze


HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "data" / "matched-band-edges.tsv"
MAP = HERE / "projected-p010.tsv"
TABLE = "localized-p010.tsv"
TABLE_HASH = "eceafa245798ad042ab0d7a9d32d25508538aed9ac5dd45be20afb28f55238b4"
FIELDS = ("ky", "edge", "energy_eV", "weight", "middle", "clearance_meV",
          "width_shift_meV", "weight_at_40")
MODEL = tuple(analyze.SEED + suffix for suffix in
              (".win", ".wout", "_hr.dat", "_wsvec.dat", "_band.kpt", "_band.dat"))
VALIDATION = ("validation.json", "validation-points.tsv")
RIBBON = ("ribbon.json", "ribbon-states.tsv", TABLE)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked_snapshot():
    if digest(HERE / TABLE) != TABLE_HASH or digest(MAP) != analyze.MAP_HASH:
        raise ValueError("The bundled ribbon table or projection has changed")
    return (HERE / TABLE).read_bytes()


def input_hashes():
    files = [Path(f) for f in MODEL] + [HERE / "analyze.py", HERE / "replay.py", REFERENCE, MAP]
    hashes = {p.name: digest(p) for p in files}
    if (hashes[REFERENCE.name] != analyze.MATCHED_HASH or hashes[MAP.name] != analyze.MAP_HASH
            or hashes[MODEL[0]] != digest(HERE / MODEL[0])):
        raise ValueError("Expected the benchmark DFT references and refit input")
    return hashes


def record(path, inputs, outputs):
    if inputs != input_hashes():
        raise ValueError("The input files changed during analysis")
    analyze.save(path, {"inputs": inputs, "outputs": {f: digest(f) for f in outputs}})


def verify(path, outputs):
    receipt = json.loads(Path(path).read_text())
    if (receipt.get("inputs") != input_hashes() or
            receipt.get("outputs") != {f: digest(f) for f in outputs}):
        raise ValueError(f"Missing or stale evidence in {path}. Repeat the checked stage.")
    return receipt["inputs"]


def validated_inputs():
    inputs = verify("validation-receipt.json", VALIDATION)
    report = json.loads(Path("validation.json").read_text())
    if (report["passed"] is not True or len(report["checks"]) != 6
            or any(ok is not True for ok in report["checks"].values())
            or report["reference_fermi_eV"] != analyze.EF):
        raise ValueError("The six bulk checks did not pass for this reference")
    return inputs


def table_bytes(result):
    """Export all qualifying states in solver order, allowing a genuine empty result."""
    projections = {float(row["ky_frac"]): row for row in analyze.checked_rows(MAP, analyze.MAP_HASH)}
    if (result["widths"] != [24, 40, 64] or result["stations"] != len(projections)
            or result["termination_short_fraction"] != -0.25
            or result["energy_window_eV"] != [analyze.EF-.30, analyze.EF+.30]):
        raise ValueError("Wrong ribbon protocol")
    stream = io.StringIO()
    writer = csv.DictWriter(stream, FIELDS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    seen = set()
    for state in result["converged_isolated_states"]:
        values = {key: state[key] for key in FIELDS}
        if not all(math.isfinite(x) for k, x in values.items() if k != "edge"):
            raise ValueError("Non-finite ribbon state")
        ky, side, energy = state["ky"], state["edge"], state["energy_eV"]
        key = (ky, side, energy)
        if (state["width"] != 64 or state["localized"] is not True or state["isolated"] is not True
                or side not in ("left", "right") or ky not in projections or key in seen
                or abs(energy - analyze.EF) > .30 or not 0 <= state["middle"] <= .05
                or not .5 <= state["weight"] <= 1 or not .5 <= state["weight_at_40"] <= 1
                or abs(state["weight"] - state["weight_at_40"]) > .05
                or not 0 <= state["width_shift_meV"] <= 2 or state["clearance_meV"] <= 1):
            raise ValueError("Invalid qualifying ribbon state")
        seen.add(key)
        v, c = (float(projections[ky][name + "_eV"]) for name in ("valence", "conduction"))
        clearance = 1000 * min(energy - max(v, state["model_v_eV"]),
                               min(c, state["model_c_eV"]) - energy)
        if ((state["dft_v_eV"], state["dft_c_eV"]) != (v, c)
                or not all(math.isfinite(state[k]) for k in ("model_v_eV", "model_c_eV"))
                or max(abs(v - state["model_v_eV"]), abs(c - state["model_c_eV"])) > .01
                or not 0 <= state["transverse_change_meV"] <= 1
                or not math.isclose(clearance, state["clearance_meV"], rel_tol=0, abs_tol=1e-9)):
            raise ValueError("Ribbon energy or clearance disagrees with the projection")
        writer.writerow(values)
    return stream.getvalue().encode("utf-8")


def compare_snapshot(result):
    if table_bytes(result) != checked_snapshot():
        raise ValueError("The exported states differ from the bundled table")


def verified_table():
    validated_inputs()
    verify("ribbon-receipt.json", VALIDATION + RIBBON)
    data = table_bytes(json.loads(Path("ribbon.json").read_text()))
    if data != Path(TABLE).read_bytes():
        raise ValueError("The plotted table does not match the ribbon result")
    return data


def run(stage):
    if Path.cwd().resolve() == HERE:
        raise ValueError("Use a separate run directory to preserve the bundled table")
    # Invalidate earlier passes before reading any new model or running a solver.
    analyze.save("ribbon-receipt.json", {"status": "incomplete"})
    if stage == "validate":
        analyze.save("validation-receipt.json", {"status": "incomplete"})
        inputs = input_hashes()
    else:
        inputs = validated_inputs()
    hops = analyze.read_hoppings(Path(analyze.SEED + "_hr.dat"), Path(analyze.SEED + "_wsvec.dat"))
    if next(iter(hops.values())).shape != (analyze.N, analyze.N):
        raise ValueError("Expected 44 spinor functions")
    if stage == "validate":
        analyze.validate(hops, REFERENCE)
        record("validation-receipt.json", inputs, VALIDATION)
        validated_inputs()
    else:
        analyze.ribbons(hops, MAP)
        validated_inputs()
        result = json.loads(Path("ribbon.json").read_text())
        if result["state_records"] <= 0:
            raise ValueError("No eigenstate records. Inspect the energy window.")
        Path(TABLE).write_bytes(table_bytes(result))
        record("ribbon-receipt.json", inputs, VALIDATION + RIBBON)
        verified_table()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("validate", "ribbon", "check"))
    if (stage := parser.parse_args().stage) == "check":
        compare_snapshot(json.loads(Path("ribbon.json").read_text()))
        print("All exported rows match the bundled table byte for byte.")
    else:
        run(stage)
