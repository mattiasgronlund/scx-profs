"""What `compare.py` compares for the crate `paper_line`."""
from units import Unit

UNIT = Unit(
    name="paper_line",
    generic=True,
    rust={"paper_line": "crates/scx-algo/src/geom/paper_line.rs"},
    rattle={"lib": "proofs/paper_line/src/lib.rt"},
    functions={
        ("lib", "nearest_on_polylines"): "paper_line",
    },
    different={
        ("lib", "off_unrolled_chord"): ("paper_line", "Rattle has `Vec2::new(dx, dy).length()`, which calls `fmath::hypot(dx, dy)`, for `fmath::hypot(dx, dy)`"),
    },
    imports={"paper_line": {"fmath": "scx_num", "Point2": "scx_num::vector2d", "UnitVec2": "scx_num::vector2d", "Vec2": "scx_num::vector2d"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use vectors::{FloatTests, Point2, Vec2}; type Real = MaybeNan<f64>;'
    },
    left_out={
        "paper_line": ("fn direction", "fn polyline_outside_rect", "fn span_through", "fn reach_from_middle", "fn reading_way", "fn end_directions")
    },
    not_proved=(
        "`direction`, `polyline_outside_rect`, `span_through`, `reach_from_middle`, `reading_way`, `end_directions`: no proved crate has `Vec2::length_and_unit` or `fmath::unit2`",
    ),
    complete=("paper_line",),
)
