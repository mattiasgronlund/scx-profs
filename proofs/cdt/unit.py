# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `cdt`."""
from units import Unit

CDT = "crates/scx-algo/src/cdt.rs"

UNIT = Unit(
    name="cdt",
    generic=True,
    rust={"cdt": CDT, "replay": "crates/scx-algo/src/cdt/replay.rs"},
    rattle={"lib": "proofs/cdt/src/lib.rt", "watch": "proofs/cdt/src/replay.rt"}
    | {name: f"proofs/cdt/src/{name}.rt" for name in ("constrain", "order", "start", "inside")},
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
            "Triangulation::new",
            "Triangulation::build",
            "Triangulation::triangles",
            "Triangulation::insert",
            "Triangulation::split",
            "triangulate",
            "triangulate_as",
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
    | {
        ("constrain", f"Cdt::{name}"): "cdt"
        for name in ("visit_fan", "fan", "side", "mark", "unmark", "ahead", "crossed", "clear", "constrain")
    }
    | {("inside", f"Cdt::{name}"): "cdt" for name in ("parity", "inside", "sides", "sees", "takes")}
    | {("order", name): "cdt" for name in ("hilbert_order", "hilbert_keys")}
    | {("start", name): "cdt" for name in ("Cdt::new", "Cdt::check_enclosed", "circumcentre", "encroaches")}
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
        "lib": '#![targets("x86_64-linux")] mod replay; use replay::Watch; mod constrain; mod order; mod start; mod inside; use core::cmp::Ordering; use core::num::MaybeNan;'
        " use budget::{Budget, Exhausted}; use errors::ErrorKind; use exact_signs::{incircle, orient2d};"
        " use ranges::FloatTests; use vectors::Point2; type Real = MaybeNan<f64>;"
        " impl CdtError {} impl Tri {} impl Triangulation {} impl Cdt {}",
        "watch": "use crate::{Cdt, CdtError, Tri, slot}; use budget::Budget; use std::sync::Arc; use vectors::Point2;"
        " impl Block {} impl InsertionCache {}",
        "constrain": "use std::collections::VecDeque; use core::cmp::Ordering; use budget::Budget;"
        " use crate::{Cdt, CdtError, Lenient, NONE, Round, Tri, nth, slot, turn}; impl Cdt {}",
        "order": "use core::cmp::Ordering; use core::num::MaybeNan; use core::num::casts::FloatCast;"
        " use crate::{MAX, MIN, Real}; use vectors::Point2;",
        "start": "use core::cmp::Ordering; use crate::{Cdt, CdtError, MAX, MIN, NONE, OUTER, Real, Tri};"
        " use exact_signs::orient2d; use ranges::FloatTests; use vectors::Point2; impl Cdt {}",
        "inside": "use core::cmp::Ordering; use exact_signs::{incircle, orient2d}; use vectors::Point2;"
        " use crate::start::encroaches; use crate::{turn, Cdt, CdtError, Found, Lenient, Tri, NONE, OUTER}; impl Cdt {}",
    },
    structs={("lib", n): "cdt" for n in ("Tri", "Cdt", "Round", "Triangulation")}
    | {("watch", n): "replay" for n in ("Block", "InsertionCache", "Trace")},
    enums={("lib", n): "cdt" for n in ("CdtError", "Lenient", "Found")} | {("constrain", "Walk"): "cdt"},
    impls={("lib", "<CdtError as From<Exhausted>>"): ("cdt", ()), ("watch", "<() as Watch>"): ("replay", ()), ("watch", "<Trace as Watch>"): ("replay", ())},
    traits={("watch", "Watch"): ("replay", ("read", "write"), ())},
    rattle_only={
        # `total_cmp` of `f64`, which `Real` does not have.
        ("order", "TotalOrder"): "trait TotalOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("order", "<f64 as TotalOrder>"): "impl TotalOrder for f64 { fn total_cmp(&self, other: &f64) -> Ordering {"
        " f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
        # The closures of `fan` and `side`: the contract of a closure does not say what its end leaves in a borrow.
        ("constrain", "<Pushes<'a> as Drop<m>>"): "impl<'a, level m> Drop<m> for Pushes<'a> { fn drop(&mut self); }",
        ("constrain", "<Pushes<'a> as FnMut<m, (Round,)>>"): "impl<'a, level m> FnMut<m, (Round,)> for Pushes<'a> {"
        " type Output = (); fn call_mut(&mut self, r: (Round,)) { self.out.push(r.0) } }",
        ("constrain", "<Leaves<'a> as Drop<m>>"): "impl<'a, level m> Drop<m> for Leaves<'a> { fn drop(&mut self); }",
        ("constrain", "<Leaves<'a> as FnMut<m, (Round,)>>"): "impl<'a, level m> FnMut<m, (Round,)> for Leaves<'a> {"
        " type Output = (); fn call_mut(&mut self, r: (Round,)) { let r = r.0;"
        " if self.side.is_none() && r.v[1] == self.y { *self.side = Some((r.t, (r.i + 2) % 3)); } } }",
        ("constrain", "<Comes<'a> as Drop<m>>"): "impl<'a, level m> Drop<m> for Comes<'a> { fn drop(&mut self); }",
        ("constrain", "<Comes<'a> as FnMut<m, (Round,)>>"): "impl<'a, level m> FnMut<m, (Round,)> for Comes<'a> {"
        " type Output = (); fn call_mut(&mut self, r: (Round,)) { let r = r.0;"
        " if self.side.is_none() && r.v[2] == self.x { *self.side = Some((r.t, (r.i + 1) % 3)); } } }",
    },
    closures={
        ("order", "hilbert_order"): ("at = |v: u64| -> (Real, Real)",),
        ("order", "hilbert_keys"): ("cell = |v: Real, lo: Real, hi: Real| -> u32",),
        ("inside", "Cdt::takes"): ("is_inner = |t: u32| -> bool",),
    },
    partial=(
        ("constrain", "Cdt::visit_fan"),
        ("constrain", "Cdt::constrain"),
        ("lib", "Triangulation::new"),
        ("lib", "Triangulation::build"),
        ("lib", "Triangulation::split"),
        ("lib", "triangulate"),
        ("lib", "triangulate_as"),
    ),
    left_out={
        "cdt": (
            "<CdtError as fmt::Display>",
            "<CdtError as std::error::Error>",
            "<Triangulation as fmt::Debug>",
            "fn Triangulation::new_cached",
            "fn Triangulation::refine_kept",
            "fn Triangulation::refine_kept_observing",
            "struct Refine",
        ),
        "replay": ("fn InsertionCache::build",),
    },
    complete=("cdt", "replay"),
    not_proved=(
        "`InsertionCache::build`: it has no copy, because the library of Rattle has no `chunks` and no `div_ceil`",
        "`Triangulation::new_cached`, and `Triangulation::build` with a cache: they have no copy, because they use `InsertionCache::build`",
        "`Triangulation::build`: which sides are locally Delaunay after all insertions and constraints",
        "`insert`, `insert_recording`, `legalize` without `all`: the sides that end at the new point are locally Delaunay",
        "`Cdt::constrain`: that its loop ends, and that each walk along a segment ends; thus also `Triangulation::{new, build, split}`, `triangulate` and `triangulate_as`",
        "`Cdt::visit_fan`, `Cdt::fan`, `Cdt::side`: that all triangles at a point are in one turn; it is a condition, which each step keeps",
        "a triangulation with sides that are locally Delaunay has empty circles",
        "the triangles cover the enclosing triangle and do not overlap",
        "`Empty` (no corner of a triangle lies in another triangle): `Cdt::new` gives it and `constrain` keeps it, but that `insert` keeps it needs the item before; with it, each point that `crossed` finds is strictly between the ends, thus the parts in the loop of `constrain` become shorter",
        "`locate_from`, `locate_recording`: a walk that finds the point; `Lost` is a possible answer",
    ),
)
