"""The unit of `proofs/small_matrix` for `compare.py`."""
from units import Unit

NAMES = (
    "vec_triple_product", "determinate_3x3", "inverse_3x3", "determinate_4x4", "determinant_3x3", "mult_4x4",

)

UNIT = Unit(
    name="small_matrix",
    generic=True,
    rust={"small_matrix": "crates/scx-num/src/small_matrix.rs"},
    rattle={"lib": "proofs/small_matrix/src/lib.rt"},
    functions={("lib", n): "small_matrix" for n in NAMES},
    imports={
        "small_matrix": {
            **{n: "crate::error" for n in ("NumError", "NumFailure", "Result")},
            "is_zero": "crate::tol",
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan;'
        " use errors::{NumError, NumFailure, Result}; use ranges::is_zero; type Real = MaybeNan<f64>;",
    },
    different={
        ("lib", "minor_3x3"): ("small_matrix", "two iterators with `next` stand for the two `zip` with a filtered iterator: `Zip::next` is total only when `count` of its parts is, and `Filter::count` is partial"),
        ("lib", "inverse_4x4"): ("small_matrix", "it is the same, and it calls `minor_3x3`"),
    },
    complete=("small_matrix",),
)
