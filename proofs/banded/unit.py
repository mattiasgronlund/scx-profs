"""The unit of `proofs/banded` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="banded",
    generic=True,
    rust={"banded": "crates/scx-num/src/banded.rs"},
    rattle={"lib": "proofs/banded/src/lib.rt"},
    functions={("lib", n): "banded" for n in ("solve_banded", "solve_banded_many", "BandedError::kind", "BandedError::name")},
    enums={("lib", "BandedError"): "banded"},
    imports={"banded": {"fmt": "core", "ErrorKind": "crate::error"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use errors::ErrorKind; type Real = MaybeNan<f64>;',
    },
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    closures={("lib", "solve_banded_many"): ("cell = |i: usize, j: usize| -> usize",)},
    left_out={"banded": ("<BandedError as fmt::Display>", "<BandedError as std::error::Error>")},
    # It can panic for `2^64 <= right.len() * N`, which no slice has.
    partial=(("lib", "solve_banded_many"),),
    complete=("banded",),
)
