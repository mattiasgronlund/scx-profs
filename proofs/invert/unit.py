# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `invert`."""
from units import Unit

UNIT = Unit(
    name="invert",
    generic=True,
    rust={"invert": "crates/scx-num/src/invert.rs"},
    rattle={"lib": "proofs/invert/src/lib.rt"},
    functions={
        ("lib", "Foot::is_on"): "invert",
        ("lib", "Inversion::foot"): "invert",
        ("lib", "Inversion::into_foot"): "invert",
        ("lib", "Inversion::is_inside"): "invert",
    },
    imports={"invert": {"Length": "crate::units", "Point3": "crate::vector3d"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use units::Length; use vectors::Point3;'
        " type Real = MaybeNan<f64>; impl<A, Q> Foot<A, Q> {} impl<A, Q> Inversion<A, Q> {}",
    },
    structs={("lib", "Foot"): "invert"},
    enums={("lib", "Inversion"): "invert"},
    complete=("invert",),
)
