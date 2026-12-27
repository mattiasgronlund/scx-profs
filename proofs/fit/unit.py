"""The text comparison of `crates/scx-algo/src/geom/fit.rs`."""

from units import Unit

UNIT = Unit(
    name="fit",
    generic=True,
    rust={"fit": "crates/scx-algo/src/geom/fit.rs"},
    rattle={"lib": "proofs/fit/src/lib.rt"},
    functions={
        ("lib", n): "fit"
        for n in ("best_fit_point", "scatter", "unit_or_z", "line_fit", "best_fit_line", "best_fit_plane")
    },
    enums={("lib", "PointSetType"): "fit"},
    structs={("lib", n): "fit" for n in ("PointFit", "LineFit", "PlaneFit")},
    imports={
        "fit": {
            "Result": "scx_num::error",
            "Point3": "scx_num::math",
            "Matrix": "scx_num::matrix",
            "UnitVec3": "scx_num::vector3d",
            "Vec3": "scx_num::vector3d",
            "sqrt": "scx_num::vector3d",
            "line_point_distance": "crate::geom::line",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use errors::Result; use geom::line::line_point_distance; use matrix::Matrix;"
        " use vectors::{Point3, UnitVec3, Vec3, sqrt}; type Real = MaybeNan<f64>;",
    },
    underived={
        ("lib", "PointSetType"): ("Eq", "Hash"),
        **{("lib", n): ("PartialEq",) for n in ("PointFit", "LineFit", "PlaneFit")},
    },
    complete=("fit",),
    not_proved=("The distance of the fitted line and plane from the exact least-squares ones.",),
)
