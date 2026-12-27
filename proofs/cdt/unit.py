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
            "Cdt::anchor",
            "Cdt::locate_from",
            "Cdt::locate_recording",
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
        "lib": '#![targets("x86_64-linux")] mod replay; use replay::Watch; use core::cmp::Ordering; use'
        " core::num::MaybeNan; use budget::{ Budget, Exhausted }; use errors::ErrorKind; use exact_signs::{"
        " incircle, orient2d }; use ranges::FloatTests; use vectors::Point2; ghost { from Prim.Native.Nat use"
        " ◌ - ◌ }; ghost { from native.List use get_elem? }; ghost { from native.List use take }; ghost { from"
        " native.Bool use eqb }; ghost { from std.List use map }; type Real = MaybeNan<f64>; impl CdtError {}"
        " impl Tri {} impl Triangulation {} impl Cdt {}",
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
    consts={
        ("lib", "NONE"): "cdt",
        ("lib", "OUTER"): "cdt",
    },
    different={
        ("lib", "Cdt::repoint"): ("cdt", "a `for` loop with `break` stands for `iter_mut().find(..)`"),
        ("lib", "Cdt::insert_recording"): ("cdt", "two tests of coordinates stand for `==` of two `Point2`"),
        ("lib", "Cdt::insert"): ("cdt", "it is the same, and it calls `Cdt::insert_recording`"),
        ("lib", "Cdt::flip"): ("cdt", "it is the same, and it calls `Cdt::repoint`"),
        ("lib", "Cdt::legalize"): ("cdt", "it is the same, and it calls `Cdt::flip`"),
    },
    helpers={
        ("lib", "const MAX"): "the functions of `different` use it for `f64::MAX`",
        ("lib", "const MIN"): "the functions of `different` use it for `f64::MIN`",
    },
    complete=("cdt", "replay"),
    not_proved=(
        "`InsertionCache::build`: it has no copy, because the library of Rattle has no `chunks` and no `div_ceil`",
        "`Block::apply`: `replays` is about the runs of `specs/ReplayRuns.antt`; no contract says yet that `insert_recording` makes such a run",
        "`insert`, `insert_recording`, `legalize` without `all`: the sides that end at the new point are locally Delaunay",
        "a triangulation with sides that are locally Delaunay has empty circles",
        "the triangles cover the enclosing triangle and do not overlap",
        "`locate_from`, `locate_recording`: a walk that finds the point; `Lost` is a possible answer",
    ),
)
