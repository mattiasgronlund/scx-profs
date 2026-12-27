"""The text comparison of `crates/scx-algo/src/polynomial.rs`."""

from units import Unit

PLAIN = (
    "solve_quadratic", "exponent", "pow2", "scale", "scale_far", "sign_of", "derivative_discriminant", "smooth_inner",
    "outer_beyond", "quartic_inner", "smooth_outer", "scalar_newton", "cbrt_estimate", "magnitudes",
    "horner_rule", "compensated", "gamma", "horner", "deflated_roots",
    "merged",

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
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::marker::Unconditional; use core::num::MaybeNan;'
        " use core::num::casts::FloatCast; use core::ops::DerefSlice;"
        " use fmath_dd::{two_prod, two_sum}; type Real = MaybeNan<f64>; impl Roots { } impl Bracket { }"
        " impl Sample { } impl<const N: usize> Poly<N> { }",
    },
    # `f64` has the functions of `FloatTests` in Rust. `total_cmp` gives the result of Rust for each input that is not a NaN:
    # the bits of a NaN are not known in Rattle. `DerefSlice` is `Deref` in Rust, with the same body.
    rattle_only={
        ("lib", "<Roots as DerefSlice>"): "impl DerefSlice for Roots"
        " { type Elem = f64; fn deref(&self) -> &[f64] { self.as_slice() } }",
        ("lib", "FloatTests"): "trait FloatTests: Copy"
        " { fn is_finite(self) -> bool; fn is_infinite(self) -> bool; fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
        " fn is_infinite(self) -> bool { self.abs() == f64::INFINITY }"
        " fn total_cmp(&self, other: &f64) -> Ordering"
        " { let one = if self.is_nan() { f64::NAN } else { f64::from_bits(self.to_bits()) };"
        " let two = if other.is_nan() { f64::NAN } else { f64::from_bits(other.to_bits()) };"
        " one.total_cmp(&two) } }",
    },
    closures={("lib", "Poly::compensated_slope"): ("map(|t: (usize, (Real, Real))| -> (Real, Real)",)},
    helpers={
        ("lib", "fn no_start"): "it gives `None` for the start that `newton` can have, with a type",
        ("lib", "fn found_in"): "it stands for `inner.iter().flatten()` in `roots_between`",
        ("lib", "fn pick"): "it is the closure `pick` of `roots_between` in Rust",
        ("lib", "fn solve"): "it chooses the function that `scaled_roots` gets as a parameter in Rust",
        ("lib", "const EIGHT"): "a name for `8.0`: only a function of `different` uses it",
    },
    different={
        ("lib", "newton"): ("polynomial", "the type parameter `F: Fn() -> f64` stands for `impl Fn() -> f64`"),
        ("lib", "taylor"): ("polynomial", "`t[k..].iter_mut().rev()` stands for `t.iter_mut().skip(k).rev()`"),
        ("lib", "balanced"): ("polynomial", "`zip(0..N as i32)` stands for `zip(0..)`"),
        ("lib", "split"): ("polynomial", "the closure of `find` has no type that a rule can read"),
        ("lib", "roots_between"): ("polynomial", "`slots.next()` stands for the first `zip`, `found_in(&inner)` for `inner.iter().flatten()`, and the function `pick` for the closure"),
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
        "`merged` when an input is a NaN: it promises only that one of the results is not finite, and `total_cmp` can differ",
        "the order of the roots of a quartic with no condition. For a derivative with coefficients of 8 in size at most,"
        " finite roots have critical points that are finite, distinct and ascend. One condition stays: no sum of two critical"
        " points that are neighbours overflows. No proof limits the steps of Newton's method in a room with one infinite end",
        "the order of the roots of `solve_cubic` and `solve_quartic` with no condition. `origin` names the way of the result."
        " For coefficients that split: finite roots are distinct and ascend."
        " For a cubic that does not split: the roots of the balanced coefficients are distinct and ascend, when they are finite,"
        " and finite products with 2^j do not descend. Open: that the roots of the balanced coefficients are always finite,"
        " that no two products are equal, and that `scaled` keeps the order (it is the way for an exponent j above 950 in size,"
        " or for an end below 2^-60). For a quartic, the derivative of the balanced coefficients has the limited size of the"
        " entry above, and the condition of that entry stays",
    ),
    left_out={
        "math": (
            "<Affine as TryFrom<[[f64; 4]; 4]>>",
            "<ArcRefusal as core::fmt::Display>",
            "<ArcRefusal as std::error::Error>",
            "<LinesOnCircleRefusal as core::fmt::Display>",
            "<LinesOnCircleRefusal as std::error::Error>",
            "<[[f64; 4]; 4] as From<Affine>>",
        ),
        "polynomial": ("<Roots as Deref>",),
    },
    complete=("polynomial",),
)
