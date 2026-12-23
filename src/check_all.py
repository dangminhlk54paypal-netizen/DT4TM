"""check_all.py -- is the twin still healthy? Runs every quick check, prints one table.

    python src/check_all.py          # ~1 min
    python src/check_all.py --slow   # + the original TEAM 28 benchmark (~3 min more)

Green means: the physics conserves energy, Python and both web pages agree step for
step, and the pages match params.yaml. It does NOT mean the model matches the rig --
see "What is not proven yet" in README.md.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from paths import ROOT

# (what it proves, command, text the output must contain -- several scripts only print
# their result, so exit code 0 alone would prove nothing)
CHECKS = [
    ("parameters load", ["src/config.py"], r"\S"),
    ("heat solver, energy balance", ["src/thermal_solver.py"], r"error=0\.000%"),
    ("fast model, I^2 scaling", ["src/rom.py"], r"= 4\.00000"),
    ("time integrator", ["src/twin_core.py"], r"6/6 PASS"),
    ("live-sensor logic", ["src/digital_twin_live.py", "--self-check"], r"19/19 PASS"),
    ("sensor log pipeline (synthetic data)", ["src/data_io.py", "--mode", "calibrate"], r"UA=2\.31"),
    ("coil calibration reproduces", ["src/refit_hA.py", "--lower-bound"], r"T_inner = 79\.000[\s\S]*T_outer = 67\.000"),
    ("desktop 3D extension", ["extensions/digital_twin_pyvista.py", "--self-check"], r"PASS"),
    ("Python = web page = AR page", ["src/xval_twin.py"], r"(?m)^PASS$"),
]
SLOW = [("field solver + TEAM 28 benchmark", ["src/em_solver.py"], r"z ≈ 14\.5 mm")]


def run(check):
    label, cmd, expect = check
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace",
                       env={**os.environ, "MPLBACKEND": "Agg", "PYTHONIOENCODING": "utf-8"})
    ok = r.returncode == 0 and re.search(expect, r.stdout) is not None
    return label, ok, time.perf_counter() - t0, (r.stdout + r.stderr).strip()


def main() -> int:
    failed = 0
    with ThreadPoolExecutor(max_workers=3) as pool:   # independent processes
        for label, ok, sec, out in pool.map(run, CHECKS + (SLOW if "--slow" in sys.argv else [])):
            failed += not ok
            print(f"{'PASS' if ok else 'FAIL'}  {label:<40s} {sec:5.0f} s", flush=True)
            if not ok:
                print("      " + "\n      ".join(out.splitlines()[-8:]))
    print(f"\n{'ALL PASS' if not failed else f'{failed} FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
