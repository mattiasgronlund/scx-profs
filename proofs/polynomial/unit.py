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
        ("lib", "Bracket::halfway"): "polynomial",
        ("lib", "Poly::exact"): "polynomial",
        ("lib", "outer_start"): "polynomial",
        ("lib", "monotone_start"): "polynomial",
        ("lib", "newton"): "polynomial",
        ("lib", "taylor"): "polynomial",
        ("lib", "balanced"): "polynomial",
        ("lib", "split"): "polynomial",
        ("lib", "roots_between"): "polynomial",
        ("lib", "pick"): "polynomial",
        ("lib", "scaled_roots"): "polynomial",
        ("lib", "solve"): "polynomial",
        ("lib", "exact_roots"): "polynomial",
        ("lib", "solve_cubic"): "polynomial",
        ("lib", "solve_quartic"): "polynomial",
        ("lib", "Poly::compensated"): "polynomial",
        ("lib", "Poly::compensated_slope"): "polynomial",
        ("lib", "polish"): "polynomial",
        ("lib", "classify"): "polynomial",
        ("lib", "cubic_roots"): "polynomial",
        ("lib", "quadratic_roots"): "polynomial",
        ("lib", "quartic_roots"): "polynomial",
        ("lib", "Sample::taylor"): "polynomial",
        ("lib", "cubic"): "polynomial",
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
    # Rules 130, 184, 188 and 189 read these texts.
    fixed={
        ("lib", "sort_floats"): "fn sort_floats(xs: &mut [Real]) { if xs.iter().any(|x| { x.is_nan() }) { xs.sort_by(FloatTests::total_cmp); }"
        " else { xs.sort_by(NumberOrder::total_cmp); } }",
        ("lib", "no_start"): "fn no_start<F: Fn() -> Real>(_start: F) -> Option<F> { None }",
        ("lib", "is_in_order"): "fn is_in_order(samples: &[Sample]) -> bool"
        " { for (a, b) in samples.iter().zip(samples.iter().skip(1)) { if !(a.x <= b.x) { return false; } } true }",
        ("lib", "sort_samples"): "fn sort_samples(samples: &mut [Sample])"
        " { if samples.iter().any(|s| { s.x.is_nan() }) { samples.sort_by(|a, b| { FloatTests::total_cmp(&a.x, &b.x) }); }"
        " else { samples.sort_by(|a, b| { NumberOrder::total_cmp(&a.x, &b.x) }); } }",
        ("lib", "found_in"): "fn found_in(inner: &[Option<Real>; 4]) -> Roots"
        " { let mut found = Roots::new(); for root in inner { if let Some(x) = *root { found.push(x); } } found }",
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
    lifted={
        ("polynomial", "roots_between", "pick"):
            "fn pick(quadratic: Option<(f64, f64)>, lo: f64, hi: f64, start: Option<f64>, fallback: impl Fn() -> f64) -> f64",
    },
    chosen={
        ("polynomial", "scaled_roots", "solve"): "fn solve<const N: usize>(c: &[f64; N]) -> Roots { match *c.as_slice() {"
        " [c0, c1, c2] => quadratic_roots(&[c0, c1, c2]), [c0, c1, c2, c3] => cubic(&[c0, c1, c2, c3]),"
        " [c0, c1, c2, c3, c4] => quartic_roots(&[c0, c1, c2, c3, c4]), _ => Roots::new(), } }",
    },
    closures={("lib", "split"): ("find(|k| -> bool",), ("lib", "Poly::compensated_slope"): ("map(|t: (usize, (Real, Real))| -> (Real, Real)",)},
    consts={
        ("lib", "FINE_STEP"): "polynomial",
        ("lib", "MAX_STEPS"): "polynomial",
        ("lib", "SEARCH_STEPS"): "polynomial",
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
        " `CubicWhole` is about all parts of the line. Outside the outermost samples, the exact p keeps its sign when no search runs there,"
        " and it changes its sign one time when a search runs there. Between two samples with different signs, p changes its sign one time."
        " The first sample is not far above the point of inflection, and the last one is not far below it: this is proved from the steps of `classify`."
        " `SingleWhole` says the same for a cubic with no two critical points for the code, also when its one sample has the sign 0, and also for c3 x^3 + c1 x, where S is 0 at the sample."
        " `NeverFalls` is proved for each such cubic: the exact discriminant of p' is not above 2^-72 c2^2 + 2^-1000."
        " With two critical points, each sample is clear when |c0| is at most 8 and c3 is at least 2^-210 (`HasClearSizes`)."
        " With no two critical points and these sizes, the one sample is clear, or p rises everywhere: then p changes its sign at most one time on the whole line."
        " Each balanced cubic has these sizes: `solve_cubic` has no condition on the samples."
        " Open: coefficients c0 and c1 that are both zeros. When one of them is not a zero, the balanced coefficients of `scaled_roots` meet"
        " the condition `IsHeavy`: see `cubic_keeps` in `lemmas/Caller.antt`."
        " `CubicBack`, in `AreBack`, carries the two theorems to `solve_cubic`: the balanced coefficients meet each condition about the sizes and the signs of the coefficients."
        " The one condition on the coefficients of the caller is `HasLower`: c0 and c1 are not both zeros."
        " `lost_in_solve` in `proofs/Refusal.antt` shows that the clause `origin` of `solve_cubic` refuses a list without one of three roots."
        " `none_refused` and `wrong_refused` in `specs/LostRoot.antt` show that `SingleSure`, the part for no two critical points, refuses an empty list and a wrong root."
        " With `finish`, no critical point with the sign 0, and returned roots below about 2^300 in size, each change of the sign of the exact p is near a returned root"
        " (`AllCaught`): a place that rounds to this root is not further from the change than the pseudo-zero radius of the module comment, with `allowance` in place of 2^-90 S."
        " `allowance` is 2^-79 S and 2^-700 of the weight at the root; the second part is the larger one only very near to 0."
        " A critical point with the sign 0 is a returned root. `AllNear` is for this case: the radius is that for `allowance` and 2^8 E more. The number E is"
        " not below `leeway`, the limit of `IsNear` for |p| at each such point, and the tolerance of `classify` is finite there (`HaveLimit`)",
        "that no root of a quartic is lost, with no condition. The proofs have no example against it. `QuarticFound` gives it with conditions, and `QuarticWhole`,"
        " in `AreBack`, carries it to `solve_quartic`. It says two things. Each part of the line, also outside the samples, has no change of the sign of the exact p when"
        " no search runs there, and one change when a search runs there (`AreFourth`). And each change of the sign of p is near a returned root: a place that rounds"
        " to this root is not further from the change than the pseudo-zero radius of the module comment, with `allowance` in place of 2^-90 S (`AllReached`)."
        " The second statement needs that no operation overflows at the returned roots (`HaveRoom`)."
        " There are four parts, each with an other condition. Part 1, `AreSeen` and `AreCores`: each exact critical point of p is in the core of a sample."
        " A core is a part of the line beside a sample where p changes by at most half of its size, or stays below 2^-90 S when the sample has the sign 0. These are"
        " conditions on the computed samples. Part 2, `AreFirm`: at each critical point r of the code, p is at least 2^-28 S(r) in size, and the exact slope changes its sign"
        " not further than 2^-18 |r| from r. The samples are then clear, and part 2 gives this too. Part 3, `AreMarked`: a finite number of values of p and of its derivatives"
        " at the samples show that the slope changes its sign in a core for each critical point of the code. p can be near 0 there, and a sample can have the sign 0."
        " Part 4, `AreSteady`: at each critical point r of the code, p is at least 2^-28 S(r) in size, and r is as in part 2, or the clause `loose` of `newton` proves that the slope"
        " of p changes its sign beside r. The second case has no condition on this slope. It has these conditions: the exact slope of p' is at least 2^-18 S'(r) / |r| in size and has"
        " the direction of the search, where S' is the size of p'; each sample of the derivative is further than 2^-18 |r| from r; a search below or above all samples did not end at the point of `outer_start`,"
        " and no search used its 8192 steps. No sample of the derivative has the sign 0. The parts 2, 3 and 4 also have two conditions on the coefficients of the derivative, `IsHeavy` and `HasClearSizes`: x^4 - 1 does not"
        " meet them, and part 1 is for it."
        " Open: that the samples of each quartic are as `AreSeen` and `AreCores` say. Open also: a critical point that is at the place of a sample of the derivative,"
        " or a double critical point. Only part 1 is for these."
        " `lost_fourth`, `found_refused`, `firm_refused`, `marked_refused`, `double_refused` and `steady_refused` in `specs/` show that a list without one of the roots is refused",
        "that each result of `newton` with no `finish` is near a change of the sign of the exact p. The clause `loose` says this for four coefficients and a result that is `IsRoomy`,"
        " with exceptions (`IsLoose`). The change is not further than 2^-18 |r| from the result r, between the limits of the search; or r meets the module contract; or the exact slope"
        " is opposite to the direction of the search at a place not further than 2^-28 |r| from r; or r is the point `far` of the search, that `outer_start` gives; or the search used its 8192 steps."
        " A search between two samples has no point `far`. Open: the last two exceptions. For `far`, the next step is the sign of the exact p at the place that `outer_start` gives",
        "that `QuarticKept` has its condition for each quartic. `QuarticKept` is about two samples next to each other with the same sign, that is not 0."
        " The exact p keeps this sign between them when the pair is as `IsJoined` says: the slopes and the bend at the samples are not too large for the sizes of p."
        " `QuarticFound` does not need `IsJoined`: `AreFourth` contains the same promise, with the conditions above",
        "that a sample of `classify` is near its critical point. `IsCalmed` says only that the computed slope at the sample is smaller than at the start,"
        " but for a last step of at most 2^-51 of the place. The code does not look at the slope after this last step."
        " A slope that is not a number also ends the steps, and the place with this slope is kept",
        "that the samples are `AreLow`: that each place is at most 2^960 in size. `AreMet` and `each_met` have this as a premise."
        " Open for each degree: a limit for the steps of `classify` from a critical point, because a step divides by a curvature that can be near 0."
        " The theorem `escapes` in `specs/WitnessQuartic.antt` shows that the clauses about these steps permit a place at 2^999, when the start is not"
        " near a critical point. No input of the code is known that does this."
        " Open for a quartic also: a limit for a critical point outside the inflection points. Its search has an infinite end and no `finish`, and"
        " the contract gives the computed steps of this search, and `loose`, which has the size of the result as a condition",
        "a limit for |p| at an extremum with the sign 0, when the tolerance of `classify` is not finite."
        " With a finite tolerance, `IsNear` gives the limit",
        "the module contract for each returned root with no condition. `AreMet` gives it for the roots of `roots_between` with `finish`,"
        " also for the roots of the balanced coefficients (`HaveSources`, and `each_met` in `lemmas/Caller.antt`). The conditions are: the places of the samples are not above 2^960"
        " in size, and the root is `IsRoomy` (for the balanced coefficients, this is true from 2^-75 to 2^75 in size)."
        " `IsAssured` names one exception: a sample at an extremum with the sign 0 is a root, and `IsNear` gives an other limit for |p| there."
        " Open: this exception, the searches with no `finish` (`loose` gives a change of the sign, and not the module contract), and one clause for the coefficients of the caller"
        " (`IsCarried` gives the factor between the two polynomials when no coefficient loses a bit, and `IsStretching` gives the factor between the two roots)",
        "a limit for the number of plain steps of `newton`. After 8192 plain steps `newton` calls `polish`, thus the contract does not need this limit."
        " For `polish`, the limit is proved: with the conditions of `IsMet`, one of which is a finite result, it returns before the end of its 8192 steps."
        " From a start that is not finite, `polish` gives this start back with no step (`IsGivenBack`)."
        " Open: a finite start with a NaN on the way. From a NaN, no test in the loop ends the search before its last step",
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
