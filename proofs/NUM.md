# Proofs for the rest of `scx-num`: state

Count on SCX `3a4131628f` with the changes that `ALGO.md` names (draft SCX PR #877 and `Expansion::pow2`), without `fmath` and without tests: 1312 functions. 1292 have a proved copy. 17 only
write the text of an error or a debug value. The last three are new on `main` and have no proof: `Recorded::certified`, `Inward::sign` and `Inward::flipped`. "Open parts" names what
the proofs do not say.

`compare.py` compares the text of 1279 of the 1292. The text of 13 was compared by reading only: 10 are in `different` of a `unit.py`. The other three are methods of a helper trait
here, because only the crate of a type can have its functions: `Affine::turned_about_line` and `Affine::eased_towards` (trait `Motions`, crate `motion3`), and `Resolution::contact`
(trait `Contacts`, crate `tolerances`).

SCX `main` at `3a4131628f` without these changes has 1323 functions. There, `predicates.rs` has another text: 18 of its functions have no proof, and `orient2d`, `incircle`, `orient3d` and
`Expansion::pow2` have another body. The proofs of `predicates`, `exact_signs` and `expansion` are for the text of `ALGO.md`.

"The text agrees" means that `python3 proofs/compare.py --scx DIR --part algo` finds no difference. `ALGO.md` says which Rust text `DIR` has. A crate can have
functions that no rule of the tool accepts: its `unit.py` names each of them with the cause (for example 2 functions of `dense` and 4 of `arcs2d`).

The numbers are code lines in function bodies, without comments and tests. `ALGO.md` has the state of `line` and of the first part of `matrix`.

| Module | Functions | Lines | State |
|---|---|---|---|
| `rational.rs` | 54 | 642 | proved; the text agrees |
| `units.rs` | 22 | 69 | proved; the text agrees |
| `invert.rs` | 4 | 16 | proved; the text agrees |
| `cert.rs` | 32 | 124 | proved, without the new `Recorded::certified`; the text of the others agrees |
| `cert/owed.rs` | 0 | 0 | proved; the text agrees. `main` `94b35ca2b2` has one more kind, `WallBeside`, without a proof |
| `cert/debts.rs` | 13 | 87 | proved; the text agrees |
| `cert/fork.rs` | 37 | 253 | proved; the text agrees |
| `small_matrix.rs` | 8 | 124 | proved; the text agrees |
| `polygon.rs` | 3 | 29 | proved; the text agrees |
| `exact_sum.rs` | 6 | 26 | proved; the text agrees |
| `series.rs` | 43 | 340 | proved; bit equality of `update` with `inv_sqrt` is open on `Ivl`; the text agrees |
| `transform.rs` | 32 | 224 | proved; the text agrees |
| `motion2.rs` | 21 | 129 | proved, with `onto`; the text agrees |
| `motion3.rs` | 7 | 112 | proved; the text of 5 functions agrees, and that of the two methods of `Affine` was compared by reading |
| `mesh_edit.rs` | 8 | 71 | proved; the text agrees |
| `math.rs` | 134 | 1721 | the arc filters are proved (crate `arcs2d`); `Affine` is proved, with open parts in `recentred_pair`, and `Affine::inverse` has the text of SCX #950 (crates `affine` and `square_vectors`); the 17 other functions for circles and arcs are proved; lines 875 to 1326, `rad_to_deg` and `det3` are proved (crate `plane_frames`) in the text of SCX PR #884, which is on `main`; the text of `plane_frames` agrees |
| `periodic_extent1d.rs` | 20 | 295 | proved; the text agrees. `main` `94b35ca2b2` has another text (SCX #2364, #2370 and #2378), and the proofs do not have it yet |
| `affine_fit.rs` | 12 | 154 | proved; the place of a NaN distance in the order is open; the text agrees |
| `regularized.rs` | 5 | 127 | proved on doubles; the text agrees |
| `ordered_solve.rs` | 20 | 445 | proved for the first step of #899, which is on `main`: the refusals, the row lengths and the size check, without the scale of the columns; with a law on exact numbers for the full answer of `BlockNormal::solve` and a law for the mark `outside`; the text agrees (19 functions; `Display` has no copy) |
| `dense.rs` | 8 | 168 | proved for the same first step of #899, with laws on exact numbers; the text of 6 functions agrees; `affine_solutions` and `triangular_factor` were compared by reading only |
| `banded.rs` | 5 | 124 | proved; the text agrees |
| `qp.rs` | 17 | 410 | proved, in the text of SCX #894 and #976, with laws on exact numbers for the start and for each step; the answer is the minimum only on exact numbers; the text agrees |
| `jet/interval.rs` | 29 | 158 | proved, with laws of analysis; the text agrees |
| `jet/surface.rs`, `jet/curve.rs` | 7 | 48 | proved (crate `jet_surface`); the text agrees |
| `union_find.rs` (now in `scx-base`) | 2 | 18 | proved; the text agrees |
| `matrix.rs` | 33 | 799 | proved; for `sv_decompose` the promise on the product `U W V^T` is only for exact numbers (`factors_law`); the text agrees |

The crates `tolerances` (`tol.rs`) and `errors` (`error.rs`, and `error.rs` of `scx-base` with `ErrorKind`) are complete but for the texts for people. `sin_cos_terms`, `exact_product` and
`less_product` are proved in the crates `fmath_terms` and `eft_products`, and `round_or` and `unit2` in `fmath_unit`. `Rigid2::onto` uses `fmath_unit`.

SCX #950 and #970 are on `main`, and the proofs here have their texts: `Affine::inverse` with the type `Wide`, `own_direction`, `square_range`,
`square_and_even`, `Vec3::rotate_vec_about_axis` and `Matrix::sv_decompose` (#950), and `Matrix::jacobi` (#970).

SCX #894 and #976 (`dual_qp`), #997 (`Extent1d::periodic_wrap`) and #1011 (`ParamDomain::wrapped`) are on `main` too, and the proofs here have
their texts. The changes of these PRs in other crates, for example in `scx-blend`, have no proof.

SCX #1026 (`Frame::transformed`) and #1070 (`ordered_solve`) are on `main` (`110c9fc9a5`), and the proofs here have their texts.

All of `frame.rs` is proved in the crate `affine`. `cone_bound_to`, `same`, `count_u8`, `count_str` and the rest of `line.rs` (crate `line_rest`) are proved.

A new crate with its own copy of `two_prod` or `two_prod_err` needs an entry in `fmath_links`, or `compare.py` stops with an error.

`ring.rs`, `trig.rs` and `taylor_model.rs` are complete, with `GnScalar for TmN`. The texts agree. `Ring::lift` has a second promise, the ghost `lifted`: which
value it gives.

`vector2d.rs` and `vector3d.rs` are complete (with the parts of `math.rs` and `tol.rs`). The texts of 182 functions agree. No rule accepts
`UnitVec3::checked`: its text is the same, but no rule reads its constant.
`certified.rs` is complete (crate `certified`, 18 functions), and the text agrees.

The SCX issue https://github.com/tangency-labs/scx/issues/878 is about `Affine::inverse`, `rotate_vec_about_axis` and `sv_decompose`. The SCX pull request
https://github.com/tangency-labs/scx/pull/950 corrects the three, and `own_direction`. It is on `main`, and the proofs here are about its text.

## Differences between doc comments and code

- `polygon::signed_area`: "0 for fewer than three points" was false: the point (1e200, 1e200) alone gave NaN. SCX #898, which is on `main`, repaired it.
- `small_matrix::inverse_3x3`: the error comes for |det| <= 1e-12, not only for a zero determinant: diag(1e-5, 1e-5, 1e-5) gives an error.
- `exact_sum::divided_by`: "within one unit in the last place" is proved only when the last term of the exact sum is not too large against the
  total (`Firm n`; the size of the error grows with n). There is no condition on the divisor. No counterexample in the Rust code is known.
- `Affine::eased_towards`: "this map up to 0" is false for a mirrored placement. `is_rigid` accepts a mirror, and the part 0 of a mirror gives the identity.
- `Affine::turned_about_line` gives `true` for a mirror through the axis, which is not a turn.
- `mesh_edit::crossing`: "`None` for a point not finite" was false: [1, 2, 3] to [inf, 6, 3] gave [0, 2, 3]. An overflow of the difference also
  gave a wrong point: [-1e308, 2, 3] to [1e308, 6, 3] gave [0, 2, 3], and the exact point is [0, 4, 3]. SCX #898, which is on `main`, repaired the two.
- `Rigid2`: "finite by construction" is false for `then`, `shifted` and `inverse` near the end of the range. `shifted` and `then` can differ in the
  sign of a zero, so "to the bit" is false.
- `Resolution::net_goal`: a zone of 5e-324 gives the goal 0 (calculated with doubles in Python).
- `BigUint::div_exact`: "`None` if it is even or does not divide `self`" is false: 4 / 2 gives 2, 0 / 2^128 gives 0, and 2^129 / 2^128 gives `None`.
  The function is private and its callers use odd divisors.
- `Transform::scaled` does not scale about `center`: the centre goes to the displacement. A test in the Rust code fixes this value.
- `Transform::then` is not the composition on points when column 3 is not (0, 0, 0, 1). `inverted` refuses a uniform scale of 1e-4, and it gives
  `Ok` for a NaN map.
- `PeriodicExtent1d::add_interval`: [0.5, 0.1] with 0.9 to 0.5 gave the one point 0.5, but the union is the full circle. SCX #898, which is on `main`,
  repaired it. Other promises have conditions too: the laws in `proofs/periodic_extent1d` name them. Only comparison tests call this module and `transform.rs`.
- `InvSqrtSeries::update` asks that `x` holds the lower coefficients. It also needs that the lower coefficients are computed before or in the same
  call: x = 1 + 2s with the order 2 before the order 1 gives 1, -1, 0, and the correct series is 1, -1, 3/2. Only tests call it.
- The next three items are about the text before SCX #950, which repaired them and is on `main`.
- `Affine::inverse` gave `Some` with a map that is not finite for a uniform scale of 1e-103, and entries of 0 for 1e103: the test of `is_regular` scales
  the entries, and the determinant after it did not. The new text gives 1e103 and 1e-103.
- `Vec3::rotate_vec_about_axis`: "`axis` need not be unit length" was false for a very short or a very long axis. A quarter turn of Y about
  (1e-13, 0, 0) gave (-1, 0, 0), the turn about Z. A quarter turn of X about (0, 0, 1e155) gave (6e-17, 0, 0), not (0, 1, 0).
- `Matrix::sv_decompose` gave a wrong decomposition with `Ok`. For [[0,1,0],[0,1,1],[0,0,0]] the values were 0, 1.785 and 0.560, and `U W V^T` was
  wrong by 0.207. 416 of the 729 matrices 3x3 with a zero first column and entries -1, 0, 1 were wrong. The cancellation step had no
  `rv1[i1] = c * rv1[i1]`. A finite input could also give `IndexOutside` ([[1e308],[1e308]]), a value of NaN, or a negative value (at 1e153). Only tests call it.
- `ordered_solve`: #899 repaired the infinite pivot of the band form and the entry outside the band that was lost (run again on the landed code: `FitSingular`
  and `InvalidShape`). `Band::factor_rows` can also give `Allocation`, which its doc comment does not name.
- `math.rs`, steps of the arc filters: `Dw::mul` can give an error limit that is too small, because `16.0 * DW_U2 * |a.hi|` underflows before the
  product with `|b.hi|` (|a.hi| = 5.2e-306, |b.hi| = 7.1e75: limit 8e-323, error 7.9e-263). `Fe::div` and `Fe::scale` have such cases near 1e-308 too.
  No wrong answer of a complete filter is known: about 300000 answers in a Python model were all in their limits.
- `math::arc_third_point_2d` with a radius: `bound` is false for coordinates near 2^-1074. With u = 2^-1074, s = (2, 3)u, e = (-1, -1)u, cursor (2, -2)u
  and radius 3u, the answer is (4, -4)u with the bound 2u. The error of a coordinate is 2.205u to the nearest of the four true middles. The half values are rounded
  first and then doubled, so "each coordinate rounded once" is false there. 316 of 79296 measured answers below 2^-960 are beyond their bound.
- `math::arc_third_point_2d` with a radius: "the one whose middle is nearest the cursor" is false if the distances are larger than `f64::MAX`. All distances are
  then infinite, and the first arc wins. In one real case the distance to its middle is 2.12e16 * 2^970, and the nearest middle is at 1.89e16 * 2^970.
- `affine_fit::between`, "a rigid motion where one fits" is false for points on one line: (0,0,0), (1,0,0) to (0,0,0), (0,1,0) gives `None`.
  "Else a proper affine map" is false for a map that makes a set much smaller: the unit corners to 5e-5 of their size give `None`, because the
  determinant 1.25e-13 is below the fixed floor 1e-12.
  `Fit::Rigid` does not keep each distance for very small sets: corners of size 1e-10 give `Rigid` for a mirror and for a scale of 5.
- `union_find`: `join` joins nothing if a root is outside the slice; its doc comment says this since SCX #2063. "changes no set and no root" (`root`) is false on a cycle.
- `Extent3d::max_distance_squared` is the square of the diagonal of the union, which is an upper bound: 2.0 for 1.25. Before SCX #2063, its doc comment said
  "the largest squared distance".
- `Extent1d::periodic_wrap`: SCX #997 and #1915 repaired the result, and both are on `main`. Each place is whole periods from the value, up to about 3e-12 and roundings at the size
  of the ends (`wrapped_everywhere`). The result is NaN if the length overflows, and an infinity if the length of the periods overflows. The doc comment says this.
- `Extent3d::sphere_bound`: the sphere can fail to hold the box. [1+e, 1+2e]^3 with e = 2^-52 gives the radius 0 at the upper corner, and
  [0, 1e-170]^3 gives the radius 0.
- `Extent3d::is_point_on_boundary`: "within `tol` of a side" is false. Box 0..100 and (0, 1e6, 50) give `true`, because only the plane of the side counts.
  Since SCX #917, which is on `main`, only tests call it.
  `Extent2d` has the correct test. `Extent3d::contains_point` gives `true` for (NaN, NaN, NaN), and for each point with a NaN tolerance.
- `Extent1d::intersect_periodic`: if `self` is longer than the period, only its first period counts: [0, 3] and [0.5, 1] with the period 2 give no [2.5, 3]. The doc comment says this.
  Three answers are wrong on `main` `9628029190`, each for extreme numbers. The Rust code gives them too.
  [0, 0.25] and [-1e20, -1e20] with the period 1 give [-1e20, -1e20], which is far outside `self` (`count_necessary`).
  [1e20, 1e20] and [0, 1] with the period -1 give [0, 0], but `self` with the period 1 (`lost_period`).
  [0, 1] and [0, 2e-12] with the period 1e-12 give only [0, 2e-12], but `other` is two periods long (`small_period`).
  Proved: a second interval of a period or more gives all of `self` (`covers_all`), the sign of the period has no effect (`sign_free`), and each part is in `self` up to 1e-12 and
  roundings (`within_for`), but for one case: if `self` is one period long and the result is not split at the seam, the answer can be the second interval as it is.
  Each law has conditions on the sizes, and `sign_free` asks that the code turns by the size of the period for the two signs. Not proved: that a part is whole periods from `other`, and that no common value is lost for a shorter `other`.
- `Extent1d::contains_periodic_value`: SCX #1915 repaired it, and it is on `main`. `answer_true` and `answer_false` give the two answers on exact numbers, with an error of 16 units of
  2^-53 at the size of the ends and the tolerance. The ends, the period and the tolerance are at most 2^990 in sum. The two laws need a period above 0, or a
  negative period that the code turns by its size. `answer_true` has no other condition. For a place that is not beside a
  limit, `answer_false` needs a period of at least 1.6e-11, a value and sizes of at most 2^43 periods, and a value of at most 2^998. `missed_examples` has values that the function misses
  outside these conditions. `sign_free` proves that the sign of the period has no effect, for a period of at least 1.6e-11 in size and sizes of at most 2^43 periods. For shorter periods
  it can have one (`sign_matters`).
  One answer is wrong near the largest double, on `main` too (`large_missed`): [-2^1023, 0], the value 2^1023, the period 1.5 * 2^1023 and the tolerance 1e-9 give `contained: false`, but
  one period brings the value to the middle of the interval. `scx-boolean` and `scx-local` call it with angles, where this cannot occur.
  For an interval longer than the period, the distance to the maximum can be below -period. Then the `bool` of `is_value_on_periodic_boundary` can also be
  wrong: for [-0.5, 0.125], the value -0.375 and the period 0.5, the result is `(false, 0.125)`, but -0.375 is 0.125 - 0.5. The contract of `are_disjoint_periodic` is only the formula of the code.
- `ParamDomain::negated`: the start of a period has a rounding. The doc comment says this now. `turned_back` with a period of 5e-324, `turned_to`, `turns` and `wrapped` are wrong for
  extreme periods.
- `Extent1d::snap_value` gives 5 for [0, 1], v = 5 and a tolerance that is negative or NaN, and with a tolerance above half of the length it can take the farther end.
  `Extent1d::inversion` gives `None` for v = 1e13 in [0, 1]. `is_degenerate`, `t_left_eval` and `expanded_relative` are wrong only for extreme sizes or tolerances.
- `Extent3d::meets_ray` and `ray_entry` can lose a hit far from the box: "never skip a box prematurely" is false. A real case is a point box at 5e13, which the
  exact ray hits. With the padding 1e-4, a search found lost hits from about 2^43. A hit is also lost when a difference overflows. For a direction near 1e-162,
  the entry is too large. Proved: `None` is correct up to 2^50 paddings, and the answer is not above the exact distance up to 2^41 paddings. `can_meet_ray` is
  proved to lose no hit. Outside `scx-num`, only tests call the two.
- `Extent3d::distance_to_plane` is wrong above 1e20: 1e20 for a box at 1e21, and +1e20 for a box at -1e21. `cone_bound_to` gives the angle NaN for a box at 1e200,
  and a half angle that is too small by rounding (relative error of the sine 3e-16). Outside `scx-num`, only tests call the two.
- `Extent2d::clip_line` does not give `BIG_DOUBLE` for a segment that misses the box: the unit box, p = (2, 0.5), v = (1, 0), t = 1 give -1.
  `centred_within` can give sides above its limit. `inversion`, `relative`, `evaluate`, `contains_point_dist`, `min_distance_to_point` and `max_distance_to_point`
  are wrong only for extreme sizes (squares or lengths that underflow or overflow).
- `Extent2d::intersect_with_infinite_line` gives `None` for the direction (1e-13, 1e-13) through the centre, because a slow direction counts as zero.
- `Extent3d::intersect_line`: an axis with a slow direction counts as parallel. Box [0, 1e15] x [0, 1] x [0, 1], point (0, -499.5, 0.5) and direction
  (1, 1e-12, 0) give `Through { 0, 1e15 }`, but at 0 the line is outside. The box +-1e30 gives an end at 1e20.
  It also gives a false `Miss`: the unit box, point (-1, -1, 0.5) and direction (9e-13, 9e-13, 0), which goes through the centre. The same occurs for one slow
  part of the direction and for a quotient that overflows. Only tests call it.
- `Reach::covering` gives `None` for the box [0, 1e-162]^3 (the squares underflow) and for [0, 1e154]^3 (they overflow), with the origin 0. The doc comment
  permits `None` only for a distance that is zero or not finite. Only tests call it.
- `dense`: #899 repaired the panic of `affine_solutions` for 0 rows, and the answers that were not finite (run again on the landed code). The doc comments of
  `least_squares` and `triangular_factor` now say that the squares must stay in the range. [1e200] and [1e-200] still give `None`, and `triangular_factor`
  of [1e-200] still gives [0]. The doc comment of `affine_solutions` does not name one cause of `None`: a step that leaves the range. [[a, a], [a, -a]] with
  a = 1e-300 and b = [2e8, 0] gives `None`, but the solution is (1e308, 1e308).
- `regularized::damped_least_squares`: the damping 1e-6 is lost against 1e10, so a repeated constraint gives `IllConditioned`.
  `banded::solve_banded`: `NoDiagonal` has other cases than its doc comment says.
- `eft::less_product`: "`err` is 0 where `x` is exact" and "at most about an ulp of `x`" are false for |c w| below 2^-968:
  `less_product(0, 2^-500, 2^-500)` gives (-2^-1000, 2^-1022). SCX #898, which is on `main`, changed the doc comment. The enclosure is correct for all doubles.
- `eft::exact_product` gave `true` for (inf, 0, 0) and (NaN, 0, 0). SCX #898 repaired it. It gives `false` for the exact product (0, 1, 0). For finite
  factors, `true` is correct.
- `fmath::sin_cos_terms` gives finite numbers without a meaning for an infinite `x` or NaN; its doc comment asks for a finite `x`.
- `Affine::axis_lengths`: #899 repaired the squares that underflow or overflow, and the bound is proved at each scale (`specs/AxisLengths.antt`,
  `specs/AxisPromises.antt`). "A length past `f64::MAX` is infinite" is true only within the same `gamma_4`: the image (0x1.3648511eb034fp+1022,
  0x1.6aea5a0a056f1p+1019, 0x1.e766e99ac3499p+1023) has an exact length that rounds to infinity, and the answer is `f64::MAX`. The opposite case exists too.
  `Affine::transformed_box` gives `None` also for infinite entries and for an overflow, and `Affine::apply_axis` refuses the finite direction (1e200, 1e200, 0).
- `Vec3::rotate_vec_about_axis` gives the vector back without a turn if its part square to the axis is shorter than 1e-12: (1e-13, 0, 0) about Z by 90 degrees
  stays (1e-13, 0, 0). Since #950 the doc comment says this. The absolute error is at most 2e-12.
- `UnitVec3`: "its square within `EFF_ZERO_SQ` of 1" is false: `(3, 1, 2).normalized()` is 8.9e-17 from 1, and the limit is 1e-24. The proved limit is 2^-49.
  `Frame::from_axes` accepts an axis that is 9.15 * 2^-52 from 1, which is outside 2^-49.
- `Vec3::make_unit_ortho_vectors` with a reference that is almost parallel to `self`: the first and the third axis are not square. A real case has a dot product of
  8.15e-5; the proved limit is 2^-8. `scx-algo/src/pseudo_box.rs` calls it with a reference. Without a reference, the limit is 5/2^52.
- `Vec3::length` and `Point3::distance` give inf for 1e155 and 0 for 1e-162. No doc comment says this.
- `math.rs`, `lines_on_circle_2d` (no caller outside `scx-num`):
  - "`NoCircle` (the cause from `three_point_circle_2d`)" is false if the tolerance times the size overflows. Ends on a circle of radius 1.7e308 give
    `NoCircle(Unrepresentable)`, but `three_point_circle_2d` gives `Ok` for the same points.
  - "whose rounding is ... far under any such tolerance" is false for a flat arc: four ends exactly on one circle of radius 5.05e10, 5.5 units long, give `OffCircle` for
    the tolerance 1e-6. The bound of the centre is 7.9e-6 there.
- `math.rs`, plane frames (crate `plane_frames`). Only `orthonormal_frame` has a caller outside tests (`scx-surface`, `blend/rail/lune.rs`):
  - `orthonormal_frame`: "Errors: Non-finite coordinates" was false: X with (NaN, 0, 0) gave `Ok([X, Y])`. SCX #884, which is on `main`, repaired it.
    (1e-13, 0, 0) gives `NoDirection`.
  - `box_extent_along` gives a length in the frame of the body: the scale 2 on the unit cube gives 1, not 2. The doc comment says this now.
  - `plane_offset_square_to` moves the normal as a vector. With z stretched by 2, the normal (1,0,1) and the axis (1,0,2) give `Some(0.0)`, but the placed
    plane is not square to this axis. The true normal (2,0,1) gives `None`. A flat map gives `Some`, and an overflow gives `Some(inf)`.
    The doc comment says now that the map must keep angles, and that the offset can be not finite.
  - `rectangle_three_point`, not a square: a cursor on the base line gave a sliver in 12142 of 39204 integer cases, not `None`. SCX #884 repaired it.
  - `own_direction`: a uniform scale of 1.1e12 gives `ZeroAxis` for the axis X, also after #950, because `normalized` refuses the short vector. 1e-103 gave `NotFinite`; #950 repaired it.
  - `fit_aspect` refuses edges of 1e-7 that `rect_of_aspect` accepts. `offset_quad` gives infinite corners at z = 1e308 with the lift 1e308.
    `rect_of_aspect` refuses the finite edge (1e155, 0, 0).
- `Matrix::jacobi`: repaired on SCX `main` (#970). The old test `is_zero((h.abs() + g) - h.abs())` was true for each entry below about 1e-14, thus a
  5x5 matrix with entries below 1.7e-8 gave `Ok` with the values +-0.2476. The new test is `h.abs() + g == h.abs()`. For 3 rows and entries of at most
  2^437, `JacobiResult` now limits `A V - V D` and `VᵀV - I` without a condition on the rotations, and the solver always settles in its 50 sweeps
  (`converges`, `always_solved`). There is no limit for the error of an eigenvalue.
- `Matrix::eigen_system_jacobi` stops at the absolute limit 1e-12. Before SCX #1006, which is on `main`, `best_fit_plane` was thus wrong for points of the size 1e-6.
  Now `geom/fit.rs` of `scx-algo` enlarges a small matrix before the solver. `scx-forms-model` (`cage/projection.rs`) divides the points by their size first.
  `scx-nurbs-surface` (`fold/curved.rs`) uses the solver without such a step. `ALGO.md` has the cases for `geom/fit.rs`.
- `qp::dual_qp`. `scx-blend` (`planar_fill`) calls it. SCX #894 and #976 repaired the first two items or wrote them in the doc.
  - `Infeasible { proven: true }` for G=[1], g=[0] and the row 1e-15 y >= 1, which y = 1e15 meets. The doc says now what `proven` means: no `y` whose `|y_k|` add up to
    1 or less meets the rows exactly. This is proved without a condition on the roundings (`CertificateLaw`).
  - `Solved` could hold NaN (g=[NaN]) or -inf (G=[1e-300], g=[1e200], y >= 0), or a finite y that does not meet its row (G=[1], g=[1e200], 1e200 y >= 0).
    Now each number is finite, and each row passes the test of the code (`RowLaw`). The test adds a rounding limit to the slack, thus a row can miss by more than `tol`.
  - `Infeasible { proven: false }` for G=[1e14], g=[0], y >= 1, because the limit `NONE` is absolute. The rounding limit of `violation` ignores underflow.
- `jet/interval.rs`. `scx-nurbs` (`fit/within.rs`) and `scx-surface` (`gap.rs`) call the bounds:
  - `vector_bound_lipschitz` gives a finite bound that is too small if an end of `d1` is a NaN: f = [0, 1e300], d1 = [NaN, inf], h = 1 and ends of 0 give 2.5e-151.
    `Ivl::from(1e308) * Ivl::from(10.0)` is such an interval. The width is then a NaN, and `square` loses a NaN high end. With d1 = whole, the bound is inf.
  - `square([1, NaN])` and `norm` lose the NaN, and `chord` and `vector_bound` lose a NaN in `ends` (`f64::max`).
  - `vector_bound_kinked`: a kink that is a NaN counts as no kink. The doc comment permits jumps "at points inside the piece, by at most `kink`", but the bound is true
    only if `kink` limits the sum of the jumps: slopes -1, 0, 1 on a piece of length 2 with kink = 1 give 0.5, and |g| comes near to 1. The caller gives the
    largest jump of one station (`Screw::su_jump`), which is a few ulps.
  - `SurfaceJet`: for D >= 2, two jets with the same partials can be different for `==`.

- `taylor_model.rs` (each result still holds the function):
  - `sqrt_tm` gives a constant for some positive ranges too: 1 + 4t^2 with N = 5 gives [1, 2.24]. The model can be much wider than the constant:
    1 + 100t^2 with N = 3 gives the range [-1249, 51], and the constant is [1, 10.05]. Callers: `scx-bodyq` (`along.rs`) and `scx-make` (`circle_hull/support.rs`).
  - `mid_poly` gives [inf, inf] for the finite coefficient [1e308, 1.7e308], and ignores the remainder. Caller: `scx-weld` (`foot/bound.rs`).
  - `from_poly` puts the terms past N in the remainder, not the terms past `TM_DEG`. With N = 0, `constant` and `add_ivl` lose the number; no caller uses N = 0.
- `ring.rs`: `join` for `f64` compares bits, thus `join(0.0, -0.0)` is NaN, but the doc comment says "the same value".

- SCX issue #2215 reports four faults of this document: `angle_between`, `Vec2::ccw_angle_between`, `Extent3d::intersect_line`, and `meets_ray` with `ray_entry`.
- `vector3d.rs` and `vector2d.rs` (measured with the real Rust code; the exact statements that hold are in `proofs/vectors/specs`):
  - `is_zero`, "True when the length is below `tol`", is false for some values outside 2^-500 <= |tol| <= 2^510 (`specs/IsZero.antt`): the zero vector with 1e-170 and
    (1e200, 0, 0) with 1e300 give `false`. For `tol` = -1, a short vector gives `true`.
  - `angle_between` is wrong for long or very unlike vectors, because a product overflows: (1e78, 0, 0) and (1e78, 1e78, 0) give PI/2, and the angle is PI/4.
    The parallel vectors (1.4e154, 0, 0) and (0.9, 0, 0) also give PI/2. An infinite coordinate gives `Ok(NaN)`. Vectors of 1e-90 give `ZeroLength`.
  - `Vec2::ccw_angle_between`, "[0, 2 PI)": (1e4, 0) and (1e4, -3e-12) give 2 PI exactly. No caller outside tests.
  - `closer_than` is true for a NaN coordinate. Callers in `scx-algo` and `scx-surface`.
  - `length_any_order`: (3, 4, 0) times 2^600 gives inf, and times 2^-540 gives 0. Callers: `frame.rs` and `scx-surface` (`edit.rs`).
- `certified::quotient_error` is not an upper limit where a quotient or a product underflows. With u = 2^-1074, the error 0, w = 2 and the quotient 2u of 3u and 2,
  the bound is 0, but the exact quotient is 1.5u. `certified` proves the bound with 2^-1000 more, for `w_min - err` >= 2^-60.
  Callers: `scx-forms-clearance` (`target.rs`) and `scx-surface` (`pieces.rs`).

- `Rigid2::onto`: `point` does not always put `from` exactly on `to` for doubles: (1e20, 1) to (5, 5) gives (0, 0). The proved limit in each coordinate is 2^-52 times the
  sum of the sizes of the shift and of `to`.
- `tol.rs`. Only tests call the two functions:
  - `is_degenerate`: "true when `v` is shorter than `tol`" is false: the zero vector gives `false` for the tolerance 1e-170, and `true` for -1.
  - `map_to_1d`: a derivative that is a NaN gives a NaN, and the tolerance 1e300 with the derivative 1e-12 gives infinity.
- `are_perpendicular` has the faults of `angle_between` for long or very unlike vectors.
- `Extent3d::cone_bound_to`: the cone does not always hold each direction. From the point 0, the box (8e153, -8e153, 0) to (2.4e154, 8e153, 0) gives the angle 0.0, but a corner is at
  45 degrees. By rounding, the box (9, -43, 0) to (19, -5, 0) gives an angle one ulp below pi/4, and its corner (19, -5, 0) is at exactly pi/4.
- `line::in_range` is not sufficient for `angle_between`, which also squares the dot product. `segment_point_angle_to_perp` for the line 0 to (s, 0, 0) and the
  point (2s, s, 0) gives 0.0 for s = 1e78, 1e100 and 1e153, but pi/4 for 1e77 and 1e160. A line of 1e150 with a gap of 1e160 gives (NaN, NaN). Only tests call it.
- `certified::scaled`: the bound is too small by the relative part 1.85e-17 for some products of size 2^-970 or less (`gamma(1) * |value|` is subnormal).

- `Affine::inverse`, the text of SCX #950 that is on `main`:
  - The verdict `Yes` of `is_regular(0.0)` gives only that the exact determinant is more than `7/5 * 2^-53` of the sum of the sizes of its terms (`regular_far`).
    Thus the entries of the inverse of a nearly flat map can be wrong. For a map with 3.25 * 2^-53, an entry is 2840538377041969, and the exact value is
    3336981398829468: 15 % less. A map with an error of about 23 % is known. The doc comment makes no promise about the error.
  - The inverse keeps the bits of plain doubles if the exact result of each operation is 0 or normal (`same_rows`). The doc comment says this since SCX #2063. It is
    false if only the rounded numbers are: the axes (1e-100, 0, 0), (1e-170, 1, 0), (0, 1e-170, 1).
- `square_vectors`: an infinite entry can give `true`, for example (inf, 0, 0) and (1, 1, 1). The laws are for finite vectors, and the doc comment asks for finite entries since SCX #2063.
- `Frame::transformed`, "`None` when the image is not finite", is false for the images of the axes (SCX `110c9fc9a5`, `specs/ImageCases.antt`):
  - The map with the columns (1.7e308, 0.5, 0), (1.7e308, -0.5, 0), (0, 0, 1) gives a frame for a frame turned by 45 degrees, and the image of z is infinite.
  - `f64::MAX` times the identity gives the same frame for x = (1, 0, -1e-17) and z = (1e-17, 0, 1.0000000000000002).
  - True is: an infinite image of the origin gives `None` (`infinite_origin_none`).
  The older examples are repaired by #1026. They were measured again with the landed code: the similarity [[3k,-4k,0],[4k,3k,0],[0,0,5k]] on `WORLD` gives a frame for each k = 2^e
  from e = -1074 to 1021, a scale 2^e of the frame with z (1,2,3) and the hint (1,0,0.5) keeps the axes to the bit from e = -1074 to 1023, and the shear X to (k,0,0),
  Y to (0,k,0), Z to (k,0,k) gives a frame for each k = 2^e from e = -1074 to 1023.
- `Frame::half_turn_about_x`, "the negated y to the bit": `WORLD` gives (+0,-1,+0), and the negated y is (-0,-1,-0). `Frame::turned`, "z kept": only up to rounding.

### `triangle_point_distance_2d` (`line.rs`)
The doc says that the function gives the distance to the triangle. This is false for very small and very large numbers:
- The square of a side overflows from about 1e154. The point (1e154, -1) at the triangle (0, 0), (1.5e154, 0), (0, 1.5e154) gets 5e153. The correct distance is 1.
- When all three distances are NaN, the answer is infinity, also for a point in the triangle: (0, 0) in (-1e155, -1e155), (1e155, -1e155), (0, 1e155).
- A point with a NaN gets infinity. A corner with a NaN is passed over.
- Below about 1e-162 a point outside can get 0.

`near_conic` of `scx-planar` can get this infinity from a finite conic at 1e155. It then says that a point on the curve is not near.
Proved: the test for "inside" (exact numbers, and doubles of 2^500 at most), and that the result is the least distance and never a NaN.
Open: the error of an answer that is not 0.

## Contracts that say less than they seem to (audit of 2026-12-27)
The check: try to prove the contract for a wrong implementation. The main laws of all crates of `scx-num` have content. These contracts accept a wrong implementation:
- Always `None`, now repaired: `triangular_factor` (`none_refused` in `dense/specs/Witness.antt`) and `affine_solutions` (`nothing_refused`, for each sound input whose
  equations are met, whose solutions stay in the limit with 8 bytes for a double, and whose numbers are finite). `Vec3::<Ivl>::unit` is repaired too: `NoUnitBox`
  has the bits of the length, and `box_is_bounded` in `placement_chain` refuses `None` for each vector up to 2^497 with a unit vector.
- Always an error: `dual_qp` (`Infeasible { proven: false }`) and `sv_decompose` (`Exhausted`). Five functions of `ordered_solve` accept always `Allocation`, because an
  allocation can fail at each time. `ordered_solve/specs/Results.antt` says what each other result means.
- The full line as the result: repaired in `taylor` (the product, `sqrt_tm`, `recip`, `/`, `from_poly` and `from_points`: the contracts fix the case,
  the coefficients and how the remainder is made; `specs/Witness.antt` refuses the full line for small examples) and for `sqrt` of `Ivl` in `series` (`RootEnds`).
  No contract of `taylor` or `series` limits the width of a result. Laws limit it for `TmN::from_cubic_bernstein` (`CubicWidth`): for four control intervals with finite ends
  from -M to M, M at most 2^990, each coefficient is at most `6e-15 M + 6e-300` wider than 3/8 of the sum of the four widths. For M from 1 to 2^800, the remainder is
  within -5.1 M and 5.1 M, and it is zero for N >= 4. `Trig::sin_cos` for `Ivl` in `trig` has a limit in its contract: for finite ends in order that are at most `M` in size, the sine
  and the cosine are finite, in order, and at most `(1 + M) / 2^48` wider than the argument. The law refuses [-1, 1] for each point whose size is less than 2^49 - 1.
  `atan2` has a limit too (`TurnLimits`): for a finite box that is in order and does not meet the cut, `L * (width - 2^-46)` is at most the sum of the widths of `x`
  and `y`, where `L` is a lower limit of the distance from the origin. `atan` is at most `2^-46` wider than its argument. `acos_s` and `sin_cos_s` for `Ivl` in `trig` had this too and are repaired: inside the range the ends are
  those that `wide` makes from the two function values, finite and from -1 to 4 or from -1 to 2 (`ArcLimits`, `QuarterLimits`). So is `exact_radius_nearest` in `arcs2d`, where the tries were not connected to the code.
- Only the safe direction is proved: `can_meet_ray` accepts always `true`, and `separation_lower` accepts always 0 (`extents`).
- `wrap` (`ranges`): `wrapped_everywhere` fixes the place for each finite value, with no limit on the number of periods. No law says that the parts of `intersect_periodic` are whole periods from
  the second interval.
- The source of the first group was `errors`. `fits` and `try_filled` name the size of `T` now; `try_reserve_total` does not.

## Functions with no proof that they end

`Transform::approx_eq` and `Transform::mirrored`: `Flatten` over an array of arrays has no end in Rattle.

`SurfaceJet::iter`: the contract is for each list of items that ends with `None`.

`Debts::{iter, lead, basis}`, `SeveralDebts::new`, `Basis::{owed, deferred, decided, owes, lead, join}`, `Recorded::{stated, larger_covers, beyond, tells}`,
`Stamp::join` and `Proofs::accepts` of `cert`. The cause is `core::iter::FromFn`, which has no `remaining` in Rattle.

## Open parts

- `NurbsSurface::parts`, `point_over` and `point_less` of `scx-nurbs-surface` (crates `nurbs_parts`, `nurbs_parts_jets`, `basis_over` and `knots`): proved for intervals, `Jet2` and `D1<Ivl>`, with no
  limit of size, for the text of SCX #2340, which is on `main`. For a finite range that is not one point, a piece holds the place of `home` for each double of the range, and each exact copy that is not within a rounding of an end of the domain
  (`parts_hold` in `Final.antt`; `copy_lost` is a lost copy at an end). `point_over` holds the surface at these places, or it is the whole line (`point_over_doubles`, `point_over_reals`). On `main` before
  #2340, `parts` could miss a place in three ways: on a span shorter than the rounding of `home`, for a range from the last knot, and for a range that ends between the last knot and the rounded `a + p`.
  Open: that the derivatives of the rules are the limit derivatives of the spline, and that `point_over` for `f64` has the bits of `point`.
- `Vec2::is_zero` and `Vec3::is_zero` (`vectors`): the answer agrees with the exact length against `|tol|`, with a relative margin of 7/4 (plane) and 9/4 (space) of 2^-53, for
  2^-500 <= |tol| <= 2^510. A true answer gives finite components for each `tol`. There is no law outside this range, but examples of wrong answers.
- `scaled_zero` of a box (`extents`): the result is finite and within 13/4 of 2^-53 (relative) of `1e-12 (1 + M)`, where `M` is the largest size of a coordinate.
- `SurfaceJet::iter` (`jet_surface`): the items are exactly the places `i + j <= D`, each one time, in the order of `from_fn`, with the value that `get` gives. Open: that the walk ends.
- `ranges`: each function of `extent1d.rs` and `domain.rs` has a copy (`Reach::covering` and `UvDomain::working` in `extents`). Laws on exact numbers: `turned_back` holds each value moved by whole periods (`turned_back_holds`).
  `turns` keeps its promise for at most 2^51 periods (`turns_found`). `wrapped` holds each finite range, with an explicit margin at the high end (`wrapped_holds`). The end of a negated
  period is finite for each base but `-f64::MAX` (`negated_exactly`). Limits that the doc comments name now: for t = 1e18 and `TURN`, `turns` is more
  than 13 periods out (`turns_far`). SCX #1011 repaired `wrapped` for a range that is too far out. An end of `turned_back` is not always exact where
  the difference is a double (`moved_example`). In `tol.rs`, the functions of `Length`, `Resolution`,
  `Accuracy` and `ParamTol` have a copy in `tolerances`.
- `extents`: each function of `extent2d.rs` and `extent3d.rs` has a copy. Many contracts are formulas on doubles. A law on the numbers is proved for
  `separation_lower`, `can_meet_ray`, `intersect`, `contains_point`, `is_contained_by`, `overlaps`, `evaluate`, `cone_bound_to` (`cone_holds`, with explicit error terms),
  `planes` (`planes_are_box`), `distance_to_plane` (`plane_nearest`, on computed distances) and `radius_upper` (`above`). Also proved on exact
  numbers, with conditions: `ray_entry` and `meets_ray` (`SeesAll`, `NotPast`), `intersect_line` (`LineMeans`) and `Reach::covering` (`CoversBox`). `radius_upper` is a
  number for each input, and it is finite for coordinates up to 2^1017. `norm3_upper` is finite for sizes up to 2^1019. Open: how much too small the answer of
  `ray_entry` can be, `Through` on a slow axis, the exact limit for a finite `norm3_upper`, and a law for `None` of `covering`.
- `Similarity2::preimage`: the doc comment also names answers "within a quarter" of the end of the range. Only the case of a gap that is not finite is proved.
- `rational`: `scale_by_pow2` is exact in the normal range. Below it, the error is at most 3/4 of 2^-1074, and the result is the nearest double for
  `exp >= -1022`, or for `abs(x) >= 1` and `exp >= -2044`. In other cases the code can round two times, as its doc comment says: 1.375 * 2^-51 with -1023
  gives 2 units, and 1 unit is the nearest.
- `rational`: `to_f64_approx` has a relative error of at most 3/2^53 + 1/2^63 + 1/2^100 in the normal range. A quotient with 3.00097 * 2^-53 is known.
- `rational`: an operation refuses only for a number of 2^128 or more, or for a power of two at the end of `i32` (`LargeProduct`, `LargeQuotient`, `LargeSum`,
  `LargeCross`). `try_div` refuses each divisor with `exp2 = i32::MIN`, also when the quotient is 1.
- `series`: calls of `InvSqrtSeries::update` by rising degree give the coefficients of `inv_sqrt`, bit for bit on `f64` (`calls_on_doubles`). On `Ivl` they
  hold one real series with y * y * x = 1 (`calls_enclose`). Open: bit equality on `Ivl`.
- `certified.rs`: `affine` still has its own copy of the parts that it uses; it can use the crate `certified`. (`Verdict` of `placement_chain` is another type.)
  `scaled` holds the exact product from the size 2^-968 (`scaled_holds`). It is open between 2^-970 and 2^-968, and false for some smaller products.
- `Affine::inverse`: `Some` occurs exactly where the verdict is `Yes` and all calculated entries are finite (`inverse_exact`). With `u = 2^-53`, `P` for the sum of
  the sizes of the terms of the determinant `D`, `M` for that of the cofactor, and the exact entry `x`, each entry `r` has
  `|r - x| |D| <= 6 u P |r| + 5 u M + 2^-1074 P` (`inverse_limit`). The translation has such a limit (`shift_limit`). Open: the largest true constant in place of `7/5`.
- `square_vectors`: for finite vectors, `true` gives `|p.p - q.q| <= 36 u (p.p + q.q)` and `|p.q| <= 34 u (p.p + q.q)`. Differences of at most `28 u` and `30 u` give
  `true`.
- `affine`: open are `apply` of a product against two calls of `apply`, and `to_world` after `to_local` with rounding.
- `ranges`: open are the place of the result of `wrap` above 2^50 periods, and where the period is not the rounded length. Both are false in general for the code on `main`.
  `residue` has its place for each number of periods (`residue_place`) and is always in the interval (`residue_held`).
- `sv_decompose`: the text is that of #950, which is on SCX `main`. The contract has all steps from the matrix to `U`, `w` and `V`. On exact numbers they give
  `A = U diag(w) V^T` with orthonormal columns if each value converged (`factors_law`). Open: the rounding errors and the convergence.
- `ordered_solve`: `specs/Halves.antt` says which entries each storage reads: `Band` reads the upper half, `Dense` reads the lower half, and `BlockNormal` reads a set that depends
  on the owners. `BlockNormal` does not read an entry with a shared row and an inner column. `OneOfTwo` proves that no storage loses an entry of a caller who adds both halves.
- `ordered_solve`: `Band` and `Dense` refuse the same entries (`Marks.antt`). An entry of 0 outside
  the matrix does not set the mark of `BlockNormal` (SCX #1070). `MarkLaw` includes this storage: the mark is true exactly when a call had a value other than 0 (a NaN counts)
  outside the matrix, and then each result is `InvalidShape`. If the mark is false and the right side has the correct length, the solve does not give `InvalidShape`. Open: that they have a solution for the same matrices, as the doc comment of `Dense`
  says; 2,000,000 random cases show no difference. `places_law` gives the places of the coordinates in a patch, and `whole_law` says on exact numbers that the answer of `BlockNormal::solve`
  solves the full system. Open: a limit for the rounding, and an example that fulfils all conditions of `whole_law`. The law asks that the caller adds both
  halves of the matrix, as the doc comment of `Normal::add` does; `scx-make` (`patch/iso.rs`) does this. `Normal::solve` has no law for the whole call.
- `arcs2d`, filters: `tangent_arc_filtered` is within its bounds for all finite inputs (`TangentSafe`). `circle_filtered` and `bisector_filtered` are within
  their bounds if each coordinate is zero, or at least 2^-917 in size (`CentreInput`, `CircleFilter.circle_input`, `BisectorInput`). For the bisector, only the
  coordinates of the two ends need this. Open: smaller coordinates that are not zero, in the second tries. A test of 357173 answers found no error above its bound.
- `arcs2d`, exact paths and radius paths: each answer is within its bound of the exact value (`Once`, `ExactLaws`, `SweepAngle`, `SweepLaws`, `RadiusSafe`,
  `RadiusLaws`, `UnitLaws`). `third_by_radius_filtered` selects the strictly nearest exact middle (`RadiusChoice`). `third_by_radius_exact` selects a middle that
  is almost the nearest: for each run of its contract, the exact distance from the hint to the selected middle is at most the distance to each other middle whose
  try has a point and a finite computed distance, plus `extra` (`RadiusNearest`, on the tries of `Run`; example in `Witness`). It says nothing on the other tries.
  For a sweep, the exact value is the one for a tangent within `tan_error` of the computed tangent.
- `arcs2d`, false promises of `third_by_radius_exact` (repeated with the real Rust code), with inputs s, e, h, r:
  - "The first on a tie": (-5,-2), (0,-5), (-20,7), 10 gives the third middle, not the second.
  - "The nearest", when the distances overflow: (1e308,1), (1e308,-1), (-1.2e308,0), 1e307 gives a farther middle.
  - "The nearest", when the nearest middle is not representable: (1.7e308,1), (1.7e308,-1), (1.79e308,0), 5e306 gives another middle, not `Unrepresentable`.
  - The bound can be too small below 2^-1023. In units of 2^-1074, (1,0), (1,4), (40,-40), 3 give (4,2) with the bound 2; the nearest exact middle is 2.236
    units away. The bound is correct if a coordinate of the answer is above 2^-1023 in size, or if the exact distance from the middle of the chord is at least
    2^-1024 + 2^-1073. With no condition, the error is at most the bound plus 2^-1073.
- `dense`: the contracts give each number as a formula, and the laws on exact numbers say that these formulas solve the systems. Open: the rounding,
  a limit for the miss in the scale of `A`, and that the `tolerance` test of `least_squares` gives a triangle with no zero corner.
  The laws of `least_squares` and `triangular_factor` ask that each square root is exact.
- `regularized`: `normal_law` and `least_law` say on exact numbers that the answer solves the damped normal equations and is the least one. They ask that each
  square root is exact and that no pivot is zero. The rounding has no limit.
- `affine_fit`: which pair `farthest` takes when a distance is a NaN is open. The contracts of `rigid` and `between` hold for each choice.
- `jet`: the laws of analysis are proved for `chord`, `vector_bound`, `vector_bound_kinked` and `vector_bound_lipschitz` (`*_of_curve`). For a kinked curve, `kink` must
  limit the sum of the jumps. `SurfaceJet::map` does not promise that it drops `f`.
- Two changes of `scx-num` that these proofs have are not on SCX `main`: the faster `predicates.rs` (SCX PR #877, a draft) and the text of `Expansion::pow2`. `ALGO.md` has the details.
- `Affine::is_regular`: `Yes` and `No` are proved on the exact entries of the map (`regular_yes`, `regular_no`, `specs/RegularMap.antt`), for each finite map and
  each finite ratio from 0 on. The scale is an exact power of two (`specs/ScaleExact.antt`). An entry that the scale flushes to 0 has room in the term of 256 units.
- `Frame::turned` always gives a frame for a finite angle, a finite origin, and axes `x` and `z` within 2^-7 of unit and of square (`turn_exists`). Open: a bound
  between the old and the new z axis.
- `Frame::transformed` gives a frame with the right sense for each map that fulfils `IsFull a k` (`image_exists`): the largest entry is at least 2^-900, the images are
  finite, and the exact determinant is at least 2^-12 of the cube of the largest entry. For a similarity, this is each scale from 2^-900 whose images are finite. Open: smaller
  entries, and flatter maps (`transformed_there` gives a frame for some of them, but not the sense).
- `Affine::about`, branch with the factor 0.125: finite and within 3/2^50 * M + 2^-960 of the exact translation, if this is at most 2^1023 and the entries are at
  most 1 + 2^-40 (`about_lands`). Open: larger entries.
- `plane_frames`: `rectangle_corner` has no law on exact numbers. The contracts of `orthonormal_frame` and `centroid_and_mean_radius` do not name all parts of the error.
- `qp`: the contract of `run` gives each step on doubles (`path`). On exact numbers, the same steps keep `J' G J = I`, `J' N = [R; 0]` and `G y + g = N u` with
  `u >= 0`. If all rows hold at the end, `y` is the minimum (`ReadingLaw`). Conditions: exact roots, `tol` 0, and only a zero pivot is not usable. Open: the contracts of
  `solve` and `dual_qp` do not carry the steps, there is no bound on the error of the doubles, the steps say nothing for `Infeasible`, and there is no proof that the
  method ends before the step limit or that `SectorRows` (`scx-blend`) meets the conditions of the trait.
- SCX PR #884 is on `main`, and `plane_frames` follows it: the side is the exact sign, a cursor on the line gives no rectangle, and `height * length` is within `2^-28` of the exact cross product. The doc of `HEIGHT_KEPT` says "some `2^-30`" for one branch; the proof gives `2^-29`. A height can round to 0 for a cursor that is not on the line: `a = (0, 0)`, `b = (1, 5e-324)`, `h = (0.25, 0)`.
