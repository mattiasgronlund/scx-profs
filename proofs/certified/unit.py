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
    rattle_only={
        ("lib", "Coordinates"): "trait Coordinates: Copy { fn to_array(self) -> [f64; 3]; }",
        ("lib", "<Point3 as Coordinates>"): "impl Coordinates for Point3 { fn to_array(self) -> [f64; 3] { [self.x, self.y, self.z] } }",
    },
    complete=("certified",),
    not_proved=(
        "`quotient_error`: that it is an upper limit is false when a product or a quotient underflows; `specs/Quotients.antt` has the true form, with 2^-1000 more and a least size for `w_min - err`",
        "`scaled`: that the exact product is within the bound is false for some products of size 2^-970 or less; `specs/Scaled.antt` has it for a product of size 2^-968 or more, and for all products with a bound that is larger by the part 2^-51 and by 2^-1073",
        "`distance` and `cross_length`: `specs/Lengths.antt` and `specs/Crosses.antt` say it with squares, and for a sum of squares that does not overflow",
        "`unit` and `unit_error_of`: `specs/Units.antt` and `specs/Turns.antt` say it for all numbers near the exact length, because that length is a root. `unit_error_of` has its promise for the length that `Vec3::length` gives",
        "`dot`, `one_minus_dot` and `cross_length`: `specs/Dots.antt` and `specs/Crosses.antt` need exact vectors of length 1 or less",
    ),
)
