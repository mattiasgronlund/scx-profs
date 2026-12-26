#!/usr/bin/env python3
# Written for solidcorex. Apache-2.0.
"""Writes `src/tables.rt` and `specs/Tables.antt` from `LN_TAB` of `fmath/tables.rs`."""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
TEXT = (HERE.parent.parent / "crates/scx-num/src/fmath/tables.rs").read_text()

body = re.search(r"const LN_TAB: \[\(f64, f64, f64\); 128\] = \[(.*?)\n\];", TEXT, re.S)[1]
rows = [re.findall(r"0x[0-9a-f]{16}", line) for line in body.strip().split("\n")]
assert len(rows) == 128 and all(len(row) == 3 for row in rows)

with open(HERE / "src/tables.rt", "w") as f:
    f.write("//! Generated from `fmath/tables.rs` by `fmath_log_rare/gen_tables.py`: do not edit.\n")
    f.write("//! The bits of `c` near `1/m` for each part, and of `-ln(c)` as a high and a low part.\n\n")
    f.write("pub(crate) const LN_TAB: &[[u64; 3]; 128] = &[\n")
    f.writelines(f"    [{', '.join(row)}],\n" for row in rows)
    f.write("];\n")

with open(HERE / "specs/Tables.antt", "w") as f:
    f.write("-- Generated from `fmath/tables.rs` by `fmath_log_rare/gen_tables.py`: do not edit.\n")
    f.write("from Prim.Native.Nat use ℕ\nfrom std.List use List, [], ◌∷◌\n\n")
    f.write("abbrev pub ln_tab : List (List ℕ)\nln_tab = [\n")
    f.write(",\n".join(f"    [ {', '.join(row)} ]" for row in rows) + "\n  ]\n")
