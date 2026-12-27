"""The unit of `proofs/plane_frames` for `compare.py`."""
from units import Unit

FUNCTIONS = (
    "rad_to_deg", "det3", "far_dot", "parallelogram_point", "offset_quad", "orthonormal_frame", "axis_squared_frame",
    "rect_of_aspect", "fit_aspect", "rectangle_corner",
    "plane_offset_square_to",
    "centroid_and_mean_radius",
)

UNIT = Unit(
    name="plane_frames",
    generic=True,
    rust={"math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/plane_frames/src/lib.rt"},
    functions={("lib", n): "math" for n in FUNCTIONS},
    imports={
        "math": {**{n: "crate::vector2d" for n in ("Point2", "Vec2")},
                 **{n: "crate::vector3d" for n in ("Point3", "UnitVec3", "Vec3")}},
    },
    known={"math": {"Extent1d": "crate::extent1d", "Extent3d": "crate::extent3d"}},
    fixed={
        ("lib", "hypot"): "fn hypot(x: Real, y: Real) -> Real { Vec2::new(x, y).length() }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast; use affine::Affine;'
        " use errors::{Invalid, NumError}; use expansion::Expansion;"
        " use vectors::{FloatTests, Point2, Point3, UnitVec3, Vec2, Vec3}; type Real = MaybeNan<f64>;",
    },
    structs={("lib", "RectangleFrame"): "math", ("lib", "PointSetSummary"): "math"},
    enums={("lib", "AxisRefusal"): "math"},
    consts={("lib", "OP_CENTROID"): "math"},
    closures={("lib", "axis_squared_frame"): ("clean = |v: Vec3| -> Option<Vec3>", "c = |a: Real| -> Real")},
    different={
        ("lib", "rectangle_frame"): ("math", "`hypot` of the crate stands for `fmath::hypot`"),
        ("lib", "rectangle_three_point_dimensions"): ("math", "it is the same, and it calls `rectangle_frame`"),
        ("lib", "rectangle_three_point"): ("math", "it is the same, and it calls `rectangle_frame`"),
        ("lib", "own_direction"): ("math", "it is the same, and it calls `Affine::inverse`"),
        ("lib", "box_extent_along"): ("math", "it is the same, and it calls `own_direction`"),
        ("lib", "axis_along_own_axes"): ("math", "it is the same, and it calls `own_direction`"),
    },
    helpers={
        ("lib", "const MINUS_ONE"): "a name for `- 1.0`: only a function of `different` uses it",
        ("lib", "const BILLIONTH"): "a name for `1e-09`: only a function of `different` uses it",
    },
    not_proved=(
        "`math`: all items outside the lines 865 to 1285, apart from `rad_to_deg` and `det3`",
        "the name of the operation in the errors of `centroid_and_mean_radius`",
        "the error value of `orthonormal_frame`",
    ),
)
