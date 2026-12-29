# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `nurbs_parts`."""
from units import Unit

OVER = (
    "add", "at_value", "merge", "next", "pieces", "NurbsSurface::origin", "NurbsSurface::over_pieces", "NurbsSurface::parts", "NurbsSurface::piece_less",
    "NurbsSurface::point_less", "NurbsSurface::point_over", "NurbsSurface::point_piece",
)
SURFACE = ("copies_met", "degree", "domain", "home", "home_by", "knot_vector", "param_domain", "period", "period_meets_knots", "points", "turns_to", "weighted_points", "weights")

UNIT = Unit(
    name="nurbs_parts",
    generic=True,
    rust={
        "eval_over": "crates/scx-nurbs-surface/src/eval_over.rs",
        "surface": "crates/scx-nurbs-surface/src/surface.rs",
        "enclose": "crates/scx-nurbs-surface/src/enclose.rs",
    },
    rattle={"lib": "proofs/nurbs_parts/src/lib.rt"},
    functions={
        **{("lib", f): "eval_over" for f in OVER},
        **{("lib", f"NurbsSurface::{f}"): "surface" for f in SURFACE},
        ("lib", "NurbsSurface::read_in_place"): "enclose",
    },
    # The copy has the knot vectors, the net, the weights and the periods, and no other field (the rule 215): the functions here read only these.
    # Its invariant `sound` is what `closed_to` of `closure.rs` gives: `p` is `b - a`, finite and above 0.
    # Its invariant `checked` is what the constructors `new` and `from_homogeneous` check, line for line:
    # - The shapes of the nets: `check_net` and `same_shape` of `check_weights`.
    # - Finite points: `check_finite` in `check_net` of `new`, and `check_finite(&points, NotFinite)` of `from_homogeneous`.
    # - Finite products: `check_finite(&weighted, WeightedNotFinite)` of `new`, and `check_net` of `from_homogeneous`.
    # - Weights that are finite and above 0: `check_weights` in the two.
    # `from_valid_parts` and `set_point` are only for the crate, and they check nothing: their callers must give the same.
    structs={("lib", "NurbsSurface"): "surface", ("lib", "Rational"): "surface"},
    lifted={
        ("eval_over", "merge", "next"): "fn next<T: Ranged, C: FnMut(), F: Fn(usize) -> bool>(had: &mut Peekable<IntoIter<(usize, T)>>, compared: &mut C, on: F)"
        " -> Option<(usize, T)>",
    },
    enums={("lib", "ParamAxis"): "surface"},
    consts={("lib", "MOST_COPIES"): "surface", ("lib", "FULL"): "eval_over", ("lib", "SMALL"): "eval_over"},
    rattle_only={
        ("lib", "Remainder"): "trait Remainder: Copy { fn rem_euclid(self, other: Self) -> Self; }",
        ("lib", "<f64 as Remainder>"): "impl Remainder for f64"
        " { fn rem_euclid(self, other: Self) -> Self"
        " { MaybeNan::new(f64::from_bits(self.to_bits()).rem_euclid(f64::from_bits(other.to_bits()))) } }",
        ("lib", "ValuesOver"): "trait ValuesOver<T: Ranged, const N: usize> { fn values_over(&self, span: usize, u: T) -> Option<[T; N]>; }",
        ("lib", "<KnotVector as ValuesOver<T, N>>"): "impl<T: Ranged, const N: usize> ValuesOver<T, N> for KnotVector"
        " { fn values_over(&self, span: usize, u: T) -> Option<[T; N]> { basis_at(self, span, u) } }",
    },
    imports={
        "eval_over": {"Approach": "scx_nurbs", "KnotVector": "scx_nurbs", "Ranged": "scx_num::trig"},
        "surface": {"Net": "crate", "Approach": "scx_nurbs", "Extent2d": "scx_num::extent2d", "KnotVector": "scx_nurbs", "ParamDomain": "scx_num::domain"},
    },
    known={
        "eval_over": {"NurbsSurface": "crate", "ParamAxis": "crate"},
        "surface": {
            "fmt": "core",
            "Cow": "std::borrow",
            "Arc": "std::sync",
            "OnceLock": "std::sync",
            "Ivl": "scx_num::interval",
            "Middles": "crate::enclose",
            "Kept": "crate::hull",
            "PatchTree": "crate::patch_tree",
            **{n: "crate" for n in ("NetCause", "NurbsSurfaceError", "Result", "WeightCause")},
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
    underived={("lib", "ParamAxis"): ("Eq", "Hash"), ("lib", "Rational"): ("PartialEq",)},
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
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast; use std::iter::Peekable; use std::marker::Unconditional; use std::vec::IntoIter; use basis_over::{about, basis_at, join, moved, tensor}; use extents::Extent2d; use interval::Ring;'
        " use knots::{Approach, KnotVector}; use nurbs_net::Net; use ranges::{FloatTests, ParamDomain}; use trig::Ranged; type Real = MaybeNan<f64>; impl<const D: usize> NurbsSurface<D> {}"
    },
    # Each function of `eval_over.rs` that a point needs has a copy. `parts` has a proof for `Ivl` in `specs/Promise.antt` and `specs/Every.antt`.
    # `parts_hold` in `specs/Final.antt` is the final form of the two laws. Its premises are those that the constructors give (finite ends of the domain, and the
    # period is the rounded difference of the ends, above 0), and a finite range whose low end is below its high end. No size has a limit.
    # - A piece holds the place (`home`) of each double `v` of the range whose place is not a NaN (`range_held_any`). With a period, the place is a NaN
    #   exactly for a `v` whose rounded distance to the low end of the domain overflows. The law includes a range over two cuts, one that is almost a period
    #   long (`specs/WitnessFar.antt`), a domain that starts more than 2^48 periods from 0 (`specs/Far.antt`, `specs/WitnessDistant.antt`), the smallest
    #   periods, down to one step of 2^-1074 (`specs/TinyWitness.antt`), a range above 2^1022 (`specs/TopWitness.antt`), and a domain and a period above
    #   2^1022 (`specs/EdgeWitness.antt`).
    # - A piece holds each exact copy `v - m * p`, for each whole `m`, that is in the domain and not within `cut` of an end of it (`every_any`). For
    #   a range of a period or longer, the pieces hold each number of the domain (`every_any`). `cut` is a rounding of the ends.
    #   For a domain of at most 2^48 steps of 2^-1074, no copy strictly between the ends is lost (`inside_any` in `specs/TinyEvery.antt`).
    # - No two pieces on one span touch (`parts_apart` in `specs/Hulls.antt`, and `jet_parts_apart` and `dual_parts_apart` in `nurbs_parts_jets`). `add` and `merge`
    #   give this for two lists with ranges in order (`StaysApart`). It is false for a range whose low end is above its high end (`order_needed`).
    # - The high limit of a piece is `max(b, fl(a + p))` (`range_sits`), and `a + p` can round above `b` (`past_end`).
    # These ranges give `None`, if they are not read in place: the low end plus the period is infinite (`sum_none`); the rounded distance of the low end to the low
    # end of the domain overflows (`far_none`); the range is shorter than a period and the rounded distance of the high end overflows (`far_high_none`).
    # `None` has a reason in `PartsOf`: the low end is not `Near`; or the range is shorter than a period and an end of a part of `wrapped` is a NaN (`Lost`);
    # or a part that the code moves has no place in the pieces. `specs/Given.antt` proves that a finite range in order gives `Some`, with these
    # conditions: sizes of at most 2^1022, and, for a range that is not read in place, a low end that is `Near`, and a length of at most 13/8 of 2^1022.
    # The doc comment of `parts` agrees with this. Two examples for its text:
    # - "where `side` picks the end": at the cut, the copy at the other end can be lost. The domain from 0 to 1, the range from 1 to 1.5 and the side `Above`
    #   lose the copy 1 of 1 (`copy_lost`).
    # - "so far from the domain that a difference overflows": the domain from -8e307 to 8e307 and the range from 1e308 to 1.5e308 give `None`, one period out.
    #   This is a test of the Rust code, not a proof here.
    # Near the largest double, `k * p` can be above the largest double when the range less `k * p` is not. Then the ends of a part of `wrapped` are NaN
    # (`law_is_false` in `ranges/specs/HugeExamples.antt`), and `parts` gives `None`. `no_list` in `specs/LostWitness.antt` proves that no list meets the contract
    # for such a range. `gap_no_list` is the range that lost a place before the code had the test for a NaN.
    # These points stay:
    # - An exact copy within `cut` of an end of the domain can be lost (`copy_lost` in `specs/WitnessCut.antt`).
    # - The proof that `parts` gives a list (`specs/Given.antt`) has the limits on the sizes above. Above them, `None` is possible, and the whole line is the answer.
    not_proved=("the number of the calls of `compared` in `merge`, thus the number of the comparisons of spans: the contract of `merge` says nothing about it",),
)
