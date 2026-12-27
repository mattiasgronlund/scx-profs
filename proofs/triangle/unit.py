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
        ("lib", "gap"): "triangle",
        ("lib", "delta"): "triangle",
        ("lib", "segment_distance"): "triangle",
        ("lib", "distance"): "triangle",
    },
    structs={("lib", "TriangleDistance"): "triangle"},
    imports={"triangle": {
        "Ordering": "core::cmp", "Equal": "core::cmp::Ordering",
        "orient2d": "scx_num::predicates", "orient2d_perturbed": "scx_num::predicates", "orient3d": "scx_num::predicates",
        "Point2": "scx_num::vector2d", "Point3": "scx_num::vector3d",
        "Vec3": "scx_num::vector3d", "Ivl": "scx_num::interval",
    }},
    fixed={},
    heads={"lib": '#![targets("x86_64-linux")] use core::cmp::Ordering::{self, Equal}; use core::num::MaybeNan;'
           " use exact_signs::{orient2d, orient2d_perturbed, orient3d}; use interval::Ivl; use vectors::{Point2, Point3, Vec3};"
           " type Real = MaybeNan<f64>;"},
    enums={("lib", "Crossing"): "triangle"},
    # The Rust text has values of the type `fn(Point3) -> Point2` and `fn(Point3) -> f64`, which Rattle does not have.
    different={
        ("lib", "on_face"): ("triangle", "Rust has a table of three functions `fn(Point3) -> Point2`, and Rattle has one closure with a `match` on the number"),
        ("lib", "crossing_x"): ("triangle", "Rust gives `clear` a function `fn(Point3) -> f64`, and Rattle gives it the number of the axis"),
    },
    complete=("triangle",),
    not_proved=(
        "`distance`: how near the low end is for a triangle smaller than `2^-216`; the limit of `NarrowFace` is false from `2^-229` down, and runs of the Rust code found no point outside it from `2^-228` to `2^-216`",
        "`segment_distance` and `distance`: how near the ends are for a coordinate above `2^247`; runs of the Rust code show that the low end is then 0 for some points and near for other points",
        "for these inputs, and for a segment with a length of about `3e-149` or less, the promise for the low end is: a finite number, 0 or more, and not above the exact distance",
    ),
)
