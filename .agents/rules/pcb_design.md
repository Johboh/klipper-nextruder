# PCB Design, Routing & Validation Rules (KiCad 10.0.8 + Freerouting 2.x)

> **Purpose:** Prevent recurring electrical, layout, and manufacturing defects while minimizing agent token churn. Follow these rules on every schematic, BOM, or PCB change.

---

## 1. Mechanical Constraints
- **Board Outline (`Edge.Cuts`):** Defined by this project, derived from the mounting interface and PCB envelope (see `README.md` and `cad/README.md`). **Re-agreed 2026-12-06** (replaces the 80 x 43 board): 58 x 63 mm, stepped — KiCad `x 100..158`, `y 100..163`, the part at `x < 131` (printer-right, XT30 + USB-C) starts at `y 110`; 2 mm outer and 1 mm inner corner radius. Nextruder frame `X -17..41`, `Z 64..127`, `X > 10` tops at `Z 117`. Never resize, reshape, or shift it without explicit instruction.
- **Board facing:** F.Cu (every part, every connector) faces the **rear**, away from the extruder motor; the bare B.Cu side lies on the printed holder plate: motor back | 1 mm air | 4 mm holder | board (B.Cu `Y 30.5`, `cad/interface.py`). KiCad's top view is therefore the board **seen from the rear**: printer-left is KiCad right (`x = 141 - X`, `y = 227 - Z`, `cad/interface.py`). Check connector sides in the Nextruder-frame plot (`cad/pcb_envelope.py`), never by eye in KiCad.
- **Height limit:** with every plug mated (except a USB-C flashing cable), nothing may reach above the Nextruder filament inlet (`Z 131.4`). A top-edge connector's mouth sits at least its mated plug length below that (XT30 `~14 mm`, CLIK-Mate `~4.4 mm`).
- **Mounting Hole (1x M3):** one hole, `H1`, near the board centre (`X 0.5`, `Z 96.5`, KiCad `(140.5, 130.5)`), inside the motor shadow (`X -9..33`, `Z 66.2..109.2`) by the user's choice. An M3x6 button head enters from the rear into a square nut in the holder (`cad/pcb_holder`). Keep the board's corners and the edge stretches without plug mouths free: the holder's lips hold the board there.
- **Connector Sides (seen from the front of the printer):** printer-left edge, one line, mouths left: `P1`, `J1`, `J12`, `J5`, `J6`; printer-right edge, mouths right: `J14` (load cell), `J2` (filament); top edge, mouths up: `J4` (motor), `J8` (USB-C), `J7` (XT30). `J10` (endstop) and `J11` (aux fan) are vertical JST-XH, left of centre. All CLIK-Mates are right-angle `502585`. Never move a connector to another edge or side without explicit instruction.
- **Locked Mechanical Footprints (once placed and agreed):** Never move, rotate, or change the side of **external harness/edge connectors**, **carrier/cover-mating THT headers**, or (once locked with the carrier) **mounting holes** unless explicitly instructed.
- **Snapshot Before Editing (once outline is agreed):** Before modifying any `.kicad_pcb`, record the exact `(x, y, rotation, layer)` of all connectors and mounting holes plus the `Edge.Cuts` bounding box. Assert zero delta after routing.
- **Single-Sided SMT:** All SMD components go on `F.Cu` only (JLCPCB Economic PCBA). **Nothing is placed on `B.Cu`**: it lies on the holder plate. THT parts are top-side too and JLCPCB hand-solders them in the same Economic order. Their pin tails on `B.Cu` are not cut and sit in 2 mm pockets in the holder, so a new THT part needs a new pocket in `cad/pcb_holder/plate.py` and a tail (pin length below the body − 1.6 mm board) `<= interface.THT_TAIL_MAX`, checked against the part's drawing, not only its 3D model.

---

