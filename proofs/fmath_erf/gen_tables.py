#!/usr/bin/env python3
# Written for solidcorex. Apache-2.0.
"""Writes `src/tables.rt` and `specs/Tables.antt` from `ERF`, `ERF_TAIL` and `ERFCX` of `fmath/tables.rs`."""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
TEXT = (HERE.parent.parent / "crates/scx-num/src/fmath/tables.rs").read_text()


def bits(name):
    at = TEXT.index(f"const {name}:")
    return re.findall(r"from_bits\((0x[0-9a-f]+)\)", TEXT[at : TEXT.index("];\n", at)])


def pairs(xs, form):
    return [f"({form(a)}, {form(b)})" for a, b in zip(xs[::2], xs[1::2])]


def listed(xs):
    return "[ " + ", ".join(xs) + " ]"


def double(x):
    return f"f64::from_bits({x})"


lead, tail, table = bits("ERF"), bits("ERF_TAIL"), bits("ERFCX")
assert (len(lead), len(tail), len(table)) == (10, 10, 23 * 29)
rows = [(table[29 * i : 29 * i + 12], table[29 * i + 12 : 29 * i + 29]) for i in range(23)]

out = [
    "//! Generated from `ERF`, `ERF_TAIL` and `ERFCX` of `fmath/tables.rs`: do not edit.",
    "",
    "/// The coefficients of `erf(x) / x`, as (high, low).",
    "pub(crate) const ERF: [(f64, f64); 5] = [",
    *(f"    {p}," for p in pairs(lead, double)),
    "];",
    "/// Those after `ERF`.",
    "pub(crate) const ERF_TAIL: [f64; 10] = [",
    *(f"    {double(x)}," for x in tail),
    "];",
    "/// One row of `ERFCX`.",
    "pub(crate) type ErfcxRow = ([(f64, f64); 6], [f64; 17]);",
    "/// The coefficients of `e^(x^2) erfc x` at 23 centres.",
    "pub(crate) const ERFCX: [ErfcxRow; 23] = [",
]
for high, low in rows:
    out += [f"    ([{', '.join(pairs(high, double))}],", f"     [{', '.join(map(double, low))}]),"]
(HERE / "src/tables.rt").write_text("\n".join([*out, "];", ""]))

spec = [
    "-- Generated from `ERF`, `ERF_TAIL` and `ERFCX` of `fmath/tables.rs`: do not edit. Each entry is the bits of a double.",
    "from Prim.Native.Nat use ℕ",
    "from std.List use List, [], ◌∷◌",
    "",
    "-- High and low parts",
    "abbrev pub erf_lead : List (ℕ × ℕ)",
    f"erf_lead = {listed(pairs(lead, str))}",
    "",
    "abbrev pub erf_tail : List ℕ",
    f"erf_tail = {listed(tail)}",
    "",
    "-- For each centre: the coefficients of h ^ 0 to h ^ 5, high and low, and those of h ^ 6 to h ^ 22",
    "abbrev pub erfcx : List (List (ℕ × ℕ) × List ℕ)",
    "erfcx = [",
    ",\n".join(f"    ({listed(pairs(high, str))},\n     {listed(low)})" for high, low in rows),
    "]",
    "",
]
(HERE / "specs/Tables.antt").write_text("\n".join(spec))
