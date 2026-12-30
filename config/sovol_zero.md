# Sovol Zero print macros

[sovol_zero.cfg](sovol_zero.cfg) has the print start and end for a Sovol Zero with the [mount and bed spacers](../cad/sovol_zero/README.md) from this repository.

On another printer, use it as an example. The nozzle is the probe, so the point is to get it clean, and too cold to ooze, before it touches the bed.

| Macro | |
|---|---|
| `START_PRINT` | Heats the bed, scrubs the nozzle, cools it to 150 °C, homes Z and measures the mesh. Then heats up beside the bed and wipes once more. It stops right away if there is no filament. |
| `END_PRINT` | Turns the heaters off, retracts, wipes, lifts and parks at the back. |
| `CLEAN_NOZZLE` | Scrubs the nozzle on the wiper to the left of the bed. `QUICK=1` does one pass at the current temperature. |

## Before the first print

1. **Check the wiper position.** The values in `CLEAN_NOZZLE` were measured on one printer, and `wipe_z` is *below* the bed surface. Move there by hand first, then put your own values in `printer.cfg`:

   ```ini
   [include sovol_zero.cfg]

   [gcode_macro CLEAN_NOZZLE]
   variable_x_min: -9.2
   variable_x_max: -5.2
   variable_y_min: 1.8
   variable_y_max: 31.8
   variable_wipe_z: -0.9
   ```

2. **Check the X travel.** The wiper is left of the bed, and the filament macros park at X-14, so `[stepper_x]` has to reach that far. With the stock X switch on this mount, `position_endstop` and `position_min` are about `-17.2`.
3. **Add `[bed_mesh]` and `[exclude_object]`** if you don't have them. The adaptive mesh needs both.
4. **Set the start G-code** in OrcaSlicer (end G-code: `END_PRINT`):

   ```gcode
   START_PRINT EXTRUDER_TEMP=[nozzle_temperature_initial_layer] BED_TEMP=[bed_temperature_initial_layer_single]
   ```

Pressure advance isn't set by these macros. Set it in the filament profile in your slicer.
