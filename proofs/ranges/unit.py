# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `ranges`."""
from units import Unit

EXTENT = (
    "new point spanning from_ordered with_min with_max negated translated min max mid length max_dimension clamp_value"
    " evaluate union moved_out expanded shrunk scaled are_disjoint contains_value classify_point periodic_wrap"
    " hull t_left_eval snap_value distance_from intersect expanded_relative inversion are_equal are_equal_bounds"
    " is_contained_by is_value_on_boundary is_degenerate are_same are_disjoint_periodic intersect_periodic"
    " clamp_periodic_value contains_periodic_value turning copy_held is_closed is_value_on_periodic_boundary"
).split()

UNIT = Unit(
    name="ranges",
    generic=True,
    rust={
        "extent1d": "crates/scx-num/src/extent1d.rs",
        "domain": "crates/scx-num/src/domain.rs",
        "tol": "crates/scx-num/src/tol.rs",
        "math": "crates/scx-num/src/math.rs",
        "consts": "crates/scx-num/src/consts.rs",
        "eft": "crates/scx-num/src/eft.rs",
    },
    rattle={"lib": "proofs/ranges/src/lib.rt"},
    functions={
        ("lib", "<Hull1d as FromIterator<f64>>::from_iter"): "extent1d",
        **{("lib", f"Extent1d::{n}"): "extent1d" for n in EXTENT},
        **{("lib", f"Hull1d::{n}"): "extent1d" for n in ("add", "add_extent", "union", "finish")},
        ("lib", "<Hull1d as Default>::default"): "extent1d",
        ("lib", "Inversion::is_success"): "extent1d",
        ("lib", "wrap"): "extent1d",
        ("lib", "fma"): "eft",
        ("lib", "turned_in"): "extent1d",
        ("lib", "residue"): "extent1d",
        **{("lib", f"ExtentNd::{n}"): "extent1d" for n in ("new", "dimension", "get", "get_mut", "clamp_vector")},
        ("lib", "ordered"): "extent1d",
        ("lib", "Reach::new"): "domain",
        ("lib", "Reach::get"): "domain",
        ("lib", "Clamp::half_width"): "domain",
        ("lib", "sqrt_down"): "domain",
        **{("lib", f"ParamDomain::{n}"): "domain" for n in ("periodic", "at_least", "at_most", "holds", "period", "working", "negated", "up_to_cut", "turns", "turned_back", "wrapped", "turned_to")},
        ("lib", "cut_rounding"): "domain",
        **{("lib", n): "domain" for n in ("UvDomain::new", "UvDomain::held")},
        **{
            ("lib", n): "tol"
            for n in ("in_tol", "is_zero", "is_zero_squared", "is_zero_to_tol", "are_same", "are_same_to_tol", "scaled_zero", "is_zero_speed", "SmallTopoType::code", "SmallTopoType::from_code", "SmallTopoType::is_small")
        },
        ("lib", "<f64 as ScaledZero>::scaled_zero"): "tol",
        **{("lib", f"<{t} as ScaledZero>::scaled_zero"): "tol" for t in ("Extent1d", "Vec2", "Vec3")},
    },
    imports={
        "extent1d": {
            **{n: "crate::math" for n in ("EFF_ZERO", "EFF_ZERO_DEG")},
            **{n: "crate::error" for n in ("Invalid", "NumError", "Result")},
            **{n: "crate::tol" for n in ("are_same", "are_same_to_tol")},
            "fma": "crate::eft",
            "two_prod": "crate::eft",
            "two_sum": "crate::eft",
        },
        "domain": {"Extent1d": "crate::extent1d", "Ivl": "crate::interval", "Point2": "crate::vector2d", "EPS_REL": "crate::consts"},
        "tol": {"EFF_ZERO": "crate::math", "EFF_ZERO_SQ": "crate::math", "Extent1d": "crate::extent1d", "Vec2": "crate::vector2d", "Vec3": "crate::math"},
    },
    known={
        "domain": {
            "Extent2d": "crate::extent2d",
            "Extent3d": "crate::extent3d",
            "Point3": "crate::math",
        },
        "tol": {
            **{n: "crate::math" for n in ("EFF_ZERO_PARAM", "EFF_ZERO_RAD", "EFF_ZERO_SQRT")},
            **{n: "crate::units" for n in ("Accuracy", "Length", "ParamTol", "Resolution", "coincident")},
            "Extent3d": "crate::extent3d",
            "gamma": "crate::certified",
        },
    },
    fixed={
        # Rust has `out: fn(f64) -> f64`, and a call of such a value promises nothing here.
        # Rattle has `F: Fn(Real) -> Real + Drop + Unconditional`; the check writes it as an `impl`. The body is the same.
        ("lib", "shift"): "fn shift(x: Real, k: Real, period: Real, out: impl Fn(Real) -> Real) -> Real"
        " { let (kp, e1) = two_prod(k, period); let (s, e2) = two_sum(x, -kp);"
        " if e1 == 0.0 && e2 == 0.0 { s } else { out(out(s + (e2 - e1))) } }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan;'
        " use errors::{Invalid, NumError, NumFailure, Result};"
        " use fmath_dd::two_sum; use fmath_split::two_prod; use interval::Ivl; use vectors::{Point2, Vec2, Vec3};"
        " ghost { from RattleIeee.Float use Float }; ghost { from native.List use get_elem? }; type Real = MaybeNan<f64>; impl Inversion {} impl Hull1d {} impl Extent1d {} impl ExtentNd {} impl Reach {} impl Clamp {} impl ParamDomain {} impl UvDomain {} impl SmallTopoType {}",
    },
    structs={
        **{("lib", n): "extent1d" for n in ("Inversion", "PeriodicContainment")},
        ("lib", "Extent1d"): "extent1d", ("lib", "Hull1d"): "extent1d", ("lib", "ExtentNd"): "extent1d", ("lib", "Reach"): "domain", ("lib", "UvDomain"): "domain"},
    enums={("lib", "ExtentPointType"): "extent1d", ("lib", "AtSeam"): "extent1d", ("lib", "Clamp"): "domain", ("lib", "ParamDomain"): "domain", ("lib", "SmallTopoType"): "tol"},
    consts={
        ("lib", "Hull1d::EMPTY"): "extent1d",
        ("lib", "Clamp::SAMPLE_HALF_WIDTH"): "domain",
        ("lib", "EPS_REL"): "consts",
        **{("lib", n): "math" for n in ("EFF_ZERO_SQRT", "EFF_ZERO_DEG", "BIG_DOUBLE")},
        **{("lib", n): "tol" for n in ("MODEL_SIZE_ESTIMATE", "LARGE_SMALL_SIZE_RATIO")},
    },
    traits={("lib", "ScaledZero"): ("tol", ("scaled_zero",), ())},
    impls={("lib", "<Hull1d as FromIterator<f64>>"): ("extent1d", ()), ("lib", "<Hull1d as Default>"): ("extent1d", ()), ("lib", "<f64 as ScaledZero>"): ("tol", ()), **{("lib", f"<{t} as ScaledZero>"): ("tol", ()) for t in ("Extent1d", "Vec2", "Vec3")}},
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; fn is_infinite(self) -> bool; fn clamp(self, min: Self, max: Self) -> Self; }",
        ("lib", "Steps"): "trait Steps: Copy { fn next_up(self) -> Self; fn next_down(self) -> Self; }",
        ("lib", "<f64 as Steps>"): "impl Steps for f64"
        " { fn next_up(self) -> Self { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) }"
        " fn next_down(self) -> Self { MaybeNan::new(f64::from_bits(self.to_bits()).next_down()) } }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
        " fn is_infinite(self) -> bool { self.abs() == f64::INFINITY }"
        " fn clamp(self, min: Self, max: Self) -> Self"
        " { if self < min { min } else if self > max { max } else { self } } }",
    },
    helpers={
        ("lib", "fn <Hull1d as FromIterator<f64>>::start_collecting"): "`collect` of Rattle starts with it",
        ("lib", "fn <Hull1d as FromIterator<f64>>::collect_one"): "`collect` of Rattle calls it for each item",
    },
    partial=(("lib", "<Hull1d as FromIterator<f64>>::from_iter"), ("lib", "shift"), ("lib", "ParamDomain::wrapped"), ("lib", "UvDomain::held"), ("lib", "scaled_zero"), ("lib", "Extent1d::hull")),
    closures={("lib", "ParamDomain::working"): ("sat = |x: Real| -> Real",), ("lib", "ParamDomain::turned_to"): ("shift(|x: Real| -> Real",), ("lib", "ParamDomain::up_to_cut"): ("at = |cut: Real, past: Real, x: Real| -> Real",),
        ("lib", "UvDomain::held"): ("hold = |d: &ParamDomain, x: Real| -> Real",), ("lib", "Extent1d::intersect_periodic"): ("piece = |a: Real, b: Real| -> Result<Self>",),
        ("lib", "Extent1d::copy_held"): ("past = |k: Real| -> (Real, Real)", "held = |k: Real| -> bool")},
    not_proved=(
        "`ParamDomain::turned_back`: that each end is exact where the difference is a double is false: `moved_example` in `specs/Carried.antt`. `turned_back_holds` proves that the result holds each value moved by whole periods, on exact numbers",
        "`ParamDomain::wrapped`: `wrapped_holds` in `specs/Wraps.antt` proves that the parts are finite, are in the period and hold each parameter, for all finite `lo` and `hi` with `lo <= hi`, with an explicit margin at the high end. Its conditions are on the period only: a base of at most 2^996 and a period of at most 2^946 in size. `wrapped_top` in `specs/HugeWraps.antt` proves the same for a base, a period and ends of the range of at most 2^1022 in size. `wrapped_known` has no limit for the ends of the range, nor for a base and a period whose sum is a finite double, but its premise is that no end of a part is a NaN: near the largest double the method can give parts with a NaN (`law_is_false` in `specs/HugeExamples.antt`). For parts with a NaN, the contract gives the parts that the method finds, and that a part is in the period if its ends are numbers",
        "`ParamDomain::turns`: that the value comes to the period is false for a large value: `turns_far` in `specs/Wraps.antt` has 13 periods. `turns_found` in `specs/Counts.antt` proves it for at most 2^51 periods, up to the rounding of the end. Nothing is proved between",
        "`ParamDomain::negated`: that the end of the new period is finite is false for the lowest double as base: `negated_counterexample` in `specs/Turnings.antt`, which also has the exact condition. That the negation is exact is false: the end of the old period is a rounded sum",
        "`Extent1d::intersect_periodic`: that the parts are all of the common values is false, also for small numbers: `first_period_only` in `specs/Within.antt` has an interval that is longer than the period, and the answer is the part in the first period from its start. The contract gives the parts that the method finds. If the exact length of the second interval is the period or more, `covers_all` in `specs/Covered.antt` proves that the parts hold each value of the first interval, for a period above 1e-12 that `turning` gives by its size, or for a second interval that `is_closed` does not accept. `small_period` and `lost_period` show that a condition on the period is necessary. The ends are at most 2^1000 in size, or the rounded length is above the period. No example shows that this limit is necessary. `short_covers` in `specs/Stored.antt` gives the exact condition for a shorter interval that the code calls whole. `sign_free` in `specs/Signs.antt` proves that the sign of the period has no effect where `turning` gives the size. `within_for` in `specs/Within.antt` proves that each part is in the first interval up to 1e-12 and three roundings, or that the answer is the second interval, for a closed first interval and `AtSeam::Join`. Its conditions are a period of at least 2e-12, sizes of at most 2^50 periods and of at most 2^1000: without the limit on the number of periods it is false (`count_necessary`). No law says that the parts are whole periods from the second interval, nor that a shorter second interval gives all of the common values in the first period",
        "`Extent1d::periodic_wrap`, `wrap`: `wrapped_everywhere` in `specs/Everywhere.antt` gives the five answers for each finite value and each finite period above 0, with no limit on a size or on the number of periods: the value for an interval of at most 1e-12, the value (or the end nearer than 1e-12) that is in the interval, the same for a value that one length does not change, an infinity or a NaN after the check of the place, and else a value in the interval up to 1e-12 that is `v` plus or minus whole periods, up to 3e-12 and roundings at the size of the answer, of the lower end and of the period. For a value that `residue` places, the error also has the difference between the length and the period, and the period and the lower end are at most 2^1000. `wrapped_anywhere` in `specs/Landings.antt` proves that the infinity and the NaN do not occur for a period that is the length, above 1e-12, and ends of at most 2^50 periods and 2^940. Without a limit they do: `far_periods_example` and `overflow_example` in `specs/Extremes.antt`. The skipped step changes no result if `turn` is the length: `wrapped_all` in `specs/Skipped.antt`, for all inputs. For another `turn`, `wrapped_same` proves it with the limits `Limits`",
        "`Extent1d::contains_periodic_value`: the contract gives the formula of the code and that the reported value is between the rounded `min - tol` and `max + tol`. All the laws are for ends, a period and a tolerance of at most 2^990 in sum. `large_missed` in `specs/Answered.antt` has larger sizes, and there the function gives `contained: false` for a value that one period brings to the middle of the interval. `contained_place` and `contained_comes` in `specs/Contained.antt` prove that the reported value is `v` plus a whole number of periods, up to 4e-12 and 32 units of 2^-53 at the sizes of the call, for each sign of the period and each finite value. `answer_true` and `answer_false` in `specs/Answered.antt` give the two answers on exact numbers, up to 16 units of 2^-53 at the size of the ends and the tolerance, for a period above 0 and for a period below 0 that turns. `answer_true` has no other condition. `answer_false` has no other condition for a place beside a limit. For any other place it needs a period of at least 1.6e-11, a value and sizes of at most 2^43 periods, and a value of at most 2^998. `missed_examples` in `specs/Contained.antt` has a value that the function misses for a short period and one for 2^53 periods. No input is known that needs the limit of 2^998. `sign_free` proves that the period and its negation give the same answer, for a period of at least 1.6e-11 and sizes of at most 2^43 periods; `sign_matters` has a shorter period with two answers. `infinite_period` proves that an infinite period tests the value only. No law is about the two distances",
        "`Extent1d::copy_held`: `copy_some` and `copy_none` in `specs/Copies.antt` prove two statements. A copy that the function gives is `v` plus a whole number of periods, in the interval up to the tolerance. If it gives none, no whole number of periods, of each size, brings `v` there. The error is 16 units of 2^-53 at the size of the ends and the tolerance. The size of `v` has no limit, and the tolerance has no condition against the period. The premises are a period above 0 and of at most 2^990, a tolerance that is not below 0, and ends and a tolerance of at most 2^990 in sum. `copy_limits` has an input for each of them where the statement is false. `copy_some` also has the premise that the place of the caller is at most 2^997. The proof uses it, and no input is known that needs it. For the count of the caller, the function gives the place of the caller: no distance to the exact copy is proved for it",
        "`residue`: that whole periods from the upper end give the lower end from below and the upper end from above is false where `min + period` is rounded: `upper_end_examples` in `specs/Places.antt`. `residue_whole_high` proves it for exact ends, and `residue_whole` in `specs/Residues.antt` proves it for the lower end",
        "`Extent1d::evaluate`: nothing for a length that overflows",
    ),
)
