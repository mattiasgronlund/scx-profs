"""The unit of `proofs/regularized` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="regularized",
    generic=True,
    rust={"regularized": "crates/scx-num/src/regularized.rs"},
    rattle={"lib": "proofs/regularized/src/lib.rt"},
    functions={("lib", n): "regularized" for n in ("dot", "RegularizedError::kind", "RegularizedError::name")},
    enums={("lib", "RegularizedError"): "regularized"},
    imports={"regularized": {"fmt": "core", "ErrorKind": "crate::error"}},
    fixed={},
    different={
        ("lib", "damped_least_squares"): ("regularized", "one `any` for each list stands for `chain(..).flatten()`"),
    },
    consts={
        ("lib", "MAX_COLUMNS"): "regularized",
        ("lib", "MAX_ROWS"): "regularized",
        ("lib", "PIVOT_FLOOR"): "regularized",
    },
    helpers={
        ("lib", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
        ("lib", "const NAN"): "a name for `MaybeNan :: new ( f64 :: NAN )`: only a function of `different` uses it",
    },
    not_proved=(
        "The rounding: the contract gives the formulas on floats, and the laws are for the same formulas on exact numbers",
        "the laws take an exact root of each pivot, and no pivot that is zero, as a hypothesis",
    ),
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use errors::ErrorKind; type Real ='
        " MaybeNan<f64>; impl RegularizedError {}",
    },
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    left_out={"regularized": ("<RegularizedError as fmt::Display>", "<RegularizedError as std::error::Error>")},
    complete=("regularized",),
)
