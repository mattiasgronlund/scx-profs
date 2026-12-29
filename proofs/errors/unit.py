# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `errors`."""
from units import Unit

UNIT = Unit(
    name="errors",
    generic=True,
    rust={
        "kinds": "crates/scx-base/src/error.rs",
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
        ("lib", "ErrorKind::name"): "kinds",
        ("lib", "NumFailure::name"): "error",
        ("lib", "NumFailure::kind"): "error",
        ("lib", "Limit::name"): "error",
        ("lib", "Invalid::name"): "error",
        ("lib", "NumError::invalid_input"): "error",
        ("lib", "NumError::failed"): "error",
        ("lib", "NumError::call"): "error",
        ("lib", "NumError::kind"): "error",
        ("lib", "NumError::name"): "error",
        ("lib", "NumError::operation"): "error",
        ("lib", "NumError::failure"): "error",
        ("lib", "NumError::limit"): "error",
        ("lib", "NumError::cause"): "error",
        ("limits_rt", "exceeds_coordinate_bound"): "limits",
        ("limits_rt", "try_reserve_total"): "limits",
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
    consts={("limits_rt", "MAX_ALLOC_BYTES"): "limits", ("limits_rt", "MAX_COORDINATE_MAGNITUDE"): "limits"},
    types={("lib", "Result"): "error"},
    imports={
        "kinds": {"fmt": "core"},
        "error": {"fmt": "core", "ErrorKind": "scx_base::error", "chain": "scx_base::error"},
        "solve": {"fmt": "core", "NumError": "scx_num", "ErrorKind": "scx_num::error"},
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; mod limits; mod solve;'
        " type Real = MaybeNan<f64>;"
        " impl ErrorKind {} impl NumFailure {} impl Limit {} impl Invalid {} impl NumError {}",
        "limits_rt": "use core::num::MaybeNan; type Real = MaybeNan<f64>;",
        "solve_rt": "use core::num::MaybeNan; use crate::{ErrorKind, NumError}; type Real = MaybeNan<f64>;"
        " impl StepControlFailure {} impl SolveFailure {} impl<E: EvalError> SolveError<E> {}",
    },
    enums={
        ("lib", "ErrorKind"): "kinds",
        **{("lib", n): "error" for n in ("NumFailure", "Limit", "Invalid", "NumError")},
        **{("solve_rt", n): "solve" for n in ("SolveFailure", "StepControlFailure", "SolveError")},
    },
    traits={("solve_rt", "EvalError"): ("solve", ("ends_solve", "passes_through", "never_ignored"), ("fmt::Debug", "fmt::Display"))},
    impls={("solve_rt", "<SolveError<E> as From<NumError>>"): ("solve", ())},
    left_out={
        "kinds": ("<ErrorKind as fmt::Display>", "<Chain<'_> as fmt::Display>", "fn chain", "struct Chain"),
        "error": (
            "<NumFailure as fmt::Display>",
            "<Limit as fmt::Display>",
            "<Invalid as fmt::Display>",
            "<NumError as fmt::Display>",
            "<NumError as std::error::Error>",
        ),
        "solve": (
            "<SolveFailure as fmt::Display>",
            "<SolveError<E> as fmt::Display>",
            "<SolveError<E> as std::error::Error>",
            "<core::convert::Infallible as EvalError>",
        ),
    },
    not_proved=(
        "`<NumError as Error>::source`, `chain` and `Chain`: they are for the texts for people, which have no copy here. The trait"
        " `Error` of the library needs these texts, and its `source` promises nothing. `NumError::cause` has the promise.",
        "`try_reserve_total` for a request with `len` up to `MAX_ALLOC_BYTES` that needs more than `MAX_ALLOC_BYTES` bytes: the"
        " contract does not name the size of `T`, so it accepts `true` for such a request. The contract of `fits` is exact.",
    ),
    complete=("kinds", "error", "limits", "solve"),
)
