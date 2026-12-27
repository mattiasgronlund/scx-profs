"""The unit of `proofs/polygon` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="polygon",
    generic=True,
    rust={"polygon": "crates/scx-num/src/polygon.rs"},
    rattle={"lib": "proofs/polygon/src/lib.rt"},
    functions={("lib", n): "polygon" for n in ("contains", "vector_area")},
    imports={"polygon": {"Point2": "crate::vector2d", **{n: "crate::vector3d" for n in ("Point3", "Vec3")}}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use vectors::{Point2, Point3, Vec3};'
        " type Real = MaybeNan<f64>; const HALF: Real = 0.5; const MINUS_ZERO: Real = -0.0;",
    },
    different={
        ("lib", "signed_area"): ("polygon", "each product in the closure is in parentheses, which change no value"),
    },
    complete=("polygon",),
)
