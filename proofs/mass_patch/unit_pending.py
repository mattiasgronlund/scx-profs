"""The unit of `proofs/mass_patch` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="mass_patch",
    generic=True,
    rust={"patch": "crates/scx-mass/src/patch.rs"},
    rattle={"lib": "proofs/mass_patch/src/lib.rt"},
    functions={("lib", n): "patch" for n in ("own_copy", "basis", "horner", "bounds")},
    imports={"patch": {"Curve": "scx_curve", "Ivl": "scx_num::interval", "Ring": "scx_num::ring", "Ser": "crate::tseries"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use interval::{Ivl, Ring}; use mass_series::{Capacity, Ser}; use ranges::ParamDomain;'
        " ghost { from Rattle.interval.types use Ivl }; type Real = MaybeNan<f64>;",
    },
    structs={},
    consts={},
    traits={},
    impls={},
    left_out={"patch": ("eval", "nurbs", "curve_centred")},
    complete=(),
    closures={("lib", "basis"): ("lin = |q: &Poly, a: Ivl, s: Real| -> Poly",)},
    # `compare.py` wants the full text of each item here. These are reasons only: `nurbs` is in blocks, and no rule compares it.
    rattle_only={
        ("lib", "lift"): "`Ser::lift` with a promise on all coefficients",
        ("lib", "cut_rounding"): "`cut_rounding` of `scx_curve::seam`",
        ("lib", "up_to_cut"): "`ParamDomain::up_to_cut` of `scx_curve::seam`",
        ("lib", "entry"): "`ControlNet::get`: a net is a list of rows",
        **{
            ("lib", n): "a block of `nurbs`"
            for n in (
                "add_scaled", "scale_into", "add_point", "add_grid", "values", "net_row", "reset", "add_net", "coefficients",
                "less_scaled", "less_weight", "centre", "recentre", "powers", "row_series", "horner_series", "comp", "on", "clipped",
                "components", "around",
            )
        },
    },
    not_proved=(
        "that the number `m` of `own_copy` is a whole number: the contract of `to_whole` does not say it",
        "when `nurbs` returns `Err`: only that the error is `Table`",
        "that `KnotVector` and `NurbsSurface` guarantee `IsSurface`: `scx-nurbs` is not in Rattle",
    ),
)
