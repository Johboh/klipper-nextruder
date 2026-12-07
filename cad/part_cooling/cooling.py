"""Part cooling: one printed part per blower, holding the blower in front of the heatsink fan and ducting
its air to a C-ring round the nozzle (generic, Nextruder frame).

Two variants share this builder (``part_cooling_5020.py``, ``part_cooling_5015.py``), one per blower in
``cad/references/blowers.py``.  Both put the blower BLOWER_GAP (8.5 mm) in front of the 40 mm heatsink
fan, intake forward, outlet down: the heatsink fan draws its air through that gap from all four sides.

* **Frame:** a 2.5 mm web against the blower's back with three posts to the heatsink fan's corners: the
  two left fan screws (M3x18) become M3x20 and the upper-right Nextruder mount screw (M3x25) becomes
  M3x30, each with its head sunk in its post so the tip ends where it did.  The blower's two ears
  (tubes through its full thickness) take M3 low-head screws from the front into blind holes in two
  bosses; the lower-right ear's boss stands on a leg from the floor.
* **Duct:** the outlet drops into a collar (skirts round three sides; short on the scroll side) over a
  plenum at the front-left of the nozzle; its front-bottom chamfer and roof (both 45°) turn the air back
  into a C-ring round the nozzle at Z 3.5..17.5.  The ring is open toward the heater block
  (``interface.HOTEND_ANGLE``, rear-right) and stops short of the X limit switch (rear-left).  It blows
  DOWN through one slot in its floor (20° off vertical, toward the axis), onto the print round the nozzle,
  not onto the nozzle.

Print floor-down (the ring's bottom on the bed), in ASA, ABS, PC or PCCF (it sits 3.2 mm from the heater
block's sock): the ring and plenum roofs are 45° V-roofs, posts and bosses stand on 45° wedges, the upper
frame rises at 45° from the left column; the slot's faces lean 20° and the vanes stand on the bed.  No
supports.
"""

from __future__ import annotations

import math
from pathlib import Path

from build123d import Axis, Box, Cylinder, Plane, Polygon, Pos, Rot, extrude, import_step, revolve

from cad import interface as nx
from cad.common import matrix_location
from cad.references.blowers import BLOWERS, Blower

HERE = Path(__file__).resolve().parent

# --- blower placement (Nextruder frame) --------------------------------------------------------------
BLOWER_AXIS_XZ: tuple[float, float] = (12.0, 42.0)   # on the heatsink fan's centre line; 3.2 mm below its
#                                                      centre so the upper-left ear's boss clears the motor cover
BLOWER_BACK_Y: float = nx.HEATSINK_FAN_FRONT_Y - nx.BLOWER_GAP     # -24.0

# --- duct ----------------------------------------------------------------------------------------------
WALL: float = 1.2
FLOOR_Z: float = 3.5               # bed at full lift: 2.1 mm above the tip
RING_R: tuple[float, float] = (13.0, 21.0)      # inner wall's inner face, outer wall's outer face
RING_WALL_TOP_Z: float = 13.5                   # where the 45° V-roof starts
RING_ARC: tuple[float, float] = (172.0, 345.0)  # degrees from +X toward +Y: open from -15° to 172°
RING_CHAMFER: float = 3.0                       # 45° on the outer bottom edge: funnels the channel into the slot
# The outlet: one slot through the ring's floor along the inner wall, opening DOWNWARD as Prusa's MK4 / XL
# shrouds do, so the air lands on the print round the nozzle (about 13..15 mm out) and not on the nozzle or
# the heater block.  Its two faces are parallel, OUTLET_ANGLE below horizontal (leaning toward the filament
# axis); the inner one meets the inner wall's channel face at the floor's top.  The inner wall stands on the
# bed beside it.
OUTLET_ANGLE: float = 70.0
OUTLET_GAP: float = 3.0
VANE: float = 1.0                               # vanes across the slot tie the inner wall to the floor
VANE_PITCH: float = 30.0                        # degrees, at most
PLENUM_REAR_Y: float = -6.0                     # the plenum box reaches back to here (cut round the ring)
PLENUM_CHAMFER: float = 0.6                     # front-bottom 45° chamfer, as a share of the blower thickness
COLLAR_CLEAR: float = 0.3
SKIRT: float = 5.0                              # over the blower's flat faces and the straight outlet wall
SKIRT_SCROLL: float = 1.0                       # on the scroll side the housing curves away at once

