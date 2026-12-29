# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `knots`."""
from units import Unit

COPIED = "new degree knots domain ends span span_of".split()
LEFT_OUT = (
    "into_knots point_count is_clamped is_periodic multiplicity span_midpoints span_count breakpoints breakpoints_from"
    " breakpoints_down_from check_continuous span_near window inserted check_insertion check_inside removed negated"
).split()

UNIT = Unit(
    name="knots",
    generic=True,
    rust={
        "knots": "crates/scx-nurbs/src/knots.rs",
        "error": "crates/scx-nurbs/src/error.rs",
        "crate": "crates/scx-nurbs/src/lib.rs",
    },
    rattle={"lib": "proofs/knots/src/lib.rt"},
    functions={
        **{("lib", f"KnotVector::{n}"): "knots" for n in COPIED},
        ("lib", "run_length"): "knots",
        ("lib", "check_multiplicity"): "knots",
    },
    structs={("lib", "KnotVector"): "knots"},
    enums={("lib", "Approach"): "knots", ("lib", "NurbsError"): "error"},
    types={("lib", "Result"): "crate"},
    imports={
        "knots": {
            "Extent1d": "scx_num::extent1d",
            "MAX_DEGREE": "crate",
            "NurbsError": "crate",
            "Result": "crate",
        }
    },
    known={"knots": {"fmt": "core"}, "error": {"fmt": "core", "ErrorKind": "scx_num::error"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use ranges::{Extent1d, FloatTests};'
        " type Real = MaybeNan<f64>; impl KnotVector {}"
    },
    not_proved=tuple(f"KnotVector::{n}" for n in LEFT_OUT),
    left_out={
        "knots": ("<Approach as fmt::Display>", "<KnotVector as fmt::Display>"),
        "error": ("<NurbsError as fmt::Display>", "<NurbsError as std::error::Error>"),
    },
)
