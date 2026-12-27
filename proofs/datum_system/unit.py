# Written for solidcorex. Apache-2.0.
"""The unit of `proofs/datum_system` for `compare.py`."""
from units import Unit

GEOM = "crates/scx-algo/src/geom"
VECTOR3 = "scx_num::vector3d"

PLACE = (
    "Way::of", "Way::dot", "Way::cross", "Way::scaled", "Way::sub", "Way::square_to", "Way::over", "Way::size",
    "Way::length", "Way::cosine", "Way::sine", "Way::part", "magnitude", "exceeds", "Share::exceeds",
    "Share::is_within", "Offset::converted", "Offset::is_past", "Place::seen", "Place::in_world",
    "Place::way_from", "Place::from", "Place::crossing", "Place::foot", "Place::off", "Place::apart", "Place::is_lost",
)

SETS = (
    "DatumReference::given_point", "Motion::bit", "Motions::of", "Motions::contains", "Motions::count",
    "Motions::is_empty", "Motions::without", "Motions::iter", "Free::motions",
)

# The functions that seat a reference.
SEATS = (
    "Given::new", "Given::is_lost", "Over::is_none", "Over::parallel", "Over::square", "seat_first", "seat", "slides",
    "axes_along", "met", "nearest", "DatumSystemError::kind", "DatumSystemError::name", "ordinal",
)

UNIT = Unit(
    name="datum_system",
    generic=True,
    rust={"place": f"{GEOM}/datum_system/place.rs", "system": f"{GEOM}/datum_system.rs"},
    rattle={"place_rt": "proofs/datum_system/src/place.rt", "lib": "proofs/datum_system/src/lib.rt"},
    taken={("lib", "TILT_ROUNDING"): "place_rt"},
    functions={
        **{("place_rt", n): "place" for n in PLACE},
        **{("lib", n): "system" for n in SETS + SEATS},
    },
    imports={
        "place": {
            "Expansion": "scx_num::expansion",
            "Point3": "scx_num::math",
            "UnitVec3": VECTOR3,
            "Vec3": VECTOR3,
        },
        "system": {
            "fmt": "core",
            "ErrorKind": "scx_num::error",
            "Expansion": "scx_num::expansion",
            "Frame": "scx_num::frame",
            "Point3": "scx_num::math",
            "Axis": VECTOR3,
            "UnitVec3": VECTOR3,
            "Vec3": VECTOR3,
            "DatumError": "super::datum",
            "Line": "super::datum",
            "DatumResult": "super::datum::Result as DatumResult",
            "Tolerances": "super::datum",
            **{n: "place" for n in ("Offset", "Place", "Share", "TILT_ROUNDING", "Way", "exceeds")},
            "check_finite": "super::datum",
            "frame": "super::datum",
            "moved": "super::datum",
            "plane_from_axes": "super::datum",
            "plane_from_normal": "super::datum",
        },
    },
    fixed={},
    heads={
        "place_rt": "use core::num::MaybeNan; use expansion::Expansion; use vectors::{ FloatTests, Point3, UnitVec3, Vec3"
        " }; type Real = MaybeNan<f64>; impl Way {} impl Share {} impl Offset {} impl Place {}",
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use affine::Frame; use datum::{'
        " DatumError, Line, Result as DatumResult, Tolerances, check_finite, frame, moved, plane_from_axes,"
        " plane_from_normal }; use errors::ErrorKind; use expansion::Expansion; use place::{ Offset, Place,"
        " Share, TILT_ROUNDING, Way, exceeds }; use vectors::{ Axis, FloatTests, Point3, UnitVec3, Vec3 }; mod place; type"
        " Real = MaybeNan<f64>; impl DatumReference {} impl Motion {} impl Motions {} impl Free {} impl Given"
        " {} impl DatumSystemError {} impl Over {}",
    },
    structs={
        **{("place_rt", n): "place" for n in ("Way", "Share", "Offset", "Place")},
        **{("lib", n): "system" for n in ("Motions", "Given", "Seated", "Over", "DatumSystem")},
    },
    consts={("lib", n): "system" for n in ("Motion::ALL", "Motions::NONE", "Motions::ALL", "MAX_REFERENCES", "PLACE_COS")},
    left_out={"system": ("<DatumSystemError as fmt::Display>", "<DatumSystemError as std::error::Error>", "<Motions as fmt::Debug>")},
    enums={("lib", n): "system" for n in ("DatumReference", "Motion", "Free", "DatumSystemError")},
    # `Axis` of `proofs/vectors` and `Frame` have no total `==` and no `Hash`.
    underived={("lib", "Motion"): ("Eq", "Hash", "PartialEq"), ("lib", "Motions"): ("Hash",),
        ("lib", "DatumReference"): ("PartialEq",), ("lib", "Free"): ("Eq", "PartialEq"),
        ("lib", "DatumSystemError"): ("PartialEq",), ("lib", "DatumSystem"): ("PartialEq",)},
    different={
        ("lib", "widest"): ("system", "two loops stand for the `fold` of the `flat_map`"),
        ("lib", "datum_system"): ("system", "it is the same, and it calls `widest`"),
        ("lib", "turns"): ("system", "a closure with a type and a contract stands for `Some` in `.map(Some)`"),
        ("lib", "fixes"): ("system", "a closure with a type and a contract stands for `Some` in `.map(Some)`"),
        ("lib", "stop_turn"): ("system", "the closure `by_direction` has a type for its result, which `?` in the closure can use"),
        ("place_rt", "Way::unit"): ("place", "it is the same, but no rule shows that `length_and_unit` is not the one of `Vec2`"),
        ("place_rt", "Offset::unit"): ("place", "it is the same, and it calls `Way::unit`"),
        ("lib", "seat_next"): ("system", "it is the same, and it calls `stop_turn`"),
        ("lib", "axes_toward"): ("system", "it is the same, and it calls `Way::unit`"),
        ("lib", "on_plane"): ("system", "it is the same, and it calls `fixes`"),
        ("lib", "on_axis"): ("system", "it is the same, and it calls `fixes`"),
        ("lib", "on_point"): ("system", "it is the same, and it calls `fixes`"),
        ("lib", "stop_shift"): ("system", "it is the same, and it calls `fixes`"),
        ("lib", "past"): ("system", "it is the same, and it calls `Offset::unit`"),
        ("lib", "toward"): ("system", "it is the same, and it calls `past`"),
        ("lib", "beside"): ("system", "it is the same, and it calls `toward`"),
    },
    closures={("lib", "stop_turn"): ("by_direction = |direction: UnitVec3| -> DatumResult<Option<Seated>>",)},
    complete=("place",),
    not_proved=(
        "which seat of a row the code takes. The contracts `seat` give the formulas of each seat that is possible after a"
        " reference, but not the test of the tolerance that selects one of them, or `None`, or an error",
        "that `datum_system` gives the frame of the last seat: its contract says that the frame is finite",
        "a bound for the roundings of `Way::over`, `Way::length` and `Way::unit`: the contracts give the formula",
    ),
)
