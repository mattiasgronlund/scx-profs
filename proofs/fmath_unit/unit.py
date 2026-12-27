# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `fmath_unit`."""
from units import FMATH, Unit

UNIT = Unit(
    name="fmath_unit",
    generic=True,
    rust={"root": f"{FMATH}/root.rs", "dd": f"{FMATH}/dd.rs", "accurate": f"{FMATH}/accurate.rs"},
    rattle={"lib": "proofs/fmath_unit/src/lib.rt", "rt_accurate": "proofs/fmath_unit/src/accurate.rt"},
    functions={
        ("lib", "round_or"): "dd",
        ("lib", "ball_or"): "dd",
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
    fixed={},
    closures={("lib", "unit2"): ("comp = |c: Real| -> Real",)},
    heads={
        "lib": "mod accurate; use core::num::MaybeNan; use fmath_dd::{ add, div, exponent, pow2, round_ball,"
        " rounds_to_hi, scale, sqrt, two_prod }; ghost { from RattleIeee.Float use Float }; ghost { from"
        " std.Option use none, some }; type Real = MaybeNan<f64>;",
        "rt_accurate": "use fmath_big::Big; ghost { from RattleIeee.Float use Float }; ghost { from std.Bool use Bool };",
    },
    different={
        ("lib", "unit2"): ("root", "the closure has a type and a contract"),
        ("rt_accurate", "unit_exact"): ("accurate", "the closure has types and a contract"),
        ("rt_accurate", "is_midpoint_ratio"): ("accurate", "the closure of `any` has a type"),
    },
    helpers={
        ("lib", "const ZERO"): "`unit2` uses it for `0.0`",
        ("lib", "const MIN_POSITIVE"): "`unit2` uses it for `f64::MIN_POSITIVE`",
    },
    consts={
        ("lib", "UNIT_ERR"): "root",
    },
)
