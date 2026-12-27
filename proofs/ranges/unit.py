# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `ranges`."""
from units import Unit

EXTENT = (
    "new point spanning from_ordered with_min with_max negated translated min max mid length max_dimension clamp_value"
    " evaluate union moved_out expanded shrunk scaled are_disjoint contains_value classify_point periodic_wrap"
    " hull t_left_eval snap_value distance_from intersect expanded_relative inversion are_equal are_equal_bounds"
    " is_contained_by is_value_on_boundary is_degenerate are_same are_disjoint_periodic intersect_periodic"
    " clamp_periodic_value contains_periodic_value is_closed is_value_on_periodic_boundary"
).split()

UNIT = Unit(
    name="ranges",
    generic=True,
    rust={
        "extent1d": "crates/scx-num/src/extent1d.rs",
        "domain": "crates/scx-num/src/domain.rs",
        "tol": "crates/scx-num/src/tol.rs",
        "math": "crates/scx-num/src/math.rs",
    },
    rattle={"lib": "proofs/ranges/src/lib.rt"},
    functions={
        **{("lib", f"Extent1d::{n}"): "extent1d" for n in EXTENT},
        **{("lib", f"Hull1d::{n}"): "extent1d" for n in ("add", "add_extent", "union", "finish")},
        ("lib", "<Hull1d as Default>::default"): "extent1d",
        ("lib", "Inversion::is_success"): "extent1d",
        ("lib", "wrap"): "extent1d",
        ("lib", "ordered"): "extent1d",
        ("lib", "Reach::new"): "domain",
        ("lib", "Reach::get"): "domain",
        ("lib", "Clamp::half_width"): "domain",
        ("lib", "sqrt_down"): "domain",
        **{("lib", f"ParamDomain::{n}"): "domain" for n in ("periodic", "at_least", "at_most", "holds", "period", "working")},
        **{
            ("lib", n): "tol"
            for n in ("in_tol", "is_zero", "is_zero_squared", "is_zero_to_tol", "are_same", "are_same_to_tol", "scaled_zero")
        },
        ("lib", "<f64 as ScaledZero>::scaled_zero"): "tol",
        ("lib", "<Extent1d as ScaledZero>::scaled_zero"): "tol",
    },
    imports={
        "extent1d": {
            **{n: "crate::math" for n in ("EFF_ZERO", "EFF_ZERO_DEG")},
            **{n: "crate::error" for n in ("Invalid", "NumError", "Result")},
            **{n: "crate::tol" for n in ("are_same", "are_same_to_tol")},
        },
        "domain": {"Extent1d": "crate::extent1d"},
        "tol": {"EFF_ZERO": "crate::math", "EFF_ZERO_SQ": "crate::math", "Extent1d": "crate::extent1d"},
    },
    known={
        "domain": {
            "EPS_REL": "crate::consts",
            "Extent2d": "crate::extent2d",
            "Extent3d": "crate::extent3d",
            "Ivl": "crate::interval",
            "Point2": "crate::vector2d",
            "Point3": "crate::math",
        },
        "tol": {
            **{n: "crate::math" for n in ("EFF_ZERO_PARAM", "EFF_ZERO_RAD", "EFF_ZERO_SQRT", "Vec3")},
            **{n: "crate::units" for n in ("Accuracy", "Length", "ParamTol", "Resolution", "coincident")},
            "Extent3d": "crate::extent3d",
            "Vec2": "crate::vector2d",
            "gamma": "crate::certified",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan;'
        " use errors::{Invalid, NumError, NumFailure, Result};"
        " ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>; impl Inversion {} impl Hull1d {} impl Extent1d {} impl Reach {} impl Clamp {} impl ParamDomain {}",
    },
    structs={
        **{("lib", n): "extent1d" for n in ("Inversion", "PeriodicContainment")},
        ("lib", "Extent1d"): "extent1d", ("lib", "Hull1d"): "extent1d", ("lib", "Reach"): "domain"},
    enums={("lib", "ExtentPointType"): "extent1d", ("lib", "AtSeam"): "extent1d", ("lib", "Clamp"): "domain", ("lib", "ParamDomain"): "domain"},
    consts={
        ("lib", "Hull1d::EMPTY"): "extent1d",
        ("lib", "Clamp::SAMPLE_HALF_WIDTH"): "domain",
        **{("lib", n): "math" for n in ("EFF_ZERO_SQRT", "EFF_ZERO_DEG", "BIG_DOUBLE")},
    },
    traits={("lib", "ScaledZero"): ("tol", ("scaled_zero",), ())},
    impls={("lib", "<Hull1d as Default>"): ("extent1d", ()), ("lib", "<f64 as ScaledZero>"): ("tol", ()), ("lib", "<Extent1d as ScaledZero>"): ("tol", ())},
    unlike={
        ("lib", "impl for <Hull1d as FromIterator<f64>>"): (
            "extent1d",
            "it is the `impl` of rule 73, but that rule needs the names `p` and `points`, and Rust has `v` and `values` here",
        ),
    },
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; fn clamp(self, min: Self, max: Self) -> Self; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
        " fn clamp(self, min: Self, max: Self) -> Self"
        " { if self < min { min } else if self > max { max } else { self } } }",
    },
    left_out={
        "math": ("struct Fe",),

        "tol": ("<Extent3d as ScaledZero>", "<Vec2 as ScaledZero>", "<Vec3 as ScaledZero>"),
    },
    partial=(("lib", "scaled_zero"), ("lib", "Extent1d::hull")),
    closures={("lib", "ParamDomain::working"): ("sat = |x: Real| -> Real",), ("lib", "Extent1d::intersect_periodic"): ("piece = |a: Real, b: Real| -> Result<Self>",)},
    not_proved=(
        "`Extent1d::periodic_wrap`: that the result is in the interval is false by the rounding for a value outside it; `specs/Turns.antt` has the margin, for sizes of at most 2^50 periods. Nothing is proved past that, or for a period that overflows",
        "`Extent1d::evaluate`: nothing for a length that overflows",
    ),
)
