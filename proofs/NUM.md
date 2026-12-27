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
| `small_matrix.rs` | 8 | 124 | small | proved; the text waits for rules in `compare.py` |
| `polygon.rs` | 3 | 26 | small | proved; the text waits for rules in `compare.py` |
| `exact_sum.rs` | 6 | 26 | small | proved; the text waits for rules in `compare.py` |
| `series.rs` | 43 | 340 | series | text and proofs in work |
| `transform.rs` | 32 | 224 | place | text and proofs in work |
| `motion2.rs` | 21 | 129 | motion | text and proofs in work |
| `motion3.rs` | 7 | 112 | motion | text and proofs in work |
| `mesh_edit.rs` | 8 | 56 | motion | text and proofs in work |
| `math.rs` | 123 | 1597 | - | not started |
| `periodic_extent1d.rs` | 20 | 295 | place | text and proofs in work |
| `affine_fit.rs` | 12 | 154 | - | not started |
| `regularized.rs` | 5 | 127 | - | not started |
| `ordered_solve.rs` | 20 | 436 | - | not started |
| `dense.rs` | 6 | 146 | - | not started |
| `banded.rs` | 5 | 124 | - | not started |
| `qp.rs` | 17 | 388 | - | not started |
| `jet/interval.rs` | 29 | 158 | - | not started |
| `jet/surface.rs` | 7 | 48 | - | not started |
| `matrix.rs` | 33 | 795 | - | the part of `scx-algo` is proved; the rest is not started |

Rest of `matrix`, to add in new files of `proofs/matrix`: `EigenSystem`, `eigen_system_jacobi`, the singular value decomposition, `transpose`,
`pythag`, `vget`, `vset`, `from_row_major`, `num_rows`, `num_columns`, `as_slice`, `row`, `row_mut`, `set_size`.

Later: functions that `scx-algo` does not call in `vectors`, `extents`, `ranges`, `errors`, `ring`, `trig`, `certified`, `eft`, and the small
remaining functions of `fmath` (`sin_cos_terms`, `exact_product`, `less_product`, `round_ball_or`, `round_scaled_or`).

Base for the `fmath` parts: `main` after the merge of `ln_gamma` (now `erfc-1`). That merge removes `round_ball_or`, and perhaps `round_or` and
`round_scaled_or`: they need a proof only if the Rust text keeps them. A new crate with its own copy of `two_prod` or `two_prod_err` needs an entry in
`fmath_links`, or `compare.py` stops with an error. `exact_product` and `less_product` can use the promises of `fmath_split`.
The `scx-algo` work proves `unit2` and `Vec2::length_and_unit`, and it changes `triangle` now.

After the lane `tay2` of the `scx-algo` work is merged (it changes `Ring::holds`): `jet`, `TmN::{sqrt_tm, from_poly, from_points, mid_poly,
with_rem, add_ivl, at}`, and `TayScalar` and `GnScalar` for `TmN`. `Ranged` and `Trig` for `f64` can start before. `trig` is in `algo-proofs` from `debf135`.

## Differences between doc comments and code

- `polygon::signed_area`: "0 for fewer than three points" is false. The point (1e200, 1e200) alone gives NaN, and the empty ring gives -0.0.
- `small_matrix::inverse_3x3`: the error comes for |det| <= 1e-12, not only for a zero determinant: diag(1e-5, 1e-5, 1e-5) gives an error.
- `exact_sum::divided_by`: "within one unit in the last place" is proved only when the last term of the exact sum is not too large against the
  total (`Firm n`; the size of the error grows with n). There is no condition on the divisor. No counterexample in the Rust code is known.
