# Proofs of `scx-mass`: state

The subject is the certified volume of SCX: `enclose_volume` and `volume_sign` in `crates/scx-mass`. They return a range, and the exact volume
must be in it. These proofs are work in progress. **There is no proof yet that a complete range holds the volume of a body.** The proofs cover
the parts below, and each crate builds with no open goal.

The Rust text is that of SCX commit `3c5dafa1b9`, but for the crates that are about repairs. The repairs are pull requests that are not in SCX
`main` yet: `mass_closed` is about SCX #962, `mass_joins` about SCX #1020 and #1029, and `mass_strip` about SCX #1030. `mass_rim`, `mass_cuts` and
`mass_links` are about SCX #1040, the cells of a face along a line of its net.

An agent that did not write the proofs has looked for contracts that say less than their text. It repaired three clauses. "Proved" here never
means that a range is narrow: the whole line is always a correct answer.

| Part of `crates/scx-mass/src` | Crate | What is proved | Text comparison |
|---|---|---|---|
| `enclose.rs`: the signs, the bounds and the sum | `mass_sum` | the sum of the cells holds the sum of the exact values, and a sign is given only when the range decides it | yes, `unit.py` |
| `tseries.rs` | `mass_series` | each operation on two-variable series holds the exact operation, also for division | yes, `unit.py` |
| `enclose.rs`: one cell | `mass_cell` | the value of a cell with finite ends holds the double integral of a smooth function over the cell | no |
| `closed.rs` | `mass_closed` | the closed form for spheres, cylinders, cones and tori holds the double integral of the flux over a rectangle of angles (or heights), for any three stored axes. Not proved: that this is the integral over the rational parameters of `rect` and `rect_angles` | no, `unit_pending.py` |
| `patch.rs` | `mass_patch` | the series of a NURBS patch hold the exact surface. The premises about `KnotVector` and `NurbsSurface` are from a review of their constructors | no, `unit_pending.py` |
| `enclose.rs`: strips beside a line or a cut | `mass_strip` | the value that `strip_value` leaves in a cell holds the weighted flux of the strip from the edge to the true surface, on each way out. The premises are listed at the top of `specs/Premises.antt`, and `specs/Witness.antt` has three examples that meet all of them. Also proved: `overrun`, `slip`, `strays`, `line_hits`, `speeds` and `cap_area`. The area that `seams` returns holds the sum of the bounds of all slits and corners; that this sum holds the flux over a face is not proved yet. The Rust text is SCX commit `c4a1b1b5b6`, which is not in SCX `main` yet. `largest`, `taylor`, `ruled_part`, `patches` and `crosses` are premises, not proved code | by a script that is not in this repository |
| `enclose.rs`: a span cell whose box passes a line | `mass_rim` | the value of `span` holds the weighted integral of the cell also where `rim` reads it by the formula of one patch. The premises are in one record at the top of `specs/Witness.antt`, with two examples that meet all of them. Also proved: to make the running sums new changes no cell | by a script that is not in this repository |
| `breaks.rs`: `net_lines`; `enclose.rs`: `rough`, `crosses` and `patches` | `mass_cuts` | the parts of a box are the box cut at the lines, and no line that `net_lines` goes through is inside a part. That it goes through each copy of a knot is proved for a range at most 2^20 periods away, and a knot more than 2^-28 periods past the first one. For a surface that is not a net, nothing is said about its lines | by a script that is not in this repository |
| `breaks.rs` and `enclose.rs`: the joins and the runs | `mass_joins` | no corner of a trim or of an edge is inside a run, or the run is read with a bound that permits a corner (see below) | by a script that is not in this repository |
| `enclose.rs`: `slivers`, `net_range`, `spans_over` and `span_range` | `mass_slivers` | the range of a sliver holds its part of the cell, also with a corner of the trim inside (see below) | by a script that is not in this repository |
| `enclose.rs`: `cuts` and `hidden` of `span` | `mass_links` | where `rim` reads a cell, no knot of the trim across which it is less than `n` times smooth is inside, also for a moved pcurve. The same for a run of a strip that is not coarse. `specs/Witness.antt` has examples | by a script that is not in this repository |

