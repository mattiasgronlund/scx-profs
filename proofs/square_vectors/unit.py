"""The unit of `proofs/square_vectors` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="square_vectors",
    generic=True,
    rust={"math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/square_vectors/src/lib.rt"},
    functions={("lib", n): "math" for n in ("square_range", "square_and_even")},
    imports={"math": {"Vec3": "crate::vector3d"}},
    fixed={},
    heads={"lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use vectors::Vec3; type Real = MaybeNan<f64>;'},
    closures={("lib", "square_range"): ("fold(|m: Real, v| -> Real",)},
)
