# Proofs of `scx-algo`: state

The subject is `crates/scx-algo` of SCX, and the parts of `crates/scx-num` that it calls. The Rust text is that of the branch `algo-landed4`
of SCX, which is not public. It contains the public `main` up to `8e6aa1924a`. It changes these files, and the changes are only faster code, but for `expansion.rs`:

- `scx-algo`: `bernstein.rs`, `box_tree.rs` and `cdt.rs`.
- `scx-num`: `predicates.rs` (SCX PR #877, a draft, has this text), and `Expansion::pow2` in `expansion.rs`, which has an assert and a wrapping addition.

All other files of the two crates have the text of `8e6aa1924a`.

Two units do not follow this text yet: `hash_table` (SCX #917) and `cdt` (SCX #1032). They are proofs of the text before these changes.
The comparison agrees with this text for each of the other units. The last part of this file says what this means, and which functions the program does not accept.

`python3 proofs/compare.py --scx DIR --part algo` compares the texts, where `DIR` has the branch. Each crate has its unit in `proofs/CRATE/unit.py` or in `proofs/units.py`.
`python3 proofs/compare.py` alone needs no other repository.

States: **proved** (the crate builds with no open goal; functions that `scx-algo` does not call are left out), **part** (some functions are open),
**work** (in progress). A state says nothing about the comparison of the texts: see the last part.

## Parts of `scx-num`

| Module | Crate | State |
|---|---|---|
| `interval`, `ring` | `interval` | proved |
| `vector3d`, `vector2d`, constants of `math` | `vectors` | proved |
| `hash` | `hash` | proved, but the text of `FixedHasher::write` differs |
| `budget` | `budget` | proved, without `Display` |
| `error`, `limits` | `errors` | proved. `fits` and `try_filled` name the size of `T`. `try_reserve_total` has no promise for a request in the limit of `len` that needs more bytes than the limit |
| `extent1d`, `domain`, `tol` | `ranges` | proved |
| `extent2d`, `extent3d` | `extents` | proved |
| `frame`, `math` (`Affine`) | `affine` | proved for the functions that `scx-algo` calls |
| `trig`, `taylor` | `trig`, `taylor` | proved |
| `matrix` | `matrix` | proved for the solvers that `scx-algo` calls; no error bounds. `NUM.md` has the state of the other functions |
| `certified` | in `bernstein` | proved |
| `predicates`, `expansion`, `eft`, `fmath` | several | proved: a result of `add`, `sub`, `mul` and `difference` has a last term that is not too large against its total, so `approx`, `quotient` and `enclosure` have a bound. A product is exact while its exponents stay in the range of `i32`: this is proved for operands with exponents up to 2^25. `dot3`, `cross3`, `add3`, `sub3`, `scale3` and `difference3` give the exact coordinates. `two_sum_error` gives the exact error of a rounded sum for operands up to 2^1014, and a NaN when the sum is not finite |
| `binomial` | `binomial` | proved: an entry is exact up to row 56. Up to row 1024 it is finite, it is the rounded sum of its two parents, and it is at most `n` roundings away from the exact number. It is 0 past the end of a row and past row 1024. `binomials` has the same entries |
| `fmath::unit2`, `round_or`, `round_ball_or`, `round_scaled_or` | `fmath_unit` | proved: each component of `unit2` is the nearest float. The three others give the rounded value where the fast test settles it, or else the value of the slow path |

## Modules of `scx-algo`

| Module | Crate | State |
|---|---|---|
| `krawczyk` | `krawczyk` | proved: a result holds exactly one root. Each `None` and `Err` has a cause, which names the image that the code computes for each box. For `TmN`, the width of the matrix has no promise. `solve4` and `inverse4` give exactly the formula of the elimination. With exact numbers, this formula gives the one solution. The exact product of the matrix and a finite result is near the right side: within 48 units of rounding of the largest possible size of a row, for entries up to 2^1020. For entries from 2^-400 to 2^400, a result is finite. `radii_in` gives exactly its formula, and for a positive gap and positive scales no radius is a NaN, also when `b_mag` has one: a NaN there counts as 0 |
| `sort` | `sort` | proved |
| `error` | `errors` | proved: see the first table |
| `executor` | `executor` | proved: `Scoped` calls each item, and `map` gives the values in index order; open: `Scoped::scope` ends (`std::thread::scope` is partial in the library), `map` with a `&dyn Executor` is not `None` for at least one item (for no item it is proved), and when `map` panics (the contract permits a panic for each input) |
| `polynomial` | `polynomial` | proved, but the order of the roots of `solve_cubic` and `solve_quartic` has conditions. For a quadratic, no root of the scaled polynomial is lost, for moderate coefficients. Where the computed value at the critical point counts as 0, the result is this one place, also for two roots that are very near to each other or for none. For a cubic, and for the derivative of a quartic, the exact slope is near 0 at each computed critical point, for moderate coefficients. This gives no distance to the exact critical point. For a cubic with moderate coefficients, no root between two clear critical points is lost. For a quartic this needs one more condition on the two samples (`IsJoined`), and it is open when this condition is true. Each finished search ends in a bracket with the exact signs of p at its ends. The clause `near` of `newton` was to say that an exact root is near the result, but its present form says nothing: it lets the proof select an infinite place. The same fault is in `IsCarried`, the clause on the polynomial before the scaling. A repair is in work. Open: the other parts of the line for a cubic, a quartic (for the present text, "no lost root" is false: see below), and searches that are not finished |
| `bernstein` | `bernstein` | proved: the operations have a meaning for the exact polynomial. `bernstein_roots` leaves a piece undecided only at a limit of `RootLimits`. For the polynomial zero, it gives the two ends of the interval and `isolated: true`. The bound of `Bounded::add_scaled` has a condition, because it is false for a very large factor. The binomials come from the crate `binomial` |
| `ode` | `ode` | proved, for the target `x86_64-linux`: the contract gives each step, each error and the sum of the steps. Open: a bound for the distance from the result to the exact integral |
| `local_solve1d` | `local_solve1d` | proved; `Best` is the last sample of the iteration, or the end of a bisection between two values of different signs, and the contract says why the iteration stopped. The last call of a search is near an end of its bracket or one step from the result. A queue of `IterQueue1d::try_new` has at most 2^27 slots. A `Root` is a sample that converged or has a small value, or the end of a bisection. Only a search and the bisection of an oscillation can give a `Root` with a large value. The two last samples of a bisection are near its result. Newton's method makes no call at a NaN: for finite values in a bounded or periodic domain. On a half line and in the unbounded domain, the values must be at most 2^900 at each parameter of at most 2^1000, or each step of the run must stay below 2^1000 (`step_by_step`). The last condition is about the run only, thus it is true for `t - 0.5`. The clause `no_nan_search` says the same for `Minimize` and `Maximize`, if `max_iter * desired_accuracy` is below 1. `step_by_step` permits a larger product, for example each accuracy up to 2^808 with 100 iterations in [0, 1]. The last call of `solve_by_brent` is at most one stride from the result, when `b` is between `a` and `c`. Open: `Minimize` or `Maximize` with a product of 1 or more and a very large number of iterations (above 501 in [0, 1]). For a step without a limit, the promise is false (see below) |
| `point_grid` | `point_grid` | proved |
| `split_tree`, `hash_table` | same names | proved |
| `pseudo_box` | `pseudo_box` | proved: the formulas repeat the float operations of the code. `distance_to_point` is near the distance to the nearest point of the box, with a limit that depends on the determinant k of the basis (from 10^-4 to 1). The limit grows with 1/k^3, so it is useful from about k = 0.1. After `true` from `are_disjoint`, the two boxes have no common point: there is a distance between them |
| `cdt` | `cdt` | part: `triangulate` and `triangulate_as` end and do not panic for at most 2^29 - 2 points, and the triangles do not overlap. After `build`, `insert` and `constrain`, each side that no segment uses is locally Delaunay. Thus no circle of a triangle holds a corner that a segment does not hide. `split` keeps this if its own side is locally Delaunay without its segments; in general it does not. `refine_kept` ends, keeps the points and the constrained sides, adds at most `most` points, and keeps the mesh locally Delaunay. When it ends before `most`, each triangle that it had to improve passes the test of the angle, or has one of four causes to stay: no circumcentre, an area below `least_area`, a refused circumcentre, or a circumcentre that is already a point of the mesh. The test of the angle has a limit for the rounding error. The triangles that it had to improve are exactly the region of the last mesh, if the first mesh has a region. No new point is at the place of an old one. `InsertionCache::build` gives the same mesh and the same use of the budget as the insertions without a cache, and the new cache is true again. No caller must show anything for this. An error is the first error of the insertions without a cache, and the cache stays as it was. `new_cached` has each promise of `new`. `new` gives `TooFar` only for a coordinate above 7e306. Without segments, `new` does not give `Lost`. `insert` does not give it if no segment uses a side, each side is locally Delaunay, and there are names for the new triangles. For `split` and `refine_kept`, the contracts give no cause for `Lost`. Weak clauses, with a repair in work: `Crossing` says only that the call is not lenient, and `Exhausted` says only which limit the budget has. In a lenient call, no clause says that a segment is in the mesh, but for `constrain`. No clause says that each marked side is a part of a segment. Thus the contract of `refine_kept` accepts `Ok(0)` and no change for nearly each mesh. `InsertionCache::reused` has only an upper limit. Open: that `new_cached` and `new` give the same result, and the cause of `Lost` when there are segments |
| `box_tree` | `box_tree` | proved, but not that the centre of an `Item` is 0 past the last axis. The library of Rattle does not have two laws for `zip` that this needs |
| `point_set` | `point_set` | proved: `convex_hull` gives the hull of its two passes over the points in the order of `total_cmp`, if no coordinate is a NaN. `tighten` gives it only finite points, so the hull in `tight_pbox` and `tight_pbox_about` is always the one of the points in this order. Open: the order for a coordinate that is a NaN, because Rattle keeps the bits of a NaN open |
| `global_solve`, `solution` | same names | proved; the promises of the hooks of the caller are an assumption. At `Cancelled`, a hook gives the error, or some thread sets the flag. `may_contain` keeps each pair of points that satisfies the operation, with a margin of 2^-46 of the largest coordinate (2^-45 for the two operations around an axis and for those with a normal and a direction, and 2^-44 for the signed distance). Thus the promise says nothing for the tolerance 1e-9 and coordinates from 70377 on (35188 around an axis). For the three operations with a normal and a direction, the coordinates must be at most 4600 |
| `local_solve_nd` | `local_solve_nd` | proved; `solve` needs `N * max_iter < 2^64` |
| `geom/{plane, line, segment_band, ball, polygon}` | `geom` | proved |
| `geom/{footprint, polyline}` | `geom` | proved, but not that `path_runs_inside` and `simplify` end (contracts of `Flatten` and `Peekable` in the library) |
| `geom/cylinder_circle` | `cylinder_circle` | proved: the number of the hits is that of the exact line and cylinder outside a margin, and each hit is near the exact line. The limits are for numbers up to 2^490. The arcs of `arc_toward` and `circle_arc_through` are also near the exact points. The sweep comes from the rounded `atan2` of the computed coordinates of the end, thus a sweep with a full turn too many is refused. `arc_toward` takes the way with the higher exact middle, when the two heights differ by more than 2^-40 times the size of the coordinates. The middle of the arc is within 2^-40 times the size of the coordinates of the middle of the exact arc to the exact direction of `b`, for a `b` that is as far from the centre as `a` |
| `geom/flat_face` | `flat_face` | proved: the plane, the shadow, the gap, the height test, the motion and the centre are near the exact ones, for coordinates up to 2^988 and unit normals |
| `geom/triangle` | `triangle` | proved: the interval of `distance` holds the exact distance, and its low end is 0 for a triangle with no area. The contracts also limit the width of the interval, for coordinates up to 2^247. The high end is at most `4e-14 m + 1e-60` above the distance to the nearest edge, where `m` is a limit of the distance from the point to a corner. For a triangle that is not almost flat and has a size of 2^-216 or more, the two ends are near the exact distance. For a segment, the low end has a limit for each length. For each finite input, the low end is a finite number, 0 or more, and not above the distance. Open: how near the low end is for smaller triangles (the limit is false from 2^-229 down), and for coordinates above 2^247 |
| `geom/loop_flatten` | `loop_flatten` | proved: the plane of a ring is near the exact plane for 3 to 2^20 corners of at most 2^488, and each corner that `flatten_closed_loops` keeps is near its plane. The corners of a ring start at the points of its own line, and a point that moves goes to the settled place of its corner. If no loop went because it did not settle, the contract refuses a result that moves no point of a loop that is not flat. It also refuses a point on the plane of another line. No point moves farther than 24 times the tolerance and a part for the rounding. This is for at most 2^20 corners, coordinates of at most 2^400 and a finite tolerance. The move can be more than the tolerance: 3.62 times was measured. Open: which loop goes when a residual is a NaN; a limit for the move for other input |
| `geom/endpoint_incidence` | `endpoint_incidence` | proved |
| `geom/plane_gap` | `plane_gap` | proved: the exact distance from the plane of the point where an edge crosses it is at most 2^-47 times the size of the coordinates. `gap_of_levels` gives `Meets` for two numbers only if the exact plane is between the levels or on one of them. For a NaN, the other level gives the side, or else the result is `Meets`. Open: a crossing edge with a coordinate above half of the largest double |
| `geom/fit` | `fit` | proved: limits for the centroid and the scatter matrix against the exact ones, and for the reported gaps of the center, the line and the plane against the largest exact distance of the points. No line and no plane has a smaller sum of squared distances, but for an explicit error. This error is relative to the spread of the points, also for a small set: the code enlarges a small scatter matrix by a power of two, and no product is rounded. For a clear best direction, this gives a limit for the angle. The eigen solver settles for each set of at most 2^32 points with coordinates of at most 2^200, also for the enlarged matrix. For a set far from the origin, the rounding of the centroid adds n (2^-52 n M)². The limits have an absolute part of about 2^-897, thus they say nothing for a set of a size below about 2^-450 |
| `geom/align_321` | `align_321` | proved: the motion is near an exact rigid motion that carries an exact frame near the source frame to one near the target frame. The source frame and the motion are also near those of exact arithmetic for the same features, with a limit from the angle between the secondary way and the normal. For at most 2^39 points, the sum of the squares of the distances from the fitted plane is at most the spread with a part for the roundings. For a good fit it is also at most the spread without this part, with no lower limit for the spread. Open: secondary ways that are extremely short or long. The limit for the normal of a fitted plane is in `fit` |
| `geom/datum` | `datum` | proved: limits for the distance from the exact line, plane or point for most functions, and for the distance from a line with a direction of any length; the normals of `plane_from_axes`, `plane_through_points` and `plane_through_line_and_point` are within 2^-20 rad of the exact cross product; the x axes of `plane_new`, `plane_onto_line` and `plane_at_angle` are near the exact ones; the cause of each error of `plane_from_axes`, `plane_new`, `plane_through_points` and `plane_through_line_and_point`, with a limit for the vectors and points that the exact test refuses; `plane_along_path` refuses each straight path of up to 2^40 directions; `midplane` uses the line of the two planes where the sine of their angle is above 1.25e-9. Open: what `path_directions` does after its last even step, because the Rattle library has no law for the end of the closure; `parallel` with vectors that are not near unit, which no caller gives |
| `geom/chain` | `chain` | proved: a tangent chain goes on, away from the start curve, until no curve continues it. At each step only the next curve of the order goes on. A curve that joins the chain at an inner point from the side of the start curve is not seen, and the order is then also `Ok`. A closed example shows this. `Chain::of` gives a path through each piece one time, with no gap above the reach. `Chain::place` gives a part from 0 to 1, if no coordinate is above 2^508. No point of a line of the path is nearer than the point of the result, but for 2^-44 of the size, for coordinates of at most 2^490. `Chain::of` refuses a path whose length overflows, and it does not call itself. The bound of the closure of `tangent_chain_order` is `Unconditional`. The path of `Chain::of` is the closest one: each other way through the pieces has a total that is not below, and not as close. Where the ways are `Ambiguous` with at most six short pieces, there are two different ways, and the exact sum of the gaps of the second is above that of the first by the roundings at most. Thus one clear path is not `Ambiguous`. With seven short pieces or more the error always occurs. `TooLong` occurs only where the exact sum of the lengths is above the largest double, but for the roundings. Where one order of the pieces gives a chain, each order gives a chain. The two chains are the same path, but for the direction and for the start of a loop, and they have the same length to the last bit. The reason is that `total` takes its terms in the order of `f64::total_cmp`: it gives the same bits for each order of the same terms, if no term is a NaN. These promises need a reach whose square is finite: for larger ones the first is false. `Chain::point` for the result of `Chain::place` gives the nearest point, but for the rounding and 7/4 of the largest gap at a joint for each link. The gap is that of one coordinate. Without the gaps this is false: a closed example is at the clause. Where each path belongs to its piece (`HasPaths`), the paths of a chain from `Chain::of` meet at the joints within the reach, but for the rounding and 2 times the distance `d` from a path to the ends of its piece (`joined_paths`). For a loop, this includes the joint that closes it (`joined_loop`). Thus `Chain::of`, `Chain::place` and `Chain::point` together give the nearest point of all the lines of the paths, but for a limit of the reach, `d`, the sizes, the count of pieces and the count of points (`nearest_drawn`). The square of the reach must be finite. Open: which path is the closest one for a reach whose square is not finite, for a reach below 0, and for 2^32 pieces or more |
| `geom/paper_line` | `paper_line` | proved: for coordinates of at most 2^450, no point of a piece is nearer than the result of `nearest_on_polylines`, but for 2^-44 of the size. Each point of a polyline is on a run of `polyline_outside_rect` or in the rectangle with its space, and no run goes into the rectangle, but for 2^-41 of the size. The span of `span_through` has each crossing with a line whose sine to the direction is 1/9e11 or more, with a limit from the size and the sine. `off_unrolled_chord` passes over a point with a NaN, and `reach_from_middle` gives (0, 0) for no points. Open: larger coordinates (false from about 1e154), lines that are nearly parallel, numbers that are not finite, a crossing very near an end of a short line, and that the span is not longer than necessary |
| `geom/placement_chain`, `geom/placement_chain/search` | `placement_chain` | proved: each chain of `Chain::new` has an exact result, `range` holds it at each point of the box, and `verdict` is correct for it. An unlimited budget needs a box of at most 2^63 cells. The frames of `placements` are near the exact ones, with a limit from the number of the links and the size of the translations. `effects` holds the partial derivatives of the exact result. Each error names the test that fails. A wrong `TooLarge` is refused only for usual directions and modest sizes. For chains and values that meet the condition `IsFine` (an explicit limit of the sizes and of the widths of the prepared links), the width of the value has an explicit limit for each measure. There, the contract refuses a `NoSlope` where the exact result is farther from each kink than this limit. The kink is 0, and for `Angle` also pi. The width of each effect has an explicit limit for `Along`, and for the other measures where the exact result is not near a kink (the conditions `LongEnough`, `OffsetEnough` and `AngleEnough`). For `AxisOffset`, the limit grows as 2^n n^4 for n links. In measurements, the effects are much narrower. `Chain::new` gives the width of each prepared link. The theorem `is_fine` gives the condition `IsFine` for a chain of `Chain::new`, for each measure, for usual axes and explicit limits of the sizes. A finite vector with a length from 1e-12 to 2^497 has a direction. `placements` gives no error for translations and shifts up to 2^480. `effects` gives none for the measure `Along` with sizes up to 2^446, for each count of links that `Chain::new` permits. For `Distance`, `Angle` and `AxisOffset`, `NoSlope` is the only possible error, if 3 times the size, times 4 for each link and once more, is at most 2^180: this permits 84 links for a size of 100. These limits hold for each fixed placement that `Chain::new` accepts, and for axes along x, y or z or without a coordinate above 2^497. At `Stopped`, the budget is not the cause, and some thread sets the flag of `stop`. Each bound of `range` and `verdict` comes from readings of boxes of the search. With a budget that is not used up and a usual input, an infinite bound is refused. Open: the width of the effects near a kink, the widths for a chain that does not meet `IsFine`, and a wrong `TooLarge` for a longer chain with `Distance`, `Angle` or `AxisOffset` |
| `geom/datum_system` | `datum_system` | proved: which test selects each seat, the chain of the seats, the frame of the last seat, and the exact cause of each error. The frame of each `Ok` result is near the exact one: one limit for the whole chain of the seats. Open: a lower limit for the size of the divisor of the origin |

The list `not_proved` in each unit gives the promises that a proved crate does not make.

## Results that a reader must know

The Rust code does not agree with its doc comment, or a promise has a limit:

- `Ivl::hull`, `Ivl::pointwise_min` and `Ring::join_padded` of `Ivl` lose a NaN end of the second interval. `[0, 1].hull([NaN, 1])` is `[0, 1]`.
- `Point3::closer_than` is true for a NaN coordinate and when a square overflows or underflows. `Point3::lerp` at 0 is not always `self`.
- A `UnitVec3` has a square within 2^-49 of 1. Its doc comment says 1e-24, which is false for `(1, 1, 0)`.
- `Vec3::max_dimension` loses a NaN in some positions.
- `sqrt_down` of `domain.rs` does not always give the largest number for a result below the normal range. This has no bad effect.
- `Scoped` calls an item a second time if `n` + the number of workers is more than 2^64. This has no practical effect.
- `Triangle::on_face` and `crossing_x`: the promises are for finite inputs only.
- `Extent1d` has no invariant in its type: a caller must carry the fact that it is valid.
- `solve_quartic`: the root that the search `polish` gives can be too far from the exact root. The clause `near` was to give a limit. Two quartics with the
  exact root -1 show this. The coefficients with the bits `400fffffffffffde`, `402ffffffffffff5`, `4038000000000000`, `4030000000000000`,
  `400ffffffffffff6` give an error of 2.4e-7, and `3ff0000000008001`, `4010000000006002`, `4018000000006001`, `4010000000001fff`, `3feffffffffffffe`
  give 3.0e-7. The limits are 2.9e-11 and 7.3e-12. SCX PR #1035 (open) repairs this.
- `solve_linear_system` can give infinities for a matrix that is regular.
- `solve4` and `inverse4` can give a finite result that is wrong when an entry is above 2^1021: the elimination overflows, and the result is an `Ok`.
- `datum`: SCX PR #885 repairs the parallel directions of `plane_from_axes` and `plane_new`. `plane_through_line_and_point` still gives a plane that is only rounding noise for some points `fl(origin + s * direction)` far along the line: `turn_off_line` does not count the rounding of the point in its first test.
- `pseudo_box`: `distance_to_point` is not exact when two vectors of the basis are almost parallel. For an angle of 1e-5 and a point at the distance 1e-9,
  the result is 1.8e-5.
- `pseudo_box`: `project_to_plane` with `Projection::Rotation` uses the wrong plane, `add_rotated_edge_extrema` gives the coefficients of its
  quadratic in the wrong order, and `are_project_disjoint` can be true for two boxes that cross, because its limit has no part for the rounding
  error of the projection. An example is a segment along x and a segment along y through the origin, projected along (3, 4, 0)/5 to a plane
  through a point 5e4 from the origin.
- `ObjsInVoxels::find_coincident_pairs` finds only the pairs that share a voxel. A pair across the corner of a voxel is lost, also for a small tolerance.
  SCX PR #917 (open) repairs this.
- `TmN::recip` can give a coefficient that holds no number; the remainder then has no limit in all cases that were found.
- `bernstein_roots` can miss two roots that are very near to each other, and the answer still says `isolated: true`. The cause is the rounding of the halves.
- `local_solve1d`: `Root` can be a point where the function is not near 0: `-|2|t|-1|^(1/4)` from the guess 1.0 gives `Root(1.0)`, and the value there is -1.
  `solve` can give `Best` for a point that the test of the caller accepts, when the bisection after the loop finds it.
  A very large domain can give `Root(-inf)`, or a call of the function at a point that is not finite.
  A step that is not finite has the same effect on a half line and in the unbounded domain: `t * t - 2` from the guess 1e200 gives `Best(NaN)`,
  and all 361 calls but the first are at an infinity or a NaN. The constant answer (1e300, 1e-11) from the guess 1 gives `Best(-inf)`.
- `global_solve::may_contain`: `PerspectiveIntersect` can refuse a true intersection. The three operations with a normal and a direction do not use the
  tolerance. They have a fixed margin of 1e-6 for a square, which is less than the rounding for coordinates of about 1e5: there, a test refused 9,144 of 600,000
  pairs of boxes with a common corner. The smallest coordinate of such a refused pair that was found is 18023. `Rayfire` needs a unit direction.
  `Rayfire`, `SignedPivotMinimize` and `RotatedProjectedIntersect` have no margin for the rounding: with the tolerance 1e-9, two boxes with a common corner
  are refused for a pivot of size 1e7, and `Rayfire` refuses pairs near the limit of the tolerance from size 1000.
  SCX PR #1061 (open) repairs these margins and uses the tolerance. It does not repair `PerspectiveIntersect`, and `Rayfire` still needs a unit direction.
- `solve_quadratic` gives `[0, 0]` for `[5e-324, -5.94e-8, 1.78e308]`: `2 * c2` overflows.
- `expansion.rs` says that products of any degree are exact. The exponent has the type `i32`, so this is false after 22 squarings of 2^1000.
- `Triangle::distance` gives an interval that starts at 0 for a flat triangle, also when the distance is not 0. The interval holds the distance.
- `solution::add_sorted` keeps a full order only for the two keys that compare the numbers as they are. Its doc comment says this now.
- `Ball::enclosing` does not always hold every finite point, and it is not always the smallest ball. Both are rare.
- `cdt`: `Triangulation::insert` and `Triangulation::split` can give `Lost` for correct input when the mesh has segments, because the walk to the new point
  can go round for ever. An example has 6 points and 12 segments. SCX PR #1032 (open) repairs this.
  The count of uses of an edge stops at 255, so 256 or more uses give a false parity. `circumcentre` can be `None` for points
  that are not in a line, and can be `Some` for three points in a line.
  `Triangulation::split` with a new point that is not near its segment can leave a side that is not locally Delaunay.
  A second call of `refine_kept` with the same rule can add a point, because `encroaches` rounds. The documentation does not promise that it adds none.
- `join_ranges` of `global_solve` joins no ranges when the accumulator holds 100 or more solutions.
- `tight_pbox` can stop too early when a corner occurs two times, one rounding step apart: a rectangle of 10 by 1 got a box with the area 43.
- `PointLoop::containment` can give `Outside` for a point within the tolerance of a segment, when the segment stays in one quadrant around the point.
- `path_runs_inside` can give `false` for two regions that touch or overlap, although it gives `true` for one of them alone.
- `BoxTree::bounds` can be too small after `refit`, when a box of the item had a NaN at the build. The tests of the tree itself are not wrong.
- `Solution::is_equal` and `Solution::identical` do not compare the numbers of the nodes.
- `OdeIntegrator::integrate` gives 0 for a range that is short relative to its place, for example from 1e9 to 1e9 + 9e-4. It adds the exact step to the sum,
  but the place moves by the rounded step: the integral of 1 from 1e9 to 1e9 + 1 is 2.4e-8 too small. Each call in SCX starts at 0.
- `path_directions` can read a turn of more than about 270 degrees in one 32nd of the path the wrong way round (280 degrees in a test), and `plane_along_path` then gives the opposite side.
- `Cylinder::is_circle_at` gives `true` for two parallel axes. It needs two axes that are square to each other.
- `off_unrolled_chord` passes over a point that holds a NaN. `nearest_on_polylines`, `span_through` and `polyline_outside_rect` are wrong
  for coordinates of about 1e155 or more, because a product or a difference overflows.
- `point_set`: the hull can have more vertices than input points. The float winding number can be wrong for a point near an edge.
- `local_solve_nd`: `Best` is not always the best point, and `Root` can hold an infinity or a NaN.
- Before SCX #950, which is on `main`, `sv_decompose` gave a wrong result with `Ok` for some matrices that are not regular, `Affine::inverse` gave a
  map that is not finite for some maps, and a rotation about a very short or very long axis was not about that axis. `NUM.md` has the examples.
- Before SCX #1006, which is on `main`, `best_fit_line` and `best_fit_plane` gave a wrong direction with `Ok` for a small set of points, for
  example points 1e-7 apart. For four points in one plane and about 1e-3 apart, a test gave a normal with an error of 7e-4. The change is in
  `geom/fit` and not in the solver: `eigen_system_jacobi` stops at the absolute limit 1e-12, and the numbers of its matrix have the unit length
  squared. Since SCX #970, which is on `main`, it always gives an answer for a symmetric matrix of three rows with entries of at most 2^437.
- `newton_back`: the early return for a round does not test that the iterate is finite. The start `[inf, 0]` can give `Ok(Some([inf, 10.0]))`.
- `Ivl::meet` gives `None` when the two intervals have a NaN at the same end. Its doc comment says that such an end sets no bound.
- `TripleProducts` gives a sign and a volume that look valid after a point that is not finite. Its doc comment demands finite points.
- `simplify` of `polyline` keeps the point that is farthest from the start of a loop. If a distance is a NaN, for example from two infinite
  coordinates, it can keep another point.
- `polyline::point_at` can leave its piece when two lengths differ by a factor of approximately 2^53.
- `line_line_closest_point` also gives `None` for some directions that are not parallel, because its test depends on the size of a direction.
- `degree_two` of `endpoint_incidence` can miss an edge in the last 1/1024 of the tolerance.
- `scale` of `polynomial` gives a wrong number for exponents from 2049. No wrong result of a public function was found.
- `BoxBasis::new` does not give a unit vector for a vector of approximately 1e-162. `bounding` also gives `None` for an infinite coordinate.
- `Verdict::Undecided` of the chain search also occurs when no part can be divided. Its doc comment does not say this.
- `Chain::of` gives the first path that it finds, and not `Ambiguous`, when the square of the reach overflows. For example, three points with gaps of
  1e200 and a reach of 1e300 have 8 paths that are as close.

A proof does not say all about the Rust code:

- `FixedHasher::write`: the Rattle text leaves out the length word after exactly 4 or 8 bytes, because the law of Rattle's `Hasher` demands it.
- `executor::map`: the Rattle text has the type `Slot` in place of `OnceLock`. The proof rests on the claim that `OnceLock` keeps the first value.
- `budget`: the `Stop` flag has no promise that it stays set. `Stopped` occurs only if some thread sets the flag at some time. No clause says that `is_set` leaves the flag as it is. An `unlimited()` budget does not make a loop end.

## Comparison of the texts

Each crate has a unit, and the rules of `compare.py` connect the two texts. On 2026-12-28, all 77 units agree with the text of the first
paragraph, and the command with `--part algo` ends with exit code 0.

The units have 2299 functions whose text the program accepts, and 33 functions in `different`. A function
in `different` has a proof, but the program does not accept its text: its unit gives the reason, and `Not proved` in the output names it. Many of
these functions have the same text, but they call a function of `different`. The crate with the most of them is `cdt` (13).

In five functions of `affine`, Rust adds the exponents of the type `Wide` with `+`, and Rattle has `wrapping_add` or `wrapping_sub`. The two texts are the
same only if no sum overflows. A law in `affine/specs/WideSums.antt` proves this for each sum that `Affine::inverse` makes. The program does not
read the law, thus `Not proved` in the output names these functions.

`core` of Rattle does not have each function of `f64`, for example `is_finite`. Some crates thus have their own function with the same name.
`compare.py` accepts only the texts in `replaced/known.py`, and `replaced/check.py` compares each of them with the function of Rust for many
numbers. This check is a test, not a proof.
