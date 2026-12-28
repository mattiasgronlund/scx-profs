# Proofs for the rest of `scx-num`: state

Coverage at `15d2deb`: 1515 of the 1603 functions outside `fmath` (94.5 %), and 94.6 % of the lines.

"The text agrees" means that `compare.py` finds no difference at `03e41a6`. A crate can have functions that no rule of the tool accepts:
its `unit.py` names each of them with the cause (for example 17 functions of `series` and 6 of `matrix`).

Base: `bbe0380` of `algo-proofs`. The numbers are code lines in function bodies, without comments and tests.
`line` and the first part of `matrix` belong to the work on `scx-algo`.

| Module | Functions | Lines | Lane | State |
|---|---|---|---|---|
| `rational.rs` | 53 | 639 | rational | proved; the text agrees |
| `units.rs` | 22 | 69 | cert | proved; the text agrees |
| `invert.rs` | 4 | 16 | cert | proved; the text agrees |
| `cert.rs` | 22 | 130 | cert | proved; the text agrees |
| `cert/owed.rs` | 0 | 0 | cert | proved; the text agrees |
| `cert/debts.rs` | 13 | 87 | cert | proved; the text agrees |
| `cert/fork.rs` | 37 | 253 | cert | proved; the text agrees |
| `small_matrix.rs` | 8 | 124 | small | proved; the text agrees |
| `polygon.rs` | 3 | 26 | small | proved; the text agrees |
| `exact_sum.rs` | 6 | 26 | small | proved; the text agrees |
| `series.rs` | 43 | 340 | series | proved; bit equality of `update` with `inv_sqrt` is open on `Ivl`; the text agrees |
| `transform.rs` | 32 | 224 | place | proved; the text agrees |
| `motion2.rs` | 21 | 129 | motion | proved, with `onto`; the text agrees |
| `motion3.rs` | 7 | 112 | motion | proved; the text agrees |
| `mesh_edit.rs` | 8 | 56 | motion | proved; the text agrees |
| `math.rs` | 123 | 1597 | arcs, affine, plane | the arc filters are proved (crate `arcs2d`); `Affine` is proved, with open parts in `recentred_pair`; the 17 other functions for circles and arcs are proved; lines 875 to 1326, `rad_to_deg` and `det3` are proved (crate `plane_frames`) in the text of SCX PR #884; `compare.py` needs a rule for `(1u64 << 20) as f64` in the constant `HEIGHT_KEPT` |
| `periodic_extent1d.rs` | 20 | 295 | place | proved; the text agrees |
| `affine_fit.rs` | 12 | 154 | fits, normal2 | proved; the place of a NaN distance in the order is open; the text agrees |
| `regularized.rs` | 5 | 127 | solve | proved on doubles; the text agrees |
| `ordered_solve.rs` | 20 | 447 | ordered, normal2, ordered2 | proved for the text of #899, with a law on exact numbers for the full answer of `BlockNormal::solve` and a law for the mark `outside`; the text agrees (19 functions; `Display` has no copy) |
| `dense.rs` | 8 | 168 | solve, dense2, dense4 | proved for the text of #899, with laws on exact numbers; the text of 6 functions agrees; `affine_solutions` and `triangular_factor` were compared by reading only |
| `banded.rs` | 5 | 124 | solve | proved; the text agrees |
| `qp.rs` | 17 | 388 | qp | proved, with laws on exact numbers for the start; no promise that the answer is the minimum; the text agrees |
| `jet/interval.rs` | 29 | 158 | jet | proved, with laws of analysis; the text agrees |
| `jet/surface.rs`, `jet/curve.rs` | 7 | 48 | jet | proved (crate `jet_surface`); the text agrees but for `SurfaceJet::iter` |
| `union_find.rs` (new on SCX `main`, `d9d18e1004`) | 2 | 18 | fits | proved; the source is on SCX `main` `d9d18e1004`, and `compare.py` must read it there |
| `matrix.rs` | 33 | 795 | svd | proved, but `sv_decompose` has no promise on the product `U W V^T`; the text agrees |

The crates `tolerances` (`tol.rs`) and `errors` (`error.rs`) are complete but for the texts for people. `sin_cos_terms`, `exact_product` and
`less_product` are proved in the crates `fmath_terms` and `eft_products`, and `round_or` and `unit2` in `fmath_unit`. `Rigid2::onto` uses `fmath_unit`.

