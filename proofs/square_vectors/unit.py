"""The unit of `proofs/square_vectors` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="square_vectors",
    generic=True,
    rust={"math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/square_vectors/src/lib.rt"},
    functions={("lib", n): "math" for n in ("square_range", "square_and_even")},
    imports={"math": {"Vec3": "crate::vector3d"}},
    known={"math": {"Extent1d": "crate::extent1d", "Extent3d": "crate::extent3d", "Point2": "crate::vector2d", "Point3": "crate::vector3d",
                    "UnitVec3": "crate::vector3d", "Vec2": "crate::vector2d"}},
    fixed={},
    heads={"lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use vectors::Vec3; type Real = MaybeNan<f64>;'},
    closures={("lib", "square_range"): ("fold(|m: Real, v| -> Real",)},
)
