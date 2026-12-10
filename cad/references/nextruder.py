"""Loader for the Core One Nextruder reference in the Nextruder frame.

``core_one_nextruder_with_nozzle.step`` keeps Prusa's world placement
(X right, -Y front, Z up).  Its axes already match the Nextruder frame defined
in ``cad/interface.py``; only a translation moves the nozzle tip (on the
filament axis) to the origin.  The covers, Loveboard mount and head holder are
deliberately absent: this project designs its own.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Compound, Pos, Rot, import_step

NEXTRUDER_STEP = Path(__file__).resolve().parent / "core_one_nextruder_with_nozzle.step"

# Heatsink-anchored datum in the reference STEP: filament axis X = -2.94, Y = -58.40;
# Z = 305.76 (heatsink bottom at Z = 329.00 -> 23.24 in Nextruder frame; real nozzle tip
# in the updated STEP sits 24.83 mm below the heatsink bottom, at Z = -1.59 in Nextruder frame).
REFERENCE_NOZZLE_TIP: tuple[float, float, float] = (-2.94, -58.40, 305.76)


def load_nextruder(inlet_lift: float = 0.0, hotend_angle: float = 0.0, fan_screws: bool = True) -> Compound:
    """Return the Nextruder reference in the Nextruder frame (real nozzle tip at interface.NOZZLE_TIP_Z).

    ``inlet_lift`` raises the QMS push-fit filament inlet (the only solid reaching
    above Z 131) by that much, for a part clamped under it (the PCB holder ring).
    ``hotend_angle`` turns the heater block and nozzle (the solids below Z 20) about the
    filament axis, from +X toward +Y (``interface.HOTEND_ANGLE``).  ``fan_screws=False``
    drops the two screws in the heatsink fan's left corners (a part that replaces them,
    the part-cooling frame, brings its own).
    """

    tip = REFERENCE_NOZZLE_TIP
    nextruder = import_step(NEXTRUDER_STEP).moved(Pos(-tip[0], -tip[1], -tip[2]))
    if not (inlet_lift or hotend_angle or not fan_screws):
        return nextruder
    solids = nextruder.solids()
    inlet = [s for s in solids if s.bounding_box().max.Z > 131.0]
    assert len(inlet) == 1, f"expected one inlet solid above Z 131, found {len(inlet)}"
    hotend = [s for s in solids if s.bounding_box().max.Z < 20.0]
    assert len(hotend) >= 2, f"expected the heater block and nozzle below Z 20, found {len(hotend)}"

    def left_fan_screw(s):
        bb = s.bounding_box()
        return abs(bb.min.Y + 18.5) < 0.05 and abs((bb.min.X + bb.max.X) / 2 + 4.0) < 0.05 and bb.max.Y < 3.0

    dropped = [s for s in solids if left_fan_screw(s)]
    assert fan_screws or len(dropped) == 2, f"expected the 2 left fan screws, found {len(dropped)}"
    out = []
    for s in solids:
        if s is inlet[0]:
            s = s.moved(Pos(0, 0, inlet_lift))
        elif any(s is h for h in hotend):
            s = s.moved(Rot(0, 0, hotend_angle))
        elif not fan_screws and any(s is d for d in dropped):
            continue
        out.append(s)
    return Compound(children=out)