Complete, but not merged here, because the SCX text is not on SCX `main` yet:

| Branch | Commit | SCX pull request |
|---|---|---|
| `num-crossing`, `num-land1` | merged | #898 is on `main` (`b7851c5d88`): `mesh_edit`, `eft`, `polygon` and `periodic_extent1d` are here since 2026-12-27. The `qp` part of `num-land1` (`cc328390`, `f9ba564e`) waits for #894: take it with `num-qp3` |
| `num-dense4` | `34aa7ce1` | complete for the text of #899 that landed; the base is `algo-land901` (`2c0e8acb`); the scx-algo session merges it. `num-dense3` is obsolete |
| `num-ordered2` | `a2fb7c66` | complete for the text of #899 (`ordered_solve`), the same base; the scx-algo session merges it |
| `num-axis1` | see its last merge | complete: `Affine::axis_lengths` of #899, on top of `num-dense4`; the scx-algo session merges it |
| `num-knots1` | `30823593` | complete: `KnotVector::new`, `span`, `span_of` and `pieces`; the units stay `unit_pending.py` until `compare.py` can read `scx-nurbs` |
| `num-parts1` | in work | `NurbsSurface::parts` of the SCX branch `num-parts-home` (`e9999d01f2`, on top of #1011): a range also holds the places that `home` gives |
| `num-inv950` | `a67dd51c` | #950 (`Affine::inverse`). The maintainers replace the scaled rows and columns: plain doubles for entries from 2^-128 to 2^128, exponents without a limit for all others. This branch does not agree with that text: a new lane starts at the landing, and only the first part can use this proof |
| `num-svd950` | `b7bdb7a4` | #950 (`sv_decompose`) |
| `num-jacobi4` | `60f5dc5c` | #970 (`Matrix::jacobi`; contains `num-jacobi3`) |
| `num-qp3` | `05b15131` | #976, on top of #894 (`dual_qp`; contains `num-qp2` and `num-land1`). The maintainers add more corrections: move it to the landed text |
| `num-wrap` | `682d9041` | #997 (`Extent1d::periodic_wrap`; changes `ranges` and `local_solve1d`) |
| `num-frames3` | `707b92c1` | #1026 (`Frame::transformed` at each scale; contains `num-frame-small`); small conflicts in `affine` `Lib.antt` and `unit.py` |
| `num-spans2` | `efb75e00` | #1011 (`ParamDomain::wrapped`; contains `num-wrap`, so it needs #997 too) |
| `num-cert-cut` | `3d6a59f8` | on SCX `main`; merge it when the SCX branch `algo-proofs` moves |

 All of `frame.rs` is proved in the crate `affine`. `cone_bound_to`,
`same`, `count_u8`, `count_str` and the rest of `line.rs` (crate `line_rest`) are proved.

`num-proofs` contains `main` up to `807fe9f`. A new crate with its own copy of `two_prod` or `two_prod_err` needs an entry in `fmath_links`, or
`compare.py` stops with an error.

`ring.rs`, `trig.rs` and `taylor_model.rs` are complete, with `GnScalar for TmN`. The texts agree, but for `<f64 as Trig>::sqrt`, which needs a rule of
`compare.py` (in work by the `scx-algo` session). `Ring::lift` has a second promise, the ghost `lifted`: which value it gives.

`vector2d.rs` and `vector3d.rs` are complete (180 functions with the parts of `math.rs` and `tol.rs`), and the texts agree.
`certified.rs` is complete (crate `certified`, 18 functions), and the text agrees.

The SCX issue https://github.com/tangency-labs/scx/issues/878 is about `Affine::inverse`, `rotate_vec_about_axis` and `sv_decompose`. The SCX pull request
https://github.com/tangency-labs/scx/pull/950 corrects the three, and `own_direction`. The proofs of the four functions must follow when it is on `main`.

## Differences between doc comments and code

- `polygon::signed_area`: "0 for fewer than three points" is false. The point (1e200, 1e200) alone gives NaN, and the empty ring gives -0.0.
- `small_matrix::inverse_3x3`: the error comes for |det| <= 1e-12, not only for a zero determinant: diag(1e-5, 1e-5, 1e-5) gives an error.
- `exact_sum::divided_by`: "within one unit in the last place" is proved only when the last term of the exact sum is not too large against the
  total (`Firm n`; the size of the error grows with n). There is no condition on the divisor. No counterexample in the Rust code is known.
- `Affine::eased_towards`: "this map up to 0" is false for a mirrored placement. `is_rigid` accepts a mirror, and the part 0 of a mirror gives the identity.
- `Affine::turned_about_line` gives `true` for a mirror through the axis, which is not a turn.
- `mesh_edit::crossing`: "`None` for a point not finite" is false: [1, 2, 3] to [inf, 6, 3] gives [0, 2, 3]. An overflow of the difference also
  gives a wrong point: [-1e308, 2, 3] to [1e308, 6, 3] gives [0, 2, 3], and the exact point is [0, 4, 3].
- `Rigid2`: "finite by construction" is false for `then`, `shifted` and `inverse` near the end of the range. `shifted` and `then` can differ in the
  sign of a zero, so "to the bit" is false.
- `Resolution::net_goal`: a zone of 5e-324 gives the goal 0 (calculated with doubles in Python).
- `BigUint::div_exact`: "`None` if it is even or does not divide `self`" is false: 4 / 2 gives 2, 0 / 2^128 gives 0, and 2^129 / 2^128 gives `None`.
  The function is private and its callers use odd divisors.
- `Transform::scaled` does not scale about `center`: the centre goes to the displacement. A test in the Rust code fixes this value.
- `Transform::then` is not the composition on points when column 3 is not (0, 0, 0, 1). `inverted` refuses a uniform scale of 1e-4, and it gives
  `Ok` for a NaN map.
- `PeriodicExtent1d::add_interval`: [0.5, 0.1] with 0.9 to 0.5 gives the one point 0.5, but the union is the full circle. The report of the lane
  `place` has 12 more cases; the laws in `proofs/periodic_extent1d` name the conditions. Only comparison tests call these two modules.
- `InvSqrtSeries::update` asks that `x` holds the lower coefficients. It also needs that the lower coefficients are computed before or in the same
  call: x = 1 + 2s with the order 2 before the order 1 gives 1, -1, 0, and the correct series is 1, -1, 3/2. Only tests call it.
- `Affine::inverse` gives `Some` with a map that is not finite for a uniform scale of 1e-103, and entries of 0 for 1e103: the test of `is_regular` scales
  the entries, and the determinant after it does not.
- `Vec3::rotate_vec_about_axis`: "`axis` need not be unit length" is false for a very short or a very long axis. A quarter turn of Y about
  (1e-13, 0, 0) gives (-1, 0, 0), the turn about Z. A quarter turn of X about (0, 0, 1e155) gives (6e-17, 0, 0), not (0, 1, 0).
- `Matrix::sv_decompose` gives a wrong decomposition with `Ok`. For [[0,1,0],[0,1,1],[0,0,0]] the values are 0, 1.785 and 0.560, and `U W V^T` is
  wrong by 0.207. 416 of the 729 matrices 3x3 with a zero first column and entries -1, 0, 1 are wrong. The cancellation step has no
  `rv1[i1] = c * rv1[i1]`. A finite input can also give `IndexOutside` ([[1e308],[1e308]]), a value of NaN, or a negative value (at 1e153). Only tests call it.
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
- `union_find`: `join` joins nothing if a root is outside the slice. "changes no set and no root" (`root`) is false on a cycle.
- `Extent3d::max_distance_squared` is the square of the diagonal of the union, not "the largest squared distance": 2.0 for 1.25. It is an upper bound.
- `Extent1d::periodic_wrap`: the result can be outside the interval for a value of about 2^52 periods or more, and NaN if the length overflows.
- `Extent3d::sphere_bound`: the sphere can fail to hold the box. [1+e, 1+2e]^3 with e = 2^-52 gives the radius 0 at the upper corner, and
  [0, 1e-170]^3 gives the radius 0.
- `Extent3d::is_point_on_boundary`: "within `tol` of a side" is false. Box 0..100 and (0, 1e6, 50) give `true`, because only the plane of the side counts.
  `scx-algo/src/hash_table.rs` calls it with a point and its voxel.
  `Extent2d` has the correct test. `Extent3d::contains_point` gives `true` for (NaN, NaN, NaN), and for each point with a NaN tolerance.
- `Extent1d::intersect_periodic` loses common values, also for small numbers: [0, 1] and [-0.5, 3.6] with the period 2 give no interval, but [0, 1] is common.
  [0, 1] and [0.5, 2.5] with the period 1 give only [0.5, 0.5]. It loses values if `other` is longer than the period, or if `self` is ([0, 3] and [0.5, 1],
  period 2, gives no [2.5, 3]). Only tests call it.
- `Extent1d::contains_periodic_value`: 1e17 with the period 2 is not in [0, 1], but the exact 0 is. `scx-boolean` and `scx-local` call it with angles, where this cannot
  occur. For an interval longer than the period, the distance to the maximum can be below -period. Then the `bool` of `is_value_on_periodic_boundary` can also be
  wrong: for [-0.5, 0.125], the value -0.375 and the period 0.5, the result is `(false, 0.125)`, but -0.375 is 0.125 - 0.5. No clause says what `contained: false` means, and the contract
  of `are_disjoint_periodic` is only the formula of the code.
- `ParamDomain::negated`: "exact" is false by a rounding (the end is a rounded sum). `turned_back` with a period of 5e-324, `turned_to`, `turns` and `wrapped` are wrong for
  extreme periods. The report of the lane `ext1` has each case.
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
  are wrong only for extreme sizes (squares or lengths that underflow or overflow). The report of the lane `ext3` has each case.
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
  `less_product(0, 2^-500, 2^-500)` gives (-2^-1000, 2^-1022). The enclosure is correct for all doubles.
- `eft::exact_product` gives `true` for (inf, 0, 0) and (NaN, 0, 0), and `false` for the exact product (0, 1, 0). For finite factors, `true` is correct.
- `fmath::sin_cos_terms` gives finite numbers without a meaning for an infinite `x` or NaN; its doc comment asks for a finite `x`.
- `Affine::axis_lengths`: #899 repaired the squares that underflow or overflow, and the bound is proved at each scale (`specs/AxisLengths.antt`,
  `specs/AxisPromises.antt`). "A length past `f64::MAX` is infinite" is true only within the same `gamma_4`: the image (0x1.3648511eb034fp+1022,
  0x1.6aea5a0a056f1p+1019, 0x1.e766e99ac3499p+1023) has an exact length that rounds to infinity, and the answer is `f64::MAX`. The opposite case exists too.
  `Affine::transformed_box` gives `None` also for infinite entries and for an overflow, and `Affine::apply_axis` refuses the finite direction (1e200, 1e200, 0).
