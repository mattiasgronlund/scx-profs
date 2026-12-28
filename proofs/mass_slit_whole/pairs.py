# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_slit_whole`: from the faces to the range of the volume, at the commit of the SCX branch `mass-slit`."""
from compare_mass import Crate, Cut, Diff, Pair

WALKED = "`Walked` has what `walk_loop`, `seams` and `rechart::value` get for a face, and the weight"
HEAD = "a part of the function is a function in Rattle"
END = "the end of the function of the part"
UNREAD = "no compared text reads this: Rattle refuses a field that is not there"
START = "a parameter that changes has a second name"

CRATE = Crate(
    commit="2572d42bf56530dbdaec9ebc6d428d0f8e444a6a",
    rust={"enclose": "crates/scx-mass/src/enclose.rs"},
    rattle={"lib": "src/lib.rt"},
    pairs=(
        Pair("enclose", "cap_area", "lib", "cap_area"),
        Pair("enclose", "caps_bound", "lib", "caps_bound"),
        Pair(
            "enclose",
            "walk_loop",
            "lib",
            "walk_loop",
            (
                Diff("", "fn walk_loop(corners: &Vec<Corner>, start: Ivl) -> Ivl { let mut caps = start; for c in corners {", HEAD + ". " + START),
                Diff("gap_at(face, slits, &a.0, a.1, a.3, a.5)?", "c.first", WALKED),
                Diff("gap_at(face, slits, &b.0, b.1, b.2, b.4)?", "c.second", WALKED),
                Diff("join_length(face, slits, e, d)?", "c.join", WALKED),
                Diff("", "caps }", END),
            ),
            ("caps = caps + cap_area(", "); }"),
        ),
        Pair(
            "enclose",
            "walk",
            "lib",
            "walk",
            (
                Diff("walk<'a>(face: Face<'a>, flux: Flux, slits: &Slits,) -> Result<(Vec<Piece<'a>>, Vec<Strip<'a>>, Ivl), MassError>", "walk(loops: &Vec<Vec<Corner>>) -> Ivl", WALKED),
                Diff("let mut pieces = Vec::new(); let mut strips = Vec::new();", "", "no part of the areas of the caps"),
                Diff("let mut net_u = 0.0;", "", "no part of the areas of the caps"),
                Diff("face.loops()", "loops", WALKED),
                Diff("let w = walk_loop(face, lp, flux, slits, caps)?; pieces.extend(w.pieces); strips.extend(w.strips); caps = w.caps; net_u += w.wind_u;", "caps = walk_loop(lp, caps);", "the function gives only the areas"),
                Diff("check_net_winding(face, net_u)?;", "", "no part of the areas of the caps"),
                Diff("Ok((pieces, strips, caps))", "caps", "the function gives only the areas"),
            ),
        ),
        Pair(
            "enclose",
            "prepare",
            "lib",
            "prepare",
            (
                Diff("prepare<'a>(faces: &[(Face<'a>, f64)], nets: Nets, rechart: bool) -> Result<Set<'a>, MassError>", "prepare(faces: &Vec<Walked>) -> Set", WALKED),
                Diff("balanced(faces)?; refuse_procedural(faces, nets)?; let flux = Flux::of(set_box(faces)?); let mut data = Vec::new();", "", "no part of the bounds"),
                Diff("0.0_f64", "0.0", "the type of the literal"),
                Diff("let mut recharted = false;", "", "no part of the bounds"),
                Diff("for &(f, w) in faces", "for f in faces", WALKED),
                Diff("let slits = Slits::of(f); let (pieces, strips, caps) = walk(f, flux, &slits)?;", "let w = f.weight; let caps = walk(&f.loops);", WALKED),
                Diff("seams(f, flux, &slits)?", "(f.between, f.far)", WALKED),
                Diff("for s in &strips", "for &reach in &f.strips", "`Walked` has only the reach of each strip"),
                Diff("s.reach", "reach", "`Walked` has only the reach of each strip"),
                Diff("let (pieces, strips) = match rechart.then(|| rechart::value(f, flux)).flatten()", "match f.charted", WALKED),
                Diff("recharted = true; (Vec::new(), Vec::new())", "", "no part of the bounds"),
                Diff(Cut("None => (pieces, strips), };", "piece_brackets: Vec::new(), });", "0b523df662f00525"), "None => {} }", "the data of the face: no part of the bounds"),
                Diff("Ok(Set { faces: data, flux,", "Set {", UNREAD),
                Diff(", recharted, })", ", }", UNREAD),
            ),
        ),
        Pair("enclose", "Engine::total", "lib", "total", (
            Diff("(&self)", "(set: &Set, cells: &Vec<Cell>)", "the set and the cells of the engine are arguments"),
            Diff("self.cells", "cells", "the same"),
            Diff("self.set", "set", "the same"),
        )),
        Pair("enclose", "struct Set", "lib", "struct Set", (Diff("<'a>", "", UNREAD), Diff("faces: Vec<FaceData<'a>>, flux: Flux,", "", UNREAD), Diff(", recharted: bool", "", UNREAD))),
        Pair("enclose", "struct Cell", "lib", "struct Cell", (Diff("kind: Kind, t0: f64, t1: f64, depth: u32,", "", UNREAD), Diff(", rem: f64, split_t: bool", "", UNREAD))),
    ),
    own={
        "FloatTests": "the trait of `is_finite`",
        "FloatTests for Real": "`is_finite` of `f64`",
        "Corner": "what the two calls of `gap_at` and `join_length` give for one corner",
        "Walked": "what `walk`, `seams` and `rechart::value` give for one face, and the weight",
    },
)
