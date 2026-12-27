"""The text comparison of `crates/scx-algo/src/polynomial.rs`."""

from units import Unit

PLAIN = (
    "solve_quadratic", "exponent", "pow2", "scale", "scale_far", "sign_of", "derivative_discriminant", "smooth_inner",
    "outer_beyond", "quartic_inner", "smooth_outer", "scalar_newton", "cbrt_estimate", "newton", "polish", "magnitudes",
    "horner_rule", "taylor", "compensated", "gamma", "horner", "outer_start", "deflated_roots", "monotone_start",
    "classify", "balanced", "split", "cubic_roots", "roots_between", "quadratic_roots", "cubic",
    "quartic_roots", "scaled_roots", "exact_roots", "solve_cubic", "solve_quartic",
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
    # Functions that only Rattle has.
    fixed={
        # `None` for the start that `newton` may have
        ("lib", "no_start"): 'fn no_start<F: Fn() -> Real + Drop + Unconditional>(_start: F) -> Option<F> { None }',
        # `inner.iter().flatten()`: its `count` is not total in Rattle
        ("lib", "found_in"): 'fn found_in(inner: &[Option<Real>; 4]) -> Roots { let mut found = Roots::new(); for root in '
        'inner { if let Some(x) = *root { found.push(x); } } found }',
        # a closure of `roots_between` in Rust
        ("lib", "pick"): 'fn pick<B: Fn() -> Real + Drop + Unconditional>( quadratic: Option<(Real, Real)>, lo: Real, hi: '
        'Real, start: Option<Real>, fallback: B, ) -> Real { let inside = |t: Real| lo < t && t < hi; '
        'match (start, quadratic) { (Some(t), _) if inside(t) => t, (_, Some((a, _))) if inside(a) => a, '
        '(_, Some((_, b))) if inside(b) => b, _ => fallback(), } }',
        # the function that `scaled_roots` gets as a pointer in Rust
        ("lib", "solve"): 'fn solve<const N: usize>(c: &[Real; N]) -> Roots { match *c.as_slice() { [c0, c1, c2] => '
        'quadratic_roots(&[c0, c1, c2]), [c0, c1, c2, c3] => cubic(&[c0, c1, c2, c3]), [c0, c1, c2, c3, '
        'c4] => quartic_roots(&[c0, c1, c2, c3, c4]), _ => Roots::new(), } }',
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
    different={
        ("lib", "merged"): (
            "polynomial",
            "`sort_floats(all)` is `all.sort_by(f64::total_cmp)` in Rust. The helper has this call in two branches, because the contract"
            " of the sort tells the order only for items that are not NaNs",
        ),
    },
    helpers={("lib", "fn sort_floats"): "it is `xs.sort_by(f64::total_cmp)`: `merged` calls it"},
    closures={("lib", "Poly::compensated_slope"): ("map(|t: (usize, (Real, Real))| -> (Real, Real)",)},
    not_proved=(
        "`merged` when an input is a NaN: it promises only that one of the results is not finite. The place of a NaN is open",
        "the order of the roots of `solve_cubic` and `solve_quartic` with no condition. `origin` names the way of the result."
        " For coefficients that split: finite roots are distinct and ascend."
        " For coefficients that do not split: the roots of the balanced coefficients are distinct and ascend, when they are finite."
        " Then the results of `scaled` are distinct and ascend, and each of them is always finite. Finite results of `times` do not descend,"
        " and two of them can be equal only when the two are at most 2^-1022 in size."
        " Open: that the roots of the balanced coefficients are always finite, and that `times` gets no two roots so small"
        " (its factor is at least 2^-950, thus the two roots are at most 2^-72 in size)",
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
