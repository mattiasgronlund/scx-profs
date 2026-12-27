# Written for solidcorex. Apache-2.0.
"""The unit of `proofs/datum` for `compare.py`."""
from units import Unit

GEOM = "crates/scx-algo/src/geom"
VECTOR3 = "scx_num::vector3d"

DATUM = (
    "DatumError::kind", "DatumError::name", "Tolerances::of_model", "Line::new", "plane_from_axes", "plane_from_normal", "sketch_plane",
    "plane_new", "frame", "moved", "extent", "tilt_within", "check_finite",
    "unit_or_no_direction", "parallel", "off_line", "line_through_points", "planes_meet", "three_plane_point",
    "three_planes", "line_meets_plane", "lines_closest", "plane_through_lines", "plane_through_points",
    "plane_through_line_and_point", "midplane", "plane_perpendicular_through_line", "plane_square_to_line",
    "plane_through_point", "plane_at_angle", "plane_onto_line", "centroid",
    "nearest_point",
)

UNIT = Unit(
    name="datum",
    generic=True,
    rust={"datum": f"{GEOM}/datum.rs", "plane": f"{GEOM}/plane.rs",
          "units": "crates/scx-num/src/units.rs", "tol": "crates/scx-num/src/tol.rs"},
    rattle={"lib": "proofs/datum/src/lib.rt", "rt_units": "proofs/datum/src/units.rt"},
    functions={
        **{("lib", n): "datum" for n in DATUM},
        **{("rt_units", n): "units" for n in ("Length::from_mm", "Length::mm", "<Length as Mul<f64>>::mul", "Resolution::zone")},
        **{("rt_units", n): "tol" for n in ("Resolution::topology_zone", "SmallTopoType::is_small")},
        ("lib", "cramer"): "plane",
    },
    imports={
        "units": {"Mul": "core::ops"},
        "tol": {
            "gamma": "crate::certified",
            "Extent1d": "crate::extent1d",
            "Extent3d": "crate::extent3d",
            "EFF_ZERO": "crate::math",
            "EFF_ZERO_SQ": "crate::math",
            "Vec3": "crate::math",
            "Accuracy": "crate::units",
            "Length": "crate::units",
            "ParamTol": "crate::units",
            "Resolution": "crate::units",
            "coincident": "crate::units",
            "Vec2": "crate::vector2d",
        },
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
        "rt_units": "use core::num::MaybeNan; use core::ops::Mul; type Real = MaybeNan<f64>; impl Length {} impl"
        " Resolution {} impl SmallTopoType {}",
        "lib": '#![targets("x86_64-linux")] #![total] use core::cmp::Ordering; use core::num::MaybeNan; use'
        " core::num::casts::FloatCast; use affine::Frame; use errors::ErrorKind; use geom::line::{"
        " line_line_closest_point, line_point_distance }; use vectors::{ FloatTests, Point3, UnitVec3, Vec3 };"
        " mod units; use units::{ Length, Resolution, SmallTopoType }; type Real = MaybeNan<f64>; impl"
        " DatumError {} impl Line {} impl Tolerances {}",
    },
    structs={
        ("rt_units", "Length"): "units",
        ("rt_units", "Resolution"): "units",
        ("lib", "Line"): "datum",
        ("lib", "Tolerances"): "datum",
    },
    consts={
        ("rt_units", "LARGE_SMALL_SIZE_RATIO"): "tol",
        ("lib", "PATH_STEPS"): "datum",
        ("lib", "PATH_READS_MAX"): "datum",
        ("lib", "PATH_STEP_NARROWEST"): "datum",
        ("lib", "PATH_WALL_COS"): "datum",
    },
    impls={("rt_units", "<Length as Mul<f64>>"): ("units", ())},
    # Rust derives these also, and Rattle has no copy.
    underived={
        ("rt_units", "Length"): ("Default", "PartialOrd"),
        ("rt_units", "Resolution"): ("PartialOrd",),
        ("rt_units", "SmallTopoType"): ("Default",),
    },
    enums={("rt_units", "SmallTopoType"): "tol", ("lib", "DatumError"): "datum"},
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
    different={
        ("lib", "path_directions"): ("datum", "`k as u32 as f64 / 16 as u32 as f64` stands for `k as f64 / 16 as f64`, where `k` is less than 17"),
        ("lib", "plane_along_path"): ("datum", "it is the same, but no rule shows that `length_and_unit` is not the one of `Vec2`"),
    },
    helpers={
        ("lib", "const HALF"): "the functions of `different` use it for `0.5`",
        ("lib", "fn plain"): "the `impl` of `FloatOrder` for `f64` calls it",
        ("lib", "const MINUS_ZERO"): "a name for `MaybeNan :: new ( - 0.0 )`: only a function of `different` uses it",
    },
    complete=("datum",),
    not_proved=(
        "the contract of `path_directions`: that the calls after the 17 even steps start from the state of the closure after those steps",
    ),
)
