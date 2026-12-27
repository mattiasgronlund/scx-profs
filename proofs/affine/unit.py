"""The unit of `proofs/affine` for `compare.py`."""
from units import Unit

MAP = (
    "translation", "from_axes", "about", "rotation", "represented", "x_axis", "y_axis", "z_axis", "translation_part",
    "is_finite", "is_rigid", "apply", "apply_vec", "is_regular", "inverse", "transformed_box", "finite_box",
)
FRAME = (
    "new", "from_axes", "origin", "x", "y", "z", "to_world", "dir_to_world", "to_local", "dir_to_local", "to_affine",
    "toward_first", "half_turn_about_x", "half_turn_about_y", "offset", "signed_axis_offsets", "turned", "transformed",
    "square_image",
)
FRAME2 = ("new", "from_axis", "moved_to", "origin", "x", "y")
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
    others={"rt_vectors": "proofs/vectors/src/lib.rt"},
    taken={("lib", "EFF_ZERO"): "rt_vectors"},
    functions={
        **{("lib", f"Affine::{n}"): "math" for n in MAP},
        ("lib", "<Affine as Default>::default"): "math",
        ("lib", "<Affine as core::ops::Mul>::mul"): "math",
        **{("lib", f"Frame::{n}"): "frame" for n in FRAME},
        **{("lib", f"Frame2::{n}"): "frame" for n in FRAME2},
        ("lib", "FrameError::kind"): "frame",
        ("lib", "FrameError::name"): "frame",
        ("lib", "Sense::reversed"): "frame",
        ("lib", "Sense::sign"): "frame",
        ("lib", "unit"): "frame",
        **{("lib", f"Affine::{n}"): "math" for n in REST},
        ("lib", "far_dot"): "math",
        **{("rt_certified", n): "certified" for n in CERTIFIED},
        ("lib", "far_dot"): "math",
        ("lib", "step_up"): "math",
        ("lib", "step_down"): "math",
        ("lib", "<Affine as TryFrom<[[f64; 4]; 4]>>::try_from"): "math",
        ("lib", "<[[f64; 4]; 4] as From<Affine>>::from"): "math",
        ("lib", "Frame::toward_y"): "frame",
        ("lib", "scaled_images"): "frame",
    },
    imports={
        "math": {**{n: "crate::vector3d" for n in ("Point3", "Vec3")}},
        "frame": {"fmt": "core", "ErrorKind": "crate::error", "Affine": "crate::math", "EFF_ZERO": "crate::math",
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
        " interval::{ Ivl, norm3_upper, round_up }; use ranges::Extent1d; use vectors::{ EFF_ZERO, FloatTests, Point2,"
        " Point3, UnitVec2, UnitVec3, Vec2, Vec3 }; type Real = MaybeNan<f64>; impl Affine {} impl Sense {} impl FrameError {}"
        " impl Frame {} impl Frame2 {}",
        "rt_certified": "use core::num::MaybeNan; use core::num::casts::FloatCast; use vectors::FloatTests;"
        " type Real = MaybeNan<f64>; impl Verdict {} impl Bounded {}",
    },
    structs={("lib", "Affine"): "math", ("lib", "Frame"): "frame", ("lib", "Frame2"): "frame", ("rt_certified", "Bounded"): "certified"},
    enums={("lib", "FrameError"): "frame", ("lib", "FrameAxis"): "frame", ("lib", "Sense"): "frame", ("rt_certified", "Verdict"): "certified"},
    consts={("lib", "OP_MAPS"): "math", ("lib", "Affine::IDENTITY"): "math", ("lib", "Frame::WORLD"): "frame", ("lib", "Frame2::WORLD"): "frame",
            ("lib", "IMAGE_SQUARE"): "frame", ("lib", "FRAME_LEAN"): "frame"},
    rattle_only={
        ("lib", "Unitizes"): "trait Unitizes: Copy { fn normalized(self) -> Option<UnitVec2>; }",
        ("lib", "<Vec2 as Unitizes>"): "impl Unitizes for Vec2 { fn normalized(self) -> Option<UnitVec2> { self.normalized() } }",
        ("lib", "InfiniteTest"): "trait InfiniteTest: Copy { fn is_infinite(self) -> bool; }",
        ("lib", "<f64 as InfiniteTest>"): "impl InfiniteTest for f64 { fn is_infinite(self) -> bool { self.abs() == INFINITY } }",
    },
    impls={("lib", "<Affine as Default>"): ("math", ()), ("lib", "<Affine as core::ops::Mul>"): ("math", ()),
           ("lib", "<Affine as TryFrom<[[f64; 4]; 4]>>"): ("math", ()), ("lib", "<[[f64; 4]; 4] as From<Affine>>"): ("math", ())},
    underived={("lib", "Sense"): ("Default",)},
    closures={("lib", "Frame::signed_axis_offsets"): ("component = |axis: UnitVec3| -> Option<Ivl>",),
              ("lib", "Affine::about"): ("shift = |f: Vec3| -> Vec3",),
              ("lib", "Affine::reflection"): ("column = |e: Vec3, ni: Real| -> Vec3",),
              ("lib", "Affine::is_regular"): ("fold(|b: Real, row| -> Real", "q = |c: &[Real; 3]| -> Real")},
    left_out={
        "frame": (
            "<FrameError as fmt::Display>",
            "<FrameError as std::error::Error>",
        ),
    },
    different={
        ("lib", "Affine::keeps_sizes"): ("math", "`flat_map(entries).all(one)` is one `all` in another here, and `sum` is a `fold`"),
        ("lib", "Affine::apply_axis"): ("math", "it calls `<Vec3 as AxisDirection>::canonical_axis_direction` of the crate, and no unit compares it with `Vec3::canonical_axis_direction`"),
    },
    helpers={
        ("lib", "const SIXTEEN"): "`Affine::keeps_sizes` uses it for `16.0`",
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
        "`math`: all items that are not of `Affine`",
        "the name of the operation in the errors of `Affine::rotation`",
        "`Affine::about` and `Affine::rotation`: that they keep the point has a rounding bound only for coordinates of at most `2^497`, and for `about` only for entries of at most `1 + 2^-40`; for larger coordinates the translation of `about` has a bound (`about_lands`, `specs/AboutFar.antt`), if the exact translation is at most `2^1023`",
        "`Frame::turned`: a bound between the old and the new z axis; that it gives a frame is proved for axes `x` and `z` within `2^-7` of unit and of square (`turn_exists`, `specs/TurnExists.antt`)",
        "`Frame::half_turn_about_x`: that the new y is the negated y is proved on exact numbers (`specs/PlacementLaws.antt`); on floats it is false for the signs of zeros (`half_turn_x_zero`, `specs/PlacementBounds.antt`)",
        "`Frame::transformed`: a map whose exact determinant is below `2^-12` of the cube of its largest entry can give `None`, and its sense can follow the rounding; for each other map `image_exists` (`specs/ImageExists.antt`) gives a frame and the right sense, if the largest entry is at least `2^-427` and the images are finite; `transformed_there` (`specs/ThinImages.antt`) gives a frame, but not the sense, where the scaled triple product is at least three times `EFF_ZERO`; between one and three times `EFF_ZERO` the scaled images can give a frame or not",
        "`Frame::transformed`: images whose largest coordinate is less than 1e-130 give no frame (`answer_least`, `specs/ImageScale.antt`); a map whose largest entry is between about 1e-130 and `2^-427` can give one or not",
        "`Frame::transformed`: that an infinite image always gives `None` is false, in two ways (`infinite_z_has_frame` and `infinite_multiple_has_frame`, `specs/ImageCases.antt`): an infinite image of z has a frame where `Frame::new` makes one from the images of x and y, and a positive multiple of the identity can have a frame with infinite images; an infinite origin, and an infinite image of x, y or z in the other cases, give `None` (`specs/ImageFinite.antt`)",
        "`Frame::square_image`: that an image of y that is almost square to z passes the test has a law (`square_image_passes`, `specs/ImageScale.antt`) where its largest coordinate is from `2^-511` to `2^509`, or where its length overflows; between these there is only `square_image_same`",
        "`Frame::transformed`: that x points along the exact image `X` and z along `X × Y` has a bound (`image_axes`, `specs/ImageAxes.antt`) under the conditions of `image_exists`, for a frame whose axes are square within `2^-48`; there is no bound for a frame whose axes are less square: a positive multiple of the identity keeps these axes",
        "`Frame::transformed`: there is no bound between the origin of the frame and the exact image of the origin for a general map; `apply_near` (`specs/Bounded.antt`) has one for a map that is almost rigid",
        "`Affine::mul`: each entry has a rounding bound (`mul_near`, `specs/Bounded.antt`); there is no bound for `apply` of a product against two calls of `apply`",
        "`Frame::to_local` before `Frame::to_world`: only on exact numbers; the other order has a rounding bound (`there_and_back`)",
        "the bounds of `specs/Bounded.antt` are for entries of at most `1 + 2^-40` and for a limited size of the coordinates",
    ),
)
