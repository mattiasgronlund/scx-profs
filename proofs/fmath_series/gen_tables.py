#!/usr/bin/env python3
# Written for solidcorex. Apache-2.0.
"""Writes `specs/Tables.antt`: the 640-bit constants of `fmath/tables.rs`, the bits of 2/pi, and longer digits.

The longer digits are only claims. `specs/Constants.antt` proves them.
"""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
TEXT = (HERE.parent.parent / "crates/scx-num/src/fmath/tables.rs").read_text()
BIG = r"const %s: \(i64, \[u64; (\d+)\]\) = \((\d+), \[(.*?)\]\);"
WORDS = r"const %s: \[u64; (\d+)\] = \[(.*?)\];"


def words(body, count):
    found = re.findall(r"0x([0-9a-f]{16})", body.replace("_", ""))
    assert len(found) == int(count)
    return found


def atanh_inverse(k, bits):
    """atanh(1/k) times 2^bits."""
    power, total, n = (1 << bits) // k, 0, 1
    while power:
        total += power // n
        power //= k * k
        n += 2
    return total


def atan_inverse(k, bits):
    """atan(1/k) times 2^bits."""
    power, total, n, sign = (1 << bits) // k, 0, 1, 1
    while power:
        total += sign * (power // n)
        power //= k * k
        n += 2
        sign = -sign
    return total


GUARD = 64
LN_BITS, PI_BITS = 672, 1888
ln_2 = (2 * atanh_inverse(3, LN_BITS + GUARD)) >> GUARD
ln_five_fourths = (2 * atanh_inverse(9, LN_BITS + GUARD)) >> GUARD
half_pi = (8 * atan_inverse(5, PI_BITS + GUARD) - 2 * atan_inverse(239, PI_BITS + GUARD)) >> GUARD

with open(HERE / "specs/Tables.antt", "w") as f:
    f.write("-- Generated from `fmath/tables.rs` by `fmath_series/gen_tables.py`: do not edit.\n")
    f.write("from Prim.Native.Nat use ℕ\nfrom std.List use List, [], ◌∷◌\n")
    f.write("\n-- The constants of 640 bits: `0.m 2^e`, with the words of `m` from the highest\n")
    for name in ("LN2_BIG", "LN10_BIG", "PIO2_BIG"):
        count, exponent, body = re.search(BIG % name, TEXT, re.S).groups()
        low = name.lower()
        f.write(f"abbrev pub {low}_exponent : ℕ\n{low}_exponent = {exponent}\n\n")
        f.write(f"abbrev pub {low} : List ℕ\n{low} = [\n    ")
        f.write(",\n    ".join("0x" + w for w in words(body, count)) + "\n  ]\n\n")
    count, body = re.search(WORDS % "TWO_OVER_PI_BITS", TEXT, re.S).groups()
    f.write("-- The bits of 2/pi after the point\n")
    f.write("abbrev pub two_over_pi_bits : List ℕ\ntwo_over_pi_bits = [\n    ")
    f.write(",\n    ".join("0x" + w for w in words(body, count)) + "\n  ]\n")
    f.write(f"\n-- ln 2 and ln (5/4) times 2 ^ {LN_BITS}, and pi/2 times 2 ^ {PI_BITS}, each rounded down\n")
    for name, value in (("ln_2", ln_2), ("ln_five_fourths", ln_five_fourths), ("half_pi", half_pi)):
        f.write(f"abbrev pub {name}_digits : ℕ\n{name}_digits =\n    {hex(value)}\n\n")
