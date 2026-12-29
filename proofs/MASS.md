# Proofs of `scx-mass`: state

The subject is the certified volume of SCX: `enclose_volume` and `volume_sign` in `crates/scx-mass`. They return a range, and the exact volume
must be in it. These proofs are work in progress. **There is no proof yet that a complete range holds the volume of a body.** The proofs cover
the parts below, and each crate builds with no open goal.

Five crates have the text of SCX `main` at `9628029190`: `mass_sum`, `mass_series`, `mass_closed`, `mass_slivers` and `curve_eval`. The repairs SCX #962, #1020
and #1080 are in it. `mass_sum` has the new sum of the cells, with an exact remainder and one rounding at the end (`summed`).

**The other crates are about our versions of repairs that are on SCX `main` now with changes by the maintainers. They are not about the text of `main`.** `mass_joins` is
about SCX #1020 and #1029, and `mass_strip` and `mass_patch` about SCX #1030. `mass_cell`, `mass_rim` and `mass_links` are about SCX #1040, the cells of a face along a line of
its net. `mass_cuts`, `mass_slit` and `mass_slit_whole` are about SCX commit `2572d42bf5`: the text of SCX #1040 with the repair of a face that goes 64 times or more round a
closed net (#1068), that of a slit in a face (#1365), and that of a span that has no float on a moved copy of its net (#2150). The file `pairs.py` of a crate has the commit.

At `94b35ca2b2`, these results do not apply to the text of `main`:

- `mass_links` proves that no hidden corner is inside a cell that `rim` reads. On `main`, `rim` also reads a cell with a corner inside. `mass_rim` is about the older rule of `rim`, and
  its premise that the trim has a derivative over the cell (`Runs`) is not true for such a cell.
- On `main`, the list of `net_lines` can stop after a given number of lines. No theorem is about a list that stops.
- On `main`, a face of 64 periods or more whose net has a short span has no bound. The theorems on the lost spans of such a face are about a way that the code does not take now.
- On `main`, a face can go past an open end of its net, and the gap of a cut grows there (`NurbsSurface::cut_gap_over`). The premises of `mass_slit` on the end rows do not have this.

A separate review looked for contracts that say less than their text. Three clauses were repaired. "Proved" here never
means that a range is narrow: the whole line is always a correct answer.

| Part of `crates/scx-mass/src` | Crate | What is proved | Text comparison |
|---|---|---|---|
| `enclose.rs`: the signs, the bounds and the sum | `mass_sum` | the sum of the cells holds the sum of the exact values, and a sign is given only when the range decides it. This is for any number of cells, and also after an overflow or a NaN | yes, `unit.py` and `pairs.py` |
| `tseries.rs` | `mass_series` | each operation on two-variable series holds the exact operation, also for division. A coefficient that is exactly 0 has one correct result, and `specs/Refused.antt` has examples of a result that the promise refuses | yes, `unit.py` |
| `enclose.rs`: one cell | `mass_cell` | the value of a cell with finite ends holds the double integral of a smooth function over the cell, with the Taylor form about any finite centre. The code takes `middle`: for two finite ends in order, it is at the low end or above it, and below the high end (`smooth_run` in `specs/Enclosure.antt`) | yes, `pairs.py` |
| `closed.rs` | `mass_closed` | the closed form for spheres, cylinders, cones and tori holds the double integral of the flux over a rectangle of angles (or heights), for any three stored axes. Not proved: that this is the integral over the rational parameters of `rect` and `rect_angles` | yes, `pairs.py` |
| `patch.rs` | `mass_patch` | the series of a NURBS patch hold the exact surface. The premises about `KnotVector` and `NurbsSurface` are from a review of their constructors | yes, `pairs.py` |
| `enclose.rs`: strips beside a line or a cut | `mass_strip` | the value that `strip_value` leaves in a cell holds the weighted flux of the strip from the edge to the true surface, on each way out. The premises are listed at the top of `specs/Premises.antt`, and `specs/Witness.antt` has three examples that meet all of them. Also proved: `overrun`, `slip`, `strays`, `line_hits`, `speeds` and `cap_area`. The area times the reach that `seams` returns holds the flux through all slits and corner holes that one face reaches. Not proved: that the faces, the strips, the slits, the holes and the caps close together. The Rust text is SCX commit `c4a1b1b5b6`, our version of SCX #1030, and not that of SCX `main`. `largest`, `taylor`, `ruled_part`, `patches` and `crosses` are premises, not proved code | yes, `pairs.py` |
| `enclose.rs`: the strips of a face with a slit (`Slits`, `Passed`, `overrun`, `strip_value`) | `mass_slit` | the sum of the cells of a path holds the flux of the full strip, with the triangles at the common ends of the cells. This has open premises (see below) | yes, `pairs.py` |
| `enclose.rs`: the sum over the faces (`prepare`, `caps_bound`, `total`, and the caps in `walk` and `walk_loop`) | `mass_slit_whole` | the range of the volume holds the flux through all caps, slits and holes of all faces, the values of the faces taken whole, and one number for each cell. It also has one theorem each for a cell, a strip and the slits of a face, with the premises that no proof gives (see below) | yes, `pairs.py` |
| `enclose.rs`: a span cell whose box passes a line | `mass_rim` | the value of `span` holds the weighted integral of the cell also where `rim` reads it by the formula of one patch. The premises are in one record at the top of `specs/Witness.antt`, with two examples that meet all of them. Also proved: to make the running sums new changes no cell | yes, `pairs.py` |
| `breaks.rs`: `told` and `net_lines`; `enclose.rs`: `rough`, `long`, `crosses` and `patches` | `mass_cuts` | the parts of a box are the box cut at the lines, and no line of any copy of the net is inside a part (see below). For a surface that is not a net, nothing is said about its lines | yes, `pairs.py` |
| `breaks.rs` and `enclose.rs`: the joins and the runs | `mass_joins` | no corner of a trim or of an edge is inside a run, or the run is read with a bound that permits a corner (see below) | yes, `pairs.py` |
| `enclose.rs`: `slivers`, `net_range`, `spans_over` and `span_range` | `mass_slivers` | the range of a sliver holds its part of the cell, also with a corner of the trim inside (see below) | yes, `pairs.py` |
| `patch.rs`: `coeffs2` and `centred_in`, with what they call in `scx-curve` (`hull.rs`, `curve.rs`) and `scx-nurbs` (`eval_over.rs`) | `curve_eval` | the ranges of a trim over a range in its domain hold the point and each derivative, from both sides of each knot, for a trim without weights. `boxes_over` with `hodograph_boxes`: the same for the derivatives of a trim with weights (see below) | yes, `pairs.py`, but for three parts (see below) |
| `enclose.rs`: `cuts` and `hidden` of `span` | `mass_links` | where `rim` reads a cell, no knot of the trim across which it is less than `n` times smooth is inside, also for a moved pcurve. The same for a run of a strip that is not coarse. `specs/Witness.antt` has examples | yes, `pairs.py` |

`DIR` is an SCX checkout that has the commits. Four of the commits are not on SCX `main`. They are the heads of our pull requests, and
this command gets them:

    git -C DIR fetch origin pull/1029/head pull/1030/head pull/1040/head pull/2150/head

Two programs compare the Rust text with the proved text, token by token:

- `python3 proofs/compare.py --scx DIR --part algo` compares the two crates with a `unit.py`.
- `python3 proofs/compare_mass.py --scx DIR` compares the crates with a `pairs.py`. This file has each accepted difference: the exact tokens, at one
  place, with the reason. `--list` prints them. `--self-test` changes each token, and the program must see each change.

What `compare_mass.py` does not show:

- that a premise is true of the code that a trait stands for. The output names each Rattle function without a Rust text, with the reason;
- the parts of a function that a crate does not have. The output has the number of the tokens. For example, `mass_rim` has `integrand` only for
  `top = false`, and `mass_strip` does not have `largest`, `taylor` and `ruled_part`;
- the order in which `near_line` of `mass_links` calls the parts of `span`. Only a review connects this order to the Rust text;
- one text for all crates: they are about different commits. In SCX #1040, `strip_value` takes the middle of a cell from the function `middle`.
  `mass_strip` has the older line `t0 + (t1 - t0) / 2.0` there. All its other functions have the same text in SCX #1040.

The program also compares the fields and the variants of the types. A field that a crate does not have is a listed difference.

The crate `mass_joins` has the text of SCX commit `3b3fa5c5fd`. The first lines of `src/lib.rt` have the list of the copied functions. The theorems:

- `specs/Runs.antt`: no corner of a trim is inside a run of a span cell, where the parameter of the trim is not moved. The runs cover only the part
  of a cell that `slivers` leaves. For a corner in a narrow part that `slivers` takes off, see `mass_slivers` below, with its open premise.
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

**A hole of the strips in this crate:** `path_law` adds the cells' own fluxes. If the path crosses a line whose two sides are apart exactly at the common end of
two cells, and both boxes stop on the line, no cell has the triangle there. SCX #1030 did not repair this. SCX #1365 repaired it, and it is on `main`.
`mass_strip` has the text before that repair. `mass_slit` has the triangle.

`mass_slit` has the text of SCX commit `2572d42bf5`. A closed net can have a gap between its end rows: a slit in the face. The theorems:

- `specs/Path.antt`: the sum of the cells holds the flux of the full strip. At a common end, the left cell takes the step over the line of `u`, and the
  right cell the step over the line of `v`. `specs/Witness.antt` has two cells whose common end is on the crossing of two open lines. The theorem
  refuses the result 0 there, and the result with only one of the two triangles.
- `specs/Taking.antt`: each way out of `strip_value` leaves such a cell. The premises are at the top of this file.
- `specs/Reading.antt`: `read` keeps the parameter of the trim, and the box starts below the upper end of the face's range.
- `specs/GridLines.antt`: `apart` bounds the distance of the two sides of each line of the closed box, and these bounds sum to the number of `met` at most.
- `specs/GridPast.antt`: `off` and `turn` of `overrun` bound the way from the formula to the surface and its speed. Each line has its own gap.
- `specs/GridTimes.antt`: a cell takes the step of one line `hits` times at most, with the steps at its two ends.
- `specs/GridTaking.antt`: `cell_taken`, the theorem for one cell from the premises that are left.
- `specs/GridRefused.antt`: an example that meets all these premises. A net with a real gap has its cut crossed inside a cell. The theorem refuses the
  value 0 and the flux without the triangle.
- `specs/LinkPath.antt`: `strip_law`, one theorem from the cells to the strip. The sum of what `strip_value` leaves in the cells holds the flux of the
  full strip, from the premises of each cell and of the common ends. `specs/LinkRefused.antt` has two cells that meet exactly on a cut. The theorem
  refuses the flux without the triangle.
- `specs/LinkNumber.antt`: the high end of the step is a number. The low end is a NaN where a gap has no limit, and `cell_taken` covers this case.
- `specs/LinkLines.antt`: the list of `met` has each line of the closed box, from `every_line` of `mass_cuts`.
- `specs/LinkPad.antt`: the two places of a line are within the pad of `slip`.
- `specs/LinkCopy.antt` and `specs/LinkRead.antt`: `apart` reads the formulas of the two parts beside a line, from the contract of `own_copy`.
- `specs/LinkTold.antt`: `every_line` of `mass_cuts` also gives the lists of `seams`, and `times_law` the count of the copies in a long range.
- `specs/Ribbon.antt`: the flux through the slit over one piece of one line.
- `specs/FaceSewing.antt`: `seams_hold`, the flux through all slits and all holes of one face is at most the area times the reach that `seams` returns.
- `specs/FaceGaps.antt` and `specs/LinkRange.antt`: `Slits::of` takes a gap as 0 only where no cut is strictly inside the range of the face. This range
  holds the box of the loops, and the end of each join of each loop.
- `specs/FaceWay.antt` and `specs/FaceOutline.antt`: `gap_at` and `image_length` count the step at each cut. `specs/FaceReach.antt` has the reach of a strip.

**Lost spans.** On a moved copy of a net, two different knots can become one float. No float reads the span between them. `lost_spans` finds these spans, and
`Slits::lost` bounds the way and the area over them. `specs/FaceCount.antt` has an input with a wrong volume for the text before this repair. The theorems:

- `specs/LostBetween.antt` and `specs/LostTold.antt`: the list of `lost_spans` for the float of a line has each such span.
- `specs/LostSides.antt`: `own_copy` reads two spans, one on each side of a line. They are one span, or the first one ends on the float of the line and the second one
  starts there. `specs/LostPath.antt`: then each span between the two is in the list, also over the cut between two copies.
- `specs/LostWay.antt` (`moves_law`) and `wall_law` in `specs/LostPath.antt`: the surface moves over these spans by the way of the code at most.
- `specs/LostNear.antt`: each knot with the float of a line has its exact place one pad from this float at most.
- `specs/LostHeld.antt` (`held_law`): the numbers of `Slits::lost` hold for a chain of lost spans of any length. The way before the cut and the way after it are together no
  more than the way of the code, and the flux through the spans is no more than the area times the height. `specs/LostShares.antt` gives each span its part.

**Lost spans in a face of 64 periods or more.** The code has only the lines of the own copy there, and a copy that is far out can lose more spans than the own copy.
`Slits::lost` does not find these. But the box of a line, one pad wider, has them on the own copy, and the gap of the line is two pads times their speed. The theorems:

- `specs/LostFar.antt` (`place_half`, `cut_half`): each knot is half a pad from its float at most, on each copy that a float can count.
- `specs/FaceSewn.antt` (`shared_law`): a line has the parts of the slits beside it, if they are two pads wide together at most (the case `shared` of `Main`).
- `specs/WholeFar.antt` of `mass_slit_whole` (`far_main`): from the net to this case. `run_shared` divides a full slit between the knots that have its float. `unread_row`: if the
  copy 1 loses its first span, `Slits::lost` has the speed along the first row. `told_at` in `specs/LostTold.antt` proves that `lost_spans` looks at the float of the cut.
- `specs/ExampleFar.antt` of `mass_slit_whole`: a face of 100 periods. Only the copies from 64 on lose the short span. All premises hold, and `seams_whole` refuses each area up
  to 1/16 with a reach up to 4. The pads and the gap without the short span have an area of less than 1e-7.

The contracts have the text of `cuts` and `long` of the code, not a premise in their place. The functions that call `cuts` are partial in Rattle.
`specs/WholeEnds.antt` of `mass_slit_whole` has the list of all loops, and the proof that the two walks over the copies end where `told` accepts the range.

`mass_slit_whole` joins these parts. Each theorem has one record of premises, with the reasons at the top of its file:

- `specs/WholeCell.antt`: `cell_whole`, for one cell. `specs/WholeStrip.antt`: `strip_whole`, for one strip. The sum of the cells holds the flux of the full
  strip, with a triangle at each line that the trim crosses.
- `specs/WholeFace.antt`: `seams_whole`, for the slits and the holes of one face, also of 64 periods or more, with lost spans on any copy (see below for the premises).
- `specs/WholeWall.antt` (`walled_of`) and `specs/WholeHeld.antt` (`main_of`): the lost spans on a line, for a cell and for the slit of a face. No premise says that two knots
  have two floats.
- `specs/Volume.antt`: the contract of `prepare`. `caps` holds the flux through the caps, the slits and the holes of all faces, plus the values of the faces that
  are taken whole. `specs/Refused.antt` has the results that it refuses.
- `specs/WholeVolume.antt`: `volume_whole`. The result of `total` holds the sum of these fluxes and of the share of each cell.
- `specs/ExampleStrip.antt`, `specs/ExampleFace.antt` and `specs/ExampleVolume.antt`: one face on a closed net with a gap of 1/1024 meets all premises of the
  three theorems. Its cut is inside the face, has a pad, and is crossed by the trim. A span beside the cut has no float, and the surface moves by nearly (1, -1, 0) over it
  (`specs/ExampleWall.antt`). The theorems refuse 0 and the value without the slit. `seams_whole` refuses each area up to 1/512 with a reach up to 4. The pads and the gap,
  without the lost span, give such an area.

The assembly found two premises of `mass_slit` that no input meets, and they are repaired: `only` in `specs/LinkRead.antt` was also about a NaN, and `seen` in
`specs/FaceSewn.antt` asked for the same patches in each box about a line.

**Open in `mass_slit` and `mass_slit_whole`:**

- These stay premises: the path of the trim and of the edge, its crossings and its flux; `patch::eval`, `taylor`, `ruled_part` and `largest`; the end rows of the
  net (`cut_gap`), and that a net has no gap at an inner knot. The constructors of
  `NurbsSurface` give the last one: `check_continuous` refuses an inner knot of a multiplicity above the degree, and only such a knot can have a gap.
  The step from the multiplicity to the formulas is not proved here, because the formulas are a premise. For a curve it is proved: `continuous_of` in
  `curve_eval/specs/Agree.antt`.
- `patches` tests a box without the two floats beside it, and `met` with them. For a box of nearly 64 periods nothing is proved. A cell of a face of 64 periods or
  more is not covered.
- For the lost spans, these are premises: the formulas of the spans are smooth and meet at the knots, also along the line (`Model`, `Turns`); `patch::eval` reads on a copy
  the formula of the span that `own_copy` chooses, moved by whole periods; `patches` cuts the range along a line as it cuts it beside the line; and the flux through the lost
  spans is the sum of its integrals over the parts that the code has (`Shape` in `specs/WholeWall.antt`, `LineOn` in `specs/WholeHeld.antt`).
- For the slits of a face of 64 periods or more (`copied` in `specs/WholeFace.antt`), these are premises: `slip` counts the rounding (it gives 0 only where it looks at 64
  copies or fewer and nothing rounds); the formulas beside each line of the own copy (`Plan`); the rows are in the reach; which parts of a slit each line has. `run_shared` proves
  that such a division of a full slit is possible. That the slits in the list are all slits of the copy is not proved.
- `copied` does not cover a copy above the number 2^52 + 3, or a face for which `slip` gives the pad 0. For these, the places stay premises (`moved`).
- A hole at a crossing has straight sides. At a lost span, one side goes along the end row of the span. The thin sheet between that row and the straight side is not in the
  model. On a copy of a long face, a hole is divided like its slit, with one hole for each knot (`Corner`, a premise).
- A line exactly on an end of the range of the face is not covered.
- For a face strictly inside the own copy of its net, `slip` gives the pad 0. That no line of another copy is in its range is a premise.
- `loop_joins` is a premise, and so is the start of each join in the box of the loops. That a cap has at most the area of the square of half its outline is one too.
- `change_set` has the same lines as `prepare` for the faces that an operation changes. `pairs.py` does not compare them.
- The examples do not show that the contracts permit some finite answer for them, and none has a hole. `specs/FaceCrossing.antt` of `mass_slit` has one for `seams_hold`.
  `specs/ExampleFar.antt` names the flux of one far copy, not of all.
- That the faces, the strips, the slits, the holes and the caps close together is not proved. So no theorem names the volume of a body.

`mass_slivers` has the text of `spans_over`, `net_range`, `span_range` and `slivers` from SCX commit `cabbc1efc0`:

- `specs/Total.antt`: the range of `slivers` holds the flux of the parts that it takes off, with any number of corners of the trim inside.
- `specs/Covered.antt`: with a range of the rest, it holds the flux of the full cell.
- `specs/Curve.antt`: a hull over all knot spans that a box meets holds the path, and the derivative on both sides of each knot inside.
- `specs/Witness.antt`: an example with a corner inside a sliver meets all premises.

**The premise `Spanwise`** in `specs/Curve.antt` says that `patch::coeffs2` returns such a hull. `curve_eval` proves it (`spanwise_of` in `specs/Path.antt`)
for a trim without weights, with the repair of `hodograph_boxes`. It stays open for a trim with weights and for a trim through a chart. No program connects
the two crates: the contract of `coeffs2` in `curve_eval` and the premise in `mass_slivers` are two texts. Two premises stay: the range of `span_g` over one
knot span of the surface, and a sum in `span_range` that does not overflow.

`curve_eval` has the text of SCX commit `cabbc1efc0`: `main` with the repair of `hodograph_boxes`, SCX #1080. The theorems:

- `boxes_law` in `specs/Hodograph.antt`: each box of `hodograph_boxes` holds the derivative of its order on each span that the range overlaps. There is no
  condition on the length of a span or on the ends of a box, and the number of coordinates is free. `lost_refused` in `specs/Witness.antt` proves that the
  contract refuses a box that does not have the point which the text before the repair left out.
- `specs/Rational.antt`: with weights, each box of `boxes_over` holds the derivative of the quotient, if the range is in the domain and the seed holds the point
  and the first derivative. There is one such quotient, and only one, where the weight is not 0. `slow_refused` in `specs/Weighted.antt` refuses a wrong result.
- `specs/Frame.antt`: `blossoms` with weights. The boxes hold the Bezier points of the homogeneous curve less `w o`, and those of the weight, times one power of
  two. `level_refused` in `specs/Weighted.antt` refuses a wrong result. `piece` does not use this yet: it has the condition that the curve has no weights.
- `specs/Agree.antt`: the formulas of two spans that meet agree at the knot, if the knot is there p times or less. So the curve is one function
  (`continuous_of`). This was a premise of `coeffs2` before.
- `coeffs_path` in `specs/Centre.antt`: from the contract of `coeffs2` to the premise `HoldsPath` of `mass_slivers`.

The premises: the numbers of the curve are as `NurbsCurve::new` and `KnotVector::new` test them (`CurveWell`, `RationalWell`, `FewEqual`). This is from a review.

**Open in `curve_eval`:** weights in `centred_in`, `jet_span`, `piece` and `hull_with`; `Curve2::OnChart`; the result of `boxes_over` for a range past the domain. Three parts of
the Rust text have only a review:

- `spans` asks a cache of the curve (`RunTree`) first, and the proof does not have it;
- `pieces` collects the whole spans in runs. For more than one derivative, a run then reads each span by itself;
- `point_span` and `integer` of `eval_over.rs` have other functions in their place.

`mass_cuts` is about the lines of a net with a period. A line on the copy `m` is the float `k + m * period` of an inner knot `k`, if it is strictly between
the lower one of the floats `first + m * period` and the start of the copy, and the higher one of `last + m * period` and the start of the next copy. So an inner knot on the
float below the next cut is a line (`specs/Wide.antt`). `shared_told` in `specs/Refused.antt` refuses the list of the text before, which did not have it. A cut is the float where a copy starts (`copy_start`). The theorems:

- The contracts of `crosses` and `patches`: if `crosses` returns false, no line of any copy is strictly inside the range. No line is strictly inside a
  part that `patches` gives. `specs/Every.antt` has the main step: the list of `net_lines` has each line inside a range that `told` accepts.
- `specs/Counted.antt`: for a range that `told` accepts, the two walks end (`lines_end`, `cuts_end`). There is no other limit of the numbers.
- `specs/Exact.antt`: the exact place `k + m period` is not inside such a range by more than 8 roundings of the numbers that make it (`slack`). A knot can be
  so near to an end of its copy that the two have one float. Then only the cut beside it is a line.
- `specs/Refused.antt`: the contract of `crosses` refuses the text before the repair. For a range of 65 periods with none of the net's own knots, the old
  function returned false, and the line 5/2 is inside.

The premises (`Sound` in `specs/Missed.antt`): the numbers are finite doubles, the domain starts at the first knot, and the last knot is one period past the first
one, by an eighth of a period. `closed_is` proves the last premise for a period that is `last - first`, rounded. This is the period of `NurbsSurface`.

The repair for SCX `main` alone is commit `7c84613c67`. There, `cuts_within` leaves out a cut that is nearer to an end of the range than `cut_rounding`. The
functions `told`, `rough`, `crosses` and `patches`, and the loops of `net_lines`, have the same text there. No proof is about that `cuts_within`.

`mass_links` connects `mass_joins` to `mass_rim` and `mass_strip`. One step stays a premise: that a NURBS curve has a derivative over a cell
without such a knot inside.

## Faults that are repaired now

The faults of this part are repaired on SCX `main`. [SCX issue 953](https://github.com/tangency-labs/scx/issues/953) described ranges that did
not hold the exact volume, with their causes and programs that showed them. It closed on 2026-12-28, when the last repair for it landed (SCX #1365).
The crates `mass_closed`, `mass_joins`, `mass_strip`, `mass_rim`, `mass_cuts` and `mass_links` are the first parts of the proofs for the repairs.

**A face that goes round a closed net 64 times or more:** before the repair, `crosses` could say that no line is inside, and then one patch was read for the full box. On SCX `main`,
the range for a screw strip of 66.4 turns with the volume 796.8 was 133 too high (asked width 1). The repair is SCX #1068, and SCX `main` has it now with
another text. `mass_cuts` proves the functions of our version. `mass_strip` is about the text before the repair, and its premise on the patches is not true for such a box.

## Not covered

- The walk over the faces, edges and vertices of a body, and that the boundary is closed.
- `flux.rs`, except the parts that `mass_closed` uses, and the parts of `breaks.rs` that are not in the table.
- The area, the centroid and the moments, which SCX gives as estimates.
