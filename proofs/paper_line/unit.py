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
    },
    different={
        ("lib", "direction"): ("paper_line", "it is the same, and it calls `Vec2::length_and_unit`, which is in `different` of `vectors` because of `fmath_unit::unit2`"),
        ("lib", "span_through"): ("paper_line", "it is the same, and it calls `Vec2::length_and_unit`, which is in `different` of `vectors` because of `fmath_unit::unit2`"),
        ("lib", "reach_from_middle"): ("paper_line", "it is the same, and it calls `Vec2::length_and_unit`, which is in `different` of `vectors` because of `fmath_unit::unit2`"),
        ("lib", "polyline_outside_rect"): ("paper_line", "it is the same, and it calls `direction`"),
        ("lib", "reading_way"): ("paper_line", "it is the same, and it calls `direction`"),
        ("lib", "end_directions"): ("paper_line", "it is the same, and it calls `direction`"),
    },
    imports={"paper_line": {"fmath": "scx_num", "Point2": "scx_num::vector2d", "UnitVec2": "scx_num::vector2d", "Vec2": "scx_num::vector2d"}},
    fixed={
        ("lib", "hypot"): "fn hypot(x: Real, y: Real) -> Real { MaybeNan::new(f64::from_bits(fmath_root::hypot(f64::from_bits(x.to_bits()),"
        " f64::from_bits(y.to_bits())).to_bits(),)) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use vectors::{FloatTests, Point2, UnitVec2, Vec2}; type Real = MaybeNan<f64>;'
    },
    closures={
        ("lib", "polyline_outside_rect"): ("inside = |a: Point2, b: Point2| -> Option<(Real, Real)>",),
    },
    consts={
        ("lib", "LEAST"): "paper_line",
    },
    complete=("paper_line",),
)
