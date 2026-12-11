"""Part cooling: one printed part per blower, holding the blower in front of the heatsink fan and ducting
its air through a smooth lofted chute into a tapered crescent shroud round the nozzle (generic, Nextruder frame).

Two variants share this builder (``part_cooling_5020.py``, ``part_cooling_5015.py``), one per blower in
``cad/references/blowers.py``.  Both place the blower ``interface.BLOWER_GAP`` (7.0 mm) in front of the
40 mm heatsink fan, intake forward, outlet straight down and centred on the nozzle (``X = 0``): the
heatsink fan draws through the open 4-sided gap (left edge and Nextruder thumbscrews uncovered).

* **Frame:** a 2.5 mm truss behind the blower with three posts to the heatsink fan's corners: the two left
  fan screws (M3x18) become M3x20 and the upper-right Nextruder mount screw (M3x25) becomes M3x30 (all
  standard ISO 4762 socket heads, sunk in counterbored posts below the blower back face).  Both blower
  ears take standard ISO 4762 M3 screws from the intake side into captive DIN 562 thin M3 square nuts
  seated in 3.0 mm bosses (clearing the motor cover and the lower-right Nextruder screw head).
* **Duct:** the raised outlet (Z ~ 21–22 mm) feeds a smooth multi-station lofted chute (zero 90° bends,
  <= 43° overhang) over an offset teardrop flow splitter (shifted toward the blower's high-velocity outer
  wall to balance left/right mass flow) into a tapered volute crescent wrapping left, front and right of
  the nozzle.  A continuous converging inner-rim slot (42° floor ramp, 48° upper nozzle wall; narrower at
  the front entry, wider toward the tips) directs airflow downward onto the print below the nozzle tip
  without grazing the nozzle or heater block.  Five radial guide vanes keep inner-lip bridges <= 5.1 mm.

Print floor-down (Z = ``FLOOR_Z`` flat on the bed) in ASA, ABS, PC or PCCF, no supports: 45° V-roof,
42° upper nozzle overhang, <= 43° chute loft, 45° wedges and trusses.
"""

from __future__ import annotations

import math
from pathlib import Path

from build123d import (
    Box,
    BuildSketch,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Polygon,
    Pos,
    RectangleRounded,
    Rot,
    extrude,
    import_step,
    loft,
)

from cad import interface as nx
from cad.common import matrix_location
from cad.references.blowers import BLOWERS, Blower

HERE = Path(__file__).resolve().parent

# --- blower placement (Nextruder frame) --------------------------------------------------------------
# X is computed per blower so the outlet mouth sits dead-centre on the nozzle (X = 0).
# Z = 46.5 puts the mouth at Z ~ 21–22 mm (18–19 mm above FLOOR_Z for a smooth zero-90° chute) and
# aligns the blower mass near the X-rail height while opening front visibility of the nozzle.
BLOWER_AXIS_Z: float = 48.09
BLOWER_BACK_Y: float = nx.HEATSINK_FAN_FRONT_Y - nx.BLOWER_GAP     # -22.5

# --- crescent volute & converging slot (compact XL+-style tight & long wrap) -------------------------
WALL: float = 1.05
FLOOR_Z: float = 2.89                           # 0.60 mm above full-lift sheet (+2.29), 1.89 mm above bed wiper (+1.0)
RING_ARC: tuple[float, float] = (142.0, 364.0)  # 222° wrap: rear-left -> front -> rear-right; clears switches & hotend
ARC_SAMPLES: int = 25

# Converging inner-rim nozzle: floor ramp drops at JET_FLOOR_ANGLE (solid on bed -> 0° overhang);
# upper nozzle wall drops at JET_TOP_ANGLE (45° print overhang, support-free!).  Shorter throw
# (R_LIP_IN 10.4 mm) keeps higher jet velocity while clearing the nozzle hex and cone even with +8° spread.
R_LIP_IN: float = 10.4
R_INNER_WALL: float = 12.2
JET_FLOOR_ANGLE: float = 40.0                   # degrees below horizontal
JET_TOP_ANGLE: float = 46.0                     # degrees below horizontal (44° print overhang)
JET_ANGLE: float = 43.0                         # mean aiming angle

