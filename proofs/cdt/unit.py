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
            "Cdt::look",
            "Cdt::locate_recording",
            "Cdt::locate_from",
            "Cdt::insert_recording",
            "Cdt::insert",
        )
    }
    | {("lib", "<CdtError as From<Exhausted>>::from"): "cdt"}
    | {
        ("constrain", f"Cdt::{name}"): "cdt"
        for name in ("visit_fan", "mark", "ahead")
    }
    | {("inside", "Cdt::sees"): "cdt"}
    | {("start", name): "cdt" for name in ("circumcentre", "encroaches")}
    | {("watch", f"<{of} as Watch>::{name}"): "replay" for of in ("()", "Trace") for name in ("read", "write")}
    | {("watch", name): "replay" for name in ("Block::apply", "InsertionCache::len", "InsertionCache::is_empty", "InsertionCache::reused")}
    | {("lib", n): "cdt" for n in ("Cdt::repoint", "Cdt::flip", "Cdt::legalize", "Triangulation::triangles",)}
    | {("constrain", n): "cdt" for n in ("Cdt::clear", "Cdt::constrain", "Cdt::fan", "Cdt::side", "Cdt::unmark", "Cdt::crossed",)}
    | {("inside", n): "cdt" for n in ("Cdt::parity", "Cdt::inside", "Cdt::sides",)}
    | {("start", n): "cdt" for n in ("Cdt::new",)},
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
        "lib": '#![targets("x86_64-linux")] mod replay; use replay::Watch; use replay::InsertionCache; mod constrain; mod order;'
        " mod start; mod inside; mod refine; use order::hilbert_order; use refine::Refine; use core::cmp::Ordering;"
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
        "start": "use core::num::MaybeNan; use crate::{Cdt, CdtError, MAX, MIN, NONE, OUTER, Real, Tri};"
        " use ranges::FloatTests; use vectors::Point2; impl Cdt {}",
        "refine": "use std::collections::VecDeque; use core::cmp::Ordering; use core::num::MaybeNan; use budget::Budget;"
        " use vectors::Point2; use crate::start::circumcentre; use crate::{Cdt, CdtError, Found, Lenient, NONE, Round,"
        " Triangulation, check_size}; type Real = MaybeNan<f64>; impl Triangulation {}",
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
        # `next_up` of `f64`, which `Real` does not have.
        ("start", "Steps"): "trait Steps: Copy { fn next_up(self) -> Self; }",
        ("start", "<f64 as Steps>"): "impl Steps for f64 { fn next_up(self) -> Self {"
        " MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) } }",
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
        ),
    },
    consts={
        ("lib", "NONE"): "cdt",
        ("lib", "OUTER"): "cdt",
        ("order", "SIDE"): "cdt",
        ("watch", "BLOCK"): "replay",
    },
    different={
        ("lib", "Triangulation::new"): ("cdt", "it is the same, and it calls `Triangulation::build`"),
        ("lib", "Triangulation::new_cached"): ("cdt", "it is the same, and it calls `Triangulation::build`"),
        ("lib", "Triangulation::build"): ("cdt", "the ranges `0..NONE` stand for `0..`, and it calls `hilbert_order`"),
        ("lib", "Triangulation::split"): ("cdt", "it is the same, and it calls `Triangulation::insert`"),
        ("lib", "Triangulation::insert"): ("cdt", "the range `n..NONE` stands for `n..`, and it calls `hilbert_order`"),
        ("inside", "Cdt::takes"): ("cdt", "a pair with an `Option` stands for `Found`, so a `match` of one value stands for the `match` of a pair, and the parameter of the closure `is_inner` has a type here"),
        ("order", "hilbert_order"): ("cdt", "the range `0..u64::MAX` stands for `0..`, `v % (1 << 32)` stands for `v as u32`, `*a >> 32` stands for `a >> 32` with `a: &u64`, and the result of the closure `at` has a type here"),
        ("order", "hilbert_keys"): ("cdt", "the result of the closure `cell` has a type here, `FloatCast::cast` with a `let` stands for the cast to `u32` before `.min(..)`, and `y.iter_mut()` stands for `&mut y`"),
        ("lib", "triangulate_as"): ("cdt", "it is the same, and it calls `Triangulation::new`"),
        ("watch", "InsertionCache::build"): ("replay", "`writer.vertices.clear()` comes after the `collect` of the anchors: `drain(..)` leaves an empty list, but the contract of `collect` in Rattle does not say it"),
        ("refine", "Triangulation::refine_kept_observing"): ("cdt", "the range `0..NONE` stands for `0..`, the struct `Takes` stands for the closure of `visit_fan`, `HALF` stands for `0.5`, and it calls `Cdt::takes`"),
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
    complete=("cdt", "replay"),
    not_proved=(
        "`InsertionCache`: the promise that each block is true (`Sound`) is an invariant of the type, thus no caller must show it. Rust has only the comment for it",
        "`Triangulation::new_cached`: no contract says that its result is the result of `Triangulation::new`."
        " `InsertionCache::build` promises the mesh and the budget of the single insertions for `Ok`, and their first error for `Err`."
        " The other text of `Triangulation::build` is the same for the two functions, but `hilbert_order` and `constrain` do not promise one result",
        "`Triangulation::insert`, `refine_kept`, `refine_kept_observing`: for a mesh with too few free names for the new triangles, no promise says when they give"
        " the error `Lost`. `check_size` counts only the points. If there are names, and the triangles cover each place one time, `Lost` is impossible"
        " (`Declines` in `specs/Meshes.antt`, `Halts` in `specs/Refine.antt`). `Triangulation::new` gives such a mesh, and the other functions keep it",
        "`refine_kept`, `refine_kept_observing`: the angles of a triangle with a side below 2^-300 or above 2^300, and of each triangle when the sine of the rule"
        " is below 2^-100. For the other triangles, `AngledSines` in `specs/LastAngles.antt` gives the exact angle with a limit for the rounding error."
        " It says nothing when this limit is above 1: for a triangle that is almost flat, or with coordinates above 2^45 times its longest side",
        "`refine_kept`, `refine_kept_observing`: a centre that the region refused is refused also in the last mesh, if `encroaches` has no rounding error."
        " With the rounding this is false: a second call with the same rule can add this centre. The proof is about the mesh at the test",
        "`encroaches`: the answer when a coordinate is above 2^400, or when each difference of the coordinates is below 2^-400. For the other points,"
        " `EncroachLimit` in `specs/LastEncroach.antt` gives a limit for the rounding error",
        "`Lenient::Yes`: which segments stay. `Drawn` in `specs/Walks.antt` permits that each segment is absent."
        " The Rust text says that only a segment, or a part of it, that crosses a segment already kept is absent",
        "`CdtError::Crossing`: that two segments cross. The contracts say only that the triangulation is not lenient",
        "The budget: how many units a call uses, and that `Exhausted` comes only after all units are used."
        " The contracts say that the units left do not become more, and that the error has the limit of the budget",
        "`triangulate`: that the order of the points and of the segments does not change the triangles",
        "`Triangulation::insert`: that the box of the points, with three times its span on each side, is in the enclosing triangle."
        " This is false when the span is one unit in the last place: for the points (1, 1) and (1 + 2^-52, 1 + 2^-52),"
        " the point (1 + 2^-50, 1 + 2^-50) gives `Outside`",
        "`Triangulation::new_cached`: what the cache holds after the call, and the number that `reused` gives",
        "`Triangulation::split` of a side that is locally Delaunay only because of its segments: which sides are locally Delaunay after it."
        " This side can stay, and then it is not locally Delaunay, if the new point is not near it",
    ),
)
