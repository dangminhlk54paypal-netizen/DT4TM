# How the pieces fit together

One sentence: Python solves the hard physics **once**, writes the result into a web page, and the
page only rescales it.

```text
params.yaml
   │
config.py ── em_solver.py ── thermal_solver.py ── rom.py          solve once, about a minute
             field, losses    disc temperature     fast model
                                                      │
                              build_twin_html_fem.py ─┘
                                        │
                          app/digital_twin_fem.html               runs anywhere, instantly
                                        │  build_ar_twin.py copies its data and its engine
                          app/ar_twin.html, ar_twin_en.html
```

## The rule that holds it together

The time stepping exists twice: in Python (`twin_core.py`) and in JavaScript (inside
`build_twin_html_fem.py`, between `TWIN_ENGINE_BEGIN` and `TWIN_ENGINE_END`). They must never
drift apart. `xval_twin.py` runs both on the same inputs and compares every step.

**Change one, change the other, rebuild both pages, run `check_all.py`.** The phone page has no
physics of its own; it receives the engine block word for word.

## The files in src/

| File | Job |
|---|---|
| `config.py`, `paths.py` | read `params.yaml`; know the folders |
| `em_solver.py`, `thermal_solver.py`, `rom.py` | the physics chain, see [PHYSICS.md](PHYSICS.md) |
| `twin_core.py` | the time stepping, used by every Python twin. Needs only numpy |
| `twin_model.py` | turns solver results into the coefficients of `twin_core.py` |
| `build_twin_html_fem.py` | builds the desktop page |
| `build_ar_twin.py`, `ar_i18n.py` | build the phone pages, German and English |
| `gen_ar_marker.py`, `build_apriltag_wasm.py` | printable markers; the marker detector (needs Docker, rarely) |
| `run.py`, `serve_ar.py`, `gen_qr.py` | open the twin; serve `app/` to a phone; make a QR code |
| `digital_twin.py`, `digital_twin_live.py` | twins in a Python window: sliders; real sensor |
| `data_io.py` | read, log and replay the sensor |
| `lift_study.py` | which unknown decides the floating height; benchmark without finite elements |
| `refit_hA.py` | calibrate the coils against the measurement |
| `xval_twin.py`, `check_all.py`, `browser.py` | the safety net |
| `visualize.py`, `sim_plates.py` | plots, 3D export, comparison of discs |

## Recipes

| I want to... | Do |
|---|---|
| change a material or a size | edit `params.yaml`, build, check |
| change the coil calibration data | edit `validation_data.thermal_anchor`, run `refit_hA.py --lower-bound`, copy both hA values into `params.yaml`, build, check |
| change the look of the desktop page | edit the template in `build_twin_html_fem.py`, outside the engine markers |
| change the time stepping | both engines, see the rule above |
| try another disc radius | `python src/build_twin_html_fem.py --plate-radius 75` writes to `outputs/`, not over the product |

## Worth knowing

- `app/` is generated but committed, so a click works without Python. Never edit it by hand.
- `outputs/` is scratch and ignored by git. `local/` is for secrets and ignored as well.
- The page carries a fingerprint of its sources. `run.py` compares it to decide whether to rebuild.
- `twin_model.py` and `build_twin_html_fem.py` import each other. The coefficient functions
  `lumped_physics()` and `lev_params()` belong in a module of their own. Best next refactoring.
- Both pages load three.js from a public server, in two different versions.