# Slim volute tapering from front entry (270°) to pointed XL+-style horn tips (~35 mm side-to-side width).
R_OUT_FRONT: float = 20.6
R_OUT_TIP: float = 14.8
WALL_TOP_Z_FRONT: float = 15.09
WALL_TOP_Z_TIP: float = 10.09

# Variable normal slot gap (front, side, tip) per blower: scaled for the longer 222° arc so net exit
# area stays matched to ~2.7–3.4× contraction from each blower's internal mouth for crisp exit velocity.
SLOT_GAPS: dict[str, tuple[float, float, float]] = {
    "5015": (1.85, 2.30, 2.55),                 # ~80 mm² net exit area across 222° arc
    "5020": (2.15, 2.65, 2.90),                 # ~93 mm² net exit area (higher CFM 5020)
}
VANE_THICK: float = 0.80                        # radial guide vanes standing on the floor across the slot
VANE_PITCH_DEG: float = 34.0                    # 6 vanes -> inner-lip bridges <= 4.9 mm (support-free)

# --- smooth transition chute & collar ----------------------------------------------------------------
COLLAR_CLEAR: float = 0.3
SKIRT: float = 5.0                              # over the blower's flat faces and straight outlet wall
SKIRT_SCROLL: float = 1.2                       # on the scroll side the housing curves away at once
LATCH_NOTCH_W: float = 3.3                      # 2.5 mm left-side housing snap-clip + 0.4 mm clearance/side
LATCH_NOTCH_Z: float = 1.0                      # starts 1.0 mm above outlet mouth (clip at 1.39..10.71 mm) -> sealed lip
SPLITTER_X: float = -1.5                        # offset toward -X (blower fast outer straight wall) for 50/50 split

# --- frame & hardware --------------------------------------------------------------------------------
WEB: float = 2.5                                # truss web behind the blower, Y BLOWER_BACK_Y .. + WEB
POST: float = 8.0
M3_CLEAR: float = 3.4
CBORE_D: float = 6.2
M3_HEAD: tuple[float, float] = (5.5, 3.0)       # ISO 4762 standard socket head (all posts & blower ears)
SQ_NUT_W: float = 5.7                           # DIN 562 thin M3 square nut (5.5 x 5.5 x 1.8 mm)
SQ_NUT_WALL: float = 0.9                        # front retaining wall behind blower back face
# (X, Z, fan face Y, screw length, tip Y): all standard ISO 4762 SHCS, heads recessed below BLOWER_BACK_Y (-22.5).
# Upper-right M3x30 sinks to seat Y -19.3 (head -22.3..-19.3, 0.2 mm clear of blower; tip 10.7, 0.3 mm clear of
# the 6 mm standoff bore bottom at Y 11.0).
POSTS: tuple[tuple[float, float, float, float, float], ...] = (
    (-4.0, 30.83, nx.HEATSINK_FAN_FRONT_Y, 20.0, 2.5),
    (-4.0, 62.83, nx.HEATSINK_FAN_FRONT_Y, 20.0, 2.5),
    (28.0, 62.83, nx.HEATSINK_FAN_FRONT_Y, 30.0, 10.7),
)
EAR_BOSS_D: float = 7.6
EAR_BOSS_DEPTH: float = 3.0                     # Y -22.5..-19.5: clears motor cover (-19.15) and LR M3x25 head (-18.0)
EAR_SCREW_LEN: dict[str, float] = {
    "5015": 18.0,                               # M3x18 ISO 4762 into DIN 562 square nut (3.0 mm past back face)
    "5020": 22.0,                               # M3x22 ISO 4762 into DIN 562 square nut (2.0 mm past back face)
}


