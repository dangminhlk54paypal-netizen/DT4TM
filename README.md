# DT4TM: the disc that floats, and the twin that knows how hot it is

![The digital twin: a floating disc above two coils, coloured by temperature](docs/img/twin.jpg)

Put an aluminium disc on two coils. Turn a dial. The disc lifts off the table and stays
there, held up by nothing you can see.

It is a wonderful trick, and it has a price: **everything gets hot.** The coils, the iron
between them, the disc itself. And the one part you most want to measure is floating, so a
wired sensor would disturb the very thing it is measuring.

So we built its twin. You set the current, and it tells you how warm every part is right now
and how warm it will be in half an hour. It runs in your browser, and there is nothing to install.

## Try it: one click

**Online:** open **[dangminhlk54paypal-netizen.github.io/DT4TM](https://dangminhlk54paypal-netizen.github.io/DT4TM/)** and press **Start the twin**.
That is all, on a laptop or a phone.

**On your own computer:**

1. Download this repository (green **Code** button, then **Download ZIP**) and unpack it.
2. Double-click **`index.html`**.
3. Press **Start the twin**, set *Time speed* to 100×, and watch the disc heat up.

You need an internet connection, because the page loads its 3D library when it opens.

| What you get | Open |
|---|---|
| **The twin on your screen**: turn the current, swap the disc, see the magnetic field | [`app/digital_twin_fem.html`](app/digital_twin_fem.html) |
| **The twin on the real device**: heat and field lines drawn over your phone's camera image | [`app/ar_twin_en.html`](app/ar_twin_en.html), [German](app/ar_twin.html), [how to](docs/AR_GUIDE.md) |
| **The markers** the phone needs to find the device | [`app/ar_marker.pdf`](app/ar_marker.pdf) |

## The story

<img src="docs/img/coils.jpg" align="right" width="320" alt="The real device, opened: iron core, inner coil, iron ring, outer coil">

The device on the right stands in a lab at TU Darmstadt. It is the
lab's own rebuild of *TEAM 28*, a classic test problem for people who compute magnetic fields: as close
as possible, but with its own coils, iron and disc. Two coils, 1000 turns inside and
500 outside, carry mains-frequency current in opposite directions. Their changing field drives
currents in the disc, and those currents push it up. The same currents also heat it.

**First obstacle: the physics is slow, and a twin must be fast.** A proper field computation
takes seconds, and the result is stale as soon as you touch the dial. The way out is a gift from
the equations: when the current changes, the *pattern* of the heat stays the same and only its
*strength* changes, with the square of the current. So we solve the hard problem once and
rescale the answer. Double the current, four times the heat. That fits in a web page.

**Second obstacle: the device disagreed with us.** We filmed the coils with an infrared camera
and tuned the model until it matched. Months later a new sensor read 6.2 A where our multimeter
had shown 7.8 A. The multimeter's battery had been weak, and the whole calibration stood on that number.
We measured again, threw the calibration out, and found a second error that the first one had
been hiding. The [measurement report](docs/MEASUREMENTS.md) tells it in full.

**Third obstacle: a screen is not the device.** So the twin moved into the phone. Two printed
markers tell the camera where the disc is and where the coils are, and the computed heat
appears on the real thing, even while the disc spins.

## What is not proven yet

A twin you cannot question is a toy. Here is where to question this one:

| Claim | How sure are we? |
|---|---|
| Heat in equals heat out | Checked on every run |
| The web page, the phone and the Python code agree | Checked step by step, automatically |
| Coil temperatures | **A lower limit.** At 5 A the inner coil ends at 55 °C *or more*. The coils were still warming up when we stopped measuring |
| How fast things cool down | **Unknown.** Nobody has recorded a cooldown yet |
| Disc temperature | **Not confirmed.** Bare metal fools the infrared camera |
| Floating height | **Too high by about two.** The model shows 14.7 mm of visible gap, the device 7 to 8 mm. The calculation itself holds up against a second, independent method. What we do not know is the device: nobody recorded the alloy of the disc or the exact number of turns, and [those two could explain the gap](docs/PHYSICS.md#why-the-model-floats-higher-than-the-device) |

The lab cannot run new experiments at the moment. So we worked out
[how to measure more precisely with less](docs/MEASUREMENTS.md#measuring-better-with-little-equipment):
the coils can serve as their own thermometer, a strip of black tape makes the shiny disc readable, and
one ammeter reading at the moment of lift-off tells the alloys apart. If you have access to such a
device, start there.

## Find your way around

```text
index.html      start here: the product, one click
app/            the finished pages and the printable markers
params.yaml     every number the twin runs on, each marked measured / assumed / limit
src/            the Python that computes it all and builds app/
docs/           five short documents, see below
data/  assets/  input data, 3D shapes, marker detector
arduino/        firmware of the current sensor
extensions/     optional extras
```

| I want to... | Read |
|---|---|
| understand how the pieces fit together | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| check the physics | [docs/PHYSICS.md](docs/PHYSICS.md) |
| see what was measured, and measure more | [docs/MEASUREMENTS.md](docs/MEASUREMENTS.md) |
| connect the current sensor (**mains voltage, read first**) | [docs/SENSOR.md](docs/SENSOR.md) |
| use the phone version | [docs/AR_GUIDE.md](docs/AR_GUIDE.md) |
| know how it got here, or what a code like `WP-COOL` means | [docs/HISTORY.md](docs/HISTORY.md) |

## Change something

You only need this if you want to change the model. Python 3.10 or newer:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

Edit a number in `params.yaml`, then build and check:

```bash
python src/build_twin_html_fem.py
python src/build_ar_twin.py
python src/check_all.py
```

The build takes about a minute, the check about half a minute. It ends in `ALL PASS`, or shows
you what broke. On a Mac, double-clicking `RUN.command` rebuilds the desktop page only if
something changed, then opens it.

**What about the room temperature?** The twin assumes 20 °C. Pick 29 °C or type your own under
*Ambient T<sub>amb</sub>*. If you would rather take it from a weather service, bring your own API
key: see [extensions/](extensions/README.md).

## Who made this

The Digital Twin Lab course at TEMF, TU Darmstadt, summer 2026: Dang Minh Hoang, Maria Borchert and
Mohamed Aziz El Majid, with the guidance of our mentor. Much of the code was written together with an AI assistant.

The marker detector is [AprilTag](https://github.com/AprilRobotics/apriltag) (BSD 2-Clause, text
included in the files). **The project itself has no licence yet**, so please ask before you reuse it.
