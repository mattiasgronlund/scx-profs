"""The unit of `proofs/affine_fit` for `compare.py`."""
from units import Unit

FIT = (
    "unit", "proper_axes", "frame", "mapped_axes", "frame_vector", "frame_point", "rigid_motion", "between",
    "determinant_above", "farthest", "rigid", "fit_pairs",
)

UNIT = Unit(
    name="affine_fit",
    generic=True,
    rust={"affine_fit": "crates/scx-num/src/affine_fit.rs"},
    rattle={"lib": "proofs/affine_fit/src/lib.rt"},
    functions={("lib", n): "affine_fit" for n in FIT},
    imports={
        "affine_fit": {
            "Verdict": "crate::certified",
            "Expansion": "crate::expansion",
            "Affine": "crate::math",
            "Point3": "crate::vector3d",
            "Vec3": "crate::vector3d",
        },
    },
    fixed={("lib", "plain"): "fn plain(x: Real) -> f64 { if x.is_nan() { f64::NAN } else { f64::from_bits(x.to_bits()) } }"},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::clone::ExactClone; use core::cmp::Ordering;'
        " use core::num::MaybeNan; use affine::Affine; use affine::certified::Verdict; use expansion::Expansion;"
        " use vectors::{FloatTests, Point3, Vec3}; type Real = MaybeNan<f64>;",
    },
    closures={("lib", "determinant_above"): ("term = |a: Real, b: Real, c: Real| -> Expansion",)},
    enums={("lib", "Fit"): "affine_fit"},
    # `f64::total_cmp` for `Real`, which has none. `plain` gives each NaN the bits of `f64::NAN`.
    rattle_only={
        ("lib", "FloatOrder"): "trait FloatOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatOrder>"): "impl FloatOrder for f64 {"
        " fn total_cmp(&self, other: &Self) -> Ordering { plain(*self).total_cmp(&plain(*other)) } }",
    },
    not_proved=(
        "the pair that `farthest` takes when a distance is a NaN: `plain` puts each NaN last, and Rust puts a NaN with the"
        " sign bit first. `inf - inf` gives such a NaN on x86-64. For finite points this can change the answer of `between`",
    ),
    # They end if the iterator and the closure of the caller end: `total_if` says it.
    partial=(("lib", "between"), ("lib", "farthest"), ("lib", "rigid"), ("lib", "fit_pairs")),
    complete=("affine_fit",),
)
