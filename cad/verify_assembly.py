"""Interference, clearance and travel checks for the Sovol Zero mount and the raised bed.

Builds the integration scene (``cad.sovol_zero.mount_integration.scene``: the
Nextruder, the populated PCB, the mount parts and hardware, the stock belt
clamps, both X limit switch options on the plate front and both part-cooling
options) in the Sovol world, adds the X carriage block, rail and beam, and checks
(the options of one choice are never checked against each other: only one is
fitted):

1. **Static:** no two items overlap (common volume > 0.05 mm³; the stock clamp
   screws in our tap-drill-size holes are allowed their thread overlap) and items
   that are not meant to touch are at least ``MIN_GAP`` apart.
2. **Bed** (``cad.sovol_zero.bed_raise``): the raised bed stack is overlap-free;
   at full lift the bed clears the mount, and only the nozzle reaches below the
   sheet; every mount part stays above the bed's highest feature at Z = 0.
3. ``--travel``:
   * X min, per switch option: the switch is moved left until it touches the
     frame; the first contact must be its plunger / lever tip on the seat's face
     (X -80.52, a ribbed face: 0.3 mm deeper it must be engaged over >= 1 mm of Z);
     nothing else may touch at 1 mm over-travel.
   * X max: each moving item is moved right until it touches the frame; the
     first contact must leave the nozzle 1 mm past the stock print area.
   * Y, per part-cooling option: at the rear (homed) and front limits nothing
     touches the fixed frame; the closed door keeps 2 mm.  An option in
     ``ACCEPTED_FRONT_LOSS`` may instead stop that much short of the front limit
     (the firmware's ``position_min``).  The nozzle's Y reach against the stock
     print area is reported, with the firmware values for the new nozzle position.

Exit code 0 when everything passes, 1 otherwise (also when any output
``cad.build`` tracks is stale: rebuild first).

Run: ``.venv\\Scripts\\python -X utf8 cad/verify_assembly.py [--travel]``.
"""

from __future__ import annotations

import argparse
import io
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from build123d import Compound, Pos  # noqa: E402
from OCP.BinTools import BinTools  # noqa: E402
from OCP.Bnd import Bnd_Box  # noqa: E402
from OCP.BRep import BRep_Tool  # noqa: E402
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common  # noqa: E402
from OCP.BRepBndLib import BRepBndLib  # noqa: E402
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform  # noqa: E402
from OCP.BRepExtrema import BRepExtrema_DistShapeShape  # noqa: E402
from OCP.BRepGProp import BRepGProp  # noqa: E402
from OCP.BRepMesh import BRepMesh_IncrementalMesh  # noqa: E402
from OCP.gp import gp_Trsf, gp_Vec  # noqa: E402
from OCP.GProp import GProp_GProps  # noqa: E402
from OCP.TopAbs import TopAbs_FACE  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.TopLoc import TopLoc_Location  # noqa: E402
from OCP.TopoDS import TopoDS, TopoDS_Shape  # noqa: E402

from cad import build  # noqa: E402
from cad.references.blowers import BLOWERS  # noqa: E402
from cad.sovol_zero import assembly as asm  # noqa: E402
from cad.sovol_zero import bed_raise  # noqa: E402
from cad.sovol_zero import mount_integration as mi  # noqa: E402
from cad.sovol_zero import sovol_zero as sz  # noqa: E402

MAX_OVERLAP: float = 0.05     # mm³
MIN_GAP: float = 0.3          # mm, between items that are not meant to touch
REPORT_BELOW: float = 2.0     # list gaps tighter than this
OVERTRAVEL: float = 1.0       # mm past a stop that must stay free
BLOCK, RAIL, BEAM = "X carriage block (MGN9H)", "X rail", "X beam"
# Stock M3x12 (modelled Ø3.0) in the plate's Ø2.5 tap holes: 4x 6 mm of thread.
THREADED: dict[frozenset, float] = {frozenset((mi.CLAMPS, asm.FRONT_PLATE)): 60.0,
                                    frozenset((asm.SCREWS, BLOCK)): 60.0,
                                    # PCB holder foot: M3x6 csk (modelled Ø3.0), 3.8 mm in a Ø2.5 tap hole (~8.2 mm³)
                                    frozenset((mi.HOLDER_SCREWS, asm.TOP_BRIDGE)): 10.0}
CONTACTS = {frozenset(p) for p in (
    (mi.NEXTRUDER, asm.STANDOFFS), (asm.FRONT_PLATE, asm.STANDOFFS), (mi.NEXTRUDER, asm.NEXTRUDER_SCREWS),
    (asm.STANDOFFS, asm.NEXTRUDER_SCREWS), (asm.FRONT_PLATE, asm.TOP_BRIDGE), (asm.FRONT_PLATE, mi.CLAMPS),
    (asm.FRONT_PLATE, asm.SCREWS), (asm.TOP_BRIDGE, asm.SCREWS), (asm.TOP_BRIDGE, BLOCK), (asm.SCREWS, BLOCK),
    (asm.FRONT_PLATE, mi.SWITCH), (mi.SWITCH, asm.SWITCH_SCREWS), (asm.FRONT_PLATE, asm.SWITCH_SCREWS),
    (asm.FRONT_PLATE, mi.MICRO), (mi.MICRO, asm.MICRO_SCREWS), (asm.FRONT_PLATE, asm.MICRO_SCREWS),
    (BLOCK, RAIL), (RAIL, BEAM),
    (mi.NEXTRUDER, mi.HOLDER_BRACKET), (mi.HOLDER_PLATE, mi.HOLDER_BRACKET), (mi.PCB, mi.HOLDER_PLATE),
    (mi.PCB, mi.HOLDER_SCREWS), (mi.HOLDER_PLATE, mi.HOLDER_SCREWS), (mi.HOLDER_PLATE, mi.HOLDER_NUTS),
    (mi.HOLDER_BRACKET, mi.HOLDER_NUTS), (mi.HOLDER_SCREWS, mi.HOLDER_NUTS),
    (mi.HOLDER_BRACKET, mi.HOLDER_SCREWS),  # joint screws in the tab's clearance holes
    (mi.HOLDER_PLATE, asm.TOP_BRIDGE),      # the holder foot sits on the bridge
    (mi.HOLDER_SCREWS, asm.TOP_BRIDGE),     # its M3x6 csk in the bridge's tapped hole
)}
# Part cooling, per blower: the frame's posts on the heatsink fan, the blower on the frame, the post screws into
# the heatsink (and the upper-right one into its standoff), the ear screws through the blower into the frame.
for _part, _blower, _screws in map(mi.cooling_labels, BLOWERS):
    CONTACTS |= {frozenset(p) for p in ((_part, mi.NEXTRUDER), (_part, _blower), (_screws, _part), (_screws, _blower),
                                        (_screws, mi.NEXTRUDER), (_screws, asm.STANDOFFS))}
