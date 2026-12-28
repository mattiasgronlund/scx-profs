# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_rim`: the cell of a trim along a line of a net, at the commit of SCX #1040."""
from compare_mass import Const, Crate, Cut, Diff, Pair

NAMED = "a pattern in the parameters is a name in Rattle, and the first lines of the body have the patterns"
FACE = "the face, its surface and the flux are one value with the functions of the trait `Face`"
FAIL = "the error is a type of the trait"
READ = "the closure `range` is the function `Face::read`: `reading` has its text"
CELLS = "the readings of the cell are functions of the trait `Cells`: their promises are premises"
SMALL = "`rim` and `span` call the function for the capacity `SMALL`"
LOW = "each caller in the proof has `top = false`: the proof does not cover `true`"
WEIGHT = "`sw` is `p.sign * w`"
VALUE = "the function gives the value, and does not write it in the cell"
SPLIT = "the direction of the next split has no part in the value"
UNREAD = "no compared text reads this: Rattle refuses a field or a variant that is not there"
HEAD = "a part of a Rust function is a function in Rattle"
END = "the end of the function of the part"

CRATE = Crate(
    commit="6718373d26",
    rust={
        "enclose": "crates/scx-mass/src/enclose.rs",
        "flux": "crates/scx-mass/src/flux.rs",
        "tseries": "crates/scx-mass/src/tseries.rs",
    },
    rattle={"lib": "src/lib.rt", "vectors": "../vectors/src/lib.rt", "series": "../mass_series/src/lib.rt"},
    consts=(Const("RIM", "enclose", "lib"), Const("SMALL", "tseries", "series")),
    pairs=(
        Pair("enclose", "Patch::near", "lib", "Patch::near", (Diff("", "-> f64", "Rattle needs the type of the result for the contract of a closure"),)),
        Pair("enclose", "mag", "lib", "mag"),
        Pair("enclose", "intersect", "lib", "intersect"),
        Pair(
            "enclose",
            "Engine::rim",
            "lib",
            "rim",
            (
                Diff("(fc: Face<'a>, flux: Flux", "<F: Face>(fc: F", FACE),
                Diff("(u, v): (Ivl, Ivl)", "place: (Ivl, Ivl)", NAMED),
                Diff("(du, long): (Ivl, Ivl)", "rate: (Ivl, Ivl)", NAMED),
                Diff("(dt, ds): (Ivl, Ivl)", "size: (Ivl, Ivl)", NAMED),
                Diff("MassError", "F::Fail", FAIL),
                Diff("let s = fc.surface();", "let (u, v) = place; let (du, long) = rate; let (dt, ds) = size;", NAMED + ". The surface is in the face"),
                Diff("patches(s, u, v)", "fc.patches(u, v)", FACE),
                Diff(
                    """let range = |u, v, near| -> Result<Ivl, MassError> {
                        let phi = eval(fc, &Ser::<SMALL>::var_t(u, 1), &Ser::var_s(v, 1), near)?;
                        Ok(Self::integrand(&phi, flux, false).at(0, 0))
                    };""",
                    "",
                    READ,
                ),
                Diff("range(q.u", "fc.read(q.u", READ),
                Diff("range(u, v, near)", "fc.read(u, v, near)", READ),
            ),
        ),
        Pair(
            "enclose",
            "Engine::rim",
            "lib",
            "reading",
            (
                Diff(
                    "range = |u, v, near| -> Result<Ivl, MassError>",
                    "fn reading<S: Surface>(fc: S, flux: Flux, u: Ivl, v: Ivl, near: Point2) -> Result<Ivl, S::Fail>",
                    "a closure is a function in Rattle. Its arguments have also what the closure takes from `rim`",
                ),
                Diff("eval(fc, ", "fc.eval(", "a function of the trait `Surface`: its promise is a premise"),
                Diff("Self::integrand(&phi, flux, false)", "integrand(&phi, flux)", LOW),
            ),
            ("range = |u, v, near|", "at(0, 0)) }"),
        ),
        Pair(
            "enclose",
            "Engine::span",
            "lib",
            "span",
            (
                Diff(
                    "",
                    "fn span<F: Cells>(fc: F, place: (Ivl, Ivl), rate: (Ivl, Ivl), size: (Ivl, Ivl), sw: f64, w: f64, sliver: Ivl, on: bool,"
                    " cuts: &[f64], hidden: bool, net: bool) -> Result<Ivl, F::Fail> { let (u, vr) = place; let mut sliver = sliver;",
                    HEAD + ": its arguments are what `span` knows at this line",
                ),
                Diff("(on_u || on_v)", "on", "`on` is `on_u || on_v`"),
                Diff("patch::net_of(surface).is_some()", "net", "`net` is this value"),
                Diff(
                    """self.charge(face, 1)?;
                    let c = trace.coeffs(&mut self.memo, &p, Ivl::new(t0, t1), 1);
                    let du = c.get(1).map_or(Ivl::whole(), |x| x[0]);
                    let area = (Ivl::from(t1) - Ivl::from(t0), Ivl::from(s1) - Ivl::from(s0));""",
                    "",
                    "`rate` is `(du, vb - va)` and `size` is `area`: `mass_cuts` has `du`. The charge is only for the budget",
                ),
                Diff("Self::rim(fc, flux, (u, vr), (du, vb - va), area)", "rim(fc, place, rate, size)", "the same arguments by their names"),
                Diff("on_u || on_v", "on", "`on` is `on_u || on_v`"),
                Diff(
                    Cut("let dv = vb - va; let from_t = s0.abs().max(s1.abs()) * (dv.hi - dv.lo); let from_s", "cell.split_t = k.hi - k.lo < h; }", "7aae1768cc87d213"),
                    "let range = fc.crude()?;",
                    CELLS + ". Without the parts of the box, the value is the whole line",
                ),
                Diff("(Ivl::from(t1) - Ivl::from(t0)) * (Ivl::from(s1) - Ivl::from(s0))", "size.0 * size.1", "`size` has the two lengths"),
                Diff("p.sign * w", "sw", WEIGHT),
                Diff("cell.value =", "return Ok(", VALUE),
                Diff("cell.split_t = cell.depth.is_multiple_of(2);", "", SPLIT),
                Diff("; return Ok(());", ");", VALUE),
                Diff(Cut("let sm = s0", "from = to; }", "7fd0e2a954862057"), "", CELLS),
                Diff("(taylor + rem)", "fc.series(near)?", CELLS),
                Diff("p.sign * w", "sw", WEIGHT),
                Diff("cell.value =", "Ok(", VALUE),
                Diff(Cut("; cell.rem = rem.hi - rem.lo;", "(s1 - s0) * dv.mag(); } Ok(()) }", "1904bbc28d3d11fb"), ") }", VALUE + ". The rest is for the next split"),
            ),
            ("let (mut factors, mut one) =", "cell.split_t = by_u || from_t >= (s1 - s0) * dv.mag(); } Ok(()) }"),
        ),
        Pair("enclose", "Engine::resum", "lib", "Engine::resum"),
        Pair(
            "enclose",
            "Engine::run_unless",
            "lib",
            "Engine::renew",
            (
                Diff("", "fn renew(&mut self, next_resum: usize) -> usize { let mut next_resum = next_resum;", HEAD),
                Diff("", "next_resum }", END),
            ),
            ("if (self.drift", "self.cells.len() / 8 + 1; }"),
        ),
        Pair(
            "enclose",
            "Engine::integrand",
            "lib",
            "integrand",
            (
                Diff("<const L: usize>", "", SMALL),
                Diff("&P3<L>", "&[Ser<SMALL>; 3]", SMALL),
                Diff(", top: bool", "", LOW),
                Diff("Ser<L>", "Ser<SMALL>", SMALL),
                Diff("flux.turn(", "flux.axis.cyclic_to_last(", "the last pair compares the two functions"),
                Diff("if top { h.product_top(&jac) } else { h * jac }", "h * jac", LOW),
            ),
        ),
        Pair(
            "flux",
            "Flux::turn",
            "vectors",
            "Axis::cyclic_to_last",
            (
                Diff("turn", "cyclic_to_last", "the function is of the axis, not of the flux"),
                Diff("[x, y, z]: [T; 3]", "xyz: [T; 3]", NAMED),
                Diff("", "let [x, y, z] = xyz;", NAMED),
                Diff("self.axis", "self", "the function is of the axis, not of the flux"),
                Diff("Axis::X", "Self::X", "the same name"),
                Diff("Axis::Y", "Self::Y", "the same name"),
                Diff("Axis::Z", "Self::Z", "the same name"),
            ),
        ),
        # The types
        *(Pair("enclose", n, "lib", n) for n in ("struct Patch", "type Rim")),
        Pair("flux", "struct Flux", "lib", "struct Flux"),
        Pair(
            "enclose",
            "struct Cell",
            "lib",
            "struct Cell",
            (Diff("kind: Kind, t0: f64, t1: f64, depth: u32,", "", UNREAD), Diff(", rem: f64, split_t: bool", "", UNREAD)),
        ),
        Pair(
            "enclose",
            "struct Engine",
            "lib",
            "struct Engine",
            (
                Diff("<'a, 'm>", "", "the lifetimes of the fields that are not there"),
                Diff("set: Set<'a>, meter: Meter<'m>,", "", UNREAD),
                Diff("heap: BinaryHeap<Entry>, seq: u64,", "", UNREAD),
                Diff("open: usize,", "", UNREAD),
                Diff(", memo: Memo<'a>, spans: BTreeMap<(usize, usize, usize), Option<Ivl>>", "", UNREAD),
            ),
        ),
    ),
    own={
        "Face": "a premise: `patches`, and `read`, for which `reading` has the text. `mass_cuts` proves both",
        "Cells": "a premise: the range over the clipped patches, and the series",
        "Surface": "a premise: `eval`",
    },
)
