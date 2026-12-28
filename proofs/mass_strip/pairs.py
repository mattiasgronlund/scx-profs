# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_strip`: the strips beside a line, and the seams and the caps, at the commit of SCX #1030."""
from compare_mass import Const, Crate, Cut, Diff, Pair

NAMED = "a pattern in the parameters is a name in Rattle, and the first lines of the body have the pattern"
SURFACE = "the surface is any type with the functions of the trait"
MODEL = "a face, its surface and the model of the two are one value in Rattle"
FAIL = "no case of `MassError` but this one comes from the text here"
BORROW = "Rust copies a handle of the face and the references of the curves. The model has the values themselves, and takes references"
MEMO = "a function of the trait `Memo`: its promise is a premise"
CRUDE = "the function `crude_value` has these lines (see its pair)"
FORMULA = "the function `formula_value` has these lines (see its pair)"
PAST = "the function `past_value` has these lines (see its pair)"
UNREAD = "no compared text reads this: Rattle refuses a field or a variant that is not there"
POINT = "each value here has the type `f64`"
SHAPE = "`line_hits` does not read the numbers of this curve"
MODEL_CURVES = "the curves are type parameters: the text reads them only by the functions of the traits"
HEAD = "a part of `strip_value` is a function in Rattle"
END = "the end of the function of the part"
WITHIN = "`strip_value` has this closure at the top"
WALKED = "`Walked` has what `walk` and `seams` give for a face, and the weight"

