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
        ("lib", "Chain::read"): "chain",
        ("lib", "Chain::effects"): "chain",
        ("lib", "Chain::range"): "chain",
        ("lib", "Chain::verdict"): "chain",
        ("search_rt", "Work::read"): "search",
        ("search_rt", "Hunt::bound"): "search",
        ("search_rt", "Hunt::is_kept"): "search",
        ("search_rt", "Hunt::extreme"): "search",
        ("search_rt", "Found::verdict"): "search",
        ("search_rt", "Found::range"): "search",
        ("search_rt", "Hunt::keep"): "search",
        ("search_rt", "Hunt::is_done"): "search",
        ("search_rt", "Hunt::bounded"): "search",
        ("search_rt", "Hunt::start"): "search",
        ("search_rt", "Hunt::divide"): "search",
        ("search_rt", "Found::hunt"): "search",
        ("search_rt", "Ask::run"): "search",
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
    },
    left_out={
        "chain": (
            "<ChainError as fmt::Display>",
            "<ChainError as core::error::Error>",
        ),
    },
    complete=("chain", "search"),
    not_proved=(
        "`effects`, the error `TooLarge`: the clause `cause` refuses a wrong `TooLarge` only for the measures, links and"
        " values of the clause `enough`: usual directions and a limit of the sizes. For larger numbers, the contract accepts"
        " `TooLarge` for each value, also where the ends of the true reading are finite",
        "`effects`, the width of the value for `Angle`: `Trig::atan2` promises no width, thus the contract accepts a value"
        " that is finite and too wide, if it holds the exact result. It thus also accepts a wrong `NoSlope` for `Angle`",
        "`effects`, the width of the effects for `Angle`: the contract accepts effects that are finite and too wide, if they"
        " hold the slopes of the exact result. The same is true for `Distance` and `AxisOffset` where the exact result is"
        " too small for the conditions `LongEnough` and `OffsetEnough` of the clause `spread`. The limit for `AxisOffset`"
        " grows as 8^n for n links, thus it refuses few wide effects of a long chain",
        "`effects`, the width of the value and of the effects for a chain that does not meet the condition `IsFine` of the"
        " clauses `narrow`, `spread` and `slope`: the contract accepts each finite width. The condition limits the sizes and"
        " the widths of the prepared links. `is_fine` in `specs/Callers.antt` gives it for a chain of `Chain::new`, for usual axes"
        " and explicit limits of the sizes. The measure `Angle` does not meet it",
    ),
)
