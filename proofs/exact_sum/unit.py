"""The unit of `proofs/exact_sum` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="exact_sum",
    generic=True,
    rust={"exact_sum": "crates/scx-num/src/exact_sum.rs"},
    rattle={"lib": "proofs/exact_sum/src/lib.rt"},
    functions={
        **{("lib", f"TripleProducts::{n}"): "exact_sum" for n in ("new", "add", "sub", "sign", )},
        ("lib", "product"): "exact_sum",
    },
    imports={"exact_sum": {"X": "crate::expansion::Expansion", "Point3": "crate::vector3d"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use expansion::Expansion as X; use vectors::Point3;'
        " type Real = MaybeNan<f64>; impl TripleProducts {}",
    },
    structs={("lib", "TripleProducts"): "exact_sum"},
    # Rust derives `Default`. The field of `Expansion` is private to its crate, so Rattle takes the expansion of 0.
    rattle_only={
        ("lib", "<TripleProducts as Default>"): "impl Default for TripleProducts"
        " { fn default() -> Self { Self { sum: X::of(0.0) } } }",
    },
    closures={("lib", "product"): ("cross = |p: &X, q: &X, r: &X, s: &X| -> X",)},
    different={
        ("lib", "TripleProducts::divided_by"): ("exact_sum", "`quotient(&d)` stands for `approx().div(d.approx()).round()`"),
    },
    complete=("exact_sum",),
)
