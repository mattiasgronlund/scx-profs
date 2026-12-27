# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `ordered_solve`."""
from units import Unit

_METHODS = {
    "Band": ("new", "index", "get", "add", "solve", "factor_rows", "substitute"),
    "Normal": ("new", "blocks", "add", "solve"),
    "BlockNormal": ("new", "add", "solve"),
    "SolveError": ("kind", "name"),
}

UNIT = Unit(
    name="ordered_solve",
    generic=True,
    rust={"ordered_solve": "crates/scx-num/src/ordered_solve.rs"},
    rattle={"lib": "proofs/ordered_solve/src/lib.rt"},
    functions={
        **{("lib", n): "ordered_solve" for n in ("dimension", "filled", "cholesky")},
        **{("lib", f"{owner}::{n}"): "ordered_solve" for owner, names in _METHODS.items() for n in names},
    },
    imports={"ordered_solve": {"ErrorKind": "crate::error", "BTreeMap": "std::collections"}},
    known={"ordered_solve": {"fmt": "core"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use std::collections::BTreeMap;'
        " use errors::ErrorKind; use vectors::FloatTests; type Real = MaybeNan<f64>;",
    },
    structs={("lib", n): "ordered_solve" for n in ("Band", "Normal", "BlockNormal")},
    enums={("lib", n): "ordered_solve" for n in ("Storage", "SolveError")},
    types={("lib", n): "ordered_solve" for n in ("Result", "SolvedPart")},
    left_out={
        "ordered_solve": ("<SolveError as fmt::Display>", "<SolveError as std::error::Error>"),
    },
    complete=("ordered_solve",),
    not_proved=(
        "The `Display` and `Debug` impls and the tests have no copy.",
        "`BlockNormal::solve`: the contract gives the sizes and finite numbers, not that the answer solves the system."
        " `specs/Exact.antt` has the law of the elimination, but no contract connects it to the loops.",
        "The laws on exact numbers use the formulas of the contracts. There is no limit for the rounding error.",
    ),
)