def blower_axis_xz(b: Blower) -> tuple[float, float]:
    """Impeller axis (X, Z) in the Nextruder frame so the blower outlet sits centred on X = 0."""

    return 0.5 * (b.outlet_x[0] + b.outlet_x[1]), BLOWER_AXIS_Z


def blower_location(b: Blower):
    """The blower's STEP -> its place in the Nextruder frame: back face at BLOWER_BACK_Y, intake toward -Y,
    outlet down and centred on X = 0 (blower X -> -X, Y -> -Z, Z -> -Y)."""

    xa, za = blower_axis_xz(b)
    place = matrix_location(((-1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, -1.0, 0.0)), (xa, BLOWER_BACK_Y, za))
    return place * b.location()


def _nx(b: Blower, x: float, y: float) -> tuple[float, float]:
    """Blower-frame (X, Y) -> Nextruder (X, Z)."""

    xa, za = blower_axis_xz(b)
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


def _arc_fraction(ang_deg: float) -> float:
    a0, a1 = RING_ARC
    if ang_deg <= 270.0:
        return min(1.0, max(0.0, (270.0 - ang_deg) / (270.0 - a0)))
    return min(1.0, max(0.0, (ang_deg - 270.0) / (a1 - 270.0)))


def _smoothstep(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def station_params(b: Blower, ang_deg: float) -> tuple[float, float, float]:
    """(r_out, wall_top_z, slot_gap_normal) smoothly tapered along the crescent arc."""

    u = _arc_fraction(ang_deg)
    s = _smoothstep(u)
    r_out = R_OUT_FRONT + (R_OUT_TIP - R_OUT_FRONT) * s
    top_z = WALL_TOP_Z_FRONT + (WALL_TOP_Z_TIP - WALL_TOP_Z_FRONT) * s
    g_front, g_side, g_tip = SLOT_GAPS[b.name]
    if u < 0.6:
        g = g_front + (g_side - g_front) * _smoothstep(u / 0.6)
    else:
        g = g_side + (g_tip - g_side) * _smoothstep((u - 0.6) / 0.4)
    return r_out, top_z, g


def _radial_profiles(b: Blower, ang_deg: float, inner_cut: bool = False):
    """(r, z) polygon points for either the outer crescent body or its inner channel + converging slot."""

    r_out, top_z, gap_n = station_params(b, ang_deg)
    tf = math.tan(math.radians(JET_FLOOR_ANGLE))
    tt = math.tan(math.radians(JET_TOP_ANGLE))
    cm = math.cos(math.radians(JET_ANGLE))
    ct = math.cos(math.radians(JET_TOP_ANGLE))
    s2 = math.sqrt(2.0)

    z_lip_bot = FLOOR_Z + 0.6
    dz_slot = gap_n / cm
    r_hood_tip = R_LIP_IN + 0.4
    z_hood_in_tip = z_lip_bot + dz_slot + 0.4 * tt
    z_hood_out_tip = z_hood_in_tip + WALL / ct

    # Outer surface of inner wall leans outward at JET_TOP_ANGLE (42° overhang, support-free) to R_INNER_WALL
    z_inner_knee_out = z_hood_out_tip + (R_INNER_WALL - r_hood_tip) * tt
    top_z_eff = max(top_z, z_inner_knee_out + 0.8)

    # 45° V-roof peak
    r_mid = 0.5 * (R_INNER_WALL + r_out)
    z_peak = top_z_eff + 0.5 * (r_out - R_INNER_WALL)
    ch = min(1.8, 0.35 * (r_out - R_LIP_IN))

    if not inner_cut:
        return [
            (R_LIP_IN, FLOOR_Z),
            (r_out - ch, FLOOR_Z),
            (r_out, FLOOR_Z + ch),
            (r_out, top_z_eff),
            (r_mid, z_peak),
            (R_INNER_WALL, top_z_eff),
            (R_INNER_WALL, z_inner_knee_out),
            (r_hood_tip, z_hood_out_tip),
            (R_LIP_IN, z_hood_out_tip),
        ]

    # Inner air cavity + converging slot extending 1.8 mm inward to cleanly pierce the inner face
    r_out_in = r_out - WALL
    r_in_wall_in = R_INNER_WALL + WALL
    z_chan_floor = FLOOR_Z + 1.5
    r_ramp_end = min(R_LIP_IN + (z_chan_floor - z_lip_bot) / tf, r_out_in - 0.8)
    z_ramp_end = z_lip_bot + (r_ramp_end - R_LIP_IN) * tf

    r_ch_bot = z_ramp_end + r_out - ch - FLOOR_Z - WALL * s2
    r_ch_bot = max(r_ramp_end + 0.25, min(r_ch_bot, r_out_in - 0.2))
    z_ch_top = r_out_in - r_out + ch + FLOOR_Z + WALL * s2

    z_peak_in = z_peak - WALL * s2
    z_top_in = top_z_eff - WALL * (s2 - 1.0)
    z_hood_at_inwall = min(z_hood_in_tip + (r_in_wall_in - r_hood_tip) * tt, z_top_in - 0.4)

    r_ext = R_LIP_IN - 1.8
    z_bot_ext = z_lip_bot - 1.8 * tf
    z_top_ext = z_lip_bot + dz_slot - 1.8 * tt

    return [
        (r_ext, z_bot_ext),
        (r_ramp_end, z_ramp_end),
        (r_ch_bot, z_ramp_end),
        (r_out_in, max(z_ch_top, z_ramp_end + 0.4)),
        (r_out_in, z_top_in),
        (r_mid, z_peak_in),
        (r_in_wall_in, z_top_in),
        (r_in_wall_in, z_hood_at_inwall),
        (r_hood_tip, z_hood_in_tip),
        (r_ext, z_top_ext),
    ]


def _radial_sketch(ang_deg: float, pts: list[tuple[float, float]]):
    rad = math.radians(ang_deg)
    pl = Plane(origin=(0, 0, 0), x_dir=(math.cos(rad), math.sin(rad), 0), z_dir=(math.sin(rad), -math.cos(rad), 0))
    with BuildSketch(pl, mode=Mode.PRIVATE) as sk:
        Polygon(*pts, align=None)
    return sk.sketch


def ring_arc_inside() -> tuple[float, float]:
    """Active internal arc of the crescent (end caps are WALL thick at the inner wall)."""

    da = math.degrees(WALL / (R_INNER_WALL + WALL))
    return RING_ARC[0] + da, RING_ARC[1] - da


def _crescent(b: Blower, inner: bool = False):
    a0, a1 = ring_arc_inside() if inner else RING_ARC
    angles = [a0 + (a1 - a0) * i / (ARC_SAMPLES - 1) for i in range(ARC_SAMPLES)]
    sketches = [_radial_sketch(a, _radial_profiles(b, a, inner_cut=inner)) for a in angles]
    return loft(sketches, ruled=False)


def _guide_vanes(b: Blower):
    """Thin vertical radial vanes standing on the floor across the converging slot."""

    a0_in, a1_in = ring_arc_inside()
    n = math.ceil((a1_in - a0_in) / VANE_PITCH_DEG)
    vanes = []
    tt = math.tan(math.radians(JET_TOP_ANGLE))
    cm = math.cos(math.radians(JET_ANGLE))
    for i in range(1, n):
        ang = a0_in + i * (a1_in - a0_in) / n
        _, _, gap_n = station_params(b, ang)
        z_lip_bot = FLOOR_Z + 0.6
        dz_slot = gap_n / cm
        r0 = R_LIP_IN + 0.15
        r1 = R_INNER_WALL + 0.4
        pts = [
            (r0, FLOOR_Z + 0.2),
            (r1, FLOOR_Z + 0.2),
            (r1, z_lip_bot + dz_slot + (r1 - R_LIP_IN) * tt + 0.7),
            (r0, z_lip_bot + dz_slot + (r0 - R_LIP_IN) * tt + 0.7),
        ]
        v = extrude(Plane.XZ * Polygon(*pts, align=None), amount=VANE_THICK / 2, both=True)
        vanes.append(Rot(0, 0, ang) * v)
    return vanes


def _chute(b: Blower, inner: bool):
    """Smooth multi-station lofted chute from the centred blower mouth down-and-back into the crescent.

    Zero 90° bends, <= 43° front wall overhang for both 5015 and 5020 blowers (support-free).
    """

    x0, x1, y0, y1, mouth = outlet(b)
    xc = 0.5 * (x0 + x1)
    yc_top = 0.5 * (y0 + y1)
    iw_top = (x1 - x0) + 2 * COLLAR_CLEAR
    id_top = (y1 - y0) + 2 * COLLAR_CLEAR
    w_top = iw_top + 2 * WALL
    d_top = id_top + 2 * WALL
    w_mouth_in = (x1 - x0) - 1.4
    d_mouth_in = (y1 - y0) - 1.4

    # Scale bottom chute width & front overhang cleanly with blower size (5015 vs wider/deeper 5020)
    w_bot = max(23.6, w_top - 3.2)
    d_bot = 11.4 if b.thickness <= 16.0 else 13.0
    yc_bot = -18.4 if b.thickness <= 16.0 else -19.4
    yc_1 = yc_bot + 0.22 * (yc_top - yc_bot)
    yc_2 = yc_bot + 0.56 * (yc_top - yc_bot)
    d_1 = d_bot + 0.36 * (d_top - d_bot)
    d_2 = d_bot + 0.76 * (d_top - d_bot)
    w_1 = w_bot + 0.30 * (w_top - w_bot)
    w_2 = w_bot + 0.65 * (w_top - w_bot)

    if not inner:
        stations = [
            (FLOOR_Z,        yc_bot, w_bot, d_bot, 2.5),
            (FLOOR_Z + 6.0,  yc_1,   w_1,   d_1,   2.5),
            (FLOOR_Z + 13.0, yc_2,   w_2,   d_2,   2.2),
            (mouth,          yc_top, w_top, d_top, 1.5),
        ]
        sks = []
        for z, yc, w, d, rc in stations:
            with BuildSketch(Plane.XY.offset(z), mode=Mode.PRIVATE) as sk:
                with Locations((xc, yc)):
                    RectangleRounded(w, d, rc)
            sks.append(sk.sketch)
        body = loft(sks, ruled=False)
        with BuildSketch(Plane.XY.offset(mouth)) as sk_c:
            with Locations((xc, yc_top)):
                RectangleRounded(w_top, d_top, 1.5)
        collar = extrude(sk_c.sketch, amount=SKIRT)
        scroll_trim = _box(x1 + COLLAR_CLEAR - 0.05, 100, -100, BLOWER_BACK_Y + COLLAR_CLEAR + WALL + 1.0,
                           mouth + SKIRT_SCROLL, mouth + SKIRT + 2.0)
        core_trim = Cylinder(R_INNER_WALL + 0.6, 200.0)
        return (body + collar) - scroll_trim - core_trim

    # Inner chute cavity inset strictly by WALL (>= 1.15 mm) inside outer stations
    stations_in = [
        (FLOOR_Z + 1.5,  yc_bot + 0.4, w_bot - 2.6, d_bot - 2.6, 1.6),
        (FLOOR_Z + 6.0,  yc_1,         w_1 - 2.6,   d_1 - 2.4,   1.6),
        (FLOOR_Z + 13.0, yc_2,         w_2 - 2.6,   d_2 - 2.4,   1.5),
        (mouth - 0.2,    yc_top,       w_mouth_in,  d_mouth_in,  1.0),
        (mouth + 0.5,    yc_top,       w_mouth_in,  d_mouth_in,  1.0),
    ]
    sks_in = []
    for z, yc, w, d, rc in stations_in:
        with BuildSketch(Plane.XY.offset(z), mode=Mode.PRIVATE) as sk:
            with Locations((xc, yc)):
                RectangleRounded(w, d, rc)
        sks_in.append(sk.sketch)
    chute_in = loft(sks_in, ruled=False)
    inner_guard = Cylinder(R_INNER_WALL + WALL + 0.4, 200.0)
    return chute_in - inner_guard


def _collar_cut(b: Blower):
    x0, x1, y0, y1, mouth = outlet(b)
    c = COLLAR_CLEAR
    yc = 0.5 * (y0 + y1)
    socket = _box(x0 - c, x1 + c, y0 - c, y1 + c, mouth - 0.3, mouth + SKIRT + 1.0)
    # Open-top through-wall notch on the left (-X) wall for the blower housing's snap-clip latch
    # (2.5 mm wide, 1.39..10.71 mm above outlet mouth), leaving a 1.0 mm sealed lip at the mouth.
    latch_notch = _box(x0 - c - WALL - 1.5, x0 + 0.2,
                       yc - LATCH_NOTCH_W / 2, yc + LATCH_NOTCH_W / 2,
                       mouth + LATCH_NOTCH_Z, mouth + SKIRT + 1.0)
    return socket + latch_notch


def _flow_splitter():
    """Ramped teardrop flow divider inside the front entry, offset toward -X (blower fast straight wall)
    to balance left/right mass flow 50/50 and guide descending air smoothly into both volute arms."""

    pts_bot = [
        (SPLITTER_X,       -19.6),
        (SPLITTER_X - 0.8, -17.6),
        (SPLITTER_X - 2.3, -12.7),
        (SPLITTER_X + 2.3, -12.7),
        (SPLITTER_X + 0.8, -17.6),
    ]
    pts_top = [
        (SPLITTER_X,       -15.6),
        (SPLITTER_X - 0.6, -14.6),
        (SPLITTER_X - 1.7, -12.7),
        (SPLITTER_X + 1.7, -12.7),
        (SPLITTER_X + 0.6, -14.6),
    ]
    with BuildSketch(Plane.XY.offset(FLOOR_Z + 0.8), mode=Mode.PRIVATE) as s0:
        Polygon(*pts_bot, align=None)
    with BuildSketch(Plane.XY.offset(FLOOR_Z + 10.0), mode=Mode.PRIVATE) as s1:
        Polygon(*pts_top, align=None)
    return loft([s0.sketch, s1.sketch], ruled=True)


def _web(points: list[tuple[float, float]]):
    return extrude(Plane.XZ.offset(-(BLOWER_BACK_Y + WEB)) * Polygon(*points, align=None),
                   amount=WEB, dir=(0, -1, 0))


def _wedge(x: float, z: float, half: float, y1: float):
    y0 = BLOWER_BACK_Y
    drop = max(0.0, y1 - y0)
    pts = [(y0, z + half), (y1, z + half), (y1, z - half), (y0, z - half - drop)]
    return extrude(Plane.YZ.offset(x - half) * Polygon(*pts, align=None), amount=2 * half, dir=(1, 0, 0))


def _along_y(x: float, z: float, d: float, y0: float, y1: float):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, abs(y1 - y0))


