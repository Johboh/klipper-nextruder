"""Sovol Zero mount assembly: the two CNC plates and the hardware.

Imports the generated part STEPs (Nextruder frame) and adds the purchased
hardware as simple bodies (built in Sovol world, like the parts):

* 3x M3 male-female hex standoffs, 10 mm + 6 mm stud: the stud screws into the
  plate's tapped hole (it stands 1 mm out of the rear face), the female end
  takes the Nextruder's screws;
* Nextruder screws: 2x M3x25 through the heatsink fan's corner holes and the
  heatsink (head on the fan, Nextruder Y -15), 1x M3x12 low-head through the
  centre heatsink hole (fitted before the fan; head in the 3 mm gap);
* 4x M3x8 low-head (DIN 7984, head Ø5.5 x 2.0): plate front counterbores ->
  top bridge edge;
* 4x M3x8 countersunk (ISO 10642): top bridge countersinks -> MGN9H block;
* X limit switch: 2x M3x10 (stock switch, into the plate) or 2x M2x12 + M2 nuts
  (compact microswitch); both sets are listed, one is used.

Screw shanks are modelled at the thread's minor diameter so they do not
intersect the tapped holes (modelled at tap-drill size).

Writes ``Sovol_Zero_Mount_Assembly.step`` (Sovol world),
``renders/Sovol_Zero_Mount_Assembly.png`` (Nextruder frame) and
``Sovol_Zero_Mount_CNC_Nested.step``: both CNC plates flat on Z = 0, machining
face up, 6 mm apart, for one 5 mm blank (Op 1 of both parts).

Run the part scripts first, then: ``.venv\\Scripts\\python -X utf8 -m cad.sovol_zero.assembly``.
"""

from __future__ import annotations

from pathlib import Path

from OCP.BRepAdaptor import BRepAdaptor_Surface
from build123d import (Compound, Cone, Cylinder, GeomType, Plane, Pos, RegularPolygon, Rot, export_step, extrude,
                       import_step)

from cad import interface as nx
from cad.render import PART_COLORS, RenderPart, render_png
from cad.sovol_zero import sovol_zero as sz
from cad.sovol_zero.mount_top_bridge import HEAD_RECESS as BRIDGE_HEAD_RECESS
from cad.sovol_zero.mount_front_plate import JOINT_X, JOINT_Y, M3_CLEAR, MICROSWITCH_HOLES, STANDOFF_HOLES, SWITCH_HOLES

HERE = Path(__file__).resolve().parent
OUT_STEP = HERE / "Sovol_Zero_Mount_Assembly.step"
OUT_NESTED = HERE / "Sovol_Zero_Mount_CNC_Nested.step"
OUT_PNG = HERE / "renders" / "Sovol_Zero_Mount_Assembly.png"
OUT_NESTED_PNG = HERE / "renders" / "Sovol_Zero_Mount_CNC_Nested.png"

FRONT_PLATE = "Front plate"
TOP_BRIDGE = "Top bridge"
STANDOFFS = "Standoffs"
SCREWS = "M3x8 screws"
NEXTRUDER_SCREWS = "Nextruder screws"
SWITCH_SCREWS = "Switch M3x10"
MICRO_SCREWS = "M2x12 + nuts"
PARTS = (  # (label, STEP, colour)
    (FRONT_PLATE, HERE / "Sovol_Zero_Mount_Front_Plate.step", PART_COLORS["steel"]),
    (TOP_BRIDGE, HERE / "Sovol_Zero_Mount_Top_Bridge.step", PART_COLORS["blue"]),
)

STANDOFF_AF: float = 5.5
STANDOFF_BORE: tuple[float, float] = (2.5, 6.0)  # female thread (minor), depth
M3_HEAD: tuple[float, float] = (5.5, 2.0)        # DIN 7984 low head
M3_SHCS_HEAD: tuple[float, float] = (5.5, 3.0)   # ISO 4762
M3_MINOR: float = 2.4
M3_LENGTH: float = 8.0
BLOCK_SCREW: float = 8.0               # ISO 10642 M3x8 (length incl. head): 3 mm into the block
CSINK_HEAD: tuple[float, float] = (6.0, 1.5)   # ISO 10642 M3 head Ø (actual) x cone height
CSINK_SINK: float = BRIDGE_HEAD_RECESS[1]   # head top below the bridge top
NEXTRUDER_FAN_FRONT_Y: float = nx.HEATSINK_FAN_FRONT_Y  # head seat on the heatsink fan front face (-15.5; clears STEP face -15.495)
NEXTRUDER_LONG_SCREW: float = 25.0     # -> 5 mm into the standoff
HEATSINK_FRONT_Y: float = -1.5         # head seat of the centre screw
NEXTRUDER_CENTRE_SCREW: float = 12.0   # -> 5.5 mm into the standoff
SWITCH_SCREW: float = 10.0             # 6.4 switch + 3.6 into the plate
M2_HEAD: tuple[float, float] = (3.8, 2.0)
M2_MINOR: float = 1.6
M2_LENGTH: float = 12.0
M2_NUT: tuple[float, float] = (4.0, 1.6)  # AF, height


