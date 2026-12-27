"""The unit of `proofs/jet` for `compare.py`: `crates/scx-num/src/jet/interval.rs`."""
from units import Unit

UNIT = Unit(
    name="jet",
    generic=True,
    rust={
        "jet": "crates/scx-num/src/jet/interval.rs",
        "ring": "crates/scx-num/src/ring.rs",
        "trig": "crates/scx-num/src/trig.rs",
    },
    rattle={"lib": "proofs/jet/src/lib.rt"},
    functions={
        **{("lib", f"Jet2::{n}"): "jet" for n in ("new", "variable", "hull", "lift_ivl", "scale", "sqrt")},
        **{("lib", f"<Jet2 as {t}>::{t.lower()}"): "jet" for t in ("Add", "Sub", "Mul", "Div", "Neg")},
        ("lib", "<Jet2 as Ring>::lift"): "jet",
        **{("lib", f"<Jet2 as Ring>::{n}"): "ring" for n in ("range_ends", "join_padded", "div_pair")},
        **{("lib", f"<Jet2 as Ranged>::{n}"): "jet" for n in ("constant_in", "ends", "clip", "join", "undefined", "gap", "sqr")},
        ("lib", "<Jet2 as Ranged>::from_ivl"): "trig",
        **{("lib", f"<Jet2 as Trig>::{n}"): "jet" for n in ("sin_cos", "sinh_cosh", "sqrt", "atan2")},
        **{("lib", n): "jet" for n in ("square", "norm", "chord", "vector_bound", "vector_bound_kinked", "vector_bound_lipschitz")},
    },
    imports={
        "jet": {
            **{n: "core::ops" for n in ("Add", "Div", "Mul", "Neg", "Sub")},
            **{n: "crate::interval" for n in ("Ivl", "round_down", "round_up")},
            "Ring": "crate::ring",
            **{n: "crate::trig" for n in ("Ranged", "Trig")},
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::ops::{Add, Div, Mul, Neg, Sub}; use interval::{Ivl, Ring, round_down, round_up};'
        " use trig::{Ranged, Trig}; ghost { from RattleIeee.Float use Float }; ghost { from Rattle.interval.types use Ivl }; ghost { from reals.Dedekind use ℝ }; type Real = MaybeNan<f64>; impl Jet2 {} impl Jet2 {}",
    },
    structs={("lib", "Jet2"): "jet"},
    traits={},
    impls={
        **{("lib", f"<Jet2 as {t}>"): ("jet", ()) for t in ("Add", "Sub", "Mul", "Div", "Neg", "Ring", "Ranged", "Trig")},
    },
    left_out={},
    complete=("jet",),
    different={},
    helpers={
        ("lib", f"fn Jet2::{n}"): f"it has the text of `{m}` of `Trig for Jet2`, and a contract with the derivatives"
        for n, m in (("sin_cos_jets", "sin_cos"), ("sinh_cosh_jets", "sinh_cosh"), ("atan2_jet", "atan2"))
    },
    not_proved=(
        "the triple of the laws of `Trig`: the traits speak of one real number, so the triples are laws of `sin_cos_jets`, `sinh_cosh_jets` and `atan2_jet`",
        "the analysis for the vector bounds: `chord_of_curve` proves the step from a limited second derivative to the distance from the chord for `chord` only; the laws of `vector_bound`, `vector_bound_kinked` and `vector_bound_lipschitz` have that step as a condition",
        "`vector_bound_lipschitz` for a first derivative with an end that is a NaN: the law leaves it out, and the bound can be too small",
    ),
)
