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
        ("lib", "span_through"): "paper_line",
        ("lib", "reach_from_middle"): "paper_line",
        ("lib", "polyline_outside_rect"): "paper_line",
        ("lib", "reading_way"): "paper_line",
        ("lib", "end_directions"): "paper_line",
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
    not_proved=(
        "`nearest_on_polylines`, coordinates above `2^450`: false from about 1e154, where the square of the length overflows."
        " The piece from (0, 0) to (1e200, 0) and the point (5, 1) give (0, 0), not (5, 0)",
        "`nearest_on_polylines`, the points of pieces shorter than 1e-12: a law only for a line that also has a longer piece and has"
        " only finite numbers (`least`). The function passes over a line that has only short pieces",
        "`polyline_outside_rect`, coordinates above `2^450`: false at the largest sizes. The piece from (-1e308, 0.5) to (1e308, 0.5)"
        " is not cut by the unit square",
        "`polyline_outside_rect`, what the function leaves out: a polyline of one point and a piece whose ends are one place give no run,"
        " also outside the rectangle. `cuts` says nothing on a piece with an end that is not finite: with a NaN, the function removes"
        " the whole piece, also outside the rectangle",
        "`polyline_outside_rect`, that the parts are complete for a side between 1e-9 and 1.001e-9, and for a negative space that"
        " leaves nothing of the rectangle (`cuts` excludes the two)",
        "`span_through`, a line that is nearly parallel to `dir`: false. The function passes over a line where the sine of the angle is"
        " 1e-12 or less, also when it crosses. The law (`through`) starts at a sine of 1 / 9e11",
        "`span_through`, a line with a number that is not finite (the function passes over it), coordinates above `2^450`, and a result"
        " with an end that is not finite: `through` says nothing. From the origin along x, the line from (1e200, -1e200) to (1e200, 1e200) is not found",
        "`span_through`, a crossing very near an end of a line that is short or nearly parallel: `through` leaves out the part `k` at each end."
        " Also that the span is not longer than necessary: a line that ends 1e-9 of its length before the crossing counts too",
        "`off_unrolled_chord` and `reach_from_middle`: a limit for the rounding against the exact distances. `most` and `reached` are laws"
        " on the calculated numbers",
    ),
)
