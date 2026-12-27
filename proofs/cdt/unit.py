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
        ),
    },
    consts={
        ("lib", "NONE"): "cdt",
        ("lib", "OUTER"): "cdt",
        ("order", "SIDE"): "cdt",
        ("watch", "BLOCK"): "replay",
    },
    different={
        ("lib", "Cdt::repoint"): ("cdt", "a `for` loop with `break` stands for `iter_mut().find(..)`"),
        ("lib", "Cdt::insert_recording"): ("cdt", "two tests of coordinates stand for `==` of two `Point2`"),
        ("lib", "Cdt::insert"): ("cdt", "it is the same, and it calls `Cdt::insert_recording`"),
        ("lib", "Cdt::flip"): ("cdt", "it is the same, and it calls `Cdt::repoint`"),
        ("lib", "Cdt::legalize"): ("cdt", "it is the same, and it calls `Cdt::flip`"),
        ("constrain", "Cdt::clear"): ("cdt", "it is the same, and it calls `Cdt::flip`"),
        ("constrain", "Cdt::constrain"): ("cdt", "it is the same, and it calls `Cdt::legalize`"),
        ("lib", "Triangulation::split"): ("cdt", "it is the same, and it calls `Cdt::constrain`"),
        ("lib", "Triangulation::new"): ("cdt", "it is the same, and it calls `Triangulation::build`"),
        ("lib", "Triangulation::new_cached"): ("cdt", "it is the same, and it calls `Triangulation::build`"),
        ("lib", "Triangulation::build"): ("cdt", "the range `0..u32::MAX` stands for `0..`: `check_size` permits less than `u32::MAX` points, and the function with `0..` has no proof that it ends"),
        ("lib", "Triangulation::insert"): ("cdt", "the range `n..u32::MAX` stands for `n..`"),
        ("constrain", "Cdt::fan"): ("cdt", "the value `Pushes` with its own `impl FnMut` stands for the closure"),
        ("constrain", "Cdt::side"): ("cdt", "the values `Leaves` and `Comes` with their own `impl FnMut` stand for the closures"),
        ("inside", "Cdt::parity"): ("cdt", "`matches!(lenient, Lenient::No)` stands for `lenient == Lenient::No`"),
        ("inside", "Cdt::inside"): ("cdt", "`matches!(lenient, Lenient::Yes)` stands for `lenient == Lenient::Yes`"),
        ("inside", "Cdt::sides"): ("cdt", "it calls `Cdt::parity`, and no rule shows that its local `slot` is not the function `slot`"),
        ("inside", "Cdt::takes"): ("cdt", "a pair with an `Option` stands for `Found`, and two tests of coordinates stand for `==` of two `Point2`"),
        ("order", "hilbert_order"): ("cdt", "the result of the closure `at` has a type here"),
        ("order", "hilbert_keys"): ("cdt", "the parameters and the result of the closure `cell` have types here"),
        ("start", "Cdt::new"): ("cdt", "the constants `MAX` and `MIN` of the crate stand for `f64::MAX` and `f64::MIN`"),
        ("lib", "Triangulation::triangles"): ("cdt", "it is the same, and it calls `Cdt::inside`"),
        ("lib", "triangulate_as"): ("cdt", "it is the same, and it calls `Triangulation::new`"),
        ("constrain", "Cdt::unmark"): ("cdt", "it is the same, and it calls `Cdt::side`"),
        ("constrain", "Cdt::crossed"): ("cdt", "it is the same, and it calls `Cdt::fan`"),
        ("watch", "InsertionCache::build"): ("replay", "`writer.vertices.clear()` comes after the `collect` of the anchors: `drain(..)` leaves an empty list, but the contract of `collect` in Rattle does not say it. It calls `Cdt::insert` and `Cdt::insert_recording`"),
        ("refine", "Triangulation::refine_kept_observing"): ("cdt", "the value `Takes` with its own `impl FnMut` stands for the closure of the fan. The range `0..u32::MAX` stands for `0..`: a mesh has `u32::MAX` triangles at most. With exactly that number, `0..` goes out of its range in Rust. `HALF` stands for `0.5`, `sin` for `fmath::sin`, and the parameters of the closure of `filter_map` have types here"),
        ("refine", "Triangulation::refine_kept"): ("cdt", "it is the same, and it calls `Triangulation::refine_kept_observing`"),
        ("lib", "triangulate"): ("cdt", "it is the same, and it calls `triangulate_as`"),
    },
    helpers={
        ("lib", "const MAX"): "the functions of `different` use it for `f64::MAX`",
        ("lib", "const MIN"): "the functions of `different` use it for `f64::MIN`",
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
        ("start", "const ONE"): "a name for `1.0`: only a function of `different` uses it",
        ("start", "const THREE"): "a name for `3.0`: only a function of `different` uses it",
        ("start", "const FOUR"): "a name for `4.0`: only a function of `different` uses it",
    },
    complete=("cdt", "replay"),
    not_proved=(
        "`InsertionCache`: the promise that each block is true (`Sound`) is an invariant of the type, thus no caller must show it. Rust has only the comment for it",
        "`Triangulation::new_cached`: no contract says that its result is the result of `Triangulation::new`."
        " `InsertionCache::build` promises the mesh and the budget of the single insertions for `Ok`, and their first error for `Err`."
        " The other text of `Triangulation::build` is the same for the two functions, but `hilbert_order` and `constrain` do not promise one result",
        "`Cdt::insert`, `InsertionCache::build`: for the error `Lost`, the contracts give no cause. The proofs show that no lookup of `InsertionCache::build` itself fails",
        "`refine_kept`, `refine_kept_observing`: a limit for the rounding error in the test of the angle. `specs/RefineAngles.antt` gives the cause"
        " why each triangle stays, on the formulas of the machine. `specs/RefineExact.antt` and `specs/RefineReal.antt` give the angle for exact numbers",
        "`refine_kept`, `refine_kept_observing`: the triangles that have a cause (`Worked` in `specs/RefineAngles.antt`) are the region of the last mesh."
        " They are the triangles with a new point, and the triangles of the first region that did not change",
        "`refine_kept`, `refine_kept_observing`: a centre that the region refused is refused also in the last mesh. The proof is about the mesh at the test",
        "`refine_kept`, `refine_kept_observing`: a new point on a constrained side is not at the place of an end of that side. The proof says that it is on the line and not past an end",
        "`encroaches`: a limit for the rounding error, and the answer when a product or a sum is out of the range of `f64`",
        "`Triangulation::split` of a side that is locally Delaunay only because of its segments: which sides are locally Delaunay after it."
        " This side can stay, and then it is not locally Delaunay, if the new point is not near it",
        "`locate_from`, `locate_recording`: a walk that finds the point; `Lost` is a possible answer",
    ),
)
