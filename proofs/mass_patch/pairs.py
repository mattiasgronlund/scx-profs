# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_patch`: the arithmetic of `patch.rs`, at the commit of SCX #1030.

`nurbs` is in blocks in Rattle. The pair of `nurbs` has the text of each block as a `Cut`, and the pair of each block compares that text.

Not proved in `mass_patch`: that the number `m` of `own_copy` is a whole number (the contract says that it is the floor of the quotient, or one
less or more); when `nurbs` returns `Err` (only that the error is `Table`); and that `KnotVector` and `NurbsSurface` guarantee `IsSurface`."""
from compare_mass import Crate, Cut, Diff, Pair

CAPACITY = "Rattle's trait `Capacity` stands for the calculation of `TOP` when Rust compiles"
TOP = "a constant function of `Capacity` stands for the constant `TOP`"
LIFT = "`lift` of this crate is `Ser::lift` with a promise on all coefficients"
BRACES = "Rattle needs braces for the contract of a closure"
NAMED = "a pattern in the parameters is a name in Rattle, and the first lines of the body have the pattern"
HEAD = "a block of `nurbs` is a function in Rattle"
END = "the end of the function of the block"
ARGUMENT = "the name that the function of the block gives to this value"
ENTRY = "`ControlNet::get`: a net is a list of its rows in Rattle"
READS = "what `nurbs` reads from `NurbsSurface` is an argument in Rattle: the knots, the degrees, the spans, the points and the weights"
CONST_L = "<const L: usize>"


def block(name, copy, first, last, head, *diffs, end="}"):
    """The text of `name` from `first` to `last` is the body of the Rattle function `copy`."""
    return Pair("patch", name, "lib", copy, (Diff("", head + " {", HEAD), *diffs, Diff("", end, END)), (first, last))


CRATE = Crate(
    commit="c4a1b1b5b6",
    rust={"patch": "crates/scx-mass/src/patch.rs", "breaks": "crates/scx-mass/src/breaks.rs"},
    rattle={"lib": "src/lib.rt"},
    pairs=(
        Pair(
            "patch",
            "own_copy",
            "lib",
            "own_copy",
            (Diff("", "where (): Capacity<L>,", CAPACITY), Diff("", "()", TOP), Diff("", "()", TOP)),
        ),
        Pair(
            "patch",
            "copy_start",
            "lib",
            "copy_start",
            (Diff("[base, last]: [f64; 2]", "ends: [f64; 2]", NAMED), Diff("", "let [base, last] = ends;", NAMED)),
        ),
        Pair(
            "breaks",
            "cuts_within",
            "lib",
            "cuts_within",
            (
                Diff("(lo, hi): (f64, f64)", "range: (f64, f64)", NAMED),
                Diff("", "let (lo, hi) = range;", NAMED),
                Diff("patch::copy_start", "copy_start", "the two functions are in one file in Rattle"),
            ),
        ),
        Pair(
            "patch",
            "basis",
            "lib",
            "basis",
            (Diff("", "{", BRACES), Diff("", "}", BRACES), Diff("", "{", BRACES), Diff("", "}", BRACES)),
        ),
        Pair(
            "patch",
            "horner",
            "lib",
            "horner",
            (Diff("", "where (): Capacity<L>,", CAPACITY), Diff("Ser::lift(0.0)", "lift(0.0)", LIFT), Diff("", "()", TOP)),
        ),
        Pair(
            "patch",
            "bounds",
            "lib",
            "bounds",
            (Diff("<'w>(w: impl IntoIterator<Item = &'w f64>)", "(w: &[f64])", "each call gives a slice or a reference to a `Vec`"),),
        ),
        Pair(
            "patch",
            "nurbs",
            "lib",
            "nurbs",
            (
                Diff(
                    "n: &NurbsSurface<3>",
                    "ku: &[f64], p: usize, i: usize, kv: &[f64], q: usize, j: usize, plain: &[Vec<[f64; 3]>],"
                    " weighted: Option<&[Vec<[f64; 3]>]>, weights: Option<&[Vec<f64>]>",
                    READS,
                ),
                Diff(", near: Point2", "", "the spans `i` and `j` are arguments: `KnotVector::span` finds them from `near`"),
                Diff("P3<L>", "[Ser<L>; 3]", "the same type"),
                Diff("", "where (): Capacity<L>,", CAPACITY),
                Diff(
                    """let (ku, kv) = (n.knot_vector(ParamAxis::U), n.knot_vector(ParamAxis::V));
                    let (p, q) = (ku.degree(), kv.degree());
                    let i = ku.span(near.x, Approach::Above).map_err(|_| PatchFail::Table)?;
                    let j = kv.span(near.y, Approach::Above).map_err(|_| PatchFail::Table)?;""",
                    "",
                    READS,
                ),
                Diff("ku.knots()", "ku", READS),
                Diff("kv.knots()", "kv", READS),
                Diff("let (i0, j0) = (i.", "let i0 = i.", "two `let` in place of one with a pair"),
                Diff(", j.checked_sub", "; let j0 = j.checked_sub", "two `let` in place of one with a pair"),
                Diff("); let zero = Ivl::from(0.0);", ";", "`coefficients` has this `let`"),
                Diff("n.weighted_points().unwrap_or_else(|| n.points())", "weighted.unwrap_or(plain)", READS),
                Diff("let weights = n.weights();", "", READS),
                Diff("n.points().get(i0, j0)", "entry(plain, i0, j0)", ENTRY),
                Diff(
                    Cut("let mut c = vec!", "*slot = *slot + x * r; } } } }", "54285aa9a8b4586f"),
                    "let (mut c, local_w) = coefficients(points, weights, &o, i0, j0, &nu, &nv, comps)?;",
                    "the block `coefficients`",
                ),
                Diff(Cut("let mut shift = [0.0; 3];", "* w; } } } } }", "22fadc32ade36fcf"), "let shift = recentre(&mut c);", "the block `recentre`"),
                Diff("Ser::lift(mu)", "lift(mu)", LIFT),
                Diff("Ser::lift(mv)", "lift(mv)", LIFT),
                Diff(Cut("let mut pv =", "pv.push(next); }", "9437ba9f79b8ca4b"), "let pv = powers(&dv, q);", "the block `powers`"),
                Diff(Cut("let comp = |cc: &Vec<Vec<Ivl>>| -> Ser<L> {", "} acc };", "a1740fa47519928c"), "", "the closure is the function `comp`"),
                Diff(Cut("let mut out = [", "*o = comp(cc); }", "333e27701421e51d"), "let out = components(&c, &pv, &du);", "the block `components`"),
                Diff("let mut w = comp(cw);", "let w = clipped(comp(cw, &pv, &du), ku, i, u0, kv, j, v0, &local_w);", "the function `comp` and the block `clipped`"),
                Diff(Cut("let on = |kv: &scx_nurbs::KnotVector", "a <= x.lo && x.hi <= b) };", "77b72cb88f13d183"), "", "the closure is the function `on`"),
                Diff(Cut("if on(ku, i, u0)", "w = w.clip_constant(lo, hi); } }", "c14ee661e483b776"), "", "the block `clipped`"),
                Diff("Ser::lift(1.0)", "lift(1.0)", LIFT),
                Diff(
                    """let mut k = 0;
                    Ok(out.map(|s| {
                        let oc = o.get(k).copied().unwrap_or(0.0);
                        let d = shift.get(k).copied().unwrap_or(0.0);
                        k += 1;
                        s * r + Ser::lift(oc) + Ser::lift(d)
                    }))""",
                    """let [x, y, z] = out; let [ox, oy, oz] = o; let [dx, dy, dz] = shift;
                    Ok([around(&x, &r, ox, dx), around(&y, &r, oy, dy), around(&z, &r, oz, dz)])""",
                    "`map` over three components, with the component of `o` and of `shift` at the same place",
                ),
            ),
        ),
        # The blocks of `nurbs`
        block(
            "nurbs",
            "coefficients",
            "let mut c = vec!",
            "*slot = *slot + x * r; } } } }",
            "fn coefficients(points: &[Vec<[f64; 3]>], weights: Option<&[Vec<f64>]>, o: &[f64; 3], i0: usize, j0: usize, nu: &[Vec<Ivl>],"
            " nv: &[Vec<Ivl>], comps: usize) -> Result<(Vec<Vec<Vec<Ivl>>>, Vec<f64>), PatchFail>",
            Diff("", "let zero = Ivl::from(0.0);", "`nurbs` has this `let` before the block"),
            Diff("q + 1", "nv.len()", "`basis` gives `q + 1` polynomials"),
            Diff("p + 1", "nu.len()", "`basis` gives `p + 1` polynomials"),
            Diff("q + 1", "nv.len()", "`basis` gives `q + 1` polynomials"),
            Diff("for r in &mut row { r.fill(zero); }", "reset(&mut row, zero);", "the block `reset`"),
            Diff(
                Cut("for (b, bv) in nv", "* val; } } }", "abd7631bf3086007"),
                "net_row(points, weights, o, i0 + a, j0, nv, &mut row, &mut local_w)?;",
                "the block `net_row`",
            ),
            Diff(Cut("for (cc, rc) in c", "* r; } } }", "03928d351280a655"), "add_net(&mut c, bu, &row);", "the block `add_net`"),
            end="Ok((c, local_w)) }",
        ),
        block(
            "nurbs",
            "reset",
            "for r in &mut row {",
            "r.fill(zero); }",
            "fn reset(row: &mut Vec<Vec<Ivl>>, zero: Ivl)",
            Diff("&mut row", "row.iter_mut()", "the same items, one by one"),
        ),
        block(
            "nurbs",
            "net_row",
            "for (b, bv) in nv",
            "* val; } } }",
            "fn net_row(points: &[Vec<[f64; 3]>], weights: Option<&[Vec<f64>]>, o: &[f64; 3], at: usize, j0: usize, nv: &[Vec<Ivl>],"
            " row: &mut Vec<Vec<Ivl>>, local_w: &mut Vec<f64>) -> Result<(), PatchFail>",
            Diff("points.get(i0 + a, ", "entry(points, at, ", ENTRY + ". `at` is `i0 + a`"),
            Diff("ws.get(i0 + a, ", "entry(ws, at, ", ENTRY + ". `at` is `i0 + a`"),
            Diff(Cut("let w = Ivl::from(wt.unwrap_or(1.0));", ".chain(wt.map(Ivl::from));", "e98909364a8feeab"), "let vals = values(pt, o, wt);", "the block `values`"),
            Diff(Cut("for (rc, val) in row", "* val; } }", "d1444fc759845459"), "add_point(row, bv, &vals);", "the block `add_point`"),
            end="Ok(()) }",
        ),
        block(
            "nurbs",
            "values",
            "let w = Ivl::from(wt.unwrap_or(1.0));",
            ".chain(wt.map(Ivl::from));",
            "fn values(pt: &[f64; 3], o: &[f64; 3], wt: Option<f64>) -> Vec<Ivl>",
            Diff(
                "let vals = pt.iter().zip(o).map(|(&x, oc)| Ivl::from(x) - w * Ivl::from(oc)).chain(wt.map(Ivl::from));",
                """let [x, y, z] = *pt;
                let [ox, oy, oz] = *o;
                let mut vals = vec![Ivl::from(x) - w * Ivl::from(ox), Ivl::from(y) - w * Ivl::from(oy), Ivl::from(z) - w * Ivl::from(oz)];
                if let Some(w) = wt { vals.push(Ivl::from(w)); }""",
                "a list of the values that the iterator gives: the three coordinates, and then the weight, if there is one",
            ),
            end="vals }",
        ),
        block(
            "nurbs",
            "add_point",
            "for (rc, val) in row",
            "* val; } }",
            "fn add_point(row: &mut Vec<Vec<Ivl>>, bv: &[Ivl], vals: &[Ivl])",
            Diff("(rc, val)", "(rc, &val)", "`vals` is a list, not an iterator"),
            Diff("for (slot, &y) in rc.iter_mut().zip(bv) { *slot = *slot + y * val; }", "add_scaled(rc, bv, val);", "the block `add_scaled`"),
        ),
        block(
            "nurbs",
            "add_scaled",
            "for (slot, &y) in rc",
            "* val; }",
            "fn add_scaled(row: &mut Vec<Ivl>, b: &[Ivl], val: Ivl)",
            Diff("rc", "row", ARGUMENT),
            Diff("bv", "b", ARGUMENT),
        ),
        block(
            "nurbs",
            "add_net",
            "for (cc, rc) in c",
            "* r; } } }",
            "fn add_net(c: &mut Vec<Vec<Vec<Ivl>>>, bu: &[Ivl], row: &[Vec<Ivl>])",
            Diff("&row", "row", "the argument is a reference"),
            Diff(Cut("for (ck, &x) in cc", "* r; } }", "24d2052c011b72ee"), "add_grid(cc, bu, rc);", "the block `add_grid`"),
        ),
        block(
            "nurbs",
            "add_grid",
            "for (ck, &x) in cc",
            "* r; } }",
            "fn add_grid(cc: &mut Vec<Vec<Ivl>>, bu: &[Ivl], rc: &[Ivl])",
            Diff("for (slot, &r) in ck.iter_mut().zip(rc) { *slot = *slot + x * r; }", "scale_into(ck, rc, x);", "the block `scale_into`"),
        ),
        block(
            "nurbs",
            "scale_into",
            "for (slot, &r) in ck",
            "* r; }",
            "fn scale_into(row: &mut Vec<Ivl>, rc: &[Ivl], x: Ivl)",
            Diff("ck", "row", ARGUMENT),
        ),
        block(
            "nurbs",
            "recentre",
            "let mut shift = [0.0; 3];",
            "* w; } } } } }",
            "fn recentre(c: &mut Vec<Vec<Vec<Ivl>>>) -> [f64; 3]",
            Diff(Cut("for (k, sh) in shift", "*sh = d; } }", "65c8b02ec1307e4a"), "shift = centre(c, w00);", "the block `centre`"),
            Diff(
                "for (cc, &d) in c.iter_mut().zip(&shift) {",
                "for (k, cc) in c.iter_mut().enumerate() { if let Some(&d) = shift.get(k) {",
                "the same pairs: the contract of this `zip` in Rattle does not say that a component after the end of `shift` keeps its value",
            ),
            Diff(
                "for (row, wrow) in cc.iter_mut().zip(&cw) { for (x, &w) in row.iter_mut().zip(wrow) { *x = *x - Ivl::from(d) * w; } }",
                "less_weight(cc, d, &cw); }",
                "the block `less_weight`, and the end of the `if let`",
            ),
            end="shift }",
        ),
        block(
            "nurbs",
            "centre",
            "for (k, sh) in shift",
            "*sh = d; } }",
            "fn centre(c: &[Vec<Vec<Ivl>>], w00: f64) -> [f64; 3]",
            Diff("", "let mut shift = [0.0; 3];", "the value of `shift` before the block"),
            end="shift }",
        ),
        block(
            "nurbs",
            "less_weight",
            "for (row, wrow) in cc",
            "* w; } }",
            "fn less_weight(cc: &mut Vec<Vec<Ivl>>, d: f64, cw: &[Vec<Ivl>])",
            Diff("&cw", "cw", "the argument is a reference"),
            Diff("for (x, &w) in row.iter_mut().zip(wrow) { *x = *x - Ivl::from(d) * w; }", "less_scaled(row, d, wrow);", "the block `less_scaled`"),
        ),
        block("nurbs", "less_scaled", "for (x, &w) in row", "* w; }", "fn less_scaled(row: &mut Vec<Ivl>, d: f64, wrow: &[Ivl])"),
        block(
            "nurbs",
            "powers",
            "let mut pv =",
            "pv.push(next); }",
            f"fn powers{CONST_L}(dv: &Ser<L>, q: usize) -> Vec<Ser<L>> where (): Capacity<L>,",
            Diff("Ser::lift(1.0)", "lift(1.0)", LIFT),
            Diff("dv, |x| *x * dv", "*dv, |x| *x * *dv", "the argument is a reference"),
            end="pv }",
        ),
        block(
            "nurbs",
            "comp",
            "let rows: Vec<Ser<L>> =",
            "} acc",
            f"fn comp{CONST_L}(cc: &Vec<Vec<Ivl>>, pv: &[Ser<L>], du: &Ser<L>) -> Ser<L> where (): Capacity<L>,",
            Diff(
                "|row| { row.iter().zip(&pv).fold(Ser::lift(0.0), |acc, (&x, d)| acc + d.scale(x)) }",
                "|row| row_series(row, pv)",
                "the block `row_series`",
            ),
            Diff(Cut("let mut acc =", "} acc", "4b36149306a17bdf"), "horner_series(&rows, du)", "the block `horner_series`"),
        ),
        block(
            "nurbs",
            "row_series",
            "row.iter().zip(&pv)",
            "d.scale(x))",
            f"fn row_series{CONST_L}(row: &[Ivl], pv: &[Ser<L>]) -> Ser<L> where (): Capacity<L>,",
            Diff("&pv", "pv", "the argument is a reference"),
            Diff("Ser::lift(0.0)", "lift(0.0)", LIFT),
        ),
        block(
            "nurbs",
            "horner_series",
            "let mut acc =",
            "} acc",
            f"fn horner_series{CONST_L}(rows: &[Ser<L>], du: &Ser<L>) -> Ser<L> where (): Capacity<L>,",
            Diff("Ser::lift(0.0)", "lift(0.0)", LIFT),
            Diff("acc * du", "acc * *du", "the argument is a reference"),
        ),
        block(
            "nurbs",
            "components",
            "let mut out = [",
            "*o = comp(cc); }",
            f"fn components{CONST_L}(c: &[Vec<Vec<Ivl>>], pv: &[Ser<L>], du: &Ser<L>) -> [Ser<L>; 3] where (): Capacity<L>,",
            *(Diff("Ser::lift(0.0)", "lift(0.0)", LIFT) for _ in range(3)),
            Diff("&c", "c", "the argument is a reference"),
            Diff("comp(cc)", "comp(cc, pv, du)", "the closure `comp` has `pv` and `du` from `nurbs`"),
            end="out }",
        ),
        block(
            "nurbs",
            "on",
            "let k = kv.knots();",
            "a <= x.lo && x.hi <= b)",
            "fn on(k: &[f64], s: usize, x: Ivl) -> bool",
            Diff(
                "let k = kv.knots(); matches!((k.get(s), k.get(s + 1)), (Some(&a), Some(&b)) if a <= x.lo && x.hi <= b)",
                "let (Some(&a), Some(&b)) = (k.get(s), k.get(s + 1)) else { return false; }; a <= x.lo && x.hi <= b",
                "`matches!` with a condition is the `let .. else` and then the condition; the argument is the list of the knots",
            ),
        ),
        block(
            "nurbs",
            "clipped",
            "if on(ku, i, u0)",
            "w = w.clip_constant(lo, hi); } }",
            f"fn clipped{CONST_L}(w: Ser<L>, ku: &[f64], i: usize, u0: Ivl, kv: &[f64], j: usize, v0: Ivl, local_w: &[f64]) -> Ser<L>"
            " where (): Capacity<L>,",
            Diff("", "let mut w = w;", "`nurbs` has `let mut w`"),
            Diff("&local_w", "local_w", "the argument is a reference"),
            end="w }",
        ),
        block(
            "nurbs",
            "around",
            "s * r + Ser::lift(oc)",
            "Ser::lift(d)",
            f"fn around{CONST_L}(s: &Ser<L>, r: &Ser<L>, oc: f64, d: f64) -> Ser<L> where (): Capacity<L>,",
            Diff("s * r + Ser::lift(oc) + Ser::lift(d)", "*s * *r + lift(oc) + lift(d)", LIFT + "; the arguments are references"),
        ),
        # The types
        *(Pair("patch", n, "lib", n) for n in ("enum PatchFail", "type Poly")),
    ),
    own={
        "FloatTests": "the trait of `is_finite`",
        "FloatTests for Real": "`is_finite` of `f64`",
        "Neighbour": "the trait of `next_down`",
        "Neighbour for Real": "`next_down` of `f64`, by its bits",
        "lift": "`Ser::lift` with a promise on all coefficients: `d` in the constant term",
        "entry": "`ControlNet::get`: a net is a list of its rows",
    },
)
