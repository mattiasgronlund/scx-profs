# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `line_rest`: the functions of `line.rs` that `geom` does not have."""
from units import Unit

UNIT = Unit(
    name="line_rest",
    generic=True,
    rust={"line": "crates/scx-num/src/line.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/line_rest/src/lib.rt"},
    others={"rt_vectors": "proofs/vectors/src/lib.rt"},
    taken={("lib", "EFF_ZERO_SQ"): "rt_vectors"},
    functions={("lib", n): "line" for n in ("in_range", "line_param", "segment_point_angle_to_perp", "triangle_point_distance_2d")},
    imports={
        "line": {
            "EFF_ZERO_SQ": "crate::math",
            "HALF_PI": "crate::math",
            "Point2": "crate::vector2d",
            "Point3": "crate::vector3d",
            "Vec3": "crate::vector3d",
        },
    },
    fixed={},
    closures={
        ("lib", "triangle_point_distance_2d"): (
            "within = |number: usize| -> bool",
            "of = |q: Point2| -> Real",
        ),
    },
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use geom::line::line_closest_point; use geom::num_line::nearest_on_segment_2d;'
        " use ranges::FloatTests; use vectors::{EFF_ZERO_SQ, Point2, Point3, Vec3}; type Real = MaybeNan<f64>;",
    },
    not_proved=(
        "`in_range`: that it is sufficient for `Vec3::angle_between` is false. It scales a vector only when its square overflows,"
        " but `angle_between` also takes the square of the product: from about 1e77 for the two lengths this square overflows."
        " The result for a point at 45 degrees is then that of a square angle",
    ),
)
