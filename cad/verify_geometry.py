"""Compare two STEP files geometrically.

The authoritative check is a zero-volume residual for both boolean
directions (A - B and B - A), together with equal volume and bounding box.
Face count is reported for information only: the legacy CAD contains many
extra coplanar split faces, so a different face count is not a geometry
difference.  The check is used to prove that a generated build123d part is
the same geometry as the legacy STEP it replaces.

Usage:
    .venv/Scripts/python cad/verify_geometry.py <generated.step> <reference.step>
"""

from __future__ import annotations

import sys
from pathlib import Path

from build123d import import_step
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps


def volume(shape) -> float:
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, props)
    return props.Mass()


def bbox(shape) -> tuple[float, ...]:
    box = shape.bounding_box()
    return (box.min.X, box.min.Y, box.min.Z, box.max.X, box.max.Y, box.max.Z)


def cut_volume(a, b) -> float:
    result = BRepAlgoAPI_Cut(a.wrapped, b.wrapped).Shape()
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(result, props)
    return props.Mass()


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2

    generated_path, reference_path = (Path(arg) for arg in sys.argv[1:])
    generated = import_step(generated_path)
    reference = import_step(reference_path)

    va, vb = volume(generated), volume(reference)
    ba, bb = bbox(generated), bbox(reference)
    fa, fb = len(generated.faces()), len(reference.faces())
    ca, cb = cut_volume(generated, reference), cut_volume(reference, generated)

    volume_ok = abs(va - vb) <= max(1e-6, 1e-9 * abs(vb))
    bbox_ok = all(abs(x - y) <= 1e-4 for x, y in zip(ba, bb))
    cut_ok = ca <= 1e-6 and cb <= 1e-6

    print(f"generated: {generated_path}")
    print(f"reference: {reference_path}")
    print(f"  volume    {va:.6f} vs {vb:.6f}  (delta {va - vb:+.3e})  {'OK' if volume_ok else 'FAIL'}")
    print(f"  bbox      {tuple(round(v, 4) for v in ba)} vs {tuple(round(v, 4) for v in bb)}  {'OK' if bbox_ok else 'FAIL'}")
    print(f"  faces     {fa} vs {fb}  (informational)")
    print(f"  cut A-B   {ca:.3e} mm^3")
    print(f"  cut B-A   {cb:.3e} mm^3  {'OK' if cut_ok else 'FAIL'}")

    return 0 if (volume_ok and bbox_ok and cut_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
