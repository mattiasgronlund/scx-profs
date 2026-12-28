# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `plane_nearest`: the plane nearest to a set of points, of `datum.rs`."""
from units import Unit

VECTOR3 = "scx_num::vector3d"

UNIT = Unit(
    name="plane_nearest",
    generic=True,
    rust={"datum": "crates/scx-algo/src/geom/datum.rs"},
    rattle={"lib": "proofs/plane_nearest/src/lib.rt"},
    functions={("lib", n): "datum" for n in (
        "FittedPlane::measured", "count_of", "sum_of", "Spread::size", "Spread::turn_apart", "spreads", "first_well_away", "farthest",
        "plane_nearest_points",
    )},
    structs={("lib", "FittedPlane"): "datum", ("lib", "Spread"): "datum"},
    imports={
        "datum": {
            "Frame": "scx_num::frame",
            "Point3": "scx_num::math",
            "UnitVec3": VECTOR3,
            "Vec3": VECTOR3,
            "sqrt": VECTOR3,
            "scale_by_pow2": "scx_num::rational",
            "two_sum": "scx_num::eft",
        },
    },
    lifted={("datum", "plane_nearest_points", "farthest"): "fn farthest<C>(points: &[Point3], of: C) -> f64 where C: Fn(&Point3) -> Vec3"},
    fixed={},
    closures={("lib", "plane_nearest_points"): ("of = |q: &Vec3| -> Real", "of = |p: Point3| -> Real")},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use affine::Frame; use datum::{ DatumError, Result, Tolerances, check_finite, frame, off_line, plane_through_points };"
        " use fmath_dd::two_sum; use rational::scale_by_pow2; use vectors::{ FloatTests, Point3, UnitVec3, Vec3, sqrt };"
        " type Real = MaybeNan<f64>; impl FittedPlane {} impl Spread {}",
    },
    rattle_only={
        ("lib", "NumberOrder"): "trait NumberOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as NumberOrder>"): "impl NumberOrder for f64 {"
        " fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
        ("lib", "Signs"): "trait Signs: Copy { fn signum(self) -> Self; }",
        ("lib", "<f64 as Signs>"): "impl Signs for f64 { fn signum(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).signum()) } }",
    },
    partial=(("lib", "sum_of"), ("lib", "first_well_away"), ("lib", "farthest")),
)
