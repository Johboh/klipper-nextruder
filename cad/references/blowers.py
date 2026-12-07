"""Part-cooling blower references, each mapped into one common blower frame.

* ``core_one_5020_blower_fan.step``: Prusa's Core One blower, 50 x 50 x 20 mm
  (Prusa's own head assembly calls it ``5020_fan``), kept in Prusa's head frame
  (tilted 25°).
* ``xl_plus_5015_blower_fan.step``: a 50 x 50 x 15 mm 5015 radial blower, the size the
  Prusa XL+ part-cooling cover holds (``Radial-Cooling-Fan-5015-DC12V``, the same
  model as can-loveboard's ``Blower_5015.step``).

Blower frame (both): origin on the impeller axis in the back face (the face
without the intake opening); +Z toward the intake; +Y along the outlet; X = Y x Z.
Both housings put their outlet beside the axis toward +X, with the long straight
outlet wall on the outer (+X) side and the scroll on the inner side; their two
mounting ears are diagonal, at about (23, -20) and (-20, 18).

Run: ``.venv\\Scripts\\python -X utf8 -m cad.references.blowers`` (renders both into
``references/renders``).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from build123d import Compound, import_step

from cad.common import matrix_location

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Blower:
    name: str
    step: Path
    thickness: float                                   # back face to intake face (Z)
    outlet_x: tuple[float, float]                      # outlet's outer walls: scroll side, straight side
    outlet_mouth_y: float                              # mouth plane
    ears: tuple[tuple[float, float], ...]              # ear holes (X, Y); the ears are tubes through the full thickness
    ear_d: float
    matrix: tuple[tuple[float, float, float], ...]     # STEP -> blower frame
    translation: tuple[float, float, float]

    def location(self):
        return matrix_location(self.matrix, self.translation)

    def load(self) -> Compound:
        """The blower in the blower frame."""

        return import_step(self.step).moved(self.location())


def _core_one_frame():
    """Prusa's head frame -> blower frame for the 5020: axis a (exact from the ear-hole axes), the outlet's
    side-wall normal u, the impeller axis at local (u, v) = (23.53, 24.41) from the housing circles, the
    back face at a = 151.948 (planar faces)."""

    a = np.array([8e-05, -0.90631, 0.42262])
    a /= np.linalg.norm(a)
    u = np.array([0.9931, -0.0497, -0.1067])
    u -= u.dot(a) * a
    u /= np.linalg.norm(u)
    v = np.cross(a, u)
    o = np.array([-24.07, 16.93, 348.09])              # local origin the housing circles were measured from
    axis = o + 23.53 * u + 24.41 * v
    origin = axis + (151.948 - axis @ a) * a           # in the back face
    rot = np.vstack([u, -v, -a])                       # X = u, Y = outlet (-v), Z = intake (-a)
    t = -rot @ origin
    return tuple(tuple(float(x) for x in row) for row in rot), tuple(float(x) for x in t)


_M5020, _T5020 = _core_one_frame()

# Measured in the blower frame (sections 1 mm inside the mouth, ear-hole cylinders).
BLOWER_5020 = Blower(
    name="5020", step=HERE / "core_one_5020_blower_fan.step", thickness=20.0,
    outlet_x=(0.5, 26.5), outlet_mouth_y=24.5,
    ears=((23.0, -20.5), (-20.0, 18.0)), ear_d=4.0,
    matrix=_M5020, translation=_T5020)

# The 5015 STEP: axis Y (back face Y 0, intake Y 15), outlet toward +Z at X -27.5..-7.5.
BLOWER_5015 = Blower(
    name="5015", step=HERE / "xl_plus_5015_blower_fan.step", thickness=15.0,
    outlet_x=(7.5, 27.5), outlet_mouth_y=25.4,
    ears=((23.0, -20.0), (-20.0, 18.0)), ear_d=4.5,
    matrix=((-1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0)), translation=(0.0, 0.0, 0.0))

BLOWERS: dict[str, Blower] = {b.name: b for b in (BLOWER_5020, BLOWER_5015)}


def main() -> None:
    from cad.render import RenderPart, render_png

    for b in BLOWERS.values():
        shape = b.load()
        bb = shape.bounding_box()
        print(f"{b.name}: X {bb.min.X:.2f}..{bb.max.X:.2f} Y {bb.min.Y:.2f}..{bb.max.Y:.2f} Z {bb.min.Z:.2f}..{bb.max.Z:.2f}")
        render_png([RenderPart(shape, (0.45, 0.45, 0.48), b.step.stem)], HERE / "renders" / f"{b.step.stem}.png",
                   title=f"{b.step.stem} (blower frame: +Z intake, +Y outlet)", legend=False)


if __name__ == "__main__":
    main()
