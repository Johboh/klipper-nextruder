# Parametric CAD Rules (build123d)

## Stack & Conventions
- Use `build123d` (Builder mode: `with BuildPart()`, `with BuildSketch()`, `with BuildLine()`) exclusively. Never mix `cadquery` methods (`.workplane()`, `.faces(">Z")`).
- All units are millimeters (`MM = 1` is default).
- Define all user-tunable dimensions, tolerances, bolt pitches, and angles as typed constants at the top of the file.
- Edit files from a script only with an explicit `encoding="utf-8"` (or the venv's
  Python with `-X utf8`): the system Python on Windows writes cp1252, and one `°`
  in a docstring made `cooling.py` fail to import.

## Geometry & Topology Selectors
- **Planes & Positioning:** Use `Plane.XY`, `Plane.XZ`, `Plane.YZ`, `plane.offset(d)`, and `Pos(x, y, z) * Rot(rx, ry, rz)`.
- **Selectors:** Filter and sort topology via `.faces()`, `.edges()`, `.vertices()` chained with `.filter_by(Axis.Z)`, `.sort_by(Axis.Z)`, or `.group_by(Axis.Z)[-1]`.
- **Ducts & Hollowing:** Create transitions with `loft()` across ordered `BuildSketch` profiles. Hollow solids using `offset(amount=-wall_thickness, openings=[...])` or by subtracting an inner lofted core (`mode=Mode.SUBTRACT`).
- **Placing solids in Builder mode:** inside `with BuildPart()`, `Pos(...) * Box(...)` (or any
  `Location * Shape` expression) still adds the object at the **origin**, and a
  subtracted hole lands in the wrong place without an error. Place with
  `with Locations(Pos(...) * Rot(...)): Box(..., mode=...)`. The first Sovol top
  bridge came out with no holes because of this: check every hole in the render.
  The same holds in `BuildSketch`: `Rectangle(...).moved(...)` adds the unmoved
  rectangle (the PCB holder's clip rectangle cut the plate off at Z 100). Check a
  new part's bounding box against its intended extents after every build.
- **Model holes as they are cut, and check the walls between them.** A CNC part
  builds its holes from a `features()` list, one solid per hole as machined:
  blind drilled holes use `cad.common.drilled_hole` (with the 118° drill point),
  and countersinks and counterbores take their real shape. `build_world()` calls
  `cad.common.check_hole_walls` on that list (>= 0.8 mm of metal between any two
  holes) before subtracting. The Sovol front plate's left joint counterbore sat
  0.09 mm from a belt-clamp hole's drill point: no assembly check sees walls
  inside one part. Size every feature for the tool that cuts it, too: a 1/8"
  90° chamfer bit cuts at most about 1.55 mm wide, so a wider countersink gets a
  shallow counterbore above it.
- **No fillet on an edge that ends at a mating face.** Select the edges to round
  by position, not all edges along an axis: a part that butts against another
  (the Sovol top bridge's front edge on the front plate) keeps square corners
  there, or the joint shows a notch and loses bearing area.
- **Give `extrude` a `dir`.** An extruded `Polygon` goes along its face normal,
  which follows the outline's winding, not the plane's normal: a clockwise
  outline on `Plane.YZ.offset(x)` went toward `-X`, and the part-cooling posts
  came out 8 mm to the left, inside the heatsink fan. Pass `dir=` whenever a
  hand-written outline is extruded.
- **No coincident faces between bodies that are joined and then hollowed.** When
  two shells are unioned and their insides subtracted (the part-cooling ring and
  plenum), cut each one back at a radius or plane at least 0.3 mm inside the
  other's wall, never on its face: a plenum cut at the ring's own inner radius
  made a later boolean return a null shape.
- **Place a reference once.** A loader that already moves its STEP into a frame
  (`Blower.load()`) is not composed with that frame again: the blower landed
  300 mm away. Print the bounding box of every placed reference, as of every part.
- **Fillets:** Apply `fillet()` and `chamfer()` last. Always guard edge radii so they cannot exceed `wall_thickness * 0.45` or cause OpenCASCADE kernel failures.

## Output & Verification Pipeline
- Every part script owns exactly one STEP and one STL, written next to the
  script (the paths the READMEs link to). Do **not** duplicate them into an
  `exports/` folder. Render exactly one solid, black-outlined, multi-view PNG
  preview into `renders/`:
  - `export_step(part, "<script_dir>/<part_name>.step")`
  - `export_stl(part, "<script_dir>/<part_name>.stl", tolerance=0.005)`
  - Use `cad.render.render_png([RenderPart(part, color, label)], path)` for the
    preview. It fills tessellated faces, draws hidden-line-removed black
    outlines, and lays 3 views out at a common scale.
- Use `cad.common.export_part(part, "<part_name>", Path(__file__).parent,
  color=PART_COLORS["blue"])` to apply the convention above.
- Assembly scripts import the generated part STEP files, apply the documented
  mating transforms, and export the assembly STEP and a multi-view PNG render
  with a different colour per component plus a legend. They must not rebuild
  part geometry.
- Integration/presentation assemblies (`*_integration.py`) may compose the
  Nextruder reference (`cad/references/core_one_nextruder_with_nozzle.step`)
  and the PCB (`hardware/v1/bom/klipper-nextruder_v1.step`) via the shared
  loaders in `cad/references/` (`nextruder.py`, `pcb.py`) and place the relevant
  mount, cooling or board-holder parts at their world transforms. Generic parts are
  positioned in the Nextruder reference frame; printer-specific mounts add
  their own printer-to-Nextruder transform. Keep them separate from the
  standalone assembly scripts and export their own STEP and 3-view PNG. Use a
  coarser render mesh for the large reference assembly while keeping the printed
  parts smooth.
- Purchased parts used only for reference (for example the blower STEPs
  `cad/references/core_one_5020_blower_fan.step` and `xl_plus_5015_blower_fan.step`,
  mapped into one blower frame by `references/blowers.py`) live in `cad/references/`
  with their STEP and multi-view PNG render in `cad/references/renders/`. Name a
  reference after what it measures, not what it was called where it came from: the
  Core One blower is a 50 x 50 x 20 (`5020`) and was first filed as a `5015`. Reference geometry is
  included directly in the relevant assembly.
- Use PNG renders (`renders/*.png`), never SVGs, because complex assemblies
  produce multi-megabyte SVGs. Point README image links at the `renders/*.png`
  files.
- After editing a script, run it with `.venv\Scripts\python <script>.py`
  (Windows) or `.venv/bin/python <script>.py` (POSIX), verify zero exceptions,
  and inspect the generated PNG before finishing. Verify single-part geometry
  against a reference STEP with `cad/verify_geometry.py`: equal volume, equal
  bounding box, and zero residual volume in both boolean directions are
  authoritative. A different face count is informational because legacy STEPs
  contain extra coplanar split faces.
- **Derived outputs are rebuilt with their parts.** After any CAD change run
  `.venv\Scripts\python -X utf8 -m cad.build`: it reruns every script whose
  outputs are older than its sources or the STEPs it reads (the one-piece fit
  test, the assembly and CNC nesting, the integration), upstream first. Running
  only the edited part script left `Sovol_Zero_Mount_Fit_Test`, the assembly and
  the CNC nesting without the top bridge's new tapped hole.
  `cad/verify_assembly.py` fails while anything is stale. Every new script that
  writes an output gets an entry in `cad.build.TARGETS` with the outputs of other
  targets it reads.
- After modifying any carriage, shroud, endstop, or assembly script, rebuild
  the assembly and run `.venv\Scripts\python -X utf8 cad/verify_assembly.py` (add
  `--travel` whenever changing outer envelope, X-endstop, or cooling geometry).
  Treat any non-zero exit code (static overlap, minimum thermal/mechanical
  clearance violation, or travel/endstop collision) as a blocking failure to
  fix before finishing. A full `--travel` run loads the frame and takes
  several minutes: run it in the background.

## Fit Claims & Printer Geometry
- **Every clearance or fit statement in a README comes from
  `cad/verify_assembly.py` (or a scripted boolean / `BRepExtrema` check) on the
  real solids**, with every stock part that stays on the printer in the scene.
  Never from bounding-box arithmetic or a subset of parts. The first Sovol Zero
  README claimed the motor cleared the carriage at the stock depth from bounding
  boxes; the solids showed the motor runs through the right belt clamp, its
  screw and the slide-plate flange, which moved the whole mount 11.3 mm forward.
- **A reference cut from the full printer STEP must keep every solid that passes
  through the cut box, not only the ones inside it.** `extract_bed_reference.py`
  kept solids wholly inside the bed box, which dropped the 240 mm Z lead screws,
  so `verify_assembly.py` passed bed spacers that the lead screw runs straight
  through. Before trusting a new part's fit, list every solid of the full STEP
  whose bounding box meets the part's volume (all bed heights included) and make
  sure each one is in the check scene. Parts fixed to the frame (lead screws)
  stay put when the scene lifts the bed.
- **Section a stock part before designing around it** (cut it at a few planes,
  list its cylindrical faces = holes, plot a front view with matplotlib). The
  Sovol "install plate" turned out to be bolted to a bent slide plate that also
  carries the belt clamps; that decided the architecture.
- **A contact target (endstop strike face, seat) is mapped point by point before
  it is trusted.** Classify a grid of points just inside the face
  (`BRepClass3d_SolidClassifier`, 0.5 mm pitch) and print it as a character map;
  include the screws that sit in it. A bounding box or a few slices shows a
  "flat wall": the Sovol left X-idler seat's front at `X -80.52` (which
  can-loveboard treated as solid) is a lattice of ribs and rings with 3.5 mm
  pockets, so a plunger placed by bounding box can fall into a pocket and the
  switch body jams on the ribs before it triggers. `verify_assembly.py --travel`
  then checks the first contact is the plunger on that face.
- **Mate to measured faces, not rounded ones.** Read stock face positions off
  the STEP (`BRepExtrema`, face bounding boxes) and keep the decimals
  (`X_SWITCH_FRONT_Z = 361.9248`, not `361.92`): a 0.005 mm rounding error shows
  up as a 0.2-0.4 mm³ overlap in `verify_assembly.py`.
- **A hole's position is its cylinder axis**, read with `BRepAdaptor_Surface(face).Cylinder().Axis()`,
  never a face or edge bounding box. `X_SWITCH_HOLES` was taken from hole edges, one radius
  (1.25 mm) off the axis, so the front plate's tapped holes sat beside the stock switch's holes;
  only the screw-vs-switch overlap in `verify_assembly.py` showed it. A screw that overlaps the
  part it passes through is a misplaced hole until proven otherwise, not a modelling artefact.
- **Travel limits come from the stock parts' contact, never from a copied
  constant.** Move the stock carriage parts until they touch the frame and use
  that distance (`verify_assembly.py --travel` does it by distance stepping). The
  `X_MAX_DX = 85.48` taken over from can-loveboard was wrong: the stock install
  panel stops on the right seat at `+79.43`, so every part looked like it hit.
- Check `can-loveboard` (`C:\stuff\sources\github\johboh\can-loveboard\cad`)
  for an existing answer first, and note where this project's constraints differ
  (its Sovol mount keeps the motor in front of the rail; here the motor overhangs
  the rail, the nozzle sits 11 mm higher and the bed is raised on printed spacers).

## Frames, Export Orientation & Rendering
- Generic parts are built and exported in the **Nextruder frame** at their
  assembly position (`cad/interface.py`); printer-specific parts too, so the
  assembly only applies the printer transform (`sovol_zero.nextruder_location`).
  Each script's docstring states the print / CAM orientation.
- Sketch on `Plane.XZ.offset(-y)` to draw in Nextruder `(X, Z)` at depth `Y = y`;
  `extrude(amount=d)` then goes toward `-Y` (front).
- `cad.render.render_png` assumes **Z up** (a view along Z fails, Y-up scenes come
  out sideways): render Sovol-world (Y-up) scenes in the Nextruder frame, or
  with `cad.preview.render_preview(..., up=(0, 1, 0))`.
- The integration STEP holds the Nextruder and the populated board (`~65 MB`);
  part and mount-assembly STEPs stay small.
