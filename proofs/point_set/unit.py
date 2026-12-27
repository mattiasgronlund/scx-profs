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
        **{("lib", n): "point_set" for n in ("frame_of", "box_of", "convex_hull")},
        **{("lib", f"PointSet::{n}"): "point_set" for n in SET},
        **{("lib", f"PointLoop::{n}"): "point_set" for n in LOOP},
    }
    | {("lib", n): "point_set" for n in ("PointSet::new",)}
    | {("lib", n): "point_set" for n in ("least_area_direction", "PointSet::tighten", "PointSet::tight_pbox", "PointSet::tight_pbox_about",)},
    closures={
        ("lib", "least_area_direction"): ("at = |i: usize| -> [Real; 2]", "dot = |a: [Real; 2], d: [Real; 2]| -> Real", "edge = |i: usize| -> [Real; 2]"),
    },
    different={
    },
    imports={
        "point_set": {
            "Result": "scx_num::error",
            "Extent3d": "scx_num::extent3d",
            "Point3": VECTOR3,
            "UnitVec3": VECTOR3,
            **{n: FIT for n in ("PointSetType", "best_fit_plane", "best_fit_point")},
            "segment_point_distance": "crate::geom::line",
            "polygon_area": "crate::geom::polygon",
            **{n: BOX for n in ("BoxBasis", "PseudoBox")},
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::cmp::Ordering; use core::num::MaybeNan;'
        " use errors::Result; use extents::Extent3d; use fit::{PointSetType, best_fit_plane, best_fit_point};"
        " use geom::num_line::segment_point_distance; use geom::polygon::polygon_area; use pseudo_box::{BoxBasis, PseudoBox};"
        " use vectors::{FloatTests, Point3, UnitVec3}; type Real = MaybeNan<f64>; impl PointSet {} impl PointLoop {}",
    },
    structs={("lib", n): "point_set" for n in ("Deviations", "PointSet", "PointLoop")},
    enums={("lib", "PointContainment"): "point_set"},
    # `f64::total_cmp` for `Real`, which has none. Its contract leaves the place of a NaN open.
    rattle_only={
        ("lib", "FloatOrder"): "trait FloatOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatOrder>"): "impl FloatOrder for f64 {"
        " fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    underived={
        ("lib", "PointContainment"): ("Eq", "Hash"),
    },
    complete=("point_set",),
    not_proved=(
        "that the vertices of `convex_hull` are the exact convex hull, or are not more than the points: the two are false for"
        " the rounded turn test",
        "that `convex_hull` makes its two passes over the points in the order of `total_cmp`: the contract accepts the passes over the points in"
        " another order, and then the vertices can miss a corner. The same is true for the hull in the contracts of `tighten`, `tight_pbox` and"
        " `tight_pbox_about`",
        "that `least_area_direction` gives the least rectangle of all directions, or of the exact areas",
        "that the sum in `containment` is the exact winding number: this is false for a diagonal step with a rounded cross product",
    ),
)
