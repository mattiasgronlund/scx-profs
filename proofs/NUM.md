# Proofs for the rest of `scx-num`: state

Base: `bbe0380` of `algo-proofs`. The numbers are code lines in function bodies, without comments and tests.
`line` and the first part of `matrix` (all but the singular value decomposition) belong to the work on `scx-algo`.

| Module | Functions | Lines | Lane | State |
|---|---|---|---|---|
| `rational.rs` | 53 | 639 | rational | text and proofs in work |
| `units.rs` | 22 | 69 | cert | text and proofs in work |
| `invert.rs` | 4 | 16 | cert | text and proofs in work |
| `cert.rs` | 22 | 130 | cert | text and proofs in work |
| `cert/owed.rs` | 0 | 0 | cert | text and proofs in work |
| `cert/debts.rs` | 13 | 87 | cert | text and proofs in work |
| `cert/fork.rs` | 37 | 253 | cert | text and proofs in work |
| `small_matrix.rs` | 8 | 124 | small | text and proofs in work |
| `polygon.rs` | 3 | 26 | small | text and proofs in work |
| `exact_sum.rs` | 6 | 26 | small | text and proofs in work |
| `series.rs` | 43 | 340 | - | not started |
| `transform.rs` | 32 | 224 | - | not started |
| `motion2.rs` | 21 | 129 | - | not started |
| `motion3.rs` | 7 | 112 | - | not started |
| `mesh_edit.rs` | 8 | 56 | - | not started |
| `math.rs` | 123 | 1597 | - | not started |
| `periodic_extent1d.rs` | 20 | 295 | - | not started |
| `affine_fit.rs` | 12 | 154 | - | not started |
| `regularized.rs` | 5 | 127 | - | not started |
| `ordered_solve.rs` | 20 | 436 | - | not started |
| `dense.rs` | 6 | 146 | - | not started |
| `banded.rs` | 5 | 124 | - | not started |
| `qp.rs` | 17 | 388 | - | not started |
| `jet/interval.rs` | 29 | 158 | - | not started |
| `jet/surface.rs` | 7 | 48 | - | not started |
| `matrix.rs` | 33 | 795 | - | not started |

Later: functions that `scx-algo` does not call in `vectors`, `extents`, `ranges`, `errors`, `ring`, `trig`, `certified`, `eft`, and the small
remaining functions of `fmath` (`sin_cos_terms`, `exact_product`, `less_product`, `round_ball_or`, `round_scaled_or`).

Base for the `fmath` parts: `main` at the tag `slow-2`. A new crate with its own copy of `two_prod` or `two_prod_err` needs an entry in
`fmath_links`, or `compare.py` stops with an error. `exact_product` and `less_product` can use the promises of `fmath_split`.
The `scx-algo` work proves `unit2` and `Vec2::length_and_unit`, and it changes `interval` and `triangle` now.