# Choices with more than one option: only one option of each is fitted, so they are never checked against each other.
SWITCHES: dict[str, tuple[str, ...]] = {mi.SWITCH: (mi.SWITCH, asm.SWITCH_SCREWS), mi.MICRO: (mi.MICRO, asm.MICRO_SCREWS)}
COOLERS: dict[str, tuple[str, ...]] = {name: mi.cooling_labels(name) for name in BLOWERS}
CHOICES: tuple[dict[str, tuple[str, ...]], ...] = (SWITCHES, COOLERS)
# Part-cooling options that may stop short of the front Y limit to keep the door clear (the 5020 keeps the
# 7.0 mm air gap to the heatsink fan and gives up Y travel instead).
ACCEPTED_FRONT_LOSS: tuple[str, ...] = ("5020",)
DOOR_MIN: float = 2.0
STOCK = (mi.CLAMPS, BLOCK, RAIL, BEAM)

GANTRY_KEYS = ("05048", "R256C", "MGN9HZ1C", "05049", "05050", "03017")
GANTRY_BOX = ((-108.6, 183.6), (146.0, 208.5), (337.0, 384.0))  # seats, beam ends and their screws
NOZZLE_REACH_BELOW_SHEET = 1.2  # the nozzle may press into the sheet by the bed's over-travel
MIN_STEP: float = 0.25          # mm; no stock rib or plate is thinner than this
MESH_DEFLECTION: float = 0.05   # mm; conservative broad-phase mesh bound (always verified by exact BRepExtrema)
MESH_PAD: float = 0.14          # mm (> 2 * MESH_DEFLECTION) guaranteed conservative margin

BBox = tuple[float, float, float, float, float, float]  # (x0, y0, z0, x1, y1, z1)


def _other_variant(label: str) -> tuple[str, ...]:
    """Labels of the options that cannot be fitted together with label (the other options of its choice)."""

    for choice in CHOICES:
        mine = [k for k, v in choice.items() if label in v]
        if mine:
            return tuple(x for k, v in choice.items() if k != mine[0] for x in v)
    return ()


def _fast_bbox(ocp_shape) -> BBox:
    """Fast conservative AABB via BRepBndLib.Add_s (guaranteed superset, ~100x faster than AddOptimal_s)."""

    b = Bnd_Box()
    BRepBndLib.Add_s(ocp_shape, b)
    if b.IsVoid():
        return (0.0, 0.0, 0.0, -1.0, -1.0, -1.0)
    lo, hi = b.CornerMin(), b.CornerMax()
    return (lo.X(), lo.Y(), lo.Z(), hi.X(), hi.Y(), hi.Z())


def _bbox_gap(a: BBox, b: BBox) -> float:
    return max(a[0] - b[3], b[0] - a[3], a[1] - b[4], b[1] - a[4], a[2] - b[5], b[2] - a[5])


def _bbox_shift(b: BBox, dx: float, dy: float, dz: float) -> BBox:
    return (b[0] + dx, b[1] + dy, b[2] + dz, b[3] + dx, b[4] + dy, b[5] + dz)


def _union_bbox(boxes: list[BBox]) -> BBox:
    return (
        min(b[0] for b in boxes), min(b[1] for b in boxes), min(b[2] for b in boxes),
        max(b[3] for b in boxes), max(b[4] for b in boxes), max(b[5] for b in boxes),
    )


def _serialize(ocp_shape) -> bytes:
    buf = io.BytesIO()
    BinTools.Write_s(ocp_shape, buf)
    return buf.getvalue()


def _deserialize(data: bytes) -> TopoDS_Shape:
    s = TopoDS_Shape()
    BinTools.Read_s(s, io.BytesIO(data))
    return s


def _translate_ocp(shape: TopoDS_Shape, dx: float, dy: float, dz: float) -> TopoDS_Shape:
    trsf = gp_Trsf()
    trsf.SetTranslation(gp_Vec(dx, dy, dz))
    return BRepBuilderAPI_Transform(shape, trsf, False).Shape()


def _volume(shape) -> float:
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props)
    return props.Mass()


def _common_vol(sa: TopoDS_Shape, sb: TopoDS_Shape) -> float:
    common = BRepAlgoAPI_Common(sa, sb)
    if common.IsDone():
        return max(0.0, _volume(common.Shape()))
    return 0.0


def _dist_ocp(sa: TopoDS_Shape, sb: TopoDS_Shape) -> float:
    ext = BRepExtrema_DistShapeShape(sa, sb)
    return ext.Value() if ext.IsDone() else 0.0