def _rod(d: float, start: tuple[float, float, float], axis: tuple[int, int, int], length: float):
    """Cylinder of diameter d from start along +/- a world axis."""

    x, y, z = start
    ax, ay, az = axis
    centre = Pos(x + ax * length / 2, y + ay * length / 2, z + az * length / 2)
    rot = Rot(90, 0, 0) if ay else (Rot(0, 90, 0) if ax else Rot(0, 0, 0))
    return centre * rot * Cylinder(d / 2, length)


def _screw(head: tuple[float, float], minor: float, length: float, under_head, axis):
    """Head + shank; under_head is the point under the head, axis points into the joint."""

    x, y, z = under_head
    ax, ay, az = axis
    return [_rod(head[0], (x - ax * head[1], y - ay * head[1], z - az * head[1]), axis, head[1]),
            _rod(minor, under_head, axis, length)]


def hardware_world() -> list[tuple[str, Compound]]:
    """Standoffs and screws in Sovol world."""

    rear, front = sz.MOUNT_PLATE_REAR_Z, sz.MOUNT_PLATE_FRONT_Z
    standoffs = []
    for x, y in STANDOFF_HOLES:              # stud into the plate, female end at the heatsink
        hexagon = extrude(Plane.XY.offset(front) * RegularPolygon(STANDOFF_AF / 2, 6, major_radius=False),
                          amount=nx.STANDOFF_LENGTH).moved(Pos(x, y, 0))
        bore = _rod(STANDOFF_BORE[0], (x, y, front + nx.STANDOFF_LENGTH), (0, 0, -1), STANDOFF_BORE[1])
        stud = _rod(M3_MINOR, (x, y, front), (0, 0, -1), nx.STANDOFF_STUD)
        standoffs.append((hexagon - bore) + stud)
    tip_z = sz.NEXTRUDER_TIP[2]
    nextruder = []
    for (x, y), (nz_x, _) in zip(STANDOFF_HOLES, nx.STANDOFF_HOLES):
        if nz_x > 20.0:                      # the two right holes: through the fan
            nextruder += _screw(M3_SHCS_HEAD, M3_MINOR, NEXTRUDER_LONG_SCREW, (x, y, tip_z - NEXTRUDER_FAN_FRONT_Y), (0, 0, -1))
        else:                                # centre hole, under the fan
            nextruder += _screw(M3_HEAD, M3_MINOR, NEXTRUDER_CENTRE_SCREW, (x, y, tip_z - HEATSINK_FRONT_Y), (0, 0, -1))
    screws = []
    cbore_floor = front - 2.2
    for x in JOINT_X:                        # plate front counterbore -> top bridge edge
        screws += _screw(M3_HEAD, M3_MINOR, M3_LENGTH, (x, JOINT_Y, cbore_floor), (0, 0, -1))
    head_top = sz.X_BLOCK_Y[1] + nx.MOUNT_PLATE_THICKNESS - CSINK_SINK
    for x, z in sz.X_BLOCK_HOLES:            # top bridge countersink -> MGN9H block (3 mm thread)
        head = Pos(x, head_top - CSINK_HEAD[1] / 2, z) * Rot(-90, 0, 0) * Cone(1.5, CSINK_HEAD[0] / 2, CSINK_HEAD[1])
        screws += [head, _rod(M3_MINOR, (x, head_top - CSINK_HEAD[1], z), (0, -1, 0), BLOCK_SCREW - CSINK_HEAD[1])]
    switch = []
    for x, y in SWITCH_HOLES:                # stock switch front -> plate (tapped)
        switch += _screw(M3_SHCS_HEAD, M3_MINOR, SWITCH_SCREW, (x, y, front + sz.X_SWITCH_THICKNESS), (0, 0, -1))
    micro = []
    for x, y in MICROSWITCH_HOLES:           # microswitch front -> nut behind the plate
        micro += _screw(M2_HEAD, M2_MINOR, M2_LENGTH, (x, y, front + sz.MICROSWITCH_THICKNESS), (0, 0, -1))
        nut = extrude(Plane.XY.offset(rear - M2_NUT[1]) * RegularPolygon(M2_NUT[0] / 2, 6, major_radius=False),
                      amount=M2_NUT[1]).moved(Pos(x, y, 0))
        micro.append(nut - _rod(M2_MINOR + 0.2, (x, y, rear - M2_NUT[1]), (0, 0, 1), M2_NUT[1]))
    return [(STANDOFFS, Compound(children=standoffs)), (NEXTRUDER_SCREWS, Compound(children=nextruder)),
            (SCREWS, Compound(children=screws)), (SWITCH_SCREWS, Compound(children=switch)),
            (MICRO_SCREWS, Compound(children=micro))]


