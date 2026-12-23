# The physics

What the twin computes, in the order it computes it. Symbols are SI. The numbers behind the
symbols are in [`params.yaml`](../params.yaml); this page quotes only results.

The device is rotationally symmetric, so everything is solved on a flat (r, z) slice and spun
into 3D for display.

## 1. The magnetic field

Only the azimuthal vector potential A_φ(r, z) is non-zero. At one frequency it is a complex
phasor and obeys

    -∇·(ν ∇A_φ) + ν A_φ/r² + jωσ A_φ = J_s        ν = 1/(μ_r μ₀),  ω = 2πf

- `J_s = ± N î / S_coil` is the coil current density. The coils have opposite signs.
- `jωσ A_φ` is the induced (eddy) current in disc, core and ring.
- A_φ = 0 on the axis and on the edge of a 1 m box. Replacing the edge condition by
  ∂A/∂n = 0 changes every result by less than 1 %, so the box is large enough.

Heating is slow (minutes) and the current is fast (50 Hz). So the field is solved once as a
phasor and averaged over a cycle. **Never step through the 50 Hz cycle in the heat problem.**

**Elements** (`em_solver.py`): linear triangles, with shape-function gradients `b`, `c`, centroid
radius `r_c`, element area `S`:

    K_e = ν (b bᵀ + c cᵀ) r_c S  +  ν S/r_c M  +  jωσ r_c S M      M = [[2,1,1],[1,2,1],[1,1,2]]/12
    f_e = J_s r_c S / 3

The skin depth of aluminium at 50 Hz is about 12 mm against a 3 mm disc, so the current is almost
uniform through the thickness and the mesh need not be fine there.

**Saturation.** `solve_em_saturating()` repeats the solve with
`μ_eff = 1 + (μ_r - 1)/(1 + (B/B_sat)²)`. At 5 A the iron reaches 0.66 T, far below the assumed 1.5 T.

## 2. The heat it makes

Cycle-averaged loss density in any conductor, and loss of a coil from its wire resistance:

    q(r, z) = ½ σ ω² |A_φ|²          P_coil = ½ î² R,   R = N · 2π r_mean / (σ_Cu A_wire)

Output of `compute_losses()` at 5 A:

| Part | Loss, solver convention |
|---|---|
| Disc | 25.81 W |
| Iron core and ring | 5.86 W |
| Coils | 106.44 W (inner 52.32, outer 54.12) |
| **Total** | **138.11 W** |

### Current convention

**Read this before touching a force or a power.** `current_A = 5.0` is an *RMS* reading. The
formulas above want an *amplitude* î, which is √2 larger. The code handles this in three ways:

| Chain | Uses | Consequence |
|---|---|---|
| Losses and disc temperature | 5.0 as if it were î | half the physical power (table above) |
| Coils and iron (`power_basis: rms_true`) | P = I_rms² R | physical power: 212.9 W for the coils |
| Lift force | `cfg.I_peak` = 7.07 A | physical force |

This is historical, not elegant. The disc still uses the first row, so the page's "Heat in"
adds two conventions. A wattmeter reading would settle it. The factor-2 mistake in the force has
happened twice already: use `cfg.I_peak`, never multiply F_z by hand.

## 3. The temperature of the disc

    ρ c_p ∂T/∂t = ∇·(k ∇T) + q          on the surface:  -k ∂T/∂n = h (T - T_∞)

The top and rim lose heat to the room; the underside faces air already warmed by the coils,
`T_∞,bottom = T_amb + k_coil · P_coil`. Same triangles as above, with volume weight 2πr:

    K_e    = 2π k (b bᵀ + c cᵀ) S r_c
    K_edge = 2π h L/12 · [[3r_a + r_b, r_a + r_b], [r_a + r_b, r_a + 3r_b]]

`thermal_solver.py` prints heat in, heat out and their difference, which must be 0.000 %. At 5 A
in a 20 °C room the disc settles at about 63 °C *in the model*. The measured 37 to 39 °C is not a
fair comparison: shorter runs, and a shiny surface that misleads the camera.

## 4. Making it instant

The equations are linear, so the shape of the temperature field does not depend on the current:

    T(r, z, t) = T_amb + β(t) · ΔT_ref(r, z)          τ dβ/dt = (I/I_ref)² s(β) - β

ΔT_ref is computed once at 5 A. After that, a new current costs one multiplication.
`s(β) = 1/(1 + α β ΔT_ref,mean)` accounts for aluminium conducting worse when warm. While heating,
τ = 4.07 min. With the coils off, the warm draught below the disc fades and τ grows to about
7 min.

