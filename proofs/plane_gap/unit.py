"""What `compare.py` compares for the crate `plane_gap`."""
from units import Unit

UNIT = Unit(
    name="plane_gap",
    generic=True,
    rust={"plane_gap": "crates/scx-algo/src/geom/plane_gap.rs"},
    rattle={"lib": "proofs/plane_gap/src/lib.rt"},
    functions={
        ("lib", "PlaneGapError::kind"): "plane_gap",
        ("lib", "PlaneGapError::name"): "plane_gap",
        ("lib", "gap_of_levels"): "plane_gap",
        ("lib", "Endless::height"): "plane_gap",
        ("lib", "Endless::facing_back"): "plane_gap",
        ("lib", "Endless::checked_height"): "plane_gap",
        ("lib", "Endless::wide_height"): "plane_gap",
        ("lib", "Endless::stand"): "plane_gap",
        ("lib", "Endless::nearest_of"): "plane_gap",
        ("lib", "Endless::farthest_of"): "plane_gap",
        ("lib", "Endless::farthest_in"): "plane_gap",
        ("lib", "Endless::lowest_in"): "plane_gap",
        ("lib", "Endless::step_down"): "plane_gap",
        ("lib", "Endless::meet_in"): "plane_gap",
        ("lib", "Endless::step_together"): "plane_gap",
        ("lib", "Endless::is_same_cut"): "plane_gap",
        ("lib", "starts"): "plane_gap",
    },
    imports={
        "plane_gap": {
            "ErrorKind": "scx_num::error",
            "Extent3d": "scx_num::extent3d",
            "Point3": "scx_num::vector3d",
            "UnitVec3": "scx_num::vector3d",
        }
    },
    fixed={},
    partial={
        ("lib", "Endless::nearest_of"),
        ("lib", "Endless::farthest_of"),
        ("lib", "Endless::farthest_in"),
        ("lib", "Endless::lowest_in"),
        ("lib", "Endless::step_down"),
        ("lib", "Endless::meet_in"),
        ("lib", "Endless::step_together"),
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use errors::ErrorKind; use extents::Extent3d; use vectors::{FloatTests, Point3, UnitVec3}; type Real = MaybeNan<f64>; impl PlaneGapError {} impl Endless {}'
    },
    structs={
        ("lib", "Endless"): "plane_gap",
        ("lib", "Stand"): "plane_gap",
    },
    enums={
        ("lib", "PlaneGapError"): "plane_gap",
        ("lib", "Gap"): "plane_gap",
    },
    left_out={"plane_gap": ("<PlaneGapError as core::fmt::Display>", "<PlaneGapError as core::error::Error>")},
    complete=("plane_gap",),
    not_proved=(
        "`plane_gap`: `nearest_of` with a crossing edge that has a coordinate above half of the largest double. The"
        " difference of the two corners, or the last sum, can overflow, and then the result is `NotFinite`",
        "`plane_gap`: how far the crossing point of `nearest_of` is from the plane. The promise compares it with the"
        " exact point where the two heights that the code calculates divide the edge",
    ),
)
