"""The unit of `proofs/plane_frames` for `compare.py`."""
from units import Unit

FUNCTIONS = (
    "rad_to_deg", "det3", "far_dot", "parallelogram_point", "offset_quad", "orthonormal_frame", "axis_squared_frame",
    "rect_of_aspect", "fit_aspect", "rectangle_corner",
    "plane_offset_square_to",
    "centroid_and_mean_radius",
    "own_direction", "box_extent_along", "axis_along_own_axes",
    "rectangle_frame", "rectangle_three_point_dimensions", "rectangle_three_point",
)

UNIT = Unit(
    name="plane_frames",
    generic=True,
    rust={"math": "crates/scx-num/src/math.rs", "vector2d": "crates/scx-num/src/vector2d.rs"},
    vectors="vector2d",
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
    closures={("lib", "rectangle_frame"): ("whole = |x: Real, of: [Real; 2]| -> bool",),
              ("lib", "axis_squared_frame"): ("clean = |v: Vec3| -> Option<Vec3>", "c = |a: Real| -> Real")},
    not_proved=(
        "`math`: all items outside the lines 875 to 1326, apart from `rad_to_deg` and `det3`",
        "the name of the operation in the errors of `centroid_and_mean_radius`",
        "the name of the operation in the error of `orthonormal_frame` for a `y` that is not finite",
        "the comment of `HEIGHT_KEPT` gives some 2^-30 of the height as the error: the proof gives 2^-29",
        "the rounding errors of `box_extent_along` and `plane_offset_square_to`: the laws are for their formulas on exact numbers",
    ),
)
