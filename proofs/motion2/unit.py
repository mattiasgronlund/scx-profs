"""The unit of `proofs/motion2` for `compare.py`."""
from units import Unit

RIGID = ("angle", "shift", "vector", )
SIMILARITY = (
    "scale", "angle", "mirrored", "shift", "vector", "direction_angle", "sweep",
)

UNIT = Unit(
    name="motion2",
    generic=True,
    rust={"motion2": "crates/scx-num/src/motion2.rs"},
    rattle={"lib": "proofs/motion2/src/lib.rt"},
    functions={
        **{("lib", f"Rigid2::{n}"): "motion2" for n in RIGID},
        **{("lib", f"Similarity2::{n}"): "motion2" for n in SIMILARITY},
        ("lib", "<Similarity2 as From<Rigid2>>::from"): "motion2",
    },
    imports={
        "motion2": {"fmath": "crate", **{n: "crate::vector2d" for n in ("Point2", "UnitVec2", "Vec2")}},
    },
    fixed={
        ("lib", "sin_cos"): "fn sin_cos(x: Real) -> (Real, Real)"
        " { let (s, c) = fmath_trig::sin_cos(f64::from_bits(x.to_bits()));"
        " (MaybeNan::new(f64::from_bits(s.to_bits())), MaybeNan::new(f64::from_bits(c.to_bits()))) }",
        ("lib", "atan2"): "fn atan2(y: Real, x: Real) -> Real"
        " { MaybeNan::new(f64::from_bits(fmath_angle::atan2(f64::from_bits(y.to_bits()),"
        " f64::from_bits(x.to_bits())).to_bits(),)) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use vectors::{ EFF_ZERO_SQ, FloatTests, Point2, UnitVec2,'
        " Vec2 }; type Real = MaybeNan<f64>; impl Rigid2 {} impl Similarity2 {}",
    },
    structs={("lib", "Rigid2"): "motion2", ("lib", "Similarity2"): "motion2"},
    unlike={("lib", "const Rigid2::IDENTITY"): ("motion2", "`NOUGHT`, which is `Vec2::new(0.0, 0.0)`, stands for `Vec2::ZERO`")},
    impls={("lib", "<Similarity2 as From<Rigid2>>"): ("motion2", ())},
    different={
        ("lib", "Rigid2::onto"): (
            "motion2",
            "`normalized` of the trait `PlaneVec` gives a `Vec2`, thus `f.dot(t)` stands for `f.dot(*t)`: only `//vectors` can make a `UnitVec2`",
        ),
        ("lib", "Rigid2::point"): ("motion2", "`.plus(v)` of the trait `PlaneVec` stands for `+ v`: only `//vectors` can have an operator of `Vec2`"),
        ("lib", "Rigid2::then"): ("motion2", "`.plus(v)` of the trait `PlaneVec` stands for `+ v`: only `//vectors` can have an operator of `Vec2`"),
        ("lib", "Rigid2::shifted"): ("motion2", "`.plus(v)` of the trait `PlaneVec` stands for `+ v`: only `//vectors` can have an operator of `Vec2`"),
        ("lib", "Similarity2::point"): ("motion2", "`.plus(v)` of the trait `PlaneVec` stands for `+ v`: only `//vectors` can have an operator of `Vec2`"),
        ("lib", "Rigid2::inverse"): ("motion2", "`Vec2::new(0.0, 0.0)` stands for `Vec2::ZERO`"),
        ("lib", "Rigid2::new"): ("motion2", "it is the same, but it calls the copy `<Vec2 as PlaneVec>::is_finite` of the crate, which no unit compares"),
        ("lib", "Rigid2::along"): ("motion2", "it is the same, but it calls the copy `<Vec2 as PlaneVec>::is_finite` of the crate, which no unit compares"),
        ("lib", "Similarity2::new"): ("motion2", "it is the same, but it calls the copy `<Vec2 as PlaneVec>::is_finite` of the crate, which no unit compares"),
        ("lib", "Similarity2::preimage"): ("motion2", "it is the same, but it calls the copy `<Point2 as PlanePoint>::to_vec` of the crate, which no unit compares"),
    },
    helpers={
        ("lib", "const NOUGHT"): "`Rigid2::IDENTITY` and `Rigid2::inverse` use it for `Vec2::ZERO`",
        ("lib", "trait PlaneVec"): "it has the functions of `Vec2` that `//vectors` does not have",
        ("lib", "impl for <Vec2 as PlaneVec>"): "it has the functions of `Vec2` that `//vectors` does not have",
        ("lib", "trait PlanePoint"): "it has the function of `Point2` that `//vectors` does not have",
        ("lib", "impl for <Point2 as PlanePoint>"): "it has the function of `Point2` that `//vectors` does not have",
    },
    complete=("motion2",),
    not_proved=(
        "`Rigid2::onto`: that `point` puts `from` exactly on `to` is false for doubles. The contract gives the limit 2^-52 times the"
        " sum of the sizes of the shift and of `to`, in each coordinate",
    ),
)
