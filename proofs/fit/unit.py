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
    }
    | {("lib", n): "fit" for n in ("line_fit", "best_fit_line", "best_fit_plane",)},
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
    },
    helpers={
    },
    complete=("fit",),
    not_proved=(
        "How near the fitted line and plane are to the best ones when the solver makes its 50 sweeps and no sum above the diagonal is below 1e-12"
        " (`NeverSettled`): the solver then does not sort its values. The clause says that this is possible only for a sum of the squared"
        " distances from the centroid above about 2^24 (`Large`). No proof says that it occurs, or that it does not occur, above this limit",
        "A useful limit for small point sets: two parts of `leftover` do not follow the size of the points. The part `17/8 * sum` is there"
        " because the solver stops at the absolute limit 1e-12, and for points about 1e-7 apart the direction can be wrong. For each"
        " sweep after the third one there is 2^-42 more, because the solver drops entries near 1e-14",
        "A limit that is only relative to the spread for a set that is far from the origin: the rounding of the centroid adds n (2^-52 n M)² to"
        " the limits `leftover` and `fit_error`, for `n` points and the largest coordinate `M`. The limits also have an absolute part of about"
        " 2^-898",
        "The angle of the direction is a lemma from the contracts (`best_is_near` and `plane_is_near` in `specs/BestFits.antt`), and not a clause:"
        " it has a real number for each part of a direction, and a clause of that type changes the levels in `align_321`. It is proved that it is not"
        " possible that there is no exact best direction (`line_exists` and `plane_exists` in `specs/Witness.antt`), but no proof gives that direction",
        "The limits hold for 2 to 2^32 points with finite coordinates: at most 2^480 for the centroid, the scatter matrix and the reported gaps"
        " (`specs/Distance.antt`, `specs/Gaps.antt`, `specs/LineLimits.antt`), and at most 2^200 for the best line, the best plane and the angle",
    ),
)
