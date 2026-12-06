"""Export the JLCPCB package into hardware/v1/fab/ (gitignored; regenerate after every board change).

    "C:/Program Files/KiCad/10.0/bin/python.exe" hardware/v1/export_fab.py

Writes, like can-loveboard:
  fab/gerbers/                               Gerbers (Protel extensions) + Excellon PTH/NPTH drills + job file
  fab/klipper-nextruder_v1_gerbers.zip       the upload ZIP (no drill map)
  fab/klipper-nextruder_v1_jlcpcb_bom.csv    SMD lines for JLCPCB assembly (Comment, Designator, Footprint, LCSC Part #)
  fab/klipper-nextruder_v1_jlcpcb_cpl.csv    SMD placements (Designator, Mid X, Mid Y, Layer, Rotation)
  fab/klipper-nextruder_v1_manual_tht_lcsc_bom.csv   hand-soldered THT parts, ordered separately from LCSC
  fab/README_JLCPCB_ORDER.txt                upload + order settings and the placement check list
and the tracked documentation exports (so they cannot fall behind the board):
  bom/klipper-nextruder_v1_bom.csv           full BOM: every part incl. THT and DNP (Designator, Value, Footprint,
                                             LCSC, MPN, JLCPCB_Type, Qty, DNP), grouped by LCSC + footprint
  bom/klipper-nextruder_v1_schematic.pdf     schematic PDF

Split: footprints with the SMD attribute go to JLCPCB (DNP excluded), footprints with the THT attribute are
hand-soldered, the rest (mounting holes, solder jumper) are not parts.
"""
import collections, csv, math, os, re, shutil, subprocess, zipfile
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
NAME = "klipper-nextruder"
PCB = f"{HERE}/{NAME}.kicad_pcb"
FAB = f"{HERE}/fab"
DOC = f"{HERE}/bom"
GER = f"{FAB}/gerbers"
CLI = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"


