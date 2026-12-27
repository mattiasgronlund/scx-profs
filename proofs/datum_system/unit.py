# Written for solidcorex. Apache-2.0.
"""The unit of `proofs/datum_system` for `compare.py`."""
from units import Unit

GEOM = "crates/scx-algo/src/geom"
VECTOR3 = "scx_num::vector3d"

PLACE = (
    "Way::of", "Way::dot", "Way::cross", "Way::scaled", "Way::sub", "Way::square_to", "Way::over", "Way::size",
    "Way::unit", "Way::part", "magnitude", "exceeds", "Share::exceeds",
    "Share::is_within", "Offset::converted", "Offset::unit", "Place::seen", "Place::in_world",
    "Place::way_from", "Place::from", "Place::crossing", "Place::foot", "Place::off", "Place::is_lost",
)

SETS = (
    "DatumReference::given_point", "Motion::bit", "Motions::of", "Motions::contains", "Motions::count",
    "Motions::is_empty", "Motions::without", "Motions::iter", "Free::motions",
)

# The functions that seat a reference.
SEATS = (
    "Given::new", "Given::is_lost", "Over::is_none", "Over::parallel", "Over::square", "seat_first", "seat_next", "seat",
    "turns", "fixes", "slides", "axes_toward", "axes_along", "on_plane", "on_axis", "on_point", "stop_turn", "stop_shift",
    "met", "nearest", "beside", "toward", "past", "DatumSystemError::kind", "DatumSystemError::name", "ordinal",
    "datum_system",
)

# These call `Way::length`, which has another text.
LENGTHS_LIB = ("Over::parallel", "Over::square", "past")
LENGTHS = ("Way::cosine", "Way::sine", "Offset::is_past", "Place::apart")

UNIT = Unit(
    name="datum_system",
    generic=True,
    rust={"place": f"{GEOM}/datum_system/place.rs", "system": f"{GEOM}/datum_system.rs"},
    rattle={"place_rt": "proofs/datum_system/src/place.rt", "lib": "proofs/datum_system/src/lib.rt"},
    functions={
        **{("place_rt", n): "place" for n in PLACE},
        **{("lib", n): "system" for n in SETS + SEATS if n not in LENGTHS_LIB},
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
    fixed={
        ("place_rt", "finite_or_zero"): "fn finite_or_zero(x: Real) -> Expansion {"
        " if x.is_finite() { Expansion::of(x) } else { Expansion::of(0.0) } }",
    },
    heads={
        "place_rt": "use core::num::MaybeNan; use expansion::Expansion; use vectors::{FloatTests, Point3, UnitVec3, Vec3};"
        " type Real = MaybeNan<f64>;",
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use affine::Frame;'
        " use datum::{DatumError, Line, Result as DatumResult, Tolerances, check_finite, frame, moved, plane_from_axes, plane_from_normal};"
        " use errors::ErrorKind; use expansion::Expansion; use place::{Offset, Place, Share, TILT_ROUNDING, Way, exceeds};"
        " use vectors::{Axis, FloatTests, Point3, UnitVec3, Vec3}; mod place; type Real = MaybeNan<f64>;",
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
    # `Expansion::of` takes a finite number. The contracts of `proofs/expansion` do not say that the length is finite.
    different={
        ("place_rt", "Way::length"): ("place", "`finite_or_zero` stands for `Expansion::of`"),
        **{("place_rt", n): ("place", "it is the same, and it calls `Way::length`") for n in LENGTHS},
        ("lib", "widest"): ("system", "two loops stand for the `fold` of the `flat_map`"),
        **{("lib", n): ("system", "it is the same, and it calls `Way::length`") for n in LENGTHS_LIB},
    },
    closures={("lib", "stop_turn"): ("by_direction = |direction: UnitVec3| -> DatumResult<Option<Seated>>",)},
    complete=("place",),
    not_proved=(
        "the formulas of the origin and of the axes of a seat. The contracts of `on_plane`, `on_axis`, `on_point`, `stop_turn` and"
        " `stop_shift` say what can be free after them, that the numbers are finite, and the sizes of the numbers",
        "that the length in `Way::length` is finite: Rust has `Expansion::of(..)` there, which panics for an infinity and a NaN."
        " For this, `add`, `sub`, `mul` and `difference` of `proofs/expansion` must promise `Firm`",
        "that `Way::unit` gives `None` and `Way::length` gives 0 only for a way of the length 0",
        "a bound for the roundings of `Way::over`, `Way::length` and `Way::unit`: the contracts give the formula",
    ),
)