- `Vec3::rotate_vec_about_axis` gives the vector back without a turn if its part square to the axis is shorter than 1e-12: (1e-13, 0, 0) about Z by 90 degrees
  stays (1e-13, 0, 0). The doc comment does not say this. The absolute error is at most 2e-12.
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
  - `orthonormal_frame`: "Errors: Non-finite coordinates" is false: X with (NaN, 0, 0) gives `Ok([X, Y])`. (1e-13, 0, 0) gives `NoDirection`.
  - `box_extent_along`: "how far the box reaches" is false for a map that does not keep lengths: the scale 2 on the unit cube gives 1, not 2.
  - `plane_offset_square_to` moves the normal as a vector. With z stretched by 2, the normal (1,0,1) and the axis (1,0,2) give `Some(0.0)`, but the placed
    plane is not square to this axis. The true normal (2,0,1) gives `None`. A flat map gives `Some`, and an overflow gives `Some(inf)`.
  - `rectangle_three_point`, not a square: a cursor on the base line gives a sliver in 12142 of 39204 integer cases, not `None`.
  - `own_direction`: a uniform scale of 1.1e12 gives `ZeroAxis` for the axis X, and 1e-103 gives `NotFinite`.
  - `fit_aspect` refuses edges of 1e-7 that `rect_of_aspect` accepts. `offset_quad` gives infinite corners at z = 1e308 with the lift 1e308.
    `rect_of_aspect` refuses the finite edge (1e155, 0, 0).
