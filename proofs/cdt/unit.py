# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `cdt`."""
from units import Unit

CDT = "crates/scx-algo/src/cdt.rs"

UNIT = Unit(
    name="cdt",
    generic=True,
    rust={"cdt": CDT, "replay": "crates/scx-algo/src/cdt/replay.rs"},
    rattle={"lib": "proofs/cdt/src/lib.rt", "watch": "proofs/cdt/src/replay.rt"},
    functions={
        ("lib", name): "cdt"
        for name in (
            "slot",
            "turn",
            "nth",
            "check_size",
            "CdtError::kind",
            "Tri::turned",
            "Tri::bump",
            "Triangulation::len",
            "Triangulation::is_empty",
            "Triangulation::points",
            "Cdt::next_id",
            "Cdt::grow",
            "Cdt::pt",
            "Cdt::tri",
            "Cdt::tri_mut",
            "Cdt::orient",
            "Cdt::facing",
            "Cdt::repoint",
            "Cdt::anchor",
            "Cdt::locate_from",
            "Cdt::locate_recording",
            "Cdt::insert",
            "Cdt::insert_recording",
            "Cdt::flip",
            "Cdt::legalize",
        )
    }
    | {("lib", "<CdtError as From<Exhausted>>::from"): "cdt"}
    | {("watch", f"<{of} as Watch>::{name}"): "replay" for of in ("()", "Trace") for name in ("read", "write")}
    | {("watch", name): "replay" for name in ("Block::apply", "InsertionCache::len", "InsertionCache::is_empty", "InsertionCache::reused")},
    imports={
        "replay": {
            "Budget": "super",
            "Cdt": "super",
            "CdtError": "super",
            "Point2": "super",
            "Tri": "super",
            "slot": "super",
            "Arc": "std::sync",
        },
        "cdt": {
            "InsertionCache": "replay",
            "Watch": "replay",
            "Ordering": "core::cmp",
            "fmt": "core",
            "VecDeque": "std::collections",
            "Budget": "scx_num::budget",
            "Exhausted": "scx_num::budget",
            "ErrorKind": "scx_num::error",
            "incircle": "scx_num::predicates",
            "orient2d": "scx_num::predicates",
            "Point2": "scx_num::vector2d",
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] mod replay; use replay::Watch; use core::cmp::Ordering; use core::num::MaybeNan;'
        " use budget::{Budget, Exhausted}; use errors::ErrorKind; use exact_signs::{incircle, orient2d};"
        " use ranges::FloatTests; use vectors::Point2; type Real = MaybeNan<f64>;"
        " impl CdtError {} impl Tri {} impl Triangulation {} impl Cdt {}",
        "watch": "use crate::{Cdt, CdtError, Tri, slot}; use budget::Budget; use std::sync::Arc; use vectors::Point2;"
        " impl Block {} impl InsertionCache {}",
    },
    structs={("lib", n): "cdt" for n in ("Tri", "Cdt", "Round", "Triangulation")}
    | {("watch", n): "replay" for n in ("Block", "InsertionCache", "Trace")},
    enums={("lib", n): "cdt" for n in ("CdtError", "Lenient", "Found")},
    impls={("lib", "<CdtError as From<Exhausted>>"): ("cdt", ()), ("watch", "<() as Watch>"): ("replay", ()), ("watch", "<Trace as Watch>"): ("replay", ())},
    traits={("watch", "Watch"): ("replay", ("read", "write"), ())},
    left_out={
        "cdt": (
            "<CdtError as fmt::Display>",
            "<CdtError as std::error::Error>",
            "<Triangulation as fmt::Debug>",
            "fn triangulate",
            "fn triangulate_as",
            "fn Triangulation::new",
            "fn Triangulation::new_cached",
            "fn Triangulation::build",
            "fn Triangulation::triangles",
            "fn Triangulation::insert",
            "fn Triangulation::split",
            "fn Triangulation::refine_kept",
            "fn Triangulation::refine_kept_observing",
            "struct Refine",
            "fn circumcentre",
            "fn encroaches",
            "fn hilbert_order",
            "fn hilbert_keys",
            "fn Cdt::new",
            "fn Cdt::check_enclosed",
            "fn Cdt::visit_fan",
            "fn Cdt::fan",
            "fn Cdt::side",
            "fn Cdt::ahead",
            "fn Cdt::mark",
            "fn Cdt::unmark",
            "fn Cdt::constrain",
            "fn Cdt::crossed",
            "fn Cdt::clear",
            "fn Cdt::sides",
            "fn Cdt::takes",
            "fn Cdt::sees",
            "fn Cdt::parity",
            "fn Cdt::inside",
            "enum Walk",
        ),
        "replay": ("fn InsertionCache::build",),
    },
    complete=("cdt", "replay"),
    partial=(("lib", "Cdt::legalize"), ("lib", "Cdt::insert"), ("lib", "Cdt::insert_recording")),
    not_proved=(
        "`InsertionCache::build`: it has no copy, because the library of Rattle has no `chunks` and no `div_ceil`",
        "`Block::apply`: `replays` is about the runs of `specs/ReplayRuns.antt`; no contract says yet that `insert_recording` makes such a run",
        "`legalize`, `insert`, `insert_recording`: they end if the limit of the budget is less than `u64::MAX`;"
        " for `Budget::unlimited()` a charge saturates and does not fail, and the end is not proved",
        "`legalize`, `insert`, `insert_recording`: a result that is Delaunay",
        "the triangles cover the enclosing triangle and do not overlap",
        "`locate_from`, `locate_recording`: a walk that finds the point; `Lost` is a possible answer",
    ),
)
