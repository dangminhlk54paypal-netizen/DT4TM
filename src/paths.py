"""paths.py -- the one place that knows where things live in this repo (stdlib only)."""
from __future__ import annotations

import hashlib
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
PARAMS_YAML = ROOT / "params.yaml"
APP = ROOT / "app"            # the finished, clickable product (tracked in git)
OUTPUTS = ROOT / "outputs"    # scratch: plots, logs, experimental builds (gitignored)
DATA = ROOT / "data"          # input data
ASSETS = ROOT / "assets"      # 3D bodies and the AprilTag detector

# Everything that changes the numbers baked into the pages, or the pages themselves.
BAKE_SOURCES = [PARAMS_YAML] + [SRC / n for n in (
    "config.py", "em_solver.py", "thermal_solver.py", "rom.py",
    "twin_core.py", "twin_model.py", "build_twin_html_fem.py")]


def source_hash() -> str:
    """Fingerprint of BAKE_SOURCES, stamped into the built page. Content-based on
    purpose: after a fresh `git clone` file times say nothing about freshness."""
    h = hashlib.sha256()
    for p in BAKE_SOURCES:
        h.update(p.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]
