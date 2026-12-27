"""The text comparison of `crates/scx-algo/src/bernstein.rs`."""

from units import Unit

POLY = (
    "new", "new_wide", "new_within", "constant", "degrees", "coefficients", "rows", "min_coefficient",
    "max_coefficient", "max_abs_coefficient", "scale", "deriv_u", "deriv_v", "transpose_uv", "flip_v",
    "one_minus_v", "div_v1", "transpose", "eval", "split_v", "split_u", "restrict", "nonneg",
)  # fmt: skip
BOUNDED = (
    "exact", "is_finite", "mul_bounded", "scale", "deriv_u", "deriv_v", "halving_error", "transpose_uv", "flip_v",
    "div_v1", "nonneg", "halves_u", "quarter",
)  # fmt: skip
PLAIN = (
    "pascal_rows", "pascal", "pascal_wide", "binomial", "tabled", "binomials", "product_rounding", "rounded_up",
    "invalid", "eval_1d", "push_new", "bernstein_halves", "bisect", "bernstein_roots", "roots_in", "simple_root",
    "newton_root", "polygon_crossing", "value_and_slope", "nonneg", "halve_rows", "halve_columns",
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
        ("rt_error", "NumError::invalid_input"): "error",
    },
    structs={("lib", "Bernstein2"): "bernstein", ("lib", "Bounded"): "bernstein",
             ("lib", "RootLimits"): "bernstein", ("lib", "Roots"): "bernstein"},
    enums={("lib", "Half"): "bernstein", ("lib", "Nonneg"): "bernstein"},
    imports={},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] mod error; use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use error::{Invalid, NumError, Result}; type Real = MaybeNan<f64>;",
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
