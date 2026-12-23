"""browser.py -- start a headless Chromium-family browser for xval_twin.py and run.py.

Tries Playwright's own Chromium, then an installed Chrome or Edge. Any other
Chromium-based browser works through the DT4TM_BROWSER environment variable
(path of its executable)."""
from __future__ import annotations

import os


def launch(pw):
    exe = os.environ.get("DT4TM_BROWSER")
    attempts = [{"executable_path": exe}] if exe else [{}, {"channel": "chrome"}, {"channel": "msedge"}]
    for kw in attempts:
        try:
            return pw.chromium.launch(**kw)
        except Exception as e:
            err = e
    raise RuntimeError(
        "no browser for the headless check. Run `playwright install chromium`, or set "
        f"DT4TM_BROWSER to a Chromium-based browser. ({str(err).splitlines()[0]})")