## 2. Stackup & JLCPCB 4-Layer Manufacturing Rules
- **Stackup:** 4-layer, `1.6 mm` FR4 — `F.Cu` (`1 oz / 35 µm`), `In1.Cu` (`0.5 oz / 17.5 µm`), `In2.Cu` (`0.5 oz / 17.5 µm`), `B.Cu` (`1 oz / 35 µm`).
  - `In1.Cu`: Solid, uninterrupted `GND` plane.
  - `In2.Cu`: Partitioned power pours (`+24V`, `+5V`, `+3V3`) **only — no signal routing**. Never leave `In2.Cu` unpoured.
  - **Both inner layers must have layer type `power`** (Board Setup → Board Stackup → Board Editor Layers, or `BOARD.SetLayerType(In2_Cu, LT_POWER)`). Freerouting routes on every `signal`-type layer even when it is covered by a pour, and cuts the planes into islands (happened on this board: 800 mm of signals on `In2.Cu`). Signals route on `F.Cu`/`B.Cu` only.
- **Design Rule Floors (configure in `.kicad_pro` before routing):**
  - Copper-to-copper clearance (trace/pad/via): **`≥ 0.127 mm` (5 mil)** (hard floor `0.10 mm`).
  - Minimum track width (signal): **`≥ 0.15 mm` (6 mil)** (`0.127 mm` only for tight QFN fanout).
  - Minimum via: **`0.40 mm` pad / `0.20 mm` drill** (prefer `0.50 / 0.30 mm` for power stitching).
  - Hole-to-copper (different net) & via-to-via drill spacing: **`≥ 0.25 mm`**.
  - Copper-to-`Edge.Cuts` clearance: **`≥ 0.30 mm`** (standard routed edge).
- **Mounting Holes:** Keep all unmasked copper, traces, and vias outside the screw-head diameter (`Ø ≥ 6.0 mm` for M3) and component bodies `≥ 3.5 mm` from hole center. Encode the screw head as a rule area on `F.Cu`/`B.Cu` (no tracks, no vias, no pours) before the DSN export: Freerouting does not know it otherwise.
- **Assembly / BOM Hygiene:**
  - Prefer JLCPCB **Basic** parts where specs allow.
  - Mark unpopulated parts `DNP` identically in schematic, PCB, and BOM.
  - Never use `6.3 V` `0402` MLCCs on `5 V` rails (severe DC-bias derating); use `≥ 10 V 0603` or `≥ 16 V` rated caps.
  - Verify TVS standoff/clamping voltages against the lowest downstream IC `Abs Max` rating (e.g., stepper drivers).

---

## 3. Schematic & Electrical Discipline
- **MCU Pin Verification:** Never assume pin compatibility across MCU families (e.g., STM32G0 `BOOT0` is multiplexed on `PA14/SWCLK`, not `PB8`). Always verify `BOOT0`, `SWD`, `USB`, `CAN`, and `HSE` pins against the exact datasheet.
- **Power & High-Current Widths:**
  - Main `24 V` / heater paths: **`≥ 1.20 mm`** on `1 oz` outer copper.
  - Branch `24 V` (buck `VIN`, stepper `VS`, bulk caps, 24V fans): **`≥ 0.50 mm`** (`1 oz`) or multi-via stitched (`≥ 2–3` vias) directly into `In2.Cu` `+24V` pour.
  - `+5V` main trunk & 5V fans: **`≥ 0.70 mm`** (`1 oz`) or via-stitched to `In2.Cu` `+5V` pour.
  - Stepper motor phases: **`≥ 0.50 mm`** (`1 oz` outer layers; inner layers are planes only), `≥ 2` vias per layer change.
  - Buck switching node (`SW`): Short, wide polygon (`≥ 0.60 mm`) on `F.Cu` only—no vias.
- **Analog Ground (`GNDA`):** Never route `GNDA` as a thin daisy-chained trace over a digital `GND` plane. Either use a **single unified solid `GND` plane** on `In1.Cu` with spatial partitioning (preferred on dense boards), or carve a true `GNDA` polygon with a single star-tie and zero digital traces crossing the split.
- **Noise Isolation:** Keep crystal (`HSE_IN`/`HSE_OUT`) and ADC/load-cell traces away from buck switch nodes, buck output caps, heater drains, and stepper current-sense resistors.

