# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `basis_over`."""
from units import Unit

UNIT = Unit(
    name="basis_over",
    generic=True,
    rust={
        "nurbs": "crates/scx-nurbs/src/eval_over.rs",
        "surface": "crates/scx-nurbs-surface/src/eval_over.rs",
    },
    rattle={"lib": "proofs/basis_over/src/lib.rt"},
    functions={
        **{("lib", f): "nurbs" for f in ("filled", "repeat", "values_over")},
        **{("lib", f): "surface" for f in ("about", "join", "moved", "tensor")},
    },
    imports={
        "nurbs": {"KnotVector": "crate", "Ranged": "scx_num::trig"},
        "surface": {"Ranged": "scx_num::trig"},
    },
    known={
        "nurbs": {
            "two_prod": "scx_num::eft",
            **{n: "scx_num::interval" for n in ("Ivl", "round_up")},
            **{n: "crate::basis" for n in ("FULL", "SMALL")},
            **{n: "crate" for n in ("Approach", "MAX_ORDER", "NurbsCurve", "NurbsError", "Result")},
        },
        "surface": {**{n: "scx_nurbs" for n in ("Approach", "KnotVector")}, **{n: "crate" for n in ("NurbsSurface", "ParamAxis")}},
    },
    helpers={
        ("lib", "fn window"): "it is `KnotVector::window` of `crates/scx-nurbs/src/knots.rs`, with `kv` for `self`: `KnotVector` is a type of `knots`",
        ("lib", "fn basis_at"): "it is `KnotVector::values_over`, with `kv` for `self`: `KnotVector` is a type of `knots`, which does not know `Ranged`",
    },
    left_out={},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use interval::Ring; use knots::KnotVector; use trig::Ranged;'
        " type Real = MaybeNan<f64>;"
    },
    not_proved=(
        "the entries of `KnotVector::values_over` past the degree are 0: `Take<IterMut>` gives no fact about the entries that a drop leaves",
        "how wide a result is: the contracts of `values_over` and `tensor` say which numbers a result holds, so they also permit the whole line",
        "`KnotVector::values_over` for the `span` `usize::MAX`: `window` computes `span + 1`, so `basis_at` has the premise that it is less than 2^64",
        "that a result has no NaN end: this is false (`sum_with_nan` of `interval`). `Sound.antt` proves that a join of such intervals loses no number,"
        " and `SoundPiece.antt` that the value of a piece of `over_pieces` is `Safe` for its point. `over_pieces` itself is not in this crate",
        "for the jets: the numbers of the derivatives in `SoundJets.antt` are those of the rules, one operation at a time. That they are the derivatives"
        " of the spline is not proved here",
        "a span with no length: the promise of `basis_at` is only for `U[span] < U[span + 1]`",
    ),
)
