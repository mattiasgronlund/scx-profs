"""The unit of `proofs/dense` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="dense",
    generic=True,
    rust={"dense": "crates/scx-num/src/dense.rs"},
    rattle={"lib": "proofs/dense/src/lib.rt"},
    functions={("lib", n): "dense" for n in ("reflect", "finite")},
    imports={"dense": {"Matrix": "crate::matrix", "fits": "crate::limits", "scale_by_pow2": "crate::rational"}},
    fixed={},
    different={
        ("lib", "affine_solutions"): ("dense", "the function `solved` of the crate stands for the closure `solved`"),
        ("lib", "triangular_factor"): ("dense", "ranges of slices (`get_mut(i + 1..)`, `get(i + 1..)`) stand for `skip(i + 1)`"),
        ("lib", "columns_of"): ("dense", "a `for` loop with `push` stands for `map(..).collect()`"),
        ("lib", "least_squares"): ("dense", "it is the same, and it calls `columns_of`"),
    },
    signatures=(("lib", "affine_solutions"),),
    unlike={("lib", "struct AffineSolutions"): ("dense", "Rust derives `Clone` and `PartialEq` for it, and Rattle does not")},
    helpers={
        ("lib", "const ONE"): "the functions of `different` use it for `1.0`",
        ("lib", "fn scaled"): "it is a part of `affine_solutions`, which is one function in Rust",
        ("lib", "fn pivot_place"): "it is a part of `affine_solutions`, which is one function in Rust",
        ("lib", "fn exchange"): "it is a part of `affine_solutions`, which is one function in Rust",
        ("lib", "fn eliminate"): "it is a part of `affine_solutions`, which is one function in Rust",
        ("lib", "fn solved"): "it is a part of `affine_solutions`, which is one function in Rust",
    },
    consts={
        ("lib", "PIVOT_FLOOR"): "dense",
    },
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
