"""The unit of `proofs/series` for `compare.py`."""
from units import Unit

SER = (
    "constant", "at", "set", "from_fn", "add", "sub", "add_scaled", "add_scaled_from", "merge_computed", "masked",
    "scale", "mul", "mul_valued", "inv_sqrt",
)
TRUNC = ("new", "computing", "skipping", "bit", "computes", "computed_mask", "degree", "s", "e")
VSER = ("constant", "add", "sub", "times", "dot", "cross")

UNIT = Unit(
    name="series",
    generic=True,
    rust={"series": "crates/scx-num/src/series.rs"},
    rattle={"lib": "proofs/series/src/lib.rt"},
    functions={
        **{("lib", f"Trunc::{n}"): "series" for n in TRUNC},
        **{("lib", f"Ser::{n}"): "series" for n in SER},
        ("lib", "InvSqrtSeries::update"): "series",
        **{("lib", f"VSer::{n}"): "series" for n in VSER},
    },
    imports={
        "series": {
            **{n: "crate::error" for n in ("Limit", "NumError", "NumFailure", "Result")},
            "Ivl": "crate::interval",
            "Vec3": "crate::vector3d",
        }
    },
    fixed={},
    structs={("lib", n): "series" for n in ("Trunc", "Ser", "InvSqrtSeries", "VSer")},
    traits={
        ("lib", "GnScalar"): ("series", ("of", "is_positive", "sqrt"), ()),
        ("lib", "SeriesStorage"): ("series", ("filled", "rows", "rows_mut"), ()),
    },
    impls={
        ("lib", "<Real as GnScalar>"): ("series", ()),
        ("lib", "<Ivl as GnScalar>"): ("series", ()),
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use core::ops::{Add, Div, Mul, Sub}; use errors::{Limit, NumError, NumFailure, Result}; use interval::Ivl;"
        " use vectors::Vec3; type Real = MaybeNan<f64>;",
    },
    complete=("series",),
)
