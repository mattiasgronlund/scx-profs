# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `nurbs_parts`."""
from units import Unit

UNIT = Unit(
    name="nurbs_parts",
    generic=True,
    rust={"eval_over": "crates/scx-nurbs-surface/src/eval_over.rs"},
    rattle={"lib": "proofs/nurbs_parts/src/lib.rt"},
    functions={("lib", "pieces"): "eval_over"},
    imports={"eval_over": {"Approach": "scx_nurbs", "KnotVector": "scx_nurbs", "Ranged": "scx_num::trig"}},
    known={"eval_over": {"NurbsSurface": "crate", "ParamAxis": "crate"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use knots::{Approach, KnotVector};'
        " use ranges::FloatTests; use trig::Ranged; type Real = MaybeNan<f64>;"
    },
    not_proved=(
        *(f"NurbsSurface::{n}" for n in ("point_over", "point_less", "over_pieces", "parts", "point_piece", "piece_less", "origin")),
        *("about", "moved", "at_value", "tensor", "join"),
    ),
)
