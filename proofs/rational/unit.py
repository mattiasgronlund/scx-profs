# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `rational`."""
from units import Unit

LIMBS = (
    "try_vec", "carrying_add", "borrowing_sub", "trimmed", "cmp_limbs", "sub_in_place", "shr_in_place",
    "trailing_zeros", "gcd_small", "big", "scale_by_pow2",
)
BIG = (
    "zero", "one", "is_zero", "is_one", "of", "bit_len", "trailing_zeros", "shr_bits", "cmp_val",

)
RATIONAL = (
    "zero", "one", "from_u128", "from_f64", "is_zero", "signum", "negated", "abs",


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
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::num::MaybeNan; use'
        " core::num::casts::FloatCast; type Real = MaybeNan<f64>; impl BigUint {} impl Rational {}",
    },
    structs={("lib", "Rational"): "rational"},
    enums={("lib", "Refusal"): "rational", ("lib", "BigUint"): "rational"},
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    left_out={"rational": ("<Refusal as core::fmt::Display>", "<Refusal as std::error::Error>")},
    different={
        ("lib", "split"): ("rational", "`% 2^64` before the cast stands for the cast alone, which gives the same"),
        ("lib", "BigUint::to_f64_with_shift"): ("rational", "`% 2^64` before the cast stands for the cast alone, which gives the same"),
        ("lib", "BigUint::limbs"): ("rational", "it is the same, and it calls `split`"),
        ("lib", "BigUint::mul"): ("rational", "it is the same, and it calls `split`"),
        ("lib", "BigUint::div_exact"): ("rational", "it is the same, and it calls `split`"),
        ("lib", "Rational::to_f64_approx"): ("rational", "it is the same, and it calls `BigUint::to_f64_with_shift`"),
        ("lib", "BigUint::shl_bits"): ("rational", "it is the same, and it calls `BigUint::limbs`"),
        ("lib", "BigUint::add"): ("rational", "it is the same, and it calls `BigUint::limbs`"),
        ("lib", "BigUint::sub"): ("rational", "it is the same, and it calls `BigUint::limbs`"),
        ("lib", "BigUint::gcd_odd"): ("rational", "it is the same, and it calls `BigUint::limbs`"),
        ("lib", "Rational::canonicalize"): ("rational", "it is the same, and it calls `BigUint::div_exact`"),
        ("lib", "Rational::mul_opt"): ("rational", "it is the same, and it calls `BigUint::mul`"),
        ("lib", "Rational::add_opt"): ("rational", "it is the same, and it calls `BigUint::mul`"),
        ("lib", "Rational::cmp_opt"): ("rational", "it is the same, and it calls `BigUint::mul`"),
        ("lib", "Rational::try_mul"): ("rational", "it is the same, and it calls `Rational::mul_opt`"),
        ("lib", "Rational::try_add"): ("rational", "it is the same, and it calls `Rational::add_opt`"),
        ("lib", "Rational::try_cmp"): ("rational", "it is the same, and it calls `Rational::cmp_opt`"),
        ("lib", "Rational::checked_add"): ("rational", "it is the same, and it calls `Rational::add_opt`"),
        ("lib", "Rational::checked_sub"): ("rational", "it is the same, and it calls `Rational::add_opt`"),
        ("lib", "Rational::checked_mul"): ("rational", "it is the same, and it calls `Rational::mul_opt`"),
        ("lib", "Rational::checked_cmp"): ("rational", "it is the same, and it calls `Rational::cmp_opt`"),
        ("lib", "Rational::try_div"): ("rational", "it is the same, and it calls `Rational::try_mul`"),
        ("lib", "Rational::try_sub"): ("rational", "it is the same, and it calls `Rational::try_add`"),
        ("lib", "Rational::checked_div"): ("rational", "it is the same, and it calls `Rational::try_div`"),
    },
    consts={
        ("lib", "MAX_BITS"): "rational",
    },
    complete=("rational",),
    not_proved=("the text of `Refusal` for a reader (`Display`)",),
)
