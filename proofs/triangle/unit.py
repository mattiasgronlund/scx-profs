# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `triangle`."""
from units import Unit

UNIT = Unit(
    name="triangle",
    generic=True,
    rust={"triangle": "crates/scx-algo/src/geom/triangle.rs"},
    rattle={"lib": "proofs/triangle/src/lib.rt"},
    functions={
        ("lib", "edges"): "triangle",
        ("lib", "on_face"): "triangle",
        ("lib", "crossing_x"): "triangle",
        ("lib", "gap"): "triangle",
        ("lib", "delta"): "triangle",
        ("lib", "segment_distance"): "triangle",
    },
    imports={"triangle": {
        "Ordering": "std::cmp", "Equal": "std::cmp::Ordering",
        "orient2d": "scx_num::predicates", "orient2d_perturbed": "scx_num::predicates", "orient3d": "scx_num::predicates",
        "Point2": "scx_num::vector2d", "Point3": "scx_num::vector3d",
        "Vec3": "scx_num::vector3d", "Ivl": "scx_num::interval",
    }},
    fixed={},
    heads={"lib": '#![targets("x86_64-linux")] use core::cmp::Ordering::{self, Equal}; use core::num::MaybeNan;'
           " use exact_signs::{orient2d, orient2d_perturbed, orient3d}; use interval::Ivl; use vectors::{Point2, Point3, Vec3};"
           " type Real = MaybeNan<f64>;"},
    enums={("lib", "Crossing"): "triangle"},
    not_proved=(
        "`distance` and `TriangleDistance`: `Ivl::mag` and `/` promise too little for an interval with a NaN end",
    ),
    left_out={"triangle": ("fn distance", "struct TriangleDistance")},
    complete=("triangle",),
)
