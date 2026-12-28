# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_slit`: the strips of a face with a slit, at the commit of the SCX branch `mass-close-knots`."""
from compare_mass import Const, Crate, Cut, Diff, Pair

NAMED = "a pattern in the parameters is a name in Rattle, and the first lines of the body have the pattern"
SURFACE = "the surface is any type with the functions of the trait"
MODEL = "a face, its surface and the model of the two are one value in Rattle"
FAIL = "no case of `MassError` but this one comes from the text here"
BORROW = "Rust copies a handle of the face and the references of the curves. The model has the values themselves, and takes references"
MEMO = "a function of the trait `Memo`: its promise is a premise"
CRUDE = "the function `crude_value` of `mass_strip` has these lines"
FORMULA = "the function `formula_value` has these lines (see its pair)"
PAST = "the function `past_value` has these lines (see its pair)"
HEAD = "a part of `strip_value` is a function in Rattle"
END = "the end of the function of the part"
WITHIN = "`strip_value` has this closure at the top"
EVAL = "the function of `Evaluated` by its Rust name"
TYPED = "Rattle needs the types for the contract of a closure"
UNREAD = "no compared text reads this: Rattle refuses a field or a variant that is not there"
POINT = "each value here has the type `f64`"
CLIP = "the method is a function of its part, for the one length of a series that is used here"
LOOPED = "a function of the trait `Looped`: its promise is a premise"
MODEL_CURVES = "the curves are type parameters: the text reads them only by the functions of the traits"

