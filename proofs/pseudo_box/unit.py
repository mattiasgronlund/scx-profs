# Written for solidcorex. Apache-2.0.
"""The unit of `proofs/pseudo_box` for `compare.py`."""
from units import Unit

MATH = "scx_num::math"
TOL = "scx_num::tol"
VECTOR3 = "scx_num::vector3d"

UNIT = Unit(
    name="pseudo_box",
    generic=True,
    rust={"pseudo_box": "crates/scx-algo/src/pseudo_box.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/pseudo_box/src/lib.rt"},
    others={"rt_ranges": "proofs/ranges/src/lib.rt"},
    taken={("lib", n): "rt_ranges" for n in ("BIG_DOUBLE", "EFF_ZERO", "EFF_ZERO_SQ")},
    functions={
        ("lib", "BoxBasis::new"): "pseudo_box",
        ("lib", "BoxBasis::vectors"): "pseudo_box",
        ("lib", "BoxBasis::is_orthogonal"): "pseudo_box",
        ("lib", "BoxBasis::coordinates"): "pseudo_box",
        ("lib", "Projection::point"): "pseudo_box",
        ("lib", "Projection::unit_vector"): "pseudo_box",
        ("lib", "Sizer::new"): "pseudo_box",
        ("lib", "Sizer::add"): "pseudo_box",
        ("lib", "Sizer::finish"): "pseudo_box",
        ("lib", "<PseudoBox as ScaledZero>::scaled_zero"): "pseudo_box",
        ("lib", "det3"): "pseudo_box",
        ("lib", "max3"): "pseudo_box",
        ("lib", "min3"): "pseudo_box",
        ("lib", "PseudoBox::new"): "pseudo_box",
        ("lib", "PseudoBox::from_extent3d"): "pseudo_box",
        ("lib", "PseudoBox::bounding"): "pseudo_box",
        ("lib", "PseudoBox::with_interval"): "pseudo_box",
        ("lib", "PseudoBox::expanded"): "pseudo_box",
        ("lib", "PseudoBox::union"): "pseudo_box",
        ("lib", "PseudoBox::basis"): "pseudo_box",
        ("lib", "PseudoBox::intervals"): "pseudo_box",
        ("lib", "PseudoBox::contains_point"): "pseudo_box",
        ("lib", "PseudoBox::evaluate"): "pseudo_box",
        ("lib", "PseudoBox::classify_point"): "pseudo_box",
        ("lib", "PseudoBox::distance_to_point"): "pseudo_box",
        ("lib", "PseudoBox::distance_unscaled"): "pseudo_box",
        ("lib", "PseudoBox::intersect_line"): "pseudo_box",
        ("lib", "PseudoBox::max_dimension"): "pseudo_box",
        ("lib", "PseudoBox::xy_area"): "pseudo_box",
        ("lib", "PseudoBox::volume"): "pseudo_box",
        ("lib", "PseudoBox::relative_zero"): "pseudo_box",
        ("lib", "PseudoBox::lengths"): "pseudo_box",
        ("lib", "PseudoBox::point_sized"): "pseudo_box",
        ("lib", "PseudoBox::linear"): "pseudo_box",
        ("lib", "PseudoBox::planar"): "pseudo_box",
        ("lib", "PseudoBox::span_along"): "pseudo_box",
        ("lib", "PseudoBox::reach"): "pseudo_box",
        ("lib", "PseudoBox::face_normal_separates"): "pseudo_box",
        ("lib", "PseudoBox::are_disjoint"): "pseudo_box",
        ("lib", "PseudoBox::are_project_disjoint"): "pseudo_box",
        ("lib", "PseudoBox::is_contained_by"): "pseudo_box",
        ("lib", "PseudoBox::planes"): "pseudo_box",
        ("lib", "PseudoBox::signed_axes"): "pseudo_box",
        ("lib", "PseudoBox::axis_map"): "pseudo_box",
        ("lib", "PseudoBox::alignment_with"): "pseudo_box",
        ("lib", "PseudoBox::corners"): "pseudo_box",
        ("lib", "PseudoBox::edges"): "pseudo_box",
        ("lib", "PseudoBox::project_to_plane"): "pseudo_box",
        ("lib", "PseudoBox::circumscribing_extent"): "pseudo_box",
        ("lib", "axis_index"): "pseudo_box",
        ("lib", "add_rotated_edge_extrema"): "pseudo_box",
    },
    imports={
        "pseudo_box": {
            **{n: "scx_num::error" for n in ("Invalid", "NumError", "Result")},
            **{n: "scx_num::extent1d" for n in ("Extent1d", "ExtentPointType", "Hull1d")},
            **{n: "scx_num::extent3d" for n in ("Extent3d", "LineHit")},
            **{n: MATH for n in ("BIG_DOUBLE", "EFF_ZERO", "EFF_ZERO_SQ", "Point3")},
            **{n: TOL for n in ("ScaledZero", "are_same", "is_zero", "is_zero_to_tol")},
            **{n: VECTOR3 for n in ("Axis", "UnitVec3", "Vec3")},
            "Plane": "crate::geom::plane",
            "solve_quadratic": "crate::polynomial",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use errors::{Invalid, NumError, Result};'
        " use extents::{Extent3d, LineHit}; use geom::plane::Plane; use polynomial::solve_quadratic;"
        " use ranges::{ BIG_DOUBLE, EFF_ZERO, EFF_ZERO_SQ, Extent1d, ExtentPointType, FloatTests, Hull1d, ScaledZero,"
        " are_same, is_zero, is_zero_to_tol, }; use vectors::{Axis, Point3, UnitVec3, Vec3, sqrt};"
        " ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>; impl BoxBasis {} impl Projection {} impl Sizer {} impl PseudoBox {}",
    },
    structs={("lib", n): "pseudo_box" for n in ("BoxBasis", "SignedAxis", "PointSized", "Linear", "Planar", "PseudoBox", "Sizer")},
    enums={("lib", "Projection"): "pseudo_box"},
    consts={("lib", "BoxBasis::AXES"): "pseudo_box", ("lib", "EDGE_CORNERS"): "pseudo_box"},
    impls={("lib", "<PseudoBox as ScaledZero>"): ("pseudo_box", ())},
    partial=(("lib", "PseudoBox::bounding"),),
    # `Axis` of the crate `vectors` has no total `eq`.
    underived={("lib", "SignedAxis"): ("PartialEq", "Eq", "Hash")},
    closures={
        ("lib", "BoxBasis::new"): ("unit = |b: Vec3| -> Vec3",),
        ("lib", "PseudoBox::intersect_line"): ("slab = |n: Vec3| -> (Real, Real)",),
        ("lib", "PseudoBox::lengths"): ("map(|i| -> Real",),
        ("lib", "PseudoBox::planar"): ("flat = |d: Real| -> bool",),
        ("lib", "PseudoBox::span_along"): ("ends = |b: Vec3, i: &Extent1d| -> (Real, Real)",),
        ("lib", "PseudoBox::planes"): ("pair = |normal: Vec3, a: Vec3, b: Vec3, far: Vec3| -> (Plane, Plane)",),
        ("lib", "PseudoBox::project_to_plane"): ("unit = |v: Vec3| -> Vec3",),
    },
    complete=("pseudo_box",),
    not_proved=(
        "`are_project_disjoint` can give `true` for two boxes with a common point, because no part of its limit is for the rounding error"
        " of the projection. The clause `shadows` gives the condition that excludes this, but there is no proof of when it is true.",
        "The clauses `apart_unit` and `ideal` of `are_disjoint` need basis vectors with a length near 1. `BoxBasis::new` does not give"
        " them for a vector with a length near 1e-162, because the square of the length is not exact there.",
    ),
)