- `Matrix::jacobi` (repeated with the real Rust code): `is_zero((h.abs() + g) - h.abs())` is true for each entry below about 1e-14, thus `t = x / h` can be very large. A 5x5
  matrix with entries below 1.7e-8 (the block [[2e-12, 1e-14], [1e-14, 2.0000000000000004e-12]] and a 3x3 block that needs four sweeps) gives `Ok` with the values
  +-0.2476. For 3 rows the accuracy is proved (`JacobiResult`) with the condition `Gentle`, which is proved for at most three sweeps. No bad case with 3 rows is known.
- `Matrix::eigen_system_jacobi` (found by the `scx-algo` session) stops at the absolute limit 1e-12 and can divide by `h = 0`. `best_fit_plane` is thus
  wrong for points of the size 1e-6. Callers: `scx-algo` (`geom/fit.rs`) and `scx-forms-model` (`cage/projection.rs`). I did not repeat this case.
- `qp::dual_qp`. `scx-blend` (`planar_fill`) calls it.
  - `Infeasible { proven: true }` is false for G=[1], g=[0] and the row 1e-15 y >= 1, which y = 1e15 meets. The relative limit `PROOF` ignores the small coefficient.
  - `Solved` can hold NaN (g=[NaN]) or -inf (G=[1e-300], g=[1e200], y >= 0), or a finite y that does not meet its row (G=[1], g=[1e200], 1e200 y >= 0).
    A slack of NaN counts as "not violated".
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

