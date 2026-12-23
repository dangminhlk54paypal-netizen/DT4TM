# What we measured

Infrared session of 23 June 2026, and the correction of its current reading in October 2026.
Dang Minh Hoang, Maria Borchert, Mohamed Aziz El Majid.

**In short.** Two runs in a 29 °C room. The coils reached 79 °C (inner) and 67 °C (outer) and
were still getting warmer. In October we found that the current at full dial had been 6.15 to
6.20 A, not the 7.7 to 7.8 A our multimeter showed: its battery was weak. The coil model was
recalibrated. The numbers below are the corrected ones, and they are also in
[`params.yaml`](../params.yaml) under `validation_data`.

![The device with variac and multimeter](img/rig.jpg)

## Setup

| Instrument | Used for | Note |
|---|---|---|
| Variac Carroll & Meynell CMV 10 E-1 | feeding the coils, 50 Hz | the scale 0 to 270 is an angle, not volts |
| Infrared camera HIKMICRO Eco | surface temperatures | 0.1 m, emissivity 0.91, read off the display |
| Multimeter 1 (PeakTech) | current during the session | **weak battery**, too high at full dial |
| Multimeter 2, fresh battery | re-check of U, I, R | |
| ACS712-20A on an Arduino UNO R4 | re-check of the current | zero offset removed |

Geometry by ruler: core 0 to 25.9 mm, inner coil 27.9 to 61.9, iron ring 64.9 to 79.9, outer coil
82.9 to 102.9 (radii); all 53 mm high. Disc 160 mm across, 3 mm thick, 159 to 163 g. Core and
ring attract a magnet.

## The two runs

1. Short warm-up, about 1 minute.
2. **Run A:** 5.1 A for 300 s, then 6.25 A until 510 s.
3. About 15 minutes off.
4. **Run B:** full dial, 6.15 to 6.20 A, for 350 s.

| °C | A, start | A, 300 s | A, 510 s | B, start | B, 350 s |
|---|---|---|---|---|---|
| Inner coil | – | – | 61 | 53.5 | **79** |
| Outer coil | 33.7 | 44.7 | 56 | 51.8 | **67** |
| Iron core* | – | – | 39 | 38.8 | 45 |
| Iron ring* | – | – | 36 | 34.2 | 43 |
| Disc, top* | 29 | 34.5 to 35.5 | about 38 | – | – |
| Disc, inner side* | – | – | – | 29.5 | rim 39, centre 37 |
| Room | 29.3 | – | – | 29 to 30 | – |

\* Bare metal. It reflects, so the camera probably reads too low. The coils are dark varnish and
can be trusted. "–" was not read.

![Six camera pictures of run A](img/ir-run-a.jpg)

*Run A in order. The multimeter in pictures 3 and 4 shows 7.73 and 7.68 A: the wrong readings.*

## How we know the current was wrong

The coils are a resistor and an inductor in series, so Z = √(R² + X²) should hardly depend on the
dial. With R = 7 Ω measured cold:

| Case | U | I | Z | L |
|---|---|---|---|---|
| dial 220° | 190 V | 5.0 A | 38.0 Ω | 119 mH |
| dial 270°, measured again | 237 to 239 V | 6.15 to 6.20 A | 38.5 Ω | 121 mH |
| dial 270°, multimeter 1 | 238 V | 7.78 A | 30.6 Ω | 95 mH |

The first two agree. The third would need an inductance 20 % smaller, although nothing had been
changed.

## What it did to the model

Less current means less heat, by a factor of (7.78/6.175)² = 1.59. That exposed a second error.
In run B the inner coil warmed by 0.0729 K/s. With the power the model used (79.8 W into
1100.6 J/K) it could reach at most 0.0725 K/s *even without losing any heat*. Impossible: the
model had only half the real power, because it took an RMS value for an amplitude. The wrong
current had hidden this.

| | Before | Now |
|---|---|---|
| hA inner / outer | 2.474 / 2.889 W/K, "fitted" | 3.568 / 5.155 W/K, **upper limits** |
| Steady state, 5 A, 20 °C, inner / outer | 44.0 / 41.5 °C | ≥ 55.2 / ≥ 46.6 °C |
| Error replaying both runs (7 points), RMS / worst | 20.1 / 33.8 K | 15.5 / 25.2 K |

15.5 K is better, not good. The course over time is still off, because it depends on parameters
that heating alone cannot reveal.

## Limits of this data

- No steady state, no cooldown.
- Times and temperatures were written down by hand; the current was not logged.
- The start of the outer coil in run A is noted as both 33.7 and 34.1 °C.
- The disc's "inner side" in run B is probably its underside. To be confirmed.
- The reference surface of the 7 to 8 mm visible gap was not written down.
- The coils measure 7 Ω, the model computes 8.52 Ω from the assumed wire and turns.
- The disc's alloy and the number of turns are not documented anywhere.

## Measuring better with little equipment

