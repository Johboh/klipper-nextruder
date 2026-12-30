# Filament macros

[nextruder_filament.cfg](nextruder_filament.cfg) lets you load, unload and change filament like on a Prusa, with dialogs in KlipperScreen, Mainsail and Fluidd. The distances, speeds and moves come from [Prusa's firmware](https://github.com/prusa3d/Prusa-Firmware-Buddy). It works with Klipper and Kalico, on any printer with a Nextruder.

> My printer runs a modified version of these macros. This version has only been tested in simulation, so stay close the first few times.

| Command | What happens |
|---|---|
| Insert filament | When not printing, the extruder pulls the filament in, then asks for the material, heats, loads, purges and asks "Is color correct?" (**Yes** / **Purge more** / **Eject**). |
| `LOAD_FILAMENT` | Asks for the material, preheats and asks you to push the filament in. Continues by itself when the sensor sees it. |
| `UNLOAD_FILAMENT` | Heats, shapes the tip, ejects, and asks you to remove the filament. |
| `CHANGE_FILAMENT` | Unloads, asks for the new material, then loads it. |
| `M600` | During a print: pauses, unloads, loads, then offers **Yes, resume**. |
| Filament runs out | Pauses and asks for new filament, which pushes the leftover piece out through the nozzle. |

## Good to know

- When you change material, the nozzle first heats to the hotter of the two (PETG to PLA loads at 255 °C, then drops to 220 °C), so that the old material melts.
- A paused print keeps its own nozzle temperature and doesn't ask for a material.
- If a dialog is left unanswered for 5 minutes, the nozzle turns off. During a paused print, `[idle_timeout]` takes care of that.
- If X/Y aren't homed they are homed first. Z is never homed, because a finished print may be on the bed.

## Setup

1. Copy `nextruder_filament.cfg` to `printer_data/config/`.
2. Add this to `printer.cfg`, with a park position where purged filament can fall freely:

   ```ini
   [include toolhead.cfg]
   [include nextruder_filament.cfg]

   [gcode_macro _FILAMENT]
   variable_park_x: 5.0        # Set your own. The default is for a Sovol Zero
   variable_park_y: 5.0

   [save_variables]            # Remembers the loaded material. Skip if you already have this section
   filename: ~/printer_data/config/saved_variables.cfg
   ```

3. Make sure you have `[virtual_sdcard]` and the `PAUSE`, `RESUME` and `CANCEL_PRINT` macros. Including `mainsail.cfg` or `fluidd.cfg` covers this.
4. Remove or rename any `LOAD_FILAMENT`, `UNLOAD_FILAMENT` and `M600` macros of your own. The one included last wins.
5. `RESTART`, then test with a clear bed: unload, insert filament and press **Cancel**, and then a full load.

The first time, `UNLOAD_FILAMENT` asks for the material because nothing is remembered yet.

## Settings

Set these in `printer.cfg`, in the same `[gcode_macro _FILAMENT]` section as the park position. Then you can update the file without losing your changes. There are more in the file; these are the useful ones:

| Setting | Default | |
|---|---|---|
| `variable_materials` | `{'PLA': 220, 'PETG': 255, 'ASA': 260, 'FLEX': 230}` | The buttons, and their nozzle temperatures. Upper-case names. |
| `variable_slow_materials` | `['FLEX']` | Loaded at half speed, and unloaded without ramming. |
| `variable_purge_distance` | `40` | Millimeters per purge. Use `80` for a high-flow nozzle, like Prusa. |
| `variable_retract_distance` | `1` | Retract after purging. Match what your `RESUME` primes. |
| `variable_pull_back_distance` | `0` | Millimeters to pull the filament back after a load, against oozing. If you turn it on, add `_FILAMENT_DERETRACT` to your print start, after the nozzle has reached print temperature. With `8`, my extruder skipped at the start of the next print, so it is off. |
| `variable_timeout` | `300` | Seconds before an unanswered dialog turns the nozzle off. |

## Recommended with `mainsail.cfg` or `fluidd.cfg`

Klipper's default `[idle_timeout]` also turns the motors off, after 10 minutes, and a paused print can't continue after that. This gives you time to change filament, and stops `RESUME` when there is none:

```ini
[gcode_macro _CLIENT_VARIABLE]
variable_idle_timeout: 7200
variable_runout_sensor: "filament_switch_sensor nextruder_filament"
gcode:
```

If you already have this section, add the two variables to it.

## KlipperScreen button

**Load** and **Unload** on KlipperScreen's Extrude panel use these macros automatically. To also get a **Change filament** button in the main menu, and in the print menu while paused, add this at the top of `KlipperScreen.conf` and restart KlipperScreen:

```ini
[menu __main change_filament]
name: Change filament
icon: filament
method: printer.gcode.script
params: {"script": "CHANGE_FILAMENT"}

[menu __print change_filament]
name: Change filament
icon: filament
method: printer.gcode.script
params: {"script": "CHANGE_FILAMENT"}
enable: {{ printer.pause_resume.is_paused }}
```

## Second sensor at the tube inlet

The Nextruder's own sensor only reacts when the last piece of filament is already inside the extruder. A second sensor where the filament enters the tube notices an empty spool earlier, and lets you choose between changing filament and using up what is left in the tube:

```ini
[filament_switch_sensor filament_inlet]
switch_pin: REPLACE_WITH_PIN
pause_on_runout: False
runout_gcode:
    _FILAMENT_SPOOL_EMPTY

[gcode_macro _FILAMENT]
variable_inlet_sensor: 'filament_switch_sensor filament_inlet'
```

With `variable_inlet_sensor` set, autoload only starts when both sensors see filament.
