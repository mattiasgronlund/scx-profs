# Written for solidcorex. Apache-2.0.
"""The unit of `proofs/datum` for `compare.py`."""
from units import Unit

GEOM = "crates/scx-algo/src/geom"
VECTOR3 = "scx_num::vector3d"

DATUM = (
    "DatumError::kind", "DatumError::name", "Line::new", "plane_from_axes", "plane_from_normal", "sketch_plane",
    "plane_new", "frame", "moved", "Tolerances::of_model", "extent", "tilt_within", "check_finite",
    "unit_or_no_direction", "parallel", "off_line", "line_through_points", "planes_meet", "three_plane_point",
    "three_planes", "line_meets_plane", "lines_closest", "plane_through_lines", "plane_through_points",
    "plane_through_line_and_point", "midplane", "plane_perpendicular_through_line", "plane_square_to_line",
    "plane_through_point", "plane_at_angle", "plane_onto_line", "path_directions", "plane_along_path", "centroid",
    "nearest_point",
)

UNIT = Unit(
    name="datum",
    generic=True,
    rust={"datum": f"{GEOM}/datum.rs", "plane": f"{GEOM}/plane.rs"},
    rattle={"lib": "proofs/datum/src/lib.rt"},
    functions={
        **{("lib", n): "datum" for n in DATUM},
        ("lib", "cramer"): "plane",
    },
    imports={
        "datum": {
            "fmt": "core",
            "fmath": "scx_num",
            "ErrorKind": "scx_num::error",
            "Frame": "scx_num::frame",
            "Length": "scx_num",
            "Resolution": "scx_num",
            "Point3": "scx_num::math",
            "SmallTopoType": "scx_num::tol",
            "UnitVec3": VECTOR3,
            "Vec3": VECTOR3,
            "line_line_closest_point": "super::line",
            "line_point_distance": "super::line",
            "cramer": "super::plane",
        },
        "plane": {"Point3": "scx_num::math", "Vec3": VECTOR3},
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::cmp::Ordering; use core::num::MaybeNan;'
        " use core::num::casts::FloatCast; use affine::Frame; use errors::ErrorKind;"
        " use geom::line::{line_line_closest_point, line_point_distance};"
        " use vectors::{FloatTests, Point3, UnitVec3, Vec3}; pub mod units;"
        " use units::{Length, Resolution, SmallTopoType}; type Real = MaybeNan<f64>;",
    },
    structs={
        ("lib", "Line"): "datum",
        ("lib", "Tolerances"): "datum",
    },
    enums={("lib", "DatumError"): "datum"},
    types={("lib", "Result"): "datum"},
    # `f64::total_cmp` for `Real`, which has none. `plain` gives each NaN the bits of `f64::NAN`.
    rattle_only={
        ("lib", "FloatOrder"): "trait FloatOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatOrder>"): "impl FloatOrder for f64 {"
        " fn total_cmp(&self, other: &Self) -> Ordering { plain(*self).total_cmp(&plain(*other)) } }",
    },
    left_out={
        "datum": ("<DatumError as fmt::Display>", "<DatumError as std::error::Error>"),
    },
    complete=("datum",),
    not_proved=(
        "the contract of `path_directions`: that the calls after the 17 even steps start from the state of the closure after those steps",
        "`src/units.rt`: that `Length`, `Resolution` and `SmallTopoType` are those of `units.rs` and `tol.rs` of `scx-num`."
        " No rule reads the `impl Resolution` of `tol.rs`, which is in another file than its `struct`",
    ),
)