The lab cannot run new experiments at the moment. This is the prepared plan: a multimeter, black tape, a
phone and careful work already beat the first session. **None of it has been carried out yet.** The
expected values come from the model.

> Mains voltage, see [SENSOR.md](SENSOR.md#safety-first). For every step on the coils: dial to 0, **plug
> pulled**, a qualified person present.

### 1. The coil as its own thermometer

Copper gains resistance as it warms. The coil resistance therefore gives the *average temperature of the
winding*, independent of emissivity, and also inside, where no camera can look:

    T_hot = (R_hot / R_cold) · (234.5 + T_cold) - 234.5        in °C

1. Device cold overnight: note R_cold (about 7 Ω) and the room temperature.
2. Run it. Dial to 0, pull the plug, then measure R at once.
3. Keep reading: every 10 s for two minutes, then every minute for an hour.
4. Extend the curve back to the moment of switch-off. That is the temperature under load.

Use the same meter and the same leads for both readings, because only the ratio counts. Resolution decides:
0.1 Ω is 3.6 K, 0.01 Ω is 0.4 K. With a coarse meter, send 1 A of direct current through the coil for a few
seconds and measure voltage and current. Turn the supply to zero before disconnecting: the coil stores energy.

**Why first:** step 3 *is* the missing cooldown curve. It separates heat capacity from heat loss, today's
largest gap. If the joint between the coils is accessible, measure each coil on its own.

### 2. Black tape on everything shiny

Polished metal emits only [5 to 10 %](https://www.flir.com/discover/rd-science/use-low-cost-materials-to-increase-target-emissivity/)
of the heat radiation of a black body, good electrical tape about 95 %. The camera was set to 0.91, so our
old disc, core and ring readings say little.

1. Stick 2 × 2 cm of tape flat on disc, core and ring. Set the camera to 0.95.
2. Check it once: tape on a pot of warm water next to a thermometer.
3. Always the same distance and angle, no lamp reflecting.

The camera itself is specified at [±2 °C or ±2 %](https://www.batronix.com/shop/thermal-cameras/hikmicro/hikmicro-Eco.html).
Compare temperature *differences* from the same camera; part of its error cancels.

### 3. The first minute settles the power question

Start cold and switch straight to 5 A. At first almost no heat is lost, so the disc's heating rate is its
power divided by its heat capacity. Film the taped spot for 60 seconds:

| If the disc receives | it warms in the first minute by about |
|---|---|
| 25.8 W, as the twin assumes | 11 K |
| 51.6 W, if 5 A is a true RMS value | 21 K |

(for 34 MS/m; other alloys: 24 MS/m gives 8 or 17 K.) This needs no wattmeter. It would settle whether the
[current convention](PHYSICS.md#current-convention) of the disc is right.

### 4. Lift-off current: which alloy is the disc?

Turn the dial up slowly and note the current at which the disc *just* leaves its rest. No gap to judge, only
one ammeter reading:

| Disc | Lift-off, underside 2 mm above the coils | 4 mm |
|---|---|---|
| 34 MS/m, near-pure aluminium | 3.0 A | 3.3 A |
| 29 MS/m | 3.4 A | 3.7 A |
| 24 MS/m | 3.9 A | 4.3 A |
| 19 MS/m | 4.8 A | 5.3 A |

Measure the resting height first, for example with stacked paper. Repeat ten times and with every disc.
Then put known weights in the middle of the disc: each one gives another point of the force curve. If the
coils have fewer turns, all currents rise by the same percentage, so do step 5 as well.

### 5. Count the turns without unwinding

- **Impedance:** note U and I together at five dial positions. It is proportional to the square of the turns.
- **Turns:** wind 10 turns of thin wire tightly around a coil. Feed that coil from a *safety transformer*
  (at most 12 V AC). Turns ≈ 10 · U_coil / U_wire. The windings do not all catch the same field, so expect a
  few percent of error.
- **Wire:** measure its diameter with a calliper at a free end. The twin assumes 1.2 mm.

### 6. The gap, from a photo

Camera at disc height, 1 to 2 m away, zoomed in, a ruler standing beside the disc. Count pixels; the
160 mm of the disc is the scale. This gives a few tenths of a millimetre instead of "7 to 8". Write down
**from which surface to which surface**.

### Good habits for every run

- One phone films clock, multimeter and camera display together. That replaces handwritten times.
- Fresh battery in the multimeter, and a second meter in series once per session. That alone would have
  saved the first calibration.
- 5 % error in the current is 10 % in the power. The sensor's log is better than a single glance.
- Three runs, not one. The spread *is* the uncertainty.
- Keep one run out of the calibration and use it as the test. A model checked against the data it was
  fitted to proves nothing.

**Only one hour in the lab?** Steps 5 (impedance), 4, 3 and then 1, in that order.

*Converted from the team's German report. The original Word file is in the git history:*
`git show 784477b:docs/Experiment_2306_First_trial/Versuchsbericht_IR_Messung_Levitator.docx > report.docx`