def _swept_right_web_pts(b: Blower) -> list[tuple[float, float]]:
    """XZ outline of the right column + curved support-free lower-right arm into the LR ear.

    Sweeps smoothly from the lower-right chute wall up to the lower-right blower ear along a <= 48°
    ramp filleted (R = 10 mm) into the vertical ear outer edge, keeping >= 0.92 mm wall around the
    captive DIN 562 square nut pocket while eliminating the boxy 90° bottom-right foot.
    """

    _, (bx, bz) = ears(b)
    _, _, (rx, rz, *_) = POSTS
    h = POST / 2
    r = EAR_BOSS_D / 2
    x0_out, x1_out, *_ = outlet(b)
    w_top = (x1_out - x0_out) + 2 * COLLAR_CLEAR + 2 * WALL
    x_chute = max(23.6, w_top - 3.2) / 2.0
    x_embed = x_chute - 2.5

    x_end = bx + r
    z_tan = bz - 2.3                                # full 0.95 mm side wall past the nut bottom corner
    arc_r = 10.0
    phi_max = math.radians(48.0)

    def x_at_floor(phi: float) -> float:
        xa = x_end - arc_r * (1.0 - math.cos(phi))
        za = z_tan - arc_r * math.sin(phi)
        return xa - (za - FLOOR_Z) * math.tan(phi)

    lo, hi = 0.05, phi_max
    if x_at_floor(hi) > x_chute:
        phi = hi
    else:
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if x_at_floor(mid) > x_chute:
                lo = mid
            else:
                hi = mid
        phi = 0.5 * (lo + hi)

    x0 = x_at_floor(phi)
    outer: list[tuple[float, float]] = [(x_embed, FLOOR_Z)]
    if x0 > x_embed + 0.1:
        outer.append((x0, FLOOR_Z))
    n_arc = 18
    for i in range(n_arc + 1):
        a = phi * (1.0 - i / n_arc)
        outer.append((x_end - arc_r * (1.0 - math.cos(a)), z_tan - arc_r * math.sin(a)))
    outer.append((x_end, bz + r))

    # Optional small inside gusset at the ear-top -> right_col corner when clear of the nut drop-in slot
    top_corner: list[tuple[float, float]] = []
    slot_left = bx - SQ_NUT_W / 2.0
    if slot_left - (rx + h) >= 2.2:
        g = min(2.0, slot_left - (rx + h) - 0.5)
        top_corner = [(rx + h + g, bz + r), (rx + h, bz + r + g)]
    else:
        top_corner = [(rx + h, bz + r)]

    # Inner (upper) edge of the swept arm: 5.5 mm normal width, smoothly filleted into right_col
    arm_w = 5.5
    dz_in = arm_w / math.sin(phi)
    z_in_col = FLOOR_Z + ((rx - h) - x0) / math.tan(phi) + dz_in
    r_fil = 4.0
    z_fc = z_in_col + r_fil * math.tan(phi / 2.0)
    inner_fil = [
        ((rx - h) - r_fil * (1.0 - math.cos(phi * i / 9.0)), z_fc - r_fil * math.sin(phi * i / 9.0))
        for i in range(10)
    ]
    z_in_embed = max(FLOOR_Z + 5.0, FLOOR_Z + (x_embed - x0) / math.tan(phi) + dz_in)

    return outer + top_corner + [(rx + h, rz + h), (rx - h, rz + h)] + inner_fil + [(x_embed, z_in_embed)]


