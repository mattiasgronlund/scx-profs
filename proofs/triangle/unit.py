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
    },
    imports={"triangle": {
        "Ordering": "std::cmp", "Equal": "std::cmp::Ordering",
        "orient2d": "scx_num::predicates", "orient2d_perturbed": "scx_num::predicates", "orient3d": "scx_num::predicates",
        "Point2": "scx_num::vector2d", "Point3": "scx_num::vector3d",
        "Vec3": "scx_num::vector3d", "Ivl": "scx_num::interval",
    }},
    fixed={},
    heads={"lib": '#![targets("x86_64-linux")] use core::cmp::Ordering::{self, Equal}; use core::num::MaybeNan;'
           " use exact_signs::{orient2d, orient2d_perturbed, orient3d}; use interval::Ivl; use predicates::{Point2, Point3};"
           " type Real = MaybeNan<f64>;"},
    enums={("lib", "Crossing"): "triangle"},
    not_proved=(
        "`delta`, `segment_distance` and `distance`: they need the operations of `Ivl` and `Vec3<Ivl>` for a vector",
    ),
    # `Point2::new` puts the two arguments in the two fields, as in `crates/scx-num/src/vector2d.rs`.
    rattle_only={
        ("lib", "FromCoordinates"): "trait FromCoordinates { fn new(x: f64, y: f64) -> Self; }",
        ("lib", "<Point2 as FromCoordinates>"): "impl FromCoordinates for Point2"
        " { fn new(x: f64, y: f64) -> Self { Self { x, y } } }",
    },
    left_out={"triangle": ("fn delta", "fn segment_distance", "fn distance", "struct TriangleDistance")},
    complete=("triangle",),
)
