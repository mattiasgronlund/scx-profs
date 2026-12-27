#!/usr/bin/env python3
# Written for solidcorex. Apache-2.0.
"""Writes `specs/Fractions.antt`: bounds of √π e^(x²) erfc x for the 23 rows of `ERFCX`, which the proof checks."""
import pathlib
from fractions import Fraction
from math import factorial

BITS = 256


def convergents(cn, count):
    """The numerators and the denominators at cn/16, each times 32^k, for k from 0 to count."""
    a, b = [0, 32], [1, 2 * cn]
    for k in range(1, count):
        a.append(2 * cn * a[-1] + k * 512 * a[-2])
        b.append(2 * cn * b[-1] + k * 512 * b[-2])
    return a, b


def bounds(cn, most):
    """m and the bounds from the convergents 2 m and 2 m + 1, which are less than `most` apart."""
    m = 2
    while True:
        a, b = convergents(cn, 2 * m + 1)
        low = (a[2 * m] << BITS) // b[2 * m]
        high = -((-a[2 * m + 1] << BITS) // b[2 * m + 1])
        if high - low < most * 2**BITS:
            return m, low, high
        m = m * 9 // 8 + 1


rows = []
for i in range(23):
    half = 2 ** (i // 4)
    centre = (9 + 2 * (i % 4)) * half
    _, b = convergents(centre, 23)
    size = sum(Fraction(b[k] * half**k, 256**k * factorial(k)) for k in range(23))
    m, low, high = bounds(centre, Fraction(1, 40 * 2**80) / size)
    n, _, top = bounds(centre - half, Fraction(1, 40 * 2**80))
    rows.append(f"    [ {m}, {low}, {high}, {n}, {top} ]")

(pathlib.Path(__file__).resolve().parent / "specs/Fractions.antt").write_text(
    """-- `rows.py` writes this file: fractions around y x = √π e ^ (x²) erfc x at the centre and at the lower end of each
-- interval of the table. A row has m, lo, hi and n, top: lo / 2 ^ 256 ≤ y ≤ hi / 2 ^ 256 at the centre, from the
-- convergents 2 m and 2 m + 1, and y ≤ top / 2 ^ 256 at the lower end, from the convergent 2 n + 1. `Checked.antt`
-- checks them.
from Prim.Native.Nat use ℕ
from std.List use List, [], ◌∷◌

abbrev pub fractions : List (List ℕ)
fractions = [
"""
    + ",\n".join(rows)
    + "\n]\n"
)
