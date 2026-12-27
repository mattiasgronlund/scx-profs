"""The unit of `proofs/dense` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="dense",
    generic=True,
    rust={"dense": "crates/scx-num/src/dense.rs"},
    rattle={"lib": "proofs/dense/src/lib.rt"},
    functions={("lib", n): "dense" for n in ("affine_solutions", "least_squares", "triangular_factor", "columns_of", "reflect", "finite")},
    imports={"dense": {"Matrix": "crate::matrix"}},
    fixed={},
    not_proved=(
        "The rounding: the contracts give the formulas on floats, and the laws are for the same formulas on exact numbers",
        "`affine_solutions`: a finite result. A `Some` can have infinite numbers or NaNs for finite input",
        "`affine_solutions`: a bound for the miss in the scale of `A`. The bounds are for the scaled rows after the elimination",
        "`least_squares`, `triangular_factor`: the laws take an exact root of each sum of squares as a hypothesis",
    ),
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use matrix::Matrix; use vectors::FloatTests; type Real = MaybeNan<f64>;',
    },
)
