"""The unit of `proofs/taylor` for `compare.py`: a first part of the module."""
from units import Unit

UNIT = Unit(
    name="taylor",
    generic=True,
    rust={"taylor": "crates/scx-num/src/taylor_model.rs", "ring": "crates/scx-num/src/ring.rs"},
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
        ("lib", "TmN::points"): "taylor",
        ("lib", "TmN::middles"): "taylor",
        ("lib", "TmN::recip"): "taylor",
        **{("lib", f"TmN::{n}"): "taylor" for n in ("from_poly", "from_points", "mid_poly", "with_rem", "add_ivl", "at", "sqrt_tm")},
        **{("lib", f"<TmN<N> as TayScalar>::{n}"): "taylor" for n in ("sqrt_s", "acos_s", "sin_cos_s")},
        **{("lib", f"<TmN<N> as GnScalar>::{n}"): "taylor" for n in ("is_positive", "sqrt")},
        ("lib", "<TmN<N> as Add>::add"): "taylor",
        ("lib", "<TmN<N> as Sub>::sub"): "taylor",
        ("lib", "<TmN<N> as Mul>::mul"): "taylor",
        ("lib", "<TmN<N> as Div>::div"): "taylor",
        ("lib", "<TmN<N> as Ring>::lift"): "taylor",
        **{("lib", f"<TmN<N> as Ring>::{n}"): "ring" for n in ("range_ends", "join_padded", "div_pair")},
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
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::ops::{Add, Div, Mul, Sub}; use interval::{Ivl, Ring}; use series::GnScalar; use trig::ring::TayScalar;'
        " ghost { from Rattle.interval.types use Ivl }; ghost { use Rattle.interval.specs as interval_specs };"
        " ghost { use Rattle.series.specs as series_specs }; ghost { use Rattle.trig.specs as trig_specs }; ghost { from std.Option use none }; type Real = MaybeNan<f64>; impl<const N: usize> TmN<N> {}",
    },
    structs={("lib", "TmN"): "taylor"},
    types={("lib", "Tm"): "taylor"},
    traits={},
    impls={
        ("lib", "<TmN<N> as Add>"): ("taylor", ()),
        ("lib", "<TmN<N> as Sub>"): ("taylor", ()),
        ("lib", "<TmN<N> as Mul>"): ("taylor", ()),
        ("lib", "<TmN<N> as Div>"): ("taylor", ()),
        ("lib", "<TmN<N> as Ring>"): ("taylor", ()),
        ("lib", "<TmN<N> as TayScalar>"): ("taylor", ()),
        ("lib", "<TmN<N> as GnScalar>"): ("taylor", ()),
    },
    different={
        ("lib", "<TmN<N> as GnScalar>::of"): ("taylor", "it has the body of `lift` in place of the call: the trait `Ring` promises what `lift` holds, and not which model it gives"),
    },
    complete=("taylor",),
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    not_proved=(
        "a model with `N = 0` loses its constant: the laws of `Ring for TmN` need `N` not 0",
        "a quotient whose reciprocal has a coefficient without a number, such as `1 / (1e-200 + 1e200 t^2)`: the law of `/` leaves it out",
    ),
)
