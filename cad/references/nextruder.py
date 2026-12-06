"""Loader for the Core One Nextruder reference in the Nextruder frame.

``core_one_nextruder_with_nozzle.step`` keeps Prusa's world placement
(X right, -Y front, Z up).  Its axes already match the Nextruder frame defined
in ``cad/interface.py``; only a translation moves the nozzle tip (on the
filament axis) to the origin.  The covers, Loveboard mount and head holder are
deliberately absent: this project designs its own.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Compound, Pos, import_step

NEXTRUDER_STEP = Path(__file__).resolve().parent / "core_one_nextruder_with_nozzle.step"

# Nozzle tip in the reference STEP: filament axis X = -2.94, Y = -58.40; tip Z = 305.76.
REFERENCE_NOZZLE_TIP: tuple[float, float, float] = (-2.94, -58.40, 305.76)


def load_nextruder(inlet_lift: float = 0.0) -> Compound:
    """Return the Nextruder reference in the Nextruder frame (nozzle tip at origin).

    ``inlet_lift`` raises the QMS push-fit filament inlet (the only solid reaching
    above Z 131) by that much, for a part clamped under it (the PCB holder ring).
    """

    tip = REFERENCE_NOZZLE_TIP
    nextruder = import_step(NEXTRUDER_STEP).moved(Pos(-tip[0], -tip[1], -tip[2]))
    if not inlet_lift:
        return nextruder
    solids = nextruder.solids()
    inlet = [s for s in solids if s.bounding_box().max.Z > 131.0]
    assert len(inlet) == 1, f"expected one inlet solid above Z 131, found {len(inlet)}"
    return Compound(children=[s.moved(Pos(0, 0, inlet_lift)) if s is inlet[0] else s for s in solids])
