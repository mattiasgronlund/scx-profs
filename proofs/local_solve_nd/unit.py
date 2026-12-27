# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `local_solve_nd`."""
from units import Unit

SUBJECT = (
    "is_bad_jacobian Outcome::into_value Outcome::value Outcome::root Outcome::is_root jacobian sum_abs Clamped::any"
    " evaluated LocalSolveNd::new LocalSolveNd::with_convergence LocalSolveNd::clamp LocalSolveNd::clamp_counting"
    " LocalSolveNd::solve"
).split()

UNIT = Unit(
    name="local_solve_nd",
    generic=True,
    rust={"nd": "crates/scx-algo/src/local_solve_nd.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/local_solve_nd/src/lib.rt"},
    others={"ranges": "proofs/ranges/src/lib.rt"},
    taken={("lib", n): "ranges" for n in ("BIG_DOUBLE", "EFF_ZERO", "EFF_ZERO_SQ", "EFF_ZERO_SQRT")},
    functions={("lib", n): "nd" for n in (*SUBJECT, "replaced", "put", "<LocalSolveNd<N> as Default>::default")},
    imports={
        "nd": {
            **{n: "crate::error" for n in ("EvalError", "SolveError", "SolveFailure")},
            "Walls": "crate::local_solve1d",
            "NumError": "scx_num",
            "ParamDomain": "scx_num::domain",
            "BIG_DOUBLE": "scx_num::math",
            "EFF_ZERO": "scx_num::math",
            "EFF_ZERO_SQ": "scx_num::math",
            "EFF_ZERO_SQRT": "scx_num::math",
            "Matrix": "scx_num::matrix",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::marker::Unconditional; use core::num::MaybeNan; use errors::NumError;'
        " use errors::solve::{EvalError, SolveError, SolveFailure}; use local_solve1d::Walls; use matrix::Matrix;"
        " use ranges::{BIG_DOUBLE, EFF_ZERO, EFF_ZERO_SQ, EFF_ZERO_SQRT, ParamDomain};"
        " ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>;",
    },
    structs={("lib", n): "nd" for n in ("Residual", "Clamped", "NdReport", "Candidate", "LocalSolveNd")},
    enums={("lib", n): "nd" for n in ("BoundaryHandler", "TerminationReason", "Outcome")},
    traits={("lib", "ConvergedNd"): ("nd", ("solved", "guess_converged"), ())},
    impls={
        ("lib", "<Residual as ConvergedNd<N>>"): ("nd", ()),
        ("lib", "<F as ConvergedNd<N>>"): ("nd", ()),
        ("lib", "<LocalSolveNd<N> as Default>"): ("nd", ()),
    },
)
