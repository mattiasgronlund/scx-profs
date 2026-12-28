# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `nurbs_parts`."""
from units import Unit

OVER = ("add", "at_value", "pieces", "NurbsSurface::parts")
SURFACE = ("copies_met", "home", "home_by", "knot_vector", "param_domain", "period", "period_meets_knots", "turns_to")

UNIT = Unit(
    name="nurbs_parts",
    generic=True,
    rust={
        "eval_over": "crates/scx-nurbs-surface/src/eval_over.rs",
        "surface": "crates/scx-nurbs-surface/src/surface.rs",
        "enclose": "crates/scx-nurbs-surface/src/enclose.rs",
    },
    rattle={"lib": "proofs/nurbs_parts/src/lib.rt"},
    # The text of `add` needs a new rule: `out.iter_mut().find(f)` gives the item, and `out.iter().position(f)` its index. The contract of
    # `find` does not say that the items before it stay the same. `f` only reads, so the two find the same item.
    # `HALF` is a name for the `0.5` of `parts`, `FURTHEST_COPY` has the bits of `(1_u64 << 50) as f64`, and the copy has no `D`.
    functions={
        **{("lib", f): "eval_over" for f in OVER},
        **{("lib", f"NurbsSurface::{f}"): "surface" for f in SURFACE},
        ("lib", "NurbsSurface::read_in_place"): "enclose",
    },
    # The copy has the two knot vectors and the two periods, and no other field: `parts` and the functions that it calls read
    # only these. Its invariant `sound` is what `closed_to` of `closure.rs` gives: `p` is `b - a`, finite and above 0.
    structs={("lib", "NurbsSurface"): "surface"},
    enums={("lib", "ParamAxis"): "surface"},
    consts={("lib", "FURTHEST_COPY"): "surface", ("lib", "MOST_COPIES"): "surface", ("lib", "HALF"): "eval_over"},
    rattle_only={
        ("lib", "Remainder"): "trait Remainder: Copy { fn rem_euclid(self, other: Self) -> Self; }",
        ("lib", "<f64 as Remainder>"): "impl Remainder for f64"
        " { fn rem_euclid(self, other: Self) -> Self"
        " { MaybeNan::new(f64::from_bits(self.to_bits()).rem_euclid(f64::from_bits(other.to_bits()))) } }",
    },
    imports={
        "eval_over": {"Approach": "scx_nurbs", "KnotVector": "scx_nurbs", "Ranged": "scx_num::trig"},
        "surface": {"Approach": "scx_nurbs", "KnotVector": "scx_nurbs", "ParamDomain": "scx_num::domain"},
    },
    known={
        "eval_over": {"NurbsSurface": "crate", "ParamAxis": "crate"},
        "surface": {
            "fmt": "core",
            "Cow": "std::borrow",
            "Arc": "std::sync",
            "OnceLock": "std::sync",
            "Extent2d": "scx_num::extent2d",
            "Ivl": "scx_num::interval",
            "Middles": "crate::enclose",
            "Kept": "crate::hull",
            "PatchTree": "crate::patch_tree",
            **{n: "crate" for n in ("Net", "NetCause", "NurbsSurfaceError", "Result", "WeightCause")},
        },
        "enclose": {
            **{n: "core::hash" for n in ("Hash", "Hasher")},
            "HashMap": "std::collections",
            **{n: "std::sync" for n in ("Mutex", "OnceLock")},
            "less_product": "scx_num::eft",
            "FixedState": "scx_num::hash",
            "Ivl": "scx_num::interval",
            "SurfaceJet": "scx_num::jet",
            **{n: "scx_nurbs" for n in ("Approach", "KnotVector", "MAX_ORDER", "NurbsError")},
            "line_on": "crate::surface",
            **{n: "crate" for n in ("CopySpan", "EnclosureCause", "NurbsSurface", "NurbsSurfaceError", "ParamAxis", "Result")},
        },
    },
    underived={("lib", "ParamAxis"): ("Eq", "Hash")},
    left_out={
        "surface": (
            "<Boundary as fmt::Display>",
            "<NurbsSurface<D> as PartialEq>",
            "<NurbsSurface<D> as fmt::Debug>",
            "<NurbsSurface<D> as fmt::Display>",
            "<ParamAxis as fmt::Display>",
        ),
        "enclose": ("<BoxKey<D> as Hash>", "<Cuts<'_> as Iterator>", "<MiddleKey as Hash>"),
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast; use interval::Ring;'
        " use knots::{Approach, KnotVector}; use ranges::{FloatTests, ParamDomain}; use trig::Ranged; type Real = MaybeNan<f64>; impl NurbsSurface {}"
    },
    # The names have no copy. `parts` has a proof for `Ivl` with the conditions of `specs/Promise.antt` and `specs/Exact.antt`:
    # a piece holds the place of each double of the range, and each exact copy `v - n * p` that is in a part that `wrapped` gives.
    # `None` has a reason in `PartsOf`. `specs/Given.antt` proves that a finite range in order gives `Some`, with these conditions:
    # sizes of at most 2^1000, and, for a range that is not read in place, a low end that is `Near` and the sizes of `Wrappable`.
    # These points of the promise are open:
    # - Places outside `Margin`. This is a range below a period that `wrapped` moves, and one of these two is true. Its places are
    #   on one copy with an error above 3/8 of a period. Or it goes over the end of the domain and is shorter than a period by less
    #   than `amiss`.
    # - Values above 2^1000. There a sum can overflow, and `parts` can then give `None` for a range that has a copy.
    # - The high limit of a piece. It is `max(b, fl(a + p))`, not the high end `b` of the domain: `a + p` can round above `b`.
    # - A range over two cuts, about 2^50 periods out. Only the moved parts hold its places, and `Margin` does not include it. An
    #   example is a = 0.5, b = 6, p = 5.5, from 6192449487634427 to 6192449487634432, with the side `Above`.
    # - Exact copies at the cut, in the margin between two parts, and exact copies for a range of a period or longer.
    not_proved=(
        *(f"NurbsSurface::{n}" for n in ("point_over", "point_less", "over_pieces", "point_piece", "piece_less", "origin")),
        *("about", "moved", "tensor", "join"),
    ),
)
