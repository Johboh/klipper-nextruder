"""Rebuild every generated CAD output that is older than what it is made from.

Each target is one script (run as ``python -m <module>``) with its outputs.  A
target is stale when its first output is missing or older than any of its
inputs:

* its script and every ``cad`` module it imports, transitively (found by
  parsing the imports, so a new import needs no entry here);
* the files listed in ``reads``: other targets' outputs (a STEP it imports) and
  the board files.  The reference models in ``cad/references`` are fixed
  downloads and are not tracked.

Stale targets are rebuilt in the order of ``TARGETS`` (upstream first), so a
change to a part rebuilds everything made from it: the fit test, the assembly
and CNC nesting, the integration.  ``cad/verify_assembly.py`` refuses to run
while anything is stale.

Modification times are what count: after a git checkout or a copy, run this
once (``--all`` if in doubt).

Run: ``.venv\\Scripts\\python -X utf8 -m cad.build [--check | --all]``.
"""

from __future__ import annotations

import argparse
import ast
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAD = "cad"


@dataclass(frozen=True)
class Target:
    module: str
    outputs: tuple[str, ...]                   # repo-relative; the first one dates the target
    reads: tuple[str, ...] = field(default=())  # repo-relative data inputs


_SZ = "cad/sovol_zero"
_HOLDER = "cad/pcb_holder"
FRONT_PLATE = f"{_SZ}/Sovol_Zero_Mount_Front_Plate.step"
TOP_BRIDGE = f"{_SZ}/Sovol_Zero_Mount_Top_Bridge.step"
HOLDER_PLATE = f"{_HOLDER}/PCB_Holder_Plate.step"
HOLDER_BRACKET = f"{_HOLDER}/PCB_Holder_Bracket.step"
BED_SPACER = f"{_SZ}/Sovol_Zero_Bed_Spacer.step"
_COOL = "cad/part_cooling"
COOLING = {v: f"{_COOL}/Part_Cooling_{v}.step" for v in ("5020", "5015")}
BLOWER_STEPS = ("cad/references/core_one_5020_blower_fan.step", "cad/references/xl_plus_5015_blower_fan.step")
PCB_STEP = "hardware/v1/bom/klipper-nextruder_v1.step"
KICAD_PCB = "hardware/v1/klipper-nextruder.kicad_pcb"

# Upstream first.  Add every new script that writes an output here, with the outputs of
# other targets it reads.
TARGETS: tuple[Target, ...] = (
    Target("cad.pcb_envelope", ("cad/renders/PCB_Envelope.png",), (KICAD_PCB,)),
    Target("cad.pcb_holder.plate", (HOLDER_PLATE, f"{_HOLDER}/PCB_Holder_Plate.stl")),
    Target("cad.pcb_holder.bracket", (HOLDER_BRACKET, f"{_HOLDER}/PCB_Holder_Bracket.stl")),
    Target("cad.references.blowers", tuple(f"cad/references/renders/{Path(x).stem}.png" for x in BLOWER_STEPS),
           BLOWER_STEPS),
    Target("cad.part_cooling.part_cooling_5020", (COOLING["5020"], f"{_COOL}/Part_Cooling_5020.stl"), BLOWER_STEPS[:1]),
    Target("cad.part_cooling.part_cooling_5015", (COOLING["5015"], f"{_COOL}/Part_Cooling_5015.stl"), BLOWER_STEPS[1:]),
    Target("cad.part_cooling.assembly",
           tuple(f"{_COOL}/renders/Part_Cooling_{v}_{k}.png" for v in COOLING for k in ("Assembly", "Airflow")),
           (*COOLING.values(), *BLOWER_STEPS)),
    Target("cad.sovol_zero.mount_front_plate", (FRONT_PLATE, f"{_SZ}/Sovol_Zero_Mount_Front_Plate.stl")),
    Target("cad.sovol_zero.mount_front_plate_hex",
           (f"{_SZ}/Sovol_Zero_Mount_Front_Plate_Hex.step", f"{_SZ}/Sovol_Zero_Mount_Front_Plate_Hex.stl")),
    Target("cad.sovol_zero.mount_top_bridge", (TOP_BRIDGE, f"{_SZ}/Sovol_Zero_Mount_Top_Bridge.stl")),
    Target("cad.sovol_zero.mount_fit_test", (f"{_SZ}/Sovol_Zero_Mount_Fit_Test.step",
                                             f"{_SZ}/Sovol_Zero_Mount_Fit_Test.stl"), (FRONT_PLATE, TOP_BRIDGE)),
    Target("cad.sovol_zero.assembly", (f"{_SZ}/Sovol_Zero_Mount_Assembly.step",
                                       f"{_SZ}/Sovol_Zero_Mount_CNC_Nested.step",
                                       f"{_SZ}/renders/Sovol_Zero_Mount_CNC_Nested.png"), (FRONT_PLATE, TOP_BRIDGE)),
    Target("cad.sovol_zero.bed_spacer", (BED_SPACER, f"{_SZ}/Sovol_Zero_Bed_Spacer.stl")),
    Target("cad.sovol_zero.bed_raise", (f"{_SZ}/Sovol_Zero_Bed_Raise.step",), (BED_SPACER,)),
    Target("cad.sovol_zero.mount_integration", (f"{_SZ}/Sovol_Zero_Mount_Integration.step",),
           (FRONT_PLATE, TOP_BRIDGE, HOLDER_PLATE, HOLDER_BRACKET, PCB_STEP, *COOLING.values(), *BLOWER_STEPS)),
)


