# Parametric CAD Rules (build123d)

## Stack & Conventions
- Use `build123d` Builder mode (`with BuildPart()`, `with BuildSketch()`, `with BuildLine()`) exclusively. Never mix `cadquery` methods (`.workplane()`, `.faces(">Z")`).
- All units are millimeters (`MM = 1` default). Define user-tunable dimensions, tolerances, bolt pitches, and angles as typed constants at the top of each file.
- Always run Python with `-X utf8` on Windows (and pass `encoding="utf-8"` when writing files from scripts) so UTF-8 symbols (`°`, `Ø`, `±`) never break cp1252.

## Geometry & Topology Selectors
- **Planes & Positioning:** Use `Plane.XY`, `Plane.XZ`, `Plane.YZ`, `plane.offset(d)`, and `Pos(x, y, z) * Rot(rx, ry, rz)`.
- **Selectors:** Filter and sort topology via `.faces()`, `.edges()`, `.vertices()` chained with `.filter_by(Axis.Z)`, `.sort_by(Axis.Z)`, or `.group_by(Axis.Z)[-1]`.
- **Placing solids/sketches in Builder mode:** Inside `with BuildPart()`, `Pos(...) * Box(...)` still adds at the **origin** — always wrap in `with Locations(Pos(...) * Rot(...)): Box(..., mode=...)`. Likewise inside `BuildSketch`, use `with Locations(...): Rectangle(...)`, never `.moved(...)`. Check every built part's bounding box against its intended extents.
- **Model machined holes accurately & check internal walls:** Every CNC part defines its cuts in `features()` (one solid per feature as machined, using `cad.common.drilled_hole` with 118° drill points for blind holes, plus true counterbore/countersink cones) and calls `cad.common.check_hole_walls(cuts)` (`>= 0.8 mm` wall between any two features) before subtracting. Size every feature for its real cutting tool (e.g., 1/8" 90° chamfer bit cuts `<= 1.55 mm` radial width; inner corners `>= 2.0 mm` for a `Ø3.175` end mill).
- **No fillets ending on mating faces:** Select edges to fillet by position, not along a whole axis, so flush joints (e.g., top bridge front edge on front plate) stay square. Apply `fillet()` / `chamfer()` last and keep radii `<= wall_thickness * 0.45`.
- **Give `extrude` an explicit `dir` on hand-written polygons:** `Polygon` face normal follows vertex winding, not the sketch plane normal; pass `dir=` explicitly whenever extruding a custom polygon.
- **No coincident boolean faces before hollowing:** Cut overlapping shells at least `0.3 mm` inside each other's walls before unioning/subtracting to avoid OpenCASCADE null shapes.
- **Place each reference once:** Do not re-apply a frame transform to a loader that already returns a shape in that frame (e.g., `Blower.load()`). Print bounding boxes for placed references and parts.

## Output, Rendering & Verification Pipeline
- Every part script owns one STEP and one STL next to the script (never in an `exports/` folder) plus one multi-view PNG in `renders/` via `cad.common.export_part(part, "<part_name>", Path(__file__).parent, color=PART_COLORS[...])`.
- Both `cad.render.render_png` (parts & compact assemblies, exact HLR black outlines) and `cad.preview.render_preview` (large reference integration scenes, camera-relative key+fill lighting) use the exact per-pixel NumPy Z-buffer (`cad/_zbuf.py`) and support multi-row grids (`cols`) and wrapped legends.
- Assembly scripts import generated part STEPs, apply mating transforms, and export an assembly STEP plus a multi-view PNG (typically 4–6 angles for placements/assemblies) with a legend. They must not rebuild part geometry.
- Reference models (`cad/references/`) keep their STEP and PNG in `cad/references/renders/`, named after their measured dimensions (e.g., `5020`, `5015`), never upstream filenames.
- Always use PNG renders (`renders/*.png`), never SVGs. Visually inspect every updated PNG before finishing.
- **Rebuild derived outputs with `cad.build`:** After any CAD edit run `.venv\Scripts\python -X utf8 -m cad.build` (or `--all` after a checkout / renderer change). Every new script that writes an output gets an entry in `cad.build.TARGETS`. `cad/verify_assembly.py` refuses to run while anything is stale.
- **Run full verification:** Run `.venv\Scripts\python -X utf8 cad/verify_assembly.py` after any carriage, shroud, holder, endstop, or assembly change (add `--travel` whenever changing outer envelope, X-endstop, or cooling geometry). Any non-zero exit code is a blocking failure. Use `cad/verify_geometry.py` for single-part STEP equivalence checks.

## Fit Claims & Printer Geometry
- **Every fit/clearance claim in docs must come from `cad/verify_assembly.py` (or a scripted boolean / `BRepExtrema` check) on the real solids** with all retained stock parts present — never bounding-box arithmetic.
- **Reference crops must keep passing-through solids:** When extracting sub-assemblies from a full printer STEP, keep every solid whose bounding box intersects the region across all travel positions (e.g., 240 mm Z lead screws stay fixed to the frame when lifting the bed).
- **Inspect stock parts before designing:** Section stock parts, read hole axes via `BRepAdaptor_Surface(face).Cylinder().Axis()` (never face/edge bounding boxes), map ribbed/pocketed endstop contact faces with `BRepClass3d_SolidClassifier` at `0.5 mm` pitch, and keep full measured decimal precision on mating faces (`BRepExtrema`) to avoid `0.005 mm` rounding overlaps.
- **Derive travel limits from stock contact, not copied constants:** Move stock parts until they touch the frame (`verify_assembly.py --travel`).

## Frames & Export Orientation
- All generic and printer-specific parts are built and exported in the **Nextruder frame** (`cad/interface.py`: origin at nozzle tip, `+X` right, `+Y` rear, `+Z` up) at their assembly positions; assemblies apply the printer transform (`sovol_zero.nextruder_location()`). Each script's docstring states its print or CAM orientation.
- Sketch on `Plane.XZ.offset(-y)` to draw in Nextruder `(X, Z)` at depth `Y = y` (`extrude(amount=d)` moves toward `-Y` front).
- `cad.render.render_png` assumes **Z up**; render Sovol-world (`+Y` up) scenes in the Nextruder frame or with `cad.preview.render_preview(..., up=(0, 1, 0))`.
- Keep part and mount-assembly STEPs small; only `Sovol_Zero_Mount_Integration.step` embeds the full Nextruder and populated PCB (`~65 MB`).
