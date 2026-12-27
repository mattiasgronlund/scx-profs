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
        "`triangle_point_distance_2d`, the best limit for a point that the test for \"inside\" takes wrongly. `inside_close` in"
        " `specs/Rounded.antt` proves 85 * 2^-53 * M + 17 * 2^-536 for the sum of the two differences to a point of the triangle"
        " (coordinates of 2^500 at most, `M` is the larger side of the box). A random test (237300 cases) measured"
        " 1.08 * (2^-53 * M + 2^-536) at most. An answer 0 that comes from the distances, not from the test, has no limit here",
        "`triangle_point_distance_2d`, the answer for a point in the triangle that is not `clearly_inside`: it can be more than 0."
        " A random test (71 such cases) measured 2.03 * (2^-53 * size + 2^-536) at most",
        "`triangle_point_distance_2d`, the error of an answer that is not 0: no law gives a limit. The laws of `specs/Reach.antt`"
        " are for exact numbers, and `nearest_on_segment_2d` and `distance` have no limit for their error here",
        "`triangle_point_distance_2d` is the distance to the triangle: false for very small and very large numbers. A point outside"
        " can get 0 when the products of a turn become 0 (corners (0, 0), (1e-162, 0), (0, 1e-162), point (1e-162, 1e-162))."
        " From about 1e154 the square of a side overflows and the answer is wrong by the size of the triangle: the point (1e154, -1)"
        " at the triangle (0, 0), (1.5e154, 0), (0, 1.5e154) gets about 5e153, not 1. When the three distances are NaN the answer is"
        " infinity, also for a point in the triangle: (0, 0) in (-1e155, -1e155), (1e155, -1e155), (0, 1e155)",
        "`triangle_point_distance_2d` shows a NaN of the input: false. A point with a NaN gets infinity. A corner with a NaN is"
        " passed over, and the answer is the distance to the other side",
    ),
)
