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
    "nearest_point", "cross_rounding", "crossed", "mid_range", "length_at_any_size", "clear_cross", "half_gaps", "size",
    "difference", "off_multiples", "exact_cross", "turn", "turn_off_line", "spans_nothing",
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
        **{("lib", n): "datum" for n in ("path_directions", "plane_along_path")},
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
            "Expansion": "scx_num::expansion",
            "gamma": "scx_num::certified",
            "scale_by_pow2": "scx_num::rational",
        },
        "plane": {"Point3": "scx_num::math", "Vec3": VECTOR3},
    },
    fixed={},
    heads={
        "rt_units": "use core::num::MaybeNan; use core::ops::Mul; type Real = MaybeNan<f64>; impl Length {} impl"
        " Resolution {} impl SmallTopoType {}",
        "lib": '#![targets("x86_64-linux")] #![total] use core::cmp::Ordering; use core::num::MaybeNan; use'
        " core::num::casts::FloatCast; use affine::Frame; use certified::gamma; use errors::ErrorKind; use expansion::Expansion;"
        " use geom::line::{ line_line_closest_point, line_point_distance }; use rational::scale_by_pow2; use vectors::{ FloatTests, Point3, UnitVec3, Vec3 };"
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
        **{("lib", n): "datum" for n in ("MADE_UNIT", "HELD_UNIT", "DIFFERENCE", "CROSS", "LEAST", "LEAST_OF_UNIT")},
    },
    impls={("rt_units", "<Length as Mul<f64>>"): ("units", ())},
    # Rust derives these also, and Rattle has no copy.
    underived={
        ("rt_units", "Length"): ("Default", "PartialOrd"),
        ("rt_units", "Resolution"): ("PartialOrd",),
        ("rt_units", "SmallTopoType"): ("Default",),
    },
    enums={("rt_units", "SmallTopoType"): "tol", ("lib", "DatumError"): "datum"},
    types={("lib", "Result"): "datum", ("lib", "Exact"): "datum"},
    # `f64::total_cmp`, `f64::next_up` and `f64::next_down` for `Real`, which has none of the three. The contract of `total_cmp`
    # leaves the place of a NaN open.
    rattle_only={
        ("lib", "Steps"): "trait Steps: Copy { fn next_up(self) -> Self; fn next_down(self) -> Self; }",
        ("lib", "<f64 as Steps>"): "impl Steps for f64 {"
        " fn next_up(self) -> Self { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) }"
        " fn next_down(self) -> Self { MaybeNan::new(f64::from_bits(self.to_bits()).next_down()) } }",
        ("lib", "FloatOrder"): "trait FloatOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatOrder>"): "impl FloatOrder for f64 {"
        " fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    closures={
        ("lib", "half_gaps"): ("half = |next: Real| -> Expansion",),
        ("lib", "exact_cross"): (
            "minor = |a: &Expansion, b: &Expansion, c: &Expansion, d: &Expansion| -> Expansion",
        ),
        ("lib", "turn"): ("off = |p: Point3, q: Point3, r: Point3| -> bool",),
    },
    left_out={
        "datum": ("<DatumError as fmt::Display>", "<DatumError as std::error::Error>"),
    },
    complete=("datum",),
    not_proved=(
        "the contract of `path_directions`: that the calls after the 17 even steps start from the state of the closure after those steps",
        "`parallel` and `off_line`: a limit against the exact numbers for a vector that is not near unit",
        "`plane_onto_line`: a limit for the x axis of the frame against the exact vectors",
        "`plane_at_angle`: a limit for the x axis of the frame against the exact turned x axis; the contract gives the float formula, and"
        " an x axis that is near unit and near square to the normal",
        "`plane_new`: that the x axis is within 1e-6 rad of the exact part of `x` square to the normal at any angle; the contract gives a limit"
        " that grows with the length of `x` divided by the length of that part",
        "`plane_new`, `plane_through_points` and `plane_through_line_and_point`: a limit for the exact angle of the vectors that they refuse;"
        " the contract of the exact test says when it refuses, and `plane_from_axes` has such a limit",
        "`plane_along_path`: that the sum of the roundings is an upper limit for the calculated sum of the turns of a straight path; the contract"
        " gives the float formula",
        "`midplane`: the number 1e-9 for the sine below which it does not use the line of the two planes; the contract gives the test",
    ),
)
