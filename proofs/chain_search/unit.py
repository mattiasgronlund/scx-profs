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
            ("lib", "End::signed"): "search",
            ("lib", "<Part as PartialEq>::eq"): "search",
            ("lib", "<Part as PartialOrd>::partial_cmp"): "search",
            ("lib", "<Part as Ord>::cmp"): "search",
            ("lib", "Part::halves"): "search",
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
        **{("lib", n): "search" for n in ("Work", "Part")},
        **{("lib", n): "chain" for n in ("Reading",)},
    },
    enums={
        **{("lib", n): "search" for n in ("Halt", "End")},
    },
    impls={
        ("lib", f"<Part as {name}>"): ("search", ()) for name in ("PartialEq", "Eq", "PartialOrd", "Ord")
    },
    unlike={
        **{("lib", f"struct {n}"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`") for n in ("Ask", "Found", "Hunt")},
        **{
            ("lib", n): ("chain", "it has `Clone` and `PartialEq` only in Rust")
            for n in ("struct Reached", "struct Extreme", "struct Range", "enum Verdict")
        },
        ("lib", "enum ChainError"): ("chain", "Rattle has only the cases that the search gives"),
    },
    # The struct `Chain` of Rust is a trait here, with the two functions that the search uses.
    rattle_only={
        ("lib", "Chain"): "trait Chain<Question> { fn cost(&self) -> u64;"
        " fn read(&self, question: &Question, inputs: &[Ivl]) -> Reading; }",
    },
    left_out={"chain": ("<ChainError as core::error::Error>", "<ChainError as fmt::Display>")},
    different={
        ("lib", "Work::read"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::new"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::reached"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::bound"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::is_broken"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::is_kept"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::is_done"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::know"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::start"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::divide"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::keep"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::bounded"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Hunt::extreme"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Ask::run"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Found::hunt"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Found::range"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
        ("lib", "Found::verdict"): ("search", "Rattle has the type parameters `Question` and `C: Chain<Question>`: `Chain` is a trait there, and Rust names the struct `Chain`"),
    },
    signatures=(
        ("lib", "Work::read"),
        ("lib", "Hunt::new"),
        ("lib", "Hunt::reached"),
        ("lib", "Hunt::bound"),
        ("lib", "Hunt::is_broken"),
        ("lib", "Hunt::is_kept"),
        ("lib", "Hunt::is_done"),
        ("lib", "Hunt::know"),
        ("lib", "Hunt::start"),
        ("lib", "Hunt::divide"),
        ("lib", "Hunt::keep"),
        ("lib", "Hunt::bounded"),
        ("lib", "Hunt::extreme"),
        ("lib", "Ask::run"),
        ("lib", "Found::hunt"),
        ("lib", "Found::range"),
        ("lib", "Found::verdict"),
    ),
    helpers={
        ("lib", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
    },
    consts={
        ("lib", "ROUNDINGS"): "search",
    },
    complete=("search",),
    not_proved=(
        "`Chain`: the law of its readings is an assumption",
    ),
)
