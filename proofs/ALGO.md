# Proofs of `scx-algo`: state

The subject is `crates/scx-algo` of SCX, and the parts of `crates/scx-num` that it calls. The Rust text is that of the local branch `algo-proofs`
of SCX. `python3 proofs/compare.py --scx DIR --part algo` compares the texts. Each crate has its unit in `proofs/CRATE/unit.py`.

States: **proved** (the crate builds with no open goal; functions that `scx-algo` does not call are left out), **part** (some functions are open),
**lane** (work in progress), **-** (not started). A state says nothing about the comparison of the texts: see the last part.

## Parts of `scx-num`

| Module | Crate | State |
|---|---|---|
| `interval`, `ring` | `interval` | proved; three methods of `Ring`: lane |
| `vector3d`, `vector2d`, constants of `math` | `vectors` | part: `Vec3<Ivl>::{norm, unit}` and `Vec2::length_and_unit` are open |
| `hash` | `hash` | proved, but the text of `FixedHasher::write` differs |
| `budget` | `budget` | proved, without `Display` |
| `error`, `limits` | `errors` | proved |
| `extent1d`, `domain`, `tol` | `ranges` | proved |
| `extent2d`, `extent3d` | `extents` | lane |
| `frame`, `math` (`Affine`) | `affine` | lane |
| `trig`, `taylor_model` | `trig`, `taylor` | lane |
| `matrix` | | - |
| `certified` | in `bernstein` | lane |
| `predicates`, `expansion`, `eft`, `fmath` | several | proved |

## Modules of `scx-algo`

| Module | Crate | State |
|---|---|---|
| `krawczyk` | `krawczyk` | part: the test itself is proved; Newton, the inverses and the scaled bounds: lane |
| `sort` | `sort` | proved |
| `geom/triangle` | `triangle` | part: `delta`, `segment_distance`, `distance` are open |
| `executor` | `executor` | part: `Serial` and `map` are proved; `Scoped`: "at least one time", "complete" and "it ends" are open |
| `error` | `errors` | proved |
| `polynomial` | `polynomial` | lane |
| `bernstein` | `bernstein` | lane; the products wait for the speed change |
| `ode` | `ode` | lane |
| `local_solve1d` | `local_solve1d` | lane |
| `geom/placement_chain/search` | `chain_search` | lane |
| `point_grid`, `geom/loop_flatten`, `geom/endpoint_incidence` | same names | lane |
| `geom/{plane, line, segment_band, ball, polygon, footprint, polyline}` | `geom` | lane |
| `cdt`, `cdt/replay` | | speed change first |
| `box_tree` | | speed change first |
| `split_tree`, `hash_table`, `point_set` | | - |
| `local_solve_nd`, `global_solve`, `solution`, `pseudo_box` | | - |
| `geom/placement_chain` | | - |
| `geom/datum`, `geom/datum_system`, `geom/datum_system/place` | | - |
| `geom/chain`, `geom/cylinder_circle`, `geom/plane_gap`, `geom/align_321`, `geom/fit`, `geom/paper_line`, `geom/flat_face` | | - |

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

A proof does not say all about the Rust code:

- `FixedHasher::write`: the Rattle text leaves out the length word after exactly 4 or 8 bytes, because the law of Rattle's `Hasher` demands it.
- `executor::map`: the Rattle text has the type `Slot` in place of `OnceLock`. The proof rests on the claim that `OnceLock` keeps the first value.
- `budget`: the `Stop` flag has no promise that it stays set. An `unlimited()` budget does not make a loop end.
- `limits::fits` has a promise that does not name `size_of::<T>()`.

## Comparison of the texts

These units agree: `predicates`, `expansion`, `exact_signs`, `exact_dd`, `krawczyk`. The others use forms that `compare.py` does not read yet.
The lane `cmp` adds rules. Until `vectors` agrees, no unit that agrees compares the structs `Point2`, `Point3` and `Vec3`.
