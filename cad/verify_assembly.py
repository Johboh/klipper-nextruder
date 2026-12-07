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

Run: ``.venv\\Scripts\\python -X utf8 cad/verify_assembly.py [--travel]`` (``--travel``
loads the frame and takes several minutes: run it in the background).
"""

from __future__ import annotations

import argparse
import sys
import time
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from build123d import Box, Compound, Pos  # noqa: E402
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common  # noqa: E402
from OCP.BRepExtrema import BRepExtrema_DistShapeShape  # noqa: E402
from OCP.BRepGProp import BRepGProp  # noqa: E402
from OCP.GProp import GProp_GProps  # noqa: E402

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
                                    # PCB holder foot: M3x5 (modelled Ø3.0), 3 mm in a Ø2.5 tap hole
                                    frozenset((mi.HOLDER_SCREWS, asm.TOP_BRIDGE)): 8.0}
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
    (mi.HOLDER_SCREWS, asm.TOP_BRIDGE),     # its M3x5 in the bridge's tapped hole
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
# Part-cooling options that may stop short of the front Y limit to keep the door clear (the 5020: agreed
# 2026-12-06, it keeps the 8.5 mm air gap to the heatsink fan and gives up Y travel instead).
ACCEPTED_FRONT_LOSS: tuple[str, ...] = ("5020",)
DOOR_MIN: float = 2.0
STOCK = (mi.CLAMPS, BLOCK, RAIL, BEAM)


def _other_variant(label: str) -> tuple[str, ...]:
    """Labels of the options that cannot be fitted together with label (the other options of its choice)."""

    for choice in CHOICES:
        mine = [k for k, v in choice.items() if label in v]
        if mine:
            return tuple(x for k, v in choice.items() if k != mine[0] for x in v)
    return ()


GANTRY_KEYS = ("05048", "R256C", "MGN9HZ1C", "05049", "05050", "03017")
GANTRY_BOX = ((-108.6, 183.6), (146.0, 208.5), (337.0, 384.0))  # seats, beam ends and their screws
NOZZLE_REACH_BELOW_SHEET = 1.2  # the nozzle may press into the sheet by the bed's over-travel


def _volume(shape) -> float:
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props)
    return props.Mass()


def _overlap(a, b) -> float:
    if not a.bounding_box().overlaps(b.bounding_box()):
        return 0.0
    total = 0.0
    for sa in a.solids():
        ba = sa.bounding_box()
        for sb in b.solids():
            if not ba.overlaps(sb.bounding_box()):
                continue
            common = BRepAlgoAPI_Common(sa.wrapped, sb.wrapped)
            if common.IsDone():
                total += max(0.0, _volume(common.Shape()))
    return total


def _gap(a, b, limit: float = 1e9) -> float:
    """Minimum distance between a and b (solid by solid); > limit if every bounding box is farther."""

    best = float("inf")
    for sa in a.solids():
        ba = sa.bounding_box()
        for sb in b.solids():
            bb = sb.bounding_box()
            far = max(ba.min.X - bb.max.X, bb.min.X - ba.max.X, ba.min.Y - bb.max.Y, bb.min.Y - ba.max.Y,
                      ba.min.Z - bb.max.Z, bb.min.Z - ba.max.Z)
            if far > min(limit, best):
                continue
            ext = BRepExtrema_DistShapeShape(sa.wrapped, sb.wrapped)
            if ext.IsDone():
                best = min(best, ext.Value())
    return best


def _contact(a, b):
    """(distance, point on a, point on b) of the closest pair of solids."""

    best = (float("inf"), None, None)
    for sa in a.solids():
        for sb in b.solids():
            ext = BRepExtrema_DistShapeShape(sa.wrapped, sb.wrapped)
            if ext.IsDone() and ext.Value() < best[0]:
                p, q = ext.PointOnShape1(1), ext.PointOnShape2(1)
                best = (ext.Value(), (p.X(), p.Y(), p.Z()), (q.X(), q.Y(), q.Z()))
    return best


def _near(shape, obstacles: list, dx: float, margin: float = 2.0) -> Compound | None:
    """Obstacles whose bounding boxes meet shape's box swept by dx along X (+ margin)."""

    sb = shape.bounding_box()
    lo, hi = sb.min.X + min(dx, 0) - margin, sb.max.X + max(dx, 0) + margin
    out = [o for o in obstacles
           if o.bounding_box().max.X > lo and o.bounding_box().min.X < hi
           and o.bounding_box().max.Y > sb.min.Y - margin and o.bounding_box().min.Y < sb.max.Y + margin
           and o.bounding_box().max.Z > sb.min.Z - margin and o.bounding_box().min.Z < sb.max.Z + margin]
    return Compound(children=out) if out else None