def frame_web(b: Blower):
    """Stiff, open-airflow, support-free truss frame behind the blower."""

    (ax, az), _ = ears(b)
    (lx, lz, *_), (_, uz, *_), (rx, rz, *_) = POSTS
    h = POST / 2
    r = EAR_BOSS_D / 2
    d = 2.0 / math.sqrt(2.0)

    left_col = _web([(lx - h, FLOOR_Z + 1.0), (lx + h, FLOOR_Z + 1.0), (lx + h, uz + h), (lx - h, uz + h)])
    col_left = lx - h
    ul_ear = _web([
        (col_left, uz - 2.0),
        (lx + h, uz - 2.0),
        (lx + h, az + r),
        (ax - r, az + r),
        (ax - r, az - r - EAR_BOSS_DEPTH),
        (col_left, az - r - EAR_BOSS_DEPTH - max(0.0, col_left - (ax - r))),
    ])
    diag = _web([(lx + d, lz - d), (rx + d, rz - d), (rx - d, rz + d), (lx - d, lz + d)])
    right_arm = _web(_swept_right_web_pts(b))

    return [left_col, ul_ear, diag, right_arm]


def build(b: Blower):
    """The 1-piece support-free part in the Nextruder frame."""

    part = _crescent(b, inner=False) + _chute(b, inner=False)
    for w in frame_web(b):
        part += w
    for x, z, face_y, *_ in POSTS:
        part += _wedge(x, z, POST / 2, face_y)
    (ax, az), (bx, bz) = ears(b)
    part += _wedge(ax, az, EAR_BOSS_D / 2, BLOWER_BACK_Y + EAR_BOSS_DEPTH)
    # Trim the LR ear's rear nut-pocket boss to the swept web profile so no square corner protrudes
    lr_boss_raw = _wedge(bx, bz, EAR_BOSS_D / 2, BLOWER_BACK_Y + EAR_BOSS_DEPTH)
    lr_mask = extrude(Plane.XZ.offset(-(BLOWER_BACK_Y + EAR_BOSS_DEPTH + 1.0)) * Polygon(*_swept_right_web_pts(b), align=None),
                      amount=EAR_BOSS_DEPTH + 2.0, dir=(0, -1, 0))
    part += lr_boss_raw & lr_mask

    part -= _crescent(b, inner=True) + _chute(b, inner=True) + _collar_cut(b)

    for v in _guide_vanes(b):
        part += v
    part += _flow_splitter()

    for x, z, face_y, length, tip_y in POSTS:
        seat = tip_y - length
        part -= _along_y(x, z, M3_CLEAR, BLOWER_BACK_Y - 0.1, face_y + 0.1)
        part -= _along_y(x, z, CBORE_D, BLOWER_BACK_Y - 0.1, seat)

    # Both ears: M3 clearance + rear-accessible DIN 562 thin M3 square nut pockets (boss depth 3.0 mm)
    for x, z in ears(b):
        part -= _along_y(x, z, M3_CLEAR, BLOWER_BACK_Y - 0.1, BLOWER_BACK_Y + EAR_BOSS_DEPTH + 0.2)
        part -= _box(x - SQ_NUT_W / 2, x + SQ_NUT_W / 2,
                     BLOWER_BACK_Y + SQ_NUT_WALL, BLOWER_BACK_Y + EAR_BOSS_DEPTH + 0.5,
                     z - SQ_NUT_W / 2, z + SQ_NUT_W / 2 + 2.0)

    return part


