# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_joins`: the joins and the runs of a cell, at the commit of SCX #1020 and #1029."""
from compare_mass import Const, Crate, Cut, Diff, Pair

NAMED = "a pattern in the parameters is a name in Rattle, and the first line of the body has the pattern"
JOINS = "`Joins` is the name of this type"
HEAD = "a part of a Rust function is a function in Rattle"
END = "the end of the function of the part"
CROSSED = "the trait `Crossed` gives the ends and the brackets: no joins come from these lines"
ORDER = "the two traits have the text of `total_cmp`: the contracts differ, because a NaN has no order"

CRATE = Crate(
    commit="3b3fa5c5fd",
    rust={
        "breaks": "crates/scx-mass/src/breaks.rs",
        "enclose": "crates/scx-mass/src/enclose.rs",
        "patch": "crates/scx-mass/src/patch.rs",
        "knots": "crates/scx-nurbs/src/knots.rs",
        "curve": "crates/scx-nurbs/src/curve.rs",
        "edit": "crates/scx-curve/src/edit.rs",
        "chart": "crates/scx-curve/src/chart.rs",
    },
    rattle={k: f"src/{k}.rt" for k in ("lib", "knots", "cells", "moved")},
    consts=(Const("STRIP_ORDER", "enclose", "cells"), Const("ParamShift::NONE", "edit", "moved")),
    pairs=(
        Pair("breaks", "joins", "lib", "joins"),
        Pair("enclose", "within", "lib", "within"),
        Pair("patch", "short_of", "lib", "short_of"),
        Pair("enclose", "middle", "lib", "middle", (Diff("patch::short_of", "short_of", "the two functions are in one file in Rattle"),)),
        Pair("patch", "knot_inside", "lib", "knot_inside"),
        Pair(
            "patch",
            "centred_in",
            "lib",
            "centre_in",
            (
                Diff("", "fn centre_in(kv: &KnotVector, lo: f64, hi: f64) -> Option<(f64, usize)> {", HEAD),
                Diff("|| n > Ser::<L>::TOP", "", "a degree that is too large only makes the function refuse"),
                Diff("let kv = c.knot_vector();", "", "the knots of the curve are an argument"),
                Diff("let p = kv.degree();", "", "the degree has no part in the place and the span"),
                Diff("", "Some((m, span)) }", END),
            ),
            ("if !(lo < hi &&", "let span = kv.span(m, Approach::Above).ok()?;"),
        ),
        *(Pair("knots", f"KnotVector::{n}", "knots", f"KnotVector::{n}") for n in ("degree", "knots", "ends", "span_of")),
        Pair("knots", "KnotVector::span", "knots", "KnotVector::span", (Diff("Result<usize>", "Result<usize, NurbsError>", "`Result` of `scx-nurbs` has this error"),)),
        *(Pair("edit", f"ParamShift::{n}", "moved", f"ParamShift::{n}") for n in ("by", "stretch")),
        *(Pair("curve", f"NurbsCurve::{n}", "moved", f"NurbsCurve::{n}") for n in ("knot_vector", "knots", "degree")),
        *(Pair("breaks", n, "moved", n) for n in ("moved", "unmoved", "loose")),
        *(Pair("breaks", n, "moved", n, (Diff("Vec<(f64, usize)>", "Joins", JOINS),)) for n in ("sure_joins", "edge_joins")),
        Pair(
            "breaks",
            "in_order",
            "moved",
            "in_order",
            (
                Diff("Vec<(f64, usize)>", "Joins", JOINS),
                Diff(
                    "let at = |j: &(f64, usize)| j.0 + 0.0; joins.sort_by(|a, b| at(a).total_cmp(&at(b)).then(a.1.cmp(&b.1)));",
                    "sort_joins(joins);",
                    "the function `sort_joins` has these two lines",
                ),
                Diff("joins.dedup_by(|b, a| a.0 == b.0);", "one_each(joins);", "`one_each` does what `dedup_by` does, by a loop: no Rust text is compared with it"),
            ),
        ),
        Pair(
            "breaks",
            "in_order",
            "moved",
            "sort_joins",
            (
                Diff("", "fn sort_joins(joins: &mut Joins) {", HEAD),
                Diff(
                    "",
                    "if joins.iter().any(|j| j.0.is_nan()) { joins.sort_by(|a, b| FloatOrder::total_cmp(&at(a), &at(b)).then(a.1.cmp(&b.1))); } else {",
                    ORDER + ". The two branches do the same",
                ),
                Diff("at(a).total_cmp(&at(b))", "NumberOrder::total_cmp(&at(a), &at(b))", ORDER),
                Diff("", "} }", END),
            ),
            ("let at =", "b.1)));"),
        ),
        *(Pair("chart", f"OnChart::{n}", "cells", f"OnChart::{n}") for n in ("shift", "curve")),
        Pair(
            "chart",
            "OnChart::knots",
            "cells",
            "OnChart::knots",
            (
                Diff("Cow<'_, [f64]>", "&[f64]", "the list by a reference: Rattle has no `Cow`"),
                Diff("let knots", "let knots: &[f64]", "the type of the reference"),
                Diff("Cow::Borrowed(n.knots())", "n.knots()", "the list by a reference: Rattle has no `Cow`"),
                Diff(
                    "Cow::Owned(n.knots().iter().map(|&k| self.shift.apply(k)).collect())",
                    "&self.rounded",
                    "`rounded` has the moved knots: that they are `shift.apply` of the knots is not compared",
                ),
            ),
        ),
        Pair("breaks", "curve_joins", "cells", "curve_joins"),
        Pair(
            "enclose",
            "piece_ends",
            "cells",
            "piece_ends",
            (
                Diff("(s: &Surface", "<S: Crossed>(s: S", CROSSED),
                Diff(Cut("let prove = prove &&", "let mut brackets = Vec::new();", "631b25c321285d19"), "", CROSSED),
                Diff(Cut("if ulo <= uhi &&", "a.at.total_cmp(&b.at));", "ddf1598426ad708f"), "let (ends, brackets) = s.crossed(p, prove);", CROSSED),
            ),
        ),
        Pair("enclose", "strip_joins", "cells", "strip_joins"),
        Pair(
            "enclose",
            "build",
            "cells",
            "keep_joins",
            (
                Diff("", "fn keep_joins<S: Crossed>(s: S, f: &mut FaceData<'_>) {", HEAD + ", for one face"),
                Diff(
                    Cut("for (x, j, _) in pieces.iter()", "b.clone()).collect();", "897adf0a02fea0e9"),
                    "let (piece_ends, strip_ends) = (pieces, strips);",
                    "the lists go from the first loop to the second one by `ends`. The other lines make the columns and the brackets",
                ),
                Diff("", "}", END),
            ),
            ("let pieces: Vec<ColumnEnds> =", "strip_joins(j, st)).collect();"),
        ),
        Pair(
            "enclose",
            "Engine::slivers",
            "cells",
            "left",
            (
                Diff(
                    "",
                    "fn left(b0: Option<Bracket>, b1: Option<Bracket>, cell: (f64, f64)) -> Option<(f64, f64)> { let (t0, t1) = cell;",
                    HEAD + ": the brackets are arguments",
                ),
                Diff("", "Some((ta, tb)) }", END + ". The rest of `slivers` makes the range: `mass_slivers` has it"),
            ),
            ("let (mut ta, mut tb) = (t0, t1);", "|| parts.is_empty() { return None; }"),
        ),
        Pair(
            "enclose",
            "Engine::span",
            "cells",
            "runs",
            (
                Diff("", "fn runs(joins: &[(f64, usize)], n: usize, cell: (f64, f64), rest: Option<(f64, f64)>) -> Vec<(f64, f64)> {", HEAD),
                Diff("let cuts", "let mut cuts", "`span` binds `cuts` again as `mut`"),
                Diff("self.joins(cell)", "joins", "the joins of the cell are an argument: `Engine::joins` gives them"),
                Diff(
                    Cut("let Some(f) = self.set.faces.get(face)", "(u, v, _) = self.memo.ranges(&p, t0, t1); cuts", "357e601a1aea6b5d"),
                    "let (mut t0, mut t1) = cell; if let Some((ta, tb)) = rest { (t0, t1) = (ta, tb); cuts",
                    "the ends of the cell, and `rest`, which is what `slivers` leaves of it. A chord has no cuts and no slivers: `mass_links` has the choice",
                ),
                Diff(
                    Cut("let surface = fc.surface();", "let (mut wt, mut ws) = (0.0, 0.0);", "3c0347e94c42e406"),
                    "let mut parts = Vec::new();",
                    "the value of a cell on a line, and the sums of the runs",
                ),
                Diff(Cut("self.charge(face, n)?; let n = match", "ws += part.3;", "85fa5df9a84a8c88"), "parts.push((from, to));", "the value of the run `(from, to)`: `order_in` has its order"),
                Diff("", "parts }", END),
            ),
            ("let cuts: Vec<f64> =", "from = to; }"),
        ),
        Pair(
            "enclose",
            "Engine::span",
            "cells",
            "order_in",
            (
                Diff("", "fn order_in(trace: Trace, p: &Piece<'_>, from: f64, to: f64, n: usize) -> usize {", HEAD),
                Diff("", "n }", END),
            ),
            ("let n = match (trace, p.path)", "_ => n, };"),
        ),
        *(Pair("enclose", f"Engine::{n}", "cells", f"Engine::{n}") for n in ("face", "joins", "strip", "charge_runs", "runs", "strip_runs", "strip_cell")),
        Pair(
            "enclose",
            "Engine::loose",
            "cells",
            "Engine::loose",
            (Diff("(face, strip): (usize, usize)", "at: (usize, usize)", NAMED), Diff("", "let (face, strip) = at;", NAMED)),
        ),
    ),
    own={
        "FloatOrder": "the trait of `total_cmp` with no promise",
        "FloatOrder for Real": "`total_cmp` of `f64`, by its bits",
        "NumberOrder": "the trait of `total_cmp` for numbers",
        "NumberOrder for Real": "`total_cmp` of `f64`, by its bits",
        "one_each": "it does what `joins.dedup_by(|b, a| a.0 == b.0)` does, by a loop",
        "Crossed": "the part of `piece_ends` that does not read the joins",
        "Bounds": "a premise: the bound of one run of a strip, and the charge",
        "Engine::charge": "the function of `Bounds` by its Rust name",
        "Engine::strip_value": "the function of `Bounds` by its Rust name: `mass_strip` has the text of Rust",
    },
)
