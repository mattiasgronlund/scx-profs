# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `loop_flatten`."""
from units import Unit

UNIT = Unit(
    name="loop_flatten",
    generic=True,
    rust={"loop_flatten": "crates/scx-algo/src/geom/loop_flatten.rs"},
    rattle={"lib": "proofs/loop_flatten/src/lib.rt"},
    functions={
        ("lib", "LoopPlane::of"): "loop_flatten",
        ("lib", "LoopPlane::height"): "loop_flatten",
        ("lib", "Places::key"): "loop_flatten",
        ("lib", "Places::add"): "loop_flatten",
        ("lib", "Places::find"): "loop_flatten",
        ("lib", "Flat::residual"): "loop_flatten",
        ("lib", "settle"): "loop_flatten",
        ("lib", "flatten_closed_loops"): "loop_flatten",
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
        ("lib", "<f64 as TotalCmp>::total_cmp"): "fn total_cmp(&self, other: &Self) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) }",
        ("lib", "<Flattened as Default>::default"): "fn default() -> Self { Self { flattened: 0, left: 0 } }",
        ("lib", "<Places as Default>::default"): "fn default() -> Self"
        " { Self { index: HashMap::with_hasher(FixedState), at: Vec::new(), } }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::num::MaybeNan;'
        " use core::num::casts::FloatCast; use hash::FixedState; use std::collections::HashMap;"
        " use std::collections::hash_map::Entry; use vectors::{Point3, Vec3, sqrt}; type Real = MaybeNan<f64>;"
        " trait TotalCmp {} impl TotalCmp for Real {} impl Default for Flattened {} impl LoopPlane {}"
        " impl Default for Places {} impl Places {} impl Flat {}"
    },
    structs={
        ("lib", "Flattened"): "loop_flatten",
        ("lib", "LoopPlane"): "loop_flatten",
        ("lib", "Places"): "loop_flatten",
        ("lib", "Flat"): "loop_flatten",
    },
    complete=("loop_flatten",),
    not_proved=(
        "`flatten_closed_loops`: that the index which the map gives for the key of a point is the corner that"
        " `Places::add` gave for this same point. Rattle says nothing about the state that a closure captured by"
        " `&mut` has after `collect`. Thus the contract says: a changed point has the settled place of some corner of a"
        " kept loop, and two points with one key at such a corner stay equal",
        "`flatten_closed_loops`: that the residual at the end says something about the exact distance to the plane. It is"
        " the rounded height of the settled places. `f64::max` drops a NaN height, so a loop with only NaN heights passes",
        "`settle`: what the places are after the call (only their number is proved)",
        "`LoopPlane::of`: that the plane is the plane of the ring. It is false if the square of the normal overflows",
        "`flatten_closed_loops`: that a line which `left` counts is not flat within `tol`, or did not settle",
    ),
)
