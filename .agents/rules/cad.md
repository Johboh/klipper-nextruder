# Parametric CAD Rules (build123d)

## Stack & Conventions
- Use `build123d` (Builder mode: `with BuildPart()`, `with BuildSketch()`, `with BuildLine()`) exclusively. Never mix `cadquery` methods (`.workplane()`, `.faces(">Z")`).
- All units are millimeters (`MM = 1` is default).
- Define all user-tunable dimensions, tolerances, bolt pitches, and angles as typed constants at the top of the file.

## Geometry & Topology Selectors
- **Planes & Positioning:** Use `Plane.XY`, `Plane.XZ`, `Plane.YZ`, `plane.offset(d)`, and `Pos(x, y, z) * Rot(rx, ry, rz)`.
- **Selectors:** Filter and sort topology via `.faces()`, `.edges()`, `.vertices()` chained with `.filter_by(Axis.Z)`, `.sort_by(Axis.Z)`, or `.group_by(Axis.Z)[-1]`.
- **Ducts & Hollowing:** Create transitions with `loft()` across ordered `BuildSketch` profiles. Hollow solids using `offset(amount=-wall_thickness, openings=[...])` or by subtracting an inner lofted core (`mode=Mode.SUBTRACT`).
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
  and the PCB (`hardware/v1/bom/klipper-nextruder_v1.step`, once it exists) via
  a shared loader in `cad/references/` and place the relevant PCB carrier,
  cooling, or carriage parts at their world transforms. Generic parts are
  positioned in the Nextruder reference frame; printer-specific mounts add
  their own printer-to-Nextruder transform. Keep them separate from the
  standalone assembly scripts and export their own STEP and 3-view PNG. Use a
  coarser render mesh for the large reference assembly while keeping the printed
  parts smooth.
- Purchased parts used only for reference (for example the `5015` blower STEP in
  `cad/references/core_one_5015_blower_fan.step`) live in `cad/references/` with their STEP
  and multi-view PNG render in `cad/references/renders/`. Reference geometry is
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
- After modifying any carriage, shroud, endstop, or assembly script, rebuild
  the assembly and run `.venv\Scripts\python cad/verify_assembly.py` (add
  `--travel` whenever changing outer envelope, X-endstop, or cooling geometry).
  Treat any non-zero exit code (static overlap, minimum thermal/mechanical
  clearance violation, or travel/endstop collision) as a blocking failure to
  fix before finishing.
