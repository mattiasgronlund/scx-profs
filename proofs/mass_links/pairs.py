# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_links`: how `Engine::span` decides if `rim` reads a cell, at the commit of SCX #1040."""
from compare_mass import Crate, Cut, Diff, Pair

HEAD = "a part of `span` is a function in Rattle"
END = "the end of the function of the part"

CRATE = Crate(
    commit="6718373d26",
    rust={"enclose": "crates/scx-mass/src/enclose.rs"},
    rattle={"lib": "src/lib.rt"},
    pairs=(
        Pair(
            "enclose",
            "Engine::span",
            "lib",
            "traced",
            (
                Diff("", "fn traced(joins: &[(f64, usize)], n: usize, constant: bool) -> (Trace, Vec<f64>) {", HEAD),
                Diff("self.joins(cell)", "joins", "the joins of the cell are an argument: `mass_joins` has `Engine::joins`"),
                Diff(
                    Cut("let Some(f) = self.set.faces.get(face)", "cell.depth = MAX_DEPTH; return Ok(()); }", "736a79fd50e1764c"),
                    "",
                    "the data of the cell, and a cell in closed form: `rim` does not read that cell",
                ),
                Diff("let (trace, mut cuts, mut u, mut v) =", "", "the function gives the trace and the cuts"),
                Diff(
                    "if let (End::Const(_), End::Const(_), false) = (ends.0, ends.1, cuts.is_empty())",
                    "if constant && !cuts.is_empty()",
                    "`constant` is that the two ends are `End::Const`",
                ),
                Diff(
                    """let at = |memo: &mut Memo<'a>, t: f64| { memo.coeffs(&p, Ivl::from(t), 0).first().map_or(Ivl::whole(), |c| c[0]) };
                    let (u0, u1) = (at(&mut self.memo, t0), at(&mut self.memo, t1));
                    let k = (u1 - u0) / (Ivl::from(t1) - Ivl::from(t0));
                    let trace = Trace::Chord { u0, k, t0 };
                    (trace, Vec::new(), u0.hull(u1), Ivl::whole())""",
                    "(Trace::Chord, Vec::new())",
                    "the numbers of the chord have no part in the decision: `mass_cuts` has them",
                ),
                Diff("let (u, v, _) = self.memo.ranges(&p, t0, t1);", "", "the ranges have no part in the cuts"),
                Diff("cuts, u, v", "cuts", "the ranges have no part in the cuts"),
                Diff(";", "}", END),
            ),
            ("let cuts: Vec<f64> =", "(Trace::Trim, cuts, u, v) };"),
        ),
        Pair(
            "enclose",
            "Engine::span",
            "lib",
            "retained",
            (
                Diff(
                    "",
                    "fn retained(mut cuts: Vec<f64>, rest: Option<(f64, f64)>) -> Vec<f64> { if let Some((t0, t1)) = rest {",
                    HEAD + ": `rest` is what `slivers` leaves of the cell",
                ),
                Diff("", "} cuts }", END),
            ),
            ("cuts.retain(", "c < t1);"),
        ),
        Pair(
            "enclose",
            "Engine::span",
            "lib",
            "hidden",
            (
                Diff("let hidden =", "fn hidden(trace: Trace, p: &Piece<'_>, on: bool, t0: f64, t1: f64, n: usize) -> bool {", HEAD),
                Diff("(on_u || on_v)", "on", "`on` is `on_u || on_v`"),
                Diff("", "}", END),
            ),
            ("let hidden =", "_ => false, }"),
        ),
    ),
    own={"near_line": "it calls the compared functions in the order of `span`, and then `span` of `mass_rim`. No Rust text is compared with this order"},
)
