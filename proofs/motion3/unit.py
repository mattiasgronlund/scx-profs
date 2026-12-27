"""The unit of `proofs/motion3` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="motion3",
    generic=True,
    rust={"motion3": "crates/scx-num/src/motion3.rs"},
    rattle={"lib": "proofs/motion3/src/lib.rt"},
    functions={
        # In Rust these two are in `impl Affine`.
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
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use affine::Affine; use vectors::{ FloatTests,'
        " Point3, Vec3 }; ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>; impl Turn {}",
    },
    structs={("lib", "Turn"): "motion3"},
    closures={
        ("lib", "Turn::towards"): ("mix = |ka: Real, kb: Real| -> Self",),
    },
    helpers={
        ("lib", "trait Motions"): "`Affine` is in the crate `affine`, and a crate cannot add a function to a type of another one. No rule compares it with `Affine::turned_about_line` and `Affine::eased_towards` of Rust",
        ("lib", "impl for <Affine as Motions>"): "`Affine` is in the crate `affine`, and a crate cannot add a function to a type of another one. No rule compares it with `Affine::turned_about_line` and `Affine::eased_towards` of Rust",
    },
    left_out={
        "motion3": ("fn Affine::eased_towards", "fn Affine::turned_about_line"),
    },
    complete=("motion3",),
)
