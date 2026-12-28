# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `nurbs_parts`."""
from units import Unit

OVER = (
    "add", "at_value", "pieces", "NurbsSurface::origin", "NurbsSurface::over_pieces", "NurbsSurface::parts", "NurbsSurface::piece_less",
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
    # `add` has the rule 214 of `compare.py`: `out.iter_mut().find(f)` gives the item, and `out.iter().position(f)` its index. The contract
    # of `find` in Rattle does not say that the items before it stay the same.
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
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast; use basis_over::{about, basis_at, join, moved, tensor}; use extents::Extent2d; use interval::Ring;'
        " use knots::{Approach, KnotVector}; use nurbs_net::Net; use ranges::{FloatTests, ParamDomain}; use trig::Ranged; type Real = MaybeNan<f64>; impl<const D: usize> NurbsSurface<D> {}"
    },
    # Each function of `eval_over.rs` that a point needs has a copy. `parts` has a proof for `Ivl` with the conditions of `specs/Promise.antt` and `specs/Every.antt`.
    # - A piece holds the place (`home`) of each double of the range (`range_held`). For a range below a period that `wrapped` moves,
    #   this needs `Fair`: `Margin`, or a period of at most 2^1022 with a low end of the domain of at most 2^1022 in size (`Sized`). All
    #   doubles of the law are at most 2^1022 in size (`Usual`). The second condition is only about the domain. Thus it includes a range
    #   over two cuts, one that is almost a period long (`specs/WitnessFar.antt`), a domain that starts more than 2^48 periods from 0
    #   (`specs/Far.antt`, `specs/WitnessDistant.antt`), and the smallest periods, down to one step of 2^-1074 (`specs/TinyWitness.antt`).
    # - A piece holds each exact copy `v - m * p`, for each whole `m`, that is in the domain and not within `cut` of an end of it. For
    #   a range of a period or longer, the pieces hold each number of the domain (`every_sized`). `cut` is a rounding of the ends.
    #   The sizes are those of `Sizable`: a period of at most 2^946 on a domain that starts at most 2^996 from 0, with no limit for the
    #   range; or at most 2^1022 for the period, the low end of the domain and the ends of the range.
    #   For a domain of at most 2^48 steps of 2^-1074, no copy strictly between the ends is lost (`every_inside` in `specs/TinyEvery.antt`).
    # - The high limit of a piece is `max(b, fl(a + p))` (`range_sits`), and `a + p` can round above `b` (`past_end`).
    # `None` has a reason in `PartsOf`. `specs/Given.antt` proves that a finite range in order gives `Some`, with these conditions:
    # sizes of at most 2^1022, and, for a range that is not read in place, a low end that is `Near`, the sizes of `Wrappable`, and a
    # length of at most 13/8 of 2^1022.
    # The doc comment of `parts` says more than this, and these two parts of it are false:
    # - "the exact copy of each that lies in the domain". At the cut `side` picks one end, and the copy at the other end can be lost.
    #   The domain from 0 to 1, the range from 1 to 1.5 and the side `Above` lose the copy 1 of 1 (`copy_lost`).
    # - `None` only "for a range too many periods out". The difference of an end and `a` can overflow: the domain from -8e307 to
    #   8e307 and the range from 1e308 to 1.5e308 give `None`, one period out. This is a test of the Rust code, not a proof here.
    # Near the largest double, `parts` can lose a point. `k * p` can be above the largest double when the range less `k * p` is not. Then the
    # ends of a part of `wrapped` are NaN (`law_is_false` in `ranges/specs/HugeExamples.antt`), and `parts` does not read that part. This is a test of
    # the Rust code: the domain from 2.3004882653444485e307 to 2.30569921477124e307, the range from -1.5672076307658717e308 to
    # -1.5666865358231927e308 and the side `Above` give no piece for the place 2.3024423713794946e307 of -1.567012220162367e308.
    # This point of the promise is open:
    # - Places and copies for sizes from 2^1022 to 2^1023. Tests found no lost point there.
)
