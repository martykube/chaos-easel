# The Chaos Easel

A 3D-printable desk stand for the chaotic jerk and Lorenz boards (100 × 70 mm). The board leans back at 68° on three M3 posts at the holes both boards share; the top edge stays open for the Pico's USB cable, the bottom edge stays clear for the J1 header, and a window in the back panel shows the badge artwork from behind. The front lip reads NOT TO BE USED FOR NAVIGATION.

<p align="center"><img src="out/render-front.png" width="48%"> <img src="out/render-back.png" width="48%"></p>

- Size 128 × 78 × 80 mm, about 82 cm³ of plastic. Prints flat on its base, no supports needed except under the posts' overhang (or print the panel separately).
- Three M3 × 6 screws self-tap into the 2.6 mm post holes.
- `easel.py` (CadQuery) writes `out/easel.stl` and `out/easel.step`; `render.py` makes the renders. Board dimensions and holes come from the KiCad files.

## Licence

Design: CERN-OHL-S-2.0. Render script: MIT. See [LICENSE.md](LICENSE.md).
