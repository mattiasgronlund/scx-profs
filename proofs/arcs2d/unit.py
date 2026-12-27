"""The unit of `proofs/arcs2d` for `compare.py`."""
from units import Unit

LIB = (
    "sub_2d", "length_2d", "left_2d", "ArcRefusal::kind", "ArcRefusal::name", "rounded_once_bound", "arc_finite",
    "exact_len2", "step_up", "step_down", "tan_error",
)
FE = tuple(f"Fe::{n}" for n in ("of", "grown", "add", "sub", "mul", "div", "sqrt", "neg", "abs", "scale", "fits", "sign"))
DW = tuple(f"Dw::{n}" for n in ("diff", "sum", "of", "grown", "add", "neg", "sub", "mul", "to_fe"))
FILTERED = (
    "fe_sub_2d", "fe_add_2d", "fe_len2", "fitted_point", "dw_circle_centre", "dw_bisector", "tangent_arc_filtered",
    "bisector_filtered", "square_filtered", "circle_filtered",
)

SQUARE = ("square_exact", "is_square_to_radius_2d")
UNITS = ("unit_2d", "unit_between_2d", "left_normal_between_2d")

UNIT = Unit(
    name="arcs2d",
    generic=True,
    rust={"math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/arcs2d/src/lib.rt", "filter": "proofs/arcs2d/src/filter.rt", "filtered": "proofs/arcs2d/src/filtered.rt",
            "units": "proofs/arcs2d/src/units.rt", "square": "proofs/arcs2d/src/square.rt"},
    functions={
        **{("lib", n): "math" for n in LIB},
        **{("filter", n): "math" for n in (*FE, *DW, "dw_takes")},
        **{("filtered", n): "math" for n in FILTERED},
        **{("units", n): "math" for n in UNITS},
        **{
        },
    },
    structs={
        **{("lib", n): "math" for n in ("ArcPoint2", "ArcCircle2", "ThreePointArc2")},
        **{("filter", n): "math" for n in ("Fe", "Dw")},
        ("filtered", "FeCircle"): "math",
    },
    enums={("lib", "ArcRefusal"): "math"},
    imports={"math": {}},
    known={
        "math": {
            "Extent1d": "crate::extent1d",
            "Extent3d": "crate::extent3d",
            **{n: "crate::vector2d" for n in ("Point2", "Vec2")},
            **{n: "crate::vector3d" for n in ("Point3", "UnitVec3", "Vec3")},
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::num::MaybeNan; use errors::ErrorKind;'
        " use expansion::Expansion; use expansion::Expansion as X; use vectors::FloatTests; mod filter; mod"
        " filtered; mod square; mod units; type Real = MaybeNan<f64>; impl ArcRefusal {}",
        "filter": "use core::num::MaybeNan; use fmath_dd::{ two_prod, two_sum }; use vectors::FloatTests; type Real ="
        " MaybeNan<f64>; impl Fe {} impl Dw {}",
        "filtered": "use core::num::MaybeNan; use crate::filter::{Dw, Fe, dw_takes};"
        " use crate::{ArcCircle2, ArcPoint2}; type Real = MaybeNan<f64>;",
        "square": "use core::num::MaybeNan; use expansion::Expansion as X; use vectors::FloatTests;"
        " use crate::filtered::{SQUARE_TOL, square_filtered}; use crate::{ArcRefusal, arc_finite, exact_len2, exact_sub_2d};"
        " type Real = MaybeNan<f64>;",
        "units": "use core::num::MaybeNan; use vectors::FloatTests;"
        " use crate::{ArcRefusal, arc_finite, left_2d, length_2d, sub_2d}; type Real = MaybeNan<f64>;",
    },
    closures={
        ("filtered", "dw_circle_centre"): ("coord = |ti: Real, ni: Dw| -> Fe",),
        ("filtered", "dw_bisector"): ("coord = |mi: Dw, ti: Dw| -> Fe",),
    },
    different={
        ("lib", "round_ratio"): ("math", "it takes the `Expansion` of the divisor and calls `Expansion::quotient`, because `Approx` is private to `expansion` here"),
        ("lib", "exact_sub_2d"): ("math", "the Rust body has the import `use crate::expansion::Expansion as X`, which no rule covers"),
        ("square", "square_exact"): ("math", "the Rust body has the import `use crate::expansion::Expansion as X`, which no rule covers"),
        ("square", "is_square_to_radius_2d"): ("math", "it is the same, and it calls `square_exact`"),
    },
    signatures=(
        ("lib", "round_ratio"),
    ),
    helpers={
        ("square", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
    },
)
