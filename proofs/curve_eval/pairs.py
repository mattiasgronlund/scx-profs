# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `curve_eval`: the ranges of a curve's derivatives, at the commit of the repair of `hodograph_boxes`.

Rust has one function for a curve with or without weights, of any dimension. Rattle has the case of the dimension 2, without weights but where a function says so. Rust blocks
and closures with a loop are functions in Rattle: then the long function has a `Cut` or the full text of the block, and the block has its own pair."""
from compare_mass import Const, Crate, Cut, Diff, Pair

DIMENSION = "the dimension of the curve is 2 here"
ANY = "the dimension of the curve is 2 here. The function reads only the knots of the curve, and `E` stays any number"
CLOSURE = "`Unconditional` says that the closure has no precondition, and `Drop` that it can go away: the Rust closures borrow their data only"
XY = "a loop over the two coordinates: Rattle has `x` and then `y`"
BOTH = "the same types for the dimension 2"
WEIGHTS = "a curve without weights: the case with weights is not here"
BLOCK = "this block is a function in Rattle, with its own pair"
HEAD = "a block or a closure of the Rust function is a function in Rattle"
END = "the end of the function of the block"
CAST = "the same conversion"
BORROWS = "the Rust closure borrows these values. The function has them as arguments"
RING = "the scalar `T` is `Ivl`: `lift` is `Ivl::from`"
WINDOW = "`KnotVector::window` gives the knots from `span + 1 - p` to `span + p`. Rattle reads the same knots from the knot vector"
ROWS = "a row has the `p + 1` entries that the Rust text uses, and not `N`"
PUT = "the same write by a function: `put` writes an entry of a table, and `store` an entry of a row"
LOCAL = "the points of the span are those from `first` to `first + p`"
JETS = "the list has the point at 0 and then the derivatives"
ABOVE = "the side is always `Above`"
RUNS = "`pieces` joins the runs of whole spans only for `K` 0 or 1. The run then reads each span by itself, in the same order. ONLY A REVIEW SHOWS THIS"
SPREAD = "The proof does not use the answer of `spread`: the premise is that the formulas of two spans agree at the knot, and `specs/Agree.antt` proves it from the count of the knots"

CRATE = Crate(
    commit="887b3d89c9",
    rust={
        "hull": "crates/scx-curve/src/hull.rs",
        "ccurve": "crates/scx-curve/src/curve.rs",
        "curve": "crates/scx-nurbs/src/curve.rs",
        "eval": "crates/scx-nurbs/src/eval_over.rs",
        "knots": "crates/scx-nurbs/src/knots.rs",
        "patch": "crates/scx-mass/src/patch.rs",
        "tseries": "crates/scx-mass/src/tseries.rs",
        "nlib": "crates/scx-nurbs/src/lib.rs",
        "trig": "crates/scx-num/src/trig.rs",
    },
    rattle={"lib": "src/lib.rt"},
    consts=(
        Const("NARROW", "hull", "lib"),
        Const("JET", "patch", "lib"),
        Const("SMALL_TOP", "tseries", "lib"),
        Const("SMALL", "tseries", "lib", "pub(crate) const SMALL: usize = len(SMALL_TOP + 1);", "const SMALL: usize = 21;", "`len(5)` is 6 * 7 / 2"),
        Const("LEN", "tseries", "lib", "pub(crate) const LEN: usize = len(MAX);", "const LEN: usize = 55;", "`MAX` is 9, and `len(9)` is 10 * 11 / 2"),
        Const("MAX_DEGREE", "nlib", "lib", None),
    ),
    pairs=(
        Pair(
            "hull",
            "hodograph_boxes",
            "lib",
            "hodograph_boxes",
            (
                Diff("const D: usize, const E: usize", "const E: usize", ANY),
                Diff("&NurbsCurve<D>", "&NurbsCurve", ANY),
                Diff("", "+ Drop + Unconditional", CLOSURE),
                Diff(
                    "= (start..=last).map(|i| point(i).map(Some)).collect::<Option<_>>()?;",
                    "= Vec::new(); for i in start..=last { q.push(Some(point(i)?)); }",
                    "a loop for `collect`: the points in the same order, and `None` at the first point that is not there",
                ),
                Diff("|q: &[Option<[Ivl; E]>]| {", "|q: &[Option<[Ivl; E]>]| -> Option<[Ivl; E]> {", "Rattle needs the type of the result for the contract of a closure"),
                Diff("for c in q.iter().flatten() {", "for c in q { if let Some(c) = c {", "Rattle has no `flatten` for a list of `Option`: the test for `Some` is in the loop"),
                Diff("acc } }); }", "acc } }); } }", "the end of this test"),
                Diff("(p - k + 1) as f64", "<usize as FloatCast<f64>>::cast(p - k + 1)", "the same conversion"),
            ),
        ),
        Pair("curve", "NurbsCurve::knots", "lib", "NurbsCurve::knots"),
        Pair("curve", "NurbsCurve::degree", "lib", "NurbsCurve::degree"),
        Pair(
            "hull",
            "Homog::lerp",
            "lib",
            "Homog::lerp",
            (
                Diff("let mut p = self.p; for (x, y) in p.iter_mut().zip(next.p) { *x = *x * beta + y * alpha; }", "", XY),
                Diff("p,", "p: Box2 { x: self.p.x * beta + next.p.x * alpha, y: self.p.y * beta + next.p.y * alpha },", XY),
            ),
        ),
        Pair(
            "hull",
            "blossoms_of",
            "lib",
            "weights",
            (Diff("|lo: f64, hi: f64, u: f64, direction: bool| {", "fn weights(lo: f64, hi: f64, u: f64, direction: bool) -> (Ivl, Ivl) {", HEAD),),
            ("|lo: f64, hi: f64, u: f64, direction: bool| {", "(hi - u) / span) } }"),
        ),
        Pair(
            "hull",
            "blossoms_of",
            "lib",
            "level",
            (
                Diff(
                    "|d: &mut [Homog<D>; MAX_DEGREE + 1], r: usize, u: f64, at: (Ivl, Ivl)| -> Option<()> {",
                    """fn level(curve: &NurbsCurve, s: usize, lead: usize, d: &mut [Homog; 32], r: usize, u: f64, at: (Ivl, Ivl)) -> Option<()> {
                    let p = curve.knot_vector().degree(); let knots = curve.knot_vector().knots();
                    let first = s.checked_sub(p)?; let left = *knots.get(s)?; let right = *knots.get(s + 1)?;""",
                    HEAD + ". It makes the values again that the Rust closure borrows, by the same text",
                ),
                Diff("for i in (r..=p).rev() {", "let mut i = p + 1; while i > r { i -= 1;", "the same numbers in the same order: from `p` down to `r`"),
                Diff("lo.to_bits() == left.to_bits() && hi.to_bits() == right.to_bits()", "lo == left && hi == right",
                     "the knots are finite. The two tests are different only for 0 and -0: then one reads the factors `at` and one makes them again, and the contract holds for the two"),
                Diff("*d.get_mut(i)? = d.get(i - 1)?.lerp(*d.get(i)?, alpha, beta);", "let new = d.get(i - 1)?.lerp(*d.get(i)?, alpha, beta); *d.get_mut(i)? = new;", "the borrow of `d` ends before the write"),
            ),
            ("|d: &mut [Homog<D>; MAX_DEGREE + 1], r: usize, u: f64, at: (Ivl, Ivl)| -> Option<()> {", "Some(()) }"),
        ),
        Pair(
            "hull",
            "blossoms",
            "lib",
            "control",
            (
                Diff("|k: usize| -> Option<Homog<D>> {", "fn control(curve: &NurbsCurve, k: usize, norm: f64, o: Point2) -> Option<Homog> {", HEAD + ". Each call of the lane gives the origin `o`"),
                Diff(
                    """let p = match (about, curve.weighted_points()) { (Some(o), Some(wp)) => less(wp.get(k)?, (w, norm), &o), (Some(o), None) => {
                    let mut x = curve.points().get(k)?.map(Ivl::from); for (x, o) in x.iter_mut().zip(o) { *x = (*x - Ivl::from(o)) * Ivl::from(w); } x }
                    (None, Some(wp)) => wp.get(k)?.map(|x| Ivl::from(x * norm)), (None, None) => curve.points().get(k)?.map(Ivl::from), };""",
                    """let p = match curve.weighted_points() { Some(wp) => { let [x, y] = less_of(*wp.get(k)?, w, norm, o); Box2 { x, y } } None => { let x = *curve.points().get(k)?;
                    Box2 { x: (Ivl::from(x.x) - Ivl::from(o.x)) * Ivl::from(w), y: (Ivl::from(x.y) - Ivl::from(o.y)) * Ivl::from(w) } } };""",
                    "each call of the lane gives the origin `o`: the two cases without it are not here. " + XY,
                ),
            ),
            ("|k: usize| -> Option<Homog<D>> {", "Some(Homog { p, w: Ivl::from(w) }) }"),
        ),
        Pair(
            "hull",
            "blossoms_of",
            "lib",
            "controls_of",
            (
                Diff(
                    "let mut d = [Homog::<D>::ZERO; MAX_DEGREE + 1]; let (count, lead) = if derivative { (p, 1) } else { (p + 1, 0) };",
                    """fn controls_of(curve: &NurbsCurve, first: usize, norm: f64, o: Point2) -> Option<[Homog; 32]> { let p = curve.knot_vector().degree(); let none = Ivl::from(0.0);
                    let mut d = [Homog { p: Box2 { x: none, y: none }, w: none }; 32];""",
                    HEAD + ". `blossoms` has the second line",
                ),
                Diff("*d.get_mut(i)? = control(first + i)?; }", "let h = control(curve, first + i, norm, o)?; *d.get_mut(i)? = h; } Some(d) }", END),
            ),
            ("let mut d = [Homog::<D>::ZERO; MAX_DEGREE + 1];", "control(first + i)?; }"),
        ),
        Pair(
            "hull",
            "blossoms_of",
            "lib",
            "finish",
            (
                Diff(
                    "e.get_mut(r..=p)?.copy_from_slice(d.get(r..=p)?);",
                    """fn finish(curve: &NurbsCurve, s: usize, lead: usize, d: &[Homog; 32], r: usize, b: f64, at_b: (Ivl, Ivl)) -> Option<Homog> {
                    let p = curve.knot_vector().degree(); let mut e = *d;""",
                    HEAD + ". It copies all entries: the levels above `r` read only those from `r` on",
                ),
                Diff("level(&mut e, k, b, at_b)?;", "level(curve, s, lead, &mut e, k, b, at_b)?;", BORROWS),
                Diff("*q.get_mut(p - r)? = *e.get(p)?;", "e.get(p).copied() }", END + ": the caller writes the value"),
            ),
            ("e.get_mut(r..=p)?.copy_from_slice(d.get(r..=p)?);", "*q.get_mut(p - r)? = *e.get(p)?;"),
        ),
        Pair(
            "hull",
            "blossoms_of",
            "lib",
            "blossoms",
            (
                Diff("blossoms_of<const D: usize>", "blossoms", "the Rust function `blossoms` gives the closure `control` to `blossoms_of`. Here the two are one function"),
                Diff("&NurbsCurve<D>", "&NurbsCurve", DIMENSION),
                Diff("derivative: bool, control: impl Fn(usize) -> Option<Homog<D>>", "o: Point2, derivative: bool", "the closure `control` is a function, and it needs only the origin `o`"),
                Diff("Homog<D>", "Homog", DIMENSION),
                Diff("curve.degree()", "curve.knot_vector().degree()", "the same: `NurbsCurve::degree`"),
                Diff("curve.knots()", "curve.knot_vector().knots()", "the same: `NurbsCurve::knots`"),
                Diff("let mut d = [Homog::<D>::ZERO; MAX_DEGREE + 1];", "let norm = exact_norm(curve, first, first + p)?;", "the block `controls_of`. The Rust function `blossoms` has the line for `norm`, as `exact_norm(curve, first..=first + p)?`"),
                Diff("for i in 0..=p { *d.get_mut(i)? = control(first + i)?; }", "let mut d = controls_of(curve, first, norm, o)?;", "the block `controls_of`"),
                Diff(Cut("let weights = |lo: f64", "(hi - u) / span) } };", "d355a7676ab5462b"), "", BLOCK),
                Diff("let [d0, d1, ..] = d;", "let (d0, d1) = (*d.get(0)?, *d.get(1)?);", "the first two entries of an array of 32"),
                Diff("Vec::with_capacity(count)", "Vec::new()", "the capacity does not change a value"),
                Diff(Cut("let level =", "Some(()) };", "e52840522f591c54"), "let none = Ivl::from(0.0);", BLOCK),
                Diff("Homog::<D>::ZERO", "Homog { p: Box2 { x: none, y: none }, w: none }", "the same value"),
                Diff("let mut e = [Homog::<D>::ZERO; MAX_DEGREE + 1];", "", "the block `finish`"),
                Diff("level(&mut d, r, a, at_a)?;", "level(curve, s, lead, &mut d, r, a, at_a)?;", BORROWS),
                Diff(
                    "e.get_mut(r..=p)?.copy_from_slice(d.get(r..=p)?); for k in r + 1..=p { level(&mut e, k, b, at_b)?; } *q.get_mut(p - r)? = *e.get(p)?;",
                    "let e = finish(curve, s, lead, &d, r, b, at_b)?; *q.get_mut(p - r)? = e;",
                    "the block `finish`",
                ),
            ),
        ),
        Pair(
            "hull",
            "piece",
            "lib",
            "weight_hull",
            (
                Diff(
                    "q.iter().map(|h| h.w).reduce(Ivl::hull)",
                    "fn weight_hull(q: &[Homog]) -> Option<Ivl> { let mut w: Option<Ivl> = None; for h in q { w = Some(match w { None => h.w, Some(x) => x.hull(h.w), }); } w }",
                    "a loop for `reduce`: the hull of the weights in the same order, and `None` for no weight",
                ),
            ),
            ("q.iter().map(|h| h.w).reduce(Ivl::hull)", "reduce(Ivl::hull)"),
        ),
        Pair(
            "hull",
            "piece",
            "lib",
            "quotients",
            (
                Diff(
                    "let mut point = [Ivl::new(f64::INFINITY, f64::NEG_INFINITY); D];",
                    "fn quotients(q: &[Homog]) -> Box2 { let none = Ivl::new(f64::INFINITY, f64::NEG_INFINITY); let mut point = Box2 { x: none, y: none };",
                    HEAD,
                ),
                Diff("for h in q {", "for (_, h) in q.iter().enumerate() {", "the same items: the proof uses the count"),
                Diff(
                    "for (x, y) in point.iter_mut().zip(h.p) { let c = y / h.w; *x = Ivl::new(x.lo.min(c.lo), x.hi.max(c.hi)); } }",
                    "point = Box2 { x: grown(point.x, h.p.x / h.w), y: grown(point.y, h.p.y / h.w) }; } point }",
                    XY + ". `grown` is the text `Ivl::new(x.lo.min(c.lo), x.hi.max(c.hi))`",
                ),
            ),
            ("let mut point = [Ivl::new(f64::INFINITY, f64::NEG_INFINITY); D];", "x.hi.max(c.hi)); } }"),
        ),
        Pair(
            "hull",
            "piece",
            "lib",
            "grown",
            (
                Diff("*x =", "fn grown(x: Ivl, v: Ivl) -> Ivl {", HEAD),
                Diff("c.lo", "v.lo", "a name"),
                Diff("c.hi", "v.hi", "a name"),
                Diff(";", "}", END),
            ),
            ("*x = Ivl::new(x.lo.min(c.lo), x.hi.max(c.hi));", "x.hi.max(c.hi));"),
        ),
        Pair(
            "hull",
            "piece",
            "lib",
            "slopes_direct",
            (
                Diff(
                    "hodograph(curve, s, a, b, Some(o))? .into_iter() .map(|h| Homog { p: h.p.map(|y| y * scale), w: h.w * scale, }) .collect() }",
                    "fn slopes_direct(q: &[Homog], scale: Ivl) -> Box2 { let none = Ivl::new(0.0, 0.0); let mut dp = Box2 { x: none, y: none };",
                    HEAD + ". It makes each step and its hull in one loop. `piece` calls `blossoms` for `hodograph`. " + WEIGHTS + ": thus nothing reads the derivative of the weight",
                ),
                Diff(
                    Cut("else { let scale = Ivl::from(p as f64) / (Ivl::from(b) - Ivl::from(a));", "let mut dw = Ivl::new(0.0, 0.0);", "131743a58e7338c9"),
                    "",
                    "the block `slopes_between`",
                ),
                Diff("in steps.into_iter().enumerate() { let (step, sw) = (h.p, h.w);", "in q.iter().enumerate() { let step = Box2 { x: h.p.x * scale, y: h.p.y * scale };", "the step is made here"),
                Diff(
                    "if k == 0 { dp = step; dw = sw; } else { for (x, y) in dp.iter_mut().zip(step) { *x = x.hull(y); } dw = dw.hull(sw); } }",
                    "dp = if k == 0 { step } else { Box2 { x: dp.x.hull(step.x), y: dp.y.hull(step.y) } }; } dp }",
                    XY,
                ),
            ),
            ("hodograph(curve, s, a, b, Some(o))?", "dw = dw.hull(sw); } }"),
        ),
        Pair(
            "hull",
            "piece",
            "lib",
            "slopes_between",
            (
                Diff(
                    "q.windows(2) .map(|pair| match pair { [h0, h1] => {",
                    """fn slopes_between(q: &[Homog], scale: Ivl) -> Option<Box2> { let none = Ivl::new(0.0, 0.0); let mut dp = Box2 { x: none, y: none };
                    for k in 0..q.len().checked_sub(1)? { let (h0, h1) = (*q.get(k)?, *q.get(k + 1)?);""",
                    HEAD + ". The pairs of `windows(2)` are the entries `k` and `k + 1`. `q` is not empty: `piece` has tested its weights",
                ),
                Diff(
                    "let mut p = h1.p; for (x, &y0) in p.iter_mut().zip(&h0.p) { *x = (*x - y0) * scale; } Some(Homog { p, w: (h1.w - h0.w) * scale, }) } _ => None, }) .collect::<Option<_>>()? };",
                    "let step = Box2 { x: (h1.p.x - h0.p.x) * scale, y: (h1.p.y - h0.p.y) * scale };",
                    XY + ". " + WEIGHTS,
                ),
                Diff(
                    """let mut dp = [Ivl::new(0.0, 0.0); D]; let mut dw = Ivl::new(0.0, 0.0); for (k, h) in steps.into_iter().enumerate() { let (step, sw) = (h.p, h.w);
                    if k == 0 { dp = step; dw = sw; } else { for (x, y) in dp.iter_mut().zip(step) { *x = x.hull(y); } dw = dw.hull(sw); } }""",
                    "dp = if k == 0 { step } else { Box2 { x: dp.x.hull(step.x), y: dp.y.hull(step.y) } }; } Some(dp) }",
                    "the step and its hull are in one loop. " + XY,
                ),
            ),
            ("q.windows(2)", "dw = dw.hull(sw); } }"),
        ),
        Pair(
            "hull",
            "piece",
            "lib",
            "piece",
            (
                Diff("<const D: usize>", "", DIMENSION),
                Diff("&NurbsCurve<D>", "&NurbsCurve", DIMENSION),
                Diff(", derivative: bool", "", "the derivative is always asked for"),
                Diff("Hull<D>", "Hull", DIMENSION),
                Diff("curve.degree()", "curve.knot_vector().degree()", "the same: `NurbsCurve::degree`"),
                Diff("controls(curve, s, a, b, Some(o))?; let q = q.as_slice();", "blossoms(curve, s, a, b, o, false)?;", "the function `controls` is this call"),
                Diff("q.iter().map(|h| h.w).reduce(Ivl::hull)?", "weight_hull(&q)?", "the block `weight_hull`"),
                Diff(Cut("let mut point = [Ivl::new(f64::INFINITY, f64::NEG_INFINITY); D];", "x.hi.max(c.hi)); } }", "39aaf03922301aa3"), "let point = quotients(&q);", BLOCK),
                Diff(Cut("if !derivative {", "let rational = curve.is_rational();", "bef26313d7f1da89"), "", "the derivative is always asked for. " + WEIGHTS),
                Diff("curve.knots()", "curve.knot_vector().knots()", "the same: `NurbsCurve::knots`"),
                Diff("knots.get(s + 1)? - knots.get(s)?", "*knots.get(s + 1)? - *knots.get(s)?", "the same numbers"),
                Diff("let steps: Vec<Homog<D>> =", "let k = Ivl::from(<usize as FloatCast<f64>>::cast(p)); let d =", "the hull of the steps, and not the steps. " + CAST),
                Diff(
                    "let scale = Ivl::from(p as f64); hodograph(curve, s, a, b, Some(o))? .into_iter() .map(|h| Homog { p: h.p.map(|y| y * scale), w: h.w * scale, }) .collect()",
                    "let steps = blossoms(curve, s, a, b, o, true)?; slopes_direct(&steps, k)",
                    "the function `hodograph` is this call, and the block `slopes_direct`",
                ),
                Diff("let scale = Ivl::from(p as f64) / (Ivl::from(b) - Ivl::from(a));", "", "the scale is an argument"),
                Diff(Cut("q.windows(2)", ".collect::<Option<_>>()?", "2b47fb9f5ae0791f"), "slopes_between(&q, k / (Ivl::from(b) - Ivl::from(a)))?", BLOCK),
                Diff(Cut("let mut dp = [Ivl::new(0.0, 0.0); D];", "else { dp };", "c698afdc35854d87"), "", "the hull is in the two blocks. " + WEIGHTS),
                Diff("for (x, &c) in point.iter_mut().zip(&o) { *x = *x + Ivl::from(c); }", "", XY),
                Diff("point, d", "point: Box2 { x: point.x + Ivl::from(o.x), y: point.y + Ivl::from(o.y) }, d", XY),
            ),
        ),
        Pair(
            "hull",
            "spans",
            "lib",
            "step",
            (
                Diff("(Ivl::from(c1)", "fn step(c0: f64, c1: f64, k: Ivl, gap: Ivl) -> Ivl { (Ivl::from(c1)", HEAD),
                Diff(";", "}", END),
            ),
            ("(Ivl::from(c1) - Ivl::from(c0)) * k / gap;", "gap;"),
        ),
        Pair(
            "hull",
            "spans",
            "lib",
            "run_hull",
            (
                Diff(
                    "let points = curve.points(); let none = [Ivl::new(f64::INFINITY, f64::NEG_INFINITY); D]; let (mut point, mut d) = (none, none);",
                    """fn run_hull(curve: &NurbsCurve, s0: usize, s1: usize) -> Option<Hull> { let p = curve.knot_vector().degree(); let knots = curve.knot_vector().knots(); let points = curve.points();
                    let none = Ivl::new(f64::INFINITY, f64::NEG_INFINITY); let (mut point, mut d) = (Box2 { x: none, y: none }, Box2 { x: none, y: none });""",
                    HEAD,
                ),
                Diff("p as f64", "<usize as FloatCast<f64>>::cast(p)", CAST),
                Diff("points.get(i)?;", "*points.get(i)?;", "a copy of the point"),
                Diff(
                    "for (x, &c) in point.iter_mut().zip(pi) { *x = Ivl::new(x.lo.min(c), x.hi.max(c)); }",
                    "point = Box2 { x: grown(point.x, Ivl::from(pi.x)), y: grown(point.y, Ivl::from(pi.y)) };",
                    XY + ". `Ivl::from(c)` has the two ends `c`",
                ),
                Diff("return each();", "return None;", "`spans` calls `each` for `None`"),
                Diff("points.get(i + 1)?;", "*points.get(i + 1)?;", "a copy of the point"),
                Diff(
                    "for ((x, &c0), &c1) in d.iter_mut().zip(pi).zip(pn) { let v = (Ivl::from(c1) - Ivl::from(c0)) * k / gap; *x = Ivl::new(x.lo.min(v.lo), x.hi.max(v.hi)); }",
                    "d = Box2 { x: grown(d.x, step(pi.x, pn.x, k, gap)), y: grown(d.y, step(pi.y, pn.y, k, gap)) };",
                    XY + ", with the functions `step` and `grown`",
                ),
                Diff("", "}", END),
            ),
            ("let points = curve.points(); let none =", "Some(Hull { point, d })"),
        ),
        Pair(
            "hull",
            "Hull::join",
            "lib",
            "joined",
            (
                Diff(
                    "join(self, other: Self) -> Self { let mut out = self; for (x, y) in out.point.iter_mut().zip(other.point) { *x = x.hull(y); } for (x, y) in out.d.iter_mut().zip(other.d) { *x = x.hull(y); } out }",
                    """joined(all: Option<Hull>, h: Hull) -> Hull { match all { None => h, Some(a) => Hull {
                    point: Box2 { x: a.point.x.hull(h.point.x), y: a.point.y.hull(h.point.y) }, d: Box2 { x: a.d.x.hull(h.d.x), y: a.d.y.hull(h.d.y) }, }, } }""",
                    XY + ". With it is the text `all.map_or(h, |acc| acc.join(h))` of each caller",
                ),
            ),
        ),
        Pair(
            "hull",
            "spans",
            "lib",
            "each",
            (
                Diff("|| {", "fn each(curve: &NurbsCurve, s0: usize, s1: usize) -> Option<Hull> { let knots = curve.knot_vector().knots();", HEAD),
                Diff("Hull<D>", "Hull", DIMENSION),
                Diff("for s in s0..=s1 {", "let mut s = s0; while s <= s1 {", "the same numbers in the same order"),
                Diff("piece(curve, s, a, b, true)", "piece(curve, s, a, b)", "the derivative is always asked for"),
                Diff("all.map_or(h, |acc| acc.join(h))", "joined(all, h)", "the function `joined`"),
                Diff("}", "} s += 1;", "the same numbers in the same order"),
            ),
            ("|| { let mut all: Option<Hull<D>> = None;", "all }"),
        ),
        Pair(
            "hull",
            "spans",
            "lib",
            "spans",
            (
                Diff("<const D: usize>", "", DIMENSION),
                Diff("&NurbsCurve<D>", "&NurbsCurve", DIMENSION),
                Diff("Hull<D>", "Hull", DIMENSION),
                Diff("let knots = curve.knots();", "", "`each` and `run_hull` make it"),
                Diff(Cut("let each = || {", "all };", "ca65ec1911f13072"), "", BLOCK),
                Diff("each()", "each(curve, s0, s1)", BORROWS),
                Diff(
                    "if let Some((point, d)) = curve.run_hull_boxes(s0, s1) { return Some(Hull { point, d }); }",
                    "",
                    "THE PROOF DOES NOT COVER THIS: the cache of the curve (`RunTree`). Its text says that the boxes are the same",
                ),
                Diff(Cut("let points = curve.points(); let none =", "Some(Hull { point, d })", "77a19122b567fbc6"), "match run_hull(curve, s0, s1) { Some(h) => Some(h), None => each(curve, s0, s1), }", BLOCK),
            ),
        ),
        Pair(
            "hull",
            "hull_with",
            "lib",
            "run_end",
            (
                Diff("s + knots", "fn run_end(knots: &[f64], s: usize, e: usize, end: f64) -> Option<usize> { Some(s + knots", HEAD),
                Diff(";", ") }", END),
            ),
            ("s + knots.get(s..=e + 1)?", ".max(1) - 1;"),
        ),
        Pair(
            "hull",
            "hull_with",
            "lib",
            "hull_with",
            (
                Diff("<const D: usize>", "", DIMENSION),
                Diff("&NurbsCurve<D>", "&NurbsCurve", DIMENSION),
                Diff(", derivative: bool", "", "the derivative is always asked for"),
                Diff("Hull<D>", "Hull", DIMENSION),
                Diff("curve.knots()", "kv.knots()", "the same: `NurbsCurve::knots`"),
                Diff("Hull<D>", "Hull", DIMENSION),
                Diff("let mut add = |h: Hull<D>| all = Some(all.map_or(h, |acc: Hull<D>| acc.join(h)));", "", "the function `joined`"),
                Diff("let polynomial = !curve.is_rational();", "", WEIGHTS),
                Diff("polynomial &&", "", WEIGHTS),
                Diff("s + knots.get(s..=e + 1)?.partition_point(|&k| k < end).max(1) - 1", "run_end(knots, s, e, end)?", "the block `run_end`"),
                Diff("run.map_or((s, s1), |(s0, _)| (s0, s1))", "match run { None => (s, s1), Some((s0, _)) => (s0, s1), }", "the text of `map_or`"),
                Diff("run.take() { add(spans(curve, s0, s1)?); }", "run { run = None; all = Some(joined(all, spans(curve, s0, s1)?)); }", "the text of `take`, and the function `joined`"),
                Diff("add(piece(curve, s, x, y, derivative)?);", "all = Some(joined(all, piece(curve, s, x, y)?));", "the function `joined`"),
                Diff("add(spans(curve, s0, s1)?);", "all = Some(joined(all, spans(curve, s0, s1)?));", "the function `joined`"),
                Diff(
                    "h.point .iter() .chain(&h.d) .all(|x| x.is_finite()) .then_some(h)",
                    "if h.point.x.is_finite() && h.point.y.is_finite() && h.d.x.is_finite() && h.d.y.is_finite() { Some(h) } else { None }",
                    "the four intervals in the same order, and the text of `then_some`",
                ),
            ),
        ),
        Pair(
            "eval",
            "derivs_over",
            "lib",
            "at",
            (
                Diff("|r: usize, c: usize| ndu.get(r).and_then(|row| row.get(c)).copied();", "fn at(m: &Vec<Vec<Ivl>>, r: usize, c: usize) -> Option<Ivl> { m.get(r)?.get(c).copied() }", HEAD),
            ),
            ("|r: usize, c: usize| ndu", ".copied();"),
        ),
        Pair(
            "eval",
            "derivs_over",
            "lib",
            "table",
            (
                Diff(
                    "fn derivs_over<T: Ranged, const N: usize, const K: usize>( (below, above): (&[f64], &[f64]), u: T, n0: &mut [T; N], nd: &mut [[T; N]; K], ) -> Option<()> { let p = above.len(); let zero = T::lift(0.0);",
                    "fn table(kv: &KnotVector, span: usize, u: Ivl) -> Option<Vec<Vec<Ivl>>> { let p = kv.degree(); let knots = kv.knots(); let zero = Ivl::from(0.0);",
                    HEAD + ". " + WINDOW + ". " + RING,
                ),
                Diff(
                    """let mut left = filled::<_, N>(&zero); let mut right = filled::<_, N>(&zero);
                    for (l, &k) in left.iter_mut().skip(1).zip(below.iter().rev()) { *l = u - T::lift(k); } for (r, &k) in right.iter_mut().skip(1).zip(above) { *r = T::lift(k) - u; }""",
                    "",
                    "each entry is made where it is read, from the same knot",
                ),
                Diff("if size_of::<T>() > 64 { repeat::<_, N>(&repeat::<_, N>(&zero)) } else { [[zero; N]; N] };", "vec![vec![zero; p + 1]; p + 1];", ROWS),
                Diff("*ndu.first_mut()?.first_mut()? = T::lift(1.0);", "put(&mut ndu, 0, 0, Ivl::from(1.0))?;", PUT),
                Diff(
                    "let (rr, high) = (*right.get(r + 1)?, *above.get(r)?); let (ll, low) = (*left.get(j - r)?, *below.get(p - (j - r))?); let den = T::gap(rr, ll, high, low);",
                    """let high = *knots.get(span.checked_add(1 + r)?)?; let low = *knots.get(span.checked_add(1)?.checked_sub(j - r)?)?;
                    let (rr, ll) = (Ivl::from(high) - u, u - Ivl::from(low)); let den = Ivl::from(high) - Ivl::from(low);""",
                    WINDOW + ", and the entries of `right` and `left`. `gap` of `Ivl` is this difference",
                ),
                Diff("*ndu.get_mut(j)?.get_mut(r)? = den;", "put(&mut ndu, j, r, den)?;", PUT),
                Diff("*ndu.get(r)?.get(j - 1)?", "at(&ndu, r, j - 1)?", "the closure `at`"),
                Diff("*ndu.get_mut(r)?.get_mut(j)? = saved + prev * (rr / den);", "put(&mut ndu, r, j, saved + prev * (rr / den))?;", PUT),
                Diff("*ndu.get_mut(j)?.get_mut(j)? = saved;", "put(&mut ndu, j, j, saved)?;", PUT),
                Diff("", "Some(ndu) }", END),
            ),
            ("fn derivs_over<T: Ranged, const N: usize, const K: usize>(", "*ndu.get_mut(j)?.get_mut(j)? = saved; }"),
        ),
        Pair(
            "eval",
            "derivs_over",
            "lib",
            "turn_row",
            (
                Diff(
                    "let mut d = zero; let pk = p - k;",
                    "fn turn_row(ndu: &Vec<Vec<Ivl>>, p: usize, r: usize, k: usize, s1: &Vec<Ivl>, s2: &mut Vec<Ivl>) -> Option<Ivl> { let mut d = Ivl::from(0.0); let pk = p - k;",
                    HEAD + ". " + RING,
                ),
                Diff("*s1.first()?", "*s1.get(0)?", "the same entry"),
                Diff("at(pk + 1, rk)", "at(ndu, pk + 1, rk)", BORROWS),
                Diff("*s2.first_mut()? = v;", "store(s2, 0, v)?;", PUT),
                Diff("at(rk, pk)", "at(ndu, rk, pk)", BORROWS),
                Diff("at(pk + 1, rkj)", "at(ndu, pk + 1, rkj)", BORROWS),
                Diff("*s2.get_mut(j)? = v;", "store(s2, j, v)?;", PUT),
                Diff("at(rkj, pk)", "at(ndu, rkj, pk)", BORROWS),
                Diff("at(pk + 1, r)", "at(ndu, pk + 1, r)", BORROWS),
                Diff("*s2.get_mut(k)? = v;", "store(s2, k, v)?;", PUT),
                Diff("at(r, pk)", "at(ndu, r, pk)", BORROWS),
                Diff("*nd.get_mut(k - 1)?.get_mut(r)? = d;", "Some(d) }", END + ": the caller writes the value"),
            ),
            ("let mut d = zero; let pk = p - k;", "*nd.get_mut(k - 1)?.get_mut(r)? = d;"),
        ),
        Pair(
            "eval",
            "derivs_over",
            "lib",
            "times_all",
            (
                Diff(
                    "for v in row.iter_mut().take(p + 1) { *v = *v * f; }",
                    "fn times_all(row: &mut Vec<Ivl>, f: Ivl) -> Option<()> { for i in 0..row.len() { let v = *row.get(i)?; store(row, i, v * f)?; } Some(()) }",
                    HEAD + ". " + ROWS,
                ),
            ),
            ("for v in row.iter_mut().take(p + 1) {", "*v = *v * f; }"),
        ),
        Pair(
            "eval",
            "derivs_over",
            "lib",
            "derivs_over",
            (
                Diff("<T: Ranged, const N: usize, const K: usize>", "", RING + ". " + ROWS),
                Diff("(below, above): (&[f64], &[f64]), u: T, n0: &mut [T; N], nd: &mut [[T; N]; K]", "kv: &KnotVector, span: usize, u: Ivl, order: usize", WINDOW + ". `order` is `K`. The function gives the two tables"),
                Diff("Option<()>", "Option<(Vec<Ivl>, Vec<Vec<Ivl>>)>", "the function gives the two tables"),
                Diff("let p = above.len(); let zero = T::lift(0.0);", "", "the block `table`"),
                Diff(Cut("let mut left = filled", "*ndu.get_mut(j)?.get_mut(j)? = saved; }", "64727e9c2b5b46a6"), "let ndu = table(kv, span, u)?;", BLOCK),
                Diff(
                    """let at = |r: usize, c: usize| ndu.get(r).and_then(|row| row.get(c)).copied(); *n0 = filled::<_, N>(&zero); *nd = [filled::<_, N>(&zero); K];
                    for (j, v) in n0.iter_mut().enumerate().take(p + 1) { *v = at(j, p)?; } let order = p.min(K);""",
                    """let p = kv.degree(); let zero = Ivl::from(0.0); let mut n0 = Vec::new(); for j in 0..=p { n0.push(at(&ndu, j, p)?); }
                    let mut nd = vec![vec![zero; p + 1]; order]; let top = p.min(order);""",
                    ROWS + ". `order` is `K`, and `top` is the Rust `order`",
                ),
                Diff(
                    "let mut rows = [filled::<_, N>(&zero); 2]; let [first, second] = &mut rows; let (mut s1, mut s2) = (first, second); *s1.first_mut()? = T::lift(1.0); for k in 1..=order {",
                    "let mut s1 = vec![zero; p + 1]; let mut s2 = vec![zero; p + 1]; store(&mut s1, 0, Ivl::from(1.0))?; for k in 1..=top {",
                    "two rows. " + ROWS,
                ),
                Diff(Cut("let mut d = zero; let pk = p - k;", "d = d + v * at(r, pk)?; }", "1b8ffaa1cf912b82"), "let d = turn_row(&ndu, p, r, k, &s1, &mut s2)?;", BLOCK),
                Diff("*nd.get_mut(k - 1)?.get_mut(r)? = d; (s1, s2) = (s2, s1);", "put(&mut nd, k - 1, r, d)?; core::mem::swap(&mut s1, &mut s2);", PUT + ". The two rows change their places"),
                Diff("u128::try_from(p).ok()?", "p", "k is at most 9 and `p` at most 31: each factor is a `usize`"),
                Diff("for (k, row) in nd.iter_mut().enumerate().take(order) {", "for k in 0..top {", "the same rows"),
                Diff("integer::<T>(factor)", "Ivl::from(<usize as FloatCast<f64>>::cast(factor))", "THE TEXT OF `integer` IS NOT COMPARED: for a factor below 2^53, thus an exact double, it gives this interval"),
                Diff("for v in row.iter_mut().take(p + 1) { *v = *v * f; }", "times_all(nd.get_mut(k)?, f)?;", "the block `times_all`"),
                Diff("factor.checked_mul(u128::try_from(p - (k + 1)).ok()?)", "factor.checked_mul(p - (k + 1))", "a `usize`"),
                Diff("Some(())", "Some((n0, nd))", "the function gives the two tables"),
            ),
        ),
        Pair(
            "eval",
            "about",
            "lib",
            "about",
            (
                Diff("<T: Ranged, const D: usize>(q: &[f64; D], w: f64, o: Option<[f64; D]>) -> [T; D]", "(q: Point2, o: Option<Point2>) -> Box2", BOTH + ". " + RING + ". The weight is 1"),
                Diff("let mut r = q.map(T::lift);", "let r = Box2 { x: Ivl::from(q.x), y: Ivl::from(q.y) };", XY),
                Diff(
                    "if let Some(o) = o { for (x, &b) in r.iter_mut().zip(&o) { *x = *x - T::lift(w) * T::lift(b); } } r",
                    "match o { Some(o) => Box2 { x: r.x - Ivl::from(1.0) * Ivl::from(o.x), y: r.y - Ivl::from(1.0) * Ivl::from(o.y) }, None => r, }",
                    XY,
                ),
            ),
        ),
        Pair(
            "eval",
            "moved",
            "lib",
            "moved",
            (
                Diff("<T: Ranged, const D: usize>(mut c: [T; D], o: Option<[f64; D]>) -> [T; D]", "(c: Box2, o: Option<Point2>) -> Box2", BOTH + ". " + RING),
                Diff(
                    "if let Some(o) = o { for (x, &b) in c.iter_mut().zip(&o) { *x = *x + T::lift(b); } } c",
                    "match o { Some(o) => Box2 { x: c.x + Ivl::from(o.x), y: c.y + Ivl::from(o.y) }, None => c, }",
                    XY,
                ),
            ),
        ),
        Pair(
            "eval",
            "derivative_origin",
            "lib",
            "derivative_origin",
            (
                Diff("<const D: usize>(points: &[[f64; D]]) -> Option<[f64; D]>", "(curve: &NurbsCurve, first: usize) -> Option<Point2>", BOTH + ". " + LOCAL),
                Diff(
                    "let first = *points.first()?; let mut o = [0.0; D]; for (c, (oc, &f)) in o.iter_mut().zip(&first).enumerate() { let (mut spread, mut reach) = (0.0_f64, 0.0_f64); for q in points {",
                    """let f = *curve.points().get(first)?; let mut spread = Point2 { x: 0.0, y: 0.0 }; let mut reach = Point2 { x: 0.0, y: 0.0 };
                    for i in 0..=curve.knot_vector().degree() { let q = *curve.points().get(first + i)?;""",
                    "one loop over the points for the two coordinates. " + LOCAL,
                ),
                Diff(
                    "let x = q.get(c).copied().unwrap_or(0.0); spread = spread.max((x - f).abs()); reach = reach.max(x.abs()); } if spread < reach { *oc = f; } } Some(o)",
                    """spread = Point2 { x: spread.x.max((q.x - f.x).abs()), y: spread.y.max((q.y - f.y).abs()) }; reach = Point2 { x: reach.x.max(q.x.abs()), y: reach.y.max(q.y.abs()) }; }
                    Some(Point2 { x: if spread.x < reach.x { f.x } else { 0.0 }, y: if spread.y < reach.y { f.y } else { 0.0 } })""",
                    XY,
                ),
            ),
        ),
        Pair(
            "eval",
            "blend_by",
            "lib",
            "blended",
            (
                Diff(
                    "blend_by<T: Ranged, const D: usize>(mut c: [T; D], alpha: T, q: [T; D]) -> [T; D] { for (x, a) in c.iter_mut().zip(q) { *x = *x + alpha * a; } c",
                    """blended(curve: &NurbsCurve, first: usize, row: &Vec<Ivl>, o: Option<Point2>) -> Option<Box2> { let zero = Ivl::from(0.0); let mut c = Box2 { x: zero, y: zero };
                    for i in 0..=curve.knot_vector().degree() { let q = about(*curve.points().get(first + i)?, o); let v = *row.get(i)?; c = Box2 { x: c.x + v * q.x, y: c.y + v * q.y }; } Some(c)""",
                    "`blend_by` in the loop of `jet_span` over the points, for one order. The Rust text has one loop for all orders: each sum has the same terms in the same order",
                ),
            ),
        ),
        Pair(
            "eval",
            "NurbsCurve::jet_span",
            "lib",
            "jet_span",
            (
                Diff("<T: Ranged, const N: usize, const K: usize>( &self, u: T, span: usize, ) -> Option<([T; D], [[T; D]; K])>", "(curve: &NurbsCurve, u: Ivl, span: usize, order: usize) -> Option<Vec<Box2>>", RING + ". `order` is `K`. " + JETS),
                Diff(
                    "let p = self.degree(); let zero = T::lift(0.0); let mut n0 = [zero; N]; let mut nd = [[zero; N]; K]; derivs_over(self.knot_vector().window(span)?, u, &mut n0, &mut nd)?; let local = span - p..=span; let points = self.points().get(local.clone())?; let o = origin(u, points);",
                    "let kv = curve.knot_vector(); let (n0, nd) = derivs_over(kv, span, u, order)?; let first = span.checked_sub(kv.degree())?; let o = if u.lo < u.hi { Some(*curve.points().get(first)?) } else { None };",
                    WINDOW + ". " + LOCAL + ". The last line is the text of `origin`",
                ),
                Diff("let mut c0 = [zero; D]; let mut c = [[zero; D]; K]; let Some(weights) = self.weights() else {", "", WEIGHTS),
                Diff("o.or_else(|| derivative_origin(points));", "match o { Some(o) => Some(o), None => derivative_origin(curve, first), };", "the text of `or_else`"),
                Diff(
                    """for (i, q) in points.iter().enumerate() { let qd = about(q, 1.0, od); let q0 = if o.is_some() { qd } else { about(q, 1.0, o) }; c0 = blend_by(c0, *n0.get(i)?, q0);
                    for (ck, row) in c.iter_mut().zip(&nd) { *ck = blend_by(*ck, *row.get(i)?, qd); } }""",
                    "let mut out = Vec::new(); out.push(moved(blended(curve, first, &n0, o)?, o)); for k in 0..order { out.push(blended(curve, first, nd.get(k)?, od)?); }",
                    "one sum after the other, by the function `blended`. If `o` is there, `od` is `o`. " + JETS,
                ),
                Diff(Cut("return Some((moved(c0, o), c)); };", "*ck = blend_by(*ck, rk, q); } }", "e6474ee9f712f8a9"), "", WEIGHTS),
                Diff("Some((moved(c0, o), c))", "Some(out)", JETS),
            ),
        ),
        Pair(
            "knots",
            "KnotVector::span_of",
            "lib",
            "span_above",
            (
                Diff("span_of(&self, u: f64, side: Approach) -> usize", "span_above(kv: &KnotVector, u: f64) -> Option<usize>", ABOVE + ". An overflow gives `None` in Rattle: the proof of `mass_joins` for `span_of` shows that there is none"),
                Diff("(self.domain.min(), self.domain.max());", "kv.ends(); let knots = kv.knots();", "the same numbers"),
                Diff("u <= low && (side == Approach::Below || u < low)", "u < low", ABOVE),
                Diff("self.knots", "knots", "the same knots"),
                Diff("&& (side == Approach::Above || u > high)", "", ABOVE),
                Diff("self.knots", "knots", "the same knots"),
                Diff("match side { Approach::Above => self.knots.partition_point(|&k| k <= u), Approach::Below => self.knots.partition_point(|&k| k < u), }", "knots.partition_point(|&k| k <= u)", ABOVE),
                Diff("count - 1", "count.checked_sub(1)", "see the first difference"),
            ),
        ),
        Pair("trig", "Ranged for Ivl::clip", "lib", "clip", (Diff("(self,", "(u: Ivl,", "a name"), Diff("Self", "Ivl", "the same type"), Diff("self.lo", "u.lo", "a name"), Diff("self.hi", "u.hi", "a name"))),
        Pair(
            "eval",
            "join",
            "lib",
            "join_box",
            (
                Diff(
                    "join<T: Ranged, const D: usize>(mut a: [T; D], b: [T; D]) -> [T; D] { for (x, y) in a.iter_mut().zip(b) { *x = x.join(y); } a",
                    "join_box(a: Box2, b: Box2) -> Box2 { Box2 { x: a.x.hull(b.x), y: a.y.hull(b.y) }",
                    XY + ". " + RING + ". `join` of `Ivl` is `hull`",
                ),
            ),
        ),
        Pair(
            "eval",
            "NurbsCurve::jet_over_with",
            "lib",
            "join_jets",
            (
                Diff(
                    "|a: ([T; D], [[T; D]; K]), b: ([T; D], [[T; D]; K])| { let mut d = a.1; for (x, y) in d.iter_mut().zip(b.1) { *x = join(*x, y); } (join(a.0, b.0), d) };",
                    "fn join_jets(a: &Vec<Box2>, b: &Vec<Box2>) -> Option<Vec<Box2>> { let mut out = Vec::new(); for k in 0..a.len() { out.push(join_box(*a.get(k)?, *b.get(k)?)); } Some(out) }",
                    HEAD + ". " + JETS,
                ),
            ),
            ("|a: ([T; D], [[T; D]; K]), b: ([T; D], [[T; D]; K])| {", "(join(a.0, b.0), d) };"),
        ),
        Pair(
            "eval",
            "NurbsCurve::pieces",
            "lib",
            "pieces",
            (
                Diff(
                    "<T: Ranged, R: Copy>( &self, u: T, side: Approach, undefined: R, join: impl Fn(R, R) -> R, eval: impl Fn(T, usize) -> Option<R>, run: impl Fn(usize, usize) -> Option<R>, ) -> R",
                    "(curve: &NurbsCurve, u: Ivl, order: usize) -> Option<Vec<Box2>>",
                    RING + ". " + ABOVE + ". `None` is `undefined`, `join` is `join_jets`, `eval` is `jet_span`, and `run` is `run_hull`: it gives nothing for `K > 1`. " + JETS,
                ),
                Diff("u.ends()", "(u.lo, u.hi)", RING),
                Diff("undefined", "None", "`None` is `undefined`"),
                Diff("self.knot_vector()", "curve.knot_vector()", "a function in place of a method"),
                Diff("eval(u, kv.span_of(lo, side)).unwrap_or(undefined)", "jet_span(curve, u, span_above(kv, lo)?, order)", "`eval` is `jet_span`. " + ABOVE),
                Diff("let mut all: Option<R> = None; let mut add = |r: R| all = Some(all.map_or(r, |acc| join(acc, r)));", "let mut all: Option<Vec<Box2>> = None;", "the loop has the text of `add`"),
                Diff(Cut("let one = |span: usize|", "Some(()) };", "1066651c96265468"), "", RUNS),
                Diff(
                    "let last = kv.span_of(hi, side); let mut span = kv.span_of(lo, side); while span <= last {",
                    "let last = span_above(kv, hi)?; for span in span_above(kv, lo)?..=last {",
                    "the same spans in the same order. " + ABOVE,
                ),
                Diff(
                    "let (Some(&a), Some(&b)) = (knots.get(span), knots.get(span + 1)) else { return undefined; }; if a >= b { span += 1; continue; }",
                    """let (a, b) = (*knots.get(span)?, *knots.get(span + 1)?); if a < b { let a = if a <= low { f64::NEG_INFINITY } else { a }; let b = if b >= high { f64::INFINITY } else { b };
                    let r = jet_span(curve, clip(u, a, b), span, order)?; all = Some(match all { None => r, Some(acc) => join_jets(&acc, &r)?, }); } }""",
                    "the text of the closures `one` and `add` for each span. " + RUNS,
                ),
                Diff(Cut("let whole = lo <= a && b <= hi", "if flush(&mut pending, &mut add).is_none() { return undefined; } all", "0ec91838971d7bcc"), "all", RUNS),
                Diff(".unwrap_or(undefined)", "", "`None` is `undefined`"),
            ),
        ),
        Pair(
            "eval",
            "NurbsCurve::spread",
            "lib",
            "repeats",
            (
                Diff("|range: core::ops::Range<usize>| {", "fn repeats(knots: &[f64], a: usize, b: usize, p: usize) -> bool {", HEAD),
                Diff("", ": f64", "a type"),
                Diff("for &k in ks.get(range).unwrap_or(&[]) {", "for i in a..b { let k = match knots.get(i) { Some(&k) => k, None => return false, };", "the entries of the range. " + SPREAD),
                Diff("run += 1;", "run = run.saturating_add(1);", "a list has fewer than 2^64 entries"),
                Diff("(run, prev) = (1, k);", "run = 1; prev = k;", "two writes in place of one with a pair"),
            ),
            ("|range: core::ops::Range<usize>| {", "return true; } } false }"),
        ),
        Pair(
            "eval",
            "NurbsCurve::spread",
            "lib",
            "spread",
            (
                Diff("<T: Ranged>(&self, u: T)", "(kv: &KnotVector, u: Ivl)", RING + ". It reads only the knots"),
                Diff("u.ends()", "(u.lo, u.hi)", RING),
                Diff("self.knots()", "kv.knots()", "the same knots"),
                Diff("self.knot_vector().ends()", "kv.ends()", "the same numbers"),
                Diff("self.degree()", "kv.degree()", "the same number"),
                Diff(Cut("let repeats = |range", "return true; } } false };", "4dd2481aa0d3bef3"), "", BLOCK),
                Diff("repeats(a..b.min(inner_lo))", "repeats(ks, a, b.min(inner_lo), p)", BORROWS),
                Diff("repeats(a.max(inner_hi)..b)", "repeats(ks, a.max(inner_hi), b, p)", BORROWS),
            ),
        ),
        Pair(
            "eval",
            "meet",
            "lib",
            "meet",
            (
                Diff("<T: Ranged>(x: &mut T, to: T)", "(x: Ivl, to: Ivl) -> Ivl", RING + ". The function gives the new value, and does not write it"),
                Diff("let (a, b) = to.ends(); let (pl, ph) = x.ends(); if a <= ph && b >= pl { *x = x.clip(a, b); }", "if to.lo <= x.hi && to.hi >= x.lo { clip(x, to.lo, to.hi) } else { x }", "the names of the ends, and the new value"),
            ),
        ),
        Pair(
            "eval",
            "centred_on",
            "lib",
            "centred_on",
            (
                Diff("<T: Ranged, const D: usize>( u: T, m: T, mut point: [T; D], mid: [T; D], d1: [T; D], ) -> [T; D]", "(dt: Ivl, point: Box2, mid: Box2, d1: Box2) -> Box2", RING + ". " + BOTH + ". The caller makes `dt`"),
                Diff(
                    "let dt = u - m; for ((x, c), dx) in point.iter_mut().zip(mid).zip(d1) { meet(x, c + dx * dt); } point",
                    "Box2 { x: meet(point.x, mid.x + d1.x * dt), y: meet(point.y, mid.y + d1.y * dt) }",
                    XY + ". The caller makes `dt`",
                ),
            ),
        ),
        Pair(
            "eval",
            "NurbsCurve::centred",
            "lib",
            "jet_over",
            (
                Diff(
                    "centred<T: Ranged, const K: usize>( &self, u: T, side: Approach, jet: ([T; D], [[T; D]; K]), derivs: bool, ) -> ([T; D], [[T; D]; K]) { let (point, mut d) = jet; let Some(&first) = d.first() else { return (point, d); };",
                    """jet_over(curve: &NurbsCurve, u: Ivl, order: usize) -> Vec<Box2> { let whole = Box2 { x: Ivl::whole(), y: Ivl::whole() };
                    let mut j = match pieces(curve, u, order) { Some(j) => j, None => vec![whole; order + 1], };""",
                    "`jet_over_with` with `derivs` false: its call of `pieces` and then `centred`. For the order 0 the result can be wider here: `jet_over_with` then takes the order 1. No caller asks for it. " + JETS,
                ),
                Diff("self.spread(u)", "spread(curve.knot_vector(), u)", "a function in place of a method"),
                Diff("(point, d)", "j", JETS),
                Diff("let (lo, hi) = u.ends();", "", "the names of the ends"),
                Diff("0.5 * lo + 0.5 * hi", "0.5 * u.lo + 0.5 * u.hi", "the names of the ends"),
                Diff("T::lift(m)", "Ivl::from(m)", RING),
                Diff(Cut("let held = self.held_inside(lo, hi);", "meet(x, c + dx * dt); } } } }", "2ab20a319b28afee"), "", "only for `derivs`, which is false"),
                Diff(
                    "self.point_over(T::lift(m), side); (centred_on(u, T::lift(m), point, mid, first), d)",
                    """match pieces(curve, Ivl::from(m), 0) { Some(p) => match p.get(0) { Some(b) => *b, None => whole, }, None => whole, };
                    let first = match j.get(1) { Some(b) => *b, None => return j, }; if let Some(point) = j.get_mut(0) { *point = centred_on(dt, *point, mid, first); } j""",
                    "`point_over` for one parameter: `spread` is false there, and it reads the one span by `point_span`. THE TEXT OF `point_span` IS NOT COMPARED: `jet_span` with the order 0 stands for it. " + JETS,
                ),
            ),
        ),
        Pair(
            "ccurve",
            "Curve2::enclose_derivs_over",
            "lib",
            "meet2",
            (
                Diff("|v: &mut Vec2<Ivl>, h: [Ivl; 2]| { let [x, y] = h; *v = Vec2::new(v.x.narrowed(x), v.y.narrowed(y)); };", "fn meet2(v: Box2, h: Box2) -> Box2 { Box2 { x: v.x.narrowed(h.x), y: v.y.narrowed(h.y) } }", HEAD + ". It gives the new value, and `cut` writes it"),
            ),
            ("|v: &mut Vec2<Ivl>, h: [Ivl; 2]| {", "v.y.narrowed(y)); };"),
        ),
        Pair(
            "ccurve",
            "Curve2::enclose_derivs_over",
            "lib",
            "cut",
            (
                Diff("if let Some(d) = j.d.first_mut() { meet2(d, h.d); }", "fn cut(j: &mut Vec<Box2>, k: usize, h: Box2) { if let Some(v) = j.get_mut(k) { *v = meet2(*v, h); } }", HEAD + ". " + JETS),
            ),
            ("if let Some(d) = j.d.first_mut() {", "meet2(d, h.d); }"),
        ),
        Pair(
            "ccurve",
            "Curve2::enclose_derivs_over",
            "lib",
            "enclose_derivs_over",
            (
                Diff("(&self, t: Ivl) -> CurveJet2<K, Ivl>", "(curve: &NurbsCurve, t: Ivl) -> Vec<Box2>", "the case `Curve2::Nurbs`. " + JETS),
                Diff("self.jet_over::<Ivl, K>(t, Approach::Above); let Self::Nurbs(n) = self else { return j; };", "jet_over(curve, t, K);", "the case `Curve2::Nurbs`"),
                Diff("let meet2 = |v: &mut Vec2<Ivl>, h: [Ivl; 2]| { let [x, y] = h; *v = Vec2::new(v.x.narrowed(x), v.y.narrowed(y)); };", "", BLOCK),
                Diff("hull(n, t.lo, t.hi)", "hull_with(curve, t.lo, t.hi)", "the function `hull` is this call"),
                Diff(
                    "let [x, y] = h.point; j.point = Point2::new(j.point.x.narrowed(x), j.point.y.narrowed(y)); if let Some(d) = j.d.first_mut() { meet2(d, h.d); }",
                    "cut(&mut j, 0, h.point); cut(&mut j, 1, h.d);",
                    "the function `cut`. " + JETS,
                ),
                Diff(
                    "K > 1 && let Some(hd) = derivatives::<2, K>(n, t.lo, t.hi, seed2(&j)) { for (d, h) in j.d.iter_mut().zip(hd).skip(1) { meet2(d, h); }",
                    "K > 1 { let seed = seed2(&j); if let Some(hd) = derivatives::<K>(curve, t.lo, t.hi, seed) { for k in 1..K { if let Some(&[x, y]) = hd.get(k) { cut(&mut j, k + 1, Box2 { x, y }); } } }",
                    "the function `cut` for the orders from 2 on. The dimension is 2. " + JETS,
                ),
            ),
        ),
        Pair(
            "patch",
            "centred_in",
            "lib",
            "add_scaled",
            (
                Diff(
                    "for (k, &x) in b.iter().enumerate() { for (cc, val) in cs.iter_mut().zip(pt.iter().zip(o).map(less).chain([w])) { if let Some(slot) = cc.get_mut(k) { *slot = *slot + x * val; } } }",
                    "fn add_scaled(row: &mut Vec<Ivl>, b: &[Ivl], val: Ivl) { for (slot, &x) in row.iter_mut().zip(b) { *slot = *slot + x * val; } }",
                    HEAD + ", for one coordinate. The Rust text has the loop over the coordinates inside: each entry gets the same terms in the same order",
                ),
            ),
            ("for (k, &x) in b.iter().enumerate() {", "*slot = *slot + x * val; } } }"),
        ),
        Pair(
            "patch",
            "centred_in",
            "lib",
            "less",
            (
                Diff("|(&x, oc): (&f64, f64)|", "fn less(x: f64) -> Ivl { let w = Ivl::from(0.0);", HEAD + ". " + WEIGHTS + ": `wt` and `oc` are 0"),
                Diff("oc", "0.0", WEIGHTS),
                Diff(";", "}", END),
            ),
            ("|(&x, oc): (&f64, f64)|", "Ivl::from(oc);"),
        ),
        Pair(
            "patch",
            "centred_in",
            "lib",
            "power_form",
            (
                Diff(
                    "let zero = Ivl::from(0.0); let mut cs = vec![vec![zero; p + 1]; D + 1]; let mut local_w = Vec::new();",
                    "fn power_form(points: &[Point2], first: usize, nb: &[Vec<Ivl>]) -> Option<(Vec<Ivl>, Vec<Ivl>)> { let zero = Ivl::from(0.0); let mut cx = vec![zero; nb.len()]; let mut cy = vec![zero; nb.len()];",
                    HEAD + ". `nb` has `p + 1` rows. The two coordinates have a row each. " + WEIGHTS,
                ),
                Diff("points.get(first + a)?;", "*points.get(first + a)?;", "a copy of the point"),
                Diff(Cut("let wt = match weights {", "*slot = *slot + x * val; } } }", "e4c87b21a50a0194"), "add_scaled(&mut cx, b, less(pt.x)); add_scaled(&mut cy, b, less(pt.y));", "the functions `less` and `add_scaled`. " + WEIGHTS),
                Diff("", "Some((cx, cy)) }", END),
            ),
            ("let zero = Ivl::from(0.0); let mut cs =", "*slot = *slot + x * val; } } } }"),
        ),
        Pair(
            "patch",
            "centred_in",
            "lib",
            "centred_in",
            (
                Diff("<const D: usize, const L: usize>", "<const L: usize>", DIMENSION),
                Diff("&NurbsCurve<D>", "&NurbsCurve", DIMENSION),
                Diff("Option<Vec<[Ivl; D]>>", "Option<Vec<Box2>> where (): Capacity<L>,", BOTH + ". `Capacity` has the capacities of `Ser`"),
                Diff("!(lo < hi && lo.is_finite() && hi.is_finite()) ||", "", "`centre_in` of `mass_joins` has this test"),
                Diff("TOP", "TOP()", "Rattle has a function for the associated constant"),
                Diff("let knots = kv.knots(); if knot_inside(knots, lo, hi) { return None; } let m = 0.5 * lo + 0.5 * hi;",
                     "let (m, _) = centre_in(kv, lo, hi)?; let knots = kv.knots();",
                     "A TRUE DIFFERENCE: `centre_in` has the text of SCX #1029, `m = short_of(0.5 * lo + 0.5 * hi, lo, hi)`. In the text of this commit `m` can be `hi`, thus the span can be the wrong one. The proof is about the repaired text"),
                Diff("let points = c.weighted_points().unwrap_or_else(|| c.points()); let weights = c.weights();", "let points = c.points();", WEIGHTS),
                Diff(Cut("let o = match weights {", "None => [0.0; D], };", "0f16e5a2d09061c1"), "", WEIGHTS + ": `o` is 0"),
                Diff(Cut("let zero = Ivl::from(0.0); let mut cs =", "*slot = *slot + x * val; } } } }", "9ca2d90786b1fef5"), "let (cx, cy) = power_form(points, first, &nb)?;", BLOCK),
                Diff("let mut sers: Vec<Ser<L>> = cs.iter().take(D).map(|cc| horner(cc, &d)).collect();", "let (sx, sy) = (horner(&cx, &d), horner(&cy, &d));", XY),
                Diff(Cut("if weights.is_some() {", "*x = *x * r + Ser::lift(oc); } }", "88bbb3afe0f5005f"), "", WEIGHTS),
                Diff(
                    "Some((0..=n) .map(|k| core::array::from_fn(|e| sers.get(e).map_or(Ivl::whole(), |x| x.at(k, 0)))) .collect(),)",
                    "let mut out = Vec::new(); for k in 0..=n { out.push(Box2 { x: sx.at(k, 0), y: sy.at(k, 0) }); } Some(out)",
                    XY + ", and a loop for `collect`",
                ),
            ),
        ),
        Pair(
            "patch",
            "curve_centred",
            "lib",
            "curve_centred",
            (
                Diff("<const D: usize>", "", DIMENSION),
                Diff("&NurbsCurve<D>", "&NurbsCurve", DIMENSION),
                Diff("[Ivl; D]", "Box2", BOTH),
                Diff("D,", "", DIMENSION),
                Diff("D,", "", DIMENSION),
            ),
        ),
        Pair(
            "patch",
            "take2",
            "lib",
            "take2",
            (
                Diff("(c: &Curve2, t: Ivl, n: usize) -> Vec<[Ivl; 2]>", "(c: &NurbsCurve, t: Ivl, n: usize) -> Vec<Box2>", "the case `Curve2::Nurbs`"),
                Diff(Cut("match c {", "over_box(o.curve(), at) }),", "586916a3ce07b080"), "if t.lo < t.hi { enclose_derivs_over::<D>(c, t) } else { jet_over(c, t, D) }; let mut out = Vec::new(); if let Some(point) = j.get(0) { out.push(*point); }",
                     "the case `Curve2::OnChart` is not here. " + JETS),
                Diff("_ if t.lo < t.hi => c.enclose_derivs_over::<D>(t), _ => c.jet_over::<Ivl, D>(t, Approach::Above), }; let mut out = vec![[j.point.x, j.point.y]];", "", "see the difference before"),
                Diff("let mut fact = 1.0; for (k, d) in j.d.iter().enumerate().take(n) { fact *= (k + 1) as f64;", "let mut fact: f64 = 1.0; for k in 1..=n { if let Some(d) = j.get(k) { fact *= FloatCast::<f64>::cast(k);", "the same orders: `k` is one more here. " + CAST),
                Diff("[d.x / f, d.y / f]); }", "Box2 { x: d.x / f, y: d.y / f }); } }", BOTH),
            ),
        ),
        Pair(
            "patch",
            "coeffs2",
            "lib",
            "coeffs2",
            (
                Diff("c: &Curve2", "c: &NurbsCurve", "the case `Curve2::Nurbs`"),
                Diff("[Ivl; 2]", "Box2", BOTH),
                Diff("if let Curve2::Nurbs(nc) = c && let Some(out) = curve_centred(nc, t, n)", "if let Some(out) = curve_centred(c, t, n)", "the case `Curve2::Nurbs`"),
            ),
        ),
        # The types and what reads them
        Pair("curve", "NurbsCurve::knot_vector", "lib", "NurbsCurve::knot_vector"),
        Pair("curve", "NurbsCurve::points", "lib", "NurbsCurve::points", (Diff("[f64; D]", "Point2", BOTH),)),
        Pair(
            "hull",
            "struct Homog",
            "lib",
            "struct Homog",
            (Diff("<const D: usize>", "", DIMENSION), Diff("[Ivl; D]", "Box2", BOTH)),
        ),
        Pair(
            "hull",
            "struct Hull",
            "lib",
            "struct Hull",
            (Diff("<const D: usize>", "", DIMENSION), Diff("[Ivl; D]", "Box2", BOTH), Diff("[Ivl; D]", "Box2", BOTH)),
        ),
        # The boxes of the derivatives, with and without weights
        Pair(
            "eval",
            "numerator_off",
            "lib",
            "numerator_off",
            (
                Diff(
                    "(h != p || e != 0.0).then(|| Ivl::from(h) - Ivl::from(p) - Ivl::from(e))",
                    "if h != p || e != 0.0 { Some(Ivl::from(h) - Ivl::from(p) - Ivl::from(e)) } else { None }",
                    "the text of `then`",
                ),
            ),
        ),
        Pair(
            "hull",
            "less",
            "lib",
            "less_of",
            (
                Diff("less<const D: usize>(h: &[f64; D], (w, norm): (f64, f64), o: &[f64; D]) -> [Ivl; D]", "less_of(h: Point2, w: f64, norm: f64, o: Point2) -> [Ivl; 2]", BOTH + ". A name: `less` is the closure of `centred_in`"),
                Diff(
                    "let mut out = [Ivl::from(0.0); D]; for ((x, &h), &o) in out.iter_mut().zip(h).zip(o) { *x = numerator_off(h * norm, w, o).unwrap_or(Ivl::new(0.0, 0.0)); } out",
                    "let none = Ivl::new(0.0, 0.0); [numerator_off(h.x * norm, w, o.x).unwrap_or(none), numerator_off(h.y * norm, w, o.y).unwrap_or(none)]",
                    XY,
                ),
            ),
        ),
        Pair(
            "hull",
            "weight_norm",
            "lib",
            "weight_norm",
            (
                Diff("0.0_f64, f64::max", "0.0, |a: f64, b: f64| a.max(b)", "the function as a closure"),
            ),
        ),
        Pair(
            "hull",
            "exact_norm",
            "lib",
            "exact",
            (Diff("|&x: &f64| {", "fn exact(x: f64, norm: f64) -> bool {", HEAD),),
            ("|&x: &f64| {", "scaled.is_finite()) }"),
        ),
        Pair(
            "hull",
            "exact_norm",
            "lib",
            "exact_norm",
            (
                Diff("<const D: usize>", "", DIMENSION),
                Diff("&NurbsCurve<D>, at: core::ops::RangeInclusive<usize>", "&NurbsCurve, start: usize, last: usize", DIMENSION + ". The two ends of the range"),
                Diff("(weights.get(at.clone())?, weighted.get(at)?)", "(weights.get(start..=last)?, weighted.get(start..=last)?)", "the two ends of the range"),
                Diff(Cut("let exact = |&x: &f64| {", "scaled.is_finite()) };", "26e5d344463da3ea"), "", BLOCK),
                Diff("all(exact)", "all(|&x| exact(x, norm))", BORROWS),
                Diff("weighted.iter().flatten().all(exact)", "weighted.iter().all(|h| exact(h.x, norm) && exact(h.y, norm))", XY),
            ),
        ),
        Pair(
            "hull",
            "continued",
            "lib",
            "continued",
        ),
        Pair(
            "hull",
            "boxes_over",
            "lib",
            "quotient_order",
            (
                Diff(
                    "let mut num = a_boxes.get(k).copied().unwrap_or([zero; D]);",
                    "fn quotient_order(a_boxes: &[[Ivl; 2]], w_boxes: &[[Ivl; 1]], w: Ivl, c: &[[Ivl; 2]], d1: &[Ivl; 2], k: usize) -> Option<[Ivl; 2]> { let zero = Ivl::from(0.0); let mut num = a_boxes.get(k).copied().unwrap_or([zero; 2]);",
                    HEAD + ". " + DIMENSION,
                ),
                Diff("", ": f64", "a type"),
                Diff("((k + 1 - i) as f64)", "<usize as FloatCast<f64>>::cast(k + 1 - i)", CAST),
                Diff("(i as f64)", "<usize as FloatCast<f64>>::cast(i)", CAST),
                Diff("let mut ck = num.map(|v| v / w);", "let [x, y] = num; let mut ck = [x / w, y / w];", XY),
                Diff("&d1", "d1", BORROWS),
                Diff("c.push(ck);", "Some(ck) }", END + ": the caller pushes the value"),
            ),
            ("let mut num = a_boxes.get(k)", "c.push(ck);"),
        ),
        Pair(
            "hull",
            "boxes_over",
            "lib",
            "rational_boxes",
            (
                Diff(
                    "let p = curve.degree(); let kv = curve.knot_vector();",
                    "fn rational_boxes<const K: usize>(curve: &NurbsCurve, ws: &[f64], x: f64, y: f64, over: Ivl, seed: ([Ivl; 2], [Ivl; 2])) -> Option<[[Ivl; 2]; K]> { let p = curve.degree(); let kv = curve.knot_vector();",
                    HEAD,
                ),
                Diff("exact_norm(curve, start..=last)?", "exact_norm(curve, start, last)?", "the two ends of the range"),
                Diff("let mut a_boxes = hodograph_boxes(curve, x, y, |i| {", "let mut a_boxes = hodograph_boxes(curve, x, y, |i| -> Option<[Ivl; 2]> {", "Rattle needs the type of the result for the contract of a closure"),
                Diff("ws.get(i)?", "*ws.get(i)?", "the same number"),
                Diff("less(stored.get(i)?, (w, norm), &o)", "less_of(*stored.get(i)?, w, norm, o)", "the arguments of `less_of`"),
                Diff("|i| Some([Ivl::from(ws.get(i)? * norm)])", "|i| -> Option<[Ivl; 1]> { Some([Ivl::from(*ws.get(i)? * norm)]) }", "Rattle needs the type of the result for the contract of a closure"),
                Diff("let w = w_boxes.first()?[0];", "let [w] = *w_boxes.first()?;", "the one entry"),
                Diff("[Ivl; D]", "[Ivl; 2]", DIMENSION),
                Diff(
                    "c.push(core::array::from_fn(|j| { point.get(j).copied().unwrap_or_else(Ivl::whole) - Ivl::from(o.get(j).copied().unwrap_or(f64::NAN)) })); let zero = Ivl::from(0.0);",
                    "let [px, py] = point; c.push([px - Ivl::from(o.x), py - Ivl::from(o.y)]);",
                    XY + ". `quotient_order` makes `zero`",
                ),
                Diff(Cut("let mut num = a_boxes.get(k)", "*v = Ivl::new(lo, hi); } } }", "8241fd84a32a94c5"), "let ck = quotient_order(&a_boxes, &w_boxes, w, &c, &d1, k)?;", BLOCK),
                Diff(
                    "for (slot, b) in out.iter_mut().zip(c.iter().skip(1)) { *slot = *b; }",
                    "let mut out = [[Ivl::from(0.0); 2]; K]; for k in 0..K { *out.get_mut(k)? = *c.get(k + 1)?; } Some(out)",
                    "the same writes by an index: `c` has K + 1 entries. The function gives the value of `out`",
                ),
            ),
            ("let p = curve.degree(); let kv = curve.knot_vector();", "zip(c.iter().skip(1)) { *slot = *b; } }"),
        ),
        Pair(
            "hull",
            "boxes_over",
            "lib",
            "all_finite",
            (
                Diff(
                    "boxes.iter().flatten().all(|v| v.is_finite())",
                    "fn all_finite(boxes: &[[Ivl; 2]]) -> bool { for (_, b) in boxes.iter().enumerate() { let [x, y] = *b; if !(x.is_finite() && y.is_finite()) { return false; } } true }",
                    HEAD + ". A loop for `all`: the intervals in the same order",
                ),
            ),
            ("boxes.iter().flatten()", "all(|v| v.is_finite())"),
        ),
        Pair(
            "hull",
            "boxes_over",
            "lib",
            "boxes_over",
            (
                Diff("<const D: usize, const K: usize>", "<const K: usize>", DIMENSION),
                Diff("&NurbsCurve<D>", "&NurbsCurve", DIMENSION),
                Diff("([Ivl; D], [Ivl; D])", "([Ivl; 2], [Ivl; 2])", DIMENSION),
                Diff("[[Ivl; D]; K]", "[[Ivl; 2]; K]", DIMENSION),
                Diff("|t: f64| {", "|t: f64| -> f64 {", "Rattle needs the type of the result for the contract of a closure"),
                Diff("[[Ivl::from(0.0); D]; K]", "[[Ivl::from(0.0); 2]; K]", DIMENSION),
                Diff("|i| Some(points.get(i)?.map(Ivl::from))", "|i| -> Option<[Ivl; 2]> { Some(boxed_point(*points.get(i)?)) }", "`boxed_point` is `[f64; 2]::map(Ivl::from)`. Rattle needs the type of the result for the contract of a closure"),
                Diff("boxes.iter().flatten().all(|v| v.is_finite())", "all_finite(&boxes)", "the block `all_finite`"),
                Diff("for (slot, b) in out.iter_mut().zip(&boxes) { *slot = *b; }", "for k in 0..K { if let Some(b) = boxes.get(k) { if let Some(slot) = out.get_mut(k) { *slot = *b; } } }", "the same writes by an index"),
                Diff(Cut("let p = curve.degree(); let kv = curve.knot_vector();", "zip(c.iter().skip(1)) { *slot = *b; } }", "a5f0f86875ccd1f1"), "out = rational_boxes(curve, ws, x, y, over, seed)?; }", BLOCK),
                Diff("out.iter().flatten().all(|v| v.is_finite()).then_some(out)", "if all_finite(&out) { Some(out) } else { None }", "the block `all_finite`, and the text of `then_some`"),
            ),
        ),
        Pair(
            "hull",
            "derivatives",
            "lib",
            "derivatives",
            (
                Diff("<const D: usize, const K: usize>", "<const K: usize>", DIMENSION),
                Diff("&NurbsCurve<D>", "&NurbsCurve", DIMENSION),
                Diff("([Ivl; D], [Ivl; D])", "([Ivl; 2], [Ivl; 2])", DIMENSION),
                Diff("[[Ivl; D]; K]", "[[Ivl; 2]; K]", DIMENSION),
            ),
        ),
        Pair(
            "ccurve",
            "seed2",
            "lib",
            "seed2",
            (
                Diff("<const K: usize>(j: &CurveJet2<K, Ivl>)", "(j: &Vec<Box2>)", JETS),
                Diff(
                    "let w = Ivl::whole(); let d = j.d.first().map_or([w; 2], |d| [d.x, d.y]); ([j.point.x, j.point.y], d)",
                    "let whole = Box2 { x: Ivl::whole(), y: Ivl::whole() }; let point = j.get(0).copied().unwrap_or(whole); let d = j.get(1).copied().unwrap_or(whole); ([point.x, point.y], [d.x, d.y])",
                    JETS + ". The text of `map_or`",
                ),
            ),
        ),
        Pair(
            "curve",
            "NurbsCurve::weights",
            "lib",
            "NurbsCurve::weights",
        ),
        Pair("curve", "NurbsCurve::weighted_points", "lib", "NurbsCurve::weighted_points", (Diff("[f64; D]", "Point2", BOTH),)),
        Pair("curve", "struct Rational", "lib", "struct Rational", (Diff("<const D: usize>", "", DIMENSION), Diff("[f64; D]", "Point2", BOTH))),
        Pair(
            "curve",
            "struct NurbsCurve",
            "lib",
            "struct NurbsCurve",
            (
                Diff("<const D: usize>", "", DIMENSION),
                Diff("[f64; D]", "Point2", BOTH),
                Diff("<D>", "", DIMENSION),
                Diff(", span_tree: OnceLock<Arc<SpanTree<D>>>, run_tree: OnceLock<Arc<RunTree<D>>>", "", "the two caches of the curve. Only `run_hull_boxes` reads one of them: see `spans`"),
            ),
        ),
    ),
    own={
        "Point2": "`[f64; 2]`",
        "Box2": "`[Ivl; 2]`",
        "store": "`*row.get_mut(c)? = v`: a write to an entry of a row",
        "put": "`*m.get_mut(r)?.get_mut(c)? = v`: a write to an entry of a table",
        "boxed_point": "`[f64; 2]::map(Ivl::from)`",
    },
)
