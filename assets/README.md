# Assets

| Folder | What | Used by |
|---|---|---|
| `stl/` | six bodies of the device (housing, two coils, core, ring, cork), in mm | `src/build_ar_twin.py` |
| `cad/levitator_assembly.stl` | the whole device in one file, in metres. An older state: the desktop page draws its geometry from `params.yaml` instead | nothing, kept as a source |
| `apriltag/` | marker detector compiled to WebAssembly, its glue code and the tag table | the AR builder, `src/gen_ar_marker.py` |

**Where the shapes come from.** The original exports behind `stl/` are lost. These files were
recovered from the finished AR page, triangle by triangle, without loss. The team remembers them as an
export from an online simulation or CAD tool, possibly SimScale; this is not confirmed. If you find
the original project, please add it here.

AprilTag is BSD 2-Clause, (C) The Regents of The University of Michigan; the text is at the top of
`apriltag/apriltag_wasm.js`.
