"""run.py -- open the desktop twin; re-bake it first if the physics changed.

Double-click RUN.command (macOS) or run `python src/run.py`. It:
  1. compares the fingerprint stamped into app/digital_twin_fem.html with params.yaml
     and the physics modules, and re-bakes the page (~50 s) only if they differ and
     numpy/scipy are installed. Otherwise it opens the page that ships with the repo.
  2. opens the page in the default browser.

Flags:
  --rebuild   always re-bake
  --no-build  never re-bake
  --timing    also measure the page load in a headless browser
  --sensor    drive the twin with the CURRENT MEASURED by the Arduino: opens Chrome
              (Web Serial; Safari has none) in Sensor mode. First time: one click on
              "Connect Arduino". Keep the Variac at 0 for the first ~10 s -- the
              zero-current offset is measured then.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

from paths import APP, OUTPUTS, ROOT, SRC, source_hash

HTML = APP / "digital_twin_fem.html"
BUILDER = SRC / "build_twin_html_fem.py"


def _python() -> str:
    """The .venv interpreter if present, else whatever is running this file."""
    venv = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    return str(venv) if venv.exists() else sys.executable


def _can_build() -> bool:
    return subprocess.call([_python(), "-c", "import numpy, scipy, yaml, matplotlib"],
                           stderr=subprocess.DEVNULL) == 0


def _print_last_build(html: Path) -> None:
    """Offline timing of the build that produced `html` (written by the builder)."""
    f = OUTPUTS / "build_timing.json"
    try:
        t = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print("[TIME] offline computation: no timing recorded yet (use --rebuild)")
        return
    if t.get("html") != html.name:
        print("[TIME] offline computation: last timing is for another HTML (use --rebuild)")
        return
    top = max(t["stages"], key=lambda st: st[1])
    print(f"[TIME] offline computation (last build {t['built_at']}): {t['total_s']:.1f} s "
          f"-- largest stage: {top[0]} {top[1]:.1f} s")


# (label, start mark, end mark) -- marks are ms since navigation start, set by
# the page's JS (window.__twinTiming) plus the browser's own domInteractive.
LOAD_STAGES = [
    ("read + parse HTML (baked data incl.)", None, "dom"),
    ("download + import three.js (CDN)", "dom", "three_loaded"),
    ("decode baked FEM data", "three_loaded", "data_decoded"),
    ("build 3D scene + UI", "data_decoded", "scene_built"),
    ("first simulation step + render", "scene_built", "first_step"),
]


def _measure_load(html: Path) -> int:
    """Runs under the .venv interpreter (Playwright lives there): open the page
    headless with a fresh cache, wait for the first simulation step, print stages."""
    try:
        from playwright.sync_api import sync_playwright
        from browser import launch
    except ImportError:
        print("[TIME] page load: skipped (playwright not installed in this Python)")
        return 0
    try:
        with sync_playwright() as p:
            browser = launch(p)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(html.as_uri())
            page.wait_for_function("window.__twinTiming && window.__twinTiming.first_step",
                                   timeout=60_000)
            t = page.evaluate("({...window.__twinTiming, dom: "
                              "performance.getEntriesByType('navigation')[0].domInteractive})")
            browser.close()
    except Exception as e:   # offline CDN, missing browser binary, ...
        print(f"[TIME] page load: measurement failed ({type(e).__name__}: {str(e).splitlines()[0]})")
        return 0
    print("[TIME] page load until ready to compute (headless Chromium, fresh cache):")
    for label, a, b in LOAD_STAGES:
        ms = t[b] - (t[a] if a else 0.0)
        print(f"[TIME]   {label:44s} {ms / 1000:7.2f} s")
    print(f"[TIME]   {'TOTAL (navigation -> first step)':44s} {t['first_step'] / 1000:7.2f} s")
    return 0


def _serial_ports_busy() -> list[str]:
    """Arduino-looking serial ports another program holds (e.g. the Arduino IDE's
    Serial Monitor, or digital_twin_live.py) -- the browser could not open them."""
    import glob
    busy = []
    for port in glob.glob("/dev/cu.usbmodem*") + glob.glob("/dev/cu.usbserial*"):
        try:
            out = subprocess.run(["lsof", "-t", port], capture_output=True, text=True).stdout
        except OSError:
            return []
        if out.strip():
            busy.append(port)
    return busy


def _open_in_chrome(url: str) -> bool:
    """Web Serial exists only in Chromium browsers -> prefer Google Chrome."""
    if sys.platform == "darwin":
        return subprocess.call(["open", "-a", "Google Chrome", url]) == 0
    try:
        webbrowser.get("chrome").open(url)
        return True
    except webbrowser.Error:
        return False


def _stale(html: Path) -> bool:
    m = html.exists() and f'content="{source_hash()}"' in html.read_text(encoding="utf-8")[:4000]
    return not m


def main() -> int:
    sys.stdout.reconfigure(line_buffering=True)   # keep [RUN]/[TIME] lines in order with the build's
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--no-build", action="store_true")
    ap.add_argument("--timing", action="store_true")
    ap.add_argument("--sensor", action="store_true")
    ap.add_argument("--measure-load", metavar="HTML", help=argparse.SUPPRESS)  # internal
    args = ap.parse_args()
    if args.measure_load:
        return _measure_load(Path(args.measure_load).resolve())

    html = HTML
    want_build = args.rebuild or (not args.no_build and _stale(html))
    if want_build and not _can_build():
        print("[RUN] params.yaml or the physics code changed, but numpy/scipy are not installed "
              "(pip install -r requirements.txt) -- opening the page as shipped.")
        want_build = False
    if want_build:
        print(f"[RUN] building {html.name} (FEM -> ROM -> HTML) ...")
        t0 = time.perf_counter()
        rc = subprocess.call([_python(), str(BUILDER)], cwd=ROOT)
        if rc != 0:
            print(f"[RUN] build FAILED (exit {rc}) -- see the messages above.")
            return rc
        print(f"[TIME] offline build wall time incl. Python start-up: "
              f"{time.perf_counter() - t0:.1f} s")
        print("[RUN] the AR pages copy this page: refresh them with python src/build_ar_twin.py")
    if not html.exists():
        print(f"[RUN] {html} is missing; run without --no-build.")
        return 1
    if args.timing:
        _print_last_build(html)
        subprocess.call([_python(), str(Path(__file__).resolve()), "--measure-load", str(html)],
                        cwd=ROOT)

    print(f"[RUN] opening {html}")
    print("[RUN] note: the 3D view loads three.js from the internet on first open.")
    if not args.sensor:
        webbrowser.open(html.as_uri())
        return 0

    import glob
    if not glob.glob("/dev/cu.usbmodem*") + glob.glob("/dev/cu.usbserial*") and sys.platform == "darwin":
        print("[RUN] sensor: no Arduino on USB yet -- plug it in (data cable); the page "
              "connects by itself when it appears")
    for port in _serial_ports_busy():
        print(f"[RUN] sensor: {port} is held by another program (Arduino IDE Serial "
              f"Monitor / digital_twin_live.py?) -- close it, the browser cannot share the port")
    print("[RUN] sensor mode: keep the Variac at 0 for the first ~10 s (zero-offset "
          "measurement), then turn it up")
    if not _open_in_chrome(html.as_uri() + "?sensor=1"):
        print("[RUN] Google Chrome not found -- open the page in Chrome or Edge and "
              "choose Sensor -> Connect Arduino")
        webbrowser.open(html.as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
