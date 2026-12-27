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
        "`affine_solutions`: the numbers of the elimination. The contract gives only the sizes, and a wrong sign in `x -= f * p` passes",
        "`affine_solutions`: the cause of `None`, and that no read fails",
        "`affine_solutions`: on exact numbers, the solutions solve the equations",
        "`least_squares`, `triangular_factor`: on exact numbers, the result of all the reflections. The law is for one reflection",
    ),
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use matrix::Matrix; use vectors::FloatTests; type Real = MaybeNan<f64>;',
    },
)