- `vector3d.rs` and `vector2d.rs` (measured with the real Rust code; the exact statements that hold are in `proofs/vectors/specs`):
  - `angle_between` is wrong for long or very unlike vectors, because a product overflows: (1e78, 0, 0) and (1e78, 1e78, 0) give PI/2, and the angle is PI/4.
    The parallel vectors (1.4e154, 0, 0) and (0.9, 0, 0) also give PI/2. An infinite coordinate gives `Ok(NaN)`. Vectors of 1e-90 give `ZeroLength`.
  - `Vec2::ccw_angle_between`, "[0, 2 PI)": (1e4, 0) and (1e4, -3e-12) give 2 PI exactly. No caller outside tests.
  - `closer_than` is true for a NaN coordinate. Callers in `scx-algo` and `scx-surface`.
  - `length_any_order`: (3, 4, 0) times 2^600 gives inf, and times 2^-540 gives 0. Callers: `frame.rs` and `scx-surface` (`edit.rs`).
- `certified::quotient_error` is not an upper limit where a quotient or a product underflows. With u = 2^-1074, the error 0, w = 2 and the quotient 2u of 3u and 2,
  the bound is 0, but the exact quotient is 1.5u. `certified` proves the bound with 2^-1000 more, for `w_min - err` >= 2^-60.
  Callers: `scx-forms-clearance` (`target.rs`) and `scx-surface` (`pieces.rs`).

- `Rigid2::onto`: "`point` puts `from` exactly on `to`" is false for doubles: (1e20, 1) to (5, 5) gives (0, 0). The proved limit in each coordinate is 2^-52 times the
  sum of the sizes of the shift and of `to`.
- `tol.rs`. Only tests call the two functions:
  - `is_degenerate`: "true when `v` is shorter than `tol`" is false: the zero vector gives `false` for the tolerance 1e-170, and `true` for -1.
  - `map_to_1d`: a derivative that is a NaN gives a NaN, and the tolerance 1e300 with the derivative 1e-12 gives infinity.
- `are_perpendicular` has the faults of `angle_between` for long or very unlike vectors.
- `Extent3d::cone_bound_to`, "the cone holds each direction": from the point 0, the box (8e153, -8e153, 0) to (2.4e154, 8e153, 0) gives the angle 0.0, but a corner is at
  45 degrees. By rounding, the box (9, -43, 0) to (19, -5, 0) gives an angle one ulp below pi/4, and its corner (19, -5, 0) is at exactly pi/4.
- `line::in_range` is not sufficient for `angle_between`, which also squares the dot product. `segment_point_angle_to_perp` for the line 0 to (s, 0, 0) and the
  point (2s, s, 0) gives 0.0 for s = 1e78, 1e100 and 1e153, but pi/4 for 1e77 and 1e160. A line of 1e150 with a gap of 1e160 gives (NaN, NaN). Only tests call it.