def _tri_boxes(ocp_shape: TopoDS_Shape) -> np.ndarray:
    """Return (N, 6) float32 array of triangle AABBs [x0, y0, z0, x1, y1, z1] for conservative YZ broad-phase."""

    BRepMesh_IncrementalMesh(ocp_shape, MESH_DEFLECTION, False, 0.5, True)
    chunks = []
    exp = TopExp_Explorer(ocp_shape, TopAbs_FACE)
    while exp.More():
        face = TopoDS.Face(exp.Current())
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is not None and tri.NbTriangles() > 0:
            trsf = loc.Transformation()
            n_nodes = tri.NbNodes()
            pts = np.empty((n_nodes, 3), dtype=np.float32)
            for i in range(1, n_nodes + 1):
                p = tri.Node(i).Transformed(trsf)
                pts[i - 1] = (p.X(), p.Y(), p.Z())
            n_tris = tri.NbTriangles()
            idx = np.empty((n_tris, 3), dtype=np.int32)
            for i in range(1, n_tris + 1):
                n1, n2, n3 = tri.Triangle(i).Get()
                idx[i - 1] = (n1 - 1, n2 - 1, n3 - 1)
            tpts = pts[idx]  # (N, 3, 3)
            lo = tpts.min(axis=1)
            hi = tpts.max(axis=1)
            chunks.append(np.hstack([lo, hi]))
        exp.Next()
    return np.vstack(chunks) if chunks else np.empty((0, 6), dtype=np.float32)


def _mesh_travel_lower_bound(tb_s: np.ndarray, tb_o: np.ndarray, direction: int, limit: float) -> float | None:
    """Guaranteed conservative lower bound on +-X travel distance between two solids using triangle AABBs.

    Returns ``None`` when no triangles can collide within ``[0, limit]`` (even with ``MESH_PAD`` inflation),
    or a lower bound ``t_lb >= 0`` from which exact ``BRepExtrema_DistShapeShape`` stepping begins.
    """

    if tb_s.shape[0] == 0 or tb_o.shape[0] == 0:
        return None
    pad = MESH_PAD
    # Filter both arrays to their mutual YZ overlap window + X sweep window
    sy0, sy1 = float(tb_s[:, 1].min()), float(tb_s[:, 4].max())
    sz0, sz1 = float(tb_s[:, 2].min()), float(tb_s[:, 5].max())
    oy0, oy1 = float(tb_o[:, 1].min()), float(tb_o[:, 4].max())
    oz0, oz1 = float(tb_o[:, 2].min()), float(tb_o[:, 5].max())
    y0, y1 = max(sy0, oy0) - pad, min(sy1, oy1) + pad
    z0, z1 = max(sz0, oz0) - pad, min(sz1, oz1) + pad
    if y0 > y1 or z0 > z1:
        return None
    sx0, sx1 = float(tb_s[:, 0].min()), float(tb_s[:, 3].max())
    x_lo = sx0 - (limit + pad if direction < 0 else pad)
    x_hi = sx1 + (limit + pad if direction > 0 else pad)

    ms = (tb_s[:, 4] >= y0) & (tb_s[:, 1] <= y1) & (tb_s[:, 5] >= z0) & (tb_s[:, 2] <= z1)
    mo = ((tb_o[:, 4] >= y0) & (tb_o[:, 1] <= y1) & (tb_o[:, 5] >= z0) & (tb_o[:, 2] <= z1)
          & (tb_o[:, 3] >= x_lo) & (tb_o[:, 0] <= x_hi))
    a = tb_s[ms]
    b = tb_o[mo]
    if a.shape[0] == 0 or b.shape[0] == 0:
        return None

    # Chunked vectorized YZ-overlap check (keeps memory tiny even for dense meshes)
    best = limit + 1.0
    chunk = 256
    for i in range(0, a.shape[0], chunk):
        ac = a[i:i + chunk]  # (C, 6)
        ov = ((ac[:, None, 4] + pad >= b[None, :, 1]) & (ac[:, None, 1] - pad <= b[None, :, 4])
              & (ac[:, None, 5] + pad >= b[None, :, 2]) & (ac[:, None, 2] - pad <= b[None, :, 5]))
        if not ov.any():
            continue
        ia, ib = np.nonzero(ov)
        if direction > 0:
            # Moving +X: ignore obstacle triangles wholly behind moving triangle (b_x1 < a_x0 - pad)
            valid = b[ib, 3] >= ac[ia, 0] - pad
            if not valid.any():
                continue
            gaps = b[ib[valid], 0] - ac[ia[valid], 3] - pad
        else:
            valid = b[ib, 0] <= ac[ia, 3] + pad
            if not valid.any():
                continue
            gaps = ac[ia[valid], 0] - b[ib[valid], 3] - pad
        gmin = float(gaps.min())
        if gmin < best:
            best = gmin
            if best <= 0.0:
                return 0.0
    return None if best > limit else max(0.0, best)


# Cached per-shape solid list: id(shape) -> (overall BBox, [(ocp_solid, BBox), ...])
_SHAPE_CACHE: dict[int, tuple[BBox, list[tuple[TopoDS_Shape, BBox]]]] = {}


