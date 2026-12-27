# Proofs of `scx-algo`: state

The subject is `crates/scx-algo` of SCX, and the parts of `crates/scx-num` that it calls. The Rust text is that of the local branch `algo-proofs`
of SCX. `python3 proofs/compare.py --scx DIR --part algo` compares the texts. Each crate has its unit in `proofs/CRATE/unit.py`.

States: **proved** (verdict build), **part** (some functions are proved), **lane** (work in progress), **-** (not started).

## Parts of `scx-num`

| Module | Crate | State |
|---|---|---|
| `interval`, `ring` | `interval` | lane: update to the present text, then the other functions |
| `vector3d`, `vector2d`, constants of `math` | `vectors` | lane |
| `hash` | `hash` | lane |
| `budget` | `budget` | lane |
| `error`, `limits` | `errors` | lane |
| `extent1d`, `extent2d`, `extent3d` | `extents` | - |
| `domain`, `tol` | | - |
| `frame`, `matrix`, `line`, `math` (`Affine`) | | - |
| `trig`, `taylor_model` | | - |
| `certified` | in `bernstein` | lane |
| `predicates`, `expansion`, `eft`, `fmath` | several | proved |

## Modules of `scx-algo`

| Module | Crate | State |
|---|---|---|
| `krawczyk` | `krawczyk` | part: the test itself; `newton`, `Invert` and the first and second order forms are open |
| `sort`, `geom/triangle` | `sort`, `triangle` | lane |
| `polynomial` | `polynomial` | lane |
| `bernstein` | `bernstein` | lane; the products wait for the speed change |
| `cdt`, `cdt/replay` | | speed change first |
| `box_tree` | | speed change first |
| `split_tree`, `hash_table`, `point_grid`, `point_set` | | - |
| `local_solve1d`, `local_solve_nd`, `global_solve`, `solution`, `ode`, `pseudo_box` | | - |
| `error`, `executor` | `errors` | lane for `error` |
| `geom/placement_chain`, `geom/placement_chain/search` | | - |
| `geom/datum`, `geom/datum_system`, `geom/datum_system/place` | | - |
| `geom/chain`, `geom/cylinder_circle`, `geom/plane_gap`, `geom/align_321`, `geom/fit`, `geom/loop_flatten` | | - |
| `geom/polyline`, `geom/paper_line`, `geom/flat_face`, `geom/footprint`, `geom/ball`, `geom/plane`, `geom/polygon` | | - |
| `geom/line`, `geom/segment_band`, `geom/endpoint_incidence` | | - |

## Results that a reader must know

- (none yet)
