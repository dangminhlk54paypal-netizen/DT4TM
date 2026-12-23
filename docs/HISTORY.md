# How it got here

The short version. Today's state is in [`params.yaml`](../params.yaml) and the other documents;
this page explains *why* it looks the way it does.

## Timeline

| 2026 | What happened | What it taught us |
|---|---|---|
| June | Heat and field solvers in pure Python (the usual tool, FEMM, needs Windows). First web twin. Infrared session on the device | The fast model works: heat scales with I² |
| Early July | Device drawn from parameters instead of a CAD file. Floating disc, variac dial, swappable discs | |
| 10 July | Everything measured again with a ruler. Core and ring attract a magnet, so they are iron | All older radii and losses were wrong. The gap no longer matched, and still does not |
| 10 and 11 July | Force was computed with RMS instead of peak current | The same mistake sat in two places. Now there is one value, `cfg.I_peak` |
| 28 July | One time-stepping engine for all Python twins, compared automatically with the web page. Cooling fixed: it had been far too fast | Two copies of the physics drift apart unless a machine compares them |
| August | Current sensor and firmware | A fixed number of samples is not a fixed number of mains periods |
| September | Phone version, first with its own simplified physics, then with the shared engine. QR code replaced by AprilTags | |
| 6 October | The "7.8 A, steady" calibration point turns out to be 6.175 A and not steady | A calibration is only as good as its worst instrument. See [MEASUREMENTS.md](MEASUREMENTS.md) |
| October | Second marker, so the coils stay put while the disc spins. English phone version | |
| December | `lift_study.py`: the iron we had blamed for the wrong gap hardly matters; disc alloy and turns do | Vary every unknown before suspecting one |
| December | Repository tidied: product in `app/`, code in `src/`, thirteen working documents condensed into six | Copied numbers go stale. Only `params.yaml` holds them now |

## Decisions, and why

- **Pure Python, no FEMM.** Runs on every system.
- **Solve in 2D, show in 3D.** The device is round.
- **20 °C room by default.** Keep it simple until the results demand more (advice of our professor).
  A weather service was tried and moved to `extensions/`: it needs a paid key and reports the
  weather outside, not in the lab.
- **Do not bend μ_r until the gap fits.** A wrong model that matches one number is worse than an
  honest mismatch.
- **No artificial shimmer of the disc.** It looked lively and was not physics.
- **Python and JavaScript both carry the engine.** The page must run without a server, so the copy
  is unavoidable. `xval_twin.py` keeps it honest.

## Codes you will meet in the comments

Each package of work had a code. They remain in the code as short names for a reason.

| Code | Meaning |
|---|---|
| WP-A, WP-LEV, WP-Z0 | Floating: motion after a step, gap for every disc radius, how the force fades with height |
| WP-B, WP-COOL | Coil cooling. T1: power shared by mass. T2: true heat capacity of the iron. T3: disc cools more slowly without the coils' draught. T4: `refit_hA.py`. T5: warm air node, still open |
| WP-C, WP-D | Other disc radii; constants moved into `params.yaml` |
| WP-PEAK | RMS against peak current in the force |
| WP-SHIMMER | Start-up ramp (V1) and the disabled shimmer (V2) |
| WP-ANCHOR | The corrected calibration point of 6 October |
| WP-HOOK, WP-CORE, WP-CORE2, WP-XVAL, WP-5 | The shared engine and its comparison with the web page |
| WP-GEO, WP-PLATE, WP-VIZ, WP-LOOP, WP-CHART | Building steps of the optional desktop 3D twin in `extensions/` |
| WP-HTML, WP-DEBUG | Web page details |
| WP-7 | Test whether saturation explains the gap. It does not |
| WP-AR-TRACK, -APRILTAG, -DUAL, -EN | Phone version: steady tracking, AprilTags, two markers, English |

## The long version

The full diary (157 KB), the plans, bug lists and the original measurement report were removed
from the working tree, not from git. They describe their own day, so many numbers in them are
outdated.

```bash
git show 784477b:docs/CHANGELOG.md
git ls-tree -r --name-only 784477b docs/
```

One of them, `docs/archive/Stromsensor_.docx`, shows a **dangerous wiring**: the sensor across the
coil, a short circuit. Do not use it. The correct wiring is in [SENSOR.md](SENSOR.md).