---

## 4. KiCad 10.0.8 + Freerouting 2.x Workflow
To avoid wasting tokens fixing autorouter messes, **never let Freerouting route everything blindly**:
1. **Define Netclasses First:** In KiCad `.kicad_pro`, assign explicit netclasses with the values below *before* exporting `.dsn`. Freerouting has no rules of its own: it routes every net with **exactly** its netclass track width, clearance and via. Oversized defaults are what make a dense board unroutable — every extra `0.05 mm` of clearance, width or via pad closes escape channels at `0.5 mm`-pitch QFN pins. Do not inflate them "for margin"; the margin is already in the floors of section 2.

   | Netclass | Track | Clearance | Via pad / drill | Notes |
   |---|---|---|---|---|
   | `Default` (all signals) | `0.15` | `0.13` | `0.45 / 0.20` | can-loveboard routed with 0.13 / 0.125 and 0.4 / 0.2 vias (its hole clearance was 0.2) |
   | `Power_3V3`, `Ground` | `0.25` | `0.13` | `0.45 / 0.20` | mostly pad-to-plane vias |
   | `Diff_USB` / `Diff_CAN` | `0.25` | `0.13` | `0.45 / 0.20` | USB FS / CAN are length-tolerant |
   | `Power_5V` | `0.70` | `0.15` | `0.50 / 0.25` | via-stitched to the `In2` pour |
   | `Power_USB` (`VBUS`) | `0.40` | `0.13` | `0.50 / 0.25` | must escape the `0.5 mm`-pitch USB-C pad field; at `0.70` it stayed unrouted |
   | `Power_24V`, `Motor_Phase` | `0.50` | `0.15` | `0.60 / 0.30` | section 3 minimums |
   | `Power_24V_Main`, `Buck_SW` | `1.20` / `0.80` | `0.20` | `0.80 / 0.40` | hand-routed and locked anyway |

   **Hole-clearance invariant:** Freerouting only knows copper-to-copper clearance, never hole clearance. For every class, `(via pad − drill) / 2 + clearance ≥ min_hole_clearance` (`0.25`), else every track it lays past a via is a DRC `hole_clearance` error (a `0.40 / 0.20` via with `0.13` clearance gives `0.23` — 80 violations on this board). The netclass script must assert this.

   Write classes with one script (no hand-editing in two places) and confirm them in the exported `.dsn` (`(class …)` blocks: `width`, `clearance`, `use_via`).