_SOLIDS_CACHE: dict[int, list] = {}


def _solids_with_boxes(obstacles: list) -> list:
    """(solid, bounding box) of every obstacle solid (cached per obstacle list)."""

    key = id(obstacles)
    if key not in _SOLIDS_CACHE:
        _SOLIDS_CACHE[key] = [(o, o.bounding_box()) for c in obstacles for o in c.solids()]
    return _SOLIDS_CACHE[key]


MIN_STEP: float = 0.25  # mm; no stock rib or plate is thinner than this


def _travel(shape, obstacles: list, direction: int, max_travel: float = 150.0) -> float:
    """How far shape moves along +-X before it touches an obstacle.

    Moving along X, a solid stays inside the box its bounding box sweeps, so each
    obstacle solid is first cut to that box: what is left is all it can ever touch
    (most pairs drop out here).  The remaining pairs are stepped by their distance
    (at least MIN_STEP, then bisected back to the contact), nearest first; a pair
    is skipped once its bounding-box gap is beyond the best stop found.
    """

    pairs = []
    for s in shape.solids():
        sb = s.bounding_box()
        x0 = sb.min.X - (max_travel if direction < 0 else 0.0)
        x1 = sb.max.X + (max_travel if direction > 0 else 0.0)
        sweep = None
        for o, ob in _solids_with_boxes(obstacles):
            if (ob.max.Y < sb.min.Y or ob.min.Y > sb.max.Y or ob.max.Z < sb.min.Z or ob.min.Z > sb.max.Z
                    or ob.max.X < x0 or ob.min.X > x1):
                continue
            if sweep is None:
                sweep = Pos((x0 + x1) / 2, sb.center().Y, sb.center().Z) * Box(x1 - x0, sb.size.Y + 0.02, sb.size.Z + 0.02)
            cut = o & sweep
            if cut is None or not cut.solids():
                continue
            cb = cut.bounding_box()
            start = cb.min.X - sb.max.X if direction > 0 else sb.min.X - cb.max.X
            pairs.append((max(start, 0.0), s, cut))
    pairs.sort(key=lambda p: p[0])

    def touching(s, o, t):
        ext = BRepExtrema_DistShapeShape(s.moved(Pos(direction * t, 0, 0)).wrapped, o.wrapped)
        return (ext.Value() if ext.IsDone() else 0.0)

    best = max_travel
    for start, s, o in pairs:
        if start >= best:
            break
        t_prev, t = start, start
        while t < best:
            d = touching(s, o, t)
            if d < 0.01:
                lo, hi = t_prev, t      # free at lo (or lo == hi), touching at hi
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


def frame_sets():
    """(X obstacles, Y obstacles, carriage items): the frame minus what the carriage / gantry rides on."""

    frame = sz.leaf_solids(sz.FRAME_STEP)

    def carriage_block(s):
        bb = s.bounding_box()
        return 0 < bb.min.X and bb.max.X < 100

    def in_gantry(label, s):
        if any(k in label for k in GANTRY_KEYS):
            return True
        bb = s.bounding_box()
        (x0, x1), (y0, y1), (z0, z1) = GANTRY_BOX
        return x0 <= bb.min.X and bb.max.X <= x1 and y0 <= bb.min.Y and bb.max.Y <= y1 and z0 <= bb.min.Z and bb.max.Z <= z1

    x_obst = [s for label, s in frame if not ("05048" in label or "R256C" in label or ("MGN9HZ1C" in label and carriage_block(s)))]
    y_obst = [s for label, s in frame if not in_gantry(label, s)]
    carriage = [(BLOCK, Compound(children=[s for label, s in frame if "MGN9HZ1C" in label and carriage_block(s)])),
                (RAIL, Compound(children=sz.select(frame, "R256C"))), (BEAM, Compound(children=sz.select(frame, "05048")))]
    return x_obst, y_obst, carriage


