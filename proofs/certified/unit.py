"""The unit of `proofs/certified` for `compare.py`."""
from units import Unit

SAME = (
    "gamma", "above", "Verdict::and", "Verdict::is_yes", "Bounded::at_most", "Bounded::above", "distance", "difference",
    "unit", "unit_error", "unit_error_of", "dot_error", "dot", "one_minus_dot", "cross_length", "scaled",
    "quotient_error", "boxes_apart",
)

UNIT = Unit(
    name="certified",
    generic=True,
    rust={"certified": "crates/scx-num/src/certified.rs"},
    rattle={"lib": "proofs/certified/src/lib.rt"},
    functions={("lib", n): "certified" for n in SAME},
    imports={
        "certified": {"Extent3d": "crate::extent3d", **{n: "crate::vector3d" for n in ("Point3", "Vec3")}},
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use extents::Extent3d; use vectors::{FloatTests, Point3, UnitVec3, Vec3};"
        " ghost { from RattleIeee.Float use Float }; ghost { from std.List use List }; type Real = MaybeNan<f64>;"
        " impl Verdict {} impl Bounded {}",
    },
    structs={("lib", "Bounded"): "certified"},
    enums={("lib", "Verdict"): "certified"},
    consts={("lib", n): "certified" for n in ("UNIT", "UNDERFLOW_ROOT", "SQUARES_ROUND_BY_SHARE")},
    rattle_only={
        ("lib", "Coordinates"): "trait Coordinates: Copy { fn to_array(self) -> [f64; 3]; }",
        ("lib", "<Point3 as Coordinates>"): "impl Coordinates for Point3 { fn to_array(self) -> [f64; 3] { [self.x, self.y, self.z] } }",
    },
    complete=("certified",),
)