# --- frame -----------------------------------------------------------------------------------------------
WEB: float = 2.5                                # against the blower's back, Y BLOWER_BACK_Y .. + WEB
POST: float = 8.0
M3_CLEAR: float = 3.4
M3_SELF_TAP: float = 2.7
CBORE_D: float = 6.2
M3_HEAD: tuple[float, float] = (5.5, 3.0)       # ISO 4762
M3_LOW_HEAD: tuple[float, float] = (5.5, 2.0)   # DIN 7984, the blower ear screws
# (X, Z, fan face Y, screw length): stock M3x18 -> M3x20, M3x25 -> M3x30, tips where they were
POSTS: tuple[tuple[float, float, float, float, float], ...] = (
    (-4.0, 29.24, nx.HEATSINK_FAN_FRONT_Y, 20.0, 2.5),
    (-4.0, 61.24, nx.HEATSINK_FAN_FRONT_Y, 20.0, 2.5),
    (28.0, 61.24, nx.HEATSINK_FAN_FRONT_Y, 30.0, 10.0),
)
EAR_BOSS_D: float = 6.5
EAR_BOSS_DEPTH: tuple[float, float] = (7.5, 5.0)   # upper-left (clear of the fan lug), lower-right (1 mm
#                                                   in front of the Nextruder's lower-right M3x25 head)
EAR_SCREW_ENGAGE: float = 5.0
LEG_X: tuple[float, float] = (28.0, 36.0)
BAR_HEIGHT: float = 6.0


def blower_location(b: Blower):
    """The blower's STEP -> its place in the Nextruder frame: back face at BLOWER_BACK_Y, intake toward -Y,
    outlet down (blower X -> -X, Y -> -Z, Z -> -Y)."""

    xa, za = BLOWER_AXIS_XZ
    place = matrix_location(((-1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, -1.0, 0.0)), (xa, BLOWER_BACK_Y, za))
    return place * b.location()


def _nx(b: Blower, x: float, y: float) -> tuple[float, float]:
    """Blower-frame (X, Y) -> Nextruder (X, Z)."""

    xa, za = BLOWER_AXIS_XZ
    return xa - x, za - y


def outlet(b: Blower) -> tuple[float, float, float, float, float]:
    """(X0, X1, Y0, Y1, mouth Z) of the outlet's outer walls; X1 is the scroll side."""

    x0, _ = _nx(b, b.outlet_x[1], 0.0)
    x1, _ = _nx(b, b.outlet_x[0], 0.0)
    _, mouth = _nx(b, 0.0, b.outlet_mouth_y)
    return x0, x1, BLOWER_BACK_Y - b.thickness, BLOWER_BACK_Y, mouth


def ears(b: Blower) -> list[tuple[float, float]]:
    """Ear holes (X, Z), upper-left first."""

    return sorted((_nx(b, x, y) for x, y in b.ears), key=lambda p: -p[1])


def _box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def _half_space(p: tuple[float, float, float], n: tuple[float, float, float]):
    """Everything on the side of the plane through p that n points to."""

    big = 400.0
    return Plane(origin=p, z_dir=n) * Pos(0, 0, big / 2) * Box(big, big, big)


def _outlet_lines():
    """The outlet slot's faces in the ring's (r, z) profile: r on the inner face and on the outer face at z."""

    t = math.tan(math.radians(OUTLET_ANGLE))
    ri, z0 = RING_R[0] + WALL, FLOOR_Z + WALL

    def inner(z):
        return ri + (z - z0) / t

    def outer(z):
        return inner(z) + OUTLET_GAP / math.sin(math.radians(OUTLET_ANGLE))

    return inner, outer


def _revolve(points, a0: float, a1: float):
    return Rot(0, 0, a0) * revolve(Plane.XZ * Polygon(*points, align=None), Axis.Z, a1 - a0)


