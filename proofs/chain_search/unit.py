# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `chain_search`."""
from units import Unit

CHAIN = "crates/scx-algo/src/geom/placement_chain"

UNIT = Unit(
    name="chain_search",
    generic=True,
    rust={"search": f"{CHAIN}/search.rs", "chain": f"{CHAIN}.rs"},
    rattle={"lib": "proofs/chain_search/src/lib.rt"},
    functions={
        ("lib", "numbered"): "chain",
        ("lib", "middle"): "search",
        **{
            ("lib", f"{owner}::{name}"): "search"
            for owner, names in {
                "Work": ("read",),
                "End": ("signed",),
                "<Part as PartialEq>": ("eq",),
                "<Part as PartialOrd>": ("partial_cmp",),
                "<Part as Ord>": ("cmp",),
                "Part": ("halves",),
                "Hunt": (
                    "new", "reached", "bound", "is_broken", "is_kept", "is_done", "know", "start", "divide", "keep",
                    "bounded", "extreme",
                ),
                "Ask": ("run",),
                "Found": ("hunt", "range", "verdict"),
            }.items()
            for name in names
        },
    },
    imports={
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
        "chain": {
            "fmt": "core",
            **{n: "scx_num::budget" for n in ("Budget", "Stop")},
            "ErrorKind": "scx_num::error",
            **{n: "scx_num::interval" for n in ("Ivl", "cmax", "cmin", "round_up")},
            **{n: "scx_num::math" for n in ("Affine", "PI", "Point3", "Vec3")},
            "Trig": "scx_num::trig",
            "Line": "super::datum",
        },
    },
    fixed={("lib", "plain"): "fn plain(x: Real) -> f64 { f64::from_bits(x.to_bits()) }"},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::cmp::Ordering; use core::num::MaybeNan;'
        " use std::collections::BinaryHeap; use budget::{Budget, Stop}; use interval::{Ivl, cmax, cmin};"
        " type Real = MaybeNan<f64>; impl Work<'_> {} impl End {} impl Part {}"
        " impl<'a, Question: Drop, C: Chain<Question> + Drop> Hunt<'a, C, Question> {}"
        " impl<'a, Question: Drop, C: Chain<Question> + Drop> Ask<'a, C, Question> {}"
        " impl<Question: Drop, C: Chain<Question> + Drop> Found<'_, C, Question> {}"
    },
    structs={
        **{("lib", n): "search" for n in ("Ask", "Found", "Work", "Part", "Hunt")},
        **{("lib", n): "chain" for n in ("Reached", "Extreme", "Range", "Reading")},
    },
    enums={
        **{("lib", n): "search" for n in ("Halt", "End")},
        **{("lib", n): "chain" for n in ("ChainError", "Verdict")},
    },
    impls={
        ("lib", f"<Part as {name}>"): ("search", ()) for name in ("PartialEq", "Eq", "PartialOrd", "Ord")
    },
    # The struct `Chain` of Rust is a trait here, with the two functions that the search uses.
    rattle_only={
        ("lib", "Chain"): "trait Chain<Question> { fn cost(&self) -> u64;"
        " fn read(&self, question: &Question, inputs: &[Ivl]) -> Reading; }",
    },
    left_out={"chain": ("<ChainError as core::error::Error>", "<ChainError as fmt::Display>")},
    complete=("search",),
    not_proved=(
        "`Hunt::bounded`: the clauses `best` and `made`, so each promise of the search rests on these two clauses",
        "`Chain`: the law of its readings is an assumption",
    ),
)
