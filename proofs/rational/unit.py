# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `rational`."""
from units import Unit

LIMBS = (
    "try_vec", "split", "carrying_add", "borrowing_sub", "trimmed", "cmp_limbs", "sub_in_place", "shr_in_place",
    "trailing_zeros", "gcd_small", "big", "scale_by_pow2",
)
BIG = (
    "zero", "one", "is_zero", "is_one", "of", "limbs", "bit_len", "trailing_zeros", "shl_bits", "shr_bits", "cmp_val",
    "add", "sub", "mul", "div_exact", "gcd_odd", "to_f64_with_shift",
)
RATIONAL = (
    "zero", "one", "from_u128", "from_f64", "is_zero", "signum", "negated", "abs", "canonicalize", "try_mul", "mul_opt",
    "try_div", "try_add", "add_opt", "try_sub", "try_cmp", "cmp_opt", "checked_add", "checked_sub", "checked_mul",
    "checked_div", "checked_cmp", "to_f64_approx",
)

UNIT = Unit(
    name="rational",
    generic=True,
    rust={"rational": "crates/scx-num/src/rational.rs"},
    rattle={"lib": "proofs/rational/src/lib.rt"},
    functions={
        **{("lib", n): "rational" for n in LIMBS},
        **{("lib", f"BigUint::{n}"): "rational" for n in BIG},
        **{("lib", f"Rational::{n}"): "rational" for n in RATIONAL},
    },
    imports={"rational": {"Ordering": "core::cmp"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::num::MaybeNan;'
        " use core::num::casts::FloatCast; type Real = MaybeNan<f64>;",
    },
    structs={("lib", "Rational"): "rational"},
    enums={("lib", "Refusal"): "rational", ("lib", "BigUint"): "rational"},
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    left_out={"rational": ("<Refusal as core::fmt::Display>", "<Refusal as std::error::Error>")},
    complete=("rational",),
    not_proved=("the text of `Refusal` for a reader (`Display`)",),
)