def run(*args):
    r = subprocess.run([CLI, *args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"kicad-cli {' '.join(args[:3])} failed:\n{r.stdout}\n{r.stderr}")


# JLCPCB places each part by LCSC's own (EasyEDA) footprint: its origin goes to the CPL position and its
# orientation to the CPL rotation.  Where our footprint's frame differs, the CPL must carry LCSC's frame, or
# JLCPCB turns / shifts the part (P1 came out 180° wrong, J8 1.4 mm off).  Per footprint: (rotation to add,
# LCSC origin in our footprint's local frame, mm).  Measured by matching the easyeda2kicad footprint of the
# LCSC part onto ours, pin 1 to pin 1 (J8 on its pegs and shell legs: our pads sit 0.16 mm off LCSC's, and
# LCSC's 3D model shows ours are the ones under the pins).  Every footprint of a part JLCPCB assembles
# that is not a plain stock passive/IC package belongs here, checked against LCSC.
JLC_FRAME: dict[str, tuple[float, float, float]] = {
    "Molex_Micro-Fit_3.0_43650-0212_1x02-1MP_P3.00mm_Horizontal": (180.0, 0.0, 2.39),   # C240839
    "USB_C_Receptacle_HRO_TYPE-C-31-M-12": (0.0, 0.0, -1.42),                          # C165948
    "Molex_CLIK-Mate_502585-0270_1x02-1MP_P1.50mm_Horizontal": (0.0, 0.0, -0.225),     # C563948
    "Molex_CLIK-Mate_502585-0370_1x03-1MP_P1.50mm_Horizontal": (0.0, 0.0, -0.275),     # C277602
    "Molex_CLIK-Mate_502585-0470_1x04-1MP_P1.50mm_Horizontal": (0.0, 0.0, -0.275),     # C724099
    "SW_TS-1187A_5.1x5.1mm": (0.0, 0.0, -0.025),
}


def to_board(fp, lx, ly):
    """board (KiCad) coordinates of a point given in the footprint's local frame"""
    a = math.radians(fp.GetOrientationDegrees())
    p = fp.GetPosition()
    return (p.x / 1e6 + lx * math.cos(a) + ly * math.sin(a), p.y / 1e6 - lx * math.sin(a) + ly * math.cos(a))


def compact(refs):
    """C17,C18,C19 -> C17-C19 (runs of 3 or more), natural order"""
    out, run_ = [], []
    for r in sorted(refs, key=natural) + [None]:
        if run_ and r is not None and natural(r)[0] == natural(run_[-1])[0] and natural(r)[1] == natural(run_[-1])[1] + 1:
            run_.append(r); continue
        if run_:
            out.append(f"{run_[0]}-{run_[-1]}" if len(run_) >= 3 else ",".join(run_))
        run_ = [r] if r is not None else []
    return ",".join(out)


def natural(ref):
    m = re.match(r"([A-Za-z]+)(\d+)", ref)
    return (m.group(1), int(m.group(2))) if m else (ref, 0)


def ranges(refs):
    return ",".join(sorted(refs, key=natural))


shutil.rmtree(FAB, ignore_errors=True)
os.makedirs(GER)

# ---- Gerbers + drills ----
run("pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "-o", GER + "/", PCB)
run("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm", "--excellon-separate-th",
    "--drill-origin", "absolute", "-o", GER + "/", PCB)
files = sorted(os.listdir(GER))
with zipfile.ZipFile(f"{FAB}/{NAME}_v1_gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(f"{GER}/{f}", f)

# ---- parts ----
b = pcbnew.LoadBoard(PCB)


def fld(fp, n):
    return fp.GetFieldText(n) if fp.HasField(n) else ""


smd, tht, dnp = [], [], []
for fp in b.GetFootprints():
    a = fp.GetAttributes()
    if a & pcbnew.FP_EXCLUDE_FROM_BOM:
        continue
    if a & pcbnew.FP_DNP:
        dnp.append(fp)
    elif a & pcbnew.FP_SMD:
        smd.append(fp)
    elif a & pcbnew.FP_THROUGH_HOLE:
        tht.append(fp)
missing = [fp.GetReference() for fp in smd + tht if not fld(fp, "LCSC")]
if missing:
    raise SystemExit(f"parts without an LCSC number: {missing}")
if any(fp.IsFlipped() for fp in smd):
    raise SystemExit("SMD part on B.Cu: this board is single-sided top assembly")

lines = collections.OrderedDict()
for fp in sorted(smd, key=lambda f: natural(f.GetReference())):
    lines.setdefault(fld(fp, "LCSC"), []).append(fp)
with open(f"{FAB}/{NAME}_v1_jlcpcb_bom.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for lcsc, fps in sorted(lines.items(), key=lambda kv: natural(kv[1][0].GetReference())):
        values = list(dict.fromkeys(fp.GetValue() for fp in fps))
        w.writerow([values[0], ranges([fp.GetReference() for fp in fps]),
                    fps[0].GetFPID().GetLibItemName().wx_str(), lcsc])

# CPL: kicad-cli placement (SMD attribute only, DNP excluded), renamed to JLCPCB's headers
tmp = f"{FAB}/_pos.csv"
run("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "front", "--smd-only", "--exclude-dnp",
    "-o", tmp, PCB)
with open(tmp, encoding="utf-8") as f, open(f"{FAB}/{NAME}_v1_jlcpcb_cpl.csv", "w", newline="", encoding="utf-8") as o:
    w = csv.writer(o)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    rows = list(csv.DictReader(f))
    corrected = []
    for r in sorted(rows, key=lambda r: natural(r["Ref"])):
        x, y, rot = float(r["PosX"]), float(r["PosY"]), float(r["Rot"])     # kicad-cli: Y up (KiCad -y)
        fp = b.FindFootprintByReference(r["Ref"])
        frame = JLC_FRAME.get(fp.GetFPID().GetLibItemName().wx_str())
        if frame:
            for q in fp.Pads():   # the local -> board transform must reproduce every pad position
                lp, bp = q.GetFPRelativePosition(), q.GetPosition()
                u, v = to_board(fp, lp.x / 1e6, lp.y / 1e6)
                assert math.hypot(u - bp.x / 1e6, v - bp.y / 1e6) < 1e-3, (r["Ref"], q.GetNumber())
            u, v = to_board(fp, frame[1], frame[2])
            x, y, rot = u, -v, rot + frame[0]
            corrected.append(f"{r['Ref']} {frame[0]:+g} deg, origin ({frame[1]:g}, {frame[2]:g})")
        w.writerow([r["Ref"], f"{x:.4f}mm", f"{y:.4f}mm", "Top" if r["Side"] == "top" else "Bottom", f"{rot % 360:.1f}"])
os.remove(tmp)
cpl_refs = {r["Ref"] for r in rows}
assert cpl_refs == {fp.GetReference() for fp in smd}, cpl_refs ^ {fp.GetReference() for fp in smd}

thl = collections.OrderedDict()
for fp in sorted(tht, key=lambda f: natural(f.GetReference())):
    thl.setdefault(fld(fp, "LCSC"), []).append(fp)
with open(f"{FAB}/{NAME}_v1_manual_tht_lcsc_bom.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Comment", "MPN", "LCSC Part #", "Qty", "Mounting Side", "Footprint"])
    for lcsc, fps in thl.items():
        w.writerow([ranges([fp.GetReference() for fp in fps]), fps[0].GetValue() if len(fps) == 1 else fld(fps[0], "MPN").split("(")[0],
                    fld(fps[0], "MPN"), lcsc, len(fps),
                    "Top (F.Cu), soldered from the back", fps[0].GetFPID().GetLibItemName().wx_str()])

# ---- full BOM + schematic PDF (tracked, in bom/) ----
full = collections.OrderedDict()
for fp in sorted(smd + tht + dnp, key=lambda f: natural(f.GetReference())):
    full.setdefault((fld(fp, "LCSC"), fp.GetFPID().GetUniStringLibId()), []).append(fp)
with open(f"{DOC}/{NAME}_v1_bom.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")   # tracked file: LF like the repo
    w.writerow(["Designator", "Value", "Footprint", "LCSC", "MPN", "JLCPCB_Type", "Qty", "DNP"])
    for (lcsc, fpid), fps in full.items():
        w.writerow([compact([fp.GetReference() for fp in fps]), ",".join(sorted(dict.fromkeys(fp.GetValue() for fp in fps))),
                    fpid, lcsc, fld(fps[0], "MPN"), fld(fps[0], "JLCPCB_Type"), len(fps),
                    "DNP" if all(fp in dnp for fp in fps) else ""])
run("sch", "export", "pdf", "-o", f"{DOC}/{NAME}_v1_schematic.pdf", f"{HERE}/{NAME}.kicad_sch")

# ---- order guide ----
types = collections.Counter(fld(fps[0], "JLCPCB_Type") or "?" for fps in lines.values())
bb = b.GetBoardEdgesBoundingBox()
W, H = bb.GetWidth() / 1e6, bb.GetHeight() / 1e6
ic = [r for r in sorted((fp.GetReference() for fp in smd), key=natural) if r[0] in "UQY"]
con = [r for r in sorted((fp.GetReference() for fp in smd), key=natural) if r[0] in "JP" or r.startswith("SW")]
tb = b.GetTitleBlock()
txt = f"""JLCPCB Manufacturing & Economic PCBA Order Guide - {NAME} {tb.GetRevision()} ({tb.GetDate()})
{'=' * 78}
Generated by hardware/v1/export_fab.py from {NAME}.kicad_pcb. Regenerate after every board change.

1. Upload Files to JLCPCB (Economic Top-Side SMT PCBA)
------------------------------------------------------
- Gerber ZIP : {NAME}_v1_gerbers.zip   ({len(files)} files, Protel extensions + Excellon PTH/NPTH, no drill map)
- BOM CSV    : {NAME}_v1_jlcpcb_bom.csv   ({len(lines)} unique top-side SMT lines, {len(smd)} parts)
- CPL CSV    : {NAME}_v1_jlcpcb_cpl.csv   ({len(smd)} top-side SMT placements, absolute origin)

2. Separate LCSC Order (hand-soldered through-hole parts)
---------------------------------------------------------
- THT BOM    : {NAME}_v1_manual_tht_lcsc_bom.csv ({len(thl)} lines, {len(tht)} parts)
""" + "".join(f"  - {ranges([fp.GetReference() for fp in fps])}: {', '.join(dict.fromkeys(fp.GetValue() for fp in fps))} ({fld(fps[0], 'MPN')}, LCSC {l}, Qty {len(fps)})\n"
              for l, fps in thl.items()) + f"""  Also order the mating plugs: XT30(2+2)-F for the CAN/24V umbilical, XHP-3 housings + SXH-001T-P0.6 crimps
  for the endstop / aux fan.
  BEFORE making the XT30 cable: check the molded +/- on the real XT30PW(2+2)-M against the back silk
  (+24V = pin far from the CAN pins, GND = pin next to them). The Amass catalogue drawing has no polarity marks.

3. JLCPCB PCB Fab Settings
--------------------------
- Layers              : 4
- Dimensions          : {W:.1f} x {H:.1f} mm (auto-detected from Edge.Cuts)
- PCB Thickness       : 1.6 mm
- Layer Stackup       : JLC04161H-7628 (default 4L 1.6 mm)
- Outer / Inner Copper: 1 oz / 0.5 oz
- Surface Finish      : LeadFree HASL
- Solder Mask / Silk  : Green / White
- Via Covering        : Tented (free). No via touches a pad, so POFV / epoxy fill is not needed.
- Confirm Production  : Yes (first prototype)

4. JLCPCB PCBA Settings
-----------------------
- PCBA Type           : Economic, Top Side only
- Tooling Holes       : Added by JLCPCB
- Parts Breakdown     : {types.get('Basic', 0)} Basic + {types.get('Preferred', 0)} Preferred + {types.get('Extended', 0)} Extended = {len(lines)} unique lines ({len(smd)} parts)
- DNP (not placed)    : {', '.join(f'{fp.GetReference()} ({fp.GetValue()})' for fp in dnp) or 'none'}
- Not parts           : solder jumper JP1 (closed in copper), mounting hole H1

5. Check in JLCPCB's Component Placement Preview before paying
--------------------------------------------------------------
Rotations are KiCad's, except where our footprint's frame differs from LCSC's (export_fab.py JLC_FRAME):
  {'; '.join(corrected)}.
Verify pin 1 / polarity / cable entry on every part below and rotate in the viewer if JLCPCB's library
model still disagrees:
- Connectors & buttons: {', '.join(con)}
  (every connector mouth on the board edge: P1 Micro-Fit and the right-angle CLIK-Mates J1/J12/J5/J6 at the
   right edge (KiCad view), J14/J2 at the left edge, J4, J8 USB-C and J7 XT30 at the top edge)
- ICs / transistors / crystal: {', '.join(ic)}
- Diodes and LEDs: cathode marks (D*)
"""
open(f"{FAB}/README_JLCPCB_ORDER.txt", "w", encoding="utf-8", newline="\n").write(txt)
print(f"fab: {len(files)} gerber/drill files, {len(lines)} BOM lines / {len(smd)} SMD parts, {len(tht)} THT parts, DNP {[fp.GetReference() for fp in dnp]}")
print("types:", dict(types))
