"""The unit of `proofs/arcs2d` for `compare.py`."""
from units import Unit

LIB = (
    "sub_2d", "length_2d", "left_2d", "ArcRefusal::kind", "ArcRefusal::name", "rounded_once_bound", "arc_finite",
    "exact_len2", "round_ratio", "step_up", "step_down", "tan_error",
)
FE = tuple(f"Fe::{n}" for n in ("of", "grown", "add", "sub", "mul", "div", "sqrt", "neg", "abs", "scale", "fits", "sign"))
DW = tuple(f"Dw::{n}" for n in ("diff", "sum", "of", "grown", "add", "neg", "sub", "mul", "to_fe"))
FILTERED = (
    "fe_sub_2d", "fe_add_2d", "fe_len2", "fitted_point", "dw_circle_centre", "dw_bisector", "tangent_arc_filtered",
    "bisector_filtered", "square_filtered", "circle_filtered",
)

CIRCLE = ("circle_checks", )
BISECTOR = ("bisector_centre_2d", "bisector_exact")
TANGENT = ("tangent_arc_centre_2d", "tangent_arc_exact")
THREE = ("three_point_circle_2d", "three_point_filtered")
THIRD = ("third_by_sweep_exact", "third_by_sweep_filtered")
LINES = ("LinesOnCircleRefusal::kind", "LinesOnCircleRefusal::name")
RADIUS = ()
RADIUS_FIT = ()
UNITS = ("unit_2d", "unit_between_2d", "left_normal_between_2d")

