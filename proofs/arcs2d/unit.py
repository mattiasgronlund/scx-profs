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
            "third_point": "proofs/arcs2d/src/third_point.rt",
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
        ("lib", "exact_sub_2d"): "math",
        ("third", "shorter_piece_middle_2d"): "math",
        ("circle", "circle_centre"): "math",
        ("bisector", "bisector_exact"): "math",
        ("tangent", "tangent_arc_exact"): "math",
        ("third", "third_by_sweep_exact"): "math",
        ("square", "square_exact"): "math",
        ("square", "is_square_to_radius_2d"): "math",
        ("circle", "circle_parts"): "math",
        ("three", "three_point_exact"): "math",
        ("circle", "circumcentre_2d"): "math",
        ("bisector", "bisector_centre_2d"): "math",
        ("tangent", "tangent_arc_centre_2d"): "math",
        ("three", "three_point_filtered"): "math",
        ("three", "three_point_circle_2d"): "math",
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
        " bisector; mod circle; mod tangent; mod third; mod third_point; mod three; mod filter; mod filtered; mod fmath; mod"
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
        "lines": "use core::num::MaybeNan; use errors::ErrorKind; use vectors::FloatTests; use crate::three::three_point_circle_2d;"
        " use crate::{ArcCircle2, ArcRefusal, length_2d, sub_2d}; type Real = MaybeNan<f64>; impl LinesOnCircleRefusal {}",
        "third_point": "use core::cmp::Ordering; use core::num::MaybeNan; use exact_signs::orient2d; use vectors::{FloatTests, Point2};"
        " use crate::radius::third_by_radius_exact; use crate::radius_fit::third_by_radius_filtered;"
        " use crate::third::{third_by_sweep_exact, third_by_sweep_filtered}; use crate::{ArcPoint2, ArcRefusal, arc_finite};"
        " type Real = MaybeNan<f64>;",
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
        ("third_point", "arc_third_point_2d"): ("math", "the closure `|found| Ok(found)` stands for `Ok` as a function, and `orient2d` comes from the crate `exact_signs`"),
        ("lines", "lines_on_circle_2d"): ("math", "nested `all` stands for `all` over `flatten`, the first line gives `a`, functions stand for the closures `distance` and `furthest`"),
        ("radius", "third_by_radius_exact"): ("math", "the functions `radius_coordinate`, `radius_try` and `nearer` of the crate stand for a closure, a loop and `min_by`"),
        ("radius_fit", "third_by_radius_filtered"): ("math", "functions of the crate stand for the closures, and four calls stand for the list of the candidates"),
    },
    helpers={
        ("third_point", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
        ("third_point", "const QUARTER"): "a name for `0.25`: only a function of `different` uses it",
        ("third_point", "const ONE"): "a name for `1.0`: only a function of `different` uses it",
        ("third_point", "const TAU"): "a name for `core::f64::consts::TAU`: only a function of `different` uses it",
        ("lines", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
        ("lines", "const ONE"): "a name for `1.0`: only a function of `different` uses it",
        ("lines", "fn distance_2d"): "the closure `distance` of `lines_on_circle_2d`",
        ("lines", "fn further"): "the closure of `fold` in `lines_on_circle_2d`",
        ("lines", "fn furthest_from"): "the closure `furthest` for the first selection",
        ("lines", "fn furthest_from_both"): "the closure `furthest` for the second selection",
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
        ("radius", "fn radius_coordinate"): "`third_by_radius_exact` uses it in place of a closure or a loop",
        ("radius", "fn radius_try"): "`third_by_radius_exact` uses it in place of a closure or a loop",
        ("radius", "fn nearer"): "`third_by_radius_exact` uses it in place of a closure or a loop",
    },
    consts={
        ("three", "SWEEP_BOUND"): "math",
        ("radius", "ROUNDED_ONCE"): "math",
    },
    not_proved=(
        "`arc_third_point_2d`: no law connects the tangent that it uses to the exact tangent of a quarter of the sweep. `Tan` in `specs/SweepLaws.antt` asks that"
        " the exact tangent is within `tan_error` of the computed one, and no law shows this for the result of `fmath_trig::tan`",
        "`circle_filtered` and `bisector_filtered`: the bounds are proved if each coordinate is zero or at least 2^-917 in size (`circle_input`, `bisector_input`;"
        " for the bisector only the two ends). Smaller coordinates that are not zero are open in the second tries",
        "`third_by_radius_exact`: that it selects the nearest middle, and the first one on a tie, is false. `specs/RadiusNearest.antt` has the true part:"
        " no other try with a finite computed distance is nearer by more than `extra`. The law says nothing on a try with no point or with an infinite distance",
        "`third_by_radius_exact`: that the bound covers the error is false for an answer below 2^-1023 near the middle of the chord (`Spared` and `Large` in `specs/RadiusLaws.antt`)."
        " With no condition, the error is at most the bound plus 2^-1073",
        "`third_by_radius_exact`: no law gives a range of the input for which each of the four tries has a point",
    ),
)
