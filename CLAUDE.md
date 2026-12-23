# CLAUDE.md: context for AI assistants

Current state only. Humans start at @README.md. Every number lives in `params.yaml`: read it there,
never copy it into a document.

## Layout
- `index.html`, `app/`: the product. `app/` is GENERATED and committed. Never edit it by hand.
- `src/`: all Python, flat (modules import each other by name). Paths come from `src/paths.py`.
- `params.yaml`: single source of truth, tagged measured / assumed / bound / display.
- `docs/`: PHYSICS, ARCHITECTURE, MEASUREMENTS, SENSOR, AR_GUIDE, HISTORY. Update these; do not add
  plans, handoffs or changelogs. Finished work gets one line in HISTORY.
- `extensions/`: optional, never imported from `src/`. `outputs/`: scratch, ignored. `local/`:
  secrets, ignored.

## Commands
```bash
python src/build_twin_html_fem.py     # ~50 s, writes app/digital_twin_fem.html
python src/build_ar_twin.py           # after the line above, always; writes both AR pages
python src/check_all.py               # must end in ALL PASS (--slow adds the TEAM 28 benchmark)
```
No Chromium for the page comparison: `playwright install chromium`, or set `DT4TM_BROWSER`.

## Invariants
- The time stepping exists in `twin_core.py` and between `TWIN_ENGINE_BEGIN/END` in
  `build_twin_html_fem.py`. Change both, rebuild both pages, run the check.
- **RMS against peak:** losses use `cfg.I`, force uses `cfg.I_peak`. Never multiply F_z by 2. When
  touching force code, grep every `compute_lift_force(`. This bug shipped twice.
- `lumped_thermal.power_basis` and both hA belong together: change one, run
  `refit_hA.py --lower-bound`.
- Heat source is q = ½σω²|A_φ|². Solve the field as a phasor once; no 50 Hz stepping.
- Any new physics term needs an energy balance check.
- Do NOT tune `mu_r`, turns or disc conductivity to make the gap fit (team decision). Measure.
- A wiring instruction for the sensor must say: in series, never across the coil.

## Open
The lab is not available for now. Prepared methods: `docs/MEASUREMENTS.md`.
1. No cooldown recorded. hA are only upper limits; heat capacities, air node and iron node are guesses.
2. Visible gap 14.7 mm in the model, 7 to 8 mm on the device. `src/lift_study.py`: iron hardly matters; disc
   alloy (unknown) and turns (no record, impedance suggests about 6 % fewer) can explain it. Not proven, so
   parameters stay.
3. TEAM 28 benchmark 14.5 mm instead of 11.3 mm. Two methods agree, so the solver is fine; whether 20 A is RMS
   or amplitude in the original is open. It is a different machine from the lab device.
4. Disc power uses the RMS-as-amplitude convention, coils do not; the page's "Heat in" mixes both.
   Needs a wattmeter.
5. Model: disc about as hot as the coils. Infrared: coils clearly hotter. Needs a trustworthy disc
   reading.
6. Discs with a hole are listed in `params.yaml` but the solvers cannot mesh them.
7. Import cycle `twin_model.py` <-> `build_twin_html_fem.py`: move `lumped_physics()` and
   `lev_params()` into their own module.

## Secrets
Real keys only in `local/`. No key is ever written into a page. A hook in `.claude/settings.json`
blocks commits containing a Google key pattern; extend its regex for other providers.

## Working here
- Never read a file in `app/` whole (over 1 MB); grep for the marker.
- Find the cause before fixing. Run the check before saying "done", and show its output.
