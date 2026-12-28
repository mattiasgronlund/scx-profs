# Proofs of the mathematical functions of SCX

[SCX](https://github.com/tangency-labs/scx) has its own mathematical functions in Rust: `fmath`, in the crate
`scx-num`. This repository has a copy of these functions in [Rattle](https://github.com/anthropics/rattle), with
proofs that each result is correctly rounded within a stated limit. A script shows that the Rust text and the
proved text are the same.

SCX does not contain or build these proofs. It can name a revision of this repository.

| Path | What |
|---|---|
| `proofs/` | the Rattle copies, their proofs and the scripts. Read [`proofs/README.md`](proofs/README.md) first |
| `crates/scx-num/src/` | the Rust files that the proofs are about, unchanged and at the same paths as in SCX |

There are also proofs for the crate `scx-algo`, and for the parts of `scx-num` that it calls. They are work in progress.
[`proofs/ALGO.md`](proofs/ALGO.md) has their state, and the places where the Rust code does not do what its comment says.
[`proofs/NUM.md`](proofs/NUM.md) has the same for the rest of `scx-num`.
All of these proofs build. The script compares them with an SCX branch that is not public, and most of those Rust files are
not in this repository. SCX `main` got new texts that the proofs do not have yet, and the script now agrees for 55 of the 76
units. `proofs/ALGO.md` has the causes. So these proofs say less about the Rust code than the proofs of `fmath`.

The first proofs for the certified volumes of `scx-mass` are here too. [`proofs/MASS.md`](proofs/MASS.md) has their state. They do not prove
a complete volume yet.

## What is proved

All functions of `fmath`, from the first test to the last phase:

- `cbrt` and `hypot` return the double nearest to the true value.
- `ln_gamma` returns the double nearest to the true value `y`, or the rounding of a number within `2^-467 (1 + |y|)`
  of `y`. This limit is absolute where `y` is near 0. The proof does not say that such a result is the nearest double.
- The other functions return the rounding of a number within a part in `2^465` of the true value. For `erfc`, the part
  is `2^441`. This is the nearest double, unless the true value is that near the middle between two doubles.

These promises also hold on wasm32, which has no fused multiply-add. The proofs cover the products that it uses instead.

## What is not proved

- The rules of `compare.py`, which connect the Rust text to the proved text.
- That each result of `ln_gamma` next to its zeros is the nearest double.

[`proofs/README.md`](proofs/README.md#what-the-proofs-do-not-cover) has the full list.

## The Rust files

The Rust files here are the version that the proofs are about. All of them are the files of SCX `main` at `9a0694406f`,
but for three files in `fmath/`: `degrees.rs`, `inverse.rs` and `trig.rs`. These three have the proved text of the slow
paths of the sine, the cosine, the tangent and the inverse functions. SCX PR #864 (`slow-trig`) and SCX PR #865
(`slow-inverse`) bring this text to SCX. The two are open, and also SCX PR #866, which is about the products for wasm32.
Only `crates/scx-num/src/eft.rs` is from a later `main`, `8e6aa1924a`, because `two_sum_error` is new there. The other files of
`fmath/` stay at the version above.

SCX `main` has all other parts of the tables below: `slow-roots` and `slow-last`, and from the PRs #862, #863, #868 and #870
also `slow-log`, `slow-exp`, `erfc` and `gamma`.

## Run the checks

1. Compare the texts. You need only Python 3.9 or later:

       python3 proofs/compare.py

2. Compare the proved text with an SCX checkout that has all the changes:

       python3 proofs/compare.py --scx ../scx

   For a checkout that has only one of the changes, add `--part NAME`. For example, for the change to `exp`:

       python3 proofs/compare.py --part exp --scx ../scx

   The SCX changes, and the tag of this repository for each:

   | Functions | `--part` | Tag |
   |---|---|---|
   | `exp` | `exp` | `exp-1` |
   | `sin`, `cos`, `sin_cos` | `trig` | `trig-2` |
   | `atan`, `atan2` | `atan` | `atan-1` |
   | `ln`, `log2`, `log10` | `ln` | `ln-1` |
   | `exp2` (and `exp`) | `exp2` | `exp2-1` |
   | `hypot` | `hypot` | `hypot-2` |
   | `powi` | `powi` | `powi-2` |
   | `tan` (and `sin`, `cos`, `sin_cos`) | `tan` | `tan-2` |
   | `sind`, `cosd`, `sincosd` (and `sin`, `cos`, `sin_cos`) | `degrees` | `degrees-3` |
   | `asin`, `acos` (and `atan`, `atan2`) | `asin` | `asin-1` |
   | `cbrt` (and `hypot`) | `cbrt` | `cbrt-2` |
   | `sinh`, `cosh`, `sinh_cosh`, `tanh`, `exp_m1` | `hyper` | `hyper-3` |
   | `ln_1p`, `log` (and `ln`, `log2`, `log10`) | `log1p` | `log1p-1` |
   | `asinh`, `acosh`, `atanh` (and `ln`, `log2`, `log10`) | `ahyper` | `ahyper-1` |
   | `powf` (and `exp`, `ln`, `log2`, `log10`) | `powf` | `powf-2` |
   | the exact signs of `predicates.rs`, and `expansion.rs` | `exact` | none |

   A higher number replaces a lower one. The new texts return at once, or go to the slow path at once, where the fast
   path cannot give a result, and the proof covers this:

   - `sin`, `cos`, `sin_cos`, `tan`, `sinh`, `cosh`, `sinh_cosh` and `tanh` return at once for an argument below
     `2^-27` in size, and `exp_m1` for one below `2^-54`.
   - `powf` returns 1 at once for `y = 0` and for `x = 1`.
   - `sind`, `cosd` and `sincosd` return at once for 0.
   - `hypot` returns at once for a side of 0.

   These changes keep the slow paths of SCX, which are older texts. The proof does not cover them there, and the
   output of `--part` names them.

   The part `exact` is not about `fmath`, and this repository has no copy of `predicates.rs` and `expansion.rs`. Thus the
   run without `--part` does not compare it, and it needs `--scx` with a checkout of the SCX branch that
   [`proofs/ALGO.md`](proofs/ALGO.md) names, which is not public. SCX `main` has another text of these files, so the command
   fails there. SCX PR #877 (a draft) has the text of `predicates.rs`.

   Later SCX changes bring the slow paths in the proved form. Their parts compare all of the functions. All of these parts but
   `slow-trig` and `slow-inverse` agree with SCX `main` at `9a0694406f`:

   | Slow paths | `--part` | Tag |
   |---|---|---|
   | `cbrt`, `hypot`, with the exact search | `slow-roots` | `slow-1` |
   | the last phase of all functions (`accurate.rs`, `big.rs`, `dd.rs`) | `slow-last` | `slow-1` |
   | `ln`, `log2`, `log10`, `ln_1p`, `log`, `powf`, `powi` | `slow-log` | `slow-1` |
   | `exp`, `exp2`, `sinh`, `cosh`, `sinh_cosh`, `tanh`, `exp_m1`, `asinh`, `acosh`, `atanh` (needs `slow-log`) | `slow-exp` | `slow-1` |
   | `sin`, `cos`, `sin_cos`, `tan`, `sind`, `cosd`, `sincosd` | `slow-trig` | `slow-1` |
   | `atan`, `atan2`, `asin`, `acos` | `slow-inverse` | `slow-1` |
   | `erfc`, all of it (needs `slow-last`, and `exp_core` from `slow-exp`) | `erfc` | `erfc-1` |
   | `ln_gamma`, all of it (needs `slow-last` and `slow-log`) | `gamma` | `gamma-1` |

   From the tag `slow-2`, the proofs also cover the products without a fused multiply-add, for wasm32. The Rust text of
   `fmath` is the same in the two tags. In `eft.rs`, `two_prod_err` now has the text of SCX for the targets without an
   FMA; before, `compare.py` did not compare that part. So the promises for wasm32 also hold for each fast path that
   agrees with this text.

3. Check the proofs. You need x86-64 Linux, Bazel, and a checkout of Rattle at commit
   `3237c1496bb7566637d2bacf51c67d8c984d4e56` with a compiler. To build that compiler takes four to six hours:

       proofs/check.sh ../rattle

## Licence

Apache-2.0. Parts of the Rust code come from [Fushimi](https://github.com/mattiasgronlund/fushimi) (commit
`2a14f1be`). Mattias Grönlund wrote those parts, with Claude, and offers them under the Apache License, Version 2.0.
None of them is from inari, from which Fushimi is a fork.

Parts of the code and of the proofs come from Rattle (Apache-2.0) and from CORE-MATH (MIT). `NOTICE` has
their notices, and each file with such parts says so in its first lines.
