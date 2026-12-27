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
        ("lib", "TotalCmp::total_cmp"): "fn total_cmp(&self, other: &Self) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) }",
        ("lib", "Flattened::default"): "fn default() -> Self { Self { flattened: 0, left: 0 } }",
        ("lib", "Places::default"): "fn default() -> Self"
        " { Self { index: HashMap::with_hasher(FixedState), at: Vec::new() } }",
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
    consts={
        ("lib", "PLANAR_RESIDUAL"): "loop_flatten",
        ("lib", "ROUNDS"): "loop_flatten",
        ("lib", "SETTLED"): "loop_flatten",
        ("lib", "LEAST_NORMAL"): "loop_flatten",
    },
    partial=(("lib", "flatten_closed_loops"),),
    complete=("loop_flatten",),
)
