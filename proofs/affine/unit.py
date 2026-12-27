"""The unit of `proofs/affine` for `compare.py`."""
from units import Unit

MAP = (
    "translation", "from_axes", "about", "rotation", "represented", "x_axis", "y_axis", "z_axis", "translation_part",
    "is_finite", "is_rigid", "apply", "apply_vec",
)
FRAME = (
    "new", "from_axes", "origin", "x", "y", "z", "to_world", "dir_to_world", "to_local", "dir_to_local", "to_affine",
)

UNIT = Unit(
    name="affine",
    generic=True,
    rust={"math": "crates/scx-num/src/math.rs", "frame": "crates/scx-num/src/frame.rs"},
    rattle={"lib": "proofs/affine/src/lib.rt"},
    functions={
        **{("lib", f"Affine::{n}"): "math" for n in MAP},
        ("lib", "<Affine as Default>::default"): "math",
        ("lib", "<Affine as core::ops::Mul>::mul"): "math",
        **{("lib", f"Frame::{n}"): "frame" for n in FRAME},
        ("lib", "FrameError::kind"): "frame",
        ("lib", "unit"): "frame",
    },
    imports={
        "math": {**{n: "crate::vector3d" for n in ("Point3", "Vec3")}},
        "frame": {"fmt": "core", "ErrorKind": "crate::error", "Affine": "crate::math",
                  **{n: "crate::vector3d" for n in ("Point3", "UnitVec3", "Vec3")}},
    },
    known={
        "math": {"Extent1d": "crate::extent1d", "Extent3d": "crate::extent3d", "Point2": "crate::vector2d",
                 "UnitVec3": "crate::vector3d", "Vec2": "crate::vector2d"},
        "frame": {"Ivl": "crate::interval", "Point2": "crate::vector2d", "UnitVec2": "crate::vector2d", "Vec2": "crate::vector2d"},
    },
    fixed={
        ("lib", "sin_cos"): "fn sin_cos(x: Real) -> (Real, Real)"
        " { let (s, c) = fmath_trig::sin_cos(f64::from_bits(x.to_bits()));"
        " (MaybeNan::new(f64::from_bits(s.to_bits())), MaybeNan::new(f64::from_bits(c.to_bits()))) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use errors::{ErrorKind, Invalid, NumError};'
        " use vectors::{FloatTests, Point3, UnitVec3, Vec3}; type Real = MaybeNan<f64>;"
        " impl Affine {} impl FrameError {} impl Frame {}",
    },
    structs={("lib", "Affine"): "math", ("lib", "Frame"): "frame"},
    enums={("lib", "FrameError"): "frame", ("lib", "FrameAxis"): "frame"},
    consts={("lib", "OP_MAPS"): "math", ("lib", "Affine::IDENTITY"): "math", ("lib", "Frame::WORLD"): "frame"},
    impls={("lib", "<Affine as Default>"): ("math", ()), ("lib", "<Affine as core::ops::Mul>"): ("math", ())},
    closures={("lib", "Affine::about"): ("shift = |f: Vec3| -> Vec3",)},
    left_out={
        # `proofs/vectors/unit.py` names the others.
        "math": (),
        "frame": (
            "<FrameError as fmt::Display>",
            "<FrameError as std::error::Error>",
            "enum Sense",
            "fn Frame::half_turn_about_x",
            "fn Frame::half_turn_about_y",
            "fn Frame::offset",
            "fn Frame::signed_axis_offsets",
            "fn Frame::square_image",
            "fn Frame::toward_first",
            "fn Frame::toward_y",
            "fn Frame::transformed",
            "fn Frame::turned",
            "fn FrameError::name",
            "fn Sense::reversed",
            "fn Sense::sign",
            "struct Frame2",
        ),
    },
    complete=("frame",),
    not_proved=(
        "`math`: the functions of `Affine` that `crates/scx-algo/src/geom` does not call, `Affine::inverse` too",
        "`math`: all items that are not of `Affine`",
        "the name of the operation in the errors of `Affine::rotation`",
    ),
)
