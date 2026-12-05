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


def load_nextruder() -> Compound:
    """Return the Nextruder reference in the Nextruder frame (nozzle tip at origin)."""

    tip = REFERENCE_NOZZLE_TIP
    return import_step(NEXTRUDER_STEP).moved(Pos(-tip[0], -tip[1], -tip[2]))
