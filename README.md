# Klipper Nextruder

This project is a variant of [`can-loveboard`](https://github.com/Johboh/can-loveboard) (local checkout: `C:\stuff\sources\github\johboh\can-loveboard`). It is not restricted to the existing Loveboard PCB format or outline. We design our own PCB and the CNC and printed parts that carry it, while keeping the Prusa ClickMate connectors used by the stock Core One Nextruder. This lets an existing Core One Nextruder, with its stock cables, run on a Klipper/Kalico printer over CAN with a new PCB and custom parts.

PCB v1 (58 x 63 mm, stepped) is routed and passes ERC, DRC (0 errors, 0 warnings) and schematic parity, with silkscreen labels and pinouts on both sides. The JLCPCB package (Gerbers, BOM/CPL, THT parts list) is generated into `hardware/v1/fab/` by `hardware/v1/export_fab.py`. Not yet fabricated or tested on a printer.

| Top (`F.Cu`, all parts, faces the rear) | Bottom (`B.Cu`, faces the extruder motor) |
| :---: | :---: |
| ![Klipper Nextruder v1 Top](hardware/v1/bom/klipper-nextruder_v1_pcb_top.png) | ![Klipper Nextruder v1 Bottom](hardware/v1/bom/klipper-nextruder_v1_pcb_bottom.png) |

The Nextruder connectors use the same pinout as the stock Prusa LoveBoard (checked against [`FDM-MK4-LoveBoard-38.pdf`](https://www.prusa3d.com/downloads/Electronics_drawings/FDM-MK4-LoveBoard-38.pdf)), so the stock cables plug in unchanged.

## Scope

- **Primary target: Sovol Zero.** This project provides a complete Sovol Zero mount.
- **Printer-agnostic by design.** Nothing generic (PCB, PCB carrier/cover, part cooling) may depend on the Sovol Zero. Other printers, such as the Voron 2.4 and Trident, which mount the toolhead on a front-facing X rail instead of the Sovol Zero's top rail, must be supportable with a new printer-specific mount alone. We document the mounting interface; we do not provide mounts for other printers.
- **CNC parts stay small and simple**, suitable for a home desktop CNC (2.5D, few setups, no exotic tooling), and are cut from **5 mm** plate only. CNC parts may include mounting features for the PCB or for printed parts.

## Design decisions

### PCB (`hardware/v1`)

- **Schematic:** derived from the can-loveboard schematic at commit [`4164743`](https://github.com/Johboh/can-loveboard/commit/4164743), then revised for the larger board and lower assembly cost (see [`hardware/v1/component_review.md`](hardware/v1/component_review.md)).
- **Electrically sound over identical:** the board must be correct, not a copy. Components may change where the larger board allows, as long as the circuit stays correct and earlier review feedback is not undone.
- **Cost:** prefer JLCPCB **Basic** parts (and Preferred parts, which also carry no setup fee) wherever the specs allow. Each remaining Extended part must be justified.
- **Manufacturing:** JLCPCB 4-layer, Economic PCBA, every part on the top side: SMT reflowed, and the four through-hole connectors (`J7`, `J9`, `J10`, `J11`) hand-soldered by JLCPCB (about €3 more than soldering them ourselves).
- **Board outline:** 58 x 63 mm, stepped, vertical right behind the extruder motor with **every part and connector on F.Cu facing the rear**, away from the motor (agreed 2026-12-06; replaces the 80 x 43 board that faced the motor). The bare B.Cu side lies on a printed 4 mm holder plate 1 mm behind the motor back; hand-soldered through-hole pins there are cut to 1.5 mm. The board reaches up to just under the Nextruder filament inlet with the plugs mated, and down to just above the printer mount. One M3 hole near the board centre holds it on the holder (M3x6 button head from the rear into a square nut); lips round the corners stop it turning, and the holder hangs from a ring under the Nextruder's filament inlet. Details and drawings: [`cad/README.md`](cad/README.md).
- **Thermistor pull-ups:** 1 kΩ for the hotend (`R15`, resolution at 200–300 °C), 10 kΩ for the heatbreak and board NTCs (`R16`, `R17`). Klipper/Kalico needs `pullup_resistor: 1000` under `[extruder]` and `pullup_resistor: 10000` for the other two (default 4700).
- **Connectors** (seen from the front of the printer): heater Micro-Fit, hotend and heatbreak thermistors, print fan and heatsink fan in one line on the left edge; load cell and filament sensor on the right edge; the extruder motor, USB-C and the XT30 (CAN + 24 V) on the top edge, cables leaving upward. All CLIK-Mates are right-angle headers with their mouths on the edge, so the stock Nextruder cables plug in sideways or from above. The X endstop and the 24 V aux fan are vertical JST-XH, plugged from the rear, like the buttons.

### Mechanical (`cad/`)

- The **Nextruder is the reference frame** for all generic parts (origin at the nozzle tip). The interface is in [`cad/interface.py`](cad/interface.py) and [`cad/README.md`](cad/README.md).
- The printer-specific mount holds the Nextruder on three M3 holes in the heatsink rear face with **10 mm standoffs**, and carries the PCB holder and printed parts.
- **Sovol Zero:** the extruder motor overhangs the X rail, so the nozzle sits 11 mm higher than stock; the bed is raised 11 mm on two printed spacer blocks to reach it (slotted around the Z lead screws, M3x22 instead of the stock M3x10). The stock belt clamps stay exactly in place.
- **Part cooling:** a blower 7.0 mm in front of the heatsink fan with its outlet centred on the nozzle, sweeping through a smooth lofted chute over an offset flow splitter into a tapered crescent shroud with a continuous converging downward slot (`42°/48°`) aimed directly below the nozzle tip. Two 1-piece support-free printed options using standard ISO 4762 M3 screws: a `5015` (as on the Prusa XL+, keeping 2.65 mm to the Sovol Zero door with 0 mm lost X/Y travel) or the Core One `5020` 5V blower (its front Y limit moves 4.4 mm back for door clearance). See [`cad/README.md`](cad/README.md#part-cooling).

## Repository layout

Follows the can-loveboard structure:

- `hardware/v1/` - KiCad project, custom symbols and footprints, 3D models, schematic PDF, BOM, board STEP and renders (`bom/`), and the JLCPCB package (`fab/`).
- `cad/` - mounting interface (`interface.py`), generic Nextruder parts (PCB carrier/cover, part cooling), shared helpers, reference models and loaders (`references/`), and one folder per printer-specific mount (`sovol_zero/`, with its parts and machining guide in its README).
- [`config/`](config/) - Katapult and Klipper/Kalico firmware build and flashing steps, and the toolhead config [`toolhead.cfg`](config/toolhead.cfg).

## To do

1. **Printed PCB holder/cover:**
   - Holder plate, board screw, corner lips, inlet ring and the cable fin with zip-tie slots: first version in [`cad/pcb_holder/`](cad/pcb_holder/) (see [`cad/README.md`](cad/README.md#pcb-holder)).
   - Cover: keep the CLIK-Mate connectors on both side edges accessible.
   - Provide openings, all on the rear (parts) side, for the endstop and 24 V aux fan headers, the USB-C port, the XT30 (CAN + 24 V) and the motor plug (top edge, cables upward), and the BOOT/RESET buttons (bottom edge).
   - Securely clamp (strain-relieve) the 24 V and CAN cables.
2. **Sovol Zero mount:** small, simple CNC part(s) implementing the interface, plus an X-endstop.
3. **Part cooling:** first version of both options in [`cad/part_cooling/`](cad/part_cooling/); print and test the airflow, then pick one.

## Design guidance

- CAD generation conventions and tooling are in [`.agents/rules/cad.md`](.agents/rules/cad.md).
- PCB design, fabrication guidance and tooling are in [`.agents/rules/pcb_design.md`](.agents/rules/pcb_design.md).
