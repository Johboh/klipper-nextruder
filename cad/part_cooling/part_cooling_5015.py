"""Part cooling for the 5015 blower (``cad/references/blowers.py``): see ``cooling.py``.

Print floor-down (the ring's bottom on the bed) in ASA, ABS, PC or PCCF, no supports.
Run: ``.venv\\Scripts\\python -X utf8 -m cad.part_cooling.part_cooling_5015``
"""

from __future__ import annotations

from cad.common import export_part
from cad.part_cooling import cooling
from cad.render import PART_COLORS

NAME = "Part_Cooling_5015"
BLOWER = "5015"


def build():
    return cooling.build(cooling.variant(BLOWER))


def main() -> None:
    part = build()
    export_part(part, NAME, cooling.HERE, color=PART_COLORS["orange"], label="Part cooling, 5015 blower (printed)")
    print(cooling.report(cooling.variant(BLOWER), part))


if __name__ == "__main__":
    main()
