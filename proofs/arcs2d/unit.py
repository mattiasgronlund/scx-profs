"""The unit of `proofs/arcs2d` for `compare.py`."""
from units import Unit

LIB = (
    "sub_2d", "length_2d", "left_2d", "ArcRefusal::kind", "ArcRefusal::name", "rounded_once_bound", "arc_finite", "exact_sub_2d",
    "exact_len2", "round_ratio", "step_up", "step_down", "tan_error",
)
FE = tuple(f"Fe::{n}" for n in ("of", "grown", "add", "sub", "mul", "div", "sqrt", "neg", "abs", "scale", "fits", "sign"))
DW = tuple(f"Dw::{n}" for n in ("diff", "sum", "of", "grown", "add", "neg", "sub", "mul", "to_fe"))
FILTERED = (
    "fe_sub_2d", "fe_add_2d", "fe_len2", "fitted_point", "dw_circle_centre", "dw_bisector", "tangent_arc_filtered",
    "bisector_filtered", "square_filtered", "circle_filtered",
)

UNIT = Unit(
    name="arcs2d",
    generic=True,
    rust={"math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/arcs2d/src/lib.rt", "filter": "proofs/arcs2d/src/filter.rt", "filtered": "proofs/arcs2d/src/filtered.rt"},
    functions={
        **{("lib", n): "math" for n in LIB},
        **{("filter", n): "math" for n in (*FE, *DW, "dw_takes")},
        **{("filtered", n): "math" for n in FILTERED},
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
        " use expansion::Expansion; use expansion::Expansion as X; use vectors::FloatTests; pub mod filter; mod filtered;"
        " type Real = MaybeNan<f64>;",
        "filter": "use core::num::MaybeNan; use fmath_dd::{two_prod, two_sum}; use vectors::FloatTests;"
        " type Real = MaybeNan<f64>;",
        "filtered": "use core::num::MaybeNan; use crate::filter::{Dw, Fe, dw_takes};"
        " use crate::{ArcCircle2, ArcPoint2}; type Real = MaybeNan<f64>;",
    },
    left_out={"math": ("<Affine as Default>", "<Affine as core::ops::Mul>", "struct Affine", "struct Dw", "struct Fe")},
    closures={
        ("filtered", "dw_circle_centre"): ("coord = |ti: Real, ni: Dw| -> Fe",),
        ("filtered", "dw_bisector"): ("coord = |mi: Dw, ti: Dw| -> Fe",),
    },
)
