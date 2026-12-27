"""What `compare.py` compares for the crate `paper_line`."""
from units import Unit

UNIT = Unit(
    name="paper_line",
    generic=True,
    rust={"paper_line": "crates/scx-algo/src/geom/paper_line.rs"},
    rattle={"lib": "proofs/paper_line/src/lib.rt"},
    functions={
        ("lib", "nearest_on_polylines"): "paper_line",
        ("lib", "off_unrolled_chord"): "paper_line",
        ("lib", "direction"): "paper_line",
        ("lib", "polyline_outside_rect"): "paper_line",
        ("lib", "span_through"): "paper_line",
        ("lib", "reach_from_middle"): "paper_line",
        ("lib", "reading_way"): "paper_line",
        ("lib", "end_directions"): "paper_line",
    },
    different={
        ("lib", "off_unrolled_chord"): ("paper_line", "Rattle has `Vec2::new(dx, dy).length()`, which calls `fmath::hypot(dx, dy)`, for `fmath::hypot(dx, dy)`"),
    },
    imports={"paper_line": {"fmath": "scx_num", "Point2": "scx_num::vector2d", "UnitVec2": "scx_num::vector2d", "Vec2": "scx_num::vector2d"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use vectors::{FloatTests, Point2, UnitVec2, Vec2}; type Real = MaybeNan<f64>;'
    },
    closures={
        ("lib", "polyline_outside_rect"): ("inside = |a: Point2, b: Point2| -> Option<(Real, Real)>",),
    },
    complete=("paper_line",),
)
