# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `errors`."""
from units import Unit

UNIT = Unit(
    name="errors",
    generic=True,
    rust={
        "error": "crates/scx-num/src/error.rs",
        "limits": "crates/scx-num/src/limits.rs",
        "solve": "crates/scx-algo/src/error.rs",
    },
    rattle={
        "lib": "proofs/errors/src/lib.rt",
        "limits_rt": "proofs/errors/src/limits.rt",
        "solve_rt": "proofs/errors/src/solve.rt",
    },
    functions={
        ("lib", "ErrorKind::name"): "error",
        ("lib", "NumFailure::name"): "error",
        ("lib", "NumFailure::kind"): "error",
        ("lib", "Limit::name"): "error",
        ("lib", "Invalid::name"): "error",
        ("lib", "NumError::invalid_input"): "error",
        ("lib", "NumError::failed"): "error",
        ("lib", "NumError::call"): "error",
        ("lib", "NumError::kind"): "error",
        ("lib", "NumError::name"): "error",
        ("limits_rt", "fits"): "limits",
        ("limits_rt", "try_filled"): "limits",
        ("solve_rt", "StepControlFailure::reason"): "solve",
        ("solve_rt", "SolveFailure::kind"): "solve",
        ("solve_rt", "SolveError::call"): "solve",
        ("solve_rt", "SolveError::is_ignorable"): "solve",
        ("solve_rt", "<SolveError<E> as From<NumError>>::from"): "solve",
        ("solve_rt", "ignored"): "solve",
    },
    underived={
        ("lib", "NumFailure"): ("PartialEq",),
        ("lib", "NumError"): ("PartialEq",),
        ("solve_rt", "SolveFailure"): ("PartialEq",),
        ("solve_rt", "SolveError"): ("PartialEq",),
    },
    consts={("limits_rt", "MAX_ALLOC_BYTES"): "limits"},
    types={("lib", "Result"): "error"},
    imports={
        "error": {"fmt": "core"},
        "solve": {"fmt": "core", "NumError": "scx_num", "ErrorKind": "scx_num::error"},
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; mod limits; mod solve;'
        " type Real = MaybeNan<f64>;"
        " impl ErrorKind {} impl NumFailure {} impl Limit {} impl Invalid {} impl NumError {}",
        "limits_rt": "",
        "solve_rt": "use core::num::MaybeNan; use crate::{ErrorKind, NumError}; type Real = MaybeNan<f64>;"
        " impl StepControlFailure {} impl SolveFailure {} impl<E: EvalError> SolveError<E> {}",
    },
    enums={
        **{("lib", n): "error" for n in ("ErrorKind", "NumFailure", "Limit", "Invalid", "NumError")},
        **{("solve_rt", n): "solve" for n in ("SolveFailure", "StepControlFailure", "SolveError")},
    },
    traits={("solve_rt", "EvalError"): ("solve", ("ends_solve", "passes_through", "never_ignored"), ("fmt::Debug", "fmt::Display"))},
    impls={("solve_rt", "<SolveError<E> as From<NumError>>"): ("solve", ())},
    left_out={
        "error": (
            "<ErrorKind as fmt::Display>",
            "<NumFailure as fmt::Display>",
            "<Limit as fmt::Display>",
            "<Invalid as fmt::Display>",
            "<NumError as fmt::Display>",
            "<NumError as std::error::Error>",
            "<Chain<'_> as fmt::Display>",
            *(f"fn NumError::{n}" for n in ("cause", "failure", "limit", "operation")),
            "fn chain",
            "struct Chain",
        ),
        "limits": ("fn exceeds_coordinate_bound", "fn try_reserve_total"),
        "solve": (
            "<SolveFailure as fmt::Display>",
            "<SolveError<E> as fmt::Display>",
            "<SolveError<E> as std::error::Error>",
        ),
    },
    complete=("error", "limits", "solve"),
)
