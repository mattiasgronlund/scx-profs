"""The unit of `proofs/periodic_extent1d` for `compare.py`."""
from units import Unit

METHODS = (
    "full", "from_parts", "min", "max", "period", "set_full_period", "is_empty", "is_full_period", "crosses_seam",
    "map_value", "normalize_value", "complement", "add_interval", "set_full", "contains_value", "set_min_max",
    "is_contained_by", "are_disjoint", "mid",
)

UNIT = Unit(
    name="periodic_extent1d",
    generic=True,
    rust={
        "periodic_extent1d": "crates/scx-num/src/periodic_extent1d.rs",
        "math": "crates/scx-num/src/math.rs",
        "tol": "crates/scx-num/src/tol.rs",
    },
    rattle={"lib": "proofs/periodic_extent1d/src/lib.rt"},
    others={"rt_ranges": "proofs/ranges/src/lib.rt"},
    taken={("lib", "BIG_DOUBLE"): "rt_ranges"},
    functions={
        ("lib", "is_contained"): "periodic_extent1d",
        **{("lib", f"PeriodicExtent1d::{n}"): "periodic_extent1d" for n in METHODS},
    },
    imports={
        "periodic_extent1d": {
            **{n: "crate::error" for n in ("Invalid", "NumError", "NumFailure", "Result")},
            "BIG_DOUBLE": "crate::math",
            "tol": "crate",
            "ScaledZero": "crate::tol",
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan;'
        " use errors::{Invalid, NumError, NumFailure, Result}; use ranges::{self as tol, BIG_DOUBLE, ScaledZero};"
        " ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>; impl PeriodicExtent1d {}",
    },
    structs={("lib", "PeriodicExtent1d"): "periodic_extent1d"},
    enums={("lib", "SeamCase"): "periodic_extent1d"},
    closures={("lib", "PeriodicExtent1d::add_interval"): ("not_le = |a: Real, b: Real| -> bool",)},
    complete=("periodic_extent1d",),
)
