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
    fixed={},
    rattle_only={
        ("lib", "IsFinite"): "trait IsFinite { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as IsFinite>"): "impl IsFinite for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use std::collections::BTreeMap; use vectors::Point3; ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>;"
        " impl PointGrid {}"
    },
    structs={("lib", "PointGrid"): "point_grid"},
    closures={
        ("lib", "PointGrid::near"): (
            "filter_map(move |k: [i64; 3]| -> Option<&Vec<usize>>",
            "and_then(|c: &BTreeMap<[i64; 3], Vec<usize>>| -> Option<&Vec<usize>>",
        )
    },
    partial=(("lib", "PointGrid::new"), ("lib", "PointGrid::near")),
    complete=("point_grid",),
    not_proved=(
        "`PointGrid::near` with the rounded `Point3::distance`: the promise is for the exact distance, and for each exact"
        " coordinate difference. The rounded form is false for a very small reach, because a square underflows",
        "`PointGrid::near`: that each caller of its iterator ends (the iterator has no finite count in Rattle)",
    ),
)
