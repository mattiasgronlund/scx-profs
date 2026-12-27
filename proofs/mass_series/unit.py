"""The unit of `proofs/mass_series` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="mass_series",
    generic=True,
    rust={"tseries": "crates/scx-mass/src/tseries.rs", "ring": "crates/scx-num/src/ring.rs"},
    rattle={"lib": "proofs/mass_series/src/lib.rt"},
    functions={
        **{("lib", n): "tseries" for n in ("len", "index", "top", "terms", "is_zero", "neg", "plus", "times", "nonzero")},
        **{
            ("lib", f"Ser::{n}"): "tseries"
            for n in (
                "constant", "var_t", "var_s", "in_t", "set", "at", "live", "clip_constant", "scale",
                "product", "product_top", "sum", "difference", "recip", "quotient",
            )
        },
        ("lib", "<Ser<L> as Add>::add"): "tseries",
        ("lib", "<Ser<L> as Sub>::sub"): "tseries",
        ("lib", "<Ser<L> as Mul>::mul"): "tseries",
        ("lib", "<Ser<L> as Div>::div"): "tseries",
        **{("lib", f"<Ser<L> as Ring>::{n}"): "tseries" for n in ("lift", "div_pair")},
        **{("lib", f"<Ser<L> as Ring>::{n}"): "ring" for n in ("range_ends", "join_padded")},
    },
    imports={"tseries": {**{n: "core::ops" for n in ("Add", "Div", "Mul", "Sub")}, "Ivl": "scx_num::interval", "Ring": "scx_num::ring"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::ops::{Add, Div, Mul, Sub}; use interval::{Ivl, Ring};'
        " ghost { from Rattle.interval.types use Ivl }; ghost { use Rattle.interval.specs as interval_specs };"
        " ghost { from std.Option use none }; type Real = MaybeNan<f64>; impl<const L: usize> Ser<L> {}",
    },
    structs={("lib", "Ser"): "tseries"},
    consts={("lib", n): "tseries" for n in ("MAX", "LEN", "SMALL_TOP", "SMALL", "Ser::TOP", "Ser::TERMS")},
    capacities={("lib", "Capacity"): ("tseries", "Ser")},
    different={
        ("lib", "powers"): ("tseries", "for a `j` above `d` the two texts have different results: Rust subtracts with a check, and Rattle does not"),
        **{("lib", f"Ser::{n}"): ("tseries", "the text is the same, and it calls `powers`") for n in ("deriv_t", "deriv_s")},
    },
    traits={},
    impls={("lib", f"<Ser<L> as {n}>"): ("tseries", ()) for n in ("Add", "Sub", "Mul", "Div", "Ring")},
    left_out={"tseries": ()},
    complete=("tseries",),
    rattle_only={},
    not_proved=(
        "`Ring` speaks of the constant term only: the claims on all coefficients are the lemmas of `specs/Meaning.antt`",
        "that `product_top` gives the same bits as `product`: both add the same products in the same order, and the contracts of `*` and `+` give a range of results",
    ),
)
