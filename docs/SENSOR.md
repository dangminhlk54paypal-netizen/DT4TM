# Current sensor

Lets the twin follow the real device: an ACS712-20A measures the coil current, an Arduino sends
it over USB once a second, the twin computes the temperatures. The sensor measures **current
only**. Temperatures are the twin's prediction.

## Safety first

> **The coil circuit carries mains voltage, up to 240 V. It can kill.** Work on it only with the
> plug pulled and with someone qualified present. Lab rules come before this page.
>
> **The sensor goes IN SERIES, into one cut supply wire. Never across the two coil ends.** Its
> internal path is about 1.2 mΩ: across the coil it is a short circuit of the variac.
>
> No shunt resistor instead of the ACS712: it would connect your laptop to the mains.

## Wiring

```text
variac L ──> IP+ [ACS712] IP- ──> coil L        mains side
variac N ───────────────────────> coil N        does not touch the module

ACS712 VCC ──> Arduino 5V                        safe side, 0-5 V
ACS712 OUT ──> Arduino A5
ACS712 GND ──> Arduino GND
```

- The pin is **A5**, set in [`thermal_sensor.ino`](../arduino/thermal_sensor/thermal_sensor.ino).
- **No 0.1 µF capacitor at OUT.** The datasheet allows at most 10 nF there. The firmware smooths by
  averaging over whole mains periods.
- Best practice: a separate box with a short cable between variac and coil. The device stays
  unchanged.

You need an Arduino UNO R4 (R3 works), an ACS712-20A module, two screw terminals and jumper wires.

## First start

1. IP+ and IP- open, USB connected, serial monitor at 9600 baud. The reading should be a few tenths
   of an ampere (noise and offset), the bias about 2.5 V.
2. Variac to 0, **pull the plug**, insert the sensor into the L wire.
3. Plug in and turn up slowly to 5 A. Compare with a multimeter in series, **with a fresh battery**.
4. Set `ACS712_CAL_SCALE` in the firmware to multimeter / sensor.

## Use it

```bash
python src/run.py --sensor
python src/digital_twin_live.py --port /dev/cu.usbmodem14101
python src/data_io.py --mode log --port /dev/cu.usbmodem14101 --duration 3600 --t-amb 24.5
```

The first opens the web page in Chrome or Edge (Safari cannot talk to USB). The second is the
Python window. The third writes a log to `outputs/sensor_log.csv`; `--t-amb` is the room temperature.

**Keep the variac at 0 for the first 10 seconds.** The twin measures the sensor's zero then. If
current was flowing it falls back to a stored value per board (`live_sensor` in `params.yaml`).

No hardware at hand? `python src/digital_twin_live.py` uses a made-up 5 A signal, and the web page
has *Demo signal*.

## What arrives

```text
# lines starting with # are diagnostics
12000,4.987          milliseconds, RMS ampere
```

`data_io.py` also accepts `millis,T_core,T_disc,I_rms` for a future setup with thermocouples.
Only such a log can feed `--mode calibrate`. `data/mock_sensor_data.csv` is **synthetic**: it
tests the program and says nothing about the device.

## Known limits

- The firmware samples 100 ms of every second. If you turn the dial while logging, short changes
  can be missed.
- Noise floor 0.25 A, so anything below 0.5 A counts as zero.
- 5 % error in the current gives about 8 % error in the temperature rise.
