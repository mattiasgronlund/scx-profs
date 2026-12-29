# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `point_grid`."""
from units import Unit

UNIT = Unit(
    name="point_grid",
    generic=True,
    rust={"point_grid": "crates/scx-algo/src/point_grid.rs"},
    # `callers.rt` has only an example of a caller, which is not in Rust.
    rattle={"lib": "proofs/point_grid/src/lib.rt"},
    functions={
        ("lib", "PointGrid::new"): "point_grid",
        ("lib", "PointGrid::near"): "point_grid",
        ("lib", "cell"): "point_grid",
    },
    imports={"point_grid": {"HashMap": "std::collections", "FixedState": "scx_base::hash", "Point3": "scx_num::vector3d"}},
    fixed={},
    rattle_only={
        ("lib", "IsFinite"): "trait IsFinite { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as IsFinite>"): "impl IsFinite for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] mod callers; use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use hash::FixedState; use std::collections::HashMap; use vectors::Point3; ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>;"
        " impl PointGrid {}"
    },
    structs={("lib", "PointGrid"): "point_grid"},
    types={("lib", "Cube"): "point_grid"},
    partial=(("lib", "PointGrid::new"), ("lib", "PointGrid::near")),
    # A closure of a lazy iterator can have no `requires`, so the sums of `near` wrap in Rattle.
    no_overflow={
        ("lib", "PointGrid::near"): (
            "specs/Sums.antt",
            "no_overflow",
            ("x + k / 9 - 1", "y + k / 3 % 3 - 1", "z + k % 3 - 1"),
            "for each cube that `cell` gives, and for each `k` below 27, the law gives that each of the three sums fits in an `i64`, first `x + k / 9`, and then this sum `- 1`;"
            " `near` takes its cube from `cell`, and `k` from `0..27`",
            "i64",
        ),
    },
    complete=("point_grid",),
    not_proved=(
        "`PointGrid::new` for an iterator with 2^64 points or more: there `len = i + 1` overflows in Rust. The contract requires fewer points",
        "`PointGrid::near` with the rounded `Point3::distance`: the promise is for the exact distance, and for each exact"
        " coordinate difference. The rounded form is false for a very small reach, because a square underflows",
        "`PointGrid::near`: that it ends, and that each caller of its iterator ends (the iterator has no finite count in Rattle)",
    ),
)
