# Proofs of `scx-mass`: state

The subject is the certified volume of SCX: `enclose_volume` and `volume_sign` in `crates/scx-mass`. They return a range, and the exact volume
must be in it. These proofs are work in progress. **There is no proof yet that a complete range holds the volume of a body.** The proofs cover
the parts below, and each crate builds with no open goal.

The Rust text is that of SCX commit `3c5dafa1b9`, with one exception: `mass_closed` is about the repaired `closed.rs`, which is not in SCX yet.

| Part of `crates/scx-mass/src` | Crate | What is proved | Text comparison |
|---|---|---|---|
| `enclose.rs`: the signs, the bounds and the sum | `mass_sum` | the sum of the cells holds the sum of the exact values, and a sign is given only when the range decides it | yes, `unit.py` |
| `tseries.rs` | `mass_series` | each operation on two-variable series holds the exact operation, also for division | yes, `unit.py` |
| `enclose.rs`: one cell | `mass_cell` | the value of a cell with finite ends holds the double integral of a smooth function over the cell | no |
| `closed.rs` | `mass_closed` | the closed form for spheres, cylinders, cones and tori holds the double integral of the flux over a rectangle of angles (or heights), for any three stored axes. Not proved: that this is the integral over the rational parameters of `rect` and `rect_angles` | no, `unit_pending.py` |
| `patch.rs` | `mass_patch` | the series of a NURBS patch hold the exact surface. The premises about `KnotVector` and `NurbsSurface` are from a review of their constructors | no, `unit_pending.py` |
| `enclose.rs`: strips beside a line or a cut | `mass_strip` | the value that `strip_value` leaves in a cell holds the weighted flux of the strip from the edge to the true surface, on each way out. The premises are listed at the top of `specs/Premises.antt`, and `specs/Witness.antt` has three examples that meet all of them. Also proved: `overrun`, `slip`, `strays`, `line_hits`, `seams`, `speeds` and `cap_area`. The Rust text is SCX commit `c4a1b1b5b6`, which is not in SCX `main` yet. `largest`, `taylor`, `ruled_part`, `patches` and `crosses` are premises, not proved code | by a script that is not in this repository |

`python3 proofs/compare.py --scx DIR --part algo` compares the two crates with a `unit.py`. `DIR` is an SCX checkout. The script does not read a
`unit_pending.py`: it has no rules for these texts yet. So for `mass_cell`, `mass_closed` and `mass_patch`, only a review connects the Rust text to the
proved text. For `mass_strip`, a script that is not in this repository compares the texts token by token, with a list of accepted differences.

The crate `mass_joins` is about SCX commit `2734e06d2c`, which is not in SCX `main` yet. It has copies of `joins` and `curve_joins` of `breaks.rs`,
of `short_of` and `knot_inside` of `patch.rs`, of `KnotVector::span`, and of `within`, `middle`, `Engine::joins` and parts of `piece_ends`, `build`,
`slivers` and `span` of `enclose.rs`. `specs/Runs.antt` has the theorem: no corner of a trim is inside a run of a cell. The comparison
script is not in this repository, thus `compare.py` does not read this crate.

## Where the Rust code does not do what it promises

[SCX issue 953](https://github.com/tangency-labs/scx/issues/953) describes ranges that do not hold the exact volume, with their causes and
programs that show them. The crates `mass_closed` and `mass_strip` are the first parts of the proofs for the repairs.

## Not covered

- The walk over the faces, edges and vertices of a body, and that the boundary is closed.
- `flux.rs`, except the parts that `mass_closed` uses, and `breaks.rs`.
- The area, the centroid and the moments, which SCX gives as estimates.
