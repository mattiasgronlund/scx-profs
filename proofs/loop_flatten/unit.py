# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `loop_flatten`."""
from units import Unit

UNIT = Unit(
    name="loop_flatten",
    generic=True,
    rust={"loop_flatten": "crates/scx-algo/src/geom/loop_flatten.rs"},
    rattle={"lib": "proofs/loop_flatten/src/lib.rt"},
    functions={
        ("lib", "LoopPlane::height"): "loop_flatten",
        ("lib", "Places::key"): "loop_flatten",
        ("lib", "Places::find"): "loop_flatten",
        ("lib", "Flat::residual"): "loop_flatten",
        ("lib", "settle"): "loop_flatten",
    },
    imports={
        "loop_flatten": {
            "HashMap": "std::collections",
            "FixedState": "scx_num::hash",
            "Point3": "scx_num::vector3d",
            "Vec3": "scx_num::vector3d",
        }
    },
    fixed={
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::num::MaybeNan; use'
        " core::num::casts::FloatCast; use hash::FixedState; use std::collections::HashMap; use"
        " std::collections::hash_map::Entry; use vectors::{ Point3, Vec3, sqrt }; type Real = MaybeNan<f64>;"
        " impl LoopPlane {} impl Flat {} impl Places {}"},
    defaulted={("lib", "Flattened"): "loop_flatten", ("lib", "Places"): "loop_flatten"},
    structs={
        ("lib", "Flattened"): "loop_flatten",
        ("lib", "LoopPlane"): "loop_flatten",
        ("lib", "Places"): "loop_flatten",
        ("lib", "Flat"): "loop_flatten",
    },
    closures={("lib", "Places::key"): ("map(|v: Real| -> u64",)},
    different={
        ("lib", "LoopPlane::of"): ("loop_flatten", "Rust has `f64::sqrt`, which gives a NaN for a negative number. Rattle has `sqrt` of `proofs/vectors`, which gives 0 for it. The argument is a sum of squares"),
        ("lib", "Places::add"): ("loop_flatten", "a `match` of the entry stands for `or_insert_with`"),
        ("lib", "flatten_closed_loops"): ("loop_flatten", "it is the same, and it calls `LoopPlane::of`"),
    },
    consts={
        ("lib", "PLANAR_RESIDUAL"): "loop_flatten",
        ("lib", "LEAST_NORMAL"): "loop_flatten",
    },
    rattle_only={
        # Rust has the inherent `f64::total_cmp`. Only functions of `different` call it.
        ("lib", "TotalCmp"): "trait TotalCmp { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as TotalCmp>"): "impl TotalCmp for f64 { fn total_cmp(&self, other: &Self) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    complete=("loop_flatten",),
    not_proved=(
        "`flatten_closed_loops`: that the index which the map gives for the key of a point is the corner that"
        " `Places::add` gave for this same point. Rattle says nothing about the state that a closure captured by"
        " `&mut` has after `collect`. Thus the contract says: a changed point has the settled place of some corner of a"
        " kept loop, and two points with one key at such a corner stay equal",
        "`LoopPlane::of`: that the rounded sum and the rounded centre are near the exact ones. The promise is: the centre and"
        " the sum are the formulas of the code on the rounded numbers, and the normal is a unit vector along this sum if the"
        " square of the sum does not overflow. If it overflows, the normal is zero or NaN, and there is no such promise",
        "`flatten_closed_loops`: the exact distance to the plane for a corner that is not finite, that is above 2^990, or"
        " whose plane has no unit normal. The rounded height can be NaN there. `f64::max` drops it, and the corner passes",
    ),
)
