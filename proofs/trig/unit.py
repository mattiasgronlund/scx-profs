"""The unit of `proofs/trig` for `compare.py`."""
from units import KRAWCZYK, Unit

UNIT = Unit(
    name="trig",
    generic=True,
    rust={"trig": "crates/scx-num/src/trig.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/trig/src/lib.rt", "fmath": "proofs/trig/src/fmath.rt"},
    functions={
        ("lib", "<Ivl as Ranged>::ends"): "trig",
        ("lib", "<Ivl as Ranged>::clip"): "trig",
        ("lib", "<Ivl as Ranged>::join"): "trig",
        ("lib", "<Ivl as Ranged>::undefined"): "trig",
        ("lib", "<Ivl as Ranged>::from_ivl"): "trig",
        ("lib", "<Ivl as Ranged>::constant_in"): "trig",
        ("lib", "<Ivl as Ranged>::gap"): "trig",
        ("lib", "<Ivl as Ranged>::sqr"): "trig",
        ("lib", "Trig::recip_sqrt"): "trig",
        ("lib", "Trig::atan"): "trig",
        ("lib", "<Ivl as Trig>::sin_cos"): "trig",
        ("lib", "<Ivl as Trig>::atan2"): "trig",
        ("lib", "<Ivl as Trig>::sinh_cosh"): "trig",
        ("lib", "<Ivl as Trig>::sqrt"): "trig",
        ("lib", "<Ivl as Trig>::atan"): "trig",
        ("lib", "<T as Elem>::sin_cos"): "trig",
        ("lib", "<T as Elem>::sinh_cosh"): "trig",
        ("lib", "<T as Elem>::sqrt"): "trig",
        ("lib", "<T as Elem>::atan2"): "trig",
    },
    imports={
        "trig": {
            "Neg": "core::ops",
            "Ivl": "crate::interval",
            "cmax": "crate::interval",
            "cmin": "crate::interval",
            "HALF_PI": "crate::math",
            "Ring": "crate::ring",
            "wide": "crate::ring",
        },
    },
    fixed={
        **{
            ("fmath", f): f"fn {f}(x: Real) -> (Real, Real) {{ let (s, c) = {m}::{f}(f64::from_bits(x.to_bits()));"
            " (MaybeNan::new(f64::from_bits(s.to_bits())), MaybeNan::new(f64::from_bits(c.to_bits()))) }"
            for f, m in (("sin_cos", "fmath_trig"), ("sinh_cosh", "fmath_exp"))
        },
        ("fmath", "atan2"): "fn atan2(y: Real, x: Real) -> Real { MaybeNan::new(f64::from_bits("
        "fmath_angle::atan2(f64::from_bits(y.to_bits()), f64::from_bits(x.to_bits())).to_bits())) }",
        ("fmath", "atan"): "fn atan(x: Real) -> Real { MaybeNan::new(f64::from_bits("
        "fmath_angle::atan(f64::from_bits(x.to_bits())).to_bits())) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] mod fmath; use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use core::ops::Neg; use interval::{Ivl, Ring, cmax, cmin, wide};"
        " ghost { from RattleIeee.Float use Float }; ghost { from Rattle.interval.types use Ivl };"
        " ghost { from reals.Dedekind use ℝ };"
        " type Real = MaybeNan<f64>;",
        "fmath": "use crate::Real; use core::num::MaybeNan;",
    },
    traits={
        ("lib", "Ranged"): (
            "trig", ("ends", "clip", "join", "undefined", "gap", "sqr", "from_ivl", "constant_in"),
            ("the body of from_ivl", "the body of constant_in"),
        ),
        ("lib", "Trig"): (
            "trig", ("sin_cos", "sinh_cosh", "sqrt", "recip_sqrt", "atan2", "atan"), (),
        ),
        ("lib", "Elem"): ("trig", ("sin_cos", "sinh_cosh", "sqrt", "atan2"), ()),
    },
    impls={
        ("lib", "<Ivl as Ranged>"): ("trig", ()),
        ("lib", "<Ivl as Trig>"): ("trig", ()),
        ("lib", "<T as Elem>"): ("trig", ()),
    },
    left_out={
        "trig": ("<f64 as Ranged>", "<f64 as Trig>"),
    },
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    not_proved=(
        "`Ranged` and `Trig` for `f64`: `proofs/interval` has no `Ring` for `f64`",
    ),
)
