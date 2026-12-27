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
                "stage",
                "sample",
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
    lifted={
        ("ode", "cash_karp", "stage"): "fn stage<C, const N: usize>(y: &[f64; N], samples: &[[f64; 6]; N], combine: C) -> [f64; N]"
        " where C: Fn(f64, &[f64; 6]) -> f64",
        ("ode", "cash_karp", "sample"): "fn sample<E, F, const N: usize>(f: &mut F, samples: &mut [[f64; 6]; N], j: usize, at: f64,"
        " temp: &[f64; N]) -> Result<(), SolveError<E>> where F: FnMut(f64, &[f64; N]) -> Result<[f64; N], E>",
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
        "tol": {"EFF_ZERO": "crate::math"},
    },
    known={
        "tol": {
            **{n: "crate::math" for n in ("EFF_ZERO_SQ", "EFF_ZERO_PARAM", "EFF_ZERO_RAD", "EFF_ZERO_SQRT", "Vec3")},
            **{n: "crate::units" for n in ("Accuracy", "Length", "ParamTol", "Resolution", "coincident")},
            "Extent1d": "crate::extent1d",
            "Extent3d": "crate::extent3d",
            "Vec2": "crate::vector2d",
            "gamma": "crate::certified",
        },
    },
    fixed={
        ("lib", "powf"): "fn powf(x: Real, y: Real) -> Real"
        " { Real::new(fmath_power::powf(f64::from_bits(x.to_bits()), f64::from_bits(y.to_bits()))) }",
        ("lib", "call_failed"): "fn call_failed<E: EvalError>(operation: &'static str, e: E) -> SolveError<E>"
        " { if e.passes_through() { SolveError::Eval(e) } else { SolveError::CallFailed { operation, cause: e } } }",
    },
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
    partial=tuple(
        ("lib", name)
        for name in ("OdeIntegrator::integrate", "step", "step_in", "cash_karp", "sample", "Quadrature::integrate")
    ),
    consts={("lib", n): "ode" for n in ("OP_STEP_CONTROL", "OP_INTEGRAND", "OP", "UNACHIEVABLE", "OdeIntegrator::DEFAULT_MAX_STEPS", "DIVIDED_DIFFERENCE_5")},
    left_out={
        "math": (
            "<Affine as TryFrom<[[f64; 4]; 4]>>",
            "<ArcRefusal as core::fmt::Display>",
            "<ArcRefusal as std::error::Error>",
            "<LinesOnCircleRefusal as core::fmt::Display>",
            "<LinesOnCircleRefusal as std::error::Error>",
            "<[[f64; 4]; 4] as From<Affine>>",
        ),
    },
    not_proved=("`ode` for a target that is not `x86_64-linux`",),
)
