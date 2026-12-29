# Written for solidcorex. Apache-2.0.
"""The unit of `proofs/geom` for `compare.py`."""
from units import Unit

GEOM = "crates/scx-algo/src/geom"
MATH = "scx_num::math"
VECTOR3 = "scx_num::vector3d"

LINES = (
    "line_closest_point",
    "line_point_distance",
    "line_point_distance_2d",
    "segment_point_angle_to_perp",
    "segment_point_distance",
    "segment_point_distance_2d",
)

UNIT = Unit(
    name="geom",
    generic=True,
    rust={
        "ball": f"{GEOM}/ball.rs",
        "footprint": f"{GEOM}/footprint.rs",
        "line": f"{GEOM}/line.rs",
        "plane": f"{GEOM}/plane.rs",
        "num_line": "crates/scx-num/src/line.rs",
        "polygon": f"{GEOM}/polygon.rs",
        "polyline": f"{GEOM}/polyline.rs",
        "segment_band": f"{GEOM}/segment_band.rs",
        "math": "crates/scx-num/src/math.rs",
    },
    rattle={
        "lib": "proofs/geom/src/lib.rt",
        "ball_rt": "proofs/geom/src/ball.rt",
        "footprint_rt": "proofs/geom/src/footprint.rt",
        "line_rt": "proofs/geom/src/line.rt",
        "plane_rt": "proofs/geom/src/plane.rt",
        "num_line_rt": "proofs/geom/src/num_line.rt",
        "polygon_rt": "proofs/geom/src/polygon.rt",
        "polyline_rt": "proofs/geom/src/polyline.rt",
        "segment_band_rt": "proofs/geom/src/segment_band.rt",
    },
    others={"rt_vectors": "proofs/vectors/src/lib.rt"},
    taken={(f, n): "rt_vectors" for f in ("line_rt", "plane_rt", "num_line_rt", "polygon_rt") for n in ("EFF_ZERO", "EFF_ZERO_SQ")}
    | {(f, n): "lib" for f in ("plane_rt", "num_line_rt", "polygon_rt", "segment_band_rt") for n in ("INFINITY", "NAN", "ONE", "TWO", "ZERO")}
    | {("polyline_rt", n): "lib" for n in ("INFINITY", "MINUS_ZERO", "ZERO")}
    | {("footprint_rt", n): "lib" for n in ("INFINITY", "MINUS_ZERO", "ZERO")}
    | {("ball_rt", n): "lib" for n in ("TWO", "ZERO")},
    functions={
        ("ball_rt", "exponent"): "ball",
        ("ball_rt", "scaled"): "ball",
        ("ball_rt", "Ball::enclosing"): "ball",
        ("ball_rt", "Ball::about"): "ball",
        ("ball_rt", "Ball::scaled"): "ball",
        ("ball_rt", "Ball::smallest"): "ball",
        ("ball_rt", "Ball::covers"): "ball",
        ("ball_rt", "Ball::reach"): "ball",
        ("ball_rt", "Ball::reach2"): "ball",
        ("ball_rt", "farthest2"): "ball",
        ("ball_rt", "length_up"): "ball",
        ("ball_rt", "larger"): "ball",
        ("ball_rt", "Ball::diameter"): "ball",
        ("ball_rt", "Ball::holds"): "ball",
        ("ball_rt", "through"): "ball",
        ("ball_rt", "with_center"): "ball",
        ("ball_rt", "circumcentre3"): "ball",
        ("ball_rt", "circumcentre4"): "ball",
        ("ball_rt", "smallest_holding"): "ball",
        ("ball_rt", "shuffle"): "ball",
        ("footprint_rt", "midpoint"): "footprint",
        ("footprint_rt", "run_crosses"): "footprint",
        ("footprint_rt", "loop_edges"): "footprint",
        ("footprint_rt", "in_region"): "footprint",
        ("footprint_rt", "in_loop"): "footprint",
        ("footprint_rt", "to_segment"): "footprint",
        ("line_rt", "line_line_closest_point"): "line",
        ("line_rt", "line_plane_intersect"): "line",
        ("line_rt", "line_plane_intersect_uv"): "line",
        ("plane_rt", "Plane::new"): "plane",
        ("plane_rt", "Plane::distance_to"): "plane",
        ("plane_rt", "intersect_three_planes"): "plane",
        ("plane_rt", "cramer"): "plane",
        ("plane_rt", "intersect_two_planes"): "plane",
        ("plane_rt", "point_project_to_plane"): "plane",
        ("plane_rt", "project_general"): "plane",
        ("num_line_rt", "param_along"): "num_line",
        ("num_line_rt", "param_along_general"): "num_line",
        ("num_line_rt", "length"): "num_line",
        ("num_line_rt", "line_closest_point"): "num_line",
        ("num_line_rt", "line_point_distance"): "num_line",
        ("num_line_rt", "line_param"): "num_line",
        ("num_line_rt", "segment_param"): "num_line",
        ("num_line_rt", "segment_point_distance"): "num_line",
        ("num_line_rt", "nearest_on_segment"): "num_line",
        ("num_line_rt", "nearest_on_segment_2d"): "num_line",
        ("num_line_rt", "line_point_distance_2d"): "num_line",
        ("num_line_rt", "segment_point_distance_2d"): "num_line",
        ("num_line_rt", "lift"): "num_line",
        ("polygon_rt", "polygon_area"): "polygon",
        ("polygon_rt", "triangle_area_squared"): "polygon",
        ("polygon_rt", "triangle_decomposition"): "polygon",
        ("polygon_rt", "apex_foot"): "polygon",
        ("polygon_rt", "parallelogram_cross_vectors"): "polygon",
        ("polyline_rt", "loop_turn"): "polyline",
        ("polyline_rt", "pieces"): "polyline",
        ("polyline_rt", "length"): "polyline",
        ("polyline_rt", "point_at"): "polyline",
        ("polyline_rt", "nearest_part"): "polyline",
        ("polyline_rt", "stop_between"): "polyline",
        ("polyline_rt", "simplify_indices"): "polyline",
        ("polyline_rt", "simplify"): "polyline",
        ("footprint_rt", "path_runs_inside"): "footprint",
        ("footprint_rt", "runs_inside"): "footprint",
        ("footprint_rt", "reaches"): "footprint",
        ("footprint_rt", "apart"): "footprint",
        ("footprint_rt", "push_cut"): "footprint",
        ("segment_band_rt", "contact"): "segment_band",
    },
    imports={
        "ball": {"Point3": VECTOR3, "Vec3": VECTOR3, "scale_by_pow2": "scx_num::rational", "sqrt": VECTOR3},
        "footprint": {"Point2": "scx_num::vector2d"},
        "line": {"EFF_ZERO": MATH, "EFF_ZERO_SQ": MATH, "Point3": MATH, "Vec3": VECTOR3}
        | {n: "scx_num::line" for n in LINES},
        "plane": {"EFF_ZERO": MATH, "EFF_ZERO_SQ": MATH, "Point3": MATH, "UnitVec3": VECTOR3, "Vec3": VECTOR3},
        "polygon": {
            "EFF_ZERO": MATH,
            "Point3": MATH,
            "is_zero": "scx_num::tol",
            "UnitVec3": VECTOR3,
            "Vec3": VECTOR3,
            "sqrt": VECTOR3,
        },
        "polyline": {"Point3": VECTOR3, "Vec3": VECTOR3, "segment_point_distance": "super::line"},
        "segment_band": {"Point2": "scx_num::vector2d", "Vec2": "scx_num::vector2d"},
        "num_line": {
            "EFF_ZERO_SQ": "crate::math",
            "Point2": "crate::vector2d",
            "Point3": "crate::vector3d",
            "Vec3": "crate::vector3d",
        },
    },
    # Rule 130: it is `xs.sort_by(f64::total_cmp)`. `Cylinder::line_hits` of `cylinder_circle` calls it.
    fixed={
        ("lib", "sort_floats"): "fn sort_floats(xs: &mut [Real]) { if xs.iter().any(|x| { x.is_nan() }) { xs.sort_by(FloatOrder::total_cmp); }"
        " else { xs.sort_by(NumberOrder::total_cmp); } }",
    },
    structs={("ball_rt", "Ball"): "ball", ("plane_rt", "Plane"): "plane", ("polyline_rt", "PathStop"): "polyline"},
    closures={("ball_rt", "scaled"): ("by = |x| -> Real",)},
    consts={
        ("ball_rt", "PLAIN"): "ball",
        ("ball_rt", "LEAST_SQUARED"): "ball",
        ("footprint_rt", "RUN_CLEARANCE_FLOOR"): "footprint",
    },
    types={("footprint_rt", "Region"): "footprint"},
    partial=(("footprint_rt", "path_runs_inside"), ("footprint_rt", "runs_inside"), ("polyline_rt", "simplify")),
    enums={("plane_rt", "PlanesIntersection"): "plane"},
    known={"num_line": {"HALF_PI": "crate::math"}},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::cmp::Ordering; use core::num::MaybeNan; mod ball; mod'
        " footprint; mod line; mod num_line; mod plane; mod polygon; mod polyline; mod segment_band; type Real"
        " = MaybeNan<f64>;",
        "ball_rt": "use core::num::MaybeNan; use core::num::casts::FloatCast; use std::vec::Vec;"
        " use rational::scale_by_pow2; use vectors::{ FloatTests, Point3, Vec3, sqrt }; use crate::{ TWO, ZERO };"
        " type Real = MaybeNan<f64>; impl Ball {}",
        "footprint_rt": "use core::marker::Unconditional; use core::num::MaybeNan; use std::vec::Vec;"
        " use vectors::{FloatTests, Point2}; use crate::num_line::nearest_on_segment_2d;"
        " use crate::{INFINITY, MINUS_ZERO, NumberOrder, ZERO}; type Real = MaybeNan<f64>;",
        "line_rt": "use core::num::MaybeNan; use vectors::{EFF_ZERO, EFF_ZERO_SQ, FloatTests, Point3, Vec3};"
        " use crate::num_line::{line_closest_point, line_point_distance, line_point_distance_2d,"
        " segment_point_distance, segment_point_distance_2d,}; type Real = MaybeNan<f64>;",
        "plane_rt": "use core::num::MaybeNan; use vectors::{EFF_ZERO, EFF_ZERO_SQ, FloatTests, Point3, UnitVec3, Vec3};"
        " use crate::{INFINITY, ONE}; type Real = MaybeNan<f64>; impl Plane {}",
        "num_line_rt": "use core::num::MaybeNan; use ranges::FloatTests; use vectors::{EFF_ZERO_SQ, Point2, Point3, Vec2, Vec3};"
        " use crate::{INFINITY, NAN, ZERO}; type Real = MaybeNan<f64>;",
        "polygon_rt": "use core::num::MaybeNan; use ranges::is_zero;"
        " use vectors::{EFF_ZERO, FloatTests, Point3, UnitVec3, Vec3, sqrt}; use crate::{ONE, TWO, ZERO};"
        " type Real = MaybeNan<f64>;",
        "polyline_rt": "use core::num::MaybeNan; use std::vec::Vec; use vectors::{FloatTests, Point3, Vec3};"
        " use crate::{FloatOrder, INFINITY, MINUS_ZERO, ZERO};"
        " use crate::num_line::segment_point_distance; type Real = MaybeNan<f64>;",
        "segment_band_rt": "use core::num::MaybeNan; use ranges::FloatTests; use vectors::{Point2, Vec2};"
        " use crate::{NumberOrder, ONE, ZERO}; type Real = MaybeNan<f64>;",
    },
    # `f64::total_cmp` for `Real`, which has none. Its contract leaves the place of a NaN open.
    # `NumberOrder` has the same text. Its contract is for two numbers.
    rattle_only={
        # `next_up` of `f64`, which `Real` does not have.
        ("ball_rt", "Steps"): "trait Steps: Copy { fn next_up(self) -> Self; }",
        ("ball_rt", "<f64 as Steps>"): "impl Steps for f64 { fn next_up(self) -> Self {"
        " MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) } }",
        ("lib", "FloatOrder"): "trait FloatOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatOrder>"): "impl FloatOrder for f64 {"
        " fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
        ("lib", "NumberOrder"): "trait NumberOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as NumberOrder>"): "impl NumberOrder for f64 {"
        " fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    complete=("ball", "footprint", "line", "plane", "num_line", "polygon", "polyline", "segment_band"),
    not_proved=(
        # False in rare cases: the rounding can give a wrong support.
        "That `Ball::enclosing` gives the smallest ball. The rounding can give a wrong support. Proved is: the radius is at"
        " most twice that of the smallest ball, with the rounding.",
    ),
)
