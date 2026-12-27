# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `ode`."""
from units import Unit

UNIT = Unit(
    name="ode",
    generic=True,
    rust={
        "ode": "crates/scx-algo/src/ode.rs",
        "error": "crates/scx-algo/src/error.rs",
        "certified": "crates/scx-num/src/certified.rs",
        "tol": "crates/scx-num/src/tol.rs",
        "math": "crates/scx-num/src/math.rs",
    },
    rattle={"lib": "proofs/ode/src/lib.rt"},
    functions={
        ("lib", "gamma"): "certified",
        ("lib", "in_tol"): "tol",
        ("lib", "scaled_zero"): "tol",
        ("lib", "are_same"): "tol",
        **{
            ("lib", name): "ode"
            for name in (
                "step_control_failed",
                "integrand_failed",
                "invalid",
                "OdeIntegrator::new",
                "OdeIntegrator::integrate",
                "step",
                "step_in",
                "finite",
                "validate_scale",
                "validate_rounding",
                "validate",
                "cash_karp",
                "weighted",
                "estimate_rounding",
                "floored",
                "sample_rounding",
                "quadrature_estimate",
                "Quadrature::new",
                "Quadrature::integrate",
            )
        },
    },
    imports={
        "ode": {
            "EvalError": "crate::error",
            "SolveError": "crate::error",
            "SolveFailure": "crate::error",
            "StepControlFailure": "crate::error",
            "gamma": "scx_num::certified",
            "powf": "scx_num::fmath",
            "EFF_ZERO": "scx_num::math",
            "EFF_ZERO_SQ": "scx_num::math",
            "are_same": "scx_num::tol",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::marker::Unconditional; use core::num::MaybeNan;'
        " use core::num::casts::FloatCast; use errors::solve::{EvalError, SolveError, SolveFailure, StepControlFailure};"
        " type Real = MaybeNan<f64>; impl<const N: usize> OdeIntegrator<N> {} impl Quadrature {}",
    },
    structs={
        ("lib", name): "ode"
        for name in ("OdeIntegrator", "StepCounts", "OdeSolution", "OdeStep", "StepControl", "Accepted", "CashKarp", "Quadrature")
    },
    enums={("lib", "StepEstimate"): "ode"},
    # `f64` has `is_finite` in Rust: the magnitude of a finite number is below infinity, and a NaN is not.
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    # Each of them calls the callback, which need not end.
    partial=(
        "OdeIntegrator::integrate",
        "step",
        "step_in",
        "sample",
        "cash_karp",
        "Quadrature::integrate",
    ),
    left_out={
        "tol": (
            "<Extent1d as ScaledZero>",
            "<Extent3d as ScaledZero>",
            "<Vec2 as ScaledZero>",
            "<Vec3 as ScaledZero>",
            "<f64 as ScaledZero>",
            "ScaledZero",
        ),
        "math": (
            "<Affine as Default>",
            "<Affine as TryFrom<[[f64; 4]; 4]>>",
            "<Affine as core::ops::Mul>",
            "<ArcRefusal as core::fmt::Display>",
            "<ArcRefusal as std::error::Error>",
            "<LinesOnCircleRefusal as core::fmt::Display>",
            "<LinesOnCircleRefusal as std::error::Error>",
            "<[[f64; 4]; 4] as From<Affine>>",
        ),
    },
    not_proved=("`ode` for a target that is not `x86_64-linux`",),
)