2. **Pre-Route & Lock Critical Nets in KiCad:**
   - Manually route and **lock**: buck `SW` node, crystal + load caps, differential pairs (`USB`, `CAN`), and short decoupling/sense loops. Do not leave the pairs to Freerouting because they are "length-tolerant": left unrouted, `USB_DP`/`USB_DM` came out 32 / 45 mm (2 vs 4 vias, `B.Cu` across the `In2.Cu` partitions) and `CAN_H`/`CAN_L` 81 / 59 mm. A pair that must change layer gets one via per net at each end, side by side, and runs coupled (`Diff_*` width, 0.5 mm pitch).
   - **Non-plane power nets** (`VBUS`, diode-OR outputs, regulator inputs, fan supplies) are placed so they stay short, and pre-routed + locked wherever they must leave a fine-pitch pad field (e.g. the second `VBUS` pad pair of a USB-C receptacle, boxed in by `CC`/`D±`). Put OR-diodes next to the load they feed, so the merged net stays local and only one source rail runs long (here `D5` sat at the USB connector and made the LDO input a 20 mm power run across the MCU area).
   - **Placement before routing:** orient each peripheral IC so its signal pins face the MCU pins they connect to (decoupling on the far, supply side), and keep the first `~2 mm` below each MCU pin row free of passives — a row of filter caps and a mis-oriented IMU right under the MCU's bottom row left 1–3 connections unrouted in every run until they moved. Place each passive by its net rather than by its MCU pin: ADC filter caps next to their divider/NTC, gate resistors and pull-downs next to their MOSFET, clamp diodes next to the input they protect (`R40`/`R41` for `Q6`, 30 mm away, sat under the MCU).
   - **Every plane-net load sits over its own `In2.Cu` partition, or gets a pre-routed branch to it.** Freerouting reaches a load outside its partition with a track of the full class width, and a `Power_5V` (`0.7 mm`) or `Power_24V` (`0.5 mm`) trunk across the board walls off everything it passes. On the rear-facing board the CAN transceiver's `+5V` and the aux-fan switch's `+24V` each took the only channel and left `CAN_L`, `PFAN_PWM`, `STAT_LED` and `E_DIR` unrouted, until the `+5V` partition got a finger under `U2`/`D3`/`U3`, the `+24V` partition a strip down the right edge to `Q7` beside `J11`, and the OR-diode `D5` moved beside `U2` (its `VBUS` feed had looped round the whole left side). A load boxed in where no via fits (the heater gate driver `U10` between the MOSFET tab and its neighbours) gets a hand-routed branch: short `0.3 mm` stubs to one via, the class width on `B.Cu`, one via into its partition.
   - **Motor connector right over its driver:** put the phase connector above the driver's phase pins so the phases run straight on `F.Cu` (`0.25 mm` neck at the `0.5 mm`-pitch pins, class width after). Sense resistors sit outside the outer phases and their `BRA`/`BRB` runs hop under the phases on `B.Cu` (2 vias per change); nothing else (flyback diodes, LED branches) sits in the phase corridor.
   - **Filter and protection parts sit at the pin they protect** (Gate 3 item 8 checks it). A legalizer parks a displaced passive wherever there is room and the netlist stays correct, so nothing else catches it: an external review found the hotend NTC ferrite `FB8` 46 mm from `J1` (73 mm of unfiltered sensor line across the board), `FB10` 23 mm from `J12`, the ADC filter caps `C37`/`C41` 12–15 mm from their MCU pins, and the load-cell CM cap `C33` 11 mm from `U6`. Ferrites/ESD go at the connector pin (≤ 9 mm pad to pad), ADC RC caps at the ADC pin (≤ 5.5 mm; they were 7–15 mm), pull-ups next to their filter node. Listed exceptions only: `FB8`/`FB9` ≤ 15 mm from `J1` (the heater MOSFET, gate driver and flyback diode fill the area beside the connector).
   - **A differential ADC input (load cell → `CS1237`) is laid out and pre-routed before Freerouting.** Chain per leg: connector → ferrite → series R → node at the ADC pin; the differential cap must touch both nodes and the CM caps one node each. When both series resistors sit straight under the two adjacent ADC pins, a diff cap beside them can only be reached by one leg crossing the other (a `B.Cu` hop across the plane partition). Here `AINN` leaves pin 3 upward, runs in the free channel under the SOIC body and drops into `C32` from above while `AINP` runs straight to its other pad: both legs on `F.Cu` over the solid `In1.Cu` `GND`, no via, locked. Keep the matched parts identical (same value, C0G) — at these bandwidths that is what matters, not millimetre-equal lengths.
   - **Diff every placement change.** Moving or anchoring one part re-places its neighbours (a legalizer, or by hand); compare every footprint position with the previous placement and look at each move over `2 mm` before routing. Anchoring the heater flyback diode silently moved an LED resistor pair `20 mm` across the board.
   - **Keep escape channels open (every fine-pitch IC, not only the MCU):** pre-routed copper and vias near a fine-pitch IC may only serve the pins being pre-routed — a locked decoupling diagonal on the CAN transceiver boxed in its `RXD` pin, which then stayed unrouted in every Freerouting run. When a neighbouring pin's only exit is narrow, pre-route its escape stub + via too. After pre-routing, every other pin of that IC must still have a free straight escape of `≥ 1 mm` on `F.Cu` (check the plot); otherwise move the pre-route or the passives. A `GND` pin beside an exposed `GND` pad joins the pad with a short stub instead of taking its own escape via: on the TMC2209, the via of `GND` pin 20 boxed in `E_DIR` (pin 19) between it and the pin 18 via, and `E_DIR` was the last unrouted connection until the stub replaced the via.
   - Add `In1.Cu` (`GND`) and `In2.Cu` (`+24V`, `+5V`, `+3V3`) zones and place power/GND stitching vias.
   - Outer-layer `GND` pours (added after routing) use **thermal relief for THT pads only** (`ZONE_CONNECTION_THT_THERMAL`): SMD pads connect solid. Thermal vias inside exposed pads (QFN `EP`) get a solid local zone connection. Otherwise DRC reports `starved_thermal` on every hemmed-in SMD pad. A THT `GND` pad that tracks hem in on an outer layer (only one spoke reaches the pour: `J11.1`, `J9.5` here) gets a pad-level solid connection in the zone script. It still has `In1.Cu`, so it is not starved electrically; the error just has to be fixed where it comes from, not waived.
   - Run DRC on the pre-routed state: `0` violations other than silkscreen before exporting.
