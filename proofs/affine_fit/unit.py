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
    heads={
        "lib": '#![targets("x86_64-linux")] use core::clone::ExactClone; use core::cmp::Ordering;'
        " use core::num::MaybeNan; use affine::Affine; use affine::certified::Verdict; use expansion::Expansion;"
        " use vectors::{FloatTests, Point3, Vec3}; type Real = MaybeNan<f64>;",
    },
    closures={("lib", "determinant_above"): ("term = |a: Real, b: Real, c: Real| -> Expansion",)},
    enums={("lib", "Fit"): "affine_fit"},
    fixed={},
    # `f64::total_cmp` for `Real`, which has none. For a NaN, `to_bits` gives the bits of some NaN: its place is open.
    rattle_only={
        ("lib", "TotalCmp"): "trait TotalCmp { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as TotalCmp>"): "impl TotalCmp for f64 { fn total_cmp(&self, other: &Self) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    not_proved=(
        "which pair `farthest` takes when a distance is a NaN: the contract permits each place of the NaN in the order, and"
        " Rust puts a NaN with the sign bit first and one without it last",
    ),
    # They end if the iterator and the closure of the caller end: `total_if` says it.
    partial=(("lib", "between"), ("lib", "farthest"), ("lib", "rigid"), ("lib", "fit_pairs")),
    complete=("affine_fit",),
)
