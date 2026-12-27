# Proofs of `scx-algo`: state

The subject is `crates/scx-algo` of SCX, and the parts of `crates/scx-num` that it calls. The Rust text is that of the local branch `algo-proofs`
of SCX. `python3 proofs/compare.py --scx DIR --part algo` compares the texts. Each crate has its unit in `proofs/CRATE/unit.py`.
That branch is not public, so only a person who has it can run this command. `python3 proofs/compare.py` alone needs no other repository.

States: **proved** (the crate builds with no open goal; functions that `scx-algo` does not call are left out), **part** (some functions are open),
**lane** (work in progress), **-** (not started). A state says nothing about the comparison of the texts: see the last part.

## Parts of `scx-num`

| Module | Crate | State |
|---|---|---|
| `interval`, `ring` | `interval` | proved |
| `vector3d`, `vector2d`, constants of `math` | `vectors` | proved |
| `hash` | `hash` | proved, but the text of `FixedHasher::write` differs |
| `budget` | `budget` | proved, without `Display` |
| `error`, `limits` | `errors` | proved |
| `extent1d`, `domain`, `tol` | `ranges` | proved |
| `extent2d`, `extent3d` | `extents` | proved |
| `frame`, `math` (`Affine`) | `affine` | proved for the functions that `scx-algo` calls |
| `trig`, `taylor` | `trig`, `taylor` | proved |
| `matrix` | `matrix` | proved for the solvers that `scx-algo` calls; no error bounds |
| `certified` | in `bernstein` | proved |
| `predicates`, `expansion`, `eft`, `fmath` | several | proved |
| `fmath::unit2` | `fmath_unit` | proved: each component is the nearest float |

## Modules of `scx-algo`

| Module | Crate | State |
|---|---|---|
| `krawczyk` | `krawczyk` | proved |
| `sort` | `sort` | proved |
| `error` | `errors` | proved |
| `executor` | `executor` | proved: `Scoped` calls each item, and `map` gives the values in index order; open: `Scoped::scope` ends (`std::thread::scope` is partial in the library), and `map` with a `&dyn Executor` is not `None` |
| `polynomial` | `polynomial` | proved, but the order of the roots of `solve_cubic` and `solve_quartic` is a lane |
| `bernstein` | `bernstein` | proved; the meaning of the error bound is proved for sums, products and determinants, and is a lane for the other operations |
| `ode` | `ode` | proved |
| `local_solve1d` | `local_solve1d` | proved |
| `point_grid` | `point_grid` | proved |
| `split_tree`, `hash_table` | same names | proved |
| `pseudo_box` | `pseudo_box` | proved: the formulas repeat the float operations of the code |
| `cdt` | `cdt` | part: the mesh, the location, the insertion, the end of the flips and `cdt/replay` are proved; the constraints, the order and the whole triangulation are lanes |
| `box_tree` | `box_tree` | proved, but not that the centre of an `Item` is 0 past the last axis |
| `point_set` | `point_set` | proved |
| `global_solve`, `solution` | same names | proved |
| `local_solve_nd` | `local_solve_nd` | proved; `solve` needs `N * max_iter < 2^64` |
| `geom/{plane, line, segment_band, ball, polygon}` | `geom` | proved |
| `geom/{footprint, polyline}` | `geom` | proved, but not that `path_runs_inside` and `simplify` end (contracts of `Flatten` and `Peekable` in the library) |
| `geom/{cylinder_circle, flat_face}` | same names | proved |
| `geom/{triangle, loop_flatten, endpoint_incidence, fit, plane_gap, align_321, datum}` | same names | proved |
| `geom/chain`, `geom/paper_line` | `chain`, `paper_line` | proved; the bound of the closure of `tangent_chain_order` is `Unconditional` |
| `geom/placement_chain/search` | `chain_search` | proved: the law of the readings of `Chain` is an assumption; an unlimited budget needs a box of at most 2^63 cells |
| `geom/placement_chain`, `geom/datum_system` | same names | lane |

The list `not_proved` in each `unit.py` gives the promises that a proved crate does not make.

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
- `solve_quartic` lost real roots near a triple critical point, or gave one root two times. The branch `algo-proofs` of SCX has the repair.
- `solve_linear_system` can give infinities for a matrix that is regular.
- `elevate` stopped the program for very large degrees. The branch `algo-proofs` of SCX has the repair.
- `unit2` rounded incorrectly at the midpoint below the least normal number. The branch `algo-proofs` of SCX has the repair.
- `Chain::of` calls itself one time for each piece: 60,000 pieces overflow a stack of 8 MiB.
- `align_321` refuses finite points at 1e155, and `rms` can be infinite in an `Ok`.
- `datum`: parallel directions often give an `Ok` with an axis that is only rounding noise (`plane_new`, `plane_from_axes`).
- `pseudo_box`: `project_to_plane` with `Projection::Rotation` uses the wrong plane, `add_rotated_edge_extrema` gives the coefficients of its
  quadratic in the wrong order, and `are_disjoint` can be true for flat boxes that cross, far from the origin.
- `ObjsInVoxels::find_coincident_pairs` finds only the pairs that share a voxel.
- `TmN::recip` can give a coefficient that holds no number; the remainder then has no limit in all cases that were found.
- `flat_face`: `shadow` leaves out a local coordinate that is a NaN; `flush_gap` with `facing` 0 can refuse an exactly opposite normal, because of rounding;
  `face_onto_plane` near 1.7e308 can give an infinite offset or a turn with a NaN.
- `solution::add_sorted` does not always keep the order that its doc comment gives.
- `Ball::enclosing` does not always hold every finite point, and it is not always the smallest ball. Both are rare below 1e75.
- `flatten_closed_loops` counts a loop that is not flat as flattened for a very large tolerance, and a side of 1e155 gives a NaN.
- `cdt`: the count of uses of an edge stops at 255, so 256 or more uses give a false parity. `circumcentre` can be `None` for points
  that are not in a line, and can be `Some` for three points in a line.
- `point_set`: the hull can have more vertices than input points. The float winding number can be wrong for a point near an edge.
- `local_solve_nd`: `Best` is not always the best point, and `Root` can hold an infinity or a NaN.
- `sv_decompose` can give a wrong result with `Ok` for a matrix that is not regular. Only tests call it.
- `Affine::inverse` can give a map that is not finite. A rotation about a very short or very long axis is not about that axis.
- `Verdict::Undecided` of the chain search also occurs when no part can be divided. Its doc comment does not say this.

A proof does not say all about the Rust code:

- `FixedHasher::write`: the Rattle text leaves out the length word after exactly 4 or 8 bytes, because the law of Rattle's `Hasher` demands it.
- `executor::map`: the Rattle text has the type `Slot` in place of `OnceLock`. The proof rests on the claim that `OnceLock` keeps the first value.
- `budget`: the `Stop` flag has no promise that it stays set. An `unlimited()` budget does not make a loop end.
- `limits::fits` has a promise that does not name `size_of::<T>()`.

## Comparison of the texts

These units agree: `predicates`, `expansion`, `exact_signs`, `exact_dd`, `krawczyk`. The others use forms that `compare.py` does not read yet.
The lane `cmp2` adds rules. Until `vectors` agrees, no unit that agrees compares the structs `Point2`, `Point3` and `Vec3`.
