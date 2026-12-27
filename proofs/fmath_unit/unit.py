# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `fmath_unit`."""
from units import FMATH, Unit

UNIT = Unit(
    name="fmath_unit",
    generic=True,
    rust={"root": f"{FMATH}/root.rs", "dd": f"{FMATH}/dd.rs", "accurate": f"{FMATH}/accurate.rs", "mod": f"{FMATH}/mod.rs"},
    rattle={"lib": "proofs/fmath_unit/src/lib.rt", "rt_accurate": "proofs/fmath_unit/src/accurate.rt"},
    functions={
        ("lib", "unit2"): "root",
        ("lib", "round_or"): "dd",
        ("lib", "ball_or"): "dd",
        ("rt_accurate", "unit_exact"): "accurate",
        ("rt_accurate", "is_midpoint_ratio"): "accurate",
        ("rt_accurate", "below_midpoint"): "accurate",
        ("rt_accurate", "midpoint"): "accurate",
        ("rt_accurate", "nearest_root"): "accurate",
    },
    imports={
        "root": {"accurate": "super", "dd": "super", "two_prod": "crate::eft"},
        "dd": {},
        "accurate": {"Big": "super::big"},
    },
    known={
        "root": {
            **{n: "crate::eft" for n in ("fast_two_sum", "two_prod_err")},
            **{n: "super::tables" for n in ("CBRT2", "CBRT4")},
        },
        "dd": {n: "crate::eft" for n in ("fast_two_sum", "two_prod", "two_sum")},
        "accurate": {
            **{n: "super::big" for n in ("LADDER", "ziv", "ziv_abs", "ziv_on")},
            **{n: "super::tables" for n in ("INV_LN2", "LN2_BIG", "LN10_BIG", "PIO2_BIG", "TWO_OVER_PI_BITS")},
            "dd": "super",
        },
    },
    fixed={("mod", "unit2"): "fn unit2(x: f64, y: f64) -> (f64, f64) { root::unit2(x, y) }"},
    closures={("lib", "unit2"): ("comp = |c: Real| -> Real",)},
    not_proved=(
        "correct rounding of `unit2`: the promise is near the unit vector (relative 2^-48 on the squares)",
        "`unit_exact` and `nearest_root` give the nearest float: the promise is at most 4 floats from the start value",
        "the answer of `is_midpoint_ratio`, and the value of `midpoint`",
    ),
    heads={
        "lib": "mod accurate; use core::num::MaybeNan;"
        " use fmath_dd::{add, div, exponent, pow2, round_ball, rounds_to_hi, scale, sqrt, two_prod};"
        " type Real = MaybeNan<f64>;",
        "rt_accurate": "use fmath_big::Big;",
    },
)