UNIT = Unit(
    name="arcs2d",
    generic=True,
    rust={"math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/arcs2d/src/lib.rt", "filter": "proofs/arcs2d/src/filter.rt", "filtered": "proofs/arcs2d/src/filtered.rt",
            "units": "proofs/arcs2d/src/units.rt", "square": "proofs/arcs2d/src/square.rt",
            "circle": "proofs/arcs2d/src/circle.rt",
            "bisector": "proofs/arcs2d/src/bisector.rt",
            "tangent": "proofs/arcs2d/src/tangent.rt",
            "three": "proofs/arcs2d/src/three.rt",
            "third": "proofs/arcs2d/src/third.rt",
            "lines": "proofs/arcs2d/src/lines.rt",
            "radius_fit": "proofs/arcs2d/src/radius_fit.rt",
            "radius": "proofs/arcs2d/src/radius.rt",
            "fmath": "proofs/arcs2d/src/fmath.rt"},
    functions={
        **{("lib", n): "math" for n in LIB},
        **{("filter", n): "math" for n in (*FE, *DW, "dw_takes")},
        **{("filtered", n): "math" for n in FILTERED},
        **{("units", n): "math" for n in UNITS},
        **{("circle", n): "math" for n in CIRCLE},
        **{
        },
        **{
        },
        **{
        },
        **{
            ("third", "third_by_sweep_filtered"): "math",
        },
        **{("lines", n): "math" for n in LINES},
        **{("radius", n): "math" for n in RADIUS},
        **{("radius_fit", n): "math" for n in RADIUS_FIT},
    },
    structs={
        **{("lib", n): "math" for n in ("ArcPoint2", "ArcCircle2", "ThreePointArc2")},
        **{("filter", n): "math" for n in ("Fe", "Dw")},
        ("filtered", "FeCircle"): "math",
        ("circle", "CircleParts"): "math",
    },
    enums={("lib", "ArcRefusal"): "math", ("lines", "LinesOnCircleRefusal"): "math"},
    imports={"math": {}},
    known={
        "math": {
            "Extent1d": "crate::extent1d",
            "Extent3d": "crate::extent3d",
            **{n: "crate::vector2d" for n in ("Point2", "Vec2")},
            **{n: "crate::vector3d" for n in ("Point3", "UnitVec3", "Vec3")},
        },
    },
    fixed={
        ("fmath", "atan2"): "fn atan2(y: Real, x: Real) -> Real { MaybeNan::new(f64::from_bits("
        "fmath_angle::atan2(f64::from_bits(y.to_bits()), f64::from_bits(x.to_bits())).to_bits())) }",
        ("fmath", "tan"): "fn tan(x: Real) -> Real { MaybeNan::new(f64::from_bits("
        "fmath_trig::tan(f64::from_bits(x.to_bits())).to_bits())) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::num::MaybeNan; use errors::ErrorKind;'
        " use expansion::Expansion as X; use expansion::{ Approx, Expansion }; use vectors::FloatTests; mod"
        " bisector; mod circle; mod tangent; mod third; mod three; mod filter; mod filtered; mod fmath; mod"
        " lines; mod radius; mod radius_fit; mod square; mod units; type Real = MaybeNan<f64>; impl ArcRefusal"
        " {}",
        "filter": "use core::num::MaybeNan; use fmath_dd::{ two_prod, two_sum }; use vectors::FloatTests; type Real ="
        " MaybeNan<f64>; impl Fe {} impl Dw {}",
        "filtered": "use core::num::MaybeNan; use crate::filter::{Dw, Fe, dw_takes};"
        " use crate::{ArcCircle2, ArcPoint2}; type Real = MaybeNan<f64>;",
        "square": "use core::num::MaybeNan; use expansion::Expansion as X; use vectors::FloatTests;"
        " use crate::filtered::{SQUARE_TOL, square_filtered}; use crate::{ArcRefusal, arc_finite, exact_len2, exact_sub_2d};"
        " type Real = MaybeNan<f64>;",
        "circle": "use core::cmp::Ordering; use core::num::MaybeNan; use exact_signs::orient2d; use expansion::Expansion;"
        " use expansion::Expansion as X; use vectors::Point2; use crate::filtered::circle_filtered;"
        " use crate::{ArcPoint2, ArcRefusal, arc_finite, exact_len2, exact_sub_2d, round_ratio, rounded_once_bound};"
        " type Real = MaybeNan<f64>;",
        "bisector": "use core::num::MaybeNan; use expansion::Expansion as X; use crate::filtered::bisector_filtered;"
        " use crate::{ArcPoint2, ArcRefusal, arc_finite, exact_len2, exact_sub_2d, round_ratio, rounded_once_bound};"
        " type Real = MaybeNan<f64>;",
        "tangent": "use core::num::MaybeNan; use expansion::Expansion as X; use vectors::FloatTests; use crate::filtered::tangent_arc_filtered;"
        " use crate::{ArcCircle2, ArcRefusal, arc_finite, exact_len2, exact_sub_2d, round_ratio, rounded_once_bound};"
        " type Real = MaybeNan<f64>;",
        "three": "use core::num::MaybeNan; use vectors::FloatTests; use crate::circle::{circle_centre, circle_checks, circle_parts};"
        " use crate::filter::{FE_GROW, FILTER_REL}; use crate::filtered::{circle_filtered, fe_len2, fe_sub_2d};"
        " use crate::{ArcCircle2, ArcRefusal, ThreePointArc2, exact_len2, exact_sub_2d, rounded_once_bound};"
        " type Real = MaybeNan<f64>;",
        "third": "use core::num::MaybeNan; use expansion::Expansion as X; use vectors::FloatTests; use crate::filter::Fe;"
        " use crate::filtered::{fe_add_2d, fe_sub_2d, fitted_point}; use crate::units::unit_between_2d;"
        " use crate::{ArcPoint2, ArcRefusal, arc_finite, exact_len2, exact_sub_2d, rounded_once_bound, tan_error};"
        " type Real = MaybeNan<f64>;",
        "lines": "use errors::ErrorKind; use crate::ArcRefusal; impl LinesOnCircleRefusal {}",
        "radius_fit": "use core::cmp::Ordering; use core::num::MaybeNan; use vectors::FloatTests; use crate::filter::{FE_GROW, FE_SLOP, Fe};"
        " use crate::filtered::{fe_add_2d, fe_len2, fe_sub_2d, fitted_point}; use crate::{ArcPoint2, ArcRefusal}; type Real = MaybeNan<f64>;",
        "radius": "use core::cmp::Ordering; use core::num::MaybeNan; use expansion::Expansion as X; use expansion::{Approx, Expansion};"
        " use vectors::FloatTests;"
        " use crate::{ArcPoint2, ArcRefusal, exact_len2, exact_sub_2d, length_2d, rounded_once_bound, sub_2d}; type Real = MaybeNan<f64>;",
        "fmath": "use crate::Real; use core::num::MaybeNan;",
        "units": "use core::num::MaybeNan; use vectors::FloatTests;"
        " use crate::{ArcRefusal, arc_finite, left_2d, length_2d, sub_2d}; type Real = MaybeNan<f64>;",
    },
    closures={
        ("filtered", "dw_circle_centre"): ("coord = |ti: Real, ni: Dw| -> Fe",),
        ("filtered", "dw_bisector"): ("coord = |mi: Dw, ti: Dw| -> Fe",),
    },
    different={
        ("lib", "exact_sub_2d"): ("math", "the Rust body has the import `use crate::expansion::Expansion as X`, which no rule covers"),
        ("square", "square_exact"): ("math", "the Rust body has the import `use crate::expansion::Expansion as X`, which no rule covers"),
        ("square", "is_square_to_radius_2d"): ("math", "it is the same, and it calls `square_exact`"),
        ("three", "three_point_exact"): ("math", "it is the same, and it calls `exact_sub_2d`"),
        ("third", "shorter_piece_middle_2d"): ("math", "it is the same, and it calls `exact_sub_2d`"),
        ("circle", "circle_parts"): ("math", "the Rust text has the path `core::cmp::Ordering::Equal`, and the Rattle text has `Ordering::Equal`"),
        ("circle", "circle_centre"): ("math", "the Rust body has the import `use crate::expansion::Expansion as X`, which no rule covers"),
        ("bisector", "bisector_centre_2d"): ("math", "the closure `|found| Ok(found)` stands for `Ok` as a function"),
        ("bisector", "bisector_exact"): ("math", "the Rust body has the import `use crate::expansion::Expansion as X`, which no rule covers"),
        ("tangent", "tangent_arc_centre_2d"): ("math", "the closure `|found| Ok(found)` stands for `Ok` as a function"),
        ("tangent", "tangent_arc_exact"): ("math", "the Rust body has the import `use crate::expansion::Expansion as X`, which no rule covers"),
        ("three", "three_point_circle_2d"): ("math", "the closure `|found| Ok(found)` stands for `Ok` as a function"),
        ("three", "three_point_filtered"): ("math", "the constant `FE_GROW` is in another file of the crate, and no rule finds it there"),
        ("third", "third_by_sweep_exact"): ("math", "the Rust body has the import `use crate::expansion::Expansion as X`, which no rule covers"),
        ("radius", "third_by_radius_exact"): ("math", "the Rust body has the import `use crate::expansion::Expansion as X`, which no rule covers"),
        ("radius_fit", "third_by_radius_filtered"): ("math", "functions of the crate stand for the closures, and four calls stand for the list of the candidates"),
        ("circle", "circumcentre_2d"): ("math", "it is the same, and it calls `circle_centre`"),
    },
    helpers={
        ("square", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
        ("tangent", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
        ("three", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
        ("three", "const ONE"): "a name for `1.0`: only a function of `different` uses it",
        ("three", "const TWO"): "a name for `2.0`: only a function of `different` uses it",
        ("three", "const FOUR"): "a name for `4.0`: only a function of `different` uses it",
        ("three", "const EPSILON"): "a name for `MaybeNan :: new ( f64 :: EPSILON )`: only a function of `different` uses it",
        ("radius_fit", "const ONE"): "`third_by_radius_filtered` uses it",
        ("radius_fit", "const FOUR"): "`third_by_radius_filtered` uses it",
        ("radius_fit", "const HALF"): "`third_by_radius_filtered` uses it",
        ("radius_fit", "const QUARTER"): "`third_by_radius_filtered` uses it",
        ("radius_fit", "const EPSILON"): "`third_by_radius_filtered` uses it",
        ("radius_fit", "const LARGE"): "`third_by_radius_filtered` uses it",
        ("radius_fit", "struct FeCandidate"): "`third_by_radius_filtered` uses it in place of a tuple",
        ("radius_fit", "fn radius_candidate"): "`third_by_radius_filtered` uses it in place of a closure or a loop",
        ("radius_fit", "fn candidate_finite"): "`third_by_radius_filtered` uses it in place of a closure or a loop",
        ("radius_fit", "fn beyond"): "`third_by_radius_filtered` uses it in place of a closure or a loop",
        ("radius_fit", "fn nearest_candidate"): "`third_by_radius_filtered` uses it in place of a closure or a loop",
        ("radius", "const ONE"): "`third_by_radius_exact` uses it",
        ("radius", "const TWO"): "`third_by_radius_exact` uses it",
        ("radius", "const EPSILON"): "`third_by_radius_exact` uses it",
        ("radius", "fn radius_coordinate"): "`third_by_radius_exact` uses it in place of a closure or a loop",
        ("radius", "fn radius_try"): "`third_by_radius_exact` uses it in place of a closure or a loop",
        ("radius", "fn nearer"): "`third_by_radius_exact` uses it in place of a closure or a loop",
    },
    consts={
        ("three", "SWEEP_BOUND"): "math",
        ("radius", "ROUNDED_ONCE"): "math",
    },
)