`python3 proofs/compare.py --scx DIR --part algo` compares the two crates with a `unit.py`. `DIR` is an SCX checkout. The script does not read a
`unit_pending.py`: it has no rules for these texts yet. So for `mass_cell`, `mass_closed` and `mass_patch`, only a review connects the Rust text to the
proved text. For `mass_strip`, a script that is not in this repository compares the texts token by token, with a list of accepted differences.

The crate `mass_joins` has the text of SCX commit `3b3fa5c5fd`. The first lines of `src/lib.rt` have the list of the
copied functions. The comparison script is not in this repository, thus `compare.py` does not read this crate. The theorems:

- `specs/Runs.antt`: no corner of a trim is inside a run of a span cell, where the parameter of the trim is not moved. The runs cover only the part
  of a cell that `slivers` leaves. A corner in a narrow part that `slivers` takes off is not covered yet.
- `specs/Moved.antt`: `loose` is false only if no true corner of a moved pcurve is inside the run. The true corner is the exact place, which in
  general is not a float. The proof does not use the places that `sure_joins` gives.
- `specs/Summed.antt`: a run of a strip cell has no corner of the pcurve or of the edge inside, or it takes the coarse bound. If each run has a
  bound that holds its flux, the value of the cell holds the flux over the cell.
- `specs/Corners.antt`: a run with a corner inside needs only a range that holds the first derivative on both sides of the corner.

The bound of one run (`Engine::strip_value`, `Engine::series_part`) is a premise. No proof connects these functions to `specs/Corners.antt`.

What `mass_strip` proves of `seams` (`specs/Sewn.antt`, `specs/Sewing.antt`, `specs/Capped.antt`): the flux through all slits and all corner holes that
one face reaches is at most the area times the reach that `seams` returns. The range that `prepare` and `caps_bound` make of all faces holds this
flux and that of the caps. `specs/Plaid.antt` has an example with two lines in each direction. Not proved: that the faces, the strips, the slits, the
holes and the caps close together.

**A known hole of the strips:** `path_law` adds the cells' own fluxes. If the path crosses a line whose two sides are apart exactly at the common end of
two cells, and both boxes stop on the line, no cell has the triangle there. SCX #1030 does not repair this yet.

`mass_slivers` has the text of `spans_over`, `net_range`, `span_range` and `slivers` from SCX commit `2734e06d2c`:

- `specs/Total.antt`: the range of `slivers` holds the flux of the parts that it takes off, with any number of corners of the trim inside.
- `specs/Covered.antt`: with a range of the rest, it holds the flux of the full cell.
- `specs/Curve.antt`: a hull over all knot spans that a box meets holds the path, and the derivative on both sides of each knot inside.
- `specs/Witness.antt`: an example with a corner inside a sliver meets all premises.

**Open premise:** `Spanwise` in `specs/Curve.antt`. It says that `patch::coeffs2` returns such a hull. Its place in the code is `centred_in` (`patch.rs`),
`Curve2::enclose_derivs_over`, `NurbsCurve::pieces` and `hull_with`. No proof has the text of these functions. The range of `span_g` over one knot span of the
surface is a premise too, and so is a sum in `span_range` that does not overflow.

`mass_links` connects `mass_joins` to `mass_rim` and `mass_strip`. One step stays a premise: that a NURBS curve has a derivative over a cell
without such a knot inside.

## Where the Rust code does not do what it promises

[SCX issue 953](https://github.com/tangency-labs/scx/issues/953) describes ranges that do not hold the exact volume, with their causes and
programs that show them. The crates `mass_closed`, `mass_joins`, `mass_strip`, `mass_rim`, `mass_cuts` and `mass_links` are the
first parts of the proofs for the repairs.

## Not covered

- The walk over the faces, edges and vertices of a body, and that the boundary is closed.
- `flux.rs`, except the parts that `mass_closed` uses, and the parts of `breaks.rs` that are not in the table.
- The area, the centroid and the moments, which SCX gives as estimates.
