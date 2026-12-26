#!/usr/bin/env python3
# Written for solidcorex. Apache-2.0.
"""Writes the tables of `fmath` for their proofs: as Rattle code, and as AnTT lists."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
FMATH = ROOT / "crates/scx-num/src/fmath"


def table(text, name):
    """The entries of a table of `u64`, of arrays of them or of pairs of `f64`, as hexadecimal digits."""
    head, count, body = re.search(
        r"const %s: \[(\(f64, f64\)|\[u64; \d+\]|u64); (\d+)\] = \[(.*?)\n\];" % name, text, re.S
    ).groups()
    width = {"(": 2, "u": 0}[head[0]] if head[0] in "(u" else int(head[6:-1])
    bits = re.findall(r"0x([0-9a-f]{16})", body.replace("_", ""))
    rows = [bits[i : i + width] for i in range(0, len(bits), width)] if width else bits
    assert len(rows) == int(count) and (not width or len(rows[-1]) == width), name
    return rows


def write(source, crate, about, names):
    text = (FMATH / source).read_text()
    tables = {n: table(text, n) for n in names}
    with open(ROOT / "proofs" / crate / "src/tables.rt", "w") as f:
        f.write(f"//! Generated from `fmath/{source}` by `gen_tables.py`: do not edit.\n//! {about}\n")
        for name, rows in tables.items():
            words = isinstance(rows[0], str)
            kind = "u64" if words else f"[u64; {len(rows[0])}]"
            f.write(f"\npub(crate) const {name}: &[{kind}; {len(rows)}] = &[\n")
            for row in rows:
                f.write(f"    0x{row},\n" if words else f"    [{', '.join('0x' + x for x in row)}],\n")
            f.write("];\n")
    with open(ROOT / "proofs" / crate / "specs/Tables.antt", "w") as f:
        f.write(f"-- Generated from `fmath/{source}` by `gen_tables.py`: do not edit.\n")
        f.write("from Prim.Native.Nat use ℕ\nfrom std.List use List, [], ◌∷◌\n")
        for name, rows in tables.items():
            low = name.lower()
            words = isinstance(rows[0], str)
            f.write(f"\nabbrev pub {low} : List {'ℕ' if words else '(List ℕ)'}\n{low} = [\n    ")
            f.write(",\n    ".join("0x" + r if words else f"[ {', '.join('0x' + x for x in r)} ]" for r in rows))
            f.write("\n  ]\n")


write(
    "tables.rs",
    "fmath_exp",
    "The bits of `2^(i/4096)` and of `2^(j/128)`, as (high, low) pairs.",
    ("EXP2_I", "EXP2_J"),
)
write(
    "ln_table.rs",
    "fmath_log",
    "The bits of `c` near `1/m` for each part, and of `-ln(c)` as a high and a low part.",
    ("LN_PARTS",),
)
write(
    "atan_table.rs",
    "fmath_angle",
    "The bits of `atan(i/64)` and of `1/(1 + (i/64)^2)`, each as a high and a low part.",
    ("ATAN_PARTS",),
)
write(
    "wave_table.rs",
    "fmath_trig",
    "The bits of `sin(j pi/128)` for a full turn, each as a high and a low part, and of `sin(q pi/2)`.",
    ("WAVE", "QUARTERS"),
)
