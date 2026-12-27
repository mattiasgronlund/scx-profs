"""The unit of `proofs/trig` for `compare.py`."""
from units import KRAWCZYK, Unit

UNIT = Unit(
    name="trig",
    generic=True,
    rust={"trig": "crates/scx-num/src/trig.rs", "math": "crates/scx-num/src/math.rs",
          "ring": "crates/scx-num/src/ring.rs"},
    rattle={"lib": "proofs/trig/src/lib.rt", "fmath": "proofs/trig/src/fmath.rt",
            "points": "proofs/trig/src/points.rt", "rings": "proofs/trig/src/ring.rt"},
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
        **{("points", f"Ring::{f}"): "ring" for f in ("range_ends", "join_padded", "div_pair")},
        ("points", "<f64 as Ring>::lift"): "ring",
        ("points", "Ranged::from_ivl"): "trig",
        ("points", "Ranged::constant_in"): "trig",
        **{("points", f"<f64 as Ranged>::{f}"): "trig" for f in ("ends", "clip", "join", "undefined", "gap", "sqr")},
        ("points", "Trig::recip_sqrt"): "trig",
        **{("points", f"<f64 as Trig>::{f}"): "trig" for f in ("sin_cos", "sinh_cosh", "sqrt", "atan2", "atan")},
        **{("points", f"<f64 as TayScalar>::{f}"): "ring" for f in ("sqrt_s", "acos_s", "sin_cos_s")},
        ("rings", "smin"): "ring",
        ("rings", "smax"): "ring",
        ("rings", "acos_clamped"): "ring",
        **{("rings", f"<Ivl as TayScalar>::{f}"): "ring" for f in ("sqrt_s", "acos_s", "sin_cos_s")},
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
        "ring": {
            "Add": "core::ops",
            "Div": "core::ops",
            "Mul": "core::ops",
            "Sub": "core::ops",
            "Ivl": "crate::interval",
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
        **{
            ("fmath", f): f"fn {f}(x: Real) -> Real {{ MaybeNan::new(f64::from_bits("
            f"{m}::{f}(f64::from_bits(x.to_bits())).to_bits())) }}"
            for f, m in (("atan", "fmath_angle"), ("acos", "fmath_angle"), ("sin", "fmath_trig"), ("cos", "fmath_trig"))
        },
    },
    heads={
        "lib": '#![targets("x86_64-linux")] mod fmath; mod points; mod ring; use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use core::ops::Neg; use interval::{Ivl, Ring, cmax, cmin, wide};"
        " ghost { from RattleIeee.Float use Float }; ghost { from Rattle.interval.types use Ivl };"
        " ghost { from reals.Dedekind use ℝ };"
        " type Real = MaybeNan<f64>;",
        "fmath": "use crate::Real; use core::num::MaybeNan;",
        "points": "use core::num::MaybeNan; use core::ops::{Add, Div, Mul, Neg, Sub}; use crate::ring::acos_clamped; use interval::Ivl;"
        " ghost { from Rattle.interval.types use Ivl }; ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>;",
        "rings": "use core::num::MaybeNan; use interval::{Ivl, Ring, wide}; ghost { from reals.Dedekind use ℝ };"
        " type Real = MaybeNan<f64>;",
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
        ("points", "Ring"): ("ring", ("lift", "range_ends", "join_padded", "div_pair"), ()),
        ("points", "Ranged"): (
            "trig", ("ends", "clip", "join", "undefined", "gap", "sqr", "from_ivl", "constant_in"), (),
        ),
        ("points", "Trig"): (
            "trig", ("sin_cos", "sinh_cosh", "sqrt", "recip_sqrt", "atan2", "atan"), ("the body of atan",),
        ),
        ("points", "TayScalar"): ("ring", ("sqrt_s", "acos_s", "sin_cos_s"), ()),
        ("rings", "TayScalar"): ("ring", ("sqrt_s", "acos_s", "sin_cos_s"), ()),
    },
    impls={
        ("lib", "<Ivl as Ranged>"): ("trig", ()),
        ("lib", "<Ivl as Trig>"): ("trig", ()),
        ("lib", "<T as Elem>"): ("trig", ()),
        ("points", "<f64 as Ring>"): ("ring", ()),
        ("points", "<f64 as Ranged>"): ("trig", ()),
        ("points", "<f64 as Trig>"): ("trig", ()),
        ("points", "<f64 as TayScalar>"): ("ring", ()),
        ("rings", "<Ivl as TayScalar>"): ("ring", ()),
    },
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    not_proved=(
        "a limit for the error of the operations and the functions for `f64`, but that one of `fmath`",
        "that the traits of `points` for `f64` and those for `Ivl` are one trait: each one has its own promise",
        "a fixed range for `acos_s` and `sin_cos_s` of an `Ivl` that passes the test of the code but has an end outside [-1, 1] or [0, pi/2]. Its"
        " ends are not in order, for example [5, -5]. The contract gives the ends that `wide` makes, and these can be the full line",
    ),
)
