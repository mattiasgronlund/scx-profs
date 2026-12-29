# Written for solidcorex. Apache-2.0.
"""The unit of `proofs/point_set` for `compare.py`."""
from units import Unit

VECTOR3 = "scx_num::vector3d"
FIT = "crate::geom::fit"
BOX = "crate::pseudo_box"

SET = (
    "with_normal", "with_frame", "points", "tol_3d", "set_type", "centroid", "frame", "normal", "deviations", "bbox",
    "pbox",
)
LOOP = ("new", "set", "area", "quadrant", "containment")

UNIT = Unit(
    name="point_set",
    generic=True,
    rust={"point_set": "crates/scx-algo/src/point_set.rs"},
    rattle={"lib": "proofs/point_set/src/lib.rt"},
    functions={
        **{("lib", n): "point_set" for n in ("frame_of", "box_of", "convex_hull", "past", "past_on_an_axis")},
        **{("lib", f"PointSet::{n}"): "point_set" for n in SET},
        **{("lib", f"PointLoop::{n}"): "point_set" for n in LOOP},
    }
    | {("lib", n): "point_set" for n in ("PointSet::new",)}
    | {("lib", n): "point_set" for n in ("climb", "least_area_direction", "rectangle_area", "PointSet::tighten", "PointSet::tight_pbox", "PointSet::tight_pbox_about",)},
    closures={
        ("lib", "least_area_direction"): ("at = |i: usize| -> [Real; 2]", "dot = |a: [Real; 2], d: [Real; 2]| -> Real", "edge = |i: usize| -> [Real; 2]"),
        ("lib", "rectangle_area"): ("dot = |a: [Real; 2], d: [Real; 2]| -> Real",),
    },
    different={
    },
    imports={
        "point_set": {
            "Ordering": "core::cmp",
            "Result": "scx_num::error",
            "Extent3d": "scx_num::extent3d",
            "orient2d": "scx_num::predicates",
            "Point2": "scx_num::vector2d",
            "Point3": VECTOR3,
            "UnitVec3": VECTOR3,
            "Vec3": VECTOR3,
            **{n: FIT for n in ("PointSetType", "best_fit_plane", "best_fit_point")},
            "segment_point_distance": "crate::geom::line",
            "polygon_area": "crate::geom::polygon",
            **{n: BOX for n in ("BoxBasis", "PseudoBox")},
        },
    },
    lifted={("point_set", "least_area_direction", "climb"): "fn climb(m: usize, mut k: usize, key: impl Fn(usize) -> f64) -> usize"},
    # Rule 231: it is `xs.sort_by(|a, b| a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1])))`.
    fixed={
        ("lib", "sort_pairs"): "fn sort_pairs(xs: &mut [[Real; 2]]) { if xs.iter().any(|p| { p[0].is_nan() || p[1].is_nan() })"
        " { xs.sort_by(|a, b| { FloatOrder::total_cmp(&a[0], &b[0]).then(FloatOrder::total_cmp(&a[1], &b[1])) }); }"
        " else { xs.sort_by(|a, b| { NumberOrder::total_cmp(&a[0], &b[0]).then(NumberOrder::total_cmp(&a[1], &b[1])) }); } }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::cmp::Ordering; use core::num::MaybeNan;'
        " use arcs2d::units::unit_2d; use errors::Result; use exact_signs::orient2d; use extents::Extent3d; use fit::{PointSetType, best_fit_plane, best_fit_point};"
        " use geom::num_line::segment_point_distance; use geom::polygon::polygon_area; use pseudo_box::{BoxBasis, PseudoBox};"
        " use vectors::{FloatTests, Point2, Point3, UnitVec3, Vec3}; type Real = MaybeNan<f64>; impl PointSet {} impl PointLoop {}",
    },
    structs={("lib", n): "point_set" for n in ("Deviations", "PointSet", "PointLoop")},
    enums={("lib", "PointContainment"): "point_set"},
    # `f64::total_cmp` for `Real`, which has none. Its contract leaves the place of a NaN open. `NumberOrder` has the same text. Its
    # contract is for two numbers.
    rattle_only={
        ("lib", "FloatOrder"): "trait FloatOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatOrder>"): "impl FloatOrder for f64 {"
        " fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
        ("lib", "NumberOrder"): "trait NumberOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as NumberOrder>"): "impl NumberOrder for f64 {"
        " fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    underived={
        ("lib", "PointContainment"): ("Eq", "Hash"),
    },
    complete=("point_set",),
    not_proved=(
        "that each point is in the polygon of `convex_hull`, and that the exact turn at the first and at the last point of the order is to"
        " the left. For finite points the vertices are exactly those that the two passes with the exact turn leave",
        "the order of the passes of `convex_hull` if a coordinate is a NaN: the bits of a NaN are open, and thus its place in `total_cmp`."
        " No public function gives it such a point: `tighten` takes only the points with two finite coordinates",
        "that `least_area_direction` gives the least rectangle of all directions, or of the exact areas",
        "that the least area in `least_area_direction` is a number: for coordinates near 1e308 the area of an edge can be a NaN, and"
        " then no other area is less",
        "that the sum in `containment` is the exact winding number: this is false for a diagonal step with a rounded cross product",
    ),
)