CRATE = Crate(
    commit="c4a1b1b5b6",
    rust={
        "enclose": "crates/scx-mass/src/enclose.rs",
        "breaks": "crates/scx-mass/src/breaks.rs",
        "tseries": "crates/scx-mass/src/tseries.rs",
        "surface": "crates/scx-nurbs-surface/src/surface.rs",
        "flux": "crates/scx-mass/src/flux.rs",
        "patch": "crates/scx-mass/src/patch.rs",
        **{k: f"crates/scx-num/src/{k}.rs" for k in ("vector2d", "vector3d", "extent2d", "extent3d")},
        "curves": "crates/scx-curve/src/curve.rs",
    },
    rattle={"lib": "src/lib.rt", "capped": "src/capped.rt"},
    consts=(
        Const("MAX_PATCHES", "enclose", "lib"),
        Const("strip::STRIP_ORDER", "enclose", "lib"),
        *(
            Const(
                f"{at}::SMALL",
                "tseries",
                "lib",
                "const SMALL: usize = len(SMALL_TOP + 1);",
                "const SMALL: usize = 21;",
                "`SMALL_TOP` is 4, and `len(5)` is 6 * 7 / 2",
            )
            for at in ("past", "past::seam")
        ),
    ),
    pairs=(
        Pair("enclose", "apart", "lib", "apart"),
        Pair(
            "enclose",
            "strays",
            "lib",
            "strays",
            (Diff("(step, hits): (Ivl, f64)", "steps: (Ivl, f64)", NAMED), Diff("", "let (step, hits) = steps;", NAMED)),
        ),
        Pair("enclose", "intersect", "lib", "intersect"),
        Pair("enclose", "either_way", "lib", "either_way"),
        Pair("enclose", "grown", "lib", "grown"),
        Pair("enclose", "end_gap", "lib", "end_gap"),
        Pair(
            "enclose",
            "slip",
            "lib",
            "slip",
            (Diff("(lo, hi): (f64, f64)", "ends: (f64, f64)", NAMED), Diff("", "let (lo, hi) = ends;", NAMED)),
        ),
        Pair(
            "breaks",
            "line_hits",
            "lib",
            "breaks::line_hits",
            (
                Diff("", "<N: Spline>", "the NURBS curve is any type with the functions of the trait `Spline`"),
                Diff("&Curve2", "&Curve2<N>", "the same type parameter"),
            ),
        ),
        *(Pair("enclose", n, "lib", f"past::{n}") for n in ("Patch::near", "mag", "norm", "padded")),
        Pair(
            "enclose",
            "overrun",
            "lib",
            "past::overrun",
            (
                Diff("", "<Surface: Evaluated>", SURFACE),
                Diff("(u, v): (Ivl, Ivl)", "at: (Ivl, Ivl)", NAMED),
                Diff("(du, dv): (Ivl, Ivl)", "by: (Ivl, Ivl)", NAMED),
                Diff("", "let (u, v) = at; let (du, dv) = by;", NAMED),
                Diff("|i, j|", "|i: usize, j: usize|", "Rattle needs the types for the contract of a closure"),
                Diff("f64::from(u8::from(on))", "if on { 1.0 } else { 0.0 }", "a `bool` as a number"),
            ),
        ),
        *(Pair("enclose", n, "lib", f"past::seam::{n}") for n in ("up", "reach", "cap_area")),
        Pair(
            "enclose",
            "seams",
            "lib",
            "past::seam::seams",
            (
                Diff("(face: Face<'_>", "<Surface: Seamed>(face: &Surface", MODEL),
                Diff("MassError", "PatchFail", FAIL),
                Diff("s.box_over(within_ends(s, uv))", "s.box_within(uv)", "one function of the trait `Seamed` is the two calls"),
            ),
        ),
        Pair(
            "enclose",
            "speeds",
            "lib",
            "past::seam::speeds",
            (
                Diff("(face: Face<'_>", "<Surface: Evaluated>(face: &Surface", MODEL),
                Diff("[u, v]: [Ivl; 2]", "at: [Ivl; 2]", NAMED),
                Diff("MassError", "PatchFail", FAIL),
                Diff("", "let [u, v] = at;", NAMED),
                Diff("face.surface()", "face", MODEL),
            ),
        ),
        Pair(
            "enclose",
            "Engine::strip_value",
            "lib",
            "strip::strip_value",
            (
                Diff("", "<Surface: Lined, N: Spline, E, M: Memo<Surface, N, E>>", SURFACE),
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
                Diff("fc.surface()", "fc", MODEL),
                Diff(Cut("let diff = |memo: &mut Memo<'a>", "norm(d.map(|x| x.at(k, 0)));", "b61592a6e34ee97c"), "", "only the closures `taylor` and `largest` use these two closures"),
                Diff("moments(dl, dh, n)", "memo.moments(dl, dh, n)", "a function of the trait `Memo`: `mass_sum` has its proof"),
                Diff(
                    Cut("let h = Ivl::from(mag(dl).hi.max(mag(dh).hi));", "Ok((d0, d1)) };", "8c8c3d0acda4ca36"),
                    "",
                    "the closures `taylor` and `largest` are functions of the trait `Memo`: their promises are premises",
                ),
                Diff("let within = |x: Ivl| either_way(x, w);", "", CRUDE),
                Diff("|dir, x: Ivl, d: Ivl|", "|dir: Dir, x: Ivl, d: Ivl|", "a type"),
                Diff("largest(memo, boxed", "memo.largest(s, pc, target, boxed", MEMO),
                Diff("largest(memo, Ivl::from(tm)", "memo.largest(s, pc, target, Ivl::from(tm)", MEMO),
                Diff("let far = if step.hi > 0.0 { Ivl::from(reach) + step } else { Ivl::from(reach) };", "", CRUDE),
                Diff(
                    "within(far * (gap * (cp + d1) + d0 * step * Ivl::from(hits / 2.0)))",
                    "crude_value(step, reach, gap, cp, d0, d1, hits, w)",
                    CRUDE,
                ),
                Diff("taylor(memo, &past.own)", "memo.taylor(s, pc, target, (t0, t1), n, &past.own)", MEMO),
                Diff("let bound = within(Ivl::from(reach) * gap * (cp + slope));", "", FORMULA),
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
                Diff("let mut value = if ruled.is_finite() { intersect(bound, ruled) } else { bound };", "let value = formula_value(reach, gap, cp, slope, ruled, w);", FORMULA),
                Diff(
                    """if past.off.hi != 0.0 {
                        let (r, run) = (Ivl::from(reach) + past.off, cp + slope + past.turn);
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
            "past::crude_value",
            (
                Diff(
                    "",
                    "fn crude_value(step: Ivl, reach: f64, gap: Ivl, cp: Ivl, d0: Ivl, d1: Ivl, hits: f64, w: f64) -> Ivl {"
                    " let within = |x: Ivl| either_way(x, w);",
                    HEAD + ". " + WITHIN,
                ),
                Diff("cell.value =", "", "the function gives the value"),
                Diff(";", "}", END),
            ),
            ("let far = if step.hi > 0.0", "Ivl::from(hits / 2.0)));"),
        ),
        Pair(
            "enclose",
            "Engine::strip_value",
            "lib",
            "past::formula_value",
            (
                Diff(
                    "",
                    "fn formula_value(reach: f64, gap: Ivl, cp: Ivl, slope: Ivl, ruled: Ivl, w: f64) -> Ivl { let within = |x: Ivl| either_way(x, w);",
                    HEAD + ". " + WITHIN,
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
            "past::past_value",
            (
                Diff(
                    "",
                    "fn past_value(value: Ivl, past: &Past, reach: f64, cp: Ivl, slope: Ivl, most: Ivl, ends: (f64, f64), hits: f64, w: f64) -> Ivl {"
                    " let (t0, t1) = ends; let mut value = value;",
                    HEAD,
                ),
                Diff("", "value }", END),
            ),
            ("if past.off.hi != 0.0", "either_way(off, w); }"),
        ),
        Pair("enclose", "caps_bound", "capped", "caps_bound"),
        Pair(
            "enclose",
            "prepare",
            "capped",
            "corners",
            (
                Diff(
                    "prepare<'a>(faces: &[(Face<'a>, f64)], nets: Nets, rechart: bool) -> Result<Set<'a>, MassError>",
                    "corners(faces: &Vec<Walked>) -> Ivl",
                    WALKED,
                ),
                Diff(
                    "balanced(faces)?; refuse_procedural(faces, nets)?; let flux = Flux::of(set_box(faces)?); let mut data = Vec::new();",
                    "",
                    "no part of the bound of the caps",
                ),
                Diff("0.0_f64", "0.0", "the type of the literal"),
                Diff("let mut whole = Ivl::from(0.0); let mut recharted = false;", "", "the faces in closed form: no part of the bound of the caps"),
                Diff("for &(f, w) in faces", "for f in faces", WALKED),
                Diff(
                    "let (pieces, strips, caps) = walk(f, flux)?; let (slips, between, far) = seams(f, flux)?;",
                    "let (caps, between, far, w) = (f.caps, f.between, f.far, f.weight);",
                    WALKED,
                ),
                Diff("for s in &strips", "for &reach in &f.strips", "`Walked` has only the reach of each strip"),
                Diff("s.reach", "reach", "`Walked` has only the reach of each strip"),
                Diff(Cut("let (pieces, strips) = match rechart", "piece_brackets: Vec::new(), });", "464e0098a3e0cc86"), "", "the data of the face: no part of the bound of the caps"),
                Diff("let corners =", "", "the function gives the value"),
                Diff(
                    "; Ok(Set { faces: data, flux, caps: corners + whole, whole, corners: corners.hi, recharted })",
                    "",
                    "the data of all faces. The value of the faces in closed form comes to `caps` here, and is not proved",
                ),
            ),
        ),
        Pair("surface", "NurbsSurface::knot_vector", "lib", "NurbsSurface::knot_vector"),
        Pair(
            "surface",
            "NurbsSurface::knots",
            "lib",
            "NurbsSurface::knots",
            (Diff("self.knot_vector(axis).knots()", "&self.knot_vector(axis).knots", "`KnotVector::knots` gives this field"),),
        ),
        Pair(
            "flux",
            "Flux::coord",
            "lib",
            "past::seam::Flux::coord",
            (
                Diff(
                    "p[self.axis]",
                    "match self.axis { Axis::X => p.x, Axis::Y => p.y, Axis::Z => p.z, }",
                    "the index of a `Point3` by an `Axis` gives this coordinate",
                ),
            ),
        ),
        # The types
        Pair("breaks", "enum Dir", "lib", "enum Dir"),
        Pair("surface", "enum ParamAxis", "lib", "enum ParamAxis"),
        Pair(
            "surface",
            "struct NurbsSurface",
            "lib",
            "struct NurbsSurface",
            (
                Diff("<const D: usize>", "", "the dimension has no part in the knots"),
                Diff(Cut(", points: Net<[f64; D]>", "sides: [SideOrigin<D>; 4]", "a691fefa43bc5561"), "", UNREAD + ". The surface of the model has the period"),
            ),
        ),
        Pair("patch", "enum PatchFail", "lib", "past::enum PatchFail"),
        *(Pair("enclose", f"struct {n}", "lib", f"past::struct {n}") for n in ("Patch", "Past")),
        Pair("vector3d", "enum Axis", "lib", "past::seam::enum Axis"),
        Pair("flux", "struct Flux", "lib", "past::seam::struct Flux"),
        *(
            Pair(k, f"struct {n}", "lib", at, (Diff("<T = f64>", "", POINT), *(Diff("T", "f64", POINT) for _ in range(count))))
            for k, n, at, count in (
                ("vector2d", "Point2", "past::struct Point2", 2),
                ("vector3d", "Point3", "past::seam::struct Point3", 3),
                ("vector3d", "Point3", "strip::struct Point3", 3),
            )
        ),
        Pair(
            "curves",
            "enum Curve2",
            "lib",
            "breaks::enum Curve2",
            (
                Diff("", "<N>", MODEL_CURVES),
                *(Diff(f"({k}2)", "(Shape)", SHAPE) for k in ("Line", "Circle", "Ellipse", "Parabola", "Hyperbola")),
                Diff("Arc<NurbsCurve<2>>", "N", MODEL_CURVES),
                *(Diff(f"({k}2)", "(Shape)", SHAPE) for k in ("AngleLine", "AngleWave", "BoostLine")),
                Diff("(Arc<OnChart>)", "(Shape)", SHAPE),
            ),
        ),
        Pair(
            "enclose",
            "enum Target",
            "lib",
            "strip::enum Target",
            (Diff("<'a>", "<E>", MODEL_CURVES), Diff("&'a Curve", "E", MODEL_CURVES)),
        ),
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
        Pair("enclose", "struct Cell", "lib", "strip::struct Cell", (Diff("kind: Kind,", "", UNREAD),)),
    ),
    own={
        "FloatTests": "the trait of `is_finite`, `next_up` and `next_down`",
        "FloatTests for Real": "`is_finite` of `f64`, and `next_up` and `next_down` by its bits",
        "Surface": "a model of `scx-surface`: the net and the two domains",
        "breaks::Shape": "a curve whose numbers `line_hits` does not read",
        "Walked": "what `walk` and `seams` give for one face, and the weight",
        "KnotVector": "a model of `scx-nurbs`: the knots and the ends of the domain",
        "patch": "a model of `net_of` and `copies`",
        "breaks::Spline": "a premise: the degree and the number of the joins of a NURBS curve",
        "breaks::curve_joins": "a model: `mass_joins` has the text of Rust",
        "past::Point2::new": "it gives the two fields",
        "past::Evaluated": "a premise: what `patches` and `patch::eval` give",
        "past::patches": "the function of `Evaluated` by its Rust name",
        "past::patch": "the function of `Evaluated` by its Rust name",
        "past::turn": "a statement about the test of `strip_value` for `hits`: no compared function calls it",
        "past::seam::Extent2d": "a model of `scx_num::extent2d::Extent2d`: each function gives one of the four numbers",
        "past::seam::Extent3d": "a model of `scx_num::extent3d::Extent3d`: `min` and `max` give the two corners",
        "past::seam::Seamed": "a premise: the box, the slips and the lines of a face",
        "past::seam::patch": "the function of `Seamed` by its Rust name",
        "past::seam::slip": "the function of `Seamed` by its Rust name",
        "past::seam::rough": "the function of `Seamed` by its Rust name",
        "strip::Lined": "a premise: what `crosses` and `torn` tell",
        "strip::crosses": "the function of `Lined` by its Rust name",
        "strip::torn": "the function of `Lined` by its Rust name",
        "strip::Memo": "a premise: the coefficients of the curves, and `largest`, `taylor` and `ruled_part`",
    },
)
