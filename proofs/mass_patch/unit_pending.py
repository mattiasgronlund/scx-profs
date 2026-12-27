"""The unit of `proofs/mass_patch` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="mass_patch",
    generic=True,
    rust={"patch": "crates/scx-mass/src/patch.rs"},
    rattle={"lib": "proofs/mass_patch/src/lib.rt"},
    functions={("lib", n): "patch" for n in ("basis", "horner", "bounds")},
    imports={"patch": {"Ivl": "scx_num::interval", "Ring": "scx_num::ring", "Ser": "crate::tseries"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use interval::{Ivl, Ring}; use mass_series::{Capacity, Ser};'
        " ghost { from Rattle.interval.types use Ivl }; type Real = MaybeNan<f64>;",
    },
    structs={},
    consts={},
    traits={},
    impls={},
    left_out={"patch": ("eval", "nurbs", "curve_centred")},
    complete=(),
    rattle_only={("lib", "lift"): "`Ser::lift` with a promise on all coefficients"},
    not_proved=(),
)
