# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_cuts`: the parts of the box of a cell, at the commit of the repair of a face over 64 turns, on the text of SCX #1040."""
from compare_mass import Const, Crate, Diff, Pair

NAMED = "a pattern in the parameters is a name in Rattle, and the first line of the body has the pattern"
LINED = "the surface is any type with the functions of the trait `Lined`"
BRACES = "Rattle needs braces for the contract of a closure"
TYPE = "a type that Rattle needs for the contract of a closure"
CAPACITY = "Rattle's trait `Capacity` stands for the calculation of `TOP` when Rust compiles"
TOP = "a constant function of `Capacity` stands for the constant `TOP`"
LIFT = "`Ser::lift(x)` is this constant series"
HEAD = "a part of a Rust function is a function in Rattle"
END = "the end of the function of the part"
REFUSE = "the function gives only the knots, or `None` for each error"

CRATE = Crate(
    commit="2572d42bf56530dbdaec9ebc6d428d0f8e444a6a",
    rust={
        "breaks": "crates/scx-mass/src/breaks.rs",
        "enclose": "crates/scx-mass/src/enclose.rs",
        "patch": "crates/scx-mass/src/patch.rs",
        "knots": "crates/scx-nurbs/src/knots.rs",
        "surface": "crates/scx-nurbs-surface/src/surface.rs",
    },
    rattle={"lib": "src/lib.rt", "rates": "src/rates.rt", "coeffs": "src/coeffs.rt", "knots": "src/knots.rt"},
    consts=(Const("MAX_PATCHES", "enclose", "lib"),),
    pairs=(
        Pair(
            "breaks",
            "told",
            "lib",
            "told",
            (
                Diff("(period, base): (f64, f64)", "net: (f64, f64)", NAMED),
                Diff("(lo, hi): (f64, f64)", "range: (f64, f64)", NAMED),
                Diff("", "let (period, base) = net; let (lo, hi) = range;", NAMED),
                Diff("const COUNTED: f64 = 4_503_599_627_370_496.0;", "", "the constant is before the function in Rattle"),
                Diff("crate::enclose::MAX_PATCHES", "MAX_PATCHES", "the constant is in this file in Rattle"),
                Diff("COUNTED", "4_503_599_627_370_496.0", "the program puts the value of the Rattle constant here"),
            ),
        ),
        Pair(
            "breaks",
            "net_lines",
            "lib",
            "net_lines",
            (
                Diff("(s: &Surface", "<S: Lined>(s: &S", LINED),
                Diff("(lo, hi): (f64, f64)", "range: (f64, f64)", NAMED),
                Diff("", "let (lo, hi) = range;", NAMED),
                Diff("patch::net_of(s)", "s.net_of()", LINED),
                Diff("", "{", BRACES),
                Diff("", "}", BRACES),
                Diff("", "{", BRACES),
                Diff("", "}", BRACES),
                Diff("patch::copies(s, axis)", "s.copies(axis)", LINED),
            ),
        ),
        Pair(
            "enclose",
            "rough",
            "lib",
            "rough",
            (
                Diff("(s: &Surface", "<S: Lined>(s: &S", LINED),
                Diff("patch::net_of(s)", "s.net_of()", LINED),
                Diff("surface_breaks(s, dir", "s.arc_breaks(dir", LINED + ": this line is only for a surface that is no net"),
            ),
        ),
        Pair("enclose", "crosses", "lib", "crosses", (Diff("(s: &Surface", "<S: Lined>(s: &S", LINED),)),
        Pair("enclose", "axis_of", "lib", "axis_of"),
        Pair(
            "enclose",
            "long",
            "lib",
            "long",
            (
                Diff("(s: &Surface", "<S: Lined>(s: &S", LINED),
                Diff("patch::copies(s, axis_of(dir))", "s.copies(axis_of(dir))", LINED),
            ),
        ),
        Pair(
            "enclose",
            "patches",
            "lib",
            "patches",
            (
                Diff("(s: &Surface", "<S: Lined>(s: &S", LINED),
                Diff("|dir, x: Ivl|", "|dir: Dir, x: Ivl|", TYPE),
                Diff("us.len() * vs.len()", "us.len().saturating_mul(vs.len())", "the same below 2^64 parts"),
            ),
        ),
        # `rates`
        Pair(
            "enclose",
            "Piece::coeffs",
            "rates",
            "segment",
            (
                Diff("", "fn segment(a: (f64, f64), d: (f64, f64), t: Ivl, n: usize) -> Vec<[Ivl; 2]> {", HEAD),
                Diff("at(a.x, d.x), at(a.y, d.y)", "at(a.0, d.0), at(a.1, d.1)", "a point is a pair"),
                Diff("Ivl::from(d.x), Ivl::from(d.y)", "Ivl::from(d.0), Ivl::from(d.1)", "a point is a pair"),
                Diff("", "}", END),
            ),
            ("let at = |o: f64, s: f64|", "} out"),
        ),
        Pair(
            "enclose",
            "Trace::coeffs",
            "rates",
            "chord",
            (
                Diff(
                    "",
                    "fn chord(u0: Ivl, u1: Ivl, ends: (f64, f64), t: Ivl, n: usize) -> Vec<[Ivl; 2]> {"
                    " let (t0, t1) = ends; let k = (u1 - u0) / (Ivl::from(t1) - Ivl::from(t0));",
                    HEAD + ". `Engine::span` has this `k`: the next pair compares it",
                ),
                Diff("", "}", END),
            ),
            ("let zero = Ivl::from(0.0);", "zero]); out"),
        ),
        Pair(
            "enclose",
            "Engine::span",
            "rates",
            "chord",
            (
                Diff("", "fn chord(u0: Ivl, u1: Ivl, ends: (f64, f64), t: Ivl, n: usize) -> Vec<[Ivl; 2]> { let (t0, t1) = ends;", HEAD),
                Diff(
                    "",
                    "let zero = Ivl::from(0.0); let mut out = vec![[u0 + (t - Ivl::from(t0)) * k, zero]];"
                    " if n >= 1 { out.push([k, zero]); } out.resize(n + 1, [zero, zero]); out }",
                    "the pair before this one compares these lines",
                ),
            ),
            ("let k = (u1 - u0)", "Ivl::from(t0));"),
        ),
        Pair(
            "enclose",
            "Engine::span",
            "rates",
            "rate",
            (Diff("", "fn rate(c: &[[Ivl; 2]]) -> Ivl {", HEAD), Diff("", "}", END)),
            ("c.get(1).map_or(", "|x| x[0])"),
        ),
        Pair(
            "enclose",
            "Engine::span",
            "rates",
            "length",
            (
                Diff("", "fn length(v: Ivl, ends: (End, End)) -> Ivl {", HEAD),
                Diff("let reads = |u: Ivl, v: Ivl| {", "", "the head of the closure that has the next line"),
                Diff("", "vb - va }", "`span` gives this difference to `rim`"),
            ),
            ("let at = |v: Ivl, e: End|", "at(v, ends.1));"),
        ),
        # `coeffs`
        Pair(
            "patch",
            "take2",
            "coeffs",
            "taken",
            (
                Diff("", "fn taken(d: [Ivl; 2], fact: f64) -> [Ivl; 2] {", HEAD),
                Diff("out.push([d.x / f, d.y / f]);", "[d[0] / f, d[1] / f] }", "a vector is an array, and the function gives the value"),
            ),
            ("let f = Ivl::from(fact); out", "d.y / f]);"),
        ),
        Pair(
            "patch",
            "horner",
            "coeffs",
            "horner",
            (
                Diff("", "where (): Capacity<L>,", CAPACITY),
                Diff("Ser::lift(0.0)", "Ser::constant(Ivl::from(0.0), Ser::<L>::TOP())", LIFT),
                Diff("", "()", TOP),
            ),
        ),
        Pair(
            "patch",
            "centred_in",
            "coeffs",
            "component",
            (
                Diff(
                    "",
                    "fn component<const L: usize>(c: &[Ivl], w: Option<Ser<L>>, oc: f64, d: &Ser<L>) -> Ser<L> where (): Capacity<L>, {"
                    " let x = horner(c, d); match w { Some(w) => {",
                    HEAD + ", for one coordinate `x` of `sers`. `centred_in` makes `sers` with `horner`, and has the test for a weight that can vanish",
                ),
                Diff("Ser::lift(1.0)", "Ser::constant(Ivl::from(1.0), Ser::<L>::TOP())", LIFT),
                Diff("for (x, oc) in sers.iter_mut().zip(o) { *x = *x * r", "x * r", "one turn of the loop"),
                Diff("Ser::lift(oc);", "Ser::constant(Ivl::from(oc), Ser::<L>::TOP()) }", LIFT),
                Diff("", "None => x, } }", "without weights, `sers` stays as `horner` gives it"),
            ),
            ("let r = Ser::lift(1.0) / w;", "Ser::lift(oc);"),
        ),
        Pair(
            "knots",
            "KnotVector::new",
            "knots",
            "checked",
            (
                Diff("", "fn checked(knots: Vec<f64>) -> Option<Vec<f64>> {", HEAD + ". The other tests of `new` can only refuse more"),
                Diff("index", "_index", "the function does not use the place"),
                Diff("Err(NurbsError::KnotNotFinite { index })", "None", REFUSE),
                Diff("index", "_index", "the function does not use the place"),
                Diff("Err(NurbsError::KnotsDecrease { index: index + 1 })", "None", REFUSE),
                Diff("", "Some(knots) }", REFUSE),
            ),
            ("if let Some(index) = knots.iter().position(|k|", "index: index + 1 }); }"),
        ),
        # The types
        *(Pair("breaks", n, "lib", n) for n in ("enum Dir", "enum Lines")),
        Pair("surface", "enum ParamAxis", "lib", "enum ParamAxis"),
        Pair("enclose", "enum End", "rates", "enum End"),
    ),
    own={
        "Sided": "a surface and a flux as one value: Rust has them apart",
        "TotalCmp": "the trait of `total_cmp`",
        "TotalCmp for Real": "`total_cmp` of `f64`, by its bits",
        "NurbsSurface": "a model of the net: only its knots",
        "Lined": "a premise: the net, the periods and `Arcs::breaks` of a surface",
        "Face for Sided": "it gives `patches` and `reading` of `mass_rim` to the trait `Face`",
    },
)
