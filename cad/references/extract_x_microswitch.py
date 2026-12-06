"""Extract the compact X limit microswitch (12.6 x 6.5 x 5.7 mm lever switch) from can-loveboard.

can-loveboard's ``cad/sovol_zero/assembly_example/Sovol_Zero_Nextruder_Assembly_Example.step``
(not in this repository) carries the switch, front-mounted on its Sovol mount
with 2x M2x12 and nuts: ``Microswitch_12p6x6p5_Body`` and
``Microswitch_12p6x6p5_Pins_And_Lever``.  This writes both solids to
``cad/references/x_microswitch_small.step`` in a frame that keeps the Sovol
axes (X right, Y up, Z toward the front) with the origin at the lower mounting
hole on the face that seats on the plate: the holes are at ``(0, 0)`` and
``(0, 6.5)``, the lever points to -X, the body is ``Z 0..5.7``.  It also writes
``renders/x_microswitch_small.png``.

Run: ``.venv\\Scripts\\python -X utf8 -m cad.references.extract_x_microswitch <assembly example STEP>``.
"""

from __future__ import annotations

import sys
from pathlib import Path

from build123d import Compound, Pos, export_step, import_step

from cad.preview import PreviewPart, render_preview

HERE = Path(__file__).resolve().parent
OUT_STEP = HERE / "x_microswitch_small.step"
OUT_PNG = HERE / "renders" / "x_microswitch_small.png"

# Pose in the can-loveboard example: lower hole (14.50, 159.25), seat face Z 367.82.
SOURCE_ORIGIN: tuple[float, float, float] = (14.50, 159.25, 367.82)
HOLE_PITCH: float = 6.5
LABELS: tuple[str, ...] = ("Microswitch_12p6x6p5_Body", "Microswitch_12p6x6p5_Pins_And_Lever")


def leaves(node):
    children = list(getattr(node, "children", []) or [])
    if not children:
        yield node
    for child in children:
        yield from leaves(child)


def main(source: str) -> None:
    root = import_step(source)
    to_local = Pos(*(-v for v in SOURCE_ORIGIN))
    keep = []
    for node in leaves(root):
        if node.label in LABELS:
            shape = Compound(children=[s.moved(to_local) for s in node.solids()], label=node.label)
            keep.append(shape)
    assert len(keep) == len(LABELS), [k.label for k in keep]
    export_step(Compound(children=keep, label="X_Microswitch_Small"), str(OUT_STEP))
    colors = ((0.15, 0.15, 0.17), (0.80, 0.65, 0.20))
    render_preview([PreviewPart(s, c, s.label) for s, c in zip(keep, colors)], OUT_PNG,
                   views=[("Front", (0.0, 0.0, 1.0)), ("Front-left", (-0.8, 0.45, 1.0)), ("Left", (-1.0, 0.0, 0.0))],
                   title="Compact X limit microswitch 12.6 x 6.5 x 5.7 mm (from can-loveboard)",
                   up=(0.0, 1.0, 0.0), tolerance=0.02)
    for s in keep:
        bb = s.bounding_box()
        print(f"{s.label}: X {bb.min.X:.2f}..{bb.max.X:.2f} Y {bb.min.Y:.2f}..{bb.max.Y:.2f} Z {bb.min.Z:.2f}..{bb.max.Z:.2f}")
    print(f"wrote {OUT_STEP.name} and {OUT_PNG.name}")


if __name__ == "__main__":
    main(sys.argv[1])
