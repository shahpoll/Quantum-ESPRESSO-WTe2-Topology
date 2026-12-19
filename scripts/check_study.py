"""Run the offline checks and rebuild the strain study and ICAP figures."""
from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SUITES = ("tests", "benchmark", "benchmark/relaxed", "benchmark/mesh_width",
          "benchmark/long_edge", "benchmark/long_edge/diagnostics",
          "benchmark/topology", "benchmark/spin", "benchmark/connectivity")


def run(*args, out=None):
    print("Checking", *args, flush=True)
    subprocess.run([sys.executable, "-B", *args], cwd=ROOT, check=True, stdout=out)


def main():
    output = ROOT / "build" / "benchmark"
    output.mkdir(exist_ok=True, parents=True)
    os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "build" / "matplotlib"))
    for suite in SUITES:
        run("-m", "unittest", "discover", "-s", suite)
    run("benchmark/inputs/verify.py", "--data", "benchmark/data")
    with (output / "mesh-width.json").open("w", encoding="utf-8") as stream:
        run("benchmark/mesh_width/replay.py", "--source", "benchmark/data/matched-band-edges.tsv",
            out=stream)
    run("benchmark/reproduce.py", "--output", "build/benchmark")
    reference = ROOT / "benchmark" / "results" / "summary.md"
    if (output / "summary.md").read_text() != reference.read_text():
        raise ValueError("Recomputed strain summary differs from the released table")
    with TemporaryDirectory(dir=output) as temp:
        png = Path(temp) / "localized-p010.png"
        run("benchmark/long_edge/plot_ribbon.py", "--snapshot", "--output", str(png))
        png.replace(output / png.name)
    for name, png in (("topology", "wilson"), ("spin", "spin-texture"),
                      ("connectivity", "connectivity")):
        run(f"benchmark/{name}/replay.py", "--output", f"build/benchmark/{png}.png")
    run("scripts/spin_velocity.py", "--output", "build/benchmark/spin-velocity.png")
    run("scripts/reproduce.py")
    print("Offline checks passed. Study and archive figures are in build/benchmark and build/figures.")


if __name__ == "__main__":
    main()
