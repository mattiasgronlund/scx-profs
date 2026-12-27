# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_cell`: one smooth run of a span cell, at the commit of SCX #1040."""
from compare_mass import Crate, Cut, Diff, Pair

CAST = "the cast of a `usize` to an `f64`"
NAMED = "a pattern in the parameters is a name in Rattle, and the first lines of the body have the patterns"
SERIES = "the closure `series` is a parameter in Rattle, with the promise as a premise: it and its arguments are not proved here"

CRATE = Crate(
    commit="6718373d26",
    rust={"enclose": "crates/scx-mass/src/enclose.rs", "patch": "crates/scx-mass/src/patch.rs"},
    rattle={"lib": "src/lib.rt"},
    pairs=(
        Pair("enclose", "up", "lib", "up"),
        Pair("enclose", "mag", "lib", "mag"),
        Pair("enclose", "moments", "lib", "moments", (Diff("(i + 1) as f64", "<usize as FloatCast<f64>>::cast(i + 1)", CAST),)),
        Pair("patch", "short_of", "lib", "short_of"),
        Pair("enclose", "middle", "lib", "middle", (Diff("patch::short_of", "short_of", "the two functions are in one file in Rattle"),)),
        Pair(
            "enclose",
            "Engine::series_part_in",
            "lib",
            "series_part_in",
            (
                Diff(
                    "<const L: usize>(memo: &mut Memo<'a>, (p, trace): (&Piece<'a>, Trace), fc: Face<'a>, ends: (End, End), (t0, t1): (f64, f64)",
                    "<E, S, F>(mut series: F, t: (f64, f64)",
                    SERIES,
                ),
                Diff("(s0, s1, sm): (f64, f64, f64)", "s: (f64, f64, f64)", NAMED),
                Diff(", (near, flux): (Point2, Flux)", "", SERIES),
                Diff("MassError> {", "E> where S: Coefficients + Drop, F: FnMut(Ivl, Ivl, usize, bool) -> Result<S, E> + Drop + Unconditional, {", SERIES),
                Diff("", "let (t0, t1) = t; let (s0, s1, sm) = s;", NAMED),
                Diff(Cut("let mut series =", "Ok(Self::integrand(&phi, flux, top)) };", "9d17e306bba6df78"), "", SERIES),
                Diff("i as f64", "<usize as FloatCast<f64>>::cast(i)", CAST),
                Diff("j as f64", "<usize as FloatCast<f64>>::cast(j)", CAST),
            ),
        ),
    ),
    own={"Coefficients": "a premise: what `Ser::at` gives"},
)