def _ring_profiles():
    """(outer, channel, slot) (r, z) outlines.  Outer: floor, 45° chamfer, outer wall, V-roof, inner wall down to
    the floor.  Channel: the same WALL inside.  Slot: between the two outlet faces, from under the floor up into
    the channel."""

    r0, r1 = RING_R
    ri, ro = r0 + WALL, r1 - WALL
    top, mid, ch, s2 = RING_WALL_TOP_Z, (r0 + r1) / 2, RING_CHAMFER, math.sqrt(2.0)
    outer = [(r0, FLOOR_Z), (r1 - ch, FLOOR_Z), (r1, FLOOR_Z + ch), (r1, top), (mid, top + (r1 - r0) / 2), (r0, top)]
    z0 = FLOOR_Z + WALL
    k = r1 - FLOOR_Z - ch - WALL * s2                  # the channel's chamfer: r - z = k
    top_in = top - WALL * (s2 - 1.0)
    channel = [(ri, z0), (k + z0, z0), (ro, ro - k), (ro, top_in), (mid, top + (r1 - r0) / 2 - WALL * s2), (ri, top_in)]
    inner, outer_face = _outlet_lines()
    z_in = z0 + 0.6                                    # into the channel
    assert outer_face(z_in) < k + z_in - 0.3, "the slot must open inside the channel's chamfer"
    assert inner(FLOOR_Z) > r0 + 0.6, "the inner wall must keep 0.6 mm at the bed"
    slot = [(inner(FLOOR_Z - 1.0), FLOOR_Z - 1.0), (outer_face(FLOOR_Z - 1.0), FLOOR_Z - 1.0),
            (outer_face(z_in), z_in), (inner(z_in), z_in)]
    return outer, channel, slot


def _ring_arc_inside():
    """The channel's arc: the end caps are WALL thick at the inner wall."""

    da = math.degrees(WALL / (RING_R[0] + WALL))
    return RING_ARC[0] + da, RING_ARC[1] - da


def _ring():
    outer, _, _ = _ring_profiles()
    return _revolve(outer, *RING_ARC)


def _ring_inside():
    _, channel, slot = _ring_profiles()
    a0, a1 = _ring_arc_inside()
    return _revolve(channel, a0, a1) + _revolve(slot, a0, a1)


def _vanes():
    """Thin plates across the outlet slot, standing on the bed, from the inner wall to the floor."""

    inner, outer = _outlet_lines()
    z1 = FLOOR_Z + WALL + 0.4
    pts = [(inner(FLOOR_Z) - 0.2, FLOOR_Z), (outer(FLOOR_Z) + 0.2, FLOOR_Z), (outer(z1) + 0.2, z1), (inner(z1) - 0.2, z1)]
    vane = extrude(Plane.XZ * Polygon(*pts, align=None), amount=VANE / 2, both=True)
    a0, a1 = _ring_arc_inside()
    n = math.ceil((a1 - a0) / VANE_PITCH)
    return [Rot(0, 0, a0 + (i + 0.5) * (a1 - a0) / n) * vane for i in range(n)]


def _plenum(b: Blower, inner: bool):
    """The plenum from the outlet's collar down and back into the ring's outer wall: outside (with the collar's
    skirts) or its inside.  The air turns through two 45° faces, the front-bottom chamfer and the roof."""

    x0, x1, y0, _, mouth = outlet(b)
    g = -WALL if inner else 0.0
    s2 = math.sqrt(2.0)
    c = COLLAR_CLEAR + WALL + g
    box = _box(x0 - c, x1 + c, y0 - c, PLENUM_REAR_Y + g, FLOOR_Z - g, mouth + SKIRT + 1.0)
    roof = _half_space((0, BLOWER_BACK_Y + COLLAR_CLEAR + WALL, mouth + g * s2), (0, 1, 1))
    front_y = y0 - COLLAR_CLEAR - WALL
    k = PLENUM_CHAMFER * b.thickness - g * s2
    chamfer = _half_space((0, front_y, FLOOR_Z + k), (0, -1, -1))
    # outside: stops in the ring's floor, clear of the slot (r <= RING_R[0] + WALL + 0.5); inside: opens into the
    # channel over its full width, no ridge left at the outer wall's chamfer (no face shared with the ring)
    ring = Cylinder(RING_R[0] + WALL + (1.1 if inner else 0.8), 200.0)
    body = box - roof - chamfer - ring
    return body if inner else body - _collar_trim(b)