def check_static(items) -> list[str]:
    failures, gaps = [], []
    for (la, a, _), (lb, b, _) in combinations(items, 2):
        if (la in STOCK and lb in STOCK) or lb in _other_variant(la):
            continue
        pair = frozenset((la, lb))
        vol = _overlap(a, b)
        if vol > THREADED.get(pair, MAX_OVERLAP):
            failures.append(f"OVERLAP {la} <-> {lb}: {vol:.2f} mm3")
            continue
        if pair in CONTACTS:
            continue
        g = _gap(a, b, REPORT_BELOW)
        if g < REPORT_BELOW:
            gaps.append((g, la, lb))
        if g < MIN_GAP:
            failures.append(f"GAP {la} <-> {lb}: {g:.2f} mm < {MIN_GAP}")
    print("Tightest gaps (not meant to touch):")
    for g, la, lb in sorted(gaps):
        print(f"   {g:5.2f} mm  {la} <-> {lb}")
    return failures


def check_bed(items) -> list[str]:
    failures = []
    bed = bed_raise.scene()
    for (la, a, _), (lb, b, _) in combinations(bed, 2):
        vol = _overlap(a, b)
        if vol > MAX_OVERLAP:
            failures.append(f"BED OVERLAP {la} <-> {lb}: {vol:.2f} mm3")
    tip_y = sz.NEXTRUDER_TIP[1]
    raised = dict((label, shape) for label, shape, _ in bed)[bed_raise.BED]
    sheet_y = sz.BED_SHEET_TOP_Y + sz.BED_RAISE
    above_sheet = raised.bounding_box().max.Y - sheet_y
    mount = [(label, shape) for label, shape, _ in items if label not in (mi.NEXTRUDER, mi.PCB)]
    lowest_label, lowest = min(((label, shape.bounding_box().min.Y) for label, shape in mount), key=lambda t: t[1])
    margin = lowest - tip_y - above_sheet
    print(f"Bed at Z = 0: highest bed feature {above_sheet:.2f} mm above the sheet; lowest mount part "
          f"({lowest_label}) {lowest - tip_y:.2f} mm above the nozzle tip -> {margin:+.2f} mm")
    if margin < 1.0:
        failures.append(f"BED: {lowest_label} only {margin:.2f} mm above the bed's highest feature at Z = 0")
    full = Compound(children=[shape for _, shape, _ in bed_raise.scene(lift=sz.BED_MAX_EXTRA_LIFT)])
    over = sz.BED_SHEET_TOP_Y + sz.BED_RAISE + sz.BED_MAX_EXTRA_LIFT - tip_y
    print(f"Bed at full lift: sheet {over:+.2f} mm above the nozzle tip (stock "
          f"{sz.BED_SHEET_TOP_Y + sz.BED_MAX_EXTRA_LIFT - sz.STOCK_NOZZLE_TIP[1]:+.2f})")
    if over < 0.3:
        failures.append(f"BED: the sheet cannot reach the nozzle ({over:+.2f} mm)")
    for label, shape in mount:
        g = _gap(shape, full, REPORT_BELOW)
        if g < MIN_GAP:
            failures.append(f"BED at full lift hits {label} (gap {g:.2f} mm)")
    nextruder = dict((label, shape) for label, shape, _ in items)[mi.NEXTRUDER]
    hits = [s for s in nextruder.solids() if _overlap(s, full) > MAX_OVERLAP]
    deepest = max((tip_y + NOZZLE_REACH_BELOW_SHEET - s.bounding_box().min.Y for s in hits), default=0.0)
    bad = [s for s in hits if s.bounding_box().min.Y > tip_y + NOZZLE_REACH_BELOW_SHEET]
    print(f"Bed at full lift vs Nextruder: {len(hits)} solid(s) reach the bed, all within "
          f"{NOZZLE_REACH_BELOW_SHEET} mm of the tip" if not bad else f"{len(bad)} Nextruder solid(s) above the tip hit the bed")
    if bad:
        failures.append(f"BED at full lift hits {len(bad)} Nextruder solid(s) other than the nozzle")
    return failures