3. **Run Freerouting 2.x (Headless CLI):**
   - Binary: `tools/freerouting/cli/freerouting-cli.exe` (`tools/` is gitignored). If missing, download `freerouting-cli-<version>-windows-x64.zip` from the [Freerouting GitHub releases](https://github.com/freerouting/freerouting/releases), verify it against the release checksums file, and extract it there. The CLI build bundles its runtime (no Java needed).
   - Export Specctra `.dsn` from KiCad 10.0.8 (`pcbnew.ExportSpecctraDSN(board, path)`; locked tracks export as `(type fix)`, zones as `(plane …)`).
   - **Things Freerouting does not know, so the board must encode them before export:**
     - *Copper-to-edge clearance:* add `0.3 mm` rule areas (no tracks, no vias; zones/pads allowed) along every `Edge.Cuts` run plus the corners. They export as DSN keepouts. Without them Freerouting put vias `0.26 mm` from the edge.
     - *Hole clearance:* see the invariant above.
     - *Exact polygon pads:* Freerouting approximates custom/rounded pads and missed `0.13 mm` by `3 µm`. Add `+10 µm` to every `(clearance …)` in the exported `.dsn`; KiCad DRC still checks the real value.
     - *Real plane fill:* Freerouting treats a `(plane …)` as solid copper up to its outline and counts a plane-net pad as done once it drops a via inside it. The real `In2.Cu` fill pulls back from partition boundaries and other-net holes, so a via within `~0.5 mm` of a partition edge can sit on a cut-off island (a `+3V3` via on the `+3V3`/`+5V` boundary became a `2 mm²` island that was unconnected after the refill). Draw partition boundaries away from fan-out areas. A pad of a plane net that sits inside another net's partition (`D3-K` `+5V` inside the `+3V3` area) has no plane under it, so give it a short pre-routed path to its own partition. After import, refill and confirm with DRC that `0` plane-net items are unconnected.
   - **Pre-flight the `.dsn` before running** (script, fail = do not route):
     - only `F.Cu` and `B.Cu` are `(type signal)`; `In1.Cu`/`In2.Cu` are `(type power)`;
     - netclass blocks match the table above, and every class satisfies the hole-clearance invariant;
     - edge keepouts present in board and `.dsn`; clearance margin applied;
     - no non-plane net's class width overhangs a pad it must enter into the clearance of the neighbouring pad;
     - no pre-routed via touches an SMD pad.
   - Run (passes plateau by ~25; the autorouter is single-threaded, so more cores only help by running variants in parallel):
     ```
     freerouting-cli.exe -de board.dsn -do board.ses --router.autorouter.max_passes=30 \
       --router.automatic_neckdown=false --router.autorouter.via_touching_pad=false \
       --router.autorouter.fallback_strategies=direct-first,fanout-retry,short-escape,open-escape,no-fanout
     ```
     - **No via touching an SMD pad** (decided 2026-12-05). JLCPCB's guidance: unfilled vias in pads wick solder away from the joint (starved joints, voids, solder balls), and their fix (POFV, resin-filled + capped) is only free from 6 layers. Without `via_touching_pad=false` Freerouting copies whatever the pre-routed board does ("the board's own vias decide") and dropped 184 vias on pads, many on `0.25 mm` QFN pins. The log must show `via_touching_pad = false`. The setting still let one via land exactly tangent to a pad (`C24.2`, gap `0.000 mm`, same net so DRC is silent): Gate 3 item 7 is the check, and the fix is to move the via `≥ 0.1 mm` off and stretch its stub. Hand-placed vias keep `≥ 0.1 mm` from every pad (the pre-flight fails otherwise). Exposed-pad thermal vias inside a footprint are the only exception.
     Check the log for `WARN Unknown settings property` — an unknown key is silently ignored (`router.autorouter.automatic_neckdown` does not exist; it is `router.automatic_neckdown`).
     - **Run variants in parallel** (different `max_passes` / `stagnation_pass_limit`, separate `.ses` files) and keep the best result that has `0` unrouted and no neck lines. The 1–2 leftover connections change from run to run, so a parallel batch usually reaches `0` faster than hand-routing a boxed-in pin.
     - **Never let it neck down.** Freerouting 2.6 has two neck mechanisms: `automatic_neckdown` (narrows traces at pins, below the board minimum: `0.112 mm` on `U1-FB`) and the `continue-auto-neck` fallback strategy, which re-routes whatever is left at `neck_width_um = 150` — including power (`+5V`, `VBUS`, diode-OR outputs ended up `0.15 mm`) — and then reports `0 unrouted`. Disable both as above, and grep the log for `Necked retry` / `auto-neckdown`: any hit means the run is invalid. An unrouted power connection is the honest outcome: fix placement or pre-route it.
     - Gate 3 item 4 (power widths) is what catches a necked result that slipped through — never skip it because Freerouting said `0 unrouted`.
   - **Acceptance: the run must end with `0` unrouted connections.** If it does not, fix the setup (netclasses, pre-routes blocking escapes, placement) and re-run — do not hand-patch a partial result. Only `≤ 2` leftover connections may be finished by hand, in KiCad, with DRC.
   - Import `.ses` back into KiCad 10.0.8 (`pcbnew.ImportSpecctraSES`) and verify every locked pre-routed track/via is still present. **The import also moves every footprint back to its position in the `.dsn`**: export the `.dsn` only after the last placement change. A part moved after the export (three NTC-filter passives re-placed out of the `H1` courtyard) silently went back, with the routing built round the old spot.
   - **Scripted routing or clearance checks** (anything not done by KiCad or Freerouting) must take clearance as `max(netclass clearance of both nets)` and widths from the netclass/board rules — never a hard-coded value — must treat every rule area (edge strips, screw heads) as an obstacle on its layers (the maze router for the last leftovers ignored them at first), and must be confirmed by DRC.
   - **KiCad 10 Python pitfalls:** `board.Remove(item)` breaks later SWIG wrapping in the same session (`ZONE.Outline()` returns garbage, `GetFootprints()` crashes): build new items first and remove old ones last, or reload the board. `net.GetNetClass()` returns an unusable object; resolve classes from the `.kicad_pro` `netclass_patterns`. `fp.GraphicalItems()` must be bound to a variable before iterating. Write `.kicad_pro` / `.kicad_pcb` / `.kicad_mod` with `newline="\n"` (Python on Windows writes CRLF otherwise).
4. **Post-Freerouting Mandatory Cleanup:**
   - Refill all copper zones (`B` in KiCad / `kicad-cli` zone refill).
   - Inspect and fix any **via-to-pad clearances `< 0.127 mm`** (Freerouting frequently places vias too close to SMD/THT pads).
   - Verify no high-current net was necked down to signal width (`0.15 mm`).
   - Verify silkscreen (`F.SilkS` / `B.SilkS`) is unclipped and all pinout labels match actual pad nets.
5. **Silkscreen & Labels (after routing, before fab outputs):**
   - **Reference designators go to `F.Fab`/`B.Fab`, hidden** (as can-loveboard). On this density the visible refs made `~400` silk overlaps; JLCPCB assembly works from the CPL, not from silk refs.
   - **Footprint silk that clashes** (edge clearance, over pads, touching a neighbour) is fixed in the **project library** (`klipper-nextruder.pretty`) and in every board instance of that footprint, so the board copy still matches the library (`lib_footprint_mismatch` stays `0`). A stock KiCad footprint that needs a change is copied into the project library first and the schematic `Footprint` field repointed. Keep pin-1 markers; trim the outline segment instead. When only a few instances of a common footprint clash with a neighbour (two `0402` passives against a diode's or IC's outline), repoint just those to a project copy without silk (`R_0402_1005Metric_NoSilk`, `C_0402_1005Metric_NoSilk`); the diode/IC keeps its polarity mark, and the other instances stay stock. Do not trim a board instance alone: the earlier trims on `R3`/`FB4`/`C17` survived as three `lib_footprint_mismatch` warnings.
   - **Labels name what plugs in, taken from the nets, not from the symbol value:** trace each LED/jumper/connector pin (`D6` is driven by `STAT_LED`, so it is `STAT`, not `PWR`). Front (`F.SilkS`, the side seen on the printer: it faces the rear): short function names next to each connector, button, LED and jumper, and the pin labels a user needs while plugging in. Back (`B.SilkS`, mirrored, faces the motor and is only seen off the printer): board name with `${REVISION}`, `${ISSUE_DATE}` and the repo URL (title-block variables, so the silk follows the title block), a pin label beside every THT pin, the connector names behind their connectors, and a short pinout legend for the SMD connectors.
   - **Text:** height `≥ 0.8 mm` (board minimum, DRC `text_height`); a narrower width is allowed where a gap is tight. Place labels by script against the real ink box (`PCB_TEXT.GetEffectiveShape().BBox()`, not `GetBoundingBox()`, which adds `~50 %` line spacing) with clearance to pads, other silk, part courtyards (connector `Fab` bodies + `0.25 mm`) and the edge, and `≥ 0.5 mm` between labels so neighbours do not read as one.
   - **Check the 3D render of both sides**: a label beside a connector can still sit under its 3D body or read as belonging to the neighbour. Then re-run all gates.

---

## 5. Mandatory Verification Gate (Run Before Finishing)
Never report a PCB task "done" until **all 4 gates pass with 0 errors**. Run these via CLI/scripts in one batch to save tokens.

### Gate 1 — Schematic ERC & Netlist Parity
```bash
kicad-cli sch erc --severity-all --exit-code-violations <project>.kicad_sch
```
- **Pass:** `0` errors; netlist synced to PCB with `0` pad-to-net mismatches.

### Gate 2 — KiCad 10.0.8 DRC
```bash
kicad-cli pcb drc --schematic-parity --severity-error --severity-warning --exit-code-violations <project>.kicad_pcb
```
- **Pass:** `0` errors and `0` warnings (silkscreen included), `0` unconnected items/airwires, `0` schematic parity errors.
- *Exclusions:* `--severity-all` also counts excluded items, so it can never pass with a waiver. A waiver is a DRC exclusion in `.kicad_pro` (`drc_exclusions`) **with a comment naming the part and the reason**, and it is a last resort: fix the library first (see the silkscreen step). List the waivers with `--severity-exclusions` and review them. Current waivers: `R3`, `FB4`, `C17` (stock `0402`/`0603` footprints, a `0.3 mm` silk tick between the pads removed because it touched a neighbour's silk).
- *KiCad 10 exclusion matching:* for some footprints (here every connector) a correctly written `lib_footprint_mismatch` exclusion is not applied; fix those in the library instead.
- *Courtyard Trade-off:* On tight enclosures, courtyard overlaps inside connector L-recesses are acceptable **only if** physical `F.Fab`/`B.Fab` bodies have `≥ 0.25 mm` clearance and pads have `≥ 0.20 mm` solder-mask web.

### Gate 3 — Automated Python Regression Check
Run a quick Python check against the `.kicad_pcb` asserting:
1. **Mechanical Lock (once outline is agreed):** `Edge.Cuts` bounding box unchanged; `(dx, dy, drot) == (0, 0, 0)` for all locked connectors and mounting holes.
2. **Physical Bodies:** `0` overlapping `F.Fab` / `B.Fab` component bodies on the same layer.
3. **Clearance Double-Check:** `0` different-net via-to-pad, via-to-via, or trace-to-pad clearances `< 0.12 mm`.
4. **Power/Motor Widths:** No `24V`, `5V`, or stepper phase segment below its Section 3 minimum (excluding low-current pull-up/LED branches).
5. **Zones Filled:** `In1.Cu` (`GND`) and `In2.Cu` power zones contain valid `filled_polygon` geometry.
6. **Planes Intact:** `In1.Cu` and `In2.Cu` are layer type `power` and carry `0` tracks (vias only).
7. **No Via-in-Pad:** `0` board vias whose copper touches an SMD pad (footprint exposed-pad thermal vias excepted).
8. **Filter Placement (run before routing too):** every net joining one connector pin and one passive (ferrite, ESD, series R): pad-to-pad `≤ 9 mm` (`J1`–`FB8`/`FB9` `≤ 15 mm`, see section 2); every capacitor on an ADC input pin (MCU `TH_*`/`FIL_ANA`, `CS1237` `AINP`/`AINN`): `≤ 5.5 mm` from that pin, except the second CM cap of the load-cell pair (`C33`, `≤ 7 mm`: the `AINN` channel under `U6` ends at `C32`); `AINP`/`AINN` copper on `F.Cu` only with `0` vias.

### Gate 4 — Fab & Visual Sanity
- Export updated BOM, CPL, and Gerbers (or Top/Bottom 3D renders via `kicad-cli pcb render`) and verify `DNP` parts, silkscreen legibility, and connector access.
- **CPL in LCSC's footprint frame.** JLCPCB places each part by LCSC's own (EasyEDA) footprint: its origin goes to the CPL position and its orientation to the CPL rotation. Our render can be right while JLCPCB's preview turns or shifts the part: `P1` (Micro-Fit `43650-0212`) showed up 180° wrong (in can-loveboard too) and `J8` (HRO USB-C) 1.4 mm off. For every assembled connector (THT included), button or other non-stock package, download LCSC's footprint (`easyeda2kicad --footprint --3d --lcsc_id C…`), match it onto ours pin 1 to pin 1 (mechanical holes first where pads differ), and enter the rotation and origin offset in `export_fab.py` `JLC_FRAME`. The export applies it, checks the transform against every pad, and lists the corrections in the order README. Then check the part in JLCPCB's placement preview before paying.
- **Fab package:** `"C:/Program Files/KiCad/10.0/bin/python.exe" hardware/v1/export_fab.py` rebuilds `hardware/v1/fab/` (gitignored, can-loveboard layout): Gerbers + Excellon PTH/NPTH and the upload ZIP, the JLCPCB BOM (grouped by LCSC) and CPL with every assembled part, SMD and THT, and `README_JLCPCB_ORDER.txt`. It also rewrites the tracked `bom/klipper-nextruder_v1_bom.csv` (every part, THT and DNP included) and `bom/klipper-nextruder_v1_schematic.pdf`; a hand-made or one-off export goes stale (the Dec 5 BOM still listed the vertical 502584 CLIK-Mates after the swap to 502585, and an external review flagged it as a footprint mismatch). The parts come from footprint attributes (SMD and THT → JLCPCB, DNP / exclude-from-BOM skipped); the script fails on a part without an `LCSC` field, a part on `B.Cu`, or a CPL that does not list exactly the SMD + THT parts. Regenerate after every board change, never edit the outputs.
- **Board STEP:** `kicad-cli pcb export step --subst-models --no-dnp -f -o hardware/v1/bom/klipper-nextruder_v1.step hardware/v1/klipper-nextruder.kicad_pcb` (no `--include-tracks`: tracks grow it from `8.5` to `20 MB`). `cad/references/pcb.py` loads it in the Nextruder frame for the CAD integration and clearance checks; re-export it after every placement change.