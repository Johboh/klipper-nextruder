# Klipper Nextruder

This project is a variant of [`can-loveboard`](https://github.com/Johboh/can-loveboard) (local checkout: `C:\stuff\sources\github\johboh\can-loveboard`). It is not restricted to the existing Loveboard PCB format or outline. We design our own PCB and the CNC and printed parts that carry it, while keeping the Prusa ClickMate connectors used by the stock Core One Nextruder. This lets an existing Core One Nextruder, with its stock cables, run on a Klipper/Kalico printer over CAN with a new PCB and custom parts.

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
- **Board outline is ours to define**, but not freely: it is constrained by the mount (see below), by cable reach to the Nextruder, and by JLCPCB rules.
- **Nextruder connector placement** follows the stock Loveboard closely (not exactly), so the stock Nextruder cables reach: hotend thermistor, print fan and heatsink fan on the left edge (heatbreak thermistor just inboard of them), the heater Micro-Fit at the top left, the extruder motor on the top edge, and load cell and filament sensor on the right edge. Everything else (CAN + 24 V, USB flashing, SWD, endstop, aux fan, jumper, buttons) can go wherever the layout needs it.

### Mechanical (`cad/`)

- The **Nextruder is the reference frame** for all generic parts. The printer-specific mount holds the Nextruder (stock `3x` M3 standoff pattern) and provides the documented mounting points for the PCB carrier and printed parts.
- Part cooling reuses the existing Core One `5015` 5V blower.

## Repository layout

Follows the can-loveboard structure:

- `hardware/v1/` - KiCad project, custom symbols and footprints, 3D models, schematic PDF, BOM, board STEP and renders (`bom/`), and the JLCPCB package (`fab/`).
- `cad/` - generic Nextruder parts (PCB carrier/cover, part cooling), shared helpers, reference models (`references/`), and one folder per printer-specific mount (`sovol_zero/`).
- `config/` - Katapult and Klipper/Kalico configuration (later).

## To do

1. **Mounting interface and PCB envelope:**
   - Measure the Nextruder reference: standoff pattern, and the cable exits and lengths for each ClickMate connector.
   - Define the generic interface (Nextruder pattern plus PCB/printed-part mounting points) and a PCB envelope that fits both a Sovol Zero top-rail mount and a front-rail (Voron 2.4 / Trident) mount.
   - Fix the board outline, mounting holes and which edge each connector goes on.
2. **PCB layout and routing:** placement, routing, and all verification gates in the PCB rules.
3. **Printed PCB carrier/cover:**
   - Keep the ClickMate connectors accessible.
   - Provide outlets for the endstop, CAN + 24 V umbilical, 24 V aux fan, CAN termination jumper, and access to the BOOT/RESET buttons.
   - Securely clamp (strain-relieve) the 24 V and CAN cables.
4. **Sovol Zero mount:** small, simple CNC part(s) implementing the interface, plus an X-endstop.
5. **Part cooling:** around the Core One `5015` 5V blower.
6. **Fabrication outputs and documentation:** Gerbers, BOM/CPL, THT parts list, renders, README updates; later `config/`.

## Design guidance

- CAD generation conventions and tooling are in [`.agents/rules/cad.md`](.agents/rules/cad.md).
- PCB design, fabrication guidance and tooling are in [`.agents/rules/pcb_design.md`](.agents/rules/pcb_design.md).
