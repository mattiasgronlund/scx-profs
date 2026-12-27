"""The unit of `proofs/affine` for `compare.py`."""
from units import Unit

MAP = (
    "translation", "from_axes", "about", "rotation", "represented", "x_axis", "y_axis", "z_axis", "translation_part",
    "is_finite", "is_rigid", "apply", "apply_vec",
)
FRAME = (
    "new", "from_axes", "origin", "x", "y", "z", "to_world", "dir_to_world", "to_local", "dir_to_local", "to_affine",
)
# The functions of `Affine` that `crates/scx-algo/src/geom` does not call
REST = (
    "reflection", "into_plane_frame", "uniform_scaling", "apply_line", "pivot_displacement",
    "axis_lengths", "plane_motion", "rigid_plane_axes", "rigid_plane_through", "recentred_pair",

)
CERTIFIED = ("gamma", "Verdict::and", "Verdict::is_yes", "Bounded::at_most", "Bounded::above")

UNIT = Unit(
    name="affine",
    generic=True,
    rust={"math": "crates/scx-num/src/math.rs", "frame": "crates/scx-num/src/frame.rs",
          "certified": "crates/scx-num/src/certified.rs"},
    rattle={"lib": "proofs/affine/src/lib.rt", "rt_certified": "proofs/affine/src/certified.rt"},
    functions={
        **{("lib", f"Affine::{n}"): "math" for n in MAP},
        ("lib", "<Affine as Default>::default"): "math",
        ("lib", "<Affine as core::ops::Mul>::mul"): "math",
        **{("lib", f"Frame::{n}"): "frame" for n in FRAME},
        ("lib", "FrameError::kind"): "frame",
        ("lib", "unit"): "frame",
        **{("lib", f"Affine::{n}"): "math" for n in REST},
        ("lib", "far_dot"): "math",
        **{("rt_certified", n): "certified" for n in CERTIFIED},
        ("lib", "far_dot"): "math",
        ("lib", "step_up"): "math",
        ("lib", "step_down"): "math",
        ("lib", "<Affine as TryFrom<[[f64; 4]; 4]>>::try_from"): "math",
        ("lib", "<[[f64; 4]; 4] as From<Affine>>::from"): "math",
    },
    imports={
        "math": {**{n: "crate::vector3d" for n in ("Point3", "Vec3")}},
        "frame": {"fmt": "core", "ErrorKind": "crate::error", "Affine": "crate::math",
                  **{n: "crate::vector3d" for n in ("Point3", "UnitVec3", "Vec3")}},
        "certified": {},
    },
    known={
        "math": {"Extent1d": "crate::extent1d", "Extent3d": "crate::extent3d", "Point2": "crate::vector2d",
                 "UnitVec3": "crate::vector3d", "Vec2": "crate::vector2d"},
        "frame": {"Ivl": "crate::interval", "Point2": "crate::vector2d", "UnitVec2": "crate::vector2d", "Vec2": "crate::vector2d"},
        "certified": {"Extent3d": "crate::extent3d", "Point3": "crate::vector3d", "Vec3": "crate::vector3d"},
    },
    fixed={
        ("lib", "sin_cos"): "fn sin_cos(x: Real) -> (Real, Real)"
        " { let (s, c) = fmath_trig::sin_cos(f64::from_bits(x.to_bits()));"
        " (MaybeNan::new(f64::from_bits(s.to_bits())), MaybeNan::new(f64::from_bits(c.to_bits()))) }",
        ("lib", "powi"): "fn powi(x: Real, n: i32) -> Real"
        " { MaybeNan::new(f64::from_bits(fmath_powi::powi(f64::from_bits(x.to_bits()), n).to_bits())) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; mod certified; use certified::{ Bounded,'
        " Verdict, gamma }; use errors::{ ErrorKind, Invalid, NumError }; use extents::Extent3d; use"
        " interval::{ Ivl, norm3_upper, round_up }; use ranges::Extent1d; use vectors::{ FloatTests, Point3,"
        " UnitVec3, Vec2, Vec3 }; type Real = MaybeNan<f64>; impl Affine {} impl FrameError {} impl Frame {}",
        "rt_certified": "use core::num::MaybeNan; use core::num::casts::FloatCast; use vectors::FloatTests;"
        " type Real = MaybeNan<f64>; impl Verdict {} impl Bounded {}",
    },
    structs={("lib", "Affine"): "math", ("lib", "Frame"): "frame", ("rt_certified", "Bounded"): "certified"},
    enums={("lib", "FrameError"): "frame", ("lib", "FrameAxis"): "frame", ("rt_certified", "Verdict"): "certified"},
    consts={("lib", "OP_MAPS"): "math", ("lib", "Affine::IDENTITY"): "math", ("lib", "Frame::WORLD"): "frame"},
    rattle_only={
        ("lib", "InfiniteTest"): "trait InfiniteTest: Copy { fn is_infinite(self) -> bool; }",
        ("lib", "<f64 as InfiniteTest>"): "impl InfiniteTest for f64 { fn is_infinite(self) -> bool { self.abs() == INFINITY } }",
    },
    impls={("lib", "<Affine as Default>"): ("math", ()), ("lib", "<Affine as core::ops::Mul>"): ("math", ()),
           ("lib", "<Affine as TryFrom<[[f64; 4]; 4]>>"): ("math", ()), ("lib", "<[[f64; 4]; 4] as From<Affine>>"): ("math", ())},
    closures={("lib", "Affine::about"): ("shift = |f: Vec3| -> Vec3",),
              ("lib", "Affine::reflection"): ("column = |e: Vec3, ni: Real| -> Vec3",)},
    left_out={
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
    different={
        ("lib", "Affine::is_regular"): ("math", "`src.iter().flatten().fold(..)` is one fold in another here"),
        ("lib", "Affine::inverse"): ("math", "it is the same, and it calls `Affine::is_regular`"),
        ("lib", "Affine::keeps_sizes"): ("math", "`flat_map(entries).all(one)` is one `all` in another here, and `sum` is a `fold`"),
        ("lib", "Affine::inverse"): ("math", "it is the same, and it calls `Affine::is_regular`"),
        ("lib", "Affine::transformed_box"): ("math", "the constants `INFINITY`, `NEG_INFINITY` and `MIN_POSITIVE` of the crate stand for those of `f64`"),
        ("lib", "Affine::finite_box"): ("math", "it is the same, and it calls `Affine::transformed_box`"),
        ("lib", "Affine::apply_axis"): ("math", "it calls `<Vec3 as AxisDirection>::canonical_axis_direction` of the crate, and no unit compares it with `Vec3::canonical_axis_direction`"),
    },
    helpers={
        ("lib", "const ZERO"): "`Affine::is_regular` uses it for `0.0`",
        ("lib", "const UNITS"): "`Affine::is_regular` uses it for `256.0`",
        ("lib", "const LEAST_ENTRY"): "`Affine::is_regular` uses it for `1e-100`",
        ("lib", "const MIN_POSITIVE"): "`Affine::is_regular` uses it for `f64::MIN_POSITIVE`",
        ("lib", "const SIXTEEN"): "`Affine::keeps_sizes` uses it for `16.0`",
        ("lib", "const EPSILON"): "`Affine::keeps_sizes` uses it for `f64::EPSILON`",
        ("lib", "const NEG_INFINITY"): "`Affine::transformed_box` uses it for `f64::NEG_INFINITY`",
        ("lib", "impl for <Vec3 as AxisDirection>"): "`Affine::apply_axis` uses it for `Vec3::canonical_axis_direction`",
        ("lib", "fn <Vec3 as AxisDirection>::canonical_axis_direction"): "`Affine::apply_axis` uses it for `Vec3::canonical_axis_direction`",
        ("lib", "trait AxisDirection"): "`Affine::apply_axis` uses it for `Vec3::canonical_axis_direction`",
        ("lib", "const TURN_ROUNDINGS"): "`Affine::keeps_sizes` uses it. It has the value `MaybeNan::new(4.0 * f64::EPSILON)`",
    },
    partial=(
        ("lib", "Affine::keeps_sizes"),
    ),
    complete=("frame",),
    not_proved=(
        "`Affine::recentred_pair`: not that the bound is one, only that it is finite",
        "`Affine::is_regular`: its formula is proved, and that `Yes` and `No` are true on the exact values of the scaled entries (`specs/Decided.antt`, `specs/Refusal.antt`, with conditions on the entries, and for `Yes` also on the ratio and the sizes); not yet the scale by a power of two",
        "`math`: all items that are not of `Affine`",
        "the name of the operation in the errors of `Affine::rotation`",
        "`Affine::about`, and the translation of `Affine::rotation`: that they keep `fixed` is proved on exact numbers (`specs/RigidLaws.antt`), not with a rounding bound",
        "`Affine::mul`: each entry has a rounding bound (`mul_near`, `specs/Bounded.antt`); there is no bound for `apply` of a product against two calls of `apply`",
        "`Frame::to_local` before `Frame::to_world`: only on exact numbers; the other order has a rounding bound (`there_and_back`)",
        "the bounds of `specs/Bounded.antt` are for entries of at most `1 + 2^-40` and for a limited size of the coordinates",
    ),
)