def module_file(module: str) -> Path | None:
    base = ROOT.joinpath(*module.split("."))
    for p in (base.with_suffix(".py"), base / "__init__.py"):
        if p.is_file():
            return p
    return None


def _imports(path: Path) -> set[str]:
    """The ``cad`` modules a file imports (``from cad.x import y`` counts ``cad.x.y`` when that is a module)."""

    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8-sig"))):
        if isinstance(node, ast.Import):
            found |= {a.name for a in node.names if a.name.split(".")[0] == CAD}
        elif isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] == CAD:
            found.add(node.module)
            found |= {f"{node.module}.{a.name}" for a in node.names if module_file(f"{node.module}.{a.name}")}
    return {m for m in found if module_file(m)}


def source_files(module: str) -> set[Path]:
    """The module's file and every ``cad`` module file it imports, transitively."""

    seen: set[str] = set()
    todo = [module]
    while todo:
        m = todo.pop()
        if m in seen:
            continue
        seen.add(m)
        todo += _imports(module_file(m))
    return {module_file(m) for m in seen}


def stale_reason(t: Target) -> str | None:
    """Why ``t`` must be rebuilt, or None when its outputs are up to date."""

    missing = [o for o in t.outputs if not (ROOT / o).is_file()]
    if missing:
        return f"missing {missing[0]}"
    built = min((ROOT / o).stat().st_mtime for o in t.outputs)
    inputs = source_files(t.module) | {ROOT / r for r in t.reads}
    newer = sorted((p for p in inputs if p.is_file() and p.stat().st_mtime > built),
                   key=lambda p: -p.stat().st_mtime)
    if newer:
        return f"{newer[0].relative_to(ROOT).as_posix()} is newer" + (f" (+{len(newer) - 1})" if len(newer) > 1 else "")
    return None


def stale() -> list[tuple[Target, str]]:
    return [(t, r) for t in TARGETS if (r := stale_reason(t))]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="only list stale targets; exit 1 if any")
    group.add_argument("--all", action="store_true", help="rebuild every target")
    args = parser.parse_args()
    if args.check:
        todo = stale()
        for t, why in todo:
            print(f"stale: {t.module} ({why})")
        print("up to date" if not todo else f"{len(todo)} stale: run python -m cad.build")
        return 1 if todo else 0
    t0 = time.time()
    for t in TARGETS:             # in order: rebuilding one makes its dependents stale
        why = "--all" if args.all else stale_reason(t)
        if not why:
            continue
        print(f"[{time.time() - t0:.0f} s] {t.module}: {why}", flush=True)
        if subprocess.run([sys.executable, "-X", "utf8", "-m", t.module], cwd=ROOT).returncode:
            print(f"FAILED: {t.module}")
            return 1
    print(f"[{time.time() - t0:.0f} s] all outputs up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