def ear_screw_length(b: Blower) -> float:
    return EAR_SCREW_LEN[b.name]


def hardware(b: Blower) -> list:
    """Screws in the Nextruder frame: all standard ISO 4762 M3 socket-head screws (3 posts + 2 ears)."""

    def screw(head, length, x, z, under_y):
        hd, hh = head
        return [_along_y(x, z, hd, under_y - hh, under_y), _along_y(x, z, 2.4, under_y, under_y + length)]

    out = []
    for x, z, _, length, tip_y in POSTS:
        out += screw(M3_HEAD, length, x, z, tip_y - length)
    for x, z in ears(b):
        out += screw(M3_HEAD, ear_screw_length(b), x, z, BLOWER_BACK_Y - b.thickness)
    return out


def blower(b: Blower):
    """The blower in the Nextruder frame."""

    return import_step(b.step).moved(blower_location(b))


def variant(name: str) -> Blower:
    return BLOWERS[name]


def front_y(b: Blower) -> float:
    """The frontmost point of the assembly: the standard ISO 4762 ear screw heads on the blower's intake face."""

    return BLOWER_BACK_Y - b.thickness - M3_HEAD[1]


def _boxes_meet(a, b) -> bool:
    return all(getattr(a.min, k) <= getattr(b.max, k) and getattr(b.min, k) <= getattr(a.max, k) for k in "XYZ")


def report(b: Blower, part) -> str:
    """Mass, extent and clearances: one solid, nothing in the blower or Nextruder, heater block with sock."""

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
