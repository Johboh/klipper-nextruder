# Klipper Nextruder

This project is a variant of [`C:\stuff\sources\github\johboh\can-loveboard`](https://github.com/Johboh/can-loveboard), but it is not restricted to the existing Loveboard PCB format or outline. We will design a PCB and print custom parts to fit it, while retaining the Prusa ClickMate connectors used by the stock Core One Nextruder. This lets an existing Core One Nextruder be used with a new PCB and custom printed parts.

The PCB outline and size have not been defined yet. Mechanical mounting constraints and component placement must be established before the board outline is fixed.

## To do

- Define generic mounting constraints for common Voron models, including Trident and 2.4, and for the Sovol Zero.
- Based on those constraints, determine PCB placement and size limits. Design printed parts to mount and cover the PCB while:
  - Preserving access to the existing Loveboard connectors.
  - Providing outlets for new endstop, CAN, 24 V, 24 V fan, and jumper connections.
  - Securely clamping the 24 V and CAN cables.
- Design a mount for the Sovol Zero.
- Design part cooling around the existing Core One 5 V 5015 fan.

## Design guidance

- CAD generation conventions are in [`.agents/rules/cad.md`](.agents/rules/cad.md).
- PCB design and fabrication guidance is in [`.agents/rules/pcb_design.md`](.agents/rules/pcb_design.md). These rules do not prescribe a PCB outline, dimensions, stackup, or connector placement; those remain to be determined for this design.
