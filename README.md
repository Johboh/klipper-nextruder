# Klipper Nextruder

This project is a variant of [`can-loveboard`](https://github.com/Johboh/can-loveboard) (local checkout: `C:\stuff\sources\github\johboh\can-loveboard`). It is not restricted to the existing Loveboard PCB format or outline. We design our own PCB and the CNC and printed parts that carry it, while keeping the Prusa ClickMate connectors used by the stock Core One Nextruder. This lets an existing Core One Nextruder, with its stock cables, run on a Klipper/Kalico printer over CAN with a new PCB and custom parts.

PCB v1 is routed and passes ERC and DRC, with silkscreen labels and pinouts on both sides. Fabrication outputs (Gerbers, BOM/CPL) are not exported yet. Not yet fabricated or tested on a printer.

| Top (`F.Cu` / Nextruder motor side) | Bottom (`B.Cu` / rear cover side) |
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
- **Manufacturing:** JLCPCB 4-layer, single-sided SMT, Economic PCBA. Through-hole connectors are hand-soldered.
- **Board outline:** 80 x 43 mm, vertical behind the extruder motor in the stock Loveboard plane, with all SMT parts and the Nextruder connectors on F.Cu facing the motor (parts in the motor's shadow at most 6 mm tall). The outline is **locked** (agreed 2026-12-05; shifted 2 mm right of centre the same day so the vertical right-edge connectors clear the motor). The board mounts with 2x M3 holes. Their positions stay free until the printed PCB carrier is designed, and are locked with it. The space below the board is left to the printer-specific mount. Details and drawings: [`cad/README.md`](cad/README.md).
- **Nextruder connector placement** follows the stock Loveboard closely (not exactly), so the stock Nextruder cables reach: hotend thermistor, print fan and heatsink fan on the left edge with the heater Micro-Fit above them (mouth at the edge), heatbreak thermistor just inboard, the extruder motor in the strip above the motor, and load cell and filament sensor on the right edge. Everything else (CAN + 24 V, USB flashing, SWD, endstop, aux fan, jumper, buttons) can go wherever the layout needs it.
- **All connectors and buttons are on F.Cu and plug in from the front or from above.** Nothing is plugged in behind the motor: vertical connectors sit left of the motor, outside it on the right, or in the strip above it. The USB-C and the XT30 (CAN + 24 V) are right angle on the top edge, with the cables leaving upward.

### Mechanical (`cad/`)

- The **Nextruder is the reference frame** for all generic parts (origin at the nozzle tip). The interface is in [`cad/interface.py`](cad/interface.py) and [`cad/README.md`](cad/README.md).
- The printer-specific mount holds the Nextruder on three M3 holes in the heatsink rear face with **15 mm standoffs** (10 + 5 mm), and carries the PCB carrier and printed parts.
- **Sovol Zero:** the nozzle stays at the stock height, because the bed has only ~2.5 mm of travel left above it. The stock belt clamps stay exactly in place.
- Part cooling reuses the existing Core One `5015` 5V blower.

## Repository layout

Follows the can-loveboard structure:

- `hardware/v1/` - KiCad project, custom symbols and footprints, 3D models, schematic PDF, BOM, board STEP and renders (`bom/`), and the JLCPCB package (`fab/`).
- `cad/` - mounting interface (`interface.py`), generic Nextruder parts (PCB carrier/cover, part cooling), shared helpers, reference models and loaders (`references/`), and one folder per printer-specific mount (`sovol_zero/`).
- `config/` - Katapult and Klipper/Kalico configuration (later).

## To do

1. **PCB layout and routing:** placement, routing, and all verification gates in the PCB rules.
2. **Printed PCB carrier/cover:**
   - Fix the two M3 board holes together with the carrier (the holes move to suit it, then lock).
   - Keep the ClickMate connectors accessible.
   - Provide openings for the endstop, 24 V aux fan and SWD headers (front side, left of the motor), for the USB-C port and the CAN + 24 V XT30 (top edge, cables upward), the BOOT/RESET buttons (pressed from the front, above the motor), and room for the heater plug, which hangs off the left edge.
   - Securely clamp (strain-relieve) the 24 V and CAN cables.
3. **Sovol Zero mount:** small, simple CNC part(s) implementing the interface, plus an X-endstop.
4. **Part cooling:** around the Core One `5015` 5V blower.
5. **Fabrication outputs and documentation:** Gerbers, BOM/CPL, THT parts list, renders, README updates; later `config/`.

## Design guidance

- CAD generation conventions and tooling are in [`.agents/rules/cad.md`](.agents/rules/cad.md).
- PCB design, fabrication guidance and tooling are in [`.agents/rules/pcb_design.md`](.agents/rules/pcb_design.md).
