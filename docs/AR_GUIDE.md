# The twin on your phone

The phone's camera finds two printed markers. The page then draws the computed heat and the
magnetic field over the real device. No app to install: Safari on iOS, Chrome on Android.

## 1. Print

Print [`app/ar_marker.pdf`](../app/ar_marker.pdf) at **100 %** ("actual size"), on matt paper. The bar at
the bottom must measure exactly 100 mm. If it does not, measure one black square and enter its
size in the page under ⚙️ (it should be 48 mm).

- **Page 1, disc marker:** glue it flat onto the centre of the disc. It turns and tilts with it.
- **Page 2, base marker:** lay it flat next to the device, 5 to 15 cm away, and do not move it again.

Keep both in the picture. The page needs at least two of the four tags on a board.

## 2. Open

Phones only give a page the camera if it comes over **https**.

- **Online:** [dangminhlk54paypal-netizen.github.io/DT4TM/app/ar_twin_en.html](https://dangminhlk54paypal-netizen.github.io/DT4TM/app/ar_twin_en.html)
- **From your computer**, through a tunnel (needs `pip install pyngrok` and a free ngrok account):

  ```bash
  python src/serve_ar.py --tunnel
  ```

  Scan the QR code it prints. Only the `app/` folder is shared, but anyone with the link can open it.
- **Laptop with webcam:** open [`app/ar_twin_en.html`](../app/ar_twin_en.html) directly.

Without a camera the page is a 3D preview you can turn and zoom.

## 3. Align once

1. Disc resting on the coils, power off, both markers visible, phone still.
2. ⚙️, then the button that calibrates the base with the plate resting on it.
3. After half a second it confirms. The result is stored in the browser.

Base marker moved? Repeat.

## What you see

| Sign | Meaning |
|---|---|
| Green, disc and base | both markers seen: the real position, tilt and spin of the disc |
| Green, base only | the disc is drawn where the model expects it |
| Orange, disc only | the device below may turn with you as you walk around it |
| Yellow | searching for markers |

`B-field`, `Temp` and `X-ray` switch the layers, `5.0A` jumps to the normal operating point.

"Gap (model)" is computed. "Gap measured" comes from the camera and is an estimate, because the
page has to guess the camera's focal length.

**Picture trembles?** Lower `POS_MIN_CUTOFF_HZ`, `POS_Z_MIN_CUTOFF_HZ` and `ROT_MIN_CUTOFF_HZ` in
`src/build_ar_twin.py`, then rebuild.

**Tested:** recognition from about 25 cm to over 1 m and up to 300°/s, in simulated camera images.
Real cameras are noisier.
