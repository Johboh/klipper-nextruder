# CAD

Printed and machined parts with STEP and STL files available.

| Folder | |
|---|---|
| [pcb_holder/](pcb_holder/README.md) | Holds the PCB behind the extruder motor. Any printer. |
| [part_cooling/](part_cooling/README.md) | Shroud for a 5015 or 5020 blower. Any printer. You can of course bring your own cooling solution. |
| [sovol_zero/](sovol_zero/README.md) | Mount and bed spacers for the Sovol Zero. |
| [references/](references/README.md) | Models from Prusa and Sovol that the parts are designed around, and where they come from. |

## Making a mount for your printer

A mount connects your X carriage to the back of the Nextruder and to the foot of the PCB holder. The rest of the toolhead stays the same. The [Sovol Zero mount](sovol_zero/README.md) is a working example.

Make it stiff. The nozzle is the probe, so a mount that flexes gives you bad Z readings. Mine is 5 mm aluminum. I only printed one to check the fit.

All positions below are in mm from the nozzle tip: X to the right as seen from the front, Y to the rear, Z up. The Nextruder model in that position is what `load_nextruder()` in [references/nextruder.py](references/nextruder.py) returns, and the numbers are in [interface.py](interface.py).

**What the mount has to provide**

| | |
|---|---|
| 3 holes for the Nextruder, M3 | X, Z = (28, 30.83), (12, 46.83), (28, 62.83) |
| Flat seat for the PCB holder foot | Z 63.79, with an M3 thread at X, Y = (11.5, 39.0) |

The Nextruder sits on three 10 mm M3 standoffs with a 6 mm stud. The back of the heatsink is at Y 5, so the front of the mount plate is at Y 15. You can use another length, but then the holder foot also moves relative to your plate.

It is fastened from the front with two M3x25 through the holes at X 28, and one low-head M3x12 in the middle. Put the M3x12 in before the heatsink fan, because the fan covers it. The other threaded holes near the filament path clamp the heatbreak, so leave those alone.

**What it has to stay clear of**

| | |
|---|---|
| Extruder motor | X -9 to 33, Z 67.83 to 110.83, back at Y 25.5 |
| Heater block, turned to the rear right for the shroud | Z 5.5 to 17.5, X up to about 13 and Y up to about 18 with a silicone sock, plus its wires |
| Board | X -17 to 41, Z 65.59 to 128.59, Y 30.5 to 32.1 |
| Board with holder and plugs | Back to Y 48.5 |
| Free for your mount | Behind the motor, Y 25.5 to 58.5: below Z 65.59. Under the motor: below Z 66.3. |

The Nextruder weighs about 270 g, with its center of mass at about (10.7, 7.0, 80.8).

**Voron 2.4 and Trident:** I haven't made a mount for these, only checked in CAD that the board doesn't get in the way. With an MGN12H on the front of the X rail, the nozzle ends up about 13 mm further forward than on a Stealthburner, and a carriage adapter below Z 65.6 clears the board.

![Board and connectors behind the Nextruder, seen from the front](renders/PCB_Envelope.png)

## Changing the parts

You need Python and these packages. Use `build123d` 0.14.0, since the scripts don't work with 0.15.0. Run everything from the top folder of the repository:

```bash
pip install build123d==0.14.0 numpy matplotlib pillow
```

```bash
python -X utf8 -m cad.build                  # rebuild what has changed (--all for everything)
python -X utf8 cad/verify_assembly.py        # check for collisions on the Sovol Zero (--travel for the full X/Y travel)
```

After a fresh clone, run `cad.build --all` first. `verify_assembly.py` refuses to run on outdated files.

`references/pcb.py` places the board from KiCad in the same coordinates: X = 141 - x, Z = 228.59 - y.

## License

Copyright (c) 2026 Johan Böhlin. The parts and scripts are under [CERN-OHL-W v2](LICENSE), the same as the board. The models from Prusa and Sovol are not, and neither are the two assemblies that contain them. See [references/](references/README.md).
