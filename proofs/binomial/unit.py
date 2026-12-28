"""The text comparison of `crates/scx-num/src/binomial.rs`."""

from units import Unit

UNIT = Unit(
    name="binomial",
    generic=True,
    rust={"binomial": "crates/scx-num/src/binomial.rs"},
    rattle={"lib": "proofs/binomial/src/lib.rt"},
    functions={
        ("lib", n): "binomial"
        for n in ("pascal_rows", "pascal", "pascal_wide", "binomial", "tabled", "binomials", "tabled_row")
    },
    imports={},
    fixed={},
    heads={"lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; type Real = MaybeNan<f64>;'},
    consts={("lib", n): "binomial" for n in ("COMMON_MAX_ROW", "MAX_ROW", "LOW")},
    complete=("binomial",),
)