CRATE = Crate(
    commit="2572d42bf56530dbdaec9ebc6d428d0f8e444a6a",
    rust={
        "enclose": "crates/scx-mass/src/enclose.rs",
        "breaks": "crates/scx-mass/src/breaks.rs",
        "tseries": "crates/scx-mass/src/tseries.rs",
        "vector3d": "crates/scx-num/src/vector3d.rs",
    },
    rattle={"lib": "src/lib.rt", "face": "src/slits/face.rt", "lost": "src/slits/lost.rt", "cut": "src/slits/cut.rt", "outline": "src/slits/outline.rt", "corner": "src/slits/corner.rt", "reach": "src/slits/reach.rt", "making": "src/slits/making.rt"},
    consts=(
        Const("MAX_PATCHES", "enclose", "cut"),
        Const("Slits::NONE", "enclose", "making"),
        Const(
            "COUNTED",
            "breaks",
            "cut",
            "const COUNTED: f64 = 4_503_599_627_370_496.0;",
            "const COUNTED: Real = 4_503_599_627_370_496.0;",
            "the constant is in the function `told` in Rust, and in the file in Rattle",
        ),
        Const("strip::STRIP_ORDER", "enclose", "lib"),
        Const(
            "slits::SMALL",
            "tseries",
            "lib",
            "const SMALL: usize = len(SMALL_TOP + 1);",
            "const SMALL: usize = 21;",
            "`SMALL_TOP` is 4, and `len(5)` is 6 * 7 / 2",
        ),
    ),
    pairs=(
        *(Pair("enclose", n, "lib", f"slits::{n}") for n in ("of", "ends_too", "up", "mag", "padded", "axis_of")),
        Pair("enclose", "Slits::read", "lib", "slits::Slits::read"),
        Pair(
            "enclose",
            "Slits::met",
            "lib",
            "slits::Slits::met",
            (
                Diff("", "<Surface: Cut>", SURFACE),
                Diff("[u, v]: [Ivl; 2]", "at: [Ivl; 2]", NAMED),
                Diff("", "let [u, v] = at;", NAMED),
                Diff("|(dir, x, y)| {", "|(dir, x, y): (Dir, Ivl, Ivl)| -> f64 {", "the types of a closure"),
            ),
        ),
        Pair(
            "enclose",
            "Slits::apart",
            "lib",
            "slits::Slits::apart",
            (
                Diff("", "<Surface: Cut>", SURFACE),
                Diff("match dir { Dir::U => (x, y), Dir::V => (y, x), };", "{ match dir { Dir::U => (x, y), Dir::V => (y, x), } };", "a closure with a contract has a block"),
                Diff("patch::eval(", "eval(", EVAL),
            ),
        ),
        Pair(
            "enclose",
            "Slits::lost",
            "lost",
            "Slits::lost",
            (
                Diff("", "<Surface: Cut>", SURFACE),
                Diff("|dir, x: Ivl| lost_spans(s, dir, (x.lo, x.hi), 2.0 * of(self.slips, dir))", "|dir: Dir, x: Ivl| { lost_spans(s, dir, (x.lo, x.hi), 2.0 * of(self.slips, dir)) }", TYPED),
                Diff("|x, y| match dir { Dir::U => (x, y), Dir::V => (y, x), };", "|x: Ivl, y: Ivl| { match dir { Dir::U => (x, y), Dir::V => (y, x), } };", TYPED),
                Diff("|[a, b]: [f64; 2]| (Ivl::new(a, b), a);", "|span: [f64; 2]| { let [a, b] = span; (Ivl::new(a, b), a) };", NAMED),
                Diff("|(_, span)| own(span)", "|(_, span): (f64, [f64; 2])| own(span)", TYPED),
                Diff("|x: Ivl| Ivl::from(x.hi) - Ivl::from(x.lo);", "|x: Ivl| { Ivl::from(x.hi) - Ivl::from(x.lo) };", "a closure with a contract has a block"),
                Diff("patch::eval(", "eval(", EVAL),
            ),
        ),
        Pair("enclose", "Slits::at", "lib", "slits::Slits::at", (Diff("", "<Surface: Cut>", SURFACE),)),
        Pair(
            "enclose",
            "Passed::over",
            "lib",
            "slits::Passed::over",
            (
                Diff("", "<Surface: Cut>", SURFACE),
                Diff("(lo, hi): (f64, f64)", "range: (f64, f64)", NAMED),
                Diff("", "let (lo, hi) = range;", NAMED),
            ),
        ),
        Pair(
            "enclose",
            "overrun",
            "lib",
            "slits::overrun",
            (
                Diff("", "<Surface: Cut>", SURFACE),
                Diff("(u, v): (Ivl, Ivl)", "at: (Ivl, Ivl)", NAMED),
                Diff("(du, dv): (Ivl, Ivl)", "by: (Ivl, Ivl)", NAMED),
                Diff("", "let (u, v) = at; let (du, dv) = by;", NAMED),
                Diff("patch::eval(", "eval(", EVAL),
                Diff("patch::eval(", "eval(", EVAL),
                Diff("|i, j|", "|i: usize, j: usize|", "Rattle needs the types for the contract of a closure"),
            ),
        ),
        Pair(
            "enclose",
            "Engine::strip_value",
            "lib",
            "strip::strip_value",
            (
                Diff("", "<Surface: Cut + Lined, N: Spline, E, M: Memo<Surface, N, E>>", SURFACE),
                Diff("&Set<'a>", "&Set<Surface, N, E>", "the same type parameters"),
                Diff("&mut Memo<'a>", "&mut M", "the memory is any type with the functions of the trait `Memo`"),
                Diff("(face, strip): (usize, usize)", "at: (usize, usize)", NAMED),
                Diff("MassError", "PatchFail", FAIL),
                Diff("", "let (face, strip) = at;", NAMED),
                Diff("(f.face, f.weight)", "(&f.face, f.weight)", BORROW),
                Diff("(st.pcurve, st.edge, ", "(&st.pcurve, &st.edge, ", BORROW),
                Diff("knot_inside(target, t0, t1)", "memo.knot_inside(target, t0, t1)", MEMO),
                Diff(".flatten().all(|x| x.is_finite())", ".all(|c| c.iter().all(|x| x.is_finite()))", "the same items in the same order"),
                Diff(
                    "let path = Piece { path: Path::Curve(pc), lo: t0, hi: t1, sign: 1.0 };",
                    "",
                    "`Memo::coeffs` of the model takes the curve: the other fields of the piece have no part in the coefficients",
                ),
                Diff("&path", "pc", "the same"),
                Diff("(f.slits).read", "f.slits.read", "the parentheses have no effect"),
                Diff("fc.surface()", "fc", MODEL),
                Diff(Cut("let diff = |memo: &mut Memo<'a>", "norm(d.map(|x| x.at(k, 0)));", "b61592a6e34ee97c"), "", "only the closures `taylor` and `largest` use these two closures"),
                Diff("moments(dl, dh, n)", "memo.moments(dl, dh, n)", "a function of the trait `Memo`: `mass_sum` has its proof"),
                Diff(
                    Cut("let h = Ivl::from(mag(dl).hi.max(mag(dh).hi));", "Ok((d0, d1)) };", "1c8ff0e181515b3a"),
                    "",
                    "the closures `taylor` and `largest` are functions of the trait `Memo`: their promises are premises",
                ),
                Diff("let within = |x: Ivl| either_way(x, w);", "", CRUDE),
                Diff("|dir, x: Ivl, d: Ivl|", "|dir: Dir, x: Ivl, d: Ivl|", "a type"),
                Diff("let far = if step.hi > 0.0 { Ivl::from(reach) + step } else { Ivl::from(reach) };", "", CRUDE),
                Diff("largest(memo, boxed", "memo.largest(s, &f.slits, pc, target, boxed", MEMO),
                Diff("largest(memo, Ivl::from(tm)", "memo.largest(s, &f.slits, pc, target, Ivl::from(tm)", MEMO),
                Diff(
                    "within(far * (gap * (cp + d1) + d0 * step * Ivl::from(hits / 2.0)))",
                    "crude_value(step, reach, gap, cp, d0, d1, hits, w)",
                    CRUDE,
                ),
                Diff("taylor(memo, &past.own)", "memo.taylor(s, pc, target, (t0, t1), n, &past.own)", MEMO),
                Diff("let bound = within(far * gap * (cp + slope));", "", FORMULA),
                Diff(
                    """let at = (past.own.near(), set.flux);
                    let part = if n < SMALL_TOP {
                        Self::ruled_part::<SMALL>(memo, fc, (&path, target), (t0, t1), n, at)?
                    } else {
                        Self::ruled_part::<LEN>(memo, fc, (&path, target), (t0, t1), n, at)?
                    };""",
                    "let part = memo.ruled_part(s, pc, target, (t0, t1), n, past.own.near(), set.flux)?;",
                    MEMO + ". The two branches are only for the room of the series",
                ),
                Diff("let mut value = if ruled.is_finite() { intersect(bound, ruled) } else { bound };", "let value = formula_value(step, reach, gap, cp, slope, ruled, w);", FORMULA),
                Diff(
                    """if past.off.hi != 0.0 || past.step.hi != 0.0 {
                        let high = Ivl::from(reach) + past.off.hull(past.step);
                        let (r, run) = (high, cp + slope + past.turn);
                        let len = Ivl::from(t1) - Ivl::from(t0);
                        let off = strays(past.off, past.turn, (past.step, hits), most, run, r, len);
                        value = value + either_way(off, w);
                    }""",
                    "let value = past_value(value, &past, reach, cp, slope, most, (t0, t1), hits, w);",
                    PAST,
                ),
            ),
        ),
        # The parts of `strip_value`
        Pair(
            "enclose",
            "Engine::strip_value",
            "lib",
            "formula_value",
            (
                Diff(
                    "",
                    "fn formula_value(step: Ivl, reach: f64, gap: Ivl, cp: Ivl, slope: Ivl, ruled: Ivl, w: f64) -> Ivl { let within = |x: Ivl| either_way(x, w);"
                    " let far = if step.hi > 0.0 { Ivl::from(reach) + step } else { Ivl::from(reach) };",
                    HEAD + ". " + WITHIN + ", and `far` before the first bound",
                ),
                Diff(Cut("let ruled = if cell.depth == 0", "part * Ivl::from(-sense * w) };", "9ebc950cca52a3cf"), "", "`ruled` is an argument"),
                Diff("let mut value =", "", "the function gives the value"),
                Diff(";", "}", END),
            ),
            ("let bound = within(", "else { bound };"),
        ),
        Pair(
            "enclose",
            "Engine::strip_value",
            "lib",
            "past_value",
            (
                Diff(
                    "",
                    "fn past_value(value: Ivl, past: &Past, reach: f64, cp: Ivl, slope: Ivl, most: Ivl, ends: (f64, f64), hits: f64, w: f64) -> Ivl {"
                    " let (t0, t1) = ends; let mut value = value;",
                    HEAD,
                ),
                Diff("", "value }", END),
            ),
            ("if past.off.hi != 0.0 || past.step.hi != 0.0", "either_way(off, w); }"),
        ),
        # The slips, the gaps and the range of a face
        Pair(
            "enclose",
            "Slits::of",
            "making",
            "Slits::of",
            (
                Diff("(face: Face<'_>", "<W: Drop, Surface: Looped<W>>(face: &Surface", MODEL),
                Diff("|axis|", "|axis: ParamAxis|", "the type of a closure"),
                Diff("|axis|", "|axis: ParamAxis|", "the type of a closure"),
                Diff("(Some(n), Some(_)) => n.cut_gap", "(Some(_), Some(_)) => s.cut_gap", "the function of the trait `Looped`"),
                Diff(
                    "let beside = match gaps { [0.0, 0.0] => 0.0, [a, b] => up(a + b), };",
                    "let [a, b] = gaps; let beside = if gaps == [0.0; 2] { 0.0 } else { up(a + b) };",
                    "a pattern with two numbers is a test in Rattle",
                ),
                Diff("face.uv_cover()", "face.cover()", "the function of the trait `Faced`"),
                Diff("|u: Ivl, v: Ivl| [slip(s, Dir::U, (u.lo, u.hi)), slip(s, Dir::V, (v.lo, v.hi))];", "|u: Ivl, v: Ivl| { [slip(s, Dir::U, (u.lo, u.hi)), slip(s, Dir::V, (v.lo, v.hi))] };", "a closure with a contract has a block"),
                Diff("face_periods(face)", "face.periods_of()", LOOPED),
                Diff("for lp in face.loops()", "for lp in &face.loops()", LOOPED),
                Diff("loop_joins(&uses, (None, None))", "loop_joins::<_, Surface>(uses, (None, None))", LOOPED),
                Diff("loop_joins(&uses, periods)", "loop_joins::<_, Surface>(uses, periods)", LOOPED),
                Diff(
                    """for (x, at, d, raw) in [(&mut u, e.x, d.x, raw.x), (&mut v, e.y, d.y, raw.y)] {
                        if d != 0.0 {
                            *x = x.hull(Ivl::from(at) + Ivl::from(d));
                        }
                        if d != raw {
                            let over = Ivl::from(raw) - Ivl::from(d);
                            *x = x.hull(*x + over).hull(*x - over);
                        }
                    }""",
                    "u = widen(u, e.x, d.x, raw.x); v = widen(v, e.y, d.y, raw.y);",
                    "the function `widen` has these lines (see its pair)",
                ),
                Diff("|gap: f64, dir, x: Ivl|", "|gap: f64, dir: Dir, x: Ivl|", "the type of a closure"),
            ),
        ),
        Pair(
            "enclose",
            "Slits::of",
            "making",
            "widen",
            (
                Diff("", "fn widen(x: Ivl, at: f64, d: f64, raw: f64) -> Ivl { let mut x = x;", "a part of `Slits::of` is a function in Rattle: the two turns of its inner loop"),
                Diff("*x = x.hull(Ivl", "x = x.hull(Ivl", "the range is a value in place of a reference"),
                Diff("*x = x.hull(*x + over).hull(*x - over)", "x = x.hull(x + over).hull(x - over)", "the range is a value in place of a reference"),
                Diff("", "x }", END),
            ),
            ("if d != 0.0 {", ".hull(*x - over); }"),
        ),
        # The cuts of a net in a range
        Pair(
            "breaks",
            "told",
            "cut",
            "told",
            (
                Diff("(period, base): (f64, f64), (lo, hi): (f64, f64)", "net: (f64, f64), range: (f64, f64)", NAMED),
                Diff("", "let ((period, base), (lo, hi)) = (net, range);", NAMED),
                Diff("const COUNTED: f64 = 4_503_599_627_370_496.0;", "", "the constant is in the file in Rattle"),
                Diff("crate::enclose::MAX_PATCHES", "MAX_PATCHES", "the same constant"),
            ),
        ),
        Pair(
            "breaks",
            "lost_spans",
            "lost",
            "lost_spans",
            (
                Diff("", "<Surface: Cut>", SURFACE),
                Diff("(lo, hi): (f64, f64)", "range: (f64, f64)", NAMED),
                Diff("", "let (lo, hi) = range;", NAMED),
                Diff("", ".collect::<Vec<[f64; 2]>>()", "Rattle makes the list of the spans before the loop. The closure has no effect but its result, so the items and their order are the same"),
            ),
        ),
        Pair(
            "breaks",
            "cuts",
            "cut",
            "cuts",
            (
                Diff("", "<Surface: Cut>", SURFACE),
                Diff("(lo, hi): (f64, f64)", "range: (f64, f64)", NAMED),
                Diff("", "let (lo, hi) = range;", NAMED),
                Diff("cuts_within(period, [base, last], (lo, hi)).len() as f64", "counted(cuts_within(period, [base, last], (lo, hi)).len())", "`counted` is `as f64` for each length of a list that a memory can have"),
            ),
        ),
        Pair("enclose", "long", "cut", "long", (Diff("", "<Surface: Cut>", SURFACE),)),
        # What is between the sides of the lines of a face
        Pair("enclose", "cap_area", "face", "cap_area"),
        Pair("enclose", "Slits::widened", "face", "Slits::widened", (Diff("|x| (x.lo, x.hi)", "|x: Ivl| (x.lo, x.hi)", "the type of a closure"),)),
        Pair(
            "enclose",
            "seams",
            "face",
            "seams",
            (
                Diff("(face: Face<'_>", "<Surface: Faced>(face: &Surface", MODEL),
                Diff("MassError", "PatchFail", FAIL),
                Diff("face.uv_cover()", "face.cover()", "the function of the trait `Faced`"),
                Diff("s.box_over(within_ends(s, uv))", "s.reach_within(uv, flux)", "one function of the trait `Faced` is the three calls: the box, its cut and `reach`"),
                Diff("reach(&far, flux)", "far", "the same: `far` is the reach of the box here"),
            ),
        ),
        Pair(
            "enclose",
            "sides_area",
            "face",
            "sides_area",
            (
                Diff("(pad, open): (f64, f64)", "off: (f64, f64)", NAMED),
                Diff("[fast, slow]: [Ivl; 2]", "speeds: [Ivl; 2]", NAMED),
                Diff("(a, b): (f64, f64)", "over: (f64, f64)", NAMED),
                Diff("", "let ((pad, open), (a, b)) = (off, over); let [fast, slow] = speeds;", NAMED),
            ),
        ),
        Pair(
            "enclose",
            "speeds",
            "face",
            "speeds",
            (
                Diff("(face: Face<'_>", "<Surface: Evaluated>(face: &Surface", MODEL),
                Diff("[u, v]: [Ivl; 2]", "at: [Ivl; 2]", NAMED),
                Diff("MassError", "PatchFail", FAIL),
                Diff("", "let [u, v] = at;", NAMED),
                Diff("face.surface()", "face", MODEL),
            ),
        ),
        # The reach of a strip: a part of `walk_loop`
        Pair(
            "enclose",
            "walk_loop",
            "reach",
            "strip_reach",
            (
                Diff("", "fn strip_reach(reach: f64, slits: &Slits) -> f64 { let mut reach = reach;", "a part of `walk_loop` is a function in Rattle. Its argument is the reach of the box of the trim's surface and of the edge"),
                Diff("", "reach }", END),
            ),
            ("if slits.beside != 0.0 {", "up(reach + slits.beside); }"),
        ),
        # The way to the vertex at an end of a trim
        Pair("vector3d", "struct Point3", "corner", "struct Point3", (Diff("<T = f64>", "", POINT), *(Diff("T", "f64", POINT) for _ in range(3)))),
        Pair(
            "enclose",
            "gap_at",
            "corner",
            "gap_at",
            (
                Diff(
                    "(face: Face<'_>, slits: &Slits, p: &Piece<'_>, target: Target<'_>, t: f64, vertex: Point3,)",
                    "<Surface: Placing, P: Trim, E: Closes>(face: &Surface, slits: &Slits, p: &P, target: &E, t: f64, vertex: Point3,)",
                    "the face, the trim and the edge are any types with the functions of the traits",
                ),
                Diff("MassError", "PatchFail", FAIL),
                Diff("(face.surface(), slits", "(face, slits", MODEL),
                Diff("|x: &Vec<[Ivl; 3]>| x.first().copied().unwrap_or([Ivl::whole(); 3]);", "|x: &Vec<[Ivl; 3]>| { x.first().copied().unwrap_or([Ivl::whole(); 3]) };", "a closure with a contract has a block"),
                Diff("Ser::constant(q.v, 0)", "Ser::<SMALL>::constant(q.v, 0)", "the type of a series"),
                Diff("|k|", "|k: usize|", "the type of a closure"),
                Diff("|k|", "|k: usize|", "the type of a closure"),
            ),
        ),
        # The length of a join
        Pair(
            "enclose",
            "Patch::clip",
            "outline",
            "clip",
            (
                Diff("<const L: usize>(&self, u: &Ser<L>, v: &Ser<L>)", "(part: &Patch, u: &Ser<SMALL>, v: &Ser<SMALL>)", CLIP),
                Diff("Ser<L>, Ser<L>", "Ser<SMALL>, Ser<SMALL>", CLIP),
                Diff("(meets(u.at(0, 0), self.u) && meets(v.at(0, 0), self.v)).then(|| {", "if meets(u.at(0, 0), part.u) && meets(v.at(0, 0), part.v) { Some(", "`then` is an `if`"),
                Diff("self.u.lo, self.u.hi", "part.u.lo, part.u.hi", CLIP),
                Diff("self.v.lo, self.v.hi", "part.v.lo, part.v.hi", CLIP),
                Diff("})", ") } else { None }", "`then` is an `if`"),
            ),
        ),
        Pair(
            "enclose",
            "image_length",
            "outline",
            "image_length",
            (
                Diff("", "<Surface: Cut>", SURFACE),
                Diff("Ser::var_s(v, 1)", "Ser::<SMALL>::var_s(v, 1)", "the type of a series"),
                Diff("for n in near", "for n in &near", "a reference to each part"),
                Diff("n.clip(&us, &vs)", "clip(n, &us, &vs)", "a function in place of a method"),
                Diff("patch::eval(", "eval(", EVAL),
                Diff(
                    "Ok(match slits.met(s, [u, v]) { [0.0, 0.0] => way, [a, b] => way + Ivl::from(a) + Ivl::from(b), })",
                    "let met = slits.met(s, [u, v]); if met == [0.0; 2] { return Ok(way); } let [a, b] = met; Ok(way + Ivl::from(a) + Ivl::from(b))",
                    "a pattern with two numbers is a test in Rattle",
                ),
            ),
        ),
        # The types
        *(Pair("enclose", f"struct {n}", "lib", f"slits::struct {n}") for n in ("Slits", "Passed")),
        Pair("vector3d", "struct Point3", "lib", "strip::struct Point3", (Diff("<T = f64>", "", POINT), *(Diff("T", "f64", POINT) for _ in range(3)))),
        Pair("enclose", "enum Target", "lib", "strip::enum Target", (Diff("<'a>", "<E>", MODEL_CURVES), Diff("&'a Curve", "E", MODEL_CURVES))),
        Pair(
            "enclose",
            "struct Strip",
            "lib",
            "strip::struct Strip",
            (
                Diff("<'a>", "<N, E>", MODEL_CURVES),
                Diff("&'a Curve2", "Curve2<N>", MODEL_CURVES),
                Diff("Target<'a>", "Target<E>", MODEL_CURVES),
                Diff("lo: f64, hi: f64,", "", UNREAD),
            ),
        ),
        Pair(
            "enclose",
            "struct FaceData",
            "lib",
            "strip::struct FaceData",
            (
                Diff("<'a>", "<Surface, N, E>", MODEL_CURVES),
                Diff("Face<'a>", "Surface", MODEL),
                Diff("base: f64,", "", UNREAD),
                Diff("pieces: Vec<Piece<'a>>,", "", UNREAD),
                Diff("Strip<'a>", "Strip<N, E>", MODEL_CURVES),
                Diff(", piece_joins: Vec<Joins>, strip_joins: Vec<Joins>, piece_brackets: Vec<Vec<Bracket>>", "", UNREAD),
            ),
        ),
        Pair(
            "enclose",
            "struct Set",
            "lib",
            "strip::struct Set",
            (
                Diff("<'a>", "<Surface, N, E>", MODEL_CURVES),
                Diff("FaceData<'a>", "FaceData<Surface, N, E>", MODEL_CURVES),
                Diff(", caps: Ivl, whole: Ivl, corners: f64, recharted: bool", "", UNREAD),
            ),
        ),
        Pair("enclose", "struct Lost", "lost", "struct Lost"),
        Pair("enclose", "struct Cell", "lib", "strip::struct Cell", (Diff("kind: Kind,", "", UNREAD),)),
    ),
    own={
        "slits::FloatSteps": "the trait of `next_up` and `next_down`",
        "slits::FloatSteps for Real": "`next_up` and `next_down` of `f64`, by its bits",
        "slits::Cut": "a premise: the net that `net_of` gives",
        "slits::patches": "the function of `Evaluated` by its Rust name",
        "slits::eval": "the function of `Evaluated` by its Rust name",
        "slits::rough": "the function of `Seamed` by its Rust name",
        "slits::patch": "the functions of `Seamed` and of `Cut` by their Rust names",
        "Placing": "a premise: the points of a formula over a box, `patch::eval` for the degree 0",
        "Trim": "a premise: `Piece::coeffs`",
        "Closes": "a premise: `target_at`",
        "target_at": "the function of `Closes` by its Rust name",
        "eval": "the function of `Placing` by its Rust name",
        "Looped": "a premise: the loops of a face with their joins, and `cut_gap`",
        "slip": "the function of `Seamed` by its Rust name",
        "loop_uses": "a model: the uses of a loop stand for the loop",
        "loop_joins": "the function of `Looped` by its Rust name",
        "counted": "`as f64` for a length of at most `2^53`",
        "Point2": "a place in the parameters: the two numbers of `scx_num::vector2d::Point2`",
        "Vec2": "a way in the parameters: the two numbers of `scx_num::vector2d::Vec2`",
        "Extent2d": "a model of `scx_num::extent2d::Extent2d`: `from_bounds`, and each other function gives one of the four numbers",
        "Faced": "a premise: the box of the loops, and the reach of the surface over a box",
        "strip::crosses": "the function of `Lined` by its Rust name",
        "strip::torn": "the function of `Lined` by its Rust name",
        "strip::Memo": "a premise: the coefficients of the curves, and `largest`, `taylor` and `ruled_part`",
    },
)
