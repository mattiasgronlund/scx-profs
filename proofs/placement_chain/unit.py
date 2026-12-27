# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `placement_chain`."""
from units import Unit

CHAIN = "crates/scx-algo/src/geom/placement_chain.rs"
SEARCH = "crates/scx-algo/src/geom/placement_chain/search.rs"

METHODS = {
    "ChainError": ("kind", "name"),
    "Turned": ("about", "nearest", "apply", "undo"),
    "Measure": ("question", "is_kink"),
    "Sight": ("read", "through"),
    "Seen": ("effect_of_turn",),
    "Ready": ("new", "step"),
    "Chain": (
        "new", "links", "inputs", "placements", "cost", "check_count", "points", "check_ranges",
    ),
    "Extreme": ("gap",),
    "Range": ("proved",),
}

SEARCH_METHODS = {
    "End": ("signed",),
    "Part": ("halves",),
    "Hunt": ("new", "reached", "is_broken", "know"),
}

PART = "a `Part` keeps its numbers as `f64`, so that `total_cmp` sees their bits, and Rattle reads them with `MaybeNan::new`"

UNIT = Unit(
    name="placement_chain",
    generic=True,
    rust={"chain": CHAIN, "search": SEARCH, "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/placement_chain/src/lib.rt", "search_rt": "proofs/placement_chain/src/search.rt"},
    functions={
        **{
            ("lib", n): "chain"
            for n in ("both", "enclosed", "direction", "unit_or_any", "length", "triple", "angle", "checked_gap", "numbered")
        },
        **{("lib", f"{owner}::{name}"): "chain" for owner, names in METHODS.items() for name in names},
        ("search_rt", "middle"): "search",
        ("search_rt", "<Part as PartialEq>::eq"): "search",
        ("search_rt", "<Part as PartialOrd>::partial_cmp"): "search",
        ("search_rt", "<Part as Ord>::cmp"): "search",
        **{("search_rt", f"{owner}::{name}"): "search" for owner, names in SEARCH_METHODS.items() for name in names},
    },
    imports={
        "chain": {
            "fmt": "core",
            **{n: "scx_num::budget" for n in ("Budget", "Stop")},
            "ErrorKind": "scx_num::error",
            **{n: "scx_num::interval" for n in ("Ivl", "cmax", "cmin", "round_up")},
            **{n: "scx_num::math" for n in ("Affine", "PI", "Point3", "Vec3")},
            "Trig": "scx_num::trig",
            "Line": "super::datum",
        },
        "search": {
            "BinaryHeap": "std::collections",
            **{n: "scx_num::budget" for n in ("Budget", "Stop")},
            **{n: "scx_num::interval" for n in ("Ivl", "cmax", "cmin")},
            **{
                n: "super"
                for n in (
                    "Chain", "ChainError", "Extreme", "Question", "Range", "Reached", "Reading", "Verdict", "numbered",
                )
            },
        },
    },
    others={"rt_vectors": "proofs/vectors/src/lib.rt"},
    taken={("lib", "PI"): "rt_vectors"},
    fixed={("search_rt", "plain"): "fn plain(x: Real) -> f64 { f64::from_bits(x.to_bits()) }"},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use affine::Affine; use'
        " budget::{ Budget, Stop }; use datum::Line; use"
        " errors::ErrorKind; use interval::{ Ivl, cmax, cmin, round_up }; use trig::Trig; use vectors::{"
        " FloatTests, PI, Point3, UnitVec3, Vec3 }; mod search; type Real = MaybeNan<f64>; impl ChainError {} impl Extreme {} impl Range {} impl Turned"
        " {} impl Measure {} impl Sight {} impl Seen {} impl Ready {} impl Chain {}",
        "search_rt": "use core::cmp::Ordering; use core::num::MaybeNan; use std::collections::BinaryHeap;"
        " use budget::{Budget, Stop}; use interval::{Ivl, cmax, cmin};"
        " use super::{Chain, ChainError, Extreme, Question, Range, Reached, Reading, Verdict, numbered};"
        " type Real = MaybeNan<f64>; impl Work<'_> {} impl End {} impl Part {} impl<'a> Hunt<'a> {} impl<'a> Ask<'a> {}"
        " impl Found<'_> {}",
    },
    structs={
        **{
            ("lib", n): "chain"
            for n in (
                "Effects", "Reached", "Extreme", "Range", "Chain", "Turned", "Step", "Question", "Seen", "Base", "Reading",
            )
        },
        **{("search_rt", n): "search" for n in ("Ask", "Found", "Hunt", "Work", "Part")},
    },
    enums={
        **{("lib", n): "chain" for n in ("Link", "Measure", "ChainError", "Verdict", "Ready", "Moved", "Sight")},
        **{("search_rt", n): "search" for n in ("Halt", "End")},
    },
    impls={
        ("search_rt", f"<Part as {name}>"): ("search", ()) for name in ("PartialEq", "Eq", "PartialOrd", "Ord")
    },
    consts={
        ("lib", "UNIT"): "chain",
        ("lib", "MAX_PARTS"): "chain",
        ("search_rt", "ROUNDINGS"): "search",
    },
    underived={
        ("lib", "Link"): ("PartialEq",),
        ("lib", "Effects"): ("PartialEq",),
        ("lib", "Chain"): ("PartialEq",),
    },
    rattle_only={
        ("lib", "FloatSteps"): "trait FloatSteps: Copy { fn next_up(self) -> Self; fn signum(self) -> Self; }",
        ("lib", "<f64 as FloatSteps>"): "impl FloatSteps for f64"
        " { fn next_up(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) }"
        " fn signum(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).signum()) } }",
    },
    different={
        ("lib", "Chain::read"): (
            "chain",
            "Rust makes `steps` with `.map(..).collect()`, and the closure writes to `end`. In Rattle, `collect` does"
            " not say what is in `end` after it. Rattle has a `for` loop with the same body",
        ),
        ("lib", "Chain::effects"): ("chain", "it is the same, and it calls `Chain::read`"),
        ("lib", "Chain::verdict"): ("chain", "it is the same, and it calls `Ask::run` and `Found::verdict`"),
        ("search_rt", "Work::read"): ("search", "it is the same, and it calls `Chain::read`"),
        ("search_rt", "Hunt::bound"): ("search", PART),
        ("search_rt", "Hunt::is_kept"): ("search", "it is the same, and it calls `Hunt::bound`"),
        ("search_rt", "Hunt::is_done"): ("search", PART),
        ("search_rt", "Hunt::start"): ("search", "it is the same, and it calls `Hunt::bounded`"),
        ("search_rt", "Hunt::divide"): (
            "search",
            f"{PART}. Rust has `work.read(..).and_then(|over| self.bounded(..))`. In Rattle, no fact says that `self` stays"
            " the same when `and_then` does not call the closure, so Rattle has a `match`",
        ),
        ("search_rt", "Hunt::keep"): ("search", PART),
        ("search_rt", "Hunt::bounded"): (
            "search",
            "a `Part` keeps its numbers as `f64`, so that `total_cmp` sees their bits, and Rattle writes them with `plain`."
            " Rattle also has `ZERO` for `0.0`",
        ),
        ("search_rt", "Hunt::extreme"): ("search", "it is the same, and it calls `Hunt::bound`"),
        ("search_rt", "Found::hunt"): ("search", "it is the same, and it calls `Work::read` and `Hunt::divide`"),
        ("search_rt", "Ask::run"): ("search", "it is the same, and it calls `Found::hunt`"),
        ("search_rt", "Found::range"): ("search", "it is the same, and it calls `Hunt::extreme`"),
        ("search_rt", "Found::verdict"): ("search", "it is the same, and it calls `Hunt::is_kept`"),
    },
    left_out={
        "chain": (
            "<ChainError as fmt::Display>",
            "<ChainError as core::error::Error>",
            "fn Chain::range",
        ),
    },
    helpers={
        ("lib", "fn Chain::range"): "it has the text of Rust, and it calls `Ask::run`. In `different`, it must also be in `NOT_CALLED` of `units.py`"
        " for `krawczyk.rs`, which has a call `self.range()`",
        ("search_rt", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
    },
    complete=("chain", "search"),
    not_proved=(
        "`Chain::placements`: the distance of the frames from the exact ones",
        "`Chain::effects`: that `by_input` holds the slopes of the exact result at the inputs. The contract is for the value, and"
        " for the number of the effects",
    ),
)
