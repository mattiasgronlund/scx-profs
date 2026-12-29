# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_sum`: the functions of `Engine` that make the sum. `compare.py` has no copy of `struct Engine`, so it
does not compare their bodies. It compares the other functions, by `unit.py`."""
from compare_mass import Const, Crate, Diff, Pair

UNIT = "`compare.py` compares it, by `unit.py`"
PART = "Rattle has only the fields that the sum uses"

CRATE = Crate(
    commit="cabbc1efc0",
    rust={"enclose": "crates/scx-mass/src/enclose.rs", "breaks": "crates/scx-mass/src/breaks.rs", "kronrod": "crates/scx-mass/src/kronrod.rs"},
    rattle={"lib": "src/lib.rt"},
    consts=(Const("POLL", "breaks", "lib"),),
    pairs=(
        Pair("enclose", "Engine::tally", "lib", "Engine::tally", (Diff("-1.0", "MINUS_ONE", "the constant has this value"),)),
        Pair("enclose", "Engine::resum", "lib", "Engine::resum"),
        Pair("enclose", "Engine::sum", "lib", "Engine::sum"),
        Pair("enclose", "Engine::total", "lib", "Engine::total"),
        Pair("enclose", "Engine::inner", "lib", "Engine::inner"),
        Pair(
            "enclose",
            "Engine::poll",
            "lib",
            "Engine::poll",
            (
                Diff("let at = Entity::from(RegionId::OUTSIDE);", "", "the place of an error has no part in `MassError::Cancelled`"),
                Diff("self.meter.poll()", "self.meter.stop.check()", "`Meter::poll` has this one call, and gives `Fail::Cancelled` for its error"),
                Diff("|f| fail(at, f)", "|_| MassError::Cancelled", "`fail` makes `MassError::Cancelled` of `Fail::Cancelled`"),
            ),
        ),
        # The types
        Pair(
            "enclose",
            "struct Engine",
            "lib",
            "struct Engine",
            (
                Diff("cap: usize, heap: BinaryHeap<Entry>, seq: u64,", "", PART),
                Diff(
                    """, memo: Memo<'a>, spans: BTreeMap<(usize, usize, usize), Option<Ivl>>, asked: Option<f64>,
                    #[cfg(test)]
                    runs_read: usize""",
                    "",
                    PART,
                ),
            ),
        ),
        Pair(
            "enclose",
            "struct Set",
            "lib",
            "struct Set",
            (
                Diff("Vec<FaceData<'a>>, flux: Flux", "PhantomData<&'a ()>", PART + ", and `faces` has only the lifetime"),
                Diff(", corners: f64, recharted: bool", "", PART),
            ),
        ),
        Pair(
            "enclose",
            "struct Cell",
            "lib",
            "struct Cell",
            (
                Diff("kind: Kind, t0: f64, t1: f64, depth: u32,", "", PART),
                Diff(", rem: f64, split_t: bool, stuck: bool", "", PART),
            ),
        ),
        Pair(
            "kronrod",
            "struct Meter",
            "lib",
            "struct Meter",
            (
                Diff("budget: &'a mut Budget,", "", "Rattle has only the field that `Engine::poll` reads"),
                Diff(", allowance: Option<u64>, spent: u64, missed: bool", "", "Rattle has only the field that `Engine::poll` reads"),
            ),
        ),
    ),
    own={
        "MassError": "it has only the variant that `Engine::poll` can give",
        "VolumeEnclosure": UNIT,
        "SignedVolume": UNIT,
        "Settle": UNIT,
        "Sign": UNIT,
        **{
            name: UNIT
            for name in ("up", "mag", "norm", "span_range", "moments", "intersect", "padded", "cap_area", "caps_bound", "signless", "at_least", "firm", "summed")
        },
        "FloatTests": UNIT,
        "FloatTests for Real": UNIT,
    },
)