β has two parts: eddy heating, which follows I² at once, and hot air from the coils, which
follows the coils.

## 5. Coils, iron and the air between them

These are not meshed. Each is a heat reservoir connected by conductances (`twin_core.py`):

    inner coil ─┐
    outer coil ─┼─ hA ─> shared warm air ─ hA_far ─> room
    iron       ─┘           (inner coil ─ G ─> iron, by contact)

    C dT/dt = P - hA_eff (T - T_air)          hA_eff = hA (ΔT/ΔT_ref)^0.25

Each coil has a surface node, which the camera sees, and a hidden winding node that keeps it
warm after switch-off. Power is shared between them in proportion to their mass.

`refit_hA.py --lower-bound` chooses hA so that this same integrator ends at the measured 79 and
67 °C. The real coils were still heating, so **hA is an upper limit and the predicted
temperatures are lower limits.** The other parameters are plausible guesses until a cooldown is
recorded.

| Steady state, 5 A, 20 °C | Inner coil | Outer coil | Iron |
|---|---|---|---|
| Model | ≥ 55.2 °C | ≥ 46.6 °C | 70.0 °C, not backed by data |

## 6. Floating

Cycle-averaged vertical force on the disc:

    F_z = -½ Re ∫ J_φ B_r* 2πr dA

The disc floats where F_z equals its weight. For the motion the page uses a damped spring built
from that curve.

| Check | Model | Measured |
|---|---|---|
| Lab device, 5 A, visible gap | 14.7 mm | 7 to 8 mm, by eye |
| TEAM 28 benchmark, 20 A | 14.5 mm | 11.3 mm (literature) |

These are **two different machines**. The benchmark is a published problem without iron. The lab
device is a rebuild with other radii, other turns and an iron core. One cannot confirm the other.

### Why the model floats higher than the device

`python src/lift_study.py` asks which unknown matters. Results for the lab device:

| Disc conductivity | Turns | Visible gap | Impedance |
|---|---|---|---|
| 34 MS/m, near-pure aluminium (**what the twin uses**) | 1000 / 500 | 14.7 mm | 43.3 Ω |
| 34 MS/m | 7 % fewer | 13.4 mm | 37.7 Ω |
| 29 MS/m | 7 % fewer | 11.1 mm | 37.8 Ω |
| 24 MS/m | 7 % fewer | **8.2 mm** | 37.9 Ω |
| **Measured** | not documented | **7 to 8 mm** | **38.0 to 38.5 Ω** |

- **The iron hardly matters.** μ_r from 100 to 3000, or five times its conductivity, moves the gap by at
  most 0.2 mm. We suspected it for months, wrongly.
- **The turns.** No winding record exists. The measured impedance points to about 6 % fewer turns, or
  to coil radii that are off by a similar amount.
- **The disc.** Its alloy is unknown, and it is the strongest lever. AlMg3 (EN AW-5754) conducts
  [20 to 23 MS/m](https://my.bikar.com/en_US/products/303_080-303-080-2), pure aluminium (EN AW-1050A)
  [34 to 36](https://my.bikar.com/en_US/products/300_005-300-005-2). A disc at 60 °C also conducts
  about 14 % worse than a cold one, which the lift model ignores.
- **The instruments.** The gap was judged by eye and without a noted reference surface. One multimeter
  has already misled us by a quarter.

So the unknowns *can* explain the mismatch. That is not proof that they *do*. The twin keeps its
assumed values until somebody measures: see
[MEASUREMENTS.md](MEASUREMENTS.md#measuring-better-with-little-equipment). **Do not tune anything until
the gap fits.**

**The benchmark** is a separate question. The same script recomputes it without finite elements, from
coupled current rings, and finds 14.8 mm against 14.5 mm. The solver is therefore fine. If 20 A is read
as an amplitude, both methods give 7.1 mm. The measured 11.3 mm lies between the two, so what remains open
is how the published definition is meant. The original paper (Karl et al., 1996) should settle it.

**Why the page does not shimmer.** The lift pulses at 100 Hz, but the disc's own bounce is about
4.6 Hz, so the pulses move it only 0.025 mm. The wobble you see on the real device is a sideways
tilt, which a vertical model cannot show.

## Where each step lives

| Step | File |
|---|---|
| Parameters, unit conversion | `src/config.py` |
| Field, losses, force, benchmark | `src/em_solver.py` |
| What decides the gap | `src/lift_study.py` |
| Disc temperature | `src/thermal_solver.py` |
| Fast model | `src/rom.py` |
| Time stepping for all twins | `src/twin_core.py` |
| Coil calibration | `src/refit_hA.py` |
