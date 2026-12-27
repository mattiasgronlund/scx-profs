# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `local_solve1d`."""
from units import Unit

SUBJECT = (
    "limit_step sign SolverAlgorithm::goal IterQueue1d::new IterQueue1d::try_new IterQueue1d::with_slots IterQueue1d::add"
    " IterQueue1d::is_oscillating Walls::of Walls::interval Walls::bound Solve1dState::at LocalSolve1d::new"
    " LocalSolve1d::with_convergence LocalSolve1d::solve_by_brent LocalSolve1d::solve_by_bisection LocalSolve1d::solve"
    " LocalSolve1d::solve_traced LocalSolve1d::run Run::solve_oscillating Run::solve Run::reason_for"
).split() + ["<Residual as Converged1d>::converged", "<F as Converged1d>::converged", "<LocalSolve1d as Default>::default"]

UNIT = Unit(
    name="local_solve1d",
    generic=True,
    rust={
        "local": "crates/scx-algo/src/local_solve1d.rs",
        "nd": "crates/scx-algo/src/local_solve_nd.rs",
        "math": "crates/scx-num/src/math.rs",
    },
    rattle={"lib": "proofs/local_solve1d/src/lib.rt"},
    others={"limits": "proofs/errors/src/limits.rt", "ranges": "proofs/ranges/src/lib.rt"},
    functions={
            ("lib", "limit_step"): "local",
            ("lib", "sign"): "local",
            ("lib", "SolverAlgorithm::goal"): "local",
            ("lib", "IterQueue1d::new"): "local",
            ("lib", "IterQueue1d::try_new"): "local",
            ("lib", "IterQueue1d::with_slots"): "local",
            ("lib", "IterQueue1d::add"): "local",
            ("lib", "IterQueue1d::is_oscillating"): "local",
            ("lib", "Walls::of"): "local",
            ("lib", "Walls::interval"): "local",
            ("lib", "Walls::bound"): "local",
            ("lib", "Solve1dState::at"): "local",
            ("lib", "LocalSolve1d::new"): "local",
            ("lib", "LocalSolve1d::run"): "local",
            ("lib", "LocalSolve1d::solve"): "local",
            ("lib", "LocalSolve1d::solve_traced"): "local",
            ("lib", "LocalSolve1d::with_convergence"): "local",
            ("lib", "LocalSolve1d::solve_by_brent"): "local",
            ("lib", "LocalSolve1d::solve_by_bisection"): "local",
            ("lib", "Run::solve_oscillating"): "local",
            ("lib", "Run::solve"): "local",
            ("lib", "Run::reason_for"): "local",
            ("lib", "<Residual as Converged1d>::converged"): "local",
            ("lib", "<F as Converged1d>::converged"): "local",
            ("lib", "<LocalSolve1d as Default>::default"): "local",
        },
    partial=tuple(("lib", f"<{n}<'f, F> as FnMut<(f64,)>>::call_mut") for n in ("Lent", "Values")),
    taken={("lib", "EFF_ZERO"): "ranges", ("lib", "EFF_ZERO_SQ"): "ranges"},
    consts={("lib", "QUEUE_SLOTS"): "local"},
    closures={("lib", "LocalSolve1d::solve_by_brent"): ("mut eval = |t: Real| -> Result<(Real, Real), SolveError<E>>", "sample = |t: Real, fx: Real| -> Sample",)},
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
        " ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>;"
        " impl SolverAlgorithm {} impl IterQueue1d {} impl Walls {} impl Solve1dState {} impl LocalSolve1d {}"
        " impl<C: Drop> LocalSolve1d<C> {} impl<C: Converged1d + Drop> LocalSolve1d<C> {} impl<C: Converged1d + Drop> Run<'_, C> {}",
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
        ("lib", "Lent"): "struct Lent<'f, F> { f: &'f mut F }",
        ("lib", "<Lent<'f, F> as Drop>"): "impl<'f, F> Drop for Lent<'f, F> { fn drop(&mut self); }",
        ("lib", "<Lent<'f, F> as FnMut<(f64,)>>"): "impl<'f, E, F> FnMut<(f64,)> for Lent<'f, F>"
        " where F: FnMut<(f64,), Output = Result<(f64, f64), E>> + Unconditional, { type Output = Result<(f64, f64), E>;"
        " fn call_mut(&mut self, t: (f64,)) -> Result<(f64, f64), E> { (self.f)(t.0) } }",
        ("lib", "Values"): "struct Values<'f, F> { f: &'f mut F }",
        ("lib", "<Values<'f, F> as Drop>"): "impl<'f, F> Drop for Values<'f, F> { fn drop(&mut self); }",
        ("lib", "<Values<'f, F> as FnMut<(f64,)>>"): "impl<'f, E, F> FnMut<(f64,)> for Values<'f, F>"
        " where F: FnMut<(f64,), Output = Result<(f64, f64), E>> + Unconditional, { type Output = Result<f64, E>;"
        " fn call_mut(&mut self, t: (f64,)) -> Result<f64, E> { (self.f)(t.0).map(|(v, _)| { v }) } }",
    },
    not_proved=(
        "with `Minimize` or `Maximize`, that no call is at a NaN when `max_iter * desired_accuracy` is 1 or more and `max_iter` is large: the clause"
        " `step_by_step` of `solve` and `solve_traced` needs `size * 4^max_iter` of at most 2^1002, where `size` is 1 or more and is a limit for the"
        " sizes in the domain. For a size of 1, this is true up to 501 iterations. The accuracy must be finite, and its product with that number must"
        " be at most 2^1008",
        "on a half line and in the unbounded domain, that no call is at a NaN after a step to a parameter above 2^1000 in size: the clause"
        " `step_by_step` of `solve` and `solve_traced` needs shorter steps in the run. The promise is false for steps without a limit: with the"
        " constant answer (1e300, 1e-11) the Rust code has calls at `-inf`",
    ),
)
