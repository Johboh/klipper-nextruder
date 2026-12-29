"""Loader for the klipper-nextruder v2 board STEP in the Nextruder frame.

``hardware/v2/bom/klipper-nextruder_v2.step`` is written by
``kicad-cli pcb export step --subst-models --no-dnp`` (no tracks, to keep the
file small).  KiCad places the board at its page coordinates with y flipped
(STEP y = -kicad y) and B.Cu at z = 0, F.Cu at z = 1.6.  In the Nextruder frame
the board stands vertical with F.Cu facing the rear (B.Cu toward the motor), so
X is mirrored: ``X = 141 - x``, ``Y = PCB_BCU_Y + z``, ``Z = 228.59 + y`` (see
``cad/interface.py``).
"""

from __future__ import annotations

from pathlib import Path

from build123d import Compound, import_step

from cad import interface as nx
from cad.common import matrix_location

PCB_STEP = Path(__file__).resolve().parents[2] / "hardware" / "v2" / "bom" / "klipper-nextruder_v2.step"


def pcb_location():
    """Location mapping KiCad STEP coordinates to the Nextruder frame."""

    ox, oy = nx.KICAD_ORIGIN
    return matrix_location(((-1, 0, 0), (0, 0, 1), (0, 1, 0)), (ox, nx.PCB_BCU_Y, oy))


def load_pcb() -> Compound:
    """Return the populated board in the Nextruder frame."""

    return import_step(PCB_STEP).moved(pcb_location())
