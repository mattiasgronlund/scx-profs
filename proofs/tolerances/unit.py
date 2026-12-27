# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `tolerances`."""
from units import Unit

UNIT = Unit(
    name="tolerances",
    generic=True,
    rust={"tol": "crates/scx-num/src/tol.rs", "certified": "crates/scx-num/src/certified.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/tolerances/src/lib.rt"},
    functions={
        ("lib", "gamma"): "certified",
        **{
            ("lib", n): "tol"
            for n in (
                "zone_for_size within_contact_tol rounding_of_copies coincidence_reach_3d zone_reach_3d"
                " within_coincidence_tol map_to_1d"
            ).split()
        },
    },
    imports={
        "tol": {
            **{n: "crate::math" for n in ("EFF_ZERO", "Vec3")},
            **{n: "crate::units" for n in ("Accuracy", "Length", "ParamTol", "Resolution", "coincident")},
            "Extent1d": "crate::extent1d",
            "gamma": "crate::certified",
        },
    },
    known={
        "tol": {
            **{n: "crate::math" for n in ("EFF_ZERO_SQ", "EFF_ZERO_PARAM", "EFF_ZERO_RAD", "EFF_ZERO_SQRT")},
            "Extent3d": "crate::extent3d",
            "Vec2": "crate::vector2d",
        },
    },
    fixed={
        ("lib", "powf"): "fn powf(x: Real, y: Real) -> Real"
        " { Real::new(fmath_power::powf(f64::from_bits(x.to_bits()), f64::from_bits(y.to_bits()))) }",
        ("lib", "log10"): "fn log10(x: Real) -> Real { Real::new(fmath_log::log10(f64::from_bits(x.to_bits()))) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use ranges::Extent1d; use units::{Accuracy, Length, ParamTol, Resolution, coincident}; use vectors::Vec3;"
        " ghost { from RattleIeee.Float use Float }; ghost { from Rattle.units.types use Length as Size };"
        " type Real = MaybeNan<f64>;",
    },
    different={
        ("lib", "is_degenerate"): ("tol", "it is the same, but it calls the copy `<Vec3 as Shorter>::is_zero` of the crate, which no unit compares"),
    },
    helpers={
        ("lib", "trait Shorter"): "it has the function `Vec3::is_zero`, which `//vectors` does not have",
        ("lib", "impl for <Vec3 as Shorter>"): "it has the function `Vec3::is_zero`, which `//vectors` does not have",
        ("lib", "trait Contacts"): "it has the function `Resolution::contact`: only `//units` can have a function of `Resolution`",
        ("lib", "impl for <Resolution as Contacts>"): "it has the function `Resolution::contact`: only `//units` can have a function of `Resolution`",
    },
    not_proved=(
        "`are_parallel` and `are_perpendicular`: they have no copy, because `//vectors` does not have `Vec3::is_parallel_to` and `Vec3::is_perpendicular_to`",
    ),
)
