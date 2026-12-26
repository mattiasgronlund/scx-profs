#!/usr/bin/env python3
# Written for solidcorex. Apache-2.0.
"""Writes the tables of `fmath/tables.rs` that the rare trigonometric paths use: as Rattle code, and as AnTT lists."""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
TEXT = (HERE.parent.parent / "crates/scx-num/src/fmath/tables.rs").read_text()


def table(name, width):
    count, body = re.search(r"const %s: \[[^=]*; (\d+)\] = \[(.*?)\];" % name, TEXT, re.S).groups()
    bits = re.findall(r"0x([0-9a-f]{16})", body.replace("_", ""))
    rows = [bits[i : i + width] for i in range(0, len(bits), width)]
    assert len(rows) == int(count) and len(rows[-1]) == width, name
    return rows


tables = {"SINCOS_TAB": table("SINCOS_TAB", 4), "TWO_OVER_PI": table("TWO_OVER_PI", 1)}
with open(HERE / "src/tables.rt", "w") as f:
    f.write("//! Generated from `fmath/tables.rs` by `gen_tables.py` of this crate: do not edit.\n")
    f.write("//! The bits of `sin(i/64)` and of `cos(i/64)`, each as a high and a low part, and the bits of `2/pi`.\n")
    for name, rows in tables.items():
        single = len(rows[0]) == 1
        f.write(f"\npub(crate) const {name}: &[{'u64' if single else '[u64; 4]'}; {len(rows)}] = &[\n")
        for row in rows:
            f.write(f"    0x{row[0]},\n" if single else f"    [{', '.join('0x' + x for x in row)}],\n")
        f.write("];\n")
with open(HERE / "specs/Tables.antt", "w") as f:
    f.write("-- Generated from `fmath/tables.rs` by `gen_tables.py` of this crate: do not edit.\n")
    f.write("from Prim.Native.Nat use ℕ\nfrom std.List use List, [], ◌∷◌\n")
    for name, rows in tables.items():
        low = name.lower()
        single = len(rows[0]) == 1
        f.write(f"\nabbrev pub {low} : List {'ℕ' if single else '(List ℕ)'}\n{low} = [\n    ")
        f.write(",\n    ".join("0x" + r[0] if single else f"[ {', '.join('0x' + x for x in r)} ]" for r in rows))
        f.write("\n  ]\n")
