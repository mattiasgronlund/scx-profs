# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `local_solve1d`."""
from units import Unit

SUBJECT = (
    "limit_step sign SolverAlgorithm::goal IterQueue1d::new IterQueue1d::try_new IterQueue1d::with_slots IterQueue1d::add"
    " IterQueue1d::is_oscillating Walls::of Walls::interval Walls::bound Solve1dState::at LocalSolve1d::new"
    " LocalSolve1d::with_convergence LocalSolve1d::solve_by_brent LocalSolve1d::solve_by_bisection LocalSolve1d::solve"
    " LocalSolve1d::solve_traced LocalSolve1d::run Run::solve_oscillating Run::solve Run::reason_for"
).split()

UNIT = Unit(
    name="local_solve1d",
    generic=True,
    rust={
        "local": "crates/scx-algo/src/local_solve1d.rs",
        "nd": "crates/scx-algo/src/local_solve_nd.rs",
        "math": "crates/scx-num/src/math.rs",
    },
    rattle={"lib": "proofs/local_solve1d/src/lib.rt"},
    functions={("lib", n): "local" for n in SUBJECT},
    imports={
        "local": {
            **{n: "crate::error" for n in ("EvalError", "SolveError", "SolveFailure", "ignored")},
            "NonZeroUsize": "core::num",
            "NumError": "scx_num",
            "Clamp": "scx_num::domain",
            "ParamDomain": "scx_num::domain",
            "Limit": "scx_num::error",
            "Extent1d": "scx_num::extent1d",
            "try_filled": "scx_num::limits",
            "EFF_ZERO": "scx_num::math",
            "EFF_ZERO_SQ": "scx_num::math",
            "in_tol": "scx_num::tol",
        },
    },
    known={
        "local": {n: "crate::local_solve_nd" for n in ("Outcome", "Residual", "TerminationReason")},
    },
    fixed={
        ("lib", "call_failed"): "fn call_failed<E: EvalError>(operation: &'static str, e: E) -> SolveError<E>"
        " { if e.passes_through() { SolveError::Eval(e) } else { SolveError::CallFailed { operation, cause: e } } }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::marker::Unconditional; use core::num::{MaybeNan, NonZeroUsize};'
        " use errors::limits::try_filled; use errors::solve::{EvalError, SolveError, SolveFailure, ignored};"
        " use errors::{Limit, NumError}; use ranges::{Clamp, EFF_ZERO, EFF_ZERO_SQ, Extent1d, ParamDomain, in_tol};"
        " ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>;",
    },
    structs={
        **{
            ("lib", n): "local"
            for n in ("Sample", "Bracket3", "IterationValue", "IterQueue1d", "LocalSolve1d", "Solve1dState", "Run")
        },
        ("lib", "Residual"): "nd",
    },
    enums={
        **{("lib", n): "local" for n in ("Goal", "SolverAlgorithm", "Walls")},
        ("lib", "TerminationReason"): "nd",
        ("lib", "Outcome"): "nd",
    },
    traits={("lib", "Converged1d"): ("local", ("converged",), ())},
    impls={
        ("lib", "<Residual as Converged1d>"): ("local", ()),
        ("lib", "<F as Converged1d>"): ("local", ()),
        ("lib", "<LocalSolve1d as Default>"): ("local", ()),
    },
    # The caller's function that a solver lends to a search: the contracts of `&mut F` and of a closure do not say
    # what the caller's function is after the call.
    rattle_only={
        ("lib", "Lent"): "struct Lent<'f, F> { f: &'f mut F, }",
        ("lib", "<Lent<'f, F> as Drop>"): "impl<'f, F> Drop for Lent<'f, F> { fn drop(&mut self); }",
        ("lib", "<Lent<'f, F> as FnMut<(Real,)>>"): "impl<'f, E, F> FnMut<(Real,)> for Lent<'f, F>"
        " where F: FnMut<(Real,), Output = Result<(Real, Real), E>>, { type Output = Result<(Real, Real), E>;"
        " fn call_mut(&mut self, t: (Real,)) -> Result<(Real, Real), E> { (self.f)(t.0) } }",
        ("lib", "Values"): "struct Values<'f, F> { f: &'f mut F, }",
        ("lib", "<Values<'f, F> as Drop>"): "impl<'f, F> Drop for Values<'f, F> { fn drop(&mut self); }",
        ("lib", "<Values<'f, F> as FnMut<(Real,)>>"): "impl<'f, E, F> FnMut<(Real,)> for Values<'f, F>"
        " where F: FnMut<(Real,), Output = Result<(Real, Real), E>>, { type Output = Result<Real, E>;"
        " fn call_mut(&mut self, t: (Real,)) -> Result<Real, E> { (self.f)(t.0).map(|(v, _)| v) } }",
    },
)
