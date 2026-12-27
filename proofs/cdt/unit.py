# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `cdt`."""
from units import Unit

CDT = "crates/scx-algo/src/cdt.rs"

UNIT = Unit(
    name="cdt",
    generic=True,
    rust={"cdt": CDT, "replay": "crates/scx-algo/src/cdt/replay.rs"},
    rattle={"lib": "proofs/cdt/src/lib.rt", "watch": "proofs/cdt/src/replay.rt"}
    | {name: f"proofs/cdt/src/{name}.rt" for name in ("constrain", "order", "start", "inside", "refine")},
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
    | {
        ("constrain", f"Cdt::{name}"): "cdt"
        for name in ("visit_fan", "mark", "ahead", )
    }
    | {("inside", f"Cdt::{name}"): "cdt" for name in ("sees", )}
    | {
        }
    | {("start", name): "cdt" for name in ("Cdt::check_enclosed", "circumcentre", "encroaches")}
    | {("watch", f"<{of} as Watch>::{name}"): "replay" for of in ("()", "Trace") for name in ("read", "write")}
    | {("watch", name): "replay" for name in ("Block::apply", "InsertionCache::len", "InsertionCache::is_empty", "InsertionCache::reused")}
    | {("lib", n): "cdt" for n in ("Cdt::repoint", "Cdt::insert_recording", "Cdt::insert", "Cdt::flip", "Cdt::legalize", "Triangulation::triangles",)}
    | {("constrain", n): "cdt" for n in ("Cdt::clear", "Cdt::constrain", "Cdt::fan", "Cdt::side", "Cdt::unmark", "Cdt::crossed",)}
    | {("inside", n): "cdt" for n in ("Cdt::parity", "Cdt::inside", "Cdt::sides",)}
    | {("start", n): "cdt" for n in ("Cdt::new",)}
    | {("watch", n): "replay" for n in ("InsertionCache::build",)},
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
    fixed={
        ("refine", "sin"): "fn sin(x: Real) -> Real"
        " { MaybeNan::new(f64::from_bits(fmath_trig::sin(f64::from_bits(x.to_bits())).to_bits())) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] mod replay; use replay::Watch; mod constrain; mod order; mod start; mod'
        " inside; mod refine; use order::hilbert_order; use refine::Refine; use core::cmp::Ordering;"
        " use core::num::MaybeNan; use budget::{"
        " Budget, Exhausted }; use errors::ErrorKind; use exact_signs::{ incircle, orient2d }; use"
        " ranges::FloatTests; use vectors::Point2; ghost { from Prim.Native.Nat use ◌ - ◌ }; ghost { from"
        " native.List use get_elem? }; ghost { from native.List use take }; ghost { from native.Bool use eqb"
        " }; ghost { from std.List use map }; type Real = MaybeNan<f64>; impl CdtError {} impl Tri {} impl"
        " Triangulation {} impl Cdt {}",
        "watch": "use crate::{Cdt, CdtError, Tri, slot}; use budget::Budget; use std::sync::Arc; use vectors::Point2;"
        " impl Block {} impl InsertionCache {}",
        "constrain": "use std::collections::VecDeque; use core::cmp::Ordering; use budget::Budget;"
        " use crate::{Cdt, CdtError, Lenient, NONE, Round, Tri, nth, slot, turn}; impl Cdt {}",
        "order": "use core::cmp::Ordering; use core::num::MaybeNan; use core::num::casts::FloatCast;"
        " use crate::{MAX, MIN, Real}; use vectors::Point2;",
        "start": "use core::cmp::Ordering; use crate::{Cdt, CdtError, MAX, MIN, NONE, OUTER, Real, Tri};"
        " use exact_signs::orient2d; use ranges::FloatTests; use vectors::Point2; impl Cdt {}",
        "refine": "use std::collections::VecDeque; use core::cmp::Ordering; use core::num::MaybeNan; use budget::Budget;"
        " use vectors::Point2; use crate::start::circumcentre; use crate::{Cdt, CdtError, Found, Lenient, Round, Triangulation,"
        " check_size}; type Real = MaybeNan<f64>; impl Triangulation {}",
        "inside": "use core::cmp::Ordering; use exact_signs::{incircle, orient2d}; use vectors::Point2;"
        " use crate::start::encroaches; use crate::{turn, Cdt, CdtError, Found, Lenient, Tri, NONE, OUTER}; impl Cdt {}",
    },
    structs={("lib", n): "cdt" for n in ("Tri", "Cdt", "Round", "Triangulation")}
    | {("refine", "Refine"): "cdt"}
    | {("watch", n): "replay" for n in ("Block", "InsertionCache", "Trace")},
    enums={("lib", n): "cdt" for n in ("CdtError", "Lenient", "Found")} | {("constrain", "Walk"): "cdt"},
    impls={("lib", "<CdtError as From<Exhausted>>"): ("cdt", ()), ("watch", "<() as Watch>"): ("replay", ()), ("watch", "<Trace as Watch>"): ("replay", ())},
    traits={("watch", "Watch"): ("replay", ("read", "write"), ())},
    rattle_only={
        # `total_cmp` of `f64`, which `Real` does not have.
        ("order", "TotalOrder"): "trait TotalOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("order", "<f64 as TotalOrder>"): "impl TotalOrder for f64 { fn total_cmp(&self, other: &f64) -> Ordering {"
        " f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    partial=(
        ("constrain", "Cdt::visit_fan"),
        ("constrain", "Cdt::constrain"),
        ("lib", "Triangulation::split"),
        ("refine", "Triangulation::refine_kept_observing"),
    ),
    left_out={
        "cdt": (
            "<CdtError as fmt::Display>",
            "<CdtError as std::error::Error>",
            "<Triangulation as fmt::Debug>",
            "fn Triangulation::new_cached",
        ),
    },
    consts={
        ("lib", "NONE"): "cdt",
        ("lib", "OUTER"): "cdt",
        ("order", "SIDE"): "cdt",
        ("watch", "BLOCK"): "replay",
    },
    different={
        ("lib", "Triangulation::new"): ("cdt", "it gives no cache to `Triangulation::build`, which has no parameter for one here"),
        ("lib", "Triangulation::build"): ("cdt", "it has no parameter `cache`, because `Triangulation::new_cached` has no copy. The range `0..u32::MAX` stands for `0..`: `check_size` permits less than `u32::MAX` points, and the function with `0..` has no proof that it ends"),
        ("lib", "Triangulation::split"): ("cdt", "it is the same, and it calls `Triangulation::insert`"),
        ("lib", "Triangulation::insert"): ("cdt", "the range `n..u32::MAX` stands for `n..`"),
        ("inside", "Cdt::takes"): ("cdt", "a pair with an `Option` stands for `Found`, so a `match` of one value stands for the `match` of a pair, and the parameter of the closure `is_inner` has a type here"),
        ("order", "hilbert_order"): ("cdt", "the range `0..u64::MAX` stands for `0..`, `v % (1 << 32)` stands for `v as u32`, `*a >> 32` stands for `a >> 32` with `a: &u64`, and the result of the closure `at` has a type here"),
        ("order", "hilbert_keys"): ("cdt", "the result of the closure `cell` has a type here, `FloatCast::cast` with a `let` stands for the cast to `u32` before `.min(..)`, and `y.iter_mut()` stands for `&mut y`"),
        ("lib", "triangulate_as"): ("cdt", "it is the same, and it calls `Triangulation::new`"),
        ("refine", "Triangulation::refine_kept_observing"): ("cdt", "the range `0..u32::MAX` stands for `0..`: a mesh has `u32::MAX` triangles at most. With exactly that number, `0..` goes out of its range in Rust"),
        ("refine", "Triangulation::refine_kept"): ("cdt", "it is the same, and it calls `Triangulation::refine_kept_observing`"),
        ("lib", "triangulate"): ("cdt", "it is the same, and it calls `triangulate_as`"),
    },
    helpers={
        ("constrain", "impl for <Pushes<'a> as Drop>"): "`Cdt::fan` uses it in place of a closure",
        ("constrain", "impl for <Pushes<'a> as FnMut<(Round,)>>"): "`Cdt::fan` uses it in place of a closure",
        ("constrain", "impl for <Leaves<'a> as Drop>"): "`Cdt::side` uses it in place of a closure",
        ("constrain", "impl for <Leaves<'a> as FnMut<(Round,)>>"): "`Cdt::side` uses it in place of a closure",
        ("constrain", "impl for <Comes<'a> as Drop>"): "`Cdt::side` uses it in place of a closure",
        ("constrain", "impl for <Comes<'a> as FnMut<(Round,)>>"): "`Cdt::side` uses it in place of a closure",
        ("constrain", "struct Pushes"): "`Cdt::fan` uses it in place of a closure",
        ("constrain", "struct Leaves"): "`Cdt::side` uses it in place of a closure",
        ("constrain", "struct Comes"): "`Cdt::side` uses it in place of a closure",
        ("refine", "impl for <Takes<'a> as Drop>"): "`Triangulation::refine_kept_observing` uses it in place of a closure",
        ("refine", "impl for <Takes<'a> as FnMut<(Round,)>>"): "`Triangulation::refine_kept_observing` uses it in place of a closure",
        ("refine", "struct Takes"): "`Triangulation::refine_kept_observing` uses it in place of a closure",
        ("refine", "const HALF"): "a name for `0.5`: only a function of `different` uses it",
        ("order", "const ZERO"): "a name for `0.0`: only a function of `different` uses it",
    },
    signatures=(
        ("lib", "Triangulation::build"),
    ),
    complete=("cdt", "replay"),
    not_proved=(
        "`InsertionCache::build`: the new cache is true again (`Sound`). The caller must know that the old cache is true. An empty cache is true",
        "`Triangulation::new_cached`, and `Triangulation::build` with a cache: they have no copy",
        "`refine_kept`, `refine_kept_observing`: which triangles can have a smaller angle than the rule asks for after `Ok`."
        " The causes in the code are the limit `most`, an area below `least_area`, no circumcentre, and a circumcentre that a constrained side refuses",
        "`refine_kept`, `refine_kept_observing`: a new point on a constrained side is between the ends of that side. The proof says only that it is on the line",
        "`encroaches`: a limit for the rounding error, and the answer when a product or a sum is out of the range of `f64`",
        "`Triangulation::split` of a side that is locally Delaunay only because of its segments: which sides are locally Delaunay after it."
        " This side can stay, and then it is not locally Delaunay, if the new point is not near it",
        "`locate_from`, `locate_recording`: a walk that finds the point; `Lost` is a possible answer",
    ),
)
