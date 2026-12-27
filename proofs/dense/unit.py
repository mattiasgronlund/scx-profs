"""The unit of `proofs/dense` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="dense",
    generic=True,
    rust={"dense": "crates/scx-num/src/dense.rs"},
    rattle={"lib": "proofs/dense/src/lib.rt"},
    functions={("lib", n): "dense" for n in ("reflect", "finite", "columns_of", "least_squares", "in_plain_range", "unit_scale")},
    imports={"dense": {"Matrix": "crate::matrix", "fits": "crate::limits"}},
    fixed={},
    different={
        ("lib", "affine_solutions"): ("dense", "the function `solved` of the crate stands for the closure `solved`"),
        ("lib", "triangular_factor"): ("dense", "ranges of slices (`get_mut(i + 1..)`, `get(i + 1..)`) stand for `skip(i + 1)`"),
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
        "`affine_solutions`: when it gives `None` for a sound input. The contract of `errors::fits` does not give the size of an"
        " `f64`, only that there is one of one byte or more. So the clause `TooLarge` is true for each matrix with a column, and"
        " the contract also accepts a function that always gives `None`. For `Some`, the contract gives all numbers",
        "`affine_solutions`: which finite input with a solution in the range gives `None` because a step leaves the range",
        "`affine_solutions`: a bound for the miss in the scale of `A`. The bounds are for the scaled rows after the elimination",
        "`least_squares`, `triangular_factor`: the laws take an exact root of each sum of squares as a hypothesis",
    ),
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use errors::limits::fits; use matrix::Matrix; use vectors::FloatTests; type Real = MaybeNan<f64>;',
    },
)