def _collar_cut(b: Blower):
    """Room for the outlet's walls: from just under the mouth up through the skirts."""

    x0, x1, y0, y1, mouth = outlet(b)
    c = COLLAR_CLEAR
    return _box(x0 - c, x1 + c, y0 - c, y1 + c, mouth - 0.5, mouth + SKIRT + 0.01)


def _collar_trim(b: Blower):
    """Material above the skirts: everything over mouth + SKIRT, and over mouth + SKIRT_SCROLL past the
    outlet's scroll-side wall (the housing curves away there)."""

    x0, x1, y0, y1, mouth = outlet(b)
    top = _box(-200, 200, -200, BLOWER_BACK_Y + COLLAR_CLEAR + WALL - 0.01, mouth + SKIRT, 200)
    scroll = _box(x1 + COLLAR_CLEAR - 0.01, 200, -200, BLOWER_BACK_Y + COLLAR_CLEAR + WALL - 0.01,
                  mouth + SKIRT_SCROLL, 200)
    return top + scroll


def _web(points: list[tuple[float, float]]):
    """A web plate behind the blower: (X, Z) outline, Y BLOWER_BACK_Y .. + WEB."""

    return extrude(Plane.XZ.offset(-(BLOWER_BACK_Y + WEB)) * Polygon(*points, align=None), amount=WEB,
                   dir=(0, -1, 0))


def _wedge(x: float, z: float, half: float, y1: float):
    """A square post (2 * half) from the web's front face to y1, its underside a 45° wedge down to the web."""

    y0 = BLOWER_BACK_Y
    drop = y1 - y0
    pts = [(y0, z + half), (y1, z + half), (y1, z - half), (y0, z - half - drop)]
    return extrude(Plane.YZ.offset(x - half) * Polygon(*pts, align=None), amount=2 * half, dir=(1, 0, 0))


def _along_y(x: float, z: float, d: float, y0: float, y1: float):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, abs(y1 - y0))


def frame_web(b: Blower):
    """The frame's web plates, each standing on the floor or rising at 45° from something that does: a
    column under each post line (left on the plenum, right on the leg), a 45° diagonal between the
    lower-left and upper-right posts, the upper-left ear's gusset, the lower-right ear's leg and the floor
    bar from the plenum out to it."""

    (ax, az), (bx, bz) = ears(b)
    _, x1, _, _, _ = outlet(b)
    (lx, lz, *_), (_, uz, *_), (rx, rz, *_) = POSTS
    h = POST / 2
    r = EAR_BOSS_D / 2
    d = 2.0 / math.sqrt(2.0)                      # diagonal: 4 mm wide
    gusset_bottom = az - r - EAR_BOSS_DEPTH[0]    # under the boss's wedge
    col_left = lx - h
    return [
        _web([(lx - h, FLOOR_Z), (lx + h, FLOOR_Z), (lx + h, uz + h), (lx - h, uz + h)]),          # left column
        _web([(rx - h, FLOOR_Z), (rx + h, FLOOR_Z), (rx + h, rz + h), (rx - h, rz + h)]),          # right column
        _web([(lx + d, lz - d), (rx + d, rz - d), (rx - d, rz + d), (lx - d, lz + d)]),              # diagonal
        # upper-left ear gusset: its underside falls at 45° from under the boss to the left column
        _web([(col_left, gusset_bottom - (col_left - (ax - r))), (col_left + 0.5, gusset_bottom - (col_left - (ax - r))),
              (col_left + 0.5, az + r), (ax - r, az + r), (ax - r, gusset_bottom)]),
        _web([(LEG_X[0], FLOOR_Z), (LEG_X[1], FLOOR_Z), (LEG_X[1], bz + r), (LEG_X[0], bz + r)]),  # leg
        _web([(x1, FLOOR_Z), (LEG_X[0] + 0.5, FLOOR_Z), (LEG_X[0] + 0.5, FLOOR_Z + BAR_HEIGHT),
              (x1, FLOOR_Z + BAR_HEIGHT)]),                                                         # floor bar
    ]


