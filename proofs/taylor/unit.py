"""The unit of `proofs/taylor` for `compare.py`: a first part of the module."""
from units import Unit

UNIT = Unit(
    name="taylor",
    generic=True,
    rust={"taylor": "crates/scx-num/src/taylor_model.rs"},
    rattle={"lib": "proofs/taylor/src/lib.rt"},
    functions={
        ("lib", "is_zero"): "taylor",
        ("lib", "power_range"): "taylor",
        ("lib", "add0"): "taylor",
        ("lib", "neg"): "taylor",
        ("lib", "sub0"): "taylor",
        ("lib", "mul0"): "taylor",
        ("lib", "TmN::constant"): "taylor",
        ("lib", "TmN::whole"): "taylor",
        ("lib", "TmN::scale"): "taylor",
        ("lib", "TmN::poly_range"): "taylor",
        ("lib", "TmN::range"): "taylor",
    },
    imports={
        "taylor": {
            **{n: "core::ops" for n in ("Add", "Div", "Mul", "Sub")},
            "Ivl": "crate::interval",
            "Ring": "crate::ring",
            "TayScalar": "crate::ring",
            "GnScalar": "crate::series",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use interval::Ivl;'
        " ghost { from Rattle.interval.types use Ivl }; type Real = MaybeNan<f64>; impl<const N: usize> TmN<N> {}",
    },
    structs={("lib", "TmN"): "taylor"},
    traits={},
    impls={},
    left_out={
        "taylor": (
            *(f"<TmN<N> as {t}>" for t in ("Add", "Sub", "Mul", "Div", "Ring", "TayScalar", "GnScalar")),
            *(
                f"fn TmN::{f}"
                for f in ("from_poly", "points", "from_points", "mid_poly", "with_rem", "add_ivl", "at", "middles", "recip", "sqrt_tm")
            ),
            "type Tm",
        ),
    },
    complete=("taylor",),
    rattle_only={},
    not_proved=(
        "the operators of `TmN`, `recip` and `Ring for TmN`: not written yet",
    ),
)
