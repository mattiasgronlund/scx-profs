"""The unit of `proofs/cylinder_circle` for `compare.py`."""
from units import Unit

CYLINDER = (
    "height", "centre_at", "frame_at", "on_circle", "is_circle_at", "same_circle", "is_ruling", "plane_circle",
    "same_cylinder", "on_wall", "round_side",
)
FREE = ("plane_pair_line", "three_planes_meet", "arc_toward", "circle_arc_through")
VECTOR3 = "scx_num::vector3d"
PLANE = "super::plane"

UNIT = Unit(
    name="cylinder_circle",
    generic=True,
    rust={"cylinder_circle": "crates/scx-algo/src/geom/cylinder_circle.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/cylinder_circle/src/lib.rt"},
    others={"rt_vectors": "proofs/vectors/src/lib.rt"},
    taken={("lib", "EFF_ZERO"): "rt_vectors"},
    functions={
        **{("lib", f"Cylinder::{n}"): "cylinder_circle" for n in CYLINDER},
        ("lib", "Arc::at"): "cylinder_circle",
        **{("lib", n): "cylinder_circle" for n in FREE},
    },
    imports={
        "cylinder_circle": {
            "EFF_ZERO": "scx_num::math",
            "TAU": "core::f64::consts",
            "fmath": "scx_num",
            **{n: VECTOR3 for n in ("Point3", "UnitVec3", "Vec3")},
            **{n: PLANE for n in ("Plane", "PlanesIntersection", "intersect_three_planes", "intersect_two_planes")},
        },
    },
    fixed={
        ("lib", "cos"): "fn cos(x: Real) -> Real"
        " { MaybeNan::new(f64::from_bits(fmath_trig::cos(f64::from_bits(x.to_bits())).to_bits())) }",
        ("lib", "sin"): "fn sin(x: Real) -> Real"
        " { MaybeNan::new(f64::from_bits(fmath_trig::sin(f64::from_bits(x.to_bits())).to_bits())) }",
        ("lib", "atan2"): "fn atan2(y: Real, x: Real) -> Real"
        " { MaybeNan::new(f64::from_bits(fmath_angle::atan2(f64::from_bits(y.to_bits()), f64::from_bits(x.to_bits())).to_bits())) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use std::vec::Vec;'
        " use geom::plane::{Plane, PlanesIntersection, intersect_three_planes, intersect_two_planes}; use geom::sort_floats;"
        " use vectors::{EFF_ZERO, FloatTests, Point3, UnitVec3, Vec3, sqrt}; type Real = MaybeNan<f64>; impl Cylinder {} impl Arc {}",
    },
    structs={("lib", "Cylinder"): "cylinder_circle", ("lib", "Arc"): "cylinder_circle"},
    different={
        ("lib", "line_coplanar_circle_hits"): ("cylinder_circle", "Rust has `f64::sqrt`, which gives a NaN for a negative number. Rattle has `sqrt` of `proofs/vectors`, which gives 0 for it. The argument is not negative at this point"),
        ("lib", "Cylinder::line_hits"): ("cylinder_circle", "`sort_floats(&mut ts)` of `proofs/geom` stands for `ts.sort_by(f64::total_cmp)`: it is that call. It also calls `line_coplanar_circle_hits`"),
    },
    complete=("cylinder_circle",),
)