- `certified::scaled`: the bound is too small by the relative part 1.85e-17 for some products of size 2^-970 or less (`gamma(1) * |value|` is subnormal).

- `Affine::inverse` (SCX #950, repeated with the real Rust code):
  - The calculated determinant can be exactly 0 for a map with the verdict `Yes` (cancellation; two maps in `num-inv950`). `main` then gives infinite entries, #950 gives
    `None`. It can be 0 or have the wrong sign only if the exact scaled determinant is at most 247/2^53 (`Accuracy.sign_is_right`). No map with a wrong sign is known.
  - "This changes no bit of an inverse whose products stay in the range without it" is false: columns [k,k,k], [k,t,0], [k,0,t], k = 1e90, t = 1e-90 give -5e-271 on
    `main` and -0 in #950.
- `Frame::transformed` (measured with the real Rust code):
  - "`None` when the image is not finite or `a` flattens the frame" is false: the similarity [[3k,-4k,0],[4k,3k,0],[0,0,5k]] on `WORLD` gives `None` for k = 2^511, 2^600,
    2^-400 and 2^-540.
  - "A scale by any positive number keeps the axes to the bit" is false: a scale 2^e of the frame with z (1,2,3) and the hint (1,0,0.5) gives `None` for e = -1023 to
    -359 and 516 to 1020. `scx-surface` (`edit.rs`) then says `MapFlattens`.
  - The shear X to (k,0,0), Y to (0,k,0), Z to (k,0,k) on `WORLD` gives `None` for k = 9e-7 and a frame for k = 1e-6, and `is_regular(0.1)` is `Yes` for both.
    `Frame::new` refuses a normal shorter than 1e-12, and the normal has the size k^2. A product of 38 turns with the scale 2^-20 also gives `None`.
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
  No contract of `taylor` or `series` limits the width of a result. `Trig::sin_cos` for `Ivl` in `trig` does: for finite ends in order that are at most `M` in size, the sine
  and the cosine are finite, in order, and at most `(1 + M) / 2^48` wider than the argument. The law refuses [-1, 1] for each point whose size is less than 2^49 - 1. `acos_s` and `sin_cos_s` for `Ivl` in `trig` had this too and are repaired: inside the range the ends are
  those that `wide` makes from the two function values, finite and from -1 to 4 or from -1 to 2 (`ArcLimits`, `QuarterLimits`). So is `exact_radius_nearest` in `arcs2d`, where the tries were not connected to the code.
- Only the safe direction is proved: `can_meet_ray` accepts always `true`, and `separation_lower` accepts always 0 (`extents`).
- `wrapped_anywhere` (`ranges`) permits another place in the interval than the exact one.
- The source of the first group is `errors`: `Fits`, `Reserves` and `Refuses` have a free size.

## Functions with no proof that they end

`Transform::approx_eq` and `Transform::mirrored`: `Flatten` over an array of arrays has no end in Rattle.

`Debts::{iter, lead, basis}`, `SeveralDebts::new`, `Basis::{owed, deferred, decided, owes, lead, join}`, the four functions of `Recorded`,
`Stamp::join` and `Proofs::accepts` of `cert`. The cause is `core::iter::FromFn`, which has no `remaining` in Rattle.

## Open parts

- `ranges`: each function of `extent1d.rs` and `domain.rs` has a copy (`Reach::covering` and `UvDomain::working` in `extents`). Laws on exact numbers: `turned_back` holds each value moved by whole periods (`turned_back_holds`).
  `turns` and `wrapped` keep their promise for at most 2^51 periods, with explicit margins at the ends (`turns_found`, `wrapped_holds`). The end of a negated
  period is finite for each base but `-f64::MAX` (`negated_exactly`). False promises (repeated with the real Rust code): for t = 1e18 and `TURN`, `turns` is more
  than 13 periods out (`turns_far`), and `wrapped(1e19, 1e19)` gives `[(0, 0)]`, but the remainder is 4.588. An end of `turned_back` is not always exact where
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
- Weak contracts from the audit of the `scx-algo` work (its rows 7, 12, 17 to 20 and 27): the rows of `vectors` and `affine` are proved, with these open: `apply` of a product against two calls of `apply`, and `to_world` after `to_local` with rounding. The rows 13, 14, 15, 25 and 30 (`extents`, `ranges`) are proved, with these open:
  `wrap` between 2^50 and 2^52 periods (to 2^50 the answer is in the interval: `wrapped_inside`; just above 2^52 that is false: `outside_counterexample`), and results that overflow.
  The rows of `matrix` (2, 3, 4, 35) are complete: the lane `eigen` of that session, merge `6d63e6d`.
- `sv_decompose`: on `num-svd950`, the contract has all steps from the matrix to `U`, `w` and `V`. On exact numbers they give `A = U diag(w) V^T` with
  orthonormal columns if each value converged (`factors_law`). Open: the rounding errors and the convergence. The present text here is the one before #950.
- `ordered_solve`: `specs/Halves.antt` says which entries each storage reads: `Band` reads the upper half, `Dense` reads the lower half, and `BlockNormal` reads a set that depends
  on the owners. `BlockNormal` does not read an entry with a shared row and an inner column. `OneOfTwo` proves that no storage loses an entry of a caller who adds both halves.
- `ordered_solve`: `Band` and `Dense` refuse the same entries (`Marks.antt`). `BlockNormal` also refuses a 0 outside the matrix; https://github.com/tangency-labs/scx/pull/1070 repairs this. Open: that they have a solution for the same matrices, as the doc comment of `Dense`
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
- SCX repairs that are not on `main` yet: see the table of the branches that wait.
- `num-solve` has one commit that does not build (`d512271`); the next one, `e4fd387`, corrects it.
- `Affine::is_regular`: `Yes` and `No` are proved on the exact entries of the map (`regular_yes`, `regular_no`, `specs/RegularMap.antt`), for each finite map and
  each finite ratio from 0 on. The scale is an exact power of two (`specs/ScaleExact.antt`). An entry that the scale flushes to 0 has room in the term of 256 units.
- `Frame::turned` always gives a frame for a finite angle, a finite origin, and axes `x` and `z` within 2^-7 of unit and of square (`turn_exists`). Open: a bound
  between the old and the new z axis.
- `Frame::transformed` gives a frame for each map that fulfils `IsFull a k` (`image_exists`); for a similarity, this is a scale from about 2^-18 to 2^240. Open: the
  largest range. The code gives a frame for more maps.
- `Affine::about`, branch with the factor 0.125: finite and within 3/2^50 * M + 2^-960 of the exact translation, if this is at most 2^1023 and the entries are at
  most 1 + 2^-40 (`about_lands`). Open: larger entries.
- `Affine::keeps_sizes` has no proof that it ends (`Flatten`).
- `plane_frames`: `rectangle_corner` has no law on exact numbers. The contracts of `orthonormal_frame` and `centroid_and_mean_radius` do not name all parts of the error.
- `qp`: on `num-qp3`, the contract `path` of `State::run` gives each step on doubles (`specs/Steps.antt`). On exact numbers, the same steps keep `J' G J = I`,
  `J' N = [R; 0]` and `G y + g = N u` with `u >= 0`. If all rows hold at the end, `y` is the minimum (`ReadingLaw`). Conditions: exact roots, `tol` 0, and only a zero
  pivot is not usable. `Method.antt`, `Frame.antt` and `Minimum.antt` do not depend on the text of the code; the other modules must follow the landed text.
  Open: the contracts of `solve` and `dual_qp` do not carry the steps, there is no bound on the error of the doubles, `path` says nothing for `Infeasible`, and
  there is no proof that the method ends before the step limit or that `SectorRows` (`scx-blend`) meets the conditions of the trait.
- SCX PR #884 is on `main`, and `plane_frames` follows it: the side is the exact sign, a cursor on the line gives no rectangle, and `height * length` is within `2^-28` of the exact cross product. The doc of `HEIGHT_KEPT` says "some `2^-30`" for one branch; the proof gives `2^-29`. A height can round to 0 for a cursor that is not on the line: `a = (0, 0)`, `b = (1, 5e-324)`, `h = (0.25, 0)`.
- The entries of `less_product` and `exact_product` for `compare.py` (unit `EFT_PRODUCTS`, rule 106) must be made again on `main` `057075e`, after the change of `exact_product`.
