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
    functions={
            ("lib", "<Residual as ConvergedNd<N>>::solved"): "nd",
            ("lib", "<Residual as ConvergedNd<N>>::guess_converged"): "nd",
            ("lib", "is_bad_jacobian"): "nd",
            ("lib", "Outcome::into_value"): "nd",
            ("lib", "Outcome::value"): "nd",
            ("lib", "Outcome::root"): "nd",
            ("lib", "Outcome::is_root"): "nd",
            ("lib", "jacobian"): "nd",
            ("lib", "sum_abs"): "nd",
            ("lib", "Clamped::any"): "nd",
            ("lib", "evaluated"): "nd",
            ("lib", "LocalSolveNd::new"): "nd",
            ("lib", "LocalSolveNd::with_convergence"): "nd",
            ("lib", "LocalSolveNd::clamp"): "nd",
            ("lib", "LocalSolveNd::clamp_counting"): "nd",
            ("lib", "replaced"): "nd",
            ("lib", "put"): "nd",
            ("lib", "<LocalSolveNd<N> as Default>::default"): "nd",
        },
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
        "lib": '#![targets("x86_64-linux")] #![total] use core::marker::Unconditional; use core::num::MaybeNan; use'
        " errors::NumError; use errors::solve::{ EvalError, SolveError, SolveFailure }; use"
        " local_solve1d::Walls; use matrix::Matrix; use ranges::{ BIG_DOUBLE, EFF_ZERO, EFF_ZERO_SQ,"
        " EFF_ZERO_SQRT, ParamDomain }; ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>;"
        " impl<T> Outcome<T> {} impl<const N: usize> Clamped<N> {} impl<const N: usize> LocalSolveNd<N> {}"
        " impl<const N: usize, C> LocalSolveNd<N, C> {} impl<const N: usize, C: ConvergedNd<N>>"
        " LocalSolveNd<N, C> {}",
    },
    structs={("lib", n): "nd" for n in ("Residual", "Clamped", "NdReport", "Candidate", "LocalSolveNd")},
    enums={("lib", n): "nd" for n in ("BoundaryHandler", "TerminationReason", "Outcome")},
    traits={("lib", "ConvergedNd"): ("nd", ("solved", "guess_converged"), ())},
    impls={
        ("lib", "<Residual as ConvergedNd<N>>"): ("nd", ()),
        ("lib", "<LocalSolveNd<N> as Default>"): ("nd", ()),
    },
    different={
        ("lib", "LocalSolveNd::solve"): ("nd", "`for i in 0..N` with `counts[i]`, `domain[i]` and `step[i]` stands for the `zip` of the three arrays"),
    },
    unlike={
        ("lib", "impl for <F as ConvergedNd<N>>"): ("nd", "Rattle has `F: for<'a, 'b> Fn<(&'a [f64; N], &'b [f64; N]), Output = bool>` for `F: Fn(&[f64; N], &[f64; N]) -> bool`"),
    },
    helpers={
        ("lib", "fn <F as ConvergedNd<N>>::solved"): "the `impl` is in `unlike`",
        ("lib", "fn <F as ConvergedNd<N>>::guess_converged"): "the `impl` is in `unlike`",
        ("lib", "const THOUSANDTH"): "a name for `0.001`: only a function of `different` uses it",
    },
)
