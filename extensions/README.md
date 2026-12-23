# Optional extras

Nothing in `src/` needs this folder. Delete it and the twin still works.

| Script | What | Needs |
|---|---|---|
| `weather_ambient.py` | looks up the room temperature instead of assuming it | your own Google Weather API key |
| `digital_twin_pyvista.py` | the twin in a desktop 3D window | `pip install "pyvista>=0.45" "vtk>=9.3,<9.7"` (about 400 MB) |

## Weather: bring your own key

You do not need it: the page has a field for your own temperature, and the Python tools take
`--t-amb 24.5`. A thermometer in the lab is better still, because a weather service knows only
the temperature outside.

If you want it anyway, put the line `GOOGLE_WEATHER_API_KEY=...` into `local/.env.local`. Git
ignores that folder.

```bash
python extensions/weather_ambient.py --lat 49.87 --lon 8.65
```

It prints one number, ready for `--t-amb`. The key is never printed and never put into a web page,
where every visitor could read it.

## Adding an extra

Only if it needs a heavy or paid dependency. Put `src/` on `sys.path` as
`digital_twin_pyvista.py` does, let the file import without its dependency, and never import an
extra from `src/`.
