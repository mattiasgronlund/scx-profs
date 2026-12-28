"""The unit of `proofs/affine` for `compare.py`."""
from units import Unit

MAP = (
    "translation", "from_axes", "about", "rotation", "represented", "x_axis", "y_axis", "z_axis", "translation_part",
    "is_finite", "is_rigid", "apply", "apply_vec", "is_regular", "inverse", "inverse_wide", "transformed_box", "finite_box",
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
OPERATORS = ("Add", "Sub", "Mul", "Div")
CERTIFIED = ("gamma", "Verdict::and", "Verdict::is_yes", "Bounded::at_most", "Bounded::above")
# For `no_overflow`: the file and the name of the law, and the start of each reason
RANGE = ("specs/WideRange.antt", "no_overflow")
STEPS = "`Wide` is private, and only `Affine::inverse_wide` uses it. There the proof of the law keeps the exponent of each `Wide` between -2^20 and 2^20, for each map with entries of the type `f64`."

UNIT = Unit(
    name="affine",
    generic=True,
    rust={"math": "crates/scx-num/src/math.rs", "frame": "crates/scx-num/src/frame.rs",
          "certified": "crates/scx-num/src/certified.rs"},
    rattle={"lib": "proofs/affine/src/lib.rt", "rt_certified": "proofs/affine/src/certified.rt"},
    functions={
        **{("lib", f"Affine::{n}"): "math" for n in MAP},
        ("lib", "<Affine as Default>::default"): "math",
        ("lib", "<Affine as Mul>::mul"): "math",
        ("lib", "is_plain"): "math",
        ("lib", "rows_of_inverse"): "math",
        ("lib", "Wide::new"): "math",
        ("lib", "Wide::double_of_product"): "math",
        **{("lib", f"<Wide as {t}>::{t.lower()}"): "math" for t in OPERATORS},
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
    },
    imports={
        "math": {**{n: "crate::vector3d" for n in ("Point3", "Vec3")}, **{n: "core::ops" for n in OPERATORS}},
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
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::ops::{ Add, Div, Mul, Sub }; mod certified; use certified::{ Bounded,'
        " Verdict, gamma }; use dense::{ in_plain_range, unit_scale };"
        " use errors::{ ErrorKind, Invalid, NumError }; use extents::Extent3d; use"
        " interval::{ Ivl, norm3_upper, round_up }; use ranges::Extent1d; use square_vectors::square_and_even; use vectors::{ FloatTests, Point2,"
        " Point3, UnitVec2, UnitVec3, Vec2, Vec3 }; type Real = MaybeNan<f64>; impl Affine {} impl Wide {} impl Sense {} impl FrameError {}"
        " impl Frame {} impl Frame2 {}",
        "rt_certified": "use core::num::MaybeNan; use core::num::casts::FloatCast; use vectors::FloatTests;"
        " type Real = MaybeNan<f64>; impl Verdict {} impl Bounded {}",
    },
    structs={("lib", "Affine"): "math", ("lib", "Wide"): "math", ("lib", "Frame"): "frame", ("lib", "Frame2"): "frame", ("rt_certified", "Bounded"): "certified"},
    enums={("lib", "FrameError"): "frame", ("lib", "FrameAxis"): "frame", ("lib", "Sense"): "frame", ("rt_certified", "Verdict"): "certified"},
    consts={("lib", "OP_MAPS"): "math", ("lib", "Affine::IDENTITY"): "math", ("lib", "Frame::WORLD"): "frame", ("lib", "Frame2::WORLD"): "frame",
            ("lib", "IMAGE_SQUARE"): "frame", ("lib", "FRAME_LEAN"): "frame"},
    rattle_only={
        ("lib", "Unitizes"): "trait Unitizes: Copy { fn normalized(self) -> Option<UnitVec2>; }",
        ("lib", "<Vec2 as Unitizes>"): "impl Unitizes for Vec2 { fn normalized(self) -> Option<UnitVec2> { self.normalized() } }",
        ("lib", "InfiniteTest"): "trait InfiniteTest: Copy { fn is_infinite(self) -> bool; }",
        ("lib", "<f64 as InfiniteTest>"): "impl InfiniteTest for f64 { fn is_infinite(self) -> bool { self.abs() == INFINITY } }",
    },
    impls={("lib", "<Affine as Default>"): ("math", ()), ("lib", "<Affine as Mul>"): ("math", ()),
           **{("lib", f"<Wide as {t}>"): ("math", ()) for t in OPERATORS},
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
        ("lib", "impl for <Vec3 as AxisDirection>"): "`Affine::apply_axis` uses it for `Vec3::canonical_axis_direction`",
        ("lib", "fn <Vec3 as AxisDirection>::canonical_axis_direction"): "`Affine::apply_axis` uses it for `Vec3::canonical_axis_direction`",
        ("lib", "trait AxisDirection"): "`Affine::apply_axis` uses it for `Vec3::canonical_axis_direction`",
        ("lib", "const TURN_ROUNDINGS"): "`Affine::keeps_sizes` uses it. It has the value `MaybeNan::new(4.0 * f64::EPSILON)`",
    },
    complete=("frame",),
    # `no_overflow` says that the formulas with 32 bits give the same rows as the formulas with whole numbers, for each map with entries of the type `f64`.
    # That each sum is in range is in the steps of its proof, and not in its text: for each step there is a bound of the exponents (`Agree`, `Within`).
    no_overflow={
        ("lib", "Wide::new"): (*RANGE, ("e + k",), f"{STEPS} `new_agrees` has the sum, for the numbers `Wide::new(x, 0)` of the entries, for `Wide::new(1.0, 0)`, and for the result of each operator"),
        ("lib", "Wide::double_of_product"): (*RANGE, ("self.e + o.e",), f"{STEPS} `double_agrees` has the sum, for the nine products of a cofactor with one over the determinant"),
        ("lib", "<Wide as Add>::add"): (*RANGE, ("x.e - e",), f"{STEPS} `lined_same` has the difference for the two terms, for the sums of the determinant and, with `difference_agrees`, for the differences of the cofactors (`Sub` calls `Add`)"),
        ("lib", "<Wide as Mul>::mul"): (*RANGE, ("self.e + o.e",), f"{STEPS} `product_agrees` has the sum, for the products of the cofactors and of the determinant"),
        ("lib", "<Wide as Div>::div"): (*RANGE, ("self.e - o.e",), f"{STEPS} `quotient_agrees` has the difference, for the one division: one over the determinant"),
    },
    not_proved=(
        "`math`: all items that are not of `Affine`",
        "the name of the operation in the errors of `Affine::rotation`",
        "`Affine::about` and `Affine::rotation`: that they keep the point has a rounding bound only for coordinates of at most `2^497`, and for `about` only for entries of at most `1 + 2^-40`; for larger coordinates the translation of `about` has a bound (`about_lands`, `specs/AboutFar.antt`), if the exact translation is at most `2^1023`",
        "`Frame::turned`: a bound between the old and the new z axis; that it gives a frame is proved for axes `x` and `z` within `2^-7` of unit and of square (`turn_exists`, `specs/TurnExists.antt`)",
        "`Frame::half_turn_about_x`: that the new y is the negated y is proved on exact numbers (`specs/PlacementLaws.antt`); on floats it is false for the signs of zeros (`half_turn_x_zero`, `specs/PlacementBounds.antt`)",
        "`Frame::transformed`: a similarity with a very large or a very small scale, and a map such as a shear with a scale below about 1e-6, can give `None`; `image_exists` (`specs/ImageExists.antt`) gives a range of scales and a condition on the map that always give a frame, and it is not the largest range",
        "`Affine::mul`: each entry has a rounding bound (`mul_near`, `specs/Bounded.antt`); there is no bound for `apply` of a product against two calls of `apply`",
        "`Frame::to_local` before `Frame::to_world`: only on exact numbers; the other order has a rounding bound (`there_and_back`)",
        "the bounds of `specs/Bounded.antt` are for entries of at most `1 + 2^-40` and for a limited size of the coordinates",
        "`Affine::inverse`: the nine entries and the translation have an error limit for each result (`inverse_limit` and `shift_limit`, `specs/InverseLimit.antt`), but for a map that is nearly flat this limit can be larger than the entry; the verdict `Yes` of `is_regular` gives only that the exact determinant is more than `7/5 * 2^-53` of the sum of the sizes of its terms (`regular_far`, `specs/RegularMap.antt`), it does not give `6 * 2^-53` (`flat_below`, `specs/InverseExamples.antt`), and the largest constant that is true is not known",
        "`Affine::inverse`: the comment says that the inverse keeps the bits of plain doubles where every number on the way is 0 or normal in them; this is false where a product goes down to 0 in plain doubles, and `same_rows` (`specs/WideSame.antt`) proves it where the exact result of each operation is 0 or normal",
    ),
)