def build() -> list[tuple[str, Compound, tuple[float, float, float]]]:
    """(label, shape in the Nextruder frame, colour) for every item of the mount."""

    to_nx = sz.nextruder_location().inverse()
    items = [(label, import_step(step), color) for label, step, color in PARTS]
    dark = (0.15, 0.15, 0.17)
    colors = {STANDOFFS: PART_COLORS["orange"], SCREWS: dark, NEXTRUDER_SCREWS: (0.35, 0.35, 0.40),
              SWITCH_SCREWS: (0.60, 0.15, 0.15), MICRO_SCREWS: (0.75, 0.60, 0.15)}
    items += [(label, shape.moved(to_nx), colors[label]) for label, shape in hardware_world()]
    return items


def _check_machining_face_up(part) -> None:
    """Op 1 cuts from +Z: every countersink and counterbore must open at the part's top face.

    (The bridge once went into the nested STEP upside down, its countersinks on the bed side.)
    """

    bb = part.bounding_box()
    top, mid = bb.max.Z, (bb.min.Z + bb.max.Z) / 2
    for f in part.faces():
        # vertical cones only: the edge holes' drill points lie on their side
        cone = f.geom_type == GeomType.CONE and abs(BRepAdaptor_Surface(f.wrapped).Cone().Axis().Direction().Z()) > 0.9
        bore = f.geom_type == GeomType.CYLINDER and f.radius > M3_CLEAR / 2 + 0.5 and f.bounding_box().size.Z < 4.9
        if (cone or bore) and f.bounding_box().min.Z < mid:
            raise AssertionError(f"{part.label}: a countersink / counterbore opens away from the machining face "
                                 f"(top at {f.bounding_box().max.Z:.2f}, part top {top:.2f})")


def nested() -> Compound:
    """Both CNC plates flat on Z = 0, machining face up (front plate: front face; bridge: top face)."""

    to_world = sz.nextruder_location()
    plate = import_step(PARTS[0][1]).moved(to_world)
    bridge = import_step(PARTS[1][1]).moved(to_world).moved(Rot(90, 0, 0))  # top face (+Y) -> +Z
    pb, bb = plate.bounding_box(), bridge.bounding_box()
    plate = plate.moved(Pos(-pb.min.X, -pb.min.Y, -pb.min.Z))
    bridge = bridge.moved(Pos(-bb.min.X, -bb.min.Y + pb.size.Y + 6.0, -bb.min.Z))
    plate.label, bridge.label = "Front plate", "Top bridge"
    for part in (plate, bridge):
        _check_machining_face_up(part)
    return Compound(children=[plate, bridge], label="Sovol_Zero_Mount_CNC_Nested")


def main() -> None:
    loc = sz.nextruder_location()
    items = build()
    children = []
    for label, shape, _ in items:
        placed = shape.moved(loc)
        placed.label = label
        children.append(placed)
    export_step(Compound(children=children, label="Sovol_Zero_Mount_Assembly"), str(OUT_STEP))
    lay = nested()
    export_step(lay, str(OUT_NESTED))
    lb = lay.bounding_box()            # before rendering: the render re-parents the children
    render_png([RenderPart(shape, color, label) for label, shape, color in items], OUT_PNG,
               title="Sovol Zero mount: 2x 5 mm CNC plates, standoffs, screws",
               views=(("Front-right", (1.0, -1.0, 0.8)), ("Front-left", (-1.0, -1.0, 0.8)),
                      ("Rear-left", (-1.0, 1.0, 0.8)), ("Left", (-1.0, 0.0, 0.0))))
    render_png([RenderPart(lay.children[0], PART_COLORS["steel"], "Front plate (front face up)"),
                RenderPart(lay.children[1], PART_COLORS["blue"], "Top bridge (top face up)")], OUT_NESTED_PNG,
               title="CNC nesting, Op 1 face up (X right, Y up)",
               views=(("Top", (0.0, -0.01, 1.0)), ("Isometric", (0.6, -0.8, 0.9))))
    print(f"wrote {OUT_STEP.name}, {OUT_NESTED.name} (blank >= {lb.size.X:.1f} x {lb.size.Y:.1f} mm), "
          f"{OUT_PNG.name} and {OUT_NESTED_PNG.name}")


if __name__ == "__main__":
    main()
