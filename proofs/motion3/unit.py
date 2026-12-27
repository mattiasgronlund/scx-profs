"""The unit of `proofs/motion3` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="motion3",
    generic=True,
    rust={"motion3": "crates/scx-num/src/motion3.rs"},
    rattle={"lib": "proofs/motion3/src/lib.rt"},
    functions={
        # In Rust these two are in `impl Affine`.
        ("lib", "<Affine as Motions>::turned_about_line"): "motion3",
        ("lib", "<Affine as Motions>::eased_towards"): "motion3",
        **{("lib", f"Turn::{n}"): "motion3" for n in ("of", "unit", "towards", "axes")},
        ("lib", "dot"): "motion3",
    },
    imports={
        "motion3": {"fmath": "crate", "Affine": "crate::math", **{n: "crate::vector3d" for n in ("Point3", "Vec3")}},
    },
    fixed={
        ("lib", "sin"): "fn sin(x: Real) -> Real"
        " { MaybeNan::new(f64::from_bits(fmath_trig::sin(f64::from_bits(x.to_bits())).to_bits())) }",
        ("lib", "acos"): "fn acos(x: Real) -> Real"
        " { MaybeNan::new(f64::from_bits(fmath_angle::acos(f64::from_bits(x.to_bits())).to_bits())) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use affine::Affine;'
        " use vectors::{FloatTests, Point3, Vec3}; type Real = MaybeNan<f64>;",
    },
    structs={("lib", "Turn"): "motion3"},
    closures={
        ("lib", "<Affine as Motions>::turned_about_line"): ("still = |p: Point3| -> bool", "as_far = |p: Point3| -> bool"),
        ("lib", "Turn::towards"): ("mix = |ka: Real, kb: Real| -> Self",),
    },
    complete=("motion3",),
)
