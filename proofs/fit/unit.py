"""The text comparison of `crates/scx-algo/src/geom/fit.rs`."""

from units import Unit

UNIT = Unit(
    name="fit",
    generic=True,
    rust={"fit": "crates/scx-algo/src/geom/fit.rs"},
    rattle={"lib": "proofs/fit/src/lib.rt"},
    functions={
        ("lib", n): "fit"
        for n in ("best_fit_point", "scatter", "unit_or_z", )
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
    different={
        ("lib", "line_fit"): ("fit", "it is the same, and it calls `Matrix::compute_3x3_eigen_vectors`"),
        ("lib", "best_fit_line"): ("fit", "it is the same, and it calls `line_fit`"),
        ("lib", "best_fit_plane"): ("fit", "it is the same, and it calls `line_fit`"),
    },
    helpers={
        ("lib", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
    },
    complete=("fit",),
    not_proved=(
        "The distance of the direction of a fitted line, and of the normal of a fitted plane, from the exact least-squares ones: this needs a"
        " limit for a whole sweep of the Jacobi solver, which `matrix` does not have. The centroid, the scatter matrix, and the reported gaps of"
        " the center and of the plane have a limit in `specs/Distance.antt` and `specs/Gaps.antt`, for 2 to 2^32 points with finite coordinates"
        " of at most 2^480",
        "The distance of the reported gap of a fitted line from the largest exact distance of the points from the reported line",
    ),
)
