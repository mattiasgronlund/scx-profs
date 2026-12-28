# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `nurbs_parts_jets`: `D1` of `procedural/dual.rs`, and two functions of `eval_over.rs`."""
from units import Unit

UNIT = Unit(
    name="nurbs_parts_jets",
    generic=True,
    rust={
        "dual": "crates/scx-surface/src/procedural/dual.rs",
        "eval_over": "crates/scx-nurbs-surface/src/eval_over.rs",
        "ring": "crates/scx-num/src/ring.rs",
        "trig": "crates/scx-num/src/trig.rs",
    },
    rattle={"lib": "proofs/nurbs_parts_jets/src/lib.rt"},
    functions={
        **{("lib", f): "eval_over" for f in ("add", "at_value")},
        **{("lib", f"<D1<T> as {t}>::{t.lower()}"): "dual" for t in ("Add", "Sub", "Mul", "Div", "Neg")},
        **{("lib", f"<D1<T> as Ring>::{n}"): "dual" for n in ("lift", "join_padded")},
        **{("lib", f"<D1<T> as Ring>::{n}"): "ring" for n in ("range_ends", "div_pair")},
        **{("lib", f"<D1<T> as Ranged>::{n}"): "dual" for n in ("constant_in", "ends", "clip", "join", "undefined", "gap", "sqr")},
        ("lib", "<D1<T> as Ranged>::from_ivl"): "trig",
    },
    structs={("lib", "D1"): "dual"},
    impls={("lib", f"<D1<T> as {t}>"): ("dual", ()) for t in ("Add", "Sub", "Mul", "Div", "Neg", "Ring", "Ranged")},
    imports={
        "dual": {
            **{n: "core::ops" for n in ("Add", "Div", "Mul", "Neg", "Sub")},
            "Ring": "scx_num::ring",
            **{n: "scx_num::trig" for n in ("Ranged", "Trig")},
        },
        "eval_over": {"Approach": "scx_nurbs", "KnotVector": "scx_nurbs", "Ranged": "scx_num::trig"},
    },
    known={"eval_over": {"NurbsSurface": "crate", "ParamAxis": "crate"}},
    left_out={"dual": ("<D1<T> as Trig>", "fn D1::u", "fn D1::v", "fn D1::chain", "fn D1::seed2")},
    complete=("dual",),
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::ops::{Add, Div, Mul, Neg, Sub}; use interval::{Ivl, Ring};'
        " use knots::Approach; use nurbs_parts::{NurbsSurface, ParamAxis, pieces}; use ranges::FloatTests; use trig::Ranged; type Real = MaybeNan<f64>;",
    },
    helpers={
        ("lib", "const HALF"): "the `0.5` of `parts`",
        ("lib", "fn parts"): "it has the text of `NurbsSurface::parts`, which `proofs/nurbs_parts` compares, and a contract with the origin of the"
        " pieces. It is a free function, because the type is of another crate",
        ("lib", "fn parts_of_dual"): "it calls `parts` for `D1<Ivl>`: its contract shows that the code meets the premise of the laws",
    },
    not_proved=("the functions of `Trig for D1`, and `u`, `v`, `chain` and `seed2`: `parts` does not call them, and they have no copy",),
)
