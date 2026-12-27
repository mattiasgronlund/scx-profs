# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `qp`."""
from units import Unit

UNIT = Unit(
    name="qp",
    generic=True,
    rust={"qp": "crates/scx-num/src/qp.rs"},
    rattle={"lib": "proofs/qp/src/lib.rt"},
    functions={
        **{
            ("lib", n): "qp"
            for n in ("at", "at_mut", "row_of", "violation", "scan", "start", "givens", "dual_qp", "solve")
        },
        ("lib", "QpError::kind"): "qp",
        ("lib", "DenseRows::new"): "qp",
        ("lib", "State::run"): "qp",
        ("lib", "QpRows::violated"): "qp",
        **{("lib", f"<DenseRows<'_> as QpRows>::{n}"): "qp" for n in ("slot_count", "rows_built", "row")},
    },
    imports={"qp": {"ErrorKind": "crate::error", "fmath": "crate", "Matrix": "crate::matrix", "sqrt": "crate::vector3d"}},
    known={"qp": {"fmt": "core"}},
    fixed={},
    rattle_only={
        ("lib", "TotalCmp"): "trait TotalCmp { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as TotalCmp>"): "impl TotalCmp for f64 { fn total_cmp(&self, other: &Self) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::num::MaybeNan; use'
        " core::num::casts::FloatCast; use errors::ErrorKind; use matrix::Matrix; use vectors::sqrt; type Real"
        " = MaybeNan<f64>; impl QpError {} impl<'a> DenseRows<'a> {} impl State {}",
    },
    structs={("lib", n): "qp" for n in ("QpWork", "Solve", "DenseRows", "State")},
    enums={("lib", n): "qp" for n in ("QpOutcome", "QpError")},
    types={("lib", "Result"): "qp"},
    traits={("lib", "QpRows"): ("qp", ("slot_count", "rows_built", "row", "violated"), ())},
    impls={("lib", "<DenseRows<'_> as QpRows>"): ("qp", ())},
    defaulted={("lib", "QpWork"): "qp"},
    closures={("lib", "State::run"): ("slack = |y: &[Real], i: usize| -> Result<Real>",)},
    left_out={"qp": ("<QpError as fmt::Display>", "<QpError as std::error::Error>")},
    complete=("qp",),
    not_proved=(
        "`QpRows::rows_built`: the body `0` that Rust gives agrees only with a source that does not count. It is in `impl QpRows for"
        " DenseRows`, with the promise that the count is 0.",
        "The `Display` and `Debug` impls and the tests have no copy.",
        "`Solved(y)`: each number of `y` is finite, and each row passes the test of the code on doubles. It is FALSE that each"
        " row holds within `tol`: the slack has the added rounding bound `(n + 1) eps size` (`Faults.wide`)."
        " `Certificate.RowLaw` is the exact promise, for a finite `tol`.",
        "`Solved(y)` is the minimum only on exact numbers (`Reading.ReadingLaw`): the roots are exact, `tol` is 0, and only a zero pivot"
        " is not usable. The contract `path` of `run` gives the same steps on doubles. There is no bound on the error of the doubles.",
        "The contracts of `solve` and `dual_qp` do not carry the steps: no contract says that `run` gets the state of the start, or of the"
        " round before. They do not exclude a mistake in the multipliers that `solve` gives to `run` between two rounds.",
        "`Infeasible { proven: true }`: `Certificate.CertificateLaw` is the exact promise: no `y` whose `|y_k|` add up to 1 or less"
        " meets the rows exactly. It has no condition on the roundings. It does not exclude a larger `y` (`Excludes.small_row`:"
        " `1e-15 y >= 1` is `proven`, and `y = 1e15` meets it), or a `y` that meets the rows only within `tol`.",
        "The contract `path` of `run` speaks only about `Solved`. For `Infeasible` it says nothing about the steps. No law says that the"
        " method ends before the step limit.",
        "`Infeasible { proven: false }`: nothing about the rows. It comes from a slack that is not finite, a step or a pivot that is not usable,"
        " a certificate test that is false, the step limit, the limit of the rounds, a `y` that is not finite, or a NaN `tol`.",
        "The factor, `J` and the start are the formulas of the code on doubles. The laws of `specs/Minimum.antt` give"
        " `L L' = G`, `J' G J = I` and that the start is the minimum without rows, on exact numbers. There is no bound on the error"
        " of the doubles.",
    ),
)
