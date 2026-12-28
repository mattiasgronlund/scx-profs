# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_slivers`: `slivers` of a span cell, at the commit of SCX #1020."""
from compare_mass import Const, Crate, Diff, Pair

NAMED = "a pattern in the parameters is a name in Rattle, and the first line of the body has the pattern"

CRATE = Crate(
    commit="2734e06d2c",
    rust={"enclose": "crates/scx-mass/src/enclose.rs", "surface": "crates/scx-nurbs-surface/src/surface.rs"},
    rattle={"lib": "src/lib.rt"},
    consts=(Const("MAX_PATCHES", "enclose", "lib"),),
    pairs=(
        Pair("enclose", "spans_over", "lib", "spans_over"),
        Pair(
            "enclose",
            "net_range",
            "lib",
            "net_range",
            (
                Diff("", "<M: Reads>", "the trait `Reads` gives the ranges of the spans"),
                Diff("<3>", "", "the dimension of the net has no part in its knots"),
                Diff("mut span: impl FnMut(usize, usize) -> Option<Ivl>", "spans: &mut M", "the closure is the function `Reads::span`"),
                Diff("su.len() * sv.len()", "su.len().checked_mul(sv.len())?", "Rattle returns `None` where the product is too large for a `usize`"),
                Diff("span(i, j)", "spans.span(i, j)", "the closure is the function `Reads::span`"),
            ),
        ),
        Pair("enclose", "span_range", "lib", "span_range"),
        Pair(
            "enclose",
            "Engine::slivers",
            "lib",
            "slivers",
            (
                Diff(
                    "(&mut self, face: usize, piece: usize",
                    "<M: Reads>(memo: &mut M, net: &NurbsSurface, brackets: (Option<Bracket>, Option<Bracket>)",
                    "the engine gives the net and the two brackets of the cell: the arguments are any net and any two brackets",
                ),
                Diff("(t0, t1): (f64, f64)", "cell: (f64, f64)", NAMED),
                Diff("(s0, s1): (f64, f64)", "s: (f64, f64)", NAMED),
                Diff(
                    """let f = self.set.faces.get(face)?;
                    let list = f.piece_brackets.get(piece)?;
                    let find = |t: f64| {
                        list.binary_search_by(|b| b.at.total_cmp(&t)).ok().and_then(|i| list.get(i)).copied()
                    };
                    let (b0, b1) = (find(t0), find(t1));
                    if b0.is_none() && b1.is_none() {
                        return None;
                    }
                    let net = patch::net_of(f.face.surface())?;
                    let p = f.pieces.get(piece).copied()?;
                    let flux = self.set.flux;""",
                    "let ((b0, b1), (t0, t1), (s0, s1)) = (brackets, cell, s);",
                    "the search for the brackets, the net and the piece: Rattle has them as arguments, and gives `None` later where there is no bracket",
                ),
                Diff("self.memo.coeffs(&p, ", "memo.coeffs(", "`Reads::coeffs` is of the one piece"),
                Diff("let spans = &mut self.spans;", "", "`Reads` has the memory of the ranges of the spans"),
                Diff(
                    "|i, j| { *spans.entry((face, i, j)).or_insert_with(|| span_g(net, i, j, flux)) }",
                    "memo",
                    "the closure is the function `Reads::span`",
                ),
            ),
        ),
        # The types
        Pair("enclose", "enum End", "lib", "enum End"),
        Pair("surface", "enum ParamAxis", "lib", "enum ParamAxis"),
    ),
    own={
        "Reads": "a premise: the ranges that `memo.coeffs` and `span_g` give",
        "NurbsSurface": "a model of the net: only its two knot vectors",
    },
)
