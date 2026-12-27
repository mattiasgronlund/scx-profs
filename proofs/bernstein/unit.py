"""The text comparison of `crates/scx-algo/src/bernstein.rs`."""

from units import Unit

POLY = (
    "new", "new_wide", "new_within", "constant", "degrees", "coefficients", "rows", "min_coefficient",
    "max_coefficient", "max_abs_coefficient", "scale", "deriv_u", "deriv_v", "transpose_uv", "flip_v",
    "one_minus_v", "div_v1", "transpose", "eval", "split_v", "split_u", "restrict", "nonneg",
    "mul", "mul_wide", "mul_coefficient", "mul_within", "bicubic", "elevate", "elevate_wide", "elevate_within",
    "add_scaled", "raised", "add", "sub", "det3", "det4_minors", "det4_along",
)  # fmt: skip
BOUNDED = (
    "exact", "is_finite", "mul_bounded", "scale", "deriv_u", "deriv_v", "halving_error", "transpose_uv", "flip_v",
    "div_v1",
    "mul", "mul_wide", "add_scaled", "plus_scaled", "sub", "add", "det3", "det4_minors", "det4_along",
    "nonneg", "halves_u", "quarter",
)  # fmt: skip
ALGEBRA = (
    "mul", "add", "sub", "add_scaled", "constant", "deriv_u", "deriv_v", "scale", "transpose_uv", "flip_v", "div_v1",
)  # fmt: skip
POLY3 = (
    "new", "map", "dot", "cross", "sub", "mul_each", "deriv_u", "deriv_v", "add", "scale", "flip_v", "transpose_uv",
    "div_v1",
)  # fmt: skip
BERNSTEIN3 = ("restrict", "eval")
BOUNDED3 = ("unbounded", "dot_wide", "cross_wide")
PLAIN = (
    "pascal_rows", "pascal", "pascal_wide", "binomial", "tabled", "binomials", "product_rounding", "rounded_up",
    "invalid", "eval_1d", "push_new", "bernstein_halves", "bisect", "bernstein_roots", "roots_in", "simple_root",
    "newton_root", "polygon_crossing", "value_and_slope", "nonneg", "halve_rows", "halve_columns",
    "accumulate", "accumulate_any", "bicubic_product", "det3", "det4_minors", "det4_along",
)  # fmt: skip

UNIT = Unit(
    name="bernstein",
    generic=True,
    rust={
        "bernstein": "crates/scx-algo/src/bernstein.rs",
        "certified": "crates/scx-num/src/certified.rs",
        "error": "crates/scx-num/src/error.rs",
    },
    rattle={"lib": "proofs/bernstein/src/lib.rt", "rt_error": "proofs/bernstein/src/error.rt"},
    functions={
        ("lib", "gamma"): "certified",
        **{("lib", n): "bernstein" for n in PLAIN},
        **{("lib", f"Bernstein2::{n}"): "bernstein" for n in POLY},
        ("lib", "Half::range"): "bernstein",
        **{("lib", f"Bounded::{n}"): "bernstein" for n in BOUNDED},
        **{("lib", f"Poly3::{n}"): "bernstein" for n in POLY3},
        **{("lib", f"Bernstein3::{n}"): "bernstein" for n in BERNSTEIN3},
        **{("lib", f"Bounded3::{n}"): "bernstein" for n in BOUNDED3},
        **{("lib", f"<{t} as Algebra>::{n}"): "bernstein" for t in ("Bernstein2", "Bounded") for n in ALGEBRA},
        ("rt_error", "NumError::invalid_input"): "error",
    },
    structs={("lib", "Bernstein2"): "bernstein", ("lib", "Bounded"): "bernstein",
             ("lib", "RootLimits"): "bernstein", ("lib", "Roots"): "bernstein", ("lib", "Poly3"): "bernstein"},
    types={("lib", "Bernstein3"): "bernstein", ("lib", "Bounded3"): "bernstein"},
    enums={("lib", "Half"): "bernstein", ("lib", "Nonneg"): "bernstein"},
    traits={("lib", "Algebra"): ("bernstein", ALGEBRA, ("Sized",))},
    impls={("lib", f"<{t} as Algebra>"): ("bernstein", ()) for t in ("Bernstein2", "Bounded")},
    left_out={"bernstein": ("<RootLimits as Default>",)},
    closures={
        ("lib", "pascal_rows"): ("map(|w| -> Real",),
        ("lib", "bernstein_halves"): ("map(|w| -> Real",),
        ("lib", "Bernstein2::deriv_v"): ("map(|w| -> Real",),
        ("lib", "Bernstein2::eval"): ("map(|r| -> Real",),
        ("lib", "Bernstein2::mul_within"): ("scaled = |f: &Self| -> Vec<Real>",),
    },
    imports={},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] mod error; use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use error::{Invalid, NumError, Result}; use std::borrow::Cow; use vectors::Vec3; type Real = MaybeNan<f64>;",
    },
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; fn next_up(self) -> Self;"
        " fn next_down(self) -> Self; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
        " fn next_up(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) }"
        " fn next_down(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_down()) } }",
    },
    part=True,
)
