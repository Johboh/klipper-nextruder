"""Part cooling close-ups: per blower, the Nextruder (hotend at ``interface.HOTEND_ANGLE``), the blower, the
printed part (its exported STEP) and its screws, in the Nextruder frame.

Writes ``renders/Part_Cooling_<blower>_Assembly.png`` (fast preview renderer, 3 views).  The clearances to the
mount, the X limit switch, the bed and the door are checked in the Sovol Zero integration
(``cad/verify_assembly.py``).

Run: ``.venv\\Scripts\\python -X utf8 -m cad.part_cooling.assembly``.
"""

from __future__ import annotations

from build123d import Compound, import_step

from cad import interface as nx
from cad.part_cooling import cooling
from cad.preview import PreviewPart, render_preview
from cad.references.blowers import BLOWERS
from cad.references.nextruder import load_nextruder

PART_COLOR = (0.95, 0.52, 0.12)
BLOWER_COLOR = (0.25, 0.27, 0.30)
SCREW_COLOR = (0.15, 0.15, 0.17)
NEXTRUDER_COLOR = (0.70, 0.72, 0.76)


def items(name: str) -> list[tuple[str, Compound, tuple[float, float, float]]]:
    """(label, shape, colour) of one variant, Nextruder frame; the Nextruder only below its motor."""

    b = BLOWERS[name]
    nextruder = load_nextruder(hotend_angle=nx.HOTEND_ANGLE, fan_screws=False)
    low = Compound(children=[s for s in nextruder.solids() if s.bounding_box().min.Z < nx.MOTOR_Z[0]])
    part = import_step(cooling.HERE / f"Part_Cooling_{name}.step")
    return [("Nextruder", low, NEXTRUDER_COLOR), (f"Blower {name}", cooling.blower(b), BLOWER_COLOR),
            (f"Part cooling {name}", part, PART_COLOR),
            (f"Cooling screws {name}", Compound(children=cooling.hardware(b)), SCREW_COLOR)]


def main() -> None:
    for name in BLOWERS:
        parts = [PreviewPart(shape, color, label) for label, shape, color in items(name)]
        out = cooling.HERE / "renders" / f"Part_Cooling_{name}_Assembly.png"
        render_preview(parts, out,
                       views=[("Front-left", (-0.8, -1.0, 0.5)), ("Left", (-1.0, 0.0, 0.0)),
                              ("From below, front-right", (0.6, -0.8, -1.0))],
                       title=f"Part cooling, {name} blower ({nx.BLOWER_GAP:g} mm in front of the heatsink fan)",
                       tolerance=0.2)
        print(f"wrote {out.name}")


if __name__ == "__main__":
    main()
