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
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use std::collections::BTreeMap; use'
        " errors::ErrorKind; use vectors::FloatTests; type Real = MaybeNan<f64>; impl Band {} impl Normal {}"
        " impl BlockNormal {} impl SolveError {}",
    },
    structs={("lib", n): "ordered_solve" for n in ("Band", "Dense", "Normal", "BlockNormal")},
    enums={("lib", n): "ordered_solve" for n in ("Storage", "SolveError")},
    types={("lib", n): "ordered_solve" for n in ("Result", "SolvedPart")},
    left_out={
        "ordered_solve": ("<SolveError as fmt::Display>", "<SolveError as std::error::Error>"),
    },
    consts={
        ("lib", "MAX_SHARED_UNKNOWNS"): "ordered_solve",
    },
    complete=("ordered_solve",),
    not_proved=(
        "The `Display` and `Debug` impls and the tests have no copy.",
        "`BlockNormal::solve`: the law of `specs/Whole.antt` needs symmetric entries. The code reads the entry of an"
        " interior row and a shared column, and drops its mirror. The text of `Normal::add` in Rust asks the callers for"
        " both halves, and no contract does. `specs/Halves.antt` has the laws of the entries that each storage reads, and"
        " `OneOfTwo` says that no storage loses an entry of a caller who adds both halves.",
        "`BlockHalf` and `CallHalf` compare two storages. They do not say that the permitted results of a storage are"
        " equal, because `powi` has a relation and not one value.",
        "`Normal::solve` has no law on exact numbers for the whole call: the contracts of `Band` and of `cholesky` give the"
        " formulas, and `specs/Exact.antt` has the laws of these formulas.",
        "`Dense`: the text says that the storage does not change which matrices have a solution. `specs/Marks.antt` proves"
        " that `Band` and `Dense` refuse the same entries, and that `BlockNormal` refuses only a value"
        " other than 0 outside the matrix. No proof says that the factorisations of doubles stop for the same matrices.",
        "No contract says when an allocation fails. Thus the contracts of `Band::new`, `Normal::new`, `Band::factor_rows`,"
        " `Band::solve` and `BlockNormal::solve` also accept a function that always gives `Allocation` for input in the"
        " limits. `specs/Results.antt` proves what each other result means.",
        "The laws on exact numbers use the formulas of the contracts. There is no limit for the rounding error.",
    ),
)