def _solids_boxes(shape) -> tuple[BBox, list[tuple[TopoDS_Shape, BBox]]]:
    key = id(shape)
    cached = _SHAPE_CACHE.get(key)
    if cached is not None:
        return cached
    sols = [(s.wrapped, _fast_bbox(s.wrapped)) for s in shape.solids()]
    overall = _union_bbox([b for _, b in sols]) if sols else (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    res = (overall, sols)
    _SHAPE_CACHE[key] = res
    return res


def _overlap(a, b) -> float:
    ba_all, sols_a = _solids_boxes(a)
    bb_all, sols_b = _solids_boxes(b)
    if _bbox_gap(ba_all, bb_all) > 0.0:
        return 0.0
    total = 0.0
    for sa, ba in sols_a:
        if _bbox_gap(ba, bb_all) > 0.0:
            continue
        for sb, bb in sols_b:
            if _bbox_gap(ba, bb) > 0.0:
                continue
            total += _common_vol(sa, sb)
    return total


def _gap(a, b, limit: float = 1e9) -> float:
    ba_all, sols_a = _solids_boxes(a)
    bb_all, sols_b = _solids_boxes(b)
    if _bbox_gap(ba_all, bb_all) > limit:
        return float("inf")
    best = float("inf")
    for sa, ba in sols_a:
        if _bbox_gap(ba, bb_all) > min(limit, best):
            continue
        for sb, bb in sols_b:
            if _bbox_gap(ba, bb) > min(limit, best):
                continue
            d = _dist_ocp(sa, sb)
            if d < best:
                best = d
    return best


def _contact(a, b):
    """(distance, point on a, point on b) of the closest pair of solids."""

    _, sols_a = _solids_boxes(a)
    _, sols_b = _solids_boxes(b)
    best = (float("inf"), None, None)
    for sa, ba in sols_a:
        for sb, bb in sols_b:
            if _bbox_gap(ba, bb) > best[0]:
                continue
            ext = BRepExtrema_DistShapeShape(sa, sb)
            if ext.IsDone() and ext.Value() < best[0]:
                p, q = ext.PointOnShape1(1), ext.PointOnShape2(1)
                best = (ext.Value(), (p.X(), p.Y(), p.Z()), (q.X(), q.Y(), q.Z()))
    return best


def _travel_raw(sols_s: list[tuple[TopoDS_Shape, BBox, np.ndarray]],
                obst: list[tuple[TopoDS_Shape, BBox, np.ndarray]],
                direction: int, max_travel: float = 150.0) -> float:
    """Exact +-X travel distance using conservative triangle-AABB YZ filtering + exact BRepExtrema bisection."""

    pairs = []
    for s, sb, tb_s in sols_s:
        x0 = sb[0] - (max_travel if direction < 0 else 0.0)
        x1 = sb[3] + (max_travel if direction > 0 else 0.0)
        for o, ob, tb_o in obst:
            if (ob[4] < sb[1] or ob[1] > sb[4] or ob[5] < sb[2] or ob[2] > sb[5]
                    or ob[3] < x0 or ob[0] > x1):
                continue
            lb = _mesh_travel_lower_bound(tb_s, tb_o, direction, max_travel)
            if lb is None:
                continue
            pairs.append((lb, s, o))
    pairs.sort(key=lambda p: p[0])

    def touching(s: TopoDS_Shape, o: TopoDS_Shape, t: float) -> float:
        return _dist_ocp(_translate_ocp(s, direction * t, 0.0, 0.0), o)

    best = max_travel
    for start, s, o in pairs:
        if start >= best:
            break
        t_prev, t = start, start
        while t < best:
            d = touching(s, o, t)
            if d < 0.01:
                lo, hi = t_prev, t
                while hi - lo > 0.01:
                    mid = (lo + hi) / 2
                    if touching(s, o, mid) < 0.01:
                        hi = mid
                    else:
                        lo = mid
                best = min(best, hi)
                break
            t_prev, t = t, t + max(d, MIN_STEP)
    return best


# --- Worker functions for ProcessPoolExecutor (exact OpenCASCADE geometry across CPU cores) ---

def _worker_load_frame():
    """Load the 34 MB frame STEP in a worker process and return serialized obstacle/carriage sets + mesh AABBs."""

    x_obst, y_obst, carriage = frame_sets()
    x_raw = [(_serialize(s.wrapped), _fast_bbox(s.wrapped), _tri_boxes(s.wrapped)) for c in x_obst for s in c.solids()]
    y_raw = [(_serialize(s.wrapped), _fast_bbox(s.wrapped)) for c in y_obst for s in c.solids()]
    c_raw = [(label, _serialize(shape.wrapped)) for label, shape in carriage]
    return x_raw, y_raw, c_raw


def _worker_load_bed():
    """Load the 20 MB bed STEP in a worker process and return serialized bed items + full-lift solids."""

    bed = bed_raise.scene()
    bed_items_raw = []
    for label, shape, _ in bed:
        sols = [(_serialize(s.wrapped), _fast_bbox(s.wrapped)) for s in shape.solids()]
        bed_items_raw.append((label, _union_bbox([b for _, b in sols]), sols))
    raised = dict((label, shape) for label, shape, _ in bed)[bed_raise.BED]
    sheet_y = sz.BED_SHEET_TOP_Y + sz.BED_RAISE
    above_sheet = raised.bounding_box().max.Y - sheet_y
    # Lift everything except the fixed Z lead screws by BED_MAX_EXTRA_LIFT (zero reload of 20 MB STEP!)
    lift = Pos(0, sz.BED_MAX_EXTRA_LIFT, 0)
    full_sols = []
    for label, shape, _ in bed:
        shp = shape if label == bed_raise.LEAD_SCREWS else shape.moved(lift)
        for s in shp.solids():
            full_sols.append((_serialize(s.wrapped), _fast_bbox(s.wrapped)))
    return bed_items_raw, above_sheet, full_sols


def _worker_static_pair(args):
    """Exact overlap + gap check for one item pair in a worker process.

    For CONTACTS pairs, only checks overlap volume via BRepAlgoAPI_Common (10x faster than BRepExtrema).
    For non-contact pairs, checks BRepExtrema once and only runs BRepAlgoAPI_Common when distance < 1e-4.
    """

    la, lb, is_contact, max_vol, report_below, sols_a_raw, sols_b_raw = args
    sols_a = [(_deserialize(d), b) for d, b in sols_a_raw]
    sols_b = [(_deserialize(d), b) for d, b in sols_b_raw]

    total_vol = 0.0
    best_gap = float("inf")
    limit = 0.0 if is_contact else report_below

    for sa, ba in sols_a:
        for sb, bb in sols_b:
            if _bbox_gap(ba, bb) > min(limit, best_gap):
                continue
            if is_contact:
                total_vol += _common_vol(sa, sb)
            else:
                d = _dist_ocp(sa, sb)
                if d < best_gap:
                    best_gap = d
                if d < 1e-4:
                    total_vol += _common_vol(sa, sb)
    return la, lb, is_contact, max_vol, total_vol, best_gap


_WORKER_OBST: list[tuple[TopoDS_Shape, BBox, np.ndarray]] | None = None


def _init_travel_worker(obst_raw, has_mesh: bool):
    global _WORKER_OBST
    if has_mesh:
        _WORKER_OBST = [(_deserialize(d), b, tb) for d, b, tb in obst_raw]
    else:
        _WORKER_OBST = [(_deserialize(d), b, np.empty((0, 6), dtype=np.float32)) for d, b in obst_raw]


def _worker_travel_item(args):
    """Exact +-X travel distance for one item against the preloaded frame obstacles."""

    label, sols_raw, direction, max_travel = args
    sols_s = []
    for d, b in sols_raw:
        s = _deserialize(d)
        sols_s.append((s, b, _tri_boxes(s)))
    return label, _travel_raw(sols_s, _WORKER_OBST, direction, max_travel)


def _worker_gap_shift(args):
    """Exact minimum gap of a shifted item against preloaded obstacles."""

    key, label, sols_raw, dx, dy, dz, limit = args
    sols_s = [(_deserialize(d), b) for d, b in sols_raw]
    best = float("inf")
    for s, sb in sols_s:
        sb_m = _bbox_shift(sb, dx, dy, dz)
        s_m = None
        for o, ob, _ in _WORKER_OBST:
            if _bbox_gap(sb_m, ob) > min(limit, best):
                continue
            if s_m is None:
                s_m = _translate_ocp(s, dx, dy, dz)
            d = _dist_ocp(s_m, o)
            if d < best:
                best = d
    return key, label, best


def frame_sets():
    """(X obstacles, Y obstacles, carriage items): the frame minus what the carriage / gantry rides on."""

    frame = sz.leaf_solids(sz.FRAME_STEP)

    def carriage_block(s):
        bb = _fast_bbox(s.wrapped)
        return 0 < bb[0] and bb[3] < 100

    def in_gantry(label, s):
        if any(k in label for k in GANTRY_KEYS):
            return True
        bb = _fast_bbox(s.wrapped)
        (x0, x1), (y0, y1), (z0, z1) = GANTRY_BOX
        return x0 <= bb[0] and bb[3] <= x1 and y0 <= bb[1] and bb[4] <= y1 and z0 <= bb[2] and bb[5] <= z1

    x_obst = [s for label, s in frame if not ("05048" in label or "R256C" in label or ("MGN9HZ1C" in label and carriage_block(s)))]
    y_obst = [s for label, s in frame if not in_gantry(label, s)]
    carriage = [(BLOCK, Compound(children=[s for label, s in frame if "MGN9HZ1C" in label and carriage_block(s)])),
                (RAIL, Compound(children=sz.select(frame, "R256C"))), (BEAM, Compound(children=sz.select(frame, "05048")))]
    return x_obst, y_obst, carriage


def check_static(items, pool: ProcessPoolExecutor) -> list[str]:
    failures, gaps = [], []
    info: dict[str, tuple[BBox, list[tuple[TopoDS_Shape, BBox]]]] = {}
    ser_cache: dict[int, bytes] = {}

    def ser_sols(sols: list[tuple[TopoDS_Shape, BBox]], other_box: BBox, pad: float):
        out = []
        for s, b in sols:
            if _bbox_gap(b, other_box) <= pad:
                k = id(s)
                if k not in ser_cache:
                    ser_cache[k] = _serialize(s)
                out.append((ser_cache[k], b))
        return out

    for label, shape, _ in items:
        info[label] = _solids_boxes(shape)

    tasks = []
    for (la, _, _), (lb, _, _) in combinations(items, 2):
        if (la in STOCK and lb in STOCK) or lb in _other_variant(la):
            continue
        pair = frozenset((la, lb))
        is_contact = pair in CONTACTS
        limit = 0.0 if is_contact else REPORT_BELOW
        ba_all, sols_a = info[la]
        bb_all, sols_b = info[lb]
        if _bbox_gap(ba_all, bb_all) > limit:
            continue
        sa_near = ser_sols(sols_a, bb_all, limit)
        sb_near = ser_sols(sols_b, ba_all, limit)
        if not sa_near or not sb_near:
            continue
        tasks.append((la, lb, is_contact, THREADED.get(pair, MAX_OVERLAP), REPORT_BELOW, sa_near, sb_near))

    for la, lb, is_contact, max_vol, vol, g in pool.map(_worker_static_pair, tasks):
        if vol > max_vol:
            failures.append(f"OVERLAP {la} <-> {lb}: {vol:.2f} mm3")
            continue
        if is_contact:
            continue
        if g < REPORT_BELOW:
            gaps.append((g, la, lb))
        if g < MIN_GAP:
            failures.append(f"GAP {la} <-> {lb}: {g:.2f} mm < {MIN_GAP}")

    print("Tightest gaps (not meant to touch):")
    for g, la, lb in sorted(gaps):
        print(f"   {g:5.2f} mm  {la} <-> {lb}")
    return failures


def check_bed(items, bed_result, pool: ProcessPoolExecutor) -> list[str]:
    bed_items_raw, above_sheet, full_sols_raw = bed_result
    failures = []
    # Check internal bed-stack overlaps in parallel across all workers
    bed_tasks = []
    for (la, ba_all, sols_a), (lb, bb_all, sols_b) in combinations(bed_items_raw, 2):
        if _bbox_gap(ba_all, bb_all) > 0.0:
            continue
        sa_near = [(d, b) for d, b in sols_a if _bbox_gap(b, bb_all) <= 0.0]
        sb_near = [(d, b) for d, b in sols_b if _bbox_gap(b, ba_all) <= 0.0]
        if sa_near and sb_near:
            bed_tasks.append((la, lb, True, MAX_OVERLAP, 0.0, sa_near, sb_near))
    for la, lb, _, max_vol, vol, _ in pool.map(_worker_static_pair, bed_tasks):
        if vol > max_vol:
            failures.append(f"BED OVERLAP {la} <-> {lb}: {vol:.2f} mm3")
    tip_y = sz.REAL_NOZZLE_TIP[1]
    mount = [(label, shape) for label, shape, _ in items if label not in (mi.NEXTRUDER, mi.PCB)]
    # Fast AABB finds the lowest candidates; exact bounding_box() only on those near the minimum
    fast_mins = [(label, _solids_boxes(shape)[0][1], shape) for label, shape in mount]
    approx_lo = min(y for _, y, _ in fast_mins)
    near_lo = [(label, shape.bounding_box().min.Y) for label, y, shape in fast_mins if y <= approx_lo + 1.0]
    lowest_label, lowest = min(near_lo, key=lambda t: t[1])
    margin = lowest - tip_y - above_sheet
    print(f"Bed at Z = 0: highest bed feature {above_sheet:.2f} mm above the sheet; lowest mount part "
          f"({lowest_label}) {lowest - tip_y:.2f} mm above the nozzle tip -> {margin:+.2f} mm")
    if margin < 1.0:
        failures.append(f"BED: {lowest_label} only {margin:.2f} mm above the bed's highest feature at Z = 0")
    over = sz.BED_SHEET_TOP_Y + sz.BED_RAISE + sz.BED_MAX_EXTRA_LIFT - tip_y
    print(f"Bed at full lift: sheet {over:+.2f} mm above the nozzle tip (stock "
          f"{sz.BED_SHEET_TOP_Y + sz.BED_MAX_EXTRA_LIFT - sz.STOCK_NOZZLE_TIP[1]:+.2f})")
    if over < 0.3:
        failures.append(f"BED: the sheet cannot reach the nozzle ({over:+.2f} mm)")

    bf_all = _union_bbox([b for _, b in full_sols_raw])
    # Check mount parts vs full-lift bed in parallel (reusing static worker!)
    tasks = []
    for label, shape in mount:
        ba_all, sols_a = _solids_boxes(shape)
        if _bbox_gap(ba_all, bf_all) > REPORT_BELOW:
            continue
        sa_near = [(_serialize(s), b) for s, b in sols_a if _bbox_gap(b, bf_all) <= REPORT_BELOW]
        sb_near = [(d, b) for d, b in full_sols_raw if _bbox_gap(b, ba_all) <= REPORT_BELOW]
        if sa_near and sb_near:
            tasks.append((label, "BED_FULL", False, MAX_OVERLAP, REPORT_BELOW, sa_near, sb_near))
    for label, _, _, _, _, g in pool.map(_worker_static_pair, tasks):
        if g < MIN_GAP:
            failures.append(f"BED at full lift hits {label} (gap {g:.2f} mm)")

    # Check Nextruder solids vs full-lift bed
    full_sols = [(_deserialize(d), b) for d, b in full_sols_raw]
    nextruder = dict((label, shape) for label, shape, _ in items)[mi.NEXTRUDER]
    hits = []
    for s in nextruder.solids():
        sb = _fast_bbox(s.wrapped)
        if _bbox_gap(sb, bf_all) > 0.0:
            continue
        vol = sum(_common_vol(s.wrapped, sf) for sf, bf in full_sols if _bbox_gap(sb, bf) <= 0.0)
        if vol > MAX_OVERLAP:
            hits.append(s)
    bad = [s for s in hits if s.bounding_box().min.Y > tip_y + NOZZLE_REACH_BELOW_SHEET]
    print(f"Bed at full lift vs Nextruder: {len(hits)} solid(s) reach the bed, all within "
          f"{NOZZLE_REACH_BELOW_SHEET} mm of the tip" if not bad else f"{len(bad)} Nextruder solid(s) above the tip hit the bed")
    if bad:
        failures.append(f"BED at full lift hits {len(bad)} Nextruder solid(s) other than the nozzle")
    return failures


def check_travel(items, x_obst_raw: list[tuple[bytes, BBox]], y_obst_raw: list[tuple[bytes, BBox]],
                 n_workers: int, t0: float = 0.0) -> list[str]:
    failures = []
    by_label = dict((label, shape) for label, shape, _ in items)
    tip = sz.NEXTRUDER_TIP

    def _stamp(msg: str) -> None:
        prefix = f"[{time.time() - t0:.1f} s] " if t0 else ""
        print(f"{prefix}{msg}", flush=True)

    _stamp("travel: X min / X max started...")
    item_sols_raw: dict[str, list[tuple[bytes, BBox]]] = {}
    for label, shape in by_label.items():
        _, sols = _solids_boxes(shape)
        item_sols_raw[label] = [(_serialize(s), b) for s, b in sols]

    stock_switch = by_label[mi.SWITCH].moved(sz.x_switch_location().inverse())
    _, sw_sols = _solids_boxes(stock_switch)
    stock_sw_raw = [(_serialize(s), b) for s, b in sw_sols]

    x_obst_local = [(_deserialize(d), b) for d, b, _ in x_obst_raw]

    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_travel_worker,
                             initargs=(x_obst_raw, True)) as xpool:
        sw_tasks = [("__stock_sw__", stock_sw_raw, -1, 150.0)] + [
            (name, item_sols_raw[name], -1, 150.0) for name in SWITCHES
        ]
        # First check the rightmost simple items to establish a tight X-max bound for the top-4 stops,
        # then sweep remaining (heavier) items with max_travel capped to the 4th stop + 1 mm!
        xmax_order = sorted(by_label.keys(), key=lambda l: -_solids_boxes(by_label[l])[0][3])
        heavy = {mi.NEXTRUDER, mi.PCB}
        fast_items = [l for l in xmax_order if l not in heavy]
        heavy_items = [l for l in xmax_order if l in heavy]
        sw_futs = [xpool.submit(_worker_travel_item, t) for t in sw_tasks]
        xmax_fast_futs = [xpool.submit(_worker_travel_item, (l, item_sols_raw[l], +1, 150.0)) for l in fast_items]

        sw_results = dict(f.result() for f in sw_futs)
        fast_stops = sorted((dx, label) for label, dx in (f.result() for f in xmax_fast_futs))
        cap = (fast_stops[3][0] + 1.0) if len(fast_stops) >= 4 else 150.0
        xmax_heavy_futs = [xpool.submit(_worker_travel_item, (l, item_sols_raw[l], +1, cap)) for l in heavy_items]
        dx_min_stock = sw_results["__stock_sw__"]
        x0 = sz.STOCK_NOZZLE_TIP[0] - dx_min_stock - sz.STOCK_X_ENDSTOP
        x_end = x0 + sz.PRINT_SIZE
        print(f"X: stock switch touches the seat after {dx_min_stock:.2f} mm -> stock print area X {x0:.2f}..{x_end:.2f}")

        ot_futs = []
        x_endstops = {}
        for name in SWITCHES:
            dx_min = sw_results[name]
            switch = by_label[name]
            moved = switch.moved(Pos(-dx_min, 0, 0))
            mbb, _ = _solids_boxes(moved)
            near_obst = [Compound(o) for o, ob in x_obst_local if _bbox_gap(mbb, ob) <= 2.0]
            d, p_sw, p_fr = _contact(moved, Compound(children=near_obst))
            leading = abs(p_sw[0] - moved.bounding_box().min.X) < 0.3 and abs(p_fr[0] - sz.LEFT_SEAT_FACE_X) < 0.3
            press = switch.moved(Pos(-dx_min - 0.3, 0, 0))
            pbb, p_sols = _solids_boxes(press)
            z_span = 0.0
            for o, ob in x_obst_local:
                if _bbox_gap(pbb, ob) > 0.0:
                    continue
                for sw_s, sw_b in p_sols:
                    if _bbox_gap(sw_b, ob) > 0.0:
                        continue
                    c = BRepAlgoAPI_Common(sw_s, o)
                    if c.IsDone() and _volume(c.Shape()) > 1e-4:
                        bb = Compound(c.Shape()).bounding_box()
                        z_span = max(z_span, bb.max.Z - bb.min.Z)
            print(f"X min ({name}): touches the seat after {dx_min:.2f} mm, "
                  f"{'with its plunger / lever on the seat face' if leading else 'NOT with its plunger / lever'} at "
                  f"({p_fr[0]:.2f}, {p_fr[1]:.2f}, {p_fr[2]:.2f}); 0.3 mm deeper it is engaged over Z {z_span:.2f} mm")
            if not leading or z_span < 1.0:
                failures.append(f"X min ({name}): plunger / lever contact={leading}, engaged {z_span:.2f} mm")
            for label in by_label:
                if label == name or label in _other_variant(name):
                    continue
                ot_futs.append(xpool.submit(_worker_gap_shift, (name, label, item_sols_raw[label],
                                                                -(dx_min + OVERTRAVEL), 0.0, 0.0, REPORT_BELOW)))
            x_endstops[name] = tip[0] - dx_min - x0

        ot_by_sw: dict[str, list[tuple[str, float]]] = {name: [] for name in SWITCHES}
        for f in ot_futs:
            sw_name, label, g = f.result()
            ot_by_sw[sw_name].append((label, g))
        for name in SWITCHES:
            for label, g in ot_by_sw[name]:
                if g < MIN_GAP:
                    failures.append(f"X min ({name}, +{OVERTRAVEL} mm over-travel): {label} hits the frame (gap {g:.2f} mm)")
                elif g < REPORT_BELOW:
                    print(f"   ({name}) +{OVERTRAVEL} mm over-travel: {label} {g:.2f} mm from the frame")

        stops = sorted(fast_stops + [(dx, label) for label, dx in (f.result() for f in xmax_heavy_futs)])
        dx_max, first = stops[0]
        reach = tip[0] + dx_max - OVERTRAVEL
        short_x = x_end - reach
        print(f"X max: {first} touches the frame after {dx_max:.2f} mm; nozzle reach {reach:.2f} "
              f"(stock print area X {x0:.2f}..{x_end:.2f}, margin {reach - x_end:+.2f} mm)")
        for dx, label in stops[1:4]:
            print(f"   then {label} after {dx:.2f} mm")
        shift_x = round(short_x + 0.1, 1) if short_x > 0 else 0.0
        if shift_x > 0:
            left_sheet = (x0 - shift_x) - sz.BED_SHEET_X[0]
            print(f"   move the print area {shift_x} mm toward the left ({left_sheet:.2f} mm sheet left beside it)")
            if left_sheet < 1.0:
                failures.append(f"X max: print area cannot move {shift_x} mm toward the left (sheet ends)")
        for name, x_endstop in x_endstops.items():
            # Shift print origin X = 0 left by shift_x so 0..152.4 stays on the sheet and within reach
            x_endstop_s = x_endstop + shift_x
            x_max_s = (reach - (x0 - shift_x))
            if x_endstop_s > 0.0:
                failures.append(f"X min ({name}): nozzle cannot reach shifted left edge (endstop {x_endstop_s:+.1f})")
            print(f"   firmware [stepper_x] with the {name}: position_endstop = position_min = {x_endstop_s:.1f}, "
                  f"position_max <= {x_max_s:.1f} (stock {sz.STOCK_X_ENDSTOP:g} / {sz.STOCK_X_MAX:g})")

    # Y checks in parallel
    _stamp("travel: Y rear / Y front started...")
    z_y0 = sz.STOCK_NOZZLE_TIP[2] + sz.Y_REAR_DZ + sz.STOCK_Y_ENDSTOP
    cooler_labels = {x for labels in COOLERS.values() for x in labels}
    y_tasks = []
    cooler_meta = {}
    for cooler, labels in COOLERS.items():
        mine = {label: shape for label, shape in by_label.items() if label not in _other_variant(labels[0])}
        front = max(shape.bounding_box().max.Z for shape in mine.values()) + sz.Y_FRONT_DZ
        door = sz.DOOR_SEAL_Z - front
        loss = max(0.0, round(DOOR_MIN - door + 0.05, 1)) if cooler in ACCEPTED_FRONT_LOSS else 0.0
        cooler_meta[cooler] = (front, door, loss)
        for name, dz in (("Y rear (homed)", sz.Y_REAR_DZ), ("Y front", sz.Y_FRONT_DZ - loss)):
            for label in mine:
                if cooler != next(iter(COOLERS)) and label not in cooler_labels:
                    continue
                y_tasks.append(((cooler, name), label, item_sols_raw[label], 0.0, 0.0, dz, REPORT_BELOW))

    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_travel_worker,
                             initargs=(y_obst_raw, False)) as ypool:
        y_results = list(ypool.map(_worker_gap_shift, y_tasks))

    for cooler in COOLERS:
        front, door, loss = cooler_meta[cooler]
        print(f"Y front ({cooler} cooling): frontmost point at Z {front:.2f}, door seal {sz.DOOR_SEAL_Z:.2f} "
              f"({door:+.2f} mm)" + (f" -> the front Y limit moves {loss:.1f} mm back" if loss else ""))
        if door + loss < DOOR_MIN:
            failures.append(f"Y front ({cooler} cooling): {door:.2f} mm to the door seal")
        for (c, yname), label, g in y_results:
            if c != cooler:
                continue
            if g < MIN_GAP:
                failures.append(f"{yname}: {label} hits the frame (gap {g:.2f} mm)")
            elif g < REPORT_BELOW:
                print(f"   {yname}: {label} {g:.2f} mm from the frame")
        z_rear, z_front = tip[2] + sz.Y_REAR_DZ, tip[2] + sz.Y_FRONT_DZ - loss
        short = z_y0 - z_front
        print(f"   Y reach: nozzle Z {z_rear:.2f}..{z_front:.2f}, stock print area Z {z_y0 - sz.PRINT_SIZE:.2f}..{z_y0:.2f}"
              f" -> {max(short, 0):.2f} mm short at the front")
        if short > 0:
            shift_y = round(short + 0.1, 1)
            rear_sheet = (z_y0 - shift_y - sz.PRINT_SIZE) - sz.BED_SHEET_Z[0]
            y_end = z_y0 - shift_y - z_rear
            y_min = z_y0 - shift_y - z_front
            print(f"   move the print area {shift_y} mm toward the rear ({rear_sheet:.2f} mm sheet left behind it): "
                  f"[stepper_y] position_endstop = position_max = {y_end:.1f}, position_min = {y_min:.1f}"
                  f" (stock {sz.STOCK_Y_ENDSTOP:g} / {sz.STOCK_Y_MIN:g})")
            if rear_sheet < 1.0:
                failures.append(f"Y ({cooler} cooling): print area cannot move {shift_y} mm toward the rear (sheet ends)")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--travel", action="store_true", help="also check the X / Y travel envelope")
    parser.add_argument("--travel-only", action="store_true", help="only the travel checks (skips static and bed)")
    parser.add_argument("-j", "--jobs", type=int, default=min(12, os.cpu_count() or 4),
                        help="worker processes (default: min(12, cpu_count))")
    args = parser.parse_args()
    if todo := build.stale():
        print("FAIL: generated outputs are stale; run `python -X utf8 -m cad.build` first")
        for t, why in todo:
            print(f"   {t.module} ({why})")
        return 1
    t0 = time.time()
    n_workers = max(1, args.jobs)

    # Load the 34 MB frame STEP, 20 MB bed STEP, and integration scene concurrently!
    print(f"[{time.time() - t0:.1f} s] loading scene ({n_workers} workers)...", flush=True)
    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        frame_fut = pool.submit(_worker_load_frame)
        bed_fut = None if args.travel_only else pool.submit(_worker_load_bed)
        items, _ = mi.scene()
        x_obst_raw, y_obst_raw, carriage_raw = frame_fut.result()
        carriage = [(label, Compound(_deserialize(data))) for label, data in carriage_raw]
        static = items + [(label, shape, None) for label, shape in carriage]
        print(f"[{time.time() - t0:.1f} s] scene loaded", flush=True)
        failures = []
        if not args.travel_only:
            print(f"[{time.time() - t0:.1f} s] static started...", flush=True)
            failures += check_static(static, pool)
            print(f"[{time.time() - t0:.1f} s] static done", flush=True)
            print(f"[{time.time() - t0:.1f} s] bed started...", flush=True)
            failures += check_bed(items, bed_fut.result(), pool)
            print(f"[{time.time() - t0:.1f} s] bed done", flush=True)
    if args.travel or args.travel_only:
        print(f"[{time.time() - t0:.1f} s] travel started...", flush=True)
        failures += check_travel(items, x_obst_raw, y_obst_raw, n_workers, t0=t0)
        print(f"[{time.time() - t0:.1f} s] travel done", flush=True)
    if failures:
        print("FAIL")
        for f in failures:
            print("  ", f)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
