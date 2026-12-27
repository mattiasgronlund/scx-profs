"""The unit of `proofs/banded` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="banded",
    generic=True,
    rust={"banded": "crates/scx-num/src/banded.rs"},
    rattle={"lib": "proofs/banded/src/lib.rt"},
    functions={("lib", n): "banded" for n in ("BandedError::kind", "BandedError::name")},
    enums={("lib", "BandedError"): "banded"},
    imports={"banded": {"fmt": "core", "ErrorKind": "crate::error"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use errors::ErrorKind; type Real ='
        " MaybeNan<f64>; impl BandedError {}",
    },
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    closures={("lib", "solve_banded_many"): ("cell = |i: usize, j: usize| -> usize",)},
    left_out={"banded": ("<BandedError as fmt::Display>", "<BandedError as std::error::Error>")},
    # It can panic for `2^64 <= right.len() * N`, which no slice has.
    partial=(("lib", "solve_banded_many"),),
    different={
        ("lib", "solve_banded"): ("banded", "the function `into_flattened` stands for `Vec::into_flattened`"),
        ("lib", "solve_banded_many"): ("banded", "a `for` loop that keeps the largest value stands for `filter_map(..).fold(0.0, ..)`"),
    },
    helpers={
        ("lib", "const ZERO"): "`solve_banded_many` uses it for `0.0`",
        ("lib", "const NAN"): "the functions of `different` use it for `f64::NAN`",
        ("lib", "fn into_flattened"): "`solve_banded` uses it in place of `Vec::into_flattened`",
    },
    complete=("banded",),
)