def build(b: Blower):
    """The part in the Nextruder frame."""

    part = _ring() + _plenum(b, inner=False)
    for w in frame_web(b):
        part += w
    for x, z, face_y, *_ in POSTS:
        part += _wedge(x, z, POST / 2, face_y)
    (ax, az), (bx, bz) = ears(b)
    for (x, z), depth in zip(((ax, az), (bx, bz)), EAR_BOSS_DEPTH):
        part += _wedge(x, z, EAR_BOSS_D / 2, BLOWER_BACK_Y + depth)
    part -= _ring_inside() + _plenum(b, inner=True) + _collar_cut(b)
    for v in _vanes():
        part += v
    for x, z, face_y, length, tip_y in POSTS:
        seat = tip_y - length
        part -= _along_y(x, z, M3_CLEAR, BLOWER_BACK_Y - 0.1, face_y + 0.1)
        part -= _along_y(x, z, CBORE_D, BLOWER_BACK_Y - 0.1, seat)
    for (x, z), depth in zip(((ax, az), (bx, bz)), EAR_BOSS_DEPTH):
        part -= _along_y(x, z, M3_SELF_TAP, BLOWER_BACK_Y - 0.1, BLOWER_BACK_Y + depth + 0.1)
    return part


def ear_screw_length(b: Blower) -> float:
    return b.thickness + EAR_SCREW_ENGAGE


def hardware(b: Blower) -> list:
    """Screws in the Nextruder frame: the three post screws and the two ear screws (minor Ø 2.4)."""

    def screw(head, length, x, z, under_y):
        hd, hh = head
        return [_along_y(x, z, hd, under_y - hh, under_y), _along_y(x, z, 2.4, under_y, under_y + length)]

    out = []
    for x, z, _, length, tip_y in POSTS:
        out += screw(M3_HEAD, length, x, z, tip_y - length)
    for x, z in ears(b):
        out += screw(M3_LOW_HEAD, ear_screw_length(b), x, z, BLOWER_BACK_Y - b.thickness)
    return out


def blower(b: Blower):
    """The blower in the Nextruder frame."""

    return import_step(b.step).moved(blower_location(b))


def variant(name: str) -> Blower:
    return BLOWERS[name]


def front_y(b: Blower) -> float:
    """The frontmost point of the assembly: the ear screws' heads on the blower's intake face."""

    return BLOWER_BACK_Y - b.thickness - M3_LOW_HEAD[1]


def _boxes_meet(a, b) -> bool:
    return all(getattr(a.min, k) <= getattr(b.max, k) and getattr(b.min, k) <= getattr(a.max, k) for k in "XYZ")


def report(b: Blower, part) -> str:
    """Mass, extent and the clearances that matter here: one solid, nothing in the blower or the Nextruder, the
    heater block with its sock (the X limit switch and the mount: ``verify_assembly``)."""

    from cad.references.nextruder import load_nextruder

    solids = part.solids()
    if len(solids) != 1:
        raise ValueError(f"{len(solids)} solids, expected 1")
    bb = part.bounding_box()
    nextruder = load_nextruder(hotend_angle=nx.HOTEND_ANGLE, fan_screws=False).solids()
    hotend = [s for s in nextruder if s.bounding_box().max.Z < 20.0]
    near = [s for s in nextruder if s.bounding_box().max.Z >= 20.0 and _boxes_meet(s.bounding_box(), bb)]
    for s in near + [blower(b)]:
        common = part & s
        if common is not None and common.volume > 1e-3:
            sb = s.bounding_box()
            raise ValueError(f"part overlaps a solid at X {sb.min.X:.1f}..{sb.max.X:.1f} Y {sb.min.Y:.1f}..{sb.max.Y:.1f} "
                             f"Z {sb.min.Z:.1f}..{sb.max.Z:.1f} by {common.volume:.3f} mm3")
    block = min(part.distance_to(s) for s in hotend)
    return (f"Part_Cooling_{b.name}: {part.volume:.0f} mm3 ({part.volume * 1.07e-3:.1f} g ASA), "
            f"X {bb.min.X:.1f}..{bb.max.X:.1f} Y {bb.min.Y:.1f}..{bb.max.Y:.1f} Z {bb.min.Z:.1f}..{bb.max.Z:.1f}; "
            f"{block:.2f} mm to the heater block ({block - nx.HEATER_SOCK:.2f} with its sock); "
            f"front (ear screw heads) Y {front_y(b):.1f}")
