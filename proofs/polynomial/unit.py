"""The text comparison of `crates/scx-algo/src/polynomial.rs`."""

from units import Unit

PLAIN = (
    "solve_quadratic", "exponent", "pow2", "scale", "scale_far", "sign_of", "derivative_discriminant", "smooth_inner",
    "outer_beyond", "quartic_inner", "smooth_outer", "scalar_newton", "cbrt_estimate", "magnitudes",
    "horner_rule", "compensated", "gamma", "horner", "deflated_roots", "merged",
)  # fmt: skip

UNIT = Unit(
    name="polynomial",
    generic=True,
    rust={"polynomial": "crates/scx-algo/src/polynomial.rs", "vector3d": "crates/scx-num/src/vector3d.rs",
          "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/polynomial/src/lib.rt"},
    functions={
        ("lib", "sqrt"): "vector3d",
        ("lib", "cbrt"): "vector3d",
        **{("lib", n): "polynomial" for n in PLAIN},
        **{("lib", f"Roots::{n}"): "polynomial" for n in ("new", "as_slice", "push", "times", "scaled", "push_distinct")},
        ("lib", "Bracket::step"): "polynomial",
        ("lib", "Poly::exact"): "polynomial",
        ("lib", "outer_start"): "polynomial",
        ("lib", "monotone_start"): "polynomial",
    },
    structs={("lib", n): "polynomial" for n in ("Roots", "Bracket", "Sample", "Poly")},
    imports={
        "polynomial": {
            "two_prod": "scx_num::eft",
            "two_sum": "scx_num::eft",
            "EFF_ZERO_SQRT": "scx_num::math",
            "sqrt": "scx_num::vector3d",
            "cbrt": "scx_num::vector3d",
        },
    },
    known={"polynomial": {"Deref": "core::ops"}},
    # Rule 130: it is `xs.sort_by(f64::total_cmp)`.
    fixed={
        ("lib", "sort_floats"): "fn sort_floats(xs: &mut [Real]) { if xs.iter().any(|x| { x.is_nan() }) { xs.sort_by(FloatTests::total_cmp); }"
        " else { xs.sort_by(NumberOrder::total_cmp); } }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::marker::Unconditional; use core::num::MaybeNan;'
        " use core::num::casts::FloatCast; use core::ops::DerefSlice;"
        " use fmath_dd::{two_prod, two_sum}; type Real = MaybeNan<f64>; impl Roots { } impl Bracket { }"
        " impl Sample { } impl<const N: usize> Poly<N> { }",
    },
    # `f64` has the functions of `FloatTests` in Rust. The contract of `total_cmp` leaves the place of a NaN open.
    # `NumberOrder` has the same text. Its contract is for two numbers. `DerefSlice` is `Deref` in Rust, with the same body.
    rattle_only={
        ("lib", "<Roots as DerefSlice>"): "impl DerefSlice for Roots"
        " { type Elem = f64; fn deref(&self) -> &[f64] { self.as_slice() } }",
        ("lib", "FloatTests"): "trait FloatTests: Copy"
        " { fn is_finite(self) -> bool; fn is_infinite(self) -> bool; fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
        " fn is_infinite(self) -> bool { self.abs() == f64::INFINITY }"
        " fn total_cmp(&self, other: &f64) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
        ("lib", "NumberOrder"): "trait NumberOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as NumberOrder>"): "impl NumberOrder for f64 { fn total_cmp(&self, other: &Self) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    closures={("lib", "Poly::compensated_slope"): ("map(|t: (usize, (Real, Real))| -> (Real, Real)",)},
    helpers={
        ("lib", "fn no_start"): "it gives `None` for the start that `newton` can have, with a type",
        ("lib", "fn found_in"): "it stands for `inner.iter().flatten()` in `roots_between`",
        ("lib", "fn pick"): "it is the closure `pick` of `roots_between` in Rust",
        ("lib", "fn is_in_order"): "it stands for `samples.is_sorted_by(|a, b| a.x <= b.x)` in `roots_between`",
        ("lib", "fn sort_samples"): "it stands for `samples.sort_by(|a, b| a.x.total_cmp(&b.x))` in `roots_between`",
        ("lib", "fn solve"): "it chooses the function that `scaled_roots` gets as a parameter in Rust",
        ("lib", "const EIGHT"): "a name for `8.0`: only a function of `different` uses it",
    },
    different={
        ("lib", "newton"): ("polynomial", "the type parameter `F: Fn() -> f64` stands for `impl Fn() -> f64`"),
        ("lib", "taylor"): ("polynomial", "`t[k..].iter_mut().rev()` stands for `t.iter_mut().skip(k).rev()`"),
        ("lib", "balanced"): ("polynomial", "`zip(0..N as i32)` stands for `zip(0..)`"),
        ("lib", "split"): ("polynomial", "the closure of `find` has no type that a rule can read"),
        ("lib", "roots_between"): ("polynomial", "`slots.next()` stands for the first `zip` of the loop over the pairs, `found_in(&inner)` for `inner.iter().flatten()`, the function `pick` for the closure, `is_in_order` for the call of `is_sorted_by`, and `sort_samples` for the call of `sort_by`"),
        ("lib", "scaled_roots"): ("polynomial", "`solve::<N>` chooses the function by `N`, and Rust gives the function as a parameter of `scaled_roots`"),
        ("lib", "exact_roots"): ("polynomial", "`solve::<N>` chooses the function by `N`, and Rust gives the function as a parameter of `scaled_roots`"),
        ("lib", "solve_cubic"): ("polynomial", "`solve::<N>` chooses the function by `N`, and Rust gives the function as a parameter of `scaled_roots`"),
        ("lib", "solve_quartic"): ("polynomial", "`solve::<N>` chooses the function by `N`, and Rust gives the function as a parameter of `scaled_roots`"),
        ("lib", "Poly::compensated"): ("polynomial", "`errs[..rest.len()].iter_mut().rev().zip(rest.iter().rev())` stands for `errs.iter_mut().zip(rest).rev()`"),
        ("lib", "Poly::compensated_slope"): ("polynomial", "`rev` is before `zip`, with a slice in place of `skip(1)`"),
        ("lib", "polish"): ("polynomial", "it is the same, and it calls `Poly::compensated`"),
        ("lib", "classify"): ("polynomial", "it is the same, and it calls `taylor`"),
        ("lib", "cubic_roots"): ("polynomial", "it is the same, and it calls `roots_between`"),
        ("lib", "quadratic_roots"): ("polynomial", "it is the same, and it calls `roots_between`"),
        ("lib", "quartic_roots"): ("polynomial", "it is the same, and it calls `roots_between`"),
        ("lib", "Sample::taylor"): ("polynomial", "it is the same, and it calls `taylor`"),
        ("lib", "cubic"): ("polynomial", "it is the same, and it calls `cubic_roots`"),
    },
    signatures=(
        ("lib", "newton"),
        ("lib", "scaled_roots"),
    ),
    consts={
        ("lib", "FINE_STEP"): "polynomial",
        ("lib", "MAX_STEPS"): "polynomial",
        ("lib", "PLAIN_STEPS"): "polynomial",
    },
    not_proved=(
        "`merged` when an input is a NaN: it promises only that one of the results is not finite. The place of a NaN is open",
        "the order of the roots of `solve_cubic` and `solve_quartic` with no condition. `origin` names the way of the result."
        " For coefficients that split: finite roots are distinct and ascend."
        " For coefficients that do not split: the roots of the balanced coefficients are distinct and ascend, when they are finite."
        " Then the results of `scaled` are distinct and ascend, and each of them is always finite. Finite results of `times` do not descend,"
        " and two of them can be equal only when the two are at most 2^-1022 in size."
        " Open: that the roots of the balanced coefficients are always finite, and that `times` gets no two roots so small"
        " (its factor is at least 2^-950, thus the two roots are at most 2^-72 in size)",
        "that no root of a cubic is lost in the cases that `CubicKept` leaves out. `CubicKept` is about two critical points next to each other:"
        " with the same sign, that is not 0, the exact p keeps this sign between them, and with different signs one search ran."
        " Open: a cubic with no two critical points, the parts of the line outside the critical points, a critical point that is not `IsClear`,"
        " and coefficients c0 and c1 that are both below 2^-200 in size, while the largest one is near 1 (`IsHeavy`)."
        " Also open: that the interval of a search has only one exact root",
        "that no root of a quartic is lost, as the module comment defines it. It is false for the landed text, and a test in Rust shows it."
        " The coefficients have the bits 0x400fffffffffffde, 0x402ffffffffffff5, 0x4038000000000000, 0x4030000000000000 and 0x400ffffffffffff6."
        " An exact root is -1. The nearest result is -0.9999997646178469, thus 2.4e-7 away, and the limit there is about 2.9e-11."
        " The fault is in the search for an outer root. The computed slope there is only rounding,"
        " and the steps of `polish` go from one side of the root to the other side until the limit of 100 steps",
        "that `QuarticKept` has its condition for each quartic. `QuarticKept` is about two samples next to each other with the same sign, that is not 0."
        " The exact p keeps this sign between them when the pair is as `IsJoined` says: the slopes and the bend at the samples are not too large for the sizes of p."
        " Open: that each pair of samples of `quartic_roots` is so, the parts of the line outside the samples, a sample that is not `IsClear`,"
        " and that the interval of a search has only one exact root",
        "that a sample of `classify` is near its critical point. `IsCalmed` says only that the computed slope at the sample is smaller than at the start,"
        " but for a last step of at most 2^-51 of the place. The code does not look at the slope after this last step."
        " A slope that is not a number also ends the steps",
        "a limit for |p| at an extremum with the sign 0, when the tolerance of `classify` is not finite."
        " With a finite tolerance, `IsNear` gives the limit",
        "a distance to an exact root for each returned root. `IsReturned` gives it for a search with `finish`, from the least size of the slope there."
        " Open: a limit for the value of the code at the point before a last step that is not a step of Newton's method, the searches with no `finish`,"
        " and a search where each of the 100 steps of `polish` moved the point more",
    ),
    left_out={
        "math": (
            "<ArcRefusal as core::fmt::Display>",
            "<ArcRefusal as std::error::Error>",
            "<LinesOnCircleRefusal as core::fmt::Display>",
            "<LinesOnCircleRefusal as std::error::Error>",
        ),
        "polynomial": ("<Roots as Deref>",),
    },
    complete=("polynomial",),
)
