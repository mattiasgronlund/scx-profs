# Proofs of `fmath`

SCX uses `fmath` in Rust. This folder holds copies of its functions in [Rattle](https://github.com/anthropics/rattle)
with a proof, and a script that shows that the two texts are the same. In this file, `fmath/` is
`crates/scx-num/src/fmath/`.

**What is proved:** each function of the table below ends for all arguments, and it has no panic and no overflow. The
proofs are for the full path of the Rust code, from the first test to the last phase in `accurate.rs`.

- `cbrt` and `hypot` return the double nearest to the true value, ties to even.
- The other functions have the promise `Within465` of `fmath_shared/specs/Complete.antt`: the result is the rounding
  of a rational within a part in `2^465` of the true value, because the last phase stops at 512 bits. Thus it is the
  nearest double, but for a value that is so near a tie. A NaN, an infinity or a zero with a sign is exact.
- `ln_gamma` has the promise `RoundsAbsolute 467` of `fmath_gamma_last/specs/Rounded.antt`: the result is the double
  nearest to the true value `y`, or the rounding of a rational within `2^-467 (1 + |y|)` of `y`. The second case is only
  for a value that both rounding tests of the last phase refuse. The limit is absolute, because `y` is 0 at 1, at 2 and
  between the poles below -2. No lower limit of `|y|` next to these zeros is proved, so the promise does not say how
  many places are correct there in the second case. The result is `+inf` at 0, at the negative integers and at the two
  infinities, and `+0` at 1 and at 2.
- `erfc` has the promise `Within465` with `2^441` in place of `2^465` (`Within441` of `fmath_erf/specs/Promises.antt`).
  Below 6, its last phase is `1 - erf x`. `erfc 6` is only `2^-55.4`, so the subtraction takes that many bits.
- `exp2` of each whole number has no such limit. A power that is a double is exact in `powf` and `powi`. For a power
  that is a midpoint of two doubles, only the last phase has the promise "ties to even"
  (`fmath_power_last/specs/Promises.antt`). The contracts of `powf` and `powi` do not repeat it.

`sind` and `cosd` are the sine and the cosine of that number of degrees. A true value of 0 gives an exact zero: with
the sign of the argument for the sine, and `+0` for the cosine.

The true value of `log(x, base)` is `ln(x) / ln(base)`. If one of the two logarithms is 0, an infinity or a
NaN, the promise is the quotient that IEEE 754 gives. If the quotient is a double and not 0, then the promise permits
only that double: `log(8, 2)` is 3. The theorem `exact_so` of `Complete.antt` proves this.

**wasm32:** the promises of all functions of the table also hold there. wasm32 has no FMA, and `two_prod` and
`two_prod_err` of `eft.rs` have another body for it, which `fmath_split/` proves. `two_prod` is proved for all doubles.
`two_prod_err` is proved for factors in its range, and for a small first factor. Each result that uses the error of
`two_prod_err` has a proof that the factors are in one of these two cases. The copies in the other crates have the body
for an FMA, but their proofs use only the contracts. `fmath_links/` proves that the code for wasm32 has the same contracts.

| Function | Folder | Proved in the Rust form |
|---|---|---|
| `exp`, `exp2` | `fmath_exp/` | all: the fast path, the second phase (`exp_edge`, `exp2_edge`) and the last phase of `fmath_exp_last/` |
| `sinh`, `cosh`, `sinh_cosh`, `tanh`, `exp_m1` | `fmath_exp/` | all: the fast paths, with that of `exp`, and the rare paths of `fmath_exp_rare/` |
| `cbrt`, `hypot` | `fmath_root/` | all of both, with the exact searches of `fmath/exact_root.rs` |
| `ln`, `log2`, `log10`, `ln_1p`, `log` | `fmath_log/` | all of the five: the fast paths, and the rare paths of `fmath_log_rare/` and `fmath_log_last/` |
| `asinh`, `acosh`, `atanh` | `fmath_log/` | all of the three, as the logarithms |
| `atan`, `atan2`, `asin`, `acos` | `fmath_angle/` | all of the four, with the rare paths of `fmath_angle_rare/` and the last phases of `fmath_angle_last/` |
| `sin`, `cos`, `sin_cos`, `tan` | `fmath_trig/` | all of the four: the fast paths, and the rare paths of `fmath_trig_rare/` and `fmath_trig_last/` |
| `powf` | `fmath_power/` | all: the fast path, with those of `ln` and `exp`, and the rare path of `fmath_power_rare/` |
| `powi` | `fmath_powi/` | all: the fast path, and the rare path of `fmath_power_rare/` |
| `sind`, `cosd`, `sincosd` | `fmath_trig/` | all of the three: the fast paths, with the table of `sin`, and the rare paths of `fmath_degrees_rare/` |
| `ln_gamma` | `fmath_gamma_near/` | all: the phase below 16, the Stirling phase of `fmath_gamma/`, and the last phase of `fmath_gamma_last/`, which has the reflection for each `x` from -1/2 down |
| `erfc` | `fmath_erf/` | all: the special values, the double-double phase with its table and its three rounding tests, and the last phase of `fmath_erf_last/` |
| none (the rare paths of `sinh`, `cosh`, `sinh_cosh`, `tanh` and `exp_m1`: `sinh_rare`, `sinh_dd` and so on) | `fmath_exp_rare/` | all of the second phase, with all special values: a value that it gives is the nearest double. Without a value, the argument is in the domain of the last phase of `fmath_exp_last/`, which `sinh_rare` and so on call. Of `powf`, the bound of `exp_core` |
| none (the double-double helpers of `fmath/dd.rs`) | `fmath_dd/` | an error bound for each operation; the rounding tests accept only the nearest double; one rounding in the scaled functions |

| Path | What |
|---|---|
| `compare.py` | compares the Rust and the Rattle text; it needs only Python 3.9 or later. `--scx DIR` takes the Rust files of an SCX checkout. `--part NAME` compares only the functions that one SCX change brings (the table in the [README](../README.md) has the names): the slow paths are older texts there, and the proof does not cover them |
| `units.py` | the files and the functions that `compare.py` compares |
| `predicates/`, `expansion/`, `exact_signs/` | the exact signs of `crates/scx-num/src/predicates.rs`, and the expansions of `expansion.rs`. Only `compare.py --part exact --scx DIR` compares them, because this repository has no copy of these two Rust files |
| `compare_mass.py` | compares the crates of `scx-mass`, and `curve_eval`, that have a `pairs.py`, with `--scx DIR`. `DIR` is an SCX checkout: each `pairs.py` names a commit, and the program reads the text of that commit. `--files` reads the files of `DIR` as they are. `--crate NAME` compares one crate, `--list` prints each accepted difference with its reason, and `--self-test` changes each compared token. It does not show that a premise is true, and it does not read the contracts. Its first lines have the rules, the limits, and how to add a crate |
| `check.sh` | runs `compare.py` and then checks the proofs; it needs Rattle. With an SCX checkout as the second argument, it also runs `compare_mass.py`. No CI runs it |
| `gen_tables.py` | writes `src/tables.rt` and `specs/Tables.antt` of `fmath_exp`, `fmath_log`, `fmath_angle` and `fmath_trig` from the Rust tables |
| `fmath_shared/` | lemmas that more than one proof uses; it has no code. `specs/Complete.antt` has the promise of a complete function, `Within465` |
| `fmath_split/` | `two_prod` and `two_prod_err` of `eft.rs` without an FMA, for wasm32. `specs/Promises.antt` has the range and the promises. `specs/Ranges.antt` has simple conditions for the callers |
| `fmath_links/` | for each copy of `two_prod_err` and `two_prod`, a proof that the code of `fmath_split` has the contract of that copy. `compare.py` checks that the contracts are the same text. No other crate uses it |
| `fmath_series/` | the mathematics of `fmath/accurate.rs`: error units, constants, series with their errors, and the reduction of an angle; it has no code. Its `gen_tables.py` writes its `specs/Tables.antt` |
| `fmath_exact_log/` | `log` by an exact search. No other crate uses it now. Most files are parts of Rattle's `core`, which does not export them |
| `fmath_log_rare/` | `fmath/log.rs` and `fmath/hyper.rs`, the rare paths of the logarithms, `asinh`, `acosh` and `atanh`: the special values, and that each value of the double-double phase is the nearest double. `fmath_log_last` has the last phase. `fmath_log` calls it. Its `gen_tables.py` writes its tables |
| `fmath_big/` | `fmath/big.rs`, the numbers of up to 512 bits for the rare paths: all operations and the two rounding tests |
| `fmath_base/` | what the last phases of `fmath/accurate.rs` share: `ziv` and the other choices of the precision, `one`, `negligible`, `ln2_times` and `exp_parts`, with the promises of `fmath_big` in error units |
| `fmath_exp_last/` | the last phases of `exp`, `exp2`, `exp_m1`, `sinh`, `cosh` and `tanh` in `fmath/accurate.rs`: the result is the rounding of a rational within a part in `2^465` of the true value. `fmath_exp` and `fmath_exp_rare` call them |
| `fmath_trig_rare/` | `fmath/trig.rs`, the rare paths of `sin`, `cos`, `sin_cos` and `tan`: each value of the first two phases is the nearest double, and `fmath_trig_last` has the last phase. `fmath_trig` calls it. Its `gen_tables.py` writes its two table files |
| `fmath_trig_last/` | the last phase of `sin`, `cos`, `tan` and the sine in degrees in `fmath/accurate.rs`: the reduction by the bits of `2/pi`, the two series and `ziv`. The result is the rounding of a number within a part in `2^465` of the true value. The three doubles of `sin_quadrant_terms` have a sum within `2^-159` of the sine |
| `fmath_terms/` | `sin_cos_terms` of `fmath/mod.rs`: for a finite argument, the sum of each three doubles is within `2^-159` of the sine or the cosine |
| `eft_products/` | `less_product` and `exact_product` of `eft.rs`. `specs/Promises.antt` has the promises. `compare.py` does not compare them yet |
| `fmath_log_last/` | the last phase in `fmath/accurate.rs` of the logarithms and of `asinh`, `acosh` and `atanh`. `specs/Promises.antt` has the promise of `ln_big` |
| `fmath_angle_rare/` | the rare paths `atan_rare`, `atan2_rare`, `asin_rare` and `acos_rare` of `fmath/inverse.rs`: all special values and two double-double phases, where each value is the nearest double, and then the last phase of `fmath_angle_last/` |
| `fmath_angle_last/` | the last phases of `atan`, `asin`, `acos` and `atan2` in `fmath/accurate.rs`: the result is the rounding of a number within a part in `2^465` of the angle. For `atan2` with a tiny quotient, `specs/Gaps.antt` proves that no tie of two doubles is just below the quotient |
| `fmath_power_last/` | the last phase of `powf` and `powi` in `fmath/accurate.rs`: the result is the rounding of a number within a part in `2^465` of the power of the size of `x`. If the power is a double or a midpoint of two doubles, the check for exact powers finds it, and the result is the nearest double. `specs/Ties.antt` proves that the check covers each double and each midpoint |
| `fmath_degrees_rare/` | `fmath/degrees.rs`, the rare paths of `sind`, `cosd` and `sincosd` with all phases: the reduction is exact, and a result that is not exact is the rounding of a number within a part in `2^465` of the true value |
| `fmath_power_rare/` | the rare paths of `powf` and `powi` in `fmath/pow.rs`: the special values, the sign, and the double-double phases, where each value that a phase gives is the nearest double. If a phase gives no value, `fmath_power_last` has the last phase. `fmath_power` and `fmath_powi` call it |
| `fmath_gamma_near/` | `ln_gamma` of `fmath/gamma.rs`: all special values, and `below_16`, the double-double phase below 16. Each value of that phase is the nearest double |
| `fmath_gamma/` | the double-double phase of `ln_gamma` from 16 on, `stirling_phase` of `fmath/gamma.rs`: each value that it gives is the nearest double. `specs/Gamma.antt` has the definition of `ln_gamma` by the limit of Gauss, and `specs/Everywhere.antt` has the function for each double |
| `fmath_gamma_last/` | the last phase of `ln_gamma` in `fmath/accurate.rs`. `specs/LastPhase.antt` has its promise |
| `fmath_gamma_series/` | the mathematics of `ln_gamma` near 2 and below 0: its Taylor series, and the reflection formula. It has no code |
| `fmath_analysis/` | real analysis for `ln_gamma` and `erfc`: Stirling's formula, the product of the sine, and the error function. It has no code |
| `fmath_erf/` | `fmath/erf.rs`. Its `gen_tables.py` writes its tables. Its `rows.py` writes `specs/Fractions.antt`: bounds of `sqrt(pi) e^(x^2) erfc x` at the centre and at the lower end of each interval of the table. The proof checks these bounds |
| `fmath_erf_last/` | the last phase of `erfc` in `fmath/accurate.rs`: `1 - erf x` below 6, and Laplace's continued fraction from 6. The result is the rounding of a number within a part in `2^441` of the true value. `specs/Fraction.antt` proves that the convergents lie on alternating sides of the true value |
| `fmath_*/src/` | the copy of the code |
| `fmath_*/specs/` | what each function promises |
| `fmath_*/proofs/` | the proofs; `Lib.antt` lists them |
| `print/` | a program that prints 200,000 results of each proved function; it builds only with complete proofs. Of `sind`, `cosd` and `sincosd`, it prints only the fast paths `fast_sind` and `fast_cosd` |

## Pilot: the Krawczyk test

This part is not about `fmath`. It is a copy of the Krawczyk test of `crates/scx-algo/src/krawczyk.rs`, and of the
interval type `Ivl` of `crates/scx-num/src/interval.rs`, from SCX commit `d9d18e1004`. `ALGO.md` has the state of
the proofs for the other files of `scx-algo`, and `NUM.md` that for `scx-num`.

**What is proved:** if `krawczyk_region_refined`, `krawczyk_region`, `krawczyk_by_component` or `krawczyk` returns a
root, then the box that passed the test holds exactly one zero of the system, and this zero is in the returned root.
The proof includes each rounding, overflow, infinity and NaN.

| Folder | What |
|---|---|
| `interval/` | `Ivl` with `+`, `-`, `*`, `/`, `square` and `sqrt`, and the helpers for the rounding: each result holds the exact result for all numbers in the operands. Also `outward_ulp`: the next double out at each end, which holds each number that rounds to that end. `meet` holds exactly the numbers that are in the two intervals, and `narrowed` holds each of them |
| `krawczyk_real/` | the mathematics, with real numbers and without code: `one_root` in `specs/Theorem.antt`. `specs/Statement.antt` has the statement |
| `krawczyk/` | the code of the test, for all sizes `N`. `specs/Contracts.antt` has the promises. `OneRoot` is the main one |

**What the caller must give:** `value` returns intervals that hold the system at the middle of the box. `jacobian`
returns a matrix of intervals. For each two points of the box, this matrix must hold a real matrix that takes the step
between the points to the step of the system. By the mean value theorem, an enclosure of all derivatives on the box is
sufficient. The proof does not contain this last step. `refine` must keep this property.

**Newton's iteration:** `newton_until` and `newton_in_systems` stop when a pair of neighbouring iterates comes again. They
return the iterate at which the 40 steps would end. `round_ends` in `krawczyk/specs/Rounds.antt` proves this for a function
and an inverse with one result for each argument. Before this return the code does not test that the iterate is finite. Thus a
`Some` can have an infinity or a NaN, where all 40 steps would give `None`.

**What the proof does not cover:**

- a root that the test does not find. The promise is only about a result `Some`;
- that the generic functions end: Rattle does not permit `#[total]` with a method of a trait;
- "bit for bit" claims of `interval.rs`: the promise of `product` is one rounding and a very small error;
- the distance from a result of `solve4` or `inverse4` to the exact solution. The promise is about the residual: the exact
  product of the matrix and the result is near the right side.

## Change a proved function

1. Change the Rust code.
2. Run `python3 proofs/compare.py`. If the texts agree, stop here.
3. If a table changed, run `python3 proofs/gen_tables.py`, and then the `gen_tables.py` of `fmath_log_rare`,
   `fmath_trig_rare`, `fmath_series` and `fmath_erf`. The tables of `fmath_exp_rare` and `fmath_angle_rare` have no script.
4. Make the same change in the Rattle copy.
5. Run `proofs/check.sh RATTLE`, and correct the proofs until it passes.

If you change `compare.py` or `units.py`, run `compare.py` with `--self-test`. It changes each compared token
in turn, and it must refuse every change. The same is true for `compare_mass.py` and the files `pairs.py`.

## Check the proofs

`RATTLE` is a checkout of Rattle at commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`, on x86-64 Linux.
Rattle has no compiler in its repository: its `bootstrap.sh` builds one in four to six hours. After that,
the first run of `check.sh` takes about 5 minutes on 12 cores, and later runs take seconds.
`check.sh` uses `bazel`; set `BAZEL` to use another name, such as `bazelisk`.

## What the proofs do not cover

- **The Rust text itself.** `compare.py` makes the link, by the rules that its first lines give. The
  rules have no proof, so review a change to them with care.
- **The promises.** `compare.py` does not read the contracts (`requires` and `ensures`) or the `BUILD.bazel` files.
  The contracts of `two_prod_err` and `two_prod` are the only exception.
  A weaker contract can pass all checks, so review a change to a contract of a public function with care.
- **The closure call** in the `round_or` of this repository. The proof in `fmath_dd/` is about `round_if`, which `round_or`
  calls. Only `unit2` uses it. `fmath_unit/` proves another text of `round_or`, the one of SCX, with the closure call.
- **`unit2` of this repository.** `fmath_unit/` proves the `unit2` of SCX, which `compare.py --part algo --scx DIR` compares:
  for two finite arguments that are not both 0, each component is the double nearest to the exact component, ties to
  even. The text in `fmath/root.rs` of this repository is older. If the quotient is the least normal number, it does not look
  for a midpoint, and the proof does not cover it.
- **The text of `less_product` and `exact_product`.** `eft_products/` has their proofs, but `compare.py` does not
  compare these two functions yet: it has no rule for the form of one constant and for one trait.
- **The tools.** The proofs trust Rattle, its proof checker and the Rust compiler. They do not limit the stack.
- **Which NaN a function returns.** The promise is only that the result is a NaN. In Rust it is always the one
  quiet NaN. `print` writes each NaN of `powf` as that one.
- **How near to 0 `ln_gamma` is** for the doubles next to its zeros. A test in SCX finds the least size, `5.6e-17`.

Tests cover these parts.

## Source

A file that has parts of Rattle (Apache-2.0, Copyright 2026 Anthropic PBC) says so in its first lines.
`fmath_root/proofs/Diagonal.antt` also has the notice of CORE-MATH (MIT). The other files were written for
solidcorex, Apache-2.0.
