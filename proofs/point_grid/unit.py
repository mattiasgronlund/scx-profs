# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `point_grid`."""
from units import Unit

UNIT = Unit(
    name="point_grid",
    generic=True,
    rust={"point_grid": "crates/scx-algo/src/point_grid.rs"},
    rattle={"lib": "proofs/point_grid/src/lib.rt"},
    functions={
        ("lib", "PointGrid::new"): "point_grid",
        ("lib", "PointGrid::near"): "point_grid",
        ("lib", "cell"): "point_grid",
    },
    imports={"point_grid": {"BTreeMap": "std::collections", "Point3": "scx_num::vector3d"}},
    fixed={
        ("lib", "IsFinite::is_finite"): "fn is_finite(self) -> bool { self.abs() < INFINITY }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use std::collections::BTreeMap; use vectors::Point3; type Real = MaybeNan<f64>;"
        " trait IsFinite {} impl IsFinite for Real {} impl PointGrid {}"
    },
    structs={("lib", "PointGrid"): "point_grid"},
    consts={("lib", "EXACT"): "point_grid"},
    partial=(("lib", "PointGrid::near"),),
    complete=("point_grid",),
)