def check_travel(items, x_obst, y_obst) -> list[str]:
    failures = []
    by_label = dict((label, shape) for label, shape, _ in items)
    tip = sz.NEXTRUDER_TIP

    # Stock print area in world X (same bed mapping kept): the stock nozzle is at X = -10
    # (position_endstop) when the stock switch touches the seat.
    stock_switch = by_label[mi.SWITCH].moved(sz.x_switch_location().inverse())
    dx_min_stock = _travel(stock_switch, x_obst, -1)
    x0 = sz.STOCK_NOZZLE_TIP[0] - dx_min_stock - sz.STOCK_X_ENDSTOP
    x_end = x0 + sz.PRINT_SIZE
    print(f"X: stock switch touches the seat after {dx_min_stock:.2f} mm -> stock print area X {x0:.2f}..{x_end:.2f}")

    # X min, per switch option: it must touch the seat's face first with its plunger / lever
    x_endstops = {}
    for name in SWITCHES:
        switch = by_label[name]
        dx_min = _travel(switch, x_obst, -1)
        moved = switch.moved(Pos(-dx_min, 0, 0))
        d, p_sw, p_fr = _contact(moved, _near(moved, x_obst, 0.0))
        leading = abs(p_sw[0] - moved.bounding_box().min.X) < 0.3 and abs(p_fr[0] - sz.LEFT_SEAT_FACE_X) < 0.3
        press = switch.moved(Pos(-dx_min - 0.3, 0, 0))
        z_span = 0.0
        for e in _near(press, x_obst, 0.0).solids():
            for sw in press.solids():
                if not sw.bounding_box().overlaps(e.bounding_box()):
                    continue
                c = BRepAlgoAPI_Common(sw.wrapped, e.wrapped)
                if _volume(c.Shape()) > 1e-4:
                    bb = Compound(c.Shape()).bounding_box()
                    z_span = max(z_span, bb.max.Z - bb.min.Z)
        print(f"X min ({name}): touches the seat after {dx_min:.2f} mm, "
              f"{'with its plunger / lever on the seat face' if leading else 'NOT with its plunger / lever'} at "
              f"({p_fr[0]:.2f}, {p_fr[1]:.2f}, {p_fr[2]:.2f}); 0.3 mm deeper it is engaged over Z {z_span:.2f} mm")
        if not leading or z_span < 1.0:
            failures.append(f"X min ({name}): plunger / lever contact={leading}, engaged {z_span:.2f} mm")
        shift = Pos(-(dx_min + OVERTRAVEL), 0, 0)
        for label, shape in by_label.items():
            if label == name or label in _other_variant(name):
                continue
            near = _near(shape.moved(shift), x_obst, 0.0)
            g = _gap(shape.moved(shift), near, REPORT_BELOW) if near else float("inf")
            if g < MIN_GAP:
                failures.append(f"X min ({name}, +{OVERTRAVEL} mm over-travel): {label} hits the frame (gap {g:.2f} mm)")
            elif g < REPORT_BELOW:
                print(f"   +{OVERTRAVEL} mm over-travel: {label} {g:.2f} mm from the frame")
        x_endstops[name] = tip[0] - dx_min - x0

    # X max: first contact of anything on the carriage
    stops = sorted((_travel(shape, x_obst, +1), label) for label, shape in by_label.items())
    dx_max, first = stops[0]
    reach = tip[0] + dx_max - OVERTRAVEL
    print(f"X max: {first} touches the frame after {dx_max:.2f} mm; nozzle reach {reach:.2f} "
          f"(stock print area X {x0:.2f}..{x_end:.2f}, margin {reach - x_end:+.2f} mm)")
    for dx, label in stops[1:4]:
        print(f"   then {label} after {dx:.2f} mm")
    if reach < x_end:
        failures.append(f"X max: nozzle reaches only {reach:.2f}, print area ends at {x_end:.2f}")
    for name, x_endstop in x_endstops.items():
        print(f"   firmware [stepper_x] with the {name}: position_endstop = position_min = {x_endstop:.1f}, "
              f"position_max <= {reach - x0:.1f} (stock {sz.STOCK_X_ENDSTOP:g} / {sz.STOCK_X_MAX:g})")

    # Y, per part-cooling option: rear (homed) and front limits against the fixed frame and the door
    z_y0 = sz.STOCK_NOZZLE_TIP[2] + sz.Y_REAR_DZ + sz.STOCK_Y_ENDSTOP
    cooler_labels = {x for labels in COOLERS.values() for x in labels}
    for cooler, labels in COOLERS.items():
        mine = {label: shape for label, shape in by_label.items() if label not in _other_variant(labels[0])}
        front = max(shape.bounding_box().max.Z for shape in mine.values()) + sz.Y_FRONT_DZ
        door = sz.DOOR_SEAL_Z - front
        loss = max(0.0, round(DOOR_MIN - door + 0.05, 1)) if cooler in ACCEPTED_FRONT_LOSS else 0.0
        print(f"Y front ({cooler} cooling): frontmost point at Z {front:.2f}, door seal {sz.DOOR_SEAL_Z:.2f} "
              f"({door:+.2f} mm)" + (f" -> the front Y limit moves {loss:.1f} mm back" if loss else ""))
        if door + loss < DOOR_MIN:
            failures.append(f"Y front ({cooler} cooling): {door:.2f} mm to the door seal")
        for name, dz in (("Y rear (homed)", sz.Y_REAR_DZ), ("Y front", sz.Y_FRONT_DZ - loss)):
            for label, shape in mine.items():
                if cooler != next(iter(COOLERS)) and label not in cooler_labels:
                    continue                  # checked with the first option already
                moved = shape.moved(Pos(0, 0, dz))
                mb = moved.bounding_box()
                near = [o for o in y_obst if o.bounding_box().overlaps(mb, tolerance=REPORT_BELOW)]
                if not near:
                    continue
                g = _gap(moved, Compound(children=near), REPORT_BELOW)
                if g < MIN_GAP:
                    failures.append(f"{name}: {label} hits the frame (gap {g:.2f} mm)")
                elif g < REPORT_BELOW:
                    print(f"   {name}: {label} {g:.2f} mm from the frame")
        # Y reach: printer Y grows toward the rear; Y = 0 is where the stock nozzle was at the front limit + 2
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
    args = parser.parse_args()
    if todo := build.stale():
        print("FAIL: generated outputs are stale; run `python -X utf8 -m cad.build` first")
        for t, why in todo:
            print(f"   {t.module} ({why})")
        return 1
    t0 = time.time()
    items, _ = mi.scene()
    x_obst, y_obst, carriage = frame_sets()
    static = items + [(label, shape, None) for label, shape in carriage]
    print(f"[{time.time() - t0:.0f} s] scene loaded", flush=True)
    failures = []
    if not args.travel_only:
        failures += check_static(static)
        print(f"[{time.time() - t0:.0f} s] static done", flush=True)
        failures += check_bed(items)
        print(f"[{time.time() - t0:.0f} s] bed done", flush=True)
    if args.travel or args.travel_only:
        failures += check_travel(items, x_obst, y_obst)
        print(f"[{time.time() - t0:.0f} s] travel done", flush=True)
    if failures:
        print("FAIL")
        for f in failures:
            print("  ", f)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
