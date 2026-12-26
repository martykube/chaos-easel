# The Chaos Rack (concept)

A plug-and-play home for the whole line of chaos boards, V1 and V2: one power cord in, a Raspberry Pi 5 with a large NVMe drive inside, and slots for the boards. Plug in a board and it shows up, records, and saves to the drive.

<p align="center"><img src="out/rack-closeup.png" width="80%"></p>
<p align="center"><img src="out/rack-front.png" width="80%"></p>

## What's in it

- **Card cages, 8 slots each** (168 × 110 × 117 mm, about 290 cm³ of plastic, fits a 220 mm print bed). Boards drop in on their long edge, Pico end up, into front and back guide slots. Cages bolt together side by side: three of them hold 24 boards. Each cage has a USB hub strip and a cable comb on its top bar, so each board gets one short cable.
- **The head unit** (190 × 110 × 67 mm): a Raspberry Pi 5 on an M.2 NVMe base (2280 SSD, 2–4 TB) on the left, a 5 V 15 A supply (Mean Well LRS-75-5 class, 99 × 82 × 30 mm) on the right, an IEC power inlet and a switch at the back, the Pi's ports and a power LED at the front.
- **Lid and fans**: the lid is a separate part (prints upside down, no supports) with a lip that drops inside the walls and four M3 screws into corner bosses. Air comes in through the side vents and leaves through two 40 mm 5 V fans (Noctua NF-A4x10 5V class): one in the lid over the Pi, one in the back wall behind it.

<p align="center"><img src="out/head-exploded.png" width="48%"> <img src="out/head-closed.png" width="48%"></p>
- **Power**: every board makes its own analog rails from USB 5 V (the jerk board a −3.9 V charge pump, the Lorenz board an isolated ±12 V module), so the rack distributes only 5 V and USB. Budget about 0.25 A per board: 24 boards take about 6 A, the Pi 5 up to 5 A.
- **Data**: 24 Picos streaming 3 channels at 100 kS/s is about 14 MB/s, within USB 2.0 when spread over two powered hubs on the Pi 5's two USB 3 ports. To check against the firmware's actual rate.

## The software image

Raspberry Pi OS Lite (64-bit), headless, booting from the NVMe drive, with:

- **udev rules** that name each board by its Pico's serial number (`/dev/chaos/jerk-a1b2`), so a board keeps its name in any slot;
- **a recorder service** (systemd) that starts recording when a board is plugged in, writing data with its calibration, firmware version and timestamps to the NVMe drive;
- **a small web page** on the Pi: which boards are in, live traces, start/stop, download;
- an image built with `pi-gen`, so a new rack is "flash, plug in, done".

## The slot is the standard (for V2)

The rack fixes what every board, V1 or V2, has to keep: 100 × 70 mm, 1.6 mm thick, the Pico at the left end overhanging the top edge, nothing taller than 13 mm on the top side, and the bottom 6 mm free. V2 could add a **backplane connector** on the bottom edge (5 V, USB, a shared sample clock so all boards sample in sync, and a board ID), which would remove the cables altogether.

## Files

`rack.py` (CadQuery) writes the cage, the head unit and the assembly to `out/`; `render_rack.py` makes the renders. A concept: nothing here is printed or tested yet.
