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
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use matrix::Matrix; use vectors::FloatTests; type Real = MaybeNan<f64>;',
    },
)
