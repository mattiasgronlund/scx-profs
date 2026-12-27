# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `ordered_solve`."""
from units import Unit

_METHODS = {
    "Band": ("new", "index", "get", "solve", "factor_rows", "substitute"),
    "Normal": ("new", "blocks", ),
    "BlockNormal": ("new", "add", ),
    "SolveError": ("kind", "name"),
}

UNIT = Unit(
    name="ordered_solve",
    generic=True,
    rust={"ordered_solve": "crates/scx-num/src/ordered_solve.rs"},
    rattle={"lib": "proofs/ordered_solve/src/lib.rt"},
    functions={
        **{("lib", n): "ordered_solve" for n in ("dimension", "filled", )},
        **{("lib", f"{owner}::{n}"): "ordered_solve" for owner, names in _METHODS.items() for n in names},
    },
    imports={"ordered_solve": {"ErrorKind": "crate::error", "BTreeMap": "std::collections"}},
    known={"ordered_solve": {"fmt": "core"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use std::collections::BTreeMap; use'
        " errors::ErrorKind; use vectors::FloatTests; type Real = MaybeNan<f64>; impl Band {} impl Normal {}"
        " impl BlockNormal {} impl SolveError {}",
    },
    structs={("lib", n): "ordered_solve" for n in ("Band", "Normal", "BlockNormal")},
    enums={("lib", n): "ordered_solve" for n in ("Storage", "SolveError")},
    types={("lib", n): "ordered_solve" for n in ("Result", "SolvedPart")},
    left_out={
        "ordered_solve": ("<SolveError as fmt::Display>", "<SolveError as std::error::Error>"),
    },
    different={
        ("lib", "cholesky"): ("ordered_solve", "`f64::from_bits(x.to_bits())` is around the parameter and the result of `fmath::powi`"),
        ("lib", "Band::add"): ("ordered_solve", "a `match` stands for `and_then`, and an `if` in an `if` for `&&` with `let`"),
        ("lib", "Normal::add"): ("ordered_solve", "a `match` stands for `and_then`"),
        ("lib", "BlockNormal::solve"): ("ordered_solve", "`if let` stands for `into_iter().flatten()` of an `Option`, and a `fold` from `-0.0` for `sum`"),
        ("lib", "Normal::solve"): ("ordered_solve", "it is the same, and it calls `cholesky`"),
    },
    helpers={
        ("lib", "const NEG_ZERO"): "a name for `- 0.0`: only a function of `different` uses it",
    },
    consts={
        ("lib", "MAX_SHARED_UNKNOWNS"): "ordered_solve",
    },
    complete=("ordered_solve",),
    not_proved=(
        "The `Display` and `Debug` impls and the tests have no copy.",
        "`BlockNormal::solve`: the contract gives the formulas of the elimination, the shared system and the back"
        " substitution on doubles, with the places that the code has. It does not say what the place of a coordinate in"
        " its patch is: Rattle does not tell that `interior` stays the same when `and_then` drops its closure.",
        "`specs/Exact.antt` has the law of the elimination on exact numbers. No law connects it to the formulas of"
        " `specs/Blocks.antt`: that the answer solves the system of the entries is not proved.",
        "The laws on exact numbers use the formulas of the contracts. There is no limit for the rounding error.",
    ),
)
