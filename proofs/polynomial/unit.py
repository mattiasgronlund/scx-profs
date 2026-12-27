"""The text comparison of `crates/scx-algo/src/polynomial.rs`: the lower functions."""

from units import Unit

PLAIN = (
    "solve_quadratic", "exponent", "pow2", "scale", "scale_far", "sign_of", "derivative_discriminant", "smooth_inner",
    "outer_beyond", "quartic_inner", "smooth_outer", "scalar_newton", "cbrt_estimate", "newton", "polish", "magnitudes",
    "horner_rule", "taylor", "compensated", "gamma", "horner", "outer_start", "deflated_roots", "monotone_start",
    "classify", "merged", "balanced", "split",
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
        ("lib", "Sample::taylor"): "polynomial",
        ("lib", "Poly::exact"): "polynomial",
        ("lib", "Poly::compensated"): "polynomial",
        ("lib", "Poly::compensated_slope"): "polynomial",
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
    not_proved=("`merged` when an input is a NaN: it promises nothing then, and `total_cmp` can differ",),
    # The upper searches have no copy yet.
    left_out={
        "math": (
            "<Affine as Default>",
            "<Affine as TryFrom<[[f64; 4]; 4]>>",
            "<Affine as core::ops::Mul>",
            "<ArcRefusal as core::fmt::Display>",
            "<ArcRefusal as std::error::Error>",
            "<LinesOnCircleRefusal as core::fmt::Display>",
            "<LinesOnCircleRefusal as std::error::Error>",
            "<[[f64; 4]; 4] as From<Affine>>",
        ),
        "polynomial": (
            "<Roots as Deref>",
            *(
                f"fn {n}"
                for n in (
                    "solve_cubic",
                    "solve_quartic",
                    "exact_roots",
                    "scaled_roots",
                    "quadratic_roots",
                    "cubic",
                    "quartic_roots",
                    "cubic_roots",
                    "roots_between",
                )
            ),
        ),
    },
    complete=("polynomial",),
)
