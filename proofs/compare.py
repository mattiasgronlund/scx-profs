#!/usr/bin/env python3
# Written for solidcorex. Apache-2.0.
"""Compares functions of `fmath` (Rust) with their proved copies (Rattle).

    compare.py [--scx DIR] [--self-test [UNIT ...]]

The Rust files are those of this repository, or with `--scx` those of the SCX checkout `DIR`.

Exit status: 0 when the texts agree, 1 when they do not, 2 when a
file is missing. The proofs are about the Rattle texts only, so each difference is an error unless
a rule below accepts it. The comparison is of tokens: comments, layout, `pub`, the attributes of
`PLAIN` and Rattle's contracts have no effect.

Accepted differences, each one with the same bits as its result:

 1. `Real` (`MaybeNan<f64>`) is `f64`. `Real::new(E)` is `E`, where `E` is a name, a float literal, `f64::from_bits(..)` or
    `(..) as f64`. `MaybeNan::new(E)` is `E`, where `E` is `f64::from_bits(..)`, `f64::NAN` or the value of
    a constant. `f64::from_bits(E.to_bits())` is `E`, where `E` is a name or a call `f(..)` or `p::f(..)`,
    with its method calls, or one value of a constant pair. `return f64::from_bits((E).to_bits());` is `return E;`.
 2. A constant is its value, and an integer keeps its type: the names and the expressions of constants may
    differ. `f64::INFINITY` and `f64::NEG_INFINITY` are values. A constant of the type `(f64, f64)` is its two
    values. A name of one letter is a constant only if its own file has a constant with that name.
 3. Another constant that is a tuple or an array of literals has the same type and the same literals.
 4. A Rattle file can take a constant from the Rattle file of another crate. `units.py` names that file in `taken`.
 5. `(A..=B).contains(&x)` is `(A <= x && x <= B)`. `A` and `B` are one token each, and `A` can have a `-`.
 6. `(C).then(|| E)` is `if C { Some(E) } else { None }`.
 7. `(C).then_some(E)`, where `E` is a name, is `if C { Some(E) } else { None }`.
 8. `if A && B && let P = E && C { .. }`, with no `else`, is `if A && B { if let P = E { if C { .. } } }`.
 9. `let (p, q) = at(&T, i);` is `let [p, q] = T[i];` and, later, `let (p, q) = row(p, q);`. If the
    Rust table has `u64` entries, it is `let [p, q] = at(&T, i).map(f64::from_bits);`.
10. `at(&T, i)` is `T[i]`, where the entries of the table are single `u64`.
11. `fma(a, b, c)` is `a.mul_add(b, c)`.
12. `f64::from(E)` is `(E) as f64`, where `E` ends with `as u32`, or is a name `e` whose last `let` is
    `let (m, e): (f64, i32) = ..`.
13. A parameter may have another name.
14. `two_prod_err` is its branch for processors with an FMA. In a unit with `without_fma`, it is the other branch.
15. `two_prod` is its branch for processors with an FMA, which calls `two_prod_fma`: it has the body of that
    function. In a unit with `without_fma`, it is the other branch, and its calls stay.
16. A function of `impl T { .. }` has the name `T::name`, and `self` or `&self` is a parameter with that name.
17. A `struct` has the same fields. A `ghost` field of Rattle has no effect: only the proof reads it.
18. `fn g<F: Fn(A) -> R + Drop>(f: F)` is `fn g(f: impl Fn(A) -> R)`, where `F` is the type of exactly
    one parameter and has no other use. A contract of Rattle must have a name for the type.
19. `dd::f(..)` is `f(..)`, where the Rust file has `dd` from `use super::dd::{self, ..}` and no other `f`.
20. `at(&T, FloatCast::cast(i))` is `at(&T, i as usize)`, where `T` is a table and `i` is a name. The type of
    the second parameter of `at` is `usize`.
21. The one type parameter `<const P: bool>` is in the two texts or in none. No item has the name `P`.

The rules 22 to 75 are only for the units with `generic` in `units.py`. There, rule 13 does not apply.

22. `f64::NAN` is one value, also as the constant `MaybeNan::new(f64::NAN)`. `f64::NEG_INFINITY`,
    `f64::MAX`, `f64::MIN` and `f64::MIN_POSITIVE` can be in a constant. Each one has one value of 64 bits.
23. `pow2(n)`, where `n` is an integer, is its value, and `pow2(n).to_bits()` is that `u64`. The text of `pow2`
    is fixed. The constant `((1023 + n) as u64) << 52` of the type `u64` is the same integer.
24. A constant `S::new(a, b)` is its values, where a unit compares `S` and `S::new`.
25. Rattle can have a first parameter `level l` with `where l >= 1, logic l`. `l` has no other use, but a bound `T: X<l>` is `T: X`.
26. The bound of a closure in Rattle can end with `+ Drop + Unconditional` or `+ Unconditional`.
27. A trait has the same functions. `units.py` names each bound and each function that Rattle does not have.
28. `impl T for S` has the same head, types and functions. `units.py` names each function that Rattle does not have,
    and each trait and `impl` of a Rust file that no unit compares. The output of this program lists all of them.
29. A trait that only Rattle has, and its `impl`, have the text that `units.py` gives. `ghost` members have no effect.
    A method call in Rust must not be able to take a method that no unit compares.
30. `#[allow(clippy::a)] let` is `let`, where `a` is one of `LINTS`. `expect` is like `allow`, and there can be a
    `reason`. `for`, `if` and `(` at the start of a statement are like `let`.
31. `(A..B).contains(&(x + y))` is `(A <= x + y && x + y < B)`, where `A` and `B` are integers and `x`, `y` are names.
32. As the body of a closure, `(A..B).contains(&x.abs().to_bits())` is
    `{ let bits = x.abs().to_bits(); A <= bits && bits < B }`, where `A` and `B` are integers of rule 23.
33. `let n: u64 = FloatCast::cast(f(..));` is `let n = f(..) as u64;`, where `f` is a compared function with
    the result `Real`. The two casts go to the nearest `u64` when the value is outside, and a NaN gives 0.
34. A `struct` or an `enum` can have type parameters. `Drop` in a `derive` of Rattle has no effect. Rust can also
    derive the traits of `DERIVES`, and have `#[default]` and `#[non_exhaustive]`. The output lists what only Rust derives, and
    `underived` in `units.py` can fix that list. `units.py` names each function that is not `#[total]`.
35. `let f = |x: A| -> R requires { .. } ensures { .. } { E };` is `let f = |x: A| E;`. `units.py` has each such head in
    `closures`, so no type is without a check. Only an integer literal, `?` and the functions of `GUESSED` can take a type
    from `R`: `E` cannot have them, but it can be `Some(..)` with a `?`. The literal `n` in `[v; n]` is always a `usize`, and in `x + n` it always has the type
    `A` of the parameter `x`, if `A` is a type of whole numbers. `E` can also have a `?` in one call `f(..)`, where a unit compares `f`, and `f` gives the type `R`. If Rust gives no type for the parameters, then
    each one is `Real` in Rattle, and the closure gives it to a function of Rust that takes an `f64`.
    In the two texts, `let f = |..| E;` is `let f = |..| { E };`. Also `x.then_with(|| -> Ordering ensures { .. } { E })` is
    `x.then_with(|| { E })`: the function `then_with` gives that type to the result. If Rust also has `-> R`, then `R` is
    the same in Rattle, and `E` can have any form.
36. `let n: i64 = FloatCast::cast(w);` is `let n = w as i64;`, where `w` is `x * y` for two parameters of the type `Real`.
    `<i64 as FloatCast<Real>>::cast(n)` is `n as f64` for that `n`. The body binds `n` and `w` one time. The first cast
    goes to the nearest `i64` when the value is outside, and a NaN gives 0. The second one rounds to nearest, ties to even.
37. A body can start with `const N: T = i;`, where `T` is a type of `WHOLE` and `i` is a literal. Then `N` is `i` of the
    type `T` in that body. `N` is not an item of the file, and no `let` or closure has it.
38. The constant `(1 << n) - 1` of the type `i128`, with `n` up to 126, is the integer `2^n - 1`.
39. `S::default()` is `S(Vec::new())`, where `S` is a compared `struct S(Vec<A>);` of the same Rust file that derives
    `Default` and has no function `default`: the derived function takes the default of the one field, and that of `Vec`
    is `Vec::new()`.
40. `vec![x]`, where `x` is a name, can be in the two texts: a `Vec` with that one value. No file gives `vec` another meaning.
41. A `struct S<T = f64>` of Rust with one type parameter is the `struct S` of Rattle with `Real` in place of `T`. A type
    `S` takes the default. A call `S::f(..)` takes `T` from its arguments, which have the same types in the two texts.
    `f` is a function of `impl<T> S<T>` with the same text, where `Self` is `S`. `units.py` has these types in `defaults`.
42. `iter::f` is `core::iter::f` in a file with `use core::iter;`.
43. `1.` is `1.0`, but not after a `.`, and not before a letter, a digit, a `_` or a `.`.
44. For a Rust file in `complete`, `left_out` also names each function and each type that no unit compares, as `fn f` and
    `struct S`. A `struct S` there stands for its functions too. No compared text names `S`, and a compared function calls
    only functions that a unit compares or that are in `core` and `std`. Thus no value in it has the type `S`, and a method
    call in it cannot take a function of `S`. For a file that is not in `complete`, `left_out` can also name a `struct S`.
45. A constant `S::N` of a compared `struct S` is `const N: S = S { f: v, .. };` in the two languages, where each `v` is one
    number, or a constant of rule 2. The fields must be the same, in the same order, and with the same values. `consts` in
    `units.py` names the constant.
46. `debug_assert!(c);` with one condition can be in the two texts, as a statement. In the two languages, a debug build stops
    where `c` is false, and a release build does not calculate `c`. No file gives `debug_assert` another meaning.

47. A Rust body can start with `const N: core::ops::Range<u64> = A..B;`, where `A` and `B` are `pow2(n).to_bits()` of rule 23.
    Then `N.contains(..)` is `(A..B).contains(..)`, which rule 32 compares with its two tests in Rattle. The body has no
    other use of `N`. Rattle does not have this constant: its text is the one of rule 32.
48. `impl<T: A> S<T>` and `impl S<f64>` can have functions and constants, with the same head in the two texts. A parameter
    can be `self`, `&self`, `&mut self` or `mut self`, or a pattern `[x, y]: T` that is the same in the two texts.
49. `consts` in `units.py` can name a constant with any value: `N` of a file, or `S::N`. The types and the values have the
    same text by these rules. Then its name stays in the texts, and the name must find the compared constant. A trait and
    an `impl T for S` can have constants, which must be the same.
50. A body can start with `const N: T = E;` or `static N: T = E;`, with the same name, type and value in the two texts, and in
    the same order. No item, `let` or closure has the name `N`. As the pattern `N =>`, it is that constant. No type
    parameter has a name of one letter that such a constant has.
51. A body can have a function `fn f(..) { .. }`, which must be the same in the two texts and `#[total]` in Rattle. No item of
    the file has its name or the name of one of its type parameters.
52. `std::m` is `core::m` for each module `m` of `OF_CORE`: `std` gives those modules of `core` again.
53. `vec![..]`, `matches!(..)` and `debug_assert_eq!(a, b);` can be in the two texts, with the same tokens. They do the same
    in the two libraries. No file gives one of these names another meaning.
54. `types` in `units.py` names each compared `type N = ..;`, which has the same text. Such a type, or an import, can have
    the name `Result`.
55. In Rust, `crate::m::f` is `f`, where Rattle has an item or an import `f` that a unit compares with it, and where the
    body does not bind `f`. Where Rattle has a crate `m`, and the Rust file has `use crate::m;`, `m::n::f` is `crate::m::n::f`. Where the Rust file has `use super::m;`, and no Rattle file of the unit has a
    module `m`, `m::f` is `super::m::f`. `crate::fmath::f` is `fmath_x::f` of Rattle. `self::f` can be in the two texts.
56. The name of a Rust item is the one after each `pub use` of the files in `PASSES_ON`. A function `crate::fmath::f` whose
    text `units.py` fixes as `m::g(..)`, with the same parameters, is `crate::fmath::m::g`. A Rattle path to a name that a
    module of another crate takes with `use crate::` is the item that this `use` names.
57. `MaybeNan::new(f64::from_bits(fmath_x::f(E, ..).to_bits()))` is `fmath::f(A, ..)`, where each `E` is
    `f64::from_bits(A.to_bits())`: the functions of `fmath_x` have the type `f64`, and these conversions keep the bits. `E` can also be an
    integer literal, which is then `A`: the exponent of `powi` needs no conversion.
58. For a compared `struct S { f: T, .. }` that derives `Default` in Rust, Rattle can have `impl Default for S`, which gives
    `S { f: v, .. }`: `v` is `0` where `T` is an integer type, `0.0` where `T` is `f64`, `false` where `T` is `bool`, and `[w; N]` where `T`
    is `[W; N]` and `w` is the value for the type `W`. The derived function gives the same values. `defaulted` in `units.py` names `S`. No other type of a field has this rule.
59. An `impl T for S` of Rattle can have the functions of `ONLY_IN_RATTLE`, with the text there: the trait `T` of Rust does not
    have them. No compared function calls a function with such a name.
60. A type parameter of a Rattle function can have `Drop` as its last bound. The proof is then only for a type whose values
    Rattle can drop. `<T> .. where T: B + Drop` is `<T: B + Drop>`, and `where T::IntoIter: Drop` is such a bound, for a `T: IntoIterator<..>`.
    `trait T: B + Drop` is `trait T: B` for the same reason. Rust gives no value of another type, but the proof says nothing of what a `drop` of that type does.
61. The body `move |x: A, ..| -> R ensures { .. } { E }` is `move |x, ..| E`, where the result of the function is `impl Fn(A, ..) -> R`
    with the same tokens. In Rust, that signature gives these types to the closure.
62. `let n = size_of::<T>(); let n = if n == 0 { 1 } else { n };` is
    `let n = if size_of::<T>() == 0 { 1 } else { size_of::<T>() };`: the size of a type is a constant, and the second `n` hides the first.
63. The body `v.iter().fold(i, |a, &x| E)` is `let mut a = i; for &x in v { a = E; } a`, where `v` is a parameter `&[T]`, `i` is an
    integer literal, and `v`, `a` and `x` are three names. `E` has no `return` and no `?`.
64. `fn g<F: FnMut(A) -> R>(f: F)` is `fn g(f: impl FnMut(A) -> R)`, where `F` is the type of exactly one parameter and has no
    other use. `Fn` and `FnOnce` are like `FnMut`. `f: &mut F` is `f: &mut impl FnMut(A) -> R` in the same way. The rules 26 and 60 give the bounds that Rattle can have after `R`.
65. `v.m(|x: A, ..| -> R requires { .. } ensures { .. } { E })` is `v.m(|x, ..| E)`, where `m` is a method of `TAKES`, and `v` is a
    parameter or a name whose one `let` has a type. The type of `v` gives the types of the parameters. `R` is the type that
    `m` needs, or `E` obeys the limits of rule 35. `units.py` has the head in `closures`. In the two texts, `|x| E` is
    `|&x| F`, where each `x` of `E` is `*x` as a whole operand, and `F` has `x` in its place. `v` can also be `w.iter()`. There,
    the `let` of `w` can have an array `[..]` and no type, if the closure has no types of parameters.
66. `fn f(p: T) { let [a, b] = p; .. }` of Rattle is `fn f([a, b]: T) { .. }`, where `p` has no other use, and no other parameter
    has a name of the pattern. The pattern can also be a tuple. A function of rule 51 can have the two forms in each text.
67. A call `v.f(..)` can have the name of a function `S::f` of Rust that no unit compares, if `S` is a compared type and the
    Rattle text has no method `f` for `S`: not in `impl S`, a trait, a `Deref` of `S` or `core`. Rattle accepts the
    text, so `v` is not an `S` there. The types of the two texts are the same, so `v` is not an `S` in Rust.
68. In a constant, `core::f64::consts::PI` is `3.141592653589793`: the two are the same `f64`. No item has the name `core`.
69. The clauses `total_if { .. }` and `panics_only_if { .. }` of Rattle are parts of a contract, as `requires` and `ensures`. A closure
    with no `-> R` can have a contract: `|x| requires { .. } { E }` is `|x| { E }`. The types of its parameters stay in the text.
70. A `const fn` of Rust can be a `fn` of Rattle. The word `const` permits more calls, and does not change a result.
    This rule is also for the units without `generic`.
71. In a call `f(a, b,)`, the last comma has no effect. In the tuple `(a,)` it has one.
72. As the last argument, `Real::min` is `f64::min`, and `Real::max` is `f64::max`. For `0.0` and `-0.0`, Rust does not say
    which of the two is the result, and Rattle does. `Not proved` has the functions with `min` or `max`.
73. The `FromIterator` of Rattle has two more functions, and `collect` calls these in place of `from_iter`. `start_collecting` gives
    `Self::EMPTY`, and `collect_one` calls `add` for each item. That is what `from_iter` of Rust does, whose body must be `COLLECTS`.
74. A call `x.f(..)` can have the name of a function `T::f` of a trait that no unit compares, if `x` is a parameter of the type
    `f64` and `f` is in `OF_F64`: Rust takes a method of `impl f64` before the one of a trait. The path `crate::m::f` of a
    module `m` is never `T::f`.
75. A function of a trait can have a body in Rust and none in Rattle, where the trait has no parameters, or each `impl` gives
    the names of its parameters: `impl<const N: usize> T<N> for S`. Then the text of `f` in
    an `impl T for S` of Rattle is that body, if the `impl` of Rust does not have `f`. One `impl` or more must
    show the body like this, but see the rule 88. `functions` names the file of the trait, which
    another unit can compare.
76. A Rust body can start with `use crate::m::{f, g};`, also with `scx_num` in place of `crate`. Then `f` is `crate::m::f`, which
    rule 55 compares. Nothing in the body binds one of them. With `use crate::m::A as X;`, `X` is `crate::m::A`: Rattle must have an import `X`,
    which stands for its full name, and the two full names must be the same item.
77. In Rattle, `c::m::f` is `f`, where `c` is a crate of a generic unit. The full name must be the one of the compared item.
78. A field `ghost p: { .. }` of a `struct` of Rattle has no effect: it is a fact for the proof, and the program does not have it.
79. `<S as FloatCast<T>>::cast(E)`, `FloatCast::<T>::cast(E)` and `f64::from(E)` are `E as T` and `E as f64`, with parentheses where
    the text needs them. `E` has a name whose type its use does not decide. `let n: T = FloatCast::cast(E);` is
    `let n = E as T;`. `FloatCast::cast(E)` with no type has the type of the Rust text at the same place, if the function has no
    literal: then only the compared types and signatures decide the type. `a / (x as T)` is `a / x as T`.
80. `let x: f64 = 0.0;` is `let x = 0.0;`, also for an array of float literals, where the type is that of the value, in a unit with no `f32` in the Rust file.
81. `.fold(-0.0, |s, x| s + x)` and `.sum::<f64>()` are `.sum()`: the sum of `f64` in Rust starts at `-0.0`, and adds each item in turn.
    The pattern can be `&x`: the sum of `&f64` adds the same numbers. The closure can have the type `f64` for `s` and for `x`.
82. `.iter().all(|r| r.iter().all(|x| E))` is `.iter().flatten().all(|x| E)`, where `E` does not have `r`.
83. The argument `|e| T::f(e)` is `T::f`.
84. The argument `|p| { let (a, b) = p; E }` of Rattle is `|(a, b)| E`, where `E` does not have `p`. The pattern can have `&`.
85. `fn g<I: Iterator<Item = T>>(v: I)` is `fn g(v: impl Iterator<Item = T>)`, also for `IntoIterator`, with the limits of rule 64.
86. A function `f` of Rattle whose fixed text only gives its arguments to `fmath_x::f`, and gives back the same bits, stands for
    `fmath::f` of Rust. Its text can also be `S::new(x, y).m()`, where `vectors` in `units.py` names the Rust file of `S`,
    `new` only makes `S { x, y }`, and `m` only gives `self.x` and `self.y` to `fmath::f`. The body binds the name `f` nowhere, or
    only in `let f = f(..)`: then `f` is the function in the value of this `let`, and it stands for `fmath::f` only there.
87. A parameter `impl IntoIterator<Item = T>` of Rust can be `[T; n]` in Rattle. The proof is then only for that type, and the
    `into_iter` of an array gives its items in turn.
88. A body that a trait of Rust gives to `f`, and that no `impl` of Rattle shows (rule 75), is `the body of f` in the third part
    of `traits` in `units.py`. The proof says nothing of it, and `Not proved` has its name.
89. A constant `N: [f64; n]` has the values of its expressions. In a constant, `N[k]` is its value `k`.
90. In rule 65, `v` can also be `self.a.b`, an array literal, or a `let` whose value has only names with such a type. After it, there can be
    calls of `ADAPTS`, which keep the type. An integer literal, a call `f(..)`, a path or a method of `GUESSED` shows no type.
91. `S::default()` can be in the two texts, where the two languages derive `Default` for the compared `S`. The types of its fields are
    integers, `bool`, `Vec` or `Option`: the two languages give the same values.
92. The head of a trait or of an `impl T for S` of Rattle can have the level `l` of the logic: `T<level l> .. where l >= 1, logic l`. As in
    rule 25, it has no other use.
93. Where `units.py` fixes `call_failed` with the text `CALL_FAILED`, `|e| call_failed(N, e)` is `SolveError::call(N)`, and
    `call_failed(N, x)` is `SolveError::call(N)(x)`. The text is the body of the closure that `SolveError::call` gives.
94. The first argument `S { f: &mut *f }` or `S { f }`, where `S` and its `FnMut` have a text of `LENT` in `rattle_only`, is the closure of
    `LENT` for that text: `&mut *f`, or `|t| f(t).map(|(v, _)| v)`.
95. In the head of an `impl` of Rattle, `F: Fn<(A, B), Output = R> + Unconditional` is `F: Fn(A, B) -> R`, also for `FnMut` and `FnOnce`.
96. A compared Rust function can have the attribute `#[cfg(any(test, feature = "trace"))]`, and no other attribute with `cfg`, if no
    function of the Rust files of the unit names it. A program without the feature does not have the function.
97. `f::<f64>(.., 0.0, ..)` is `f(.., 0.0, ..)`, where the type of that parameter is the one type parameter of `f`, and the Rust
    file has no `f32`: the type of the literal is then `f64`. `others` in `units.py` names the file of `f`.
98. `Unconditional` and `Drop` can be the last bounds of each type parameter of Rattle, also of an `impl S` or `impl T for S` (rule 60 says what `Drop` means).
    A result `impl Iterator<..> + Drop + '_` is `impl Iterator<..> + '_`.
    The type `impl Fn(A) -> R` of a parameter can also have these last bounds, and the result `impl Fn(A) -> R` of a function too: a caller of Rust cannot see them.
99. In the type of a parameter of Rattle, `dyn Fn(A) + Unconditional + Drop` is `dyn Fn(A)`, and `F: Fn<0>(A)` is `F: Fn(A)`, also for `FnMut` and
    `FnOnce`: these are the bounds of the rules 26 and 60, and the level `0` of the logic. In rule 64, `R` can have `+ Send` or `+ Sync` after it.
100. A closure `let c = |x: A| { E };` of a Rust function `f` is a function of Rattle, `lifted` in `units.py`. Its first parameters are the
    parameters of `f` that `E` reads, and each call gives them. `E` reads no other local value, `f` binds none of these names again where `c` is
    called, and `c` has no other use. A name before `::` is a path, and not a local value. A parameter `g: &dyn Fn(A) -> R` that `E` only calls is `g: C` with `C: Fn(A) -> R`, and a call gives
    `|..| ..` for `&|..| ..`. `Ok::<A, B>(x)` at the end of `E` is `Ok(x)`, where the result is `Result<A, B>`.
101. In Rust, `*a += b;` is `*a += *b;` in `for (a, b) in v.iter_mut().zip(..)`, where `let mut v = [0.0; n];` and the file has no `f32`.
102. The result `impl Iterator<Item = T>` of Rust can be `core::iter::Once<T>`, `core::array::IntoIter<T, n>` or a
    `core::iter::Chain` of these in Rattle. The body has no integer, `?`, `return` or other form that the result can decide.
103. `fn g<F: Fn(A) -> R>(f: &F)` is `fn g(f: impl Fn(A) -> R)`, where `F` has no other use and the body only calls `f`: a `&F` is
    also such a function, and a call of it is a call of `F`.
104. The argument `|x| { E }` is `|x| E`, where `E` has no `;` and does not start with a block, an attribute or a statement.
105. `for p in v.iter().flat_map(|l| E) { B }` is `for l in v { for p in E { B } }`, where `v` is a parameter `&[T]`. `B` has no `break`,
    no label and no `l`, and `E` has no `return`, no `?` and no block. The two take the items in the same order.
107. The only argument `Real::total_cmp` of `sort_by` and `sort_unstable_by` is `f64::total_cmp`. A trait of the Rattle file can give this
    function: then `units.py` fixes its text.
108. At the start of a Rust body, `const { assert!(..) };` has no effect: the compiler evaluates it, and a program that it refuses does not run.
109. `let x: T = E;` is `let x = E;`, also for a pattern `(a, b)`, where `T` only has `f64`, `bool`, `Vec`, tuples and arrays. `E` then has the
    type `T` without that help: when `T` has an array, `E` writes it with the same number of items, also in
    the two branches of an `if`. When `T` is `Vec<X>`, `E` is `vec![F; n]`, where `F` is a float literal or an array of them, and has the type `X`. `E` has no function of `GUESSED`, no `new`, `with_capacity`, `None` or empty list, and the Rust file has no `f32`.
110. `let mut l = X; for p in I { let Some(q) = l.next() else { break }; B }` is `for (p, q) in I.zip(X) { B }`, where `I` ends with
    `.iter()` or `.iter_mut()`, `l` has no other use, and `X` and `I` have no closure, `?` or macro. `zip` also asks `I` first, and then `X`.
    `X` can be `v.into_iter()` for `v`: `zip` calls that function. The rest of `X` can live longer in Rattle, which has no effect
    on a result.
111. A Rust `struct` can have `#[repr(align(n))]`, where `n` is a number. It changes the address of a value, and no field.
112. The clause `ensures* { .. }` of Rattle is a part of a contract, as `ensures`: it gives a fact that the caller then owns. The program does not have it.
113. `helpers` can name `impl for <S as Owns>` for a compared `struct S`, where Rattle has `unsafe impl Owns for S` with only `ghost` items, and `Owns`
    is `core::marker::Owns`. It says what a contract sees of an `S`. The trait has no function, so no value and no call changes. No proof checks
    these items, so `Not proved` has the `impl` with its reason.
114. A parameter `impl Iterator<..> + Drop` of Rattle is `impl Iterator<..>`, and `impl Iterator<..> + Clone + ExactClone + Drop` is
    `impl Iterator<..> + Clone`, also without `Drop`. `ExactClone` is `core::clone::ExactClone`. It has no function: it says that a clone
    gives the same items. The proof is then only for such an iterator, and `Not proved` names the function.
115. `.iter().fold(I, |a, r| { r.iter().fold(a, |b, x| E) })` is `.iter().flatten().fold(I, |b, x| E)`, where `I` is a float literal, `E` does not
    have `r` or `a`, and the Rust files have no `f32`. The two take the same items in the same order. The first closure can have the head
    `|a: Real, r| -> Real`: `I` shows that type.
116. `macros` in `units.py` names each `macro_rules!` of a Rust file. The program does what the compiler does: it puts the text that each call
    makes in place of the call, and the text of a file in place of `include!`. Then it compares the items that the calls make, as all
    others. This is safe, because no item stays hidden: a macro that `macros` does not have, a call that stays in the text, and an item that no
    unit compares in a file of `complete` are refused. The program knows only macros that it can read in one way. A parameter
    is an `ident`, a `literal` or a `tt`. There is no `$crate`. The next token shows where a repetition ends. The first arm that
    takes the whole text of the call gives the result. A call makes items outside all brackets, or it is the value of an arm `P => m!(..),`, which has
    no operator, no comma and no local name. A name that a call gives is not a name that the text of the macro has: Rust keeps
    such names apart. `#[doc = ..]` has no effect. `stringify!(A)` is `"A"`, and the length of a list of literals in an array type is its number.
117. `self.f(|x| -> R ensures { .. } { E })` is `self.f(|x| E)`, where `f` is a compared function of the same `impl`, and its only other
    parameter is `impl Fn(A) -> R`. That signature gives the closure the type `R` in the two languages. `closures` has the head.
118. The body `match E { A => return X, .. }` of Rattle is `match E { A => X, .. }`: the `match` is the whole body, so its value is the result.
119. `v.m(|x| A(x))` is `v.m(A)`, where `m` is a method of `TAKES`, and `A` is a path whose last name starts with a capital letter, as `Some` or `S::A`.
    Such a name is the constructor of a tuple `struct` or of a variant. It has no effect, so the two give the same value for each `x`.
    The last argument of `map_or_else` is the same for `Some`, `Ok` and `Err`.
120. `(E % 0x1_0000_0000_0000_0000) as u64` is `E as u64`, where `E` is one operand. The number is 2^64, and the cast of Rust takes the value modulo 2^64.
    In Rattle, `as` has the goal that the number fits. The two texts give the same for each integer `E`, also in Rust.
121. A bound `?Sized` of a type parameter of Rust has no effect on a type that has a size. Rattle has no other types. The proof is then only for a type
    with a size, and `Not proved` names the function.
122. `fn f() -> &'static [T] { static N: OnceLock<Vec<T>> = OnceLock::new(); N.get_or_init(|| E) }` is `fn f() -> &'static [T] { E.leak() }`, also with
    `|| { S; r }` for `S; r.leak()`. `T` has only `Vec` and `f64`, so no program can change the value after `E` makes it. `f` has no parameter, and it is
    `#[total]` in Rattle, so each `E` gives the same value, and the cell keeps the first one. Only the address and the memory in use are not the same.
123. `v.and_then(<[f64]>::f)` is `v.and_then(|s| s.f())` for `split_first`, `split_last`, `split_first_mut` and `split_last_mut`: the path shows that the value is a slice.
124. `let Some(p) = v.get_mut(a..a + N).and_then(|s| <&mut [f64; N]>::try_from(s).ok()) else { .. };` is `let Some(p) = v.get_mut(a..a + N) else { .. };`,
    if each use of `p` is `p.iter_mut()`. The slice has the length `N`, so `try_from` always gives the array. No file of the unit has a function `get_mut`.
125. In Rust, `core::cmp::Ordering::A` is `Ordering::A`, where Rattle has `use core::cmp::Ordering;`, and where the Rust file has no name `Ordering`.
126. A Rust file can be of the crate `scx-mass`. There, `crate` is `scx_mass`, and `scx_num` is the crate `scx-num`, as in a file of `scx-algo`. The import
    `use a::m::{self as b};` gives the module `a::m` the name `b`, and `imports` has `a::m as b` for it. The program refuses a checkout where a crate of
    `SCX_CRATES`, but for the last one, depends on another crate than those before it, because the check of `different` uses that order. A file that names a crate
    `scx_x` that is not in `SCX_CRATES` can have a value of each type of the crates before its own. A file can also be of the crate `scx-base`, with the full name `scx_base::m::f`.
127. A call `x.f(..)` can have the name of a function `S::f` that no unit compares, if `S` is a `struct` or an `enum`, and the text shows that `x` is a `Vec` of
    `std`, a `&Vec` or a `&mut Vec`: `x` has one `let`, with `: Vec<..>`, `= Vec::new();`, `= Vec::with_capacity(..);` or `= vec![..];`, or it is a parameter with such a
    type and has no `let`. Rust looks for `f` in `Vec` and in the slice, and never in `S`. This is not for a function `T::f` of a trait: a `Vec` can have it.
128. The call `Real::f(..)` is `f64::f(..)`, where `f` is in `OF_BOTH`, and the Rattle file has `type Real = MaybeNan<f64>;` with `core::num::MaybeNan`. `OF_BOTH` has
    only functions that `core` of Rattle gives in `impl MaybeNan<f64>` and Rust in `impl f64`, with the same result. The two languages look
    in the `impl` of the type before each trait, so no trait of a file changes the function. Other names, as `is_finite`, come from a trait: no rule.
129. `rattle_only` can have a function for `f64` only if its text is in `REPLACED` of `replaced/known.py`. In Rust, a call of that name is the function of `f64`, and
    the comparison sees only the name. The program `replaced/check.py` compares each text of `REPLACED` with the function of Rust for many
    numbers. This is not a proof. The check is for an `impl` of each type that can be `f64`, and for a function that a trait gives such a type.
    A type of a different crate is not `f64` if the Rattle text of that crate has a `struct` or an `enum` with its name.
130. `sort_floats(&mut v);` or `sort_floats(v);` is `v.sort_by(f64::total_cmp);`, where `sort_floats` is a function of a Rattle file whose text is in `fixed` of a unit. The
    text is the one of [`SORT_FLOATS`]: two branches with `xs.sort_by(A::total_cmp)` and `xs.sort_by(B::total_cmp)`. `A` and `B` are traits of the same
    file in `rattle_only`, and the text of `total_cmp` that they give to `f64` is the one of `REPLACED`: it is `f64::total_cmp`. So the two branches do the same, and
    only their contracts are different. The first contract is for a list with a NaN: it says that the items are the same, and it does not say their order.
131. `if let Some(p) = *o { if let Some(l) = v.get_mut(p) { B } }` is `if let Some(l) = o.and_then(|p| v.get_mut(p)) { B }`, where `o` and `v` are names, no `if` has
    an `else`, and `B` does not have the name `p`. `and_then` calls the closure for `Some(p)` only, so `B` runs for the same values with the same `l`.
132. `let mut at = None; let mut n = 0; for x in v.iter_mut() { B; n += 1; } let at = at.unwrap_or(v.len());` is the same text with
    `for (n, x) in v.iter_mut().enumerate() { B }`, also for `v.iter()`. The only other use of `n` is one `at = Some(n);` in `B`, so no code after the loop sees `n`,
    and `v.len()` shows that `n` is a `usize`, as in `enumerate`. `B` has no `continue`, so each turn that goes on adds 1.
133. `if let Some(c) = v.get(p) { for x in c { B } }` is `for x in v.get(p).into_iter().flatten() { B }`, where `v`, `p` and `c` are names, no `if` has an `else`, and
    `B` does not have the name `c`. An `Option` gives one item or none, and `flatten` calls `into_iter` of that item, as the inner `for` does.
134. `if let Some(x) = match E { Some(i) => v.get_mut(i), None => None } {` is `if let Some(x) = E.and_then(|i| v.get_mut(i)) {`, where `v` is a name or a field, and `E` is one
    operand: a name or an expression in `(` and `)`, with its calls and fields. `None => None` shows that `E` is an `Option`, and this is the text of its `and_then`.
135. `if c { if let P = E { B } }` is `if c && let P = E { B }`, where no `if` has an `else`. `c` only has names, fields, integers, comparisons and `&&`: thus it makes no
    value that a `drop` could see, and `c && let ..` has the same parts.
136. `capacities` in `units.py` names a trait `C` of Rattle for a Rust `struct S<const L: usize>` that only its crate can use: `trait C<const L: usize>` and each
    `impl C<7> for ()` have only `ghost` items. `where (): C<L>` on an `impl` for `S<L>` then has no effect on a value: it limits the proof to the
    numbers that have an `impl`. The program reads each file of the crate, finds each number that Rust can give to `L`, and refuses a number without an `impl`. A
    function, a type or an `impl` that gives its own `const` parameter to `S` gets the same check, and its head can use that parameter only
    for this: then no array and no other type can give a number to `L`. `Not proved` names the numbers.
137. For a constant `S::N` of `consts`, Rattle can have `const fn N() -> T { E }` in the `impl` in place of `const N: T = E;`, and `Self::N()` in place of
    `Self::N`. The function is `#[total]`, has no parameter, and `E` is one expression, so each call gives the value of the constant.
138. `trait_consts` in `units.py` names a function `T::f` of a trait of Rattle that gives the constant `T::N` of Rust. `fn f() -> A;` in the trait is
    `const N: A;`, and `fn f() -> A { E }` in each `impl` is `const N: A = E;`: there it is `#[total]`, and `E` is one expression. `B::f()` is `B::N`, where `B` is a type
    parameter with the one bound `T`. No other item of the file has the name `f`, so the call takes the function of the trait.
139. `(b.cast_signed() >> 63).cast_unsigned()` is `((b as i64 >> 63) as u64)`, where the one `let b = x.to_bits();` is before it, and no text has the type `f32` or its
    own `to_bits`: then `b` is a `u64`, and the two casts keep its bits.
140. `low_half(k)` is `k as usize`, where `fixed` has the text of `low_half`: `(key % (1 << 64)) as usize` for `key: u128`. The type of the parameter shows that `k` is a
    `u128`. The Rattle file has only the target `x86_64-linux`, where `usize` has 64 bits and `as` keeps the low 64 bits.
141. `Real::new(*a) - Real::new(*b)` is `a - b` for two names: Rattle has these types only for `&f64`, and Rust subtracts the two values.
142. `E.for_each(|p| C);` is `for p in E { C; }`. `E.try_for_each(|p| C)` at the end of a function whose result is a `ControlFlow<..>` is
    `for p in E { C?; } ControlFlow::Continue(())`. `let mut x = true; for p in E { if a != b { x = false; break; } } x` is `E.all(|p| a == b)`.
    `E`, `C`, `a` and `b` have only names, calls and indexes, and no jump. `x` has no other use, because it is not in `E`, `p`, `a` or `b`, and the block ends there.
143. `try_for_each(E, &mut f)` is `E.try_for_each(&mut f)`, where `fixed` has the text of the function: a loop that stops at the first `Break`. The last expression
    `E.try_for_each(f)` of a function is the same with `&mut f`, for a closure `f` without `move` of the body: nothing can use `f` after it. `Finding { found }` is
    `|i, _| { found.push(i); ControlFlow::Continue(()) }`, where the `struct` and its two `impl`s have the texts in `FINDING`.
144. Rust can have `let b = if core::ptr::eq(self, o) { Some(a) } else { o.f() };` for `let b = o.f();`, as the first statement of the block of
    `if let Some(a) = self.f() {`. `self` and `o` are two `&Self` of a `struct` whose fields are numbers, lists and arrays of numbers. Thus, with the same address
    they have the same value, and nothing can change it between the two calls. `f` is `#[total]`, takes only `&self`, and its text calls only
    methods of iterators, compared functions of the same type with this property, and `g(N)`, where `N` is an integer literal and `ONLY_ITS_NUMBER` has the full
    name of the free function `g`. A unit compares `g`, and the two files import it by its full name. The contract of `g` gives its result as a function of the
    argument, so the two calls of `g(N)` give the same value. So `o.f()` has no effect, and gives `Some(a)` again.
145. `debug_assert!(i + x.f.len() <= v.len()); let Some(p) = v.get_mut(i..i + x.f.len()) else { .. };` is `let Some(p) = v.get_mut(i..) else { .. };`, where the one
    use of `p` is `p.iter_mut().zip(&x.f)`. The function is `#[total]`, so the proof shows the condition for each input: then the two calls of `get_mut` give
    `Some`. `zip` ends after the `x.f.len()` items of `x.f`, so no place of `p` past them changes. `v` is a `vec![..]` of the body, and `x.f` is
    a `Vec` or an array of a parameter `x: &Self`. Without the condition, the two texts differ: Rust uses a part of the row, and Rattle takes the `else`.
146. `MaybeNan::new(x.f)` is `x.f` for two names: Rattle has this type only for a field `f` that is an `f64`. `plain(E)` is `E`, where it is an argument, the value of a field or the
    value of a `let`, and `fixed` has the text of `plain`: `f64::from_bits(x.to_bits())`. This is the same number. For a NaN, the proof is for each choice of its bits.
147. `let v: Vec<T> = I.map(|p| { B; e }).collect();` is `let mut v: Vec<T> = Vec::new(); for p in I { B; v.push(e); }`. `collect` calls the closure for one item after
    the other, and keeps the values in this order. `I` is one operand, `p` and `e` are names, and `B` has no jump. No other text between the first `let` and the end of
    the loop has the name `v`, and the function does not use `capacity`. The closure can also be `|p| E`. Then the loop has only `v.push(E);`, and `E` has no jump, no
    block, no closure and no call of a macro. The program reads the two texts in this way. So a change of `v` after the loop must be in both texts.
148. `match E { Ok(x) => F, Err(y) => Err(y) }` is `E.and_then(|x| F)`, as the value of a `let`, where Rust has this `.and_then(|x|`. `E` and `F` are operands
    without a jump. This `match` is the text of `and_then` of a `Result`.
149. `let mut n = E; for x in A { let Some(p) = n.next() else { break }; B }` is `let n = E; for (x, p) in A.zip(n) { B }`, where `n` has no other use, and Rust has this
    `.zip(n)`. `zip` asks `A` for an item first, then `n`, and it ends when one of them has none. `x` is a name, and `A` is one operand.
    The two files have no own `next`, `zip` or `Some`.
150. `for x in I { if C { B; break; } }` is `if let Some(x) = I.find(|&x| C) { B; }`, where `I` ends with `.iter_mut()`, Rust has this `.find(..)`, and `C` has only `*x`. `find`
    looks at one item after the other, and stops at the first one with `C`. `B` and `C` have no jump.
151. `let c = self.m(..)?; if c.x == o.x && c.y == o.y {` is `if self.m(..)? == o {`, where `m` gives a `Result<S, _>`, and `x` and `y` are all the fields of the
    `struct S`, in this order. `S` derives `PartialEq`, so this is the text of its `==`, also for NaN. `c` has no other use.
152. `matches!(v, E::V)` is `v == E::V` for a compared `enum E` that has no fields and that derives `PartialEq`: the two compare the variants.
153. An argument `S { f: &mut x, b }` is the closure `|r| B`, where the Rattle file has `struct S<'a> { f: &'a mut T, b: u32 }`, `impl Drop for S` with no text for `drop`, and
    `impl FnMut<m, (R,)> for S` with `fn call_mut(&mut self, r: (R,)) { let r = r.0; B }`. Rust makes the same `struct` for the closure. In `B`, `*self.f` is `x`,
    `self.f.push(..)` is `x.push(..)` (only the methods of `ON_LENT`, which a `&mut` does not have), and `self.b` is `b`: a number that `B` does not change.
154. The comma before `)` in `(a, b,)` has no effect (rule 71 has the one of a call).
155. A name that a pattern of the body binds can also be the name of a function of the file, if each other use of the name is `*n`: a function has no `*`.
156. The last argument `|x: A, y: B| -> R requires { .. } ensures { .. } { E }` of a call `f(..)` is `|x, y| { E }`, where a unit compares `f`, and its signature has
    `impl Fn(A, B) -> R` (or `FnMut`, `FnOnce`) for that argument, with no type parameter of `f` in `A`, `B` and `R`. In Rust, the signature gives the closure the same types. `f` can
    be a function of `fixed`, if its Rust signature has `fn(A, B) -> R` for the argument. `f` can also
    be `Self::g`, a function of the same `impl` type: a type parameter of the `impl` is then the same type in the two functions.
157. The closure of `m` in `[true, false].into_iter().m(..)` gets a `bool`: rule 65 needs no other type then.
158. `Real::new(m::f(..))` is `m::f(..)`, where `m` is a module of the unit and its `f` gives an `f64`. `Real::new` takes only an `f64` and does not change it.
159. A constant `MaybeNan::new(N * f64::EPSILON)`, with a literal `N`, is `N * f64::EPSILON`: the two compilers multiply the same two numbers of `f64`.
160. `for p in kept(I, n) { .. }` is `for p in I.enumerate().take(n) { .. }`, and `kept(zipped(A, B), n)` is `A.zip(B).enumerate().take(n)`, where the file of
    `kept` and `zipped` has the texts of `KEPT` in `fixed` and `rattle_only`. The loop only calls `next`. `Take` subtracts 1 from `n` and then calls `next` of
    `Enumerate`, or gives `None` when `n` is 0. `Enumerate` gives the item with its number. The number is less than `n`, so it does not go out of its range. `Zip` calls `next` of
    the left side and then of the right side. The two files of the function have no own `next` or `zip`.
161. `let (a, b) = E.iter().flat_map(|&a| P.iter().map(move |&b| (a, b))).min_by(|x, y| C)?;` is two loops over `E` and `P` that keep `least`, an `Option`, with
    `match least { Some(x) if C != Ordering::Greater => Some(x), _ => Some(y) }` for each `y = (a, b)`. `E` and `P` are parameters `&[T]`. `min_by` gives its closure the value that it keeps
    and the next value, in this order. It takes the next value only for `Greater`, and it gives `None` for no values. `C` is one call, has `x` and `y` only as `x.0`, `x.1`, `y.0` and `y.1`, and not `a`, `b` or `least`.
162. `let e = v.iter().filter(g).flat_map(|p| p.f); e.filter(|&q| C).count()` at the end of a block is two loops that start with `n = 0` and do `n = n.saturating_add(1)` where `C` is true.
    `v` is a parameter `&[S]`, `S` has a field `f: [T; k]` with a literal `k` of 8 or less, and a field `f64`. So `S` has 8 bytes or more. A slice has less than 2^63 bytes, thus
    less than 2^60 items, and `n` is less than 2^63: neither `count` nor `saturating_add` comes to `usize::MAX`. `filter` and `count` call `g` and `C` in the order of the loops.
163. The closure `|x| (A..=B).contains(x)` is `|&x| A <= x && x <= B`, where `A` and `B` are float literals or names. `contains` of a new range does these two tests in this order.
164. `.flat_map(S::to_array).all(f64::is_finite)` is `.all(|p| p.x.is_finite() && p.y.is_finite())`, where the Rust text of `S::to_array` is `[self.x, self.y]` and a unit compares it.
    The two forms look at the same numbers in the same order up to the first one that is not finite.
165. `match v { Some(x) => F, None => None }` after `=` is `v.and_then(|x| F)`, where `v` is a name and `F` does not leave the function: `and_then` calls its closure only for `Some`.
166. `let m = n - 1;` is no statement, and each `m` after it is `n - 1`, where `let n = v.len();` is a statement of the body, and a `let` between the two has `n - 1` in a value that Rust
    always calculates. Thus `n - 1` is not less than 0 there, and its value is the same at each place: `n` is not `mut`.
167. `let mut k = 0; while k < v.len() { v[k] = E; k += s; }` after `let s = A + 1;` is `for x in v.iter_mut().step_by(s) { *x = E; }`, where `E` is a literal and no text after the
    loop has `k`. The proof in Rattle shows that `A + 1` and `k + s` do not go out of their range. So `s` is 1 or more, `step_by` does not panic, and the two write the places 0, `s`, `2 s` and so on.
168. In Rust, `let g = |k: &dyn Fn(T) -> R| { B };` is no statement, and `= g(&|x| E);` is `= B;` with the text `E` in place of each `k(y)`, where `y` is a name and stands for `x`.
    `T` and `R` are types of numbers. `E` is one call or `-` with one call. No name of `E` is a name that `B` binds, and the function binds no name of `B` again. `B` and `E` do not leave their closure.
169. In the value of a Rust constant, `crate::m::N` is the value of the constant `N` of the module `m`, where the unit has the file of `m`.
170. The last argument `Real::next_up` or `Real::next_down` of a call is `f64::next_up` or `f64::next_down`. A trait of the Rattle file gives this function: then `units.py` fixes its text.
171. Two loops that keep the largest value of all pairs of `v` stand for `let p = v.iter().zip(1..).flat_map(|(a, n)| v.iter().skip(n).map(|b| E)); let l = |a: T, b: T| if f(&b, &a) { b } else { a };
    let m = p.fold(I, l);`. They are `let mut m = I; let mut r = v; while let Some((a, n)) = r.split_first() { for b in n.iter() { let w = E; if f(&w, &m) { m = w; } } r = n; }`. `v` is a parameter `&[S]`. The
    number `n` of Rust is the index of `a` and 1, and it has no overflow: `S` is a struct of the unit with a field `f64` or an `enum` of two variants or more, so `v` has less than 2^63 items. So `skip(n)` gives the items after `a`, and those are the slice `n` of Rattle. `fold` gives `l` the value that it keeps and then the next value.
172. The end `let mut c: Vec<T> = Vec::with_capacity(n); for j in 0..n { c.push(E); } c` of a function is `(0..n).map(|j| E).collect()`, where the function gives a `Vec<T>`, `n` is a
    name, and `E` is one call without `c`. The two calculate each `E` in the same order.
173. `a.iter().any(|v| C) || b.iter().any(|r| r.iter().any(|v| C))` is `a.iter().chain(b.iter().flatten()).any(|v| C)`, where `a` is a parameter `&[T]` and `b` a parameter `&[Vec<T>]`. The two
    test the same values in the same order, up to the first one for which `C` is true. `C` does not have `r`.
174. `for i in 0..N { let c = &mut v[i]; let (d, s) = (&w[i], u[i]); B }` is `for ((c, d), &s) in v.iter_mut().zip(&w).zip(&u) { B }`, where `v` and `u` have one `let mut v = [E; N];` in the
    function, `w` is `self.f` with the type `[T; N]` in the struct `S<N>` of the function, and `B` does not have `i`. So the three arrays have `N` items, and `zip` gives the same `N` steps.
175. In the head of an `impl` of Rattle, `F: for<'a, 'b> Fn<(&'a A, &'b B), Output = R>` is `F: Fn(&A, &B) -> R`, which has a new lifetime for each `&` of its parameters. Each lifetime of
    `for<..>` is at one `&`, in the same order, no `&` of the parameters is without one, and there is no other lifetime in the bound.
176. `match m.entry(K) { Entry::Occupied(e) => e.into_mut(), Entry::Vacant(e) => e.insert(V) }` is `m.entry(K).or_insert_with(|| V)`, where `Entry` is the one of `std::collections::hash_map`:
    this is the text of `or_insert_with` in Rust. `V` does not have `e`, `?`, a loop or a jump.
177. `sqrt(v.dot(v))` is `v.dot(v).sqrt()`, where `v` is a name and `sqrt` is a compared function with the text `if x <= 0.0 { 0.0 } else { x.sqrt() }`. Each compared method `dot` that gives an `f64` is
    `self.x * o.x + self.y * o.y`, or that with `z`. So `v.dot(v)` is a sum of squares: it is a NaN, or it is 0 or more, and it is not -0.0. `x.sqrt()` of `f64` gives 0.0 for 0.0, so the two agree.
178. `x.then(|| E).flatten()` at the end of a block is `if x { E } else { None }`, where `x` is a name. `then` calls the closure only for `true` and gives `Some(E)`, or it gives
    `None`. `flatten` of `Some(E)` is `E`, and of `None` it is `None`. `E` has no `return` and no `?`: they leave only the closure.
179. `v.iter_mut().skip(k).rev()` in Rust is `v[k..].iter_mut().rev()`, inside `for k in 0..N { .. }`, where the text shows that `v` is an array of `N` items. Then `k` is less than `N`, so the index is in bounds.
    `skip(k)` from the back gives the items `N - 1` to `k` and then stops, and the slice has the same items. The text shows the type `[T; N]` or `&[T; N]` of a name in the parameters, or with `let v = *p;`
    where `p` is such a parameter, or with `let v = [E; N];`. Only one binding has the name.
180. `for p in v.iter().zip(0..) {` in Rust is `for p in v.iter().zip(0..N as i32) {`, where the text shows that `v` is an array of `N` items (rule 179). `v.iter()` can be `v.iter_mut()`, and other calls of `zip` can come before the
    last one. `zip` asks its left side first, so it takes `N` numbers or fewer from the range, and these are 0, 1, .. in the two texts. `0..` has the type `i32`: this is the type that Rust takes when nothing decides it, and
    if the loop decides another type, the same loop does not compile in Rattle. Rattle proves that `N` fits in an `i32`.
181. The argument `|k| { let &x = k; E }` of a method of rule 65 is `|&x| { E }`, where `E` does not have `k`, or `x` is `k`. In rule 65, `v` can also be `(a..b)`, where `a` or `b` has only names with a type, and the other
    one has too, or is an integer literal. The one argument `1` of `.checked_sub(1)`, also of `checked_add`, `checked_mul`, and of the same with `saturating` and `wrapping`, has the type of the value before it.
182. `let v = i.into_iter().all(|p| { B; E });` in Rust is `let mut v = true; for p in i { B; v = E; if !v { break; } }`, where `i` is a name. `all` takes the items in their order, and it stops after the first item with `false`:
    the loop does the same, and then `v` is `false`. For no item, `v` is `true` in the two. `B` and `E` do not have `v`, `return`, `?`, `break`, `continue`, a loop or `await`. So they do not leave the closure or the loop.
183. A type parameter `F: Fn(A) -> R` of Rattle with the one use `Option<F>`, as the type of a parameter, is `Option<&dyn Fn(A) -> R>` of Rust. The bodies are the same text, and no type in them names `F`.
    A call of the function in the `Option` runs the same closure in the two texts.
184. The argument `no_start(|| x)` of Rattle is `None`, where `x` is a name that the function binds. `fixed` has the text of `no_start`: `fn no_start<F: Fn() -> Real>(_start: F) -> Option<F> { None }`.
    It does not call the closure. Rattle needs a type for the `F` of `Option<F>` (rule 183), and the closure gives one.
185. `chosen` in `units.py` names the last parameter `p: fn(&[f64; N]) -> R` of a Rust function `g`, and has the text of a function `p`:
    `fn p<const N: usize>(x: &[f64; N]) -> R { match *x.as_slice() { [a, b] => f2(&[a, b]), [a, b, c] => f3(&[a, b, c]), _ => E, } }`. The parameter and the last argument of each call of `g` go away, and `p` is
    a compared function. The arms have different sizes. `g` only calls `p`, with one argument. Each use of `g` in the file is a call, and its last argument is the name of a function of one arm, which no binding
    of the caller hides. That function has the one parameter `&[f64; n]` with the size `n` of its arm, and the result `R`. So `N` is `n` in this call, and `p` calls the same function with the same numbers.
    The arm `_` never runs. The Rust file has no other item or import with the name `p`.
186. `v.iter_mut().zip(s).rev()` after `in` in Rust is `v[..s.len()].iter_mut().rev().zip(s.iter().rev())`, and `for (e, _) in v.iter_mut().zip(s) {` is `for e in v[..s.len()].iter_mut() {`. `v.iter_mut()` can be
    `v.iter()`. The text shows that `v` is an array (rule 179) and that `s` is a `&[T]`: a parameter, or `s` in `Some((&x, s))` for the value `..split_last()` or `..split_first()`. Only one binding has the name `s`.
    Rattle proves that the index is in bounds, so `s` is not longer than `v`. From the back, `zip` first leaves out the last items of `v` that have no partner: these are the items after `s.len()`.
187. `let q = self.a.iter().copied().zip(self.b).enumerate().skip(1);` and then `q.rev().map(..)` in Rust is `let p = self.a[1..].iter().copied().rev().zip(self.b[1..].iter().copied().rev());`,
    `let q = (1..N).rev().zip(p);` and then `q.map(..)`. `a` and `b` are fields with the type `[f64; N]` of the `struct S<const N: usize>` of the method, which has `&self`. `p` and `q` have one binding and one use each.
    The two texts give `(i, (a[i], b[i]))` for `i` from `N - 1` to 1. Rattle proves that the index `1..` is in bounds. Rule 84 is then also for a closure with a contract.
188. `g(v)` is `v.is_sorted_by(|a, b| a.x <= b.x)` or `v.sort_by(|a, b| a.x.total_cmp(&b.x))`, where `v` is a name, by the text of `g` in `fixed`. The parameter of `g` is a slice of a compared `struct`.
    The first text gives `false` for the first two neighbours without `a.x <= b.x`, and `true` if there are none. The second one sorts with `FloatTests::total_cmp` or with `NumberOrder::total_cmp`, and
    `rattle_only` shows that each of them is `f64::total_cmp`, as in rule 130.
189. `let l = g(&v);` goes away, `l.len()` is `v.iter().flatten().count()`, and `l.iter().copied()` is `v.iter().flatten().copied()`. The text shows that `v` is an array of `N` items, where `N` is a literal. `fixed` has the
    text of `g`: it pushes each number of `v` in its order into a new list. The `struct` of the list is `{ values: [f64; N], len: usize }`, and `new`, `push`, `as_slice` and `deref` have the texts that `HOLDS` has. So it
    has room for each number. Between the `let` and the last use of `l`, nothing names `v`. `l` has one binding and only these uses. No text of the unit has `size_hint`, which could tell the two iterators apart.
190. Rule 100 has two more forms. A first parameter of the head can be a name `x` that the function binds with one `let x = ..;` before the closure, without `mut`. The block of this `let` has the closure in it, and
    nothing else binds `x`. So `x` has the same value at each call. The type of `x` in the head has no integer type and no `f32`, because no text shows such a type of a literal. And a parameter `f: &dyn Fn(A) -> R`
    of the closure can be `f: impl Fn(A) -> R` in the head. The closure only calls `f`. Then a call can also give it `&name`, and this argument stays. The type of `x` can be `usize` for `let x = s.len();`, where `s` is a
    parameter `&[T]` of the function and nothing else binds `s`. A parameter `mut p: A` of the closure is `mut p: A` in the head.
191. `for ((slot, a), b) in v.iter_mut().zip(s).zip(s.iter().skip(1)) { B; *slot = E; C }` in Rust is `let mut slots = v.iter_mut(); for (a, b) in s.iter().zip(s.iter().skip(1)) { let slot = slots.next(); B;
    if let Some(slot) = slot { *slot = E; } C }`. The text shows that `v` is an array of `N` items, and that `s` has `M` items or fewer, where `M <= N` are literals: `s` has the three bindings `let mut s = [X; M];`,
    `let s = s.get_mut(..E).unwrap_or(&mut []);` and `let s = &*s;`. So each step has a slot, and the `if` always runs its block. The assignment can be in a block of the body. `slots` and `slot` have no other use, the body
    does not name `v`, and the six names are different.
192. `.map(g)` is `.map(Vec::into_flattened)`, by the text of `g` in `fixed`: `FLATTENED` takes each array of one number in its order, and puts its number into a new list. `into_flattened` gives the same numbers in the
    same order.
193. `let mut m = I; for n in 0..b { if let Some(d) = F { m = E; } }` is `let m = (0..b).filter_map(|n| F).fold(I, |x: f64, d| E');`, where `E'` is `E` with `x` for `m`. `fold` gives the closure the value that it
    keeps and the next `d`, and `filter_map` calculates `F` for the next `n` only then. So the two texts calculate the same `F` and `E` in the same order. `I` is one token, and `m`, `n`, `b` and `d` are four names. `F` does not
    read `m` or `d`, `E` does not read `n`, and `E'` does not read `m` if `x` is another name. `F` and `E` have no block, no closure, no `;`, no `?` and no other jump. Rust gives `x` the type `f64`.
194. `for p in a { B } for p in b { B }` is `for p in a.chain(b) { B }`: `chain` gives the items of `a`, and then those of `b`. The two patterns and the two bodies have the same tokens, and `a` and `b` are different names.
    Each of them has one binding `let a = x.y.iter().map(..);` or `let a = x.y.iter().flat_map(..);`, and the loop is its only use. `B` has no `break` and no label, because a `break` ends only one of the two loops. It can have
    `continue` and `return`. The items of `a` and `b` have the same type: without it, `chain` does not compile (E0271).
    The rules 192 to 194 are only for two files without an own function that has the name of a function of `OWN_WALKS`, and without an own item `Vec`, `Option`, `Some` or `None`.
195. `S::default` of another Rattle crate is the function `S::default` that Rust derives for a `struct S` of another module. The Rattle text is `fn default() -> Self { Self::N }`. Some unit compares the two `struct` and the two
    constants `S::N`. The Rust constant is `Self { a: T::M, .. }` with each field `a: T` in the order of the `struct`, and the Rust file of `T` has `impl Default for T` with the text `fn default() -> Self { Self::M }`. The
    derived function calls `T::default` for each field, so its value is the constant. The Rust file has no other `S::default`.
196. `x.g(..)` is `x.f(..)`, where `twins` in `units.py` gives the compared function `S::f` for `S::g`. The program compares the text of `S::g` with the Rattle text of `S::f`: they have the same parameters, the same result and the same
    body, and only the contracts are different. In the body of `S::g`, a call of another function of `twins` stands for its compared function too. `S::g` is `#[total]`. The text shows that `x` is an `S`: it is the `self` of a function
    of `S`, or a call `Self::m(..)` of a compared function that gives an `S`.
197. `let t: [fn(A) -> R; N] = [|q| E0, |q| E1, ..]; for g in t { B }` is `for n in 0..Nusize { let g = |q: A| -> R { match n { 0 => E0, 1 => E1, .., _ => E } }; B }`. Step `n` of the first loop calls the closure `n` of the table. In step
    `n` of the second one, `g` calculates the same `E`. The table has `N` closures, two or more, with the same name `q`. The `for` comes directly after the table, and this is its only use. Each `E` is one chain of names, `.`, `::` and
    calls. Each name in it is `q`, or it is in a path, or it is a field or a method. So a closure takes no value from the function. `B` only calls `g`, or gives it to `.map(g)`. The Rust function does not have the name `n`.
198. `let c = |g: fn(A) -> R, ..| { B };` with the calls `c(|q| E0, ..)`, `c(|q| E1, ..)` is `let c = |n: usize, ..| { let g = |q: A| -> R { match n { 0 => E0, .., _ => E } }; B };` with the calls `c(0, ..)`, `c(1, ..)`. The numbers
    are those of the calls in the order of the text, and there are two calls or more. So `g` calculates the `E` of the call. The closures, the uses of `g` and the name `n` are as in rule 197. `A` is a name `T`, or `&T`. Then it is
    also the type of `q`. `g` has one binding in the closure `c`. Each use of `c` is a call after its `let`, with such a closure as its first argument. A later `let c = V;` of the same block ends the text where `c` is this closure, at its last
    `;`. After it, `c` is another variable. There is no other binding of `c`. The rule moves `E` into the block of `c`. So no name of `E` but `q` and the fields and methods is one that the function binds, or that it declares. The rule
    reads each such closure of the function.
199. `const _: T = E;` in Rust gives no name, and the compiler only runs `E`. So it can stop a build, and it has no other effect. `E` has no `impl`, no attribute, no `unsafe`, and no macro but `assert!`, `debug_assert!` and `matches!`: an `impl` in it is one of
    the whole program. A unit that compares the file still names it (rule 108), or it is in `Not proved`.
200. `(E % (1 << 32)) as u32` is `E as u32`, where `E` is one operand, as in rule 120. The number is 2^32, and the cast of Rust takes the value modulo 2^32. Rattle has only a cast that keeps the number.
201. `= (0..u64::MAX).zip(g(..)).map(|(i, k): (u64, u32)|` is `= (0..).zip(g(..)).map(|(i, k): (u64, u32)|`: the type of the closure shows that the range has the type `u64` in the two texts. `g` is a compared
    function of the same Rust file that gives a `Vec` of numbers, and the function has no other meaning for its name. Such a `Vec` has less than 2^63 items, because each item has one byte or more. So `zip` ends before the
    range does, and Rust adds 1 to a number below 2^63 only.
202. `.zip(y.iter_mut())` is `.zip(&mut y)`, where the last `let` of `y` before it is `let mut y: Vec<T> = ..` or `let mut y = vec![..]`, in a block that is open there. `zip` calls `into_iter`, and for a `&mut Vec<T>` this function
    is `iter_mut`. In the same way `.zip(y.f.iter_mut())` is `.zip(&mut y.f)`, where `y` is a parameter with the type `&mut Self` or `&mut S` of a function of `impl S`, and `S` is a compared `struct` whose field `f` has the
    type `Vec<T>` in the Rust text. The function has no other binding of `y`, and no text of the two files has its own `into_iter`, `iter_mut` or `zip`.
203. `let n = E;` gives `n` its meaning in the rest of its block, and not the function `n` of the file. The body has no other binding of `n`, and each other `n` comes after this `let` in the same block. It is not a call, a path
    or a macro. The two bodies have the same tokens, so this is true in the two texts.
204. `has_room(0, x.len(), N); for (i, p) in (0..N).zip(&x)` is `for (i, p) in (0..).zip(&x)`, and `has_room(n, x.len(), N); for (i, p) in (n..N).zip(&x)` is `for (i, p) in (n..).zip(&x)`. The Rattle file has `HAS_ROOM`:
    an empty function that requires `n + x.len() < N`, and Rattle proves the `requires` of each call. The call comes directly before the statement, which can also start with `let` or `if let`. Then `zip` ends before the range does,
    and Rust adds 1 to a number below `N` only. `N` is a compared constant with the type `u32`, and nothing in the body binds this name. `x` is a parameter `&[T]`, or the only `let` of `x` gives it
    the value of a compared function of the Rust file: `g(..)` with a result `Vec<T>`, or `self.a.g(..)?` with a result `Result<Vec<T>, E>`, where the `struct` shows the type of `a`. So `x.len()` is the number of the items.
    The Rust text shows that the range has the type `u32`, which is the type of `N`: the known type of `n`, a closure `.map(|(i, p): (u32, T)|`, `.filter_map(..)` or `.find_map(..)` directly after the `zip`,
    or `if let Some(s) = v.get_mut(E) { *s = i; }` in the loop, with `let mut v = vec![0_u32; E];`.
205. `T::f` is the same function in the two texts if a unit compares the type `T`, and the function `T::f`. The `impl T` of Rattle can be in another file than `T`: the name `T` of this file, and of the Rust file with the function, is the compared type.
    A type has only one function `f` that is not from a trait, and it comes before a function of a trait.
206. `let p = x.v.drain(..).map(C).collect::<A>()?; x.v.clear();` is the same without `x.v.clear();`. `x.v` is a `Vec`: the only binding of `x` is `let mut x = S { .. }`, and the compared `struct S` has `v: Vec<T>`. `drain(..)` of Rust
    sets the length to 0 before it gives an item, and nothing can use `x.v` before the `collect` ends. So `clear` finds an empty list. The contract of `collect` in Rattle does not say what a `drain` leaves.
207. `(1u64 << n) as f64` is the number `2^n`, where `n` is an integer of at most 63: the shift loses no bit, and the cast is exact. The text can be in a body, and in a constant that a body uses.
208. `let g = |a: T, b: T| { E }; let [x, y, z] = v.each_ref().map(f); let m = g(g(x, y), z);` is `let m = v.iter().map(f).reduce(|a, b| E)?;`, where `let v = [A, B, C];` is the one binding of `v`. `reduce` starts with the
    first item and calls the closure for the value that it keeps and the next item. There is an item, so it gives a `Some`, and `?` does not leave the function. The array has two items or more. `f` is a compared function of
    the file, and the Rattle function is `#[total]`: no call panics, so the order of the calls of `f` and `g` has no effect. `E` has no jump and no `;`. The body has `g` and the names of the items only here. The rule is only for two
    files without an own `iter`, `map`, `reduce` or `each_ref`, and without an own item `Vec`, `Option`, `Some` or `None`.
209. The only argument `|x: A| f::<T>(x)` of a method is `f::<T>`, where `f` is the name of a function and not of a value in the body. The closure only gives its argument to `f`. Rattle cannot use a function that has a clause
    with a star as a closure.
210. `use fmath_dd::{A, B};` at the start of the body of a Rattle function is the `use crate::fmath::dd::{A, B};` of rule 76, or the path `crate::fmath::dd::A` of rule 55: each `A` of the body is the item `fmath_dd::A`. A unit compares this
    item with `crate::fmath::dd::A`. The other conditions of rule 76 are valid here too: nothing in the body binds `A`, and `A` is no macro and no field. The `use` has no `as`, no `*` and no `self`.
211. `a.wrapping_add(b)` is `a + b`, and `a.wrapping_sub(b)` is `a - b`, but only in the functions that `no_overflow` in `units.py` names. The two texts are NOT the same for all numbers: a Rust build with overflow checks panics
    where the Rattle text wraps. So each entry gives a file of the crate, the name of a law in it, the sums and differences of the Rust text, and the reason why none of them overflows. The program refuses an entry if the file does not have
    a law with that name, if the reason is empty, or if the function does not have exactly these sums. It does not read what the law says. It prints each entry in `Not proved`, and the line of the unit gives the number of these functions.
    A chain of these calls is one sum: `a.wrapping_add(b).wrapping_sub(1)` is `a + b - 1`. Rust does the steps of a sum from left to right, in the order of the calls. The entry has the whole sum, and the law must speak of each partial sum in
    this order: `a + b`, and then `a + b - 1`. The rule takes all the calls that follow each other, and it changes no order: `a - 1 + b` and `b + a - 1` have other partial sums, and the program refuses them.
    An entry is for the type `T`, which is `i32`, or the `i32` or `i64` that the entry has after its reason. The law must be for the numbers of `T`. The program does not take the type of `a` from the entry. The text must show that `a` is a `T`:
    - `a` is a parameter `x: T`, or `x.f`, where `x` is `self` or has the type `S` or `Self` in the head of the function or of a closure, and `S` is a compared struct of the file with a field `f: T` in the two texts.
    - Or `a` is one of the names `x`, `y`, `z` in `v.into_iter().flat_map(|(w, (x, y, z))| E)`, also after rule 84. The one binding of `v` is `let v = A.zip(g(..));`, where `A` is a name with fields and calls after it, and `g` is a compared
      function of the file with the result `Option<N>`. `zip` of an `Option` and of an iterator gives pairs with an `N`, so `(x, y, z)` takes an `N`. The program reads `type N = (T, U, V);` in the two texts. `types` in `units.py` has `N`, the two
      texts are the same, `N` has as many types as the pattern has names, and the type at the place of `a` is `T`. The two files have no own `Option`, and no own function that has the name of a function of `OWN_WALKS`.
    The function has one binding of `x`. The type of `a` decides the type of `b`: `T::wrapping_add` takes a `T`, and in Rust an integer `a` of the type `T` has no `+` with another integer type. So `k` in `x + k / 9` is a `T` too. `b` is a name, a
    field of one or an integer, and it can have `/ n` and `% n` after it, where `n` is an integer of more than 0. These operators come before `+` and `-`, and they do not overflow. Where the sum is not a whole value between two of the signs `(`,
    `)`, `,`, `=`, `:`, `;`, `{` and `}`, Rust has it in parentheses. Only the text of Rattle changes: `a.wrapping_add(b)` in Rust is never `a + b`.
212. `v.iter().fold(I, |m, p| [A, B, ..].into_iter().fold(m, |x: T, c| E))` is `v.iter().flat_map(|p| [A, B, ..]).fold(I, |x: T, c| E)`. The two texts take the items of `v` in their order, and the numbers of each array in their order, and each step
    gives `E` the value of the step before it. `I` is one token. `A`, `B` and so on are names or fields of names, so they have no effect. No one of them is `m`. `E` does not read `p`, and it reads `m` only if `x` is the same name. `E` has no
    block, no closure, no `;`, no `?` and no other jump. The names `m`, `p` and `c` are different. The rule is only for two files without an own function that has the name of a function of `OWN_WALKS`, and without an own item `Vec`, `Option`, `Some` or
    `None`.
213. `v.iter().all(|p| f(p).into_iter().all(t))` is `v.iter().flat_map(f).all(t)`. The two texts test the items of `v` in their order, and the numbers of each array in their order, and stop at the first one that fails the test. `f` and `t` are
    names, and each has one binding in the function, before this place and in a block that is still open: `let f = |q: &T| [A, B, ..];` and `let t = |x: U| E;`. `A`, `B` and so on are names or fields of names, so they have no effect.
    `E` has no block, no closure, no `;`, no assignment, no `?` and no other jump. So the two texts make the same calls in the same order. `p` is one name, and it is not `f` or `t`. The rule is only for two files as in rule 212.
215. A `struct S { .. }` of Rattle can have fewer fields than the one of Rust. The fields that it has are the same, in the same order, and `Not proved` names the other ones. A compared function has the same text in the two languages, and the
    compiler of Rattle refuses each text that names a field that is not there. So no compared function reads or writes such a field. No text can use such a field without its name: `S` derives only `Clone` and `Copy` in Rattle, and the Rattle
    file has no `impl T for S`, so there is no `==`, no order, no hash and no text of a whole `S`. The copy of `S` has the copies of its fields. No function of the Rattle file makes an `S` or takes it apart: it has no `S { .. }` and no
    `Self { .. }`. No function in another file can, because no field of the two texts is `pub`. The Rattle file has no name of `LAYOUT`, so nothing reads the size of `S`. No field in Rust has an attribute.
230. `S { v: { let mut w = Vec::new(); for p in I.iter() { w.push(E); } w }` is `S { v: I.iter().map(|p| E).collect()`, for the first field `v` of a compared struct `S` of the file, where the type of `v` in Rust is
    `Vec<..>`. `collect` calls the closure for one item after the other, and keeps the values in this order. `I` is a name, or a field of one, and Rust has the same `I`, `p` and `E`. `p` is a name or `&` and a name. `E` is
    one operand with no jump, no closure and no `;`. The name `w` has no other place in the function. The rule is only for two files without an own `iter`, `map`, `collect` or `push`, without an own `Vec`, and without `capacity`.
231. `g(&mut v);` is `v.sort_by(|a, b| a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1])));`, where `v` is a name, by the text of `g` in `fixed`. The parameter of `g` is a `&mut [[Real; 2]]`. `g` has two branches with this
    sort. The one has `A::total_cmp` and the other `B::total_cmp`, and `rattle_only` shows that each of them is `f64::total_cmp`, as in rule 130. So the two branches do the same, and only their contracts are different.
    The rule is only for two files without an own `sort_by`, `then`, `iter` or `any`.
235. `static N: T = E;` of a Rust file is `const N: T = E;`. It has no `mut`, no `pub` and no attribute, and `T` has only arrays, `f64` and integer types. So no code can change it, and it has no destructor: each read of `N`
    gives the value of `E`, as for the constant. The two are different only in their address: a `static` has one, and a constant can have more. So the rule refuses a Rust file that has `ptr`, `addr_of`, `as_ptr`, a raw pointer or another
    name of `STATIC_PLACES`, or `&N` alone. `&N[..]`, `N.get(i)` and a row that they give, also as a `&'static [f64]`, are permitted: the two texts then give a slice with the same values. This says nothing about its address. `consts` names each `static` of the file.
236. A name of capital letters and digits, such as `D1`, is not a constant where the file has a `struct` with this name and no constant with it. It stays a name, so the two texts must have the same one.
237. A closure of rule 100 can change what it captures: `let mut c = |..| { E };`. Then each of its first parameters in the head is `v: &mut A`, and each call gives `&mut v`. `v` has one of two forms. It is a parameter
    `mut v: impl FnMut(..)` of the function, `A` is `impl FnMut(..)`, and `E` only calls `v`. Or `v` has the one binding `let mut v = std::mem::replace(o, w).into_iter().peekable();` in a block that has the closure in it, where
    `o: &mut Vec<X>` is a parameter that nothing else binds. Then `A` is `Peekable<IntoIter<X>>`, and `E` only has `v.next_if(..)`. The closure captures a reference to `v`, so a call reads and changes `v` itself, as the
    function does. No other text has the name `v` from the closure to the end of the statement with its last call. (Rust refuses such a use too: the closure has the only reference.)

Some rules have more forms. Rule 1: `x / Real::new(j as f64)` is `x / (j as f64)`, where `j` can also be an integer literal or an integer constant, and the argument `f64::from_bits((-v).to_bits())` is `-v`. Rule 2:
`f64::EPSILON` is a value. Rule 169: the value can also be in a constant `N: Self = Self(..)`, if it is an `f64`. Rule 25: `l` can also be the name of a value in the body. Rule 29: `rattle_only` can name a `struct`. Rule 30:
a `match` can come after a lint attribute. Rule 26: a parameter `impl Fn(A) -> R` can also have `+ Unconditional + Drop`, also with `for<'a>` before `Fn`.
Rule 44: `left_out` also names each `mod m { .. }` in the file. Rule 65: `v` can also be `self.f()`, where the signature of `f` gives the type, and `.nth(1)` can come last. `v` can also be `f(..)` for a compared
function `f` of the file that has no type parameters: its signature gives the type.
Rule 71: in a constant, the last comma of an array has no effect. Rule 84: `move` can come before the closure. Rule 108: `const _: () = assert!(E, "text");` can be
in the two texts. `consts` names it as `_`, and `E` is compared. A `const _` gives no name.
Rules 35 and 65: an integer literal that is an index, as in `v[0]`, does not take a type from `R`: `v` decides it. Rule 84: `|p, q| { let (a, b) = p; let (c, d) = q; E }`
is `|(a, b), (c, d)| E`. No name of a pattern is another parameter. Rule 86: a parameter with an integer type goes to `fmath_x::f` as it is. Rule 35: `let mut f = |..| E` has `mut f = |..| -> R` in `closures`. The contract of a closure in `E` is not code: its literals decide no type. The literal of an arm `0 =>` of `match x {` has the type of the parameter `x`
of the closure, if that is a type of whole numbers and nothing else binds `x`. Rule 58: `Vec`, `Option` and `HashMap` are
empty, and an `AtomicBool` of `core::sync::atomic` is `AtomicBool::new(false)`: `core` says that for its `default`. Rule 60: `<T> .. where T: B` is `<T: B>`. Rule 6: in a generic unit, it is only for the last expression of a block. Rule 66: more than one pattern can come first. Rule 68: `FRAC_PI_2` and `TAU` are values, and
a body can have the path, or the name that `use core::f64::consts::TAU;` gives. Rule 89: `consts` can name such a constant. Rule 72: `MaybeNan::min` is `Real::min`, and `Real::abs` is `f64::abs`.

`#[cfg(doc)] use ..;` has no effect on a program.
An import can have groups in groups and new names: `use a::{b, c::{d as e}};` is `use a::b; use a::c::d as e;`. `imports` in `units.py`
has the path `a::c::d as e` for the name `e`. `underived` can name `Hash`, and then no compared function calls `hash`.
In a function, the name of a parameter is not the function of the file with that name. Before `::`, the name of a type of the file, or `Self`, shows which function or constant a path can take.

A function of `different` in `units.py` has another text in Rattle, and no rule accepts it. The program checks its signature, and
that the bodies are not the same. It gives the reason in `Not proved`. No compared function can call that function. The text of the caller
must show it for each function with the same name: another type `S`, another trait or a module in `S::f`, another type in the head `x: S` for `x.f(..)`, another type of the field `a` or of the result of `g` for `self.a.f(..)` and `self.g(..).f(..)`
(the `struct` or the function is in the same file, and `g` takes `self` as the caller does), 
another type `T` for `x.f(..)` in `p.iter().m(|x| ..)`, where the parameter `p` is `&[T]` and nothing else binds `x` or `p`, a comparison in parentheses for `(a < b).f(..)`, which is a `bool`, another number of arguments, `x: impl T` or `x: P` for a type parameter `P`,
a closure as an argument of the type `f64`, `Self` or `&T`, a type parameter `S` in `S::f` for a function of `impl T`,
a type (or a trait of the file of its `impl`) that no module that the caller names can give (only with a checkout of SCX, which has all the modules; without one, `NOT_CALLED` in `units.py` names these functions), or a private function (or one with `pub(super)`) that the module of the caller cannot name:
a function that calls it is in `different` too. `signatures` names each such function whose signature, or the head of whose `impl`,
is also another one. An item of `unlike` is the same thing for a `struct`, an `enum`, a trait, an `impl T for S` or a constant: the program
checks that the two texts have an item with that name and that they differ. A compared function cannot name it.
`helpers` in `units.py` names each item that only the Rattle text of such a function uses, also an `unsafe impl`, with the reason. It can
also name a function that only Rattle has in a trait or in an `impl T for S`, as `signature T::f` and `fn <S as T>::f`, if no Rust text that can use `T` has the name `f`. `Not proved`
gives these names too. No unit compares them, so a compared function that names one of them is refused.

The same name must also mean the same thing. Each function and each type that a compared function names
is an item of its file or an import, and some unit must compare the two items that the two texts name.
A function whose text `units.py` fixes in the Rattle file can stand for the Rust one.

These forms have no rule, because they can give a name or an operator another meaning: an item or an attribute
in a body (but see the rules 30, 37, 47, 50 and 51), a trait or `impl T for S` outside the generic units, a macro (but see
the rules 40, 46, 53 and 116), an import of Rust that no unit has in `imports`, a local name `at`, `fma`, `row` or `dd` that is called,
a cast of rule 1 or 12 after a unary operator, `return` or `?` in the closure of rule 6, and a carriage return
inside a line.

The comparison does not see an `impl` in a Rust file that no unit has.

Contracts are not compared, but for `two_prod_err` and `two_prod`: each copy has the contract that `fmath_links`
proves for `fmath_split`, the branch for wasm32.

`units.py` lists the files and the functions. A new function needs an entry there, and a rule here
only if its texts differ in a new way. Some helpers, such as `at`, `fma` and `row`, must have the
text that `units.py` gives, because the rules use it.
"""
import argparse
import dataclasses
import functools
import multiprocessing
import os
import pathlib
import re
import struct
import sys

from replaced.known import REPLACED
from units import EXACT, EXPANDS, FMATH, LOADED, NOT_CALLED, PARTS, PASSES_ON, ROOT, TREE, UNITS, Unit

FMA = 'any(target_feature = "fma", target_arch = "aarch64", target_arch = "x86_64")'
# Attributes with no effect on a result.
PLAIN = {"inline", "cold", "must_use", "expect", "allow", "total"}
PLAIN_CFG = (
    'cfg_attr(target_arch = "wasm32", inline)',
    'cfg_attr(target_feature = "avx2", inline(never))',
    f"cfg_attr({FMA}, allow(dead_code))",
)


class Differs(Exception):
    """The texts do not agree, or one has a form that no rule covers."""


# Tokens: ("id", name), ("i", integer), ("f", bits of an f64), ("s", string), ("p", other), and
# ("k", integer, type) for an integer with a suffix or a constant. A constant that is a list becomes ("c", text).

LEX = re.compile(
    r"""(?P<skip>\s+|//[^\n]*)
    |(?P<block>/\*)
    |(?P<raw>\b(?:br|cr|r|b|c)\#*")
    |(?P<s>"(?:[^"\\]|\\.)*")
    |(?P<life>'[A-Za-z_]\w*(?!')|'(?:[^'\\]|\\[^u]|\\u\{[0-9a-fA-F]+\})')
    |(?P<hex>0x[0-9a-fA-F_]+|0b[01][01_]*)
    |(?P<f>\d[\d_]*(?:\.\d[\d_]*(?:[eE][+-]?\d[\d_]*)?|[eE][+-]?\d[\d_]*))
    |(?P<i>\d[\d_]*)
    |(?P<id>[^\W\d]\w*)
    |(?P<p>\.\.=|->|=>|::|&&|\|\||==|!=|<=|>=|<<|>>|\.\.|.)""",
    re.X | re.S,
)
SUFFIX = {"f64", "u128", "u64", "i64", "u32", "i32", "usize"}
GENERIC_SUFFIX = {"i128", "u16", "i16", "u8", "i8", "isize"}  # Only for the generic units.


def bits(x):
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def real(b):
    return struct.unpack("<d", struct.pack("<Q", b))[0]


@functools.lru_cache(maxsize=64)
def lex(text, generic=False):
    """The tokens of `text`, and the place of each one. A file of a generic unit can have the numbers of `GENERIC_SUFFIX`, and `1.` (rule 43)."""
    if re.search(r"\r(?!\n)", text):  # Rust does not end a comment there.
        raise Differs("a file has a carriage return inside a line")
    out, at, i = [], [], 0
    while i < len(text):
        m = LEX.match(text, i)
        kind, word, start = m.lastgroup, m[0], i
        i = m.end()
        if kind == "block":
            depth = 1
            while depth:
                n = re.compile(r"/\*|\*/").search(text, i)
                if not n:
                    raise Differs("a block comment has no end")
                depth += 1 if n[0] == "/*" else -1
                i = n.end()
            continue
        if kind == "skip":
            continue
        if kind == "raw":  # Its end is not the one of a usual string.
            raise Differs(f"a string starts with `{word}`, which has no rule")
        if kind in ("hex", "i", "f"):
            s = re.compile(r"[^\W\d]\w*").match(text, i)
            if s:
                if s[0] not in SUFFIX and not (generic and s[0] in GENERIC_SUFFIX) or kind == "f" and s[0] != "f64":
                    raise Differs(f"the number {word}{s[0]} is not known")
                i = s.end()
                kind = "f" if s[0] == "f64" else "k"
            elif generic and kind == "i" and re.compile(r"\.(?![\w.])").match(text, i) and out[-1:] != [("p", ".")]:  # rule 43
                i += 1
                kind = "f"
            digits = word.replace("_", "")
            if kind == "f":
                tok = ("f", bits(float(digits)))
            else:
                number = int(digits, {"0x": 16, "0b": 2}.get(digits[:2], 10))
                tok = ("k", number, s[0]) if s else ("i", number)
        else:
            tok = ({"life": "p"}.get(kind, kind), word)
        out.append(tok)
        at.append((start, i))
    return tuple(out), tuple(at)


def toks(text):
    return list(lex(text)[0])


def show(ts):
    def one(t):
        return repr(real(t[1])) if t[0] == "f" else str(t[1])

    return " ".join(one(t) for t in ts)


def spell(ts):
    """Like [`show`], with the spaces that Rust text has. Only for types."""
    text = show(ts)
    for tight in ("::", "<", ">", "[", "]", "(", ")", "&"):
        text = text.replace(f" {tight}", tight).replace(f"{tight} ", tight)
    return re.sub(r" ([,;:])", r"\1", text).replace(">as", "> as")


P = {c: ("p", c) for c in ("(", ")", "[", "]", "{", "}", ",", ";", "=", "-", "&", "&&", ":", "::", "#", "->", ".")}
CLOSE = {P["("]: P[")"], P["["]: P["]"], P["{"]: P["}"]}


def word(name):
    return ("id", name)


def end(ts, i):
    """The place after the bracket group that starts at `i`."""
    stack = []
    for j in range(i, len(ts)):
        if ts[j] in CLOSE:
            stack.append(CLOSE[ts[j]])
        elif ts[j] in CLOSE.values():
            if not stack or stack.pop() != ts[j]:
                raise Differs("the brackets do not match")
            if not stack:
                return j + 1
        elif not stack:
            raise Differs(f"a bracket is missing before `{show(ts[j:j + 5])}`")
    raise Differs("a bracket has no end")


def find(ts, stop, i):
    """The first place from `i` of a token of `stop` outside all brackets."""
    while i < len(ts):
        if ts[i] in stop:
            return i
        i = end(ts, i) if ts[i] in CLOSE else i + 1
    raise Differs(f"no `{show(stop)}` found")


def split(ts, sep):
    """`ts` in parts at each `sep` outside all brackets."""
    parts, start, i = [], 0, 0
    while i < len(ts):
        if ts[i] == sep:
            parts.append(ts[start:i])
            start = i + 1
        i = end(ts, i) if ts[i] in CLOSE else i + 1
    return parts + [ts[start:]]


def starts(ts, i, text):
    want = toks(text)
    return ts[i : i + len(want)] == want


class Item:
    def __init__(self, kind, name, ts, span):
        self.kind, self.name, self.ts, self.span = kind, name, ts, span
        self.short = None  # From `one_of`.
        self.block = []  # The head of the `impl S` that has the item.


CONTRACT = (word("requires"), word("ensures"), word("total_if"), word("panics_only_if"))


def of_contract(ts, i, generic=False):
    """Whether the brace at `i` opens a clause of a contract: `ensures {` or, with a name, `ensures near {`."""
    named = CONTRACT if generic else CONTRACT[1:2]
    if generic and ts[i - 1] == ("p", "*") and ts[i - 2] == word("ensures"):  # rule 112
        return ts[i] == P["{"]
    return ts[i] == P["{"] and (ts[i - 1] in CONTRACT or ts[i - 1][0] == "id" and ts[i - 2] in named[:2])


# Rule 116: the program expands each macro of `macros`, and then compares the items that it makes.


class OfCall(tuple):
    """A token that a call gives to a macro. It is equal to the same token in the text of the macro."""


def render(ts):
    """Rust text with these tokens."""
    text = " ".join(f"{t[1]}{t[2]}" if t[0] == "k" else repr(real(t[1])) if t[0] == "f" else str(t[1]) for t in ts)
    if toks(text) != [tuple(t) for t in ts]:
        raise Differs("the text of a macro is not understood")
    return text


def macro_nodes(ts, pattern):
    """A pattern or a body of `macro_rules!`: ("one", token), ("var", name, kind) and ("many", nodes, separator, sign)."""
    out, i = [], 0
    while i < len(ts):
        if ts[i] != ("p", "$"):
            out.append(("one", ts[i]))
            i += 1
        elif ts_at(ts, i + 1) == P["("]:
            j = end(ts, i + 1)
            sep = [] if ts_at(ts, j) in MANY else ts[j : j + 1]
            sign = ts_at(ts, j + len(sep))
            if sign not in MANY or sep not in ([], [P[","]]) or sep and (pattern or sign == MANY[2]):
                raise Differs(f"a macro has a repetition that no rule covers: {show(ts[i:j + 3])}")
            out.append(("many", macro_nodes(ts[i + 2 : j - 1], pattern), sep, sign))
            i = j + len(sep) + 1
        elif i + 1 == len(ts) or ts[i + 1][0] != "id" or ts[i + 1] == word("crate"):
            raise Differs(f"a macro has a form that no rule covers: {show(ts[i:i + 3])}")
        elif not pattern:
            out.append(("var", ts[i + 1][1], ""))
            i += 2
        elif ts_at(ts, i + 2) != P[":"] or ts_at(ts, i + 3) not in map(word, ("ident", "literal", "tt")):
            raise Differs(f"a macro has a parameter that no rule covers: {show(ts[i:i + 4])}")
        else:
            out.append(("var", ts[i + 1][1], ts[i + 3][1]))
            i += 4
    return out


MANY = (("p", "*"), ("p", "+"), ("p", "?"))


def one_reading(nodes):
    """Refuses a pattern where the end of a repetition is not clear from the next token."""
    for n, x in enumerate(nodes):
        if x[0] == "many":
            after, first = nodes[n + 1] if n + 1 < len(nodes) else None, x[1][0]
            clear = after is None or after[0] == "one" and (after[1] in CLOSE.values() or first[0] == "one" and first[1] != after[1])
            if not clear:
                raise Differs("a macro has a repetition whose end is not clear")
            one_reading(x[1])


def macro_match(nodes, ts, i):
    """The place after the text that the pattern takes, with the values of its names, or None."""
    env = {}
    for x in nodes:
        t = ts_at(ts, i)
        if x[0] == "many":
            rounds = []
            while x[3] != MANY[2] or not rounds:
                hit = macro_match(x[1], ts, i) if i < len(ts) else None
                if hit is None or hit[0] == i:
                    break
                rounds.append(hit[1])
                i = hit[0]
            if x[3] == MANY[1] and not rounds:
                return None
            env |= {name: [e[name] for e in rounds] for name in names_of(x[1])}
            continue
        if t is None:
            return None
        if x[0] == "one":
            if t != x[1]:
                return None
            i += 1
            continue
        if x[2] == "literal" and (t == P["-"] or t[0] == "p" and t[1][:1] == "'" or t in (word("true"), word("false"))):
            raise Differs(f"a macro takes a literal that no rule covers: {show([t])}")
        fits = {"ident": t[0] == "id" and t != word("_"), "literal": t[0] in ("s", "i", "k", "f"), "tt": t not in CLOSE.values()}
        if not fits[x[2]]:
            return None
        j = end(ts, i) if x[2] == "tt" and t in CLOSE else i + 1
        env[x[1]] = tuple(ts[i:j])
        i = j
    return i, env


def names_of(nodes):
    return {n for x in nodes for n in ([x[1]] if x[0] == "var" else names_of(x[1]) if x[0] == "many" else [])}


def macro_body(nodes, env):
    """The text that a macro gives."""
    out = []
    for x in nodes:
        if x[0] == "one":
            out.append(x[1])
        elif x[0] == "var":
            if not isinstance(env.get(x[1]), tuple):
                raise Differs(f"a macro uses `${x[1]}` in a way that no rule covers")
            out += env[x[1]]
        else:
            lists = {n: env[n] for n in names_of(x[1]) if isinstance(env.get(n), list)}
            if len({len(v) for v in lists.values()}) != 1:
                raise Differs("a repetition of a macro has no clear length")
            for k in range(len(next(iter(lists.values())))):
                out += [*x[2] * (k > 0), *macro_body(x[1], {**env, **{n: v[k] for n, v in lists.items()}})]
    return out


def macro_arms(ts):
    """The arms of `macro_rules! NAME { (PATTERN) => { BODY }; .. }`."""
    arms, i = [], 0
    while i < len(ts):
        j = end(ts, i)
        if ts[i] not in CLOSE or ts_at(ts, j) != ("p", "=>") or ts_at(ts, j + 1) != P["{"]:
            raise Differs(f"an arm of a macro is not understood: {show(ts[i:i + 6])}")
        k = end(ts, j + 1)
        pattern = macro_nodes(ts[i + 1 : j - 1], True)
        one_reading(pattern)
        arms.append((pattern, macro_nodes(ts[j + 2 : k - 1], False)))
        if k < len(ts) and ts[k] != P[";"]:
            raise Differs(f"an arm of a macro is not understood: {show(ts[k:k + 6])}")
        i = k + 1
    return arms


def macro_call(macros, name, given):
    """What `NAME!(given)` gives: the first arm that takes the whole text."""
    for pattern, body in macros[name]:
        hit = macro_match(pattern, given, 0)
        if hit and hit[0] == len(given):
            return macro_body(body, hit[1])
    raise Differs(f"no arm of `{name}!` takes its text")


def macro_items(macros, ts):
    """The items that a text gives after each call of a macro of `macros`. No token `#[doc = ..]` stays."""
    out, i, depth = [], 0, 0
    while i < len(ts):
        t = ts[i]
        if ts[i : i + 4] == [P["#"], P["["], word("doc"), P["="]]:
            i = end(ts, i + 1)
        elif t[0] == "id" and t[1] in macros and ts_at(ts, i + 1) == ("p", "!"):
            j = end(ts, i + 2)
            before, after = out[-1] if out else None, ts_at(ts, j)
            new = macro_call(macros, t[1], ts[i + 3 : j - 1])
            if depth == 0 and before in (None, P["}"], P[";"]) and ts[i + 2] == P["{"]:
                if any(x[0] == "id" and not isinstance(x, OfCall) for x in ts[i + 3 : j - 1]):  # The names of two macros are apart.
                    raise Differs(f"`{t[1]}!` takes a name of another macro")
                out += macro_items(macros, new)
            elif before == ("p", "=>") and after == P[","]:
                own = {x[1] for x in new if x[0] == "id" and not isinstance(x, OfCall) and not x[1][0].isupper()}
                if own - {"true", "false"} or not new or {P[","], P[";"], ("p", "=>"), ("p", "!")} & set(new) or P["{"] in new:
                    raise Differs(f"`{t[1]}!` gives an expression that no rule covers: {show(new)}")
                out += new
            else:
                raise Differs(f"a call of `{t[1]}!` is in a place that no rule covers")
            i = j
        elif t == word("stringify") and ts_at(ts, i + 1) == ("p", "!"):
            if ts[i + 2] != P["("] or ts[i + 3][0] != "id" or ts[i + 4] != P[")"]:
                raise Differs(f"`stringify!` is not understood: {show(ts[i:i + 6])}")
            out.append(OfCall(("s", f'"{ts[i + 3][1]}"')))
            i += 5
        else:
            depth += (t in CLOSE) - (t in CLOSE.values())
            out.append(t)
            i += 1
    return scan(out, length_of_names)


def length_of_names(ts, i):
    """The length `["a", "b"].len()` or `<[&str]>::len(&["a", "b"])` of an array type is its number."""
    if i < 2 or ts[i - 1] != P[";"] or ts[i - 2] not in (word("Self"), word("str"), word("u8")):
        return None
    slice_ = starts(ts, i, "<[&str]>::len(&[")
    at = i + len(toks("<[&str]>::len(&[")) - 1 if slice_ else i
    if ts[at] != P["["]:
        return None
    j = end(ts, at)
    parts = [x for x in split(ts[at + 1 : j - 1], P[","]) if x]
    tail = toks(")]") if slice_ else toks(".len()]")
    if ts[j : j + len(tail)] != tail or any(len(x) != 1 or x[0][0] not in ("s", "i") for x in parts):
        return None
    return [("i", len(parts))], j + len(tail) - 1


def expanded(text, names, read):
    """The text of a Rust file with the items that its macros make. `read` gives the text that `include!` takes."""
    ts, at = lex(text, True)
    ts, macros, i, out, last = list(ts), {}, 0, [], 0

    def put(k, new):
        nonlocal last
        out.extend((text[last : at[i][0]], new))
        last = at[k - 1][1]

    def call(ts, i):
        """The items of a call at `i`, and the place after it."""
        if ts[i][1] not in macros or ts_at(ts, i + 2) != P["{"]:
            raise Differs(f"a file has a call of a macro that no rule covers: {show(ts[i:i + 4])}")
        j = end(ts, i + 2)
        given = [OfCall(t) for t in ts[i + 3 : j - 1]]
        made = macro_items(macros, macro_call(macros, ts[i][1], given))
        theirs = {t for t in made if isinstance(t, OfCall) and t[0] == "id"}
        if theirs & {t for t in made if not isinstance(t, OfCall)}:  # A macro keeps its own names apart from these.
            raise Differs(f"a call of `{ts[i][1]}!` gives a name that the macro has too")
        return render(made), j

    while i < len(ts):
        if ts[i] in CLOSE:
            i = end(ts, i)
            continue
        if ts_at(ts, i + 1) != ("p", "!") or ts[i][0] != "id":
            i += 1
            continue
        if ts[i] == word("macro_rules"):
            name, j = ts[i + 2][1], end(ts, i + 3)
            if name in macros or name not in names or ts_at(ts, i - 1) == P["]"] or ts[i + 3] != P["{"]:
                raise Differs(f"`macros` in `units.py` does not have `{name}!` of a file, or it is there two times")
            macros[name] = macro_arms(ts[i + 4 : j - 1])
            put(j, "")
        elif ts[i] == word("include"):
            j = end(ts, i + 2)
            if ts_at(ts, i - 1) == P["]"] or len(ts[i + 3 : j - 1]) != 1 or ts[i + 3][0] != "s" or "\\" in ts[i + 3][1] or ts_at(ts, j) != P[";"]:
                raise Differs(f"an `include!` is not understood: {show(ts[i:j])}")
            theirs, k, made = toks(read(ts[i + 3][1][1:-1])), 0, []
            while k < len(theirs):
                one_, k = call(theirs, k)
                made.append(one_)
            j += 1
            put(j, "\n".join(made))
        elif ts_at(ts, i - 1) in (None, P["}"], P[";"]):
            new, j = call(ts, i)
            put(j, new)
        else:
            i += 2
            continue
        i = j
    if set(macros) != set(names):
        raise Differs(f"`macros` in `units.py` names a macro that the file does not have: {', '.join(sorted(set(names) - set(macros)))}")
    new = "".join((*out, text[last:]))
    left = toks_of(new)
    if any(t == word("macro_rules") or t[0] == "id" and t[1] in macros and ts_at(left, n + 1) == ("p", "!") for n, t in enumerate(left)):
        raise Differs("a file has a call of a macro in a place that no rule covers")
    return new


EXPANDS["expanded"] = functools.lru_cache(maxsize=8)(expanded)


@functools.lru_cache(maxsize=64)
def items(text, rattle, generic=False):
    """The items of a file, without attributes and `pub`. A test module is left out."""
    ts = list(lex(text, generic)[0])
    return tuple(items_from(ts, 0, len(ts), rattle, "", generic))


def items_from(ts, i, stop, rattle, owner, generic=False):
    """The items from `i` to `stop`. `owner` is the start of their names."""
    out = []
    while i < stop:
        attributes = []
        while ts[i] == P["#"]:
            inner = ts[i + 1] == ("p", "!")
            j = end(ts, i + 1 + inner)
            if not inner:
                attributes.append(ts[i + 2 : j - 1])
            i = j
            if i == stop:
                raise Differs("a file ends after an attribute")
        if ts[i] == word("pub"):
            i = end(ts, i + 1) if ts[i + 1] == P["("] else i + 1
        if generic and rattle and ts[i] == word("unsafe") and ts_at(ts, i + 1) == word("impl"):  # Only `helpers` can name it.
            attributes.append([word("unsafe")])
            i += 1
        start = i
        if i + 1 >= stop:
            raise Differs("an item has no name")
        kind, name = ts[i][1], ts[i + 1][1]
        if kind == "const" and ts[i + 1] == word("fn"):
            kind, name = "fn", ts[i + 2][1]
            start = i if generic else i + 1  # rule 70
        if generic:
            if kind == "static" and not rattle and not owner and stands(ts, start, attributes):
                kind, ts = "const", [*ts[:start], word("const"), *ts[start + 1 :]]
            if kind not in GENERIC_KINDS and not (kind == "ghost" and rattle):
                raise Differs(f"a file has an item that no rule covers: {show(ts[i:i + 6])}")
            if kind == "ghost":
                i, name = ghost(ts, i)
                out.append(Item(kind, owner + name, ts[start:i], (start, i)))
                out[-1].odd, out[-1].total = [show(a) for a in attributes], False
                continue
        unnamed = kind == "const" and name == "_"  # rule 199
        i = find(ts, (P[";"],) if unnamed or generic and kind in ("const", "type") else (P[";"], P["{"]), i)
        if unnamed and not without_effect(ts[start:i]):
            raise Differs(f"a `const _` can have an effect outside it: {show(ts[start:i][:12])}")
        if kind == "fn" and rattle:
            while of_contract(ts, i, generic):
                i = find(ts, (P["{"], P[";"]) if generic else (P["{"],), end(ts, i))
        braces = ts[i] == P["{"]
        head = i
        i = end(ts, i) if braces else i + 1
        if kind == "use" and braces and i < len(ts) and ts[i] == P[";"]:
            i += 1
        if i > stop:
            raise Differs(f"`{name}` does not end in its block")
        if toks("cfg(test)") in attributes or generic and kind == "use" and toks("cfg(doc)") in attributes:
            continue
        odd = [show(a) for a in attributes if not a or a[0][1] not in PLAIN and a not in map(toks, PLAIN_CFG)]
        if generic and rattle and kind == "fn" and braces:  # rule 34: `total` stays false, and the unit must name the function.
            odd = [x for x in odd if x not in ("partial", "never_panics")]  # The second is a promise, as a contract.
        inner = []
        own = kind == "impl" and (inherent(ts[start:head]) if generic else ts[start + 2] == P["{"])
        if generic and (kind == "trait" or kind == "impl" and not own):  # rules 27 and 28
            if not braces:
                raise Differs(f"a trait or an `impl` has no block: {show(ts[start:i])}")
            top = ts[start:head]
            if rattle:
                top = without_level(top)
                top = scan(top, with_arrow) if name_of_closure(top) else top
            if kind == "impl":
                kind, name = "impl for", of_trait(top)
            inner = items_from(ts, head + 1, i - 1, rattle, f"{owner}{name}::", generic)
            out.append(Item(kind, f"{owner}{name}", top, (start, head)))
        elif generic and kind == "fn" and not braces:
            out.append(Item("signature", f"{owner}{name}", ts[start:i], (start, i)))
        elif own:  # rule 16
            name = own[1] if generic else name
            inner = items_from(ts, head + 1, i - 1, rattle, f"{name}::", generic)
            out.append(Item(kind, name, [*ts[start : head + 1], P["}"]], (start, i)))
            for x in inner:
                x.block = single(ts[start:head])
        else:
            out.append(Item(kind, f"{owner}{name}" if owner else name, ts[start:i], (start, i)))
        out[-1].odd, out[-1].total = odd, [word("total")] in attributes
        for x in inner:  # An attribute of the block is one of each function in it.
            x.odd = [*odd, *x.odd]
        out += inner
    return out


def without_effect(ts):  # rule 199
    """Whether a `const _` only has code that the compiler runs: no item in it is of the whole program, and each macro is one of `core` that checks."""
    calls = {ts[k][1] for k in range(len(ts) - 1) if ts[k][0] == "id" and ts[k] not in KEYWORDS and ts[k + 1] == ("p", "!")}
    return calls <= {"assert", "debug_assert", "matches"} and not any(word(k) in ts for k in ("impl", "macro_rules", "extern", "static", "unsafe", "include")) and P["#"] not in ts


# Names of Rust that can show the address of a value.
STATIC_PLACES = {word(k) for k in ("ptr", "addr_of", "addr_of_mut", "as_ptr", "as_ptr_range", "as_mut_ptr", "raw", "NonNull", "transmute", "addr", "unsafe")}


def stands(ts, i, attributes):  # rule 235
    """Whether the `static` at `i` is a constant for each function of the file: no code can change it, and none can see where it is."""
    if attributes or ts[i - 1] in (word("pub"), P[")"]) or starts(ts, i, "static mut") or ts_at(ts, i + 2) != P[":"]:
        return False
    name, stop = ts[i + 1], find(ts, (P["="],), i)
    plain = {P["["], P["]"], P[";"], word("f64"), *(word(k) for k in WHOLE)}
    if not all(t in plain or t[0] == "i" for t in ts[i + 3 : stop]):
        return False
    alone = any(t == P["&"] and ts_at(ts, k + 1) == name and ts_at(ts, k + 2) not in (P["["], P["."]) for k, t in enumerate(ts))
    return not alone and not any(t in STATIC_PLACES or t == ("p", "*") and ts_at(ts, k + 1) in (word("const"), word("mut")) for k, t in enumerate(ts))


def all_compared(unit, file):  # rule 235
    """`consts` names each `static` of a Rust file."""
    ts, i = list(lex(unit.text[file], True)[0]), 0
    while i < len(ts):
        if ts[i] == word("static") and not any(f == file and word(n) == ts[i + 1] for (_, n), f in unit.consts.items()):
            raise Differs(f"a file has an item that no rule covers: {show(ts[i : i + 6])}")
        i = end(ts, i) if ts[i] in CLOSE else i + 1


# What a file of a generic unit can have. `scope` gives the errors for the forms inside.
GENERIC_KINDS = {"const", "fn", "struct", "enum", "use", "mod", "type", "impl", "trait"}


def ghost(ts, i):
    """The place after `ghost { .. };`, `ghost NAME: { .. };`, `ghost NAME: { .. } = { .. };` or `ghost NAME = { .. };`, and the name."""
    named = ts[i + 1] != P["{"]
    brace = i + 3 if named else i + 1
    if named and (ts[i + 1][0] != "id" or ts[i + 2] not in (P[":"], P["="])) or ts_at(ts, brace) != P["{"]:
        raise Differs(f"a `ghost` item is not understood: {show(ts[i:i + 6])}")
    j = end(ts, brace)
    if named and ts[i + 2] == P[":"] and ts_at(ts, j) == P["="] and ts_at(ts, j + 1) == P["{"]:
        j = end(ts, j + 1)
    if ts_at(ts, j) != P[";"]:
        raise Differs(f"a `ghost` item does not end with `;`: {show(ts[i:i + 6])}")
    return j + 1, ts[i + 1][1] if named else ""


def single(ts):
    """`ts` with `> >` in place of each `>>`. Only for types."""
    return sum(([("p", ">")] * 2 if t == ("p", ">>") else [t] for t in ts), [])


def inherent(head):
    """The name `S` of `impl S`, `impl<T> S<T>` or `impl S<f64>`, with `where` or not, or None for another `impl`."""
    i = angles(head, 1) if head[1] == ("p", "<") else 1
    if ts_at(head, i) is None or head[i][0] != "id":
        return None
    j = angles(head, i + 1) if ts_at(head, i + 1) == ("p", "<") else i + 1
    return head[i] if j == len(head) or head[j] == word("where") else None


def with_arrow(ts, i):  # rule 95
    """`Fn<(A, B), Output = R>` is `Fn(A, B) -> R`, also for `FnMut` and `FnOnce`. A bound `Unconditional` after it is the one of rule 26."""
    if starts(ts, i, "for<"):  # rule 175
        at = angles(ts, i + 1)
        own, made = ts[i + 2 : at - 1 : 2], with_arrow(ts, at) if ts_at(ts, at) != word("for") else None
        if not made or not all(t[1][:1] == "'" for t in own) or any(t != P[","] for t in ts[i + 3 : at - 1 : 2]):
            return None
        out, to = made
        given = out[: end(out, 1)]
        after = [given[m + 1] for m, t in enumerate(given) if t == P["&"]]
        if after != own or len({*own}) != len(own) or [t for t in out if t[1:2] and str(t[1])[:1] == "'"] != own:
            return None
        return [t for t in out if t not in own], to
    if ts_at(ts, i) not in map(word, ("Fn", "FnMut", "FnOnce")) or not starts(ts, i + 1, "<("):
        return None
    j, k = angles(ts, i + 1), end(ts, i + 2)
    if not starts(ts, k, ", Output ="):
        return None
    given = ts[i + 3 : k - 2] if ts[k - 2] == P[","] else ts[i + 3 : k - 1]
    k_ = j + 2 if starts(ts, j, "+ Unconditional") else j
    return [ts[i], P["("], *given, P[")"], P["->"], *ts[k + 3 : j - 1]], k_


def without_level(head):  # rule 92
    """The head of a trait or of an `impl T for S` without the level `l` of the logic: `T<level l> .. where l >= 1, logic l`."""
    i = 1 + (head[0] == word("trait"))
    if ts_at(head, i) != ("p", "<") or word("level") not in head:
        return head
    j = angles(head, i)
    parts = type_split(single(head[i:j])[1:-1], P[","])
    level = [x[1] for x in parts if len(x) == 2 and x[0] == word("level") and x[1][0] == "id"]
    at = head.index(word("where")) if word("where") in head else len(head)
    facts = [x for x in type_split(head[at + 1 :], P[","]) if x]
    if len(level) != 1 or head.count(word("level")) != 1 or [] in parts[:-1]:
        raise Differs(f"the level of a trait or an `impl` is not understood: {show(head)}")
    (one_,) = level
    facts = [x for x in facts if x not in ([one_, ("p", ">="), ("i", 1)], [word("logic"), one_])]
    kept = [x for x in parts if x != [word("level"), one_]]
    out = [*head[:i], *([("p", "<"), *sum(([*x, P[","]] for x in kept), [])[:-1], ("p", ">")] if kept else []), *single(head[j:at])]
    if facts:
        out += [word("where"), *sum(([*x, P[","]] for x in facts), [])]
    while one_ in out:
        n = out.index(one_)
        if out[n - 1] != ("p", "<") or ts_at(out, n + 1) not in (P[","], ("p", ">")):
            raise Differs(f"the level of a trait or an `impl` is not understood: {show(head)}")
        out = [*out[: n - 1], *out[n + 2 :]] if out[n + 1] == ("p", ">") else [*out[:n], *out[n + 2 :]]
    return out


def name_of_closure(head):
    """Whether a head is not an `impl` of `FnMut` itself, whose text is fixed."""
    return head[0] == word("impl") and not any(starts(head, i, f"{f}<") and ts_at(head, i - 1) == ("p", ">") and ts_at(head, 1) == ("p", "<") and angles(head, 1) == i for i in range(len(head)) for f in ("Fn", "FnMut", "FnOnce"))


def of_trait(head):
    """The name of `impl T for S`: `<S as T>`, where `Real` is `f64`. The name does not have the bounds after `where`."""
    head = head[: head.index(word("where"))] if word("where") in head else head
    start = angles(head, 1) if head[1] == ("p", "<") else 1
    ts = [word("f64") if t == word("Real") else t for t in head[start:]]
    places, i = [], 0
    while i < len(ts):  # `for<'a>` can be inside `<` and `>`.
        places += [i] if ts[i] == word("for") else []
        i = angles(ts, i) if ts[i] == ("p", "<") else i + 1
    if len(places) != 1:
        raise Differs(f"an `impl` has a form that no rule covers: {show(head)}")
    k = places[0]
    return f"<{spell(ts[k + 1:])} as {spell(ts[:k])}>"


ANGLES = {("p", "<"): 1, ("p", ">"): -1, ("p", ">>"): -2}


def angles(ts, i):
    """The place after the `>` that closes the `<` at `i`. Only for types."""
    depth = 0
    while i < len(ts):
        depth += ANGLES.get(ts[i], 0)
        i = end(ts, i) if ts[i] in CLOSE else i + 1
        if depth <= 0:
            break
    if depth:
        raise Differs("a `<` has no end")
    return i


def type_split(ts, sep):
    """`ts` in parts at each `sep` outside all brackets, also `<` and `>`. Only for types."""
    parts, start, i = [], 0, 0
    while i < len(ts):
        if ts[i] == sep:
            parts.append(ts[start:i])
            start = i + 1
        i = angles(ts, i) if ts[i] == ("p", "<") else end(ts, i) if ts[i] in CLOSE else i + 1
    return parts + [ts[start:]]


def traits_in(unit, file):  # rule 75
    """The traits of a Rust file that a unit compares: this unit, or another one."""
    own = {n for _, n in unit.traits}
    return own | {n for u in ALL for (_, n), (f, *_) in u.traits.items() if unit.rust.get(file) == u.rust[f]}


def provided(unit, file, kind, name):  # rule 75
    """For a function of a Rust trait that has a body: its signature `T::f`, and the function `<S as T>::f` of an `impl` without it."""
    made = re.fullmatch(r"(?:<(?:\w+(?:<'?\w+>)?|\(\)) as )?(\w+)(?:<([\w, ]+)>)?>?::(\w+)", name)
    if not made or (kind, name[0] == "<") not in (("signature", False), ("fn", True)) or made[1] not in traits_in(unit, file):
        return []
    every = items(unit.text[file], False, True)
    traits = [x for x in every if (x.kind, x.name) == ("trait", made[1])]
    if not traits or name[0] == "<" and (made[2] or "") != ", ".join(x[x[0] == word("const")][1] for x in type_names(traits[0].ts[1:])):
        return []  # The `impl` must give the names of the parameters of the trait.
    out = []
    for x in every:
        if (x.kind, x.name) == ("fn", f"{made[1]}::{made[3]}"):
            head = next(i for i in range(len(x.ts)) if x.ts[i] == P["{"] and end(x.ts, i) == len(x.ts))
            ts = x.ts if kind == "fn" else [*x.ts[:head], P[";"]]
            out.append(Item(kind, name, ts, x.span if kind == "fn" else (x.span[0], x.span[0] + head)))
            out[-1].odd, out[-1].total = x.odd, False
    return out


def for_tests(unit, item):  # rule 96
    """Whether only a test or the feature `trace` has a Rust function, and no function of the unit names it."""
    if item.odd != [show(toks('cfg(any(test, feature = "trace"))'))] or item.kind != "fn":
        return False
    name = word(item.name.split("::")[-1])
    return sum(x.ts.count(name) for f in unit.rust for x in items(unit.text[f], False, True) if x.kind == "fn") == 1


def one(unit, file, kind, name):
    """The only item `name` of a file."""
    rattle = file in unit.rattle or file in unit.others
    if file not in unit.text:
        raise Differs(f"`{name}` is in `{file}`, and the unit does not have that file")
    found = [x for x in items(unit.text[file], rattle, unit.generic) if (x.kind, x.name) == (kind, name)]
    if not found and unit.generic and not rattle:
        found = provided(unit, file, kind, name)
    if len(found) != 1:
        raise Differs(f"{len(found)} items `{kind} {name}`, and there must be one")
    if found[0].odd and (rattle or not unit.generic or not for_tests(unit, found[0])):
        raise Differs(f"`{name}` has an attribute that no rule covers: {'; '.join(found[0].odd)}")
    return found[0]


# Constants


def home(unit, file, name):
    """The file that has the constant `name` of `file`: this one, or the one of its import."""
    if (file, name) in unit.taken:  # rule 4
        return unit.taken[file, name]
    path = unit.imports.get(file, {}).get(name)
    if not path and unit.generic and file in unit.rattle:  # `use crate::m::N;` of Rattle
        full = found_in(unit, file).get(name)
        return next((f for f, p in unit.rattle.items() if full == f"{module(p)}::{name}"), file)
    return path.split("::")[-1] if path else file


def literals(name, kind, ts):  # rule 3
    """A tuple or an array of literals as one token, with its type."""
    allowed = [*toks("()[],::"), word("f64"), word("from_bits")]
    odd = [t for t in ts if t[0] != "i" and t not in allowed]
    if odd or ts[0] not in CLOSE or end(ts, 0) != len(ts):
        raise Differs(f"the constant {name} is not a list of literals: {show(odd or ts)}")
    ts = [t for i, t in enumerate(ts) if t != P[","] or ts[i + 1] not in CLOSE.values()]
    return ("c", f"{show(kind)} = {show(ts)}")


WHOLE = {k: (1 << n) - 1 for k, n in (("u64", 64), ("u32", 32), ("i64", 63), ("i32", 31), ("usize", 32))}


class Value:
    """The value of a constant expression, with Rust's precedence for `+ - * /` and unary `-`."""

    def __init__(self, unit, file, seen=()):
        self.unit, self.file, self.seen, self.type = unit, file, seen, None

    def constant(self, name):
        if name in self.seen:
            raise Differs(f"the constant {name} uses itself")
        file = home(self.unit, self.file, name)
        ts = one(self.unit, file, "const", name).ts
        eq = find(ts, (P["="],), 0)
        if ts[2] == P[":"] and ts[3] in CLOSE:
            return literals(name, ts[3:eq], ts[eq + 1 : -1])
        type_ = show(ts[3:eq])
        kind = "f" if type_ in ("f64", "Real") else "i" if type_ in WHOLE else None
        if ts[2] != P[":"] or not kind:
            raise Differs(f"the type of the constant {name} is not known: {show(ts[:eq])}")
        inner = type(self)(self.unit, file, (*self.seen, name))
        inner.ts, inner.i, inner.type = ts[eq + 1 : -1], 0, type_
        v = inner.sum()
        if inner.i != len(inner.ts) or v[0] != kind:
            raise Differs(f"the constant {name} is not understood: {show(ts)}")
        if kind == "i" and v[1] > WHOLE[type_]:
            raise Differs(f"the constant {name} is not a {type_}")
        return v if kind == "f" else ("k", v[1], type_)

    def pair(self, name):
        """The two values of a constant `(f64, f64)`, or None for a constant of another type."""
        file = home(self.unit, self.file, name)
        ts = one(self.unit, file, "const", name).ts
        eq = find(ts, (P["="],), 0)
        if show(ts[3:eq]) not in ("( f64 , f64 )", "( Real , Real )"):
            return None
        if ts[eq + 1] != P["("] or end(ts, eq + 1) != len(ts) - 1:
            raise Differs(f"the constant {name} is not a pair: {show(ts)}")
        parts = split(ts[eq + 2 : -2], P[","])
        if parts[-1] == []:
            parts.pop()
        found = []
        for part in parts:
            inner = type(self)(self.unit, file, (*self.seen, name))
            inner.ts, inner.i, inner.type = part, 0, "f64"
            v = inner.sum()
            if inner.i != len(part) or v[0] != "f":
                raise Differs(f"the constant {name} is not understood: {show(ts)}")
            found.append(v)
        if len(found) != 2:
            raise Differs(f"the constant {name} does not have two values")
        return found

    def take(self, text):
        if not starts(self.ts, self.i, text):
            return False
        self.i += len(toks(text))
        return True

    def need(self, text):
        if not self.take(text):
            raise Differs(f"a constant is not understood at `{show(self.ts[self.i:self.i + 6])}`")

    def apply(self, op, a, b):
        if a[0] != b[0] or op == "/" and (a[0] == "i" or real(b[1]) == 0):
            raise Differs(f"a constant has `{op}` of values that do not agree")
        x, y = (a[1], b[1]) if a[0] == "i" else (real(a[1]), real(b[1]))
        v = {"+": lambda: x + y, "-": lambda: x - y, "*": lambda: x * y, "/": lambda: x / y}[op]()
        if a[0] == "i":
            if not 0 <= v < 1 << 64:
                raise Differs("a constant is not a u64")
            return ("i", v)
        return ("f", bits(v))

    def chain(self, ops, part):
        v = part()
        while self.i < len(self.ts) and self.ts[self.i] in [("p", o) for o in ops]:
            op = self.ts[self.i][1]
            self.i += 1
            v = self.apply(op, v, part())
        return v

    def sum(self):
        return self.chain("+-", lambda: self.chain("*/", self.atom))

    def atom(self):
        if self.take("-"):
            v = self.atom()
            if v[0] != "f":
                raise Differs("a constant is a negative integer")
            return ("f", v[1] ^ 1 << 63)
        for call in ("f64::from_bits(", "MaybeNan::new(", "("):
            if self.take(call):
                v = self.sum()
                self.need(")")
                if call.startswith("f64"):
                    if v[0] != "i":
                        raise Differs("`from_bits` has an argument that is not an integer")
                    return ("f", v[1])
                return v
        if self.take("f64::INFINITY"):
            return ("f", INFINITY)
        if self.take("f64::EPSILON"):
            return ("f", bits(2.0**-52))
        if self.i == len(self.ts):
            raise Differs("a constant has no end")
        t = self.ts[self.i]
        self.i += 1
        if t[0] == "id":
            v = self.constant(t[1])
            if v[0] == "k":
                if v[2] != self.type:
                    raise Differs(f"a constant of the type {self.type} uses {t[1]} of the type {v[2]}")
                return ("i", v[1])
            if v[0] == "f" and self.take(".to_bits()"):
                if self.type != "u64":
                    raise Differs("`to_bits` gives a constant that is not a u64")
                return ("i", v[1])
            return v
        if t[0] == "k" and t[2] == self.type:
            return ("i", t[1])
        if t[0] in "if":
            return t
        raise Differs(f"a constant is not understood at `{show([t])}`")


INFINITY = 0x7FF0 << 48
LIMITS = {"INFINITY": INFINITY, "NEG_INFINITY": INFINITY | 1 << 63, "MIN_POSITIVE": 1 << 52, "MAX": INFINITY - 1, "MIN": INFINITY - 1 | 1 << 63, "EPSILON": 0x3CB << 52}
KEYWORDS = {word(k) for k in ("return", "if", "else", "in", "match", "let", "while")}
NAN = ("n", "f64::NAN")  # Its bits are not a part of any promise, so it is not a value like the others.


def power(ts, i):  # rule 23
    """The bits of `2^n` and the place after `pow2(n)`, where `n` is an integer or `-` and an integer."""
    if ts_at(ts, i) != word("pow2") or ts_at(ts, i + 1) != P["("]:
        return None
    j = end(ts, i + 1)
    n = ts[i + 2 : j - 1]
    minus = n[:1] == [P["-"]]
    if len(n) != 1 + minus or n[-1][0] != "i":
        return None
    e = 1023 + (-n[-1][1] if minus else n[-1][1])
    if not 1 <= e <= 2046:
        raise Differs(f"`{show(ts[i:j])}` is not a normal power of two")
    return e << 52, j


SHIFTED = toks("(<<) as f64")


def shifted(ts, i):  # rule 207
    """The bits of `2^n` and the place after `(1u64 << n) as f64`, where `n` is an integer of at most 63."""
    t = ts[i : i + 7]
    if len(t) != 7 or [t[0], t[2], *t[4:]] != SHIFTED or t[1] != ("k", 1, "u64") or t[3][0] != "i" or t[3][1] > 63:
        return None
    return 1023 + t[3][1] << 52, i + 7


PI = ("f", 0x400921FB54442D18)  # The `f64` that is nearest to pi.
PIS = {"PI": PI, "FRAC_PI_2": ("f", 0x3FF921FB54442D18), "TAU": ("f", 0x401921FB54442D18)}


def of_consts(unit, file, name):  # rule 68
    """The value of a `name` that a Rust file takes with `use core::f64::consts::name;`, or None."""
    return PIS.get(name) if unit.generic and unit.imports.get(file, {}).get(name) == "core::f64::consts" else None


def table_size(kind):
    """`n` for the type `: [f64; n]`, and None for another type."""
    fine = len(kind) == 6 and kind[4][0] == "i" and kind[2] in (word("f64"), word("Real"))
    return kind[4][1] if fine and [*kind[:2], kind[3], kind[5]] == toks(": [;]") else None


class GenericValue(Value):
    """[`Value`] with the forms of the rules 22 to 24, for the generic units."""

    def constant(self, name):
        if name in self.seen:
            raise Differs(f"the constant {name} uses itself")
        if of_consts(self.unit, self.file, name):
            return of_consts(self.unit, self.file, name)
        file = home(self.unit, self.file, name)
        ts = one(self.unit, file, "const", name).ts
        eq = find(ts, (P["="],), 0)
        kind, value = ts[2:eq], ts[eq + 1 : -1]
        if file in self.unit.rattle and kind == toks(": Real") and value == toks("MaybeNan::new(f64::NAN)"):  # rule 22
            return NAN
        if kind == toks(": u64") and [t[0] for t in value[2:5]] == ["i", "p", "i"]:  # rule 23
            a, op, b = value[2:5]
            if value == [*toks("(("), a, op, b, *toks(") as u64) << 52")] and op in (P["-"], ("p", "+")):
                e = a[1] - b[1] if op == P["-"] else a[1] + b[1]
                if not 1 <= e <= 2046:
                    raise Differs(f"the constant {name} is not the bits of a normal power of two")
                return ("k", e << 52, "u64")
        if kind == toks(": i128"):  # rule 38
            n = value[3:4]
            if value != [*toks("(1 <<"), *n, *toks(") - 1")] or n[0][0] != "i" or n[0][1] > 126:
                raise Differs(f"the constant {name} is not understood: {show(ts)}")
            return ("k", (1 << n[0][1]) - 1, "i128")
        if table_size(kind) is not None:  # rule 89
            found = self.entries(name, file, kind, value)
            return ("c", f"[f64; {len(found)}] = [{', '.join(repr(real(b)) for _, b in found)}]")
        if len(kind) == 2 and kind[1][1] in STRUCTS:  # rule 24
            return self.struct(name, file, kind[1], value)
        return super().constant(name)

    def entries(self, name, file, kind, value):  # rule 89
        """The values of the constant `name: [f64; n]`."""
        parts = split(value[1:-1], P[","]) if value[:1] == [P["["]] and end(value, 0) == len(value) else []
        parts = parts[:-1] if parts[-1:] == [[]] else parts
        found = []
        for part in parts:
            inner = type(self)(self.unit, file, (*self.seen, name))
            inner.ts, inner.i, inner.type = part, 0, "f64"
            found.append(inner.sum())
            if inner.i != len(part) or found[-1][0] != "f":
                raise Differs(f"the constant {name} is not understood: {show(part)}")
        if len(found) != table_size(kind):
            raise Differs(f"the constant {name} does not have {table_size(kind)} values: {show(value)}")
        return found

    def struct(self, name, file, kind, value):
        """`S::new(a, b)` as one token, with the name that `S` has in Rust."""
        full = scope(self.unit.text[file], {**self.unit.rust, **self.unit.rattle}[file], file in self.unit.rattle, True)[0].get(kind[1])
        pairs = [(x, y) for x, y in LINKED if full == (y if file in self.unit.rattle else x)]
        if len(pairs) != 1 or tuple(f"{n}::new" for n in pairs[0]) not in LINKED:
            raise Differs(f"the constant {name} has the type `{kind[1]}`, and no unit compares it and its `new`")
        if value[:4] != [kind, *toks("::new(")] or end(value, 3) != len(value):
            raise Differs(f"the constant {name} is not a call of `{kind[1]}::new`: {show(value)}")
        found = []
        for part in split(value[4:-1], P[","]):
            inner = type(self)(self.unit, file, (*self.seen, name))
            inner.ts, inner.i, inner.type = part, 0, "f64"
            v = inner.sum()
            if inner.i != len(part) or v[0] != "f":
                raise Differs(f"the constant {name} is not understood: {show(value)}")
            found.append(repr(real(v[1])))
        return ("c", f"{pairs[0][0]}::new({', '.join(found)})")

    def atom(self):
        t, i = self.ts[self.i : self.i + 4], self.i
        if len(t) == 4 and t[0][0] == "id" and t[2][0] == "i" and [t[1], t[3]] == [P["["], P["]"]]:  # rule 89
            if t[0][1] in self.seen:
                raise Differs(f"the constant {t[0][1]} uses itself")
            file = home(self.unit, self.file, t[0][1])
            ts = one(self.unit, file, "const", t[0][1]).ts
            eq = find(ts, (P["="],), 0)
            if table_size(ts[2:eq]) is None or t[2][1] >= table_size(ts[2:eq]):
                raise Differs(f"a constant is not understood at `{show(t)}`")
            self.i = i + 4
            return self.entries(t[0][1], file, ts[2:eq], ts[eq + 1 : -1])[t[2][1]]
        for n in PIS:  # rule 68
            if "core" not in found_in(self.unit, self.file) and self.take(f"core::f64::consts::{n}"):
                return PIS[n]
        for n in ("NEG_INFINITY", "MAX", "MIN", "MIN_POSITIVE"):  # rule 22
            if self.take(f"f64::{n}"):
                return ("f", LIMITS[n])
        found = shifted(self.ts, self.i) or (power(self.ts, self.i) if (self.file, "pow2") in self.unit.fixed else None)
        if found:
            self.i = found[1]
            return ("f", found[0])
        v = of_module(self.unit, self.file, self.ts, self.i, self.seen)
        if v:
            self.i = i + 5
            return v
        return super().atom()


def of_module(unit, file, ts, i, seen=()):  # rule 169
    """The value of the constant `N` at `crate::m::N`, where the unit has the file of `m` and the value is an `f64`."""
    if not starts(ts, i, "crate::") or ts_at(ts, i + 3) != P["::"] or [t[0] for t in ts[i + 2 : i + 5 : 2]] != ["id", "id"]:
        return None
    at = [f for f in unit.rust if f == file or module(unit.rust[f]) == f"crate::{ts[i + 2][1]}"]
    v = GenericValue(unit, at[at[0] == file], seen).constant(ts[i + 4][1]) if len(at) == 2 else None
    return v if v and v[0] == "f" else None


def one_letter(unit, file, name):
    """Whether `name` has one letter and is a constant of the file."""
    if not re.fullmatch(r"[A-Z]", name):
        return False
    return any((x.kind, x.name) == ("const", name) for x in items(unit.text[file], file in unit.rattle, unit.generic))


def only_a_struct(unit, file, name):  # rule 236
    """Whether the file has a `struct` with the name `name`, and no constant with it."""
    kinds = {x.kind for x in items(unit.text[file], file in unit.rattle, unit.generic) if x.name == name}
    return "struct" in kinds and "const" not in kinds


def number(unit, file, name):
    """Whether the constant `name` is one number: then its value is compared, and not its name."""
    try:
        return GenericValue(unit, file).constant(name)[0] in "fk"
    except Differs:
        return False


def values(unit, file, ts, used):
    """Rules 2 and 3: each constant as its value, and each negative number as one token."""
    out = []
    value = GenericValue if unit.generic else Value
    for i, t in enumerate(ts):
        path = P["::"] in (ts[i - 1] if i else None, ts[i + 1] if i + 1 < len(ts) else None)
        named = t[0] == "id" and (re.fullmatch(r"[A-Z][A-Z0-9_]+", t[1]) and not only_a_struct(unit, file, t[1]) or one_letter(unit, file, t[1]))
        if named and unit.generic and found_in(unit, file).get(t[1]) in CONSTS and not number(unit, file, t[1]):  # rule 49
            named = False
        if named and not path and of_consts(unit, file, t[1]):
            t, named = of_consts(unit, file, t[1]), False
        if named and not path and t[1] not in unit.tables:
            used.add((home(unit, file, t[1]), t[1]))
            pair = value(unit, file).pair(t[1])
            if pair:
                out += [P["("], pair[0], P[","], pair[1], P[")"]]
                continue
            t = value(unit, file).constant(t[1])
        if unit.generic and t == word("NAN") and out[-2:] == toks("f64::"):  # rule 22
            del out[-2:]
            t = NAN
        if unit.generic and t[1] in PIS and out[-6:] == toks("core::f64::consts::") and "core" not in found_in(unit, file):  # rule 68
            del out[-6:]
            t = PIS[t[1]]
        if t[0] == "id" and t[1] in LIMITS and out[-2:] == toks("f64::"):
            del out[-2:]
            t = ("f", LIMITS[t[1]])
        if t[0] == "f" and out and out[-1] == P["-"] and ts[i + 1 : i + 2] != [P["."]]:  # `-x.abs()` is `-(x.abs())`.
            before = out[-2] if len(out) > 1 else P["("]
            operand = before[0] in "ifk" or before[0] == "id" and before not in KEYWORDS
            if not operand and before not in (P[")"], P["]"]):
                out.pop()
                t = ("f", t[1] ^ 1 << 63)
        out.append(t)
    return out


# Functions


def type_parameters(name, ts):  # rule 18
    """The closure types of a Rattle function, each with its bound, and the function without their list."""
    depth, j = 0, 2
    while True:
        if j == len(ts) or ts[j] in (P["{"], ("p", ">>")):
            raise Differs(f"the type parameters of `{name}` are not understood")
        depth += {("p", "<"): 1, ("p", ">"): -1}.get(ts[j], 0)
        j += 1
        if not depth:
            break
    out = {}
    for part in split(ts[3 : j - 1], P[","]):
        k = end(part, 3) if starts(part, 1, ": Fn(") else 0
        if not k or part[0][0] != "id" or part[k : k + 1] != [P["->"]] or part[-2:] != toks("+ Drop") or part[0] in out:
            raise Differs(f"a type parameter of `{name}` is not a closure: {show(part)}")
        bound = part[2:-2]
        if ("p", "+") in bound:
            raise Differs(f"a type parameter of `{name}` has more than one bound: {show(part)}")
        out[part[0]] = bound
    return out, [*ts[:2], *ts[j:]]


PHASE = toks("<const P: bool>")
ITEMS = {word(k) for k in ("const", "static", "use", "fn", "struct", "enum", "union", "impl", "trait", "type", "mod", "extern", "macro_rules")}


def item_words(ts):
    """The words of `ts` that can start an item. `union` and `fn` are such words only before a name."""
    named = (word("union"), word("fn"))
    return [t for i, t in enumerate(ts) if t in ITEMS and (t not in named or i + 1 < len(ts) and ts[i + 1][0] == "id")]


RULED = {word(k) for k in ("at", "fma", "row", "dd")}  # The rules use these names.


class Function:
    def __init__(self, item, rattle):
        ts = item.ts
        closures, self.phase = {}, ts[2 : 2 + len(PHASE)] == PHASE
        if self.phase:  # rule 21
            ts = [*ts[:2], *ts[2 + len(PHASE) :]]
        if rattle and ts[2] == ("p", "<"):
            closures, ts = type_parameters(item.name, ts)
        if ts[:1] != [word("fn")] or ts[2] != P["("]:
            raise Differs(f"the head of `{item.name}` is not known: {show(ts[:6])}")
        j = end(ts, 2)
        self.name, self.params = item.name, []
        for part in split(ts[3 : j - 1], P[","]):
            if part in (toks("self"), toks("&self")) and not self.params:  # rule 16
                self.params.append((word("self"), part))
            elif part:
                if len(part) < 3 or part[0][0] != "id" or part[1] != P[":"]:
                    raise Differs(f"a parameter of `{item.name}` is not known: {show(part)}")
                self.params.append((part[0], part[2:]))
        k = find(ts, (P["{"],), j)
        while rattle and of_contract(ts, k):
            k = find(ts, (P["{"],), end(ts, k))
        head = ts[j:k]
        for clause in ("requires", "ensures"):
            if word(clause) in head:
                head = head[: head.index(word(clause))]
        if end(ts, k) != len(ts):
            raise Differs(f"text after the body of `{item.name}`")
        self.result, self.body = head, ts[k + 1 : -1]
        inner = [t for t in self.body if t in ITEMS]
        if inner:  # It can hide a constant or a function of the file.
            raise Differs(f"the body of `{item.name}` has an item: {show(inner[:1])}")
        for names in [[p for p, _ in self.params], *bindings(self.body)]:
            bound = [t for t in names if t in RULED and any(a == t and b in (P["("], P["::"]) for a, b in zip(self.body, self.body[1:]))]
            if bound:
                raise Differs(f"`{item.name}` gives another meaning to `{show(bound[:1])}`")
        for name, bound in closures.items():
            uses = [i for i, (_, t) in enumerate(self.params) if t == [name]]
            every = [*sum((t for _, t in self.params), []), *self.result, *self.body, *sum(closures.values(), [])]
            if len(uses) != 1 or every.count(name) != 1 or name in [p for p, _ in self.params]:
                raise Differs(f"`{name[1]}` of `{item.name}` must be the type of one parameter and no more")
            self.params[uses[0]] = (self.params[uses[0]][0], [word("impl"), *bound])


def scan(ts, rule):
    """`ts` with `rule` at each place; it gives (new tokens, place after the old ones) or None."""
    out, i = [], 0
    while i < len(ts):
        hit = rule(ts, i)
        if hit:
            out += hit[0]
            i = hit[1]
        else:
            out.append(ts[i])
            i += 1
    return out


def has_prefix(ts, i):
    """Whether `-`, `!`, `*` or `&` with one operand is before `i`: it binds more tightly than `as`."""
    if ts_at(ts, i - 1) not in (P["-"], P["&"], ("p", "!"), ("p", "*")):
        return False
    before = ts_at(ts, i - 2)
    operand = before and (before[0] in "ifk" or before[0] == "id" and before not in KEYWORDS or before in (P[")"], P["]"]))
    return not operand


def contains(ts, i):  # rule 5
    if ts[i] != P["("]:
        return None
    j = end(ts, i)
    parts = split(ts[i + 1 : j - 1], ("p", "..="))
    if len(parts) != 2 or not starts(ts, j, ".contains(&") or ts[j + 5 : j + 6] != [P[")"]]:
        return None
    (a, b), x, le = parts, ts[j + 4], ("p", "<=")
    negative = len(a) == 2 and a[0] == P["-"] and a[1][0] == "i"
    if len(a) != 1 and not negative or len(b) != 1 or x[0] != "id":
        return None
    return [P["("], *a, le, x, P["&&"], x, le, *b, P[")"]], j + 6


def then(ts, i):  # rule 6
    if ts[i] != P["("] or i and ts[i - 1] not in (P[";"], P["{"], P["}"]):
        return None
    j = end(ts, i)
    if not starts(ts, j, ".then(||"):
        return None
    k = end(ts, j + 2)
    body = ts[j + 4 : k - 1]
    if word("return") in body or ("p", "?") in body:  # They leave the closure in Rust, and the function in Rattle.
        return None
    return toks("if") + ts[i + 1 : j - 1] + toks("{ Some(") + body + toks(") } else { None }"), k


def then_some(ts, i):  # rule 7
    if ts[i] != P["("] or i and ts[i - 1] not in (P[";"], P["{"], P["}"]):
        return None
    j = end(ts, i)
    if not starts(ts, j, ".then_some(") or ts[j + 3][0] != "id" or ts[j + 4 : j + 5] != [P[")"]]:
        return None
    return toks("if") + ts[i + 1 : j - 1] + toks("{ Some(") + [ts[j + 3]] + toks(") } else { None }"), j + 5


def chains(ts, i):  # rule 8
    if ts[i] != word("if"):
        return None
    j = find(ts, (P["{"],), i)
    parts = split(ts[i + 1 : j], P["&&"])
    lets = [p[:1] == [word("let")] for p in parts]
    if len(parts) == 1 or not any(lets):
        return None
    k = end(ts, j)
    if ("p", "||") in ts[i:j] or ts[k : k + 1] == [word("else")]:
        raise Differs(f"a chain of `if let` has a form that no rule covers: {show(ts[i:j])}")
    heads = []  # Each `let` alone, and the conditions between two of them together
    for p, own in zip(parts, lets):
        if heads and not own and heads[-1][:1] != [word("let")]:
            heads[-1] += [P["&&"], *p]
        else:
            heads.append([*p])
    head = []
    for p in heads:
        head += [word("if"), *p, P["{"]]
    return head + ts[j + 1 : k - 1] + [P["}"]] * len(heads), k


def index(unit, ts, i):  # rule 20
    if not starts(ts, i, "at(&") or i and ts[i - 1] in (P["::"], P["."]) or ts_at(ts, i + 3) not in map(word, unit.tables):
        return None
    if not starts(ts, i + 4, ", FloatCast::cast(") or ts[i + 9][0] != "id" or not starts(ts, i + 10, "))"):
        return None
    return [*ts[i : i + 5], ts[i + 9], *toks("as usize)")], i + 12


def fused(ts, i):  # rule 11
    if ts[i] != word("fma") or ts[i + 1 : i + 2] != [P["("]] or i and ts[i - 1] in (P["::"], P["."]):
        return None
    j = end(ts, i + 1)
    a = split(ts[i + 2 : j - 1], P[","])
    if len(a) != 3 or len(a[0]) != 1:
        return None
    return a[0] + toks(".mul_add(") + a[1] + [P[","]] + a[2] + [P[")"]], j


def from_int(ts, i):  # rule 12
    if not starts(ts, i, "f64::from(") or has_prefix(ts, i):
        return None
    j = end(ts, i + 3)
    same = ts[j - 3 : j - 1] == toks("as u32") or j == i + 6 and is_i32(ts[:i], ts[i + 4])
    return ([*ts[i + 3 : j], *toks("as f64")], j) if same else None


def is_i32(ts, name):
    """True if the last `let` with `name` in its pattern is `let (m, name): (f64, i32) = ..`."""
    for k in reversed([k for k, t in enumerate(ts) if t == word("let")]):
        head = ts[k : find(ts, (P["="],), k)]
        if name in head:
            return len(head) > 2 and head == [*toks("let ("), head[2], P[","], name, *toks("): (f64, i32)")]
    return False


def from_dd(unit, file, ts, i):  # rule 19
    if ts[i] != word("dd") or ts[i + 1 : i + 2] != [P["::"]] or ts[i + 3 : i + 4] != [P["("]]:
        return None
    if unit.imports.get(file, {}).get("self") != "super::dd" or i and ts[i - 1] in (P["::"], P["."]):
        return None
    name = ts[i + 2][1]
    if unit.imports[file].get(name, "super::dd") != "super::dd" or any(x.name == name for x in items(unit.text[file], False)):
        raise Differs(f"`{file}.rs` has a `{name}` that is not the one of `dd`")
    return [ts[i + 2]], i + 3


def branch(ts, without_fma):  # rule 14
    a = toks(f"#[cfg({FMA})]")
    b = toks(f"#[cfg(not({FMA}))]")
    if ts[: len(a)] != a:
        raise Differs("a product does not start with its branch for an FMA")
    j = end(ts, len(a))
    if ts[j : j + len(b)] != b or end(ts, j + len(b)) != len(ts):
        raise Differs("a product has a form that no rule covers")
    return ts[j + len(b) + 1 : -1] if without_fma else ts[len(a) + 1 : j - 1]


def with_call(unit, f):  # rule 15
    if branch(f.body, False) != toks(f"two_prod_fma({', '.join(p[1] for p, _ in f.params)})"):
        raise Differs("the branch of `two_prod` for an FMA has a form that no rule covers")
    inner = Function(one(unit, "eft", "fn", "two_prod_fma"), False)
    if (inner.params, inner.result) != (f.params, f.result):
        raise Differs("`two_prod_fma` does not have the parameters and the result of `two_prod`")
    return inner.body


def calls(ts, i):
    """The place after a name, or the last bracket of a call, and its method calls, without a last `.to_bits()`."""
    if ts[i][0] != "id" and ts[i] != P[")"]:
        return i
    i += 1
    while ts[i : i + 1] == [P["."]] and ts[i + 2 : i + 3] == [P["("]] and not starts(ts, i, ".to_bits("):
        i = end(ts, i + 2)
    return i


def wrappers(ts, i):  # rule 1
    if any(starts(ts, i, f"{name}::new(f64::from_bits(") for name in ("MaybeNan", "Real")):
        j = end(ts, i + 3)
        if end(ts, i + 7) == j - 1:
            return ts[i + 4 : j - 1], j
    if starts(ts, i, "f64::from_bits("):
        j = i + 4
        if ts[j][0] == "id" and ts[j + 1 : j + 2] == [P["::"]] and ts[j + 3 : j + 4] == [P["("]]:
            j = calls(ts, end(ts, j + 3) - 1)
        elif ts[j] == P["("] and [t[0] for t in ts[j + 1 : j + 6]] == ["f", "p", "f", "p", "p"]:  # a constant pair
            k = end(ts, j)
            j = k + 2 if k == j + 5 and ts[j + 2] == P[","] and ts[k : k + 1] == [P["."]] and ts[k + 1] in (("i", 0), ("i", 1)) else j
        elif ts[j][0] == "id" and ts[j + 1 : j + 2] == [P["("]]:
            j = calls(ts, end(ts, j + 1) - 1)
        else:
            j = calls(ts, j)
        if starts(ts, j, ".to_bits())"):
            value = scan(ts[i + 4 : j], wrappers)
            return None if has_prefix(ts, i) and word("as") in value else (value, j + 5)
    if starts(ts, i, "return f64::from_bits(("):
        j = end(ts, i + 5)
        if starts(ts, j, ".to_bits());"):
            return [ts[i], *scan(ts[i + 6 : j - 1], wrappers)], j + 5
    if starts(ts, i, "Real::new((") and not has_prefix(ts, i) and starts(ts, end(ts, i + 4), "as f64)"):
        j = end(ts, i + 4)
        return [*scan(ts[i + 4 : j], wrappers), *toks("as f64")], j + 3
    if starts(ts, i, "Real::new(") and ts[i + 4][0] in ("id", "i", "k") and starts(ts, i + 5, "as f64)") and not has_prefix(ts, i) and ts_at(ts, i + 8) != P["."]:
        return ts[i + 4 : i + 7], i + 8
    if starts(ts, i, "f64::from_bits((-") and starts(ts, i + 7, ").to_bits())") and ts_at(ts, i - 1) == P["("] and ts_at(ts, i + 13) == P[")"]:
        return ts[i + 5 : i + 7], i + 13
    if starts(ts, i, "Real::new(") and ts[i + 4][0] == "id" and ts[i + 5 : i + 6] == [P[")"]]:
        return [ts[i + 4]], i + 6
    if starts(ts, i, "Real::new(*") and starts(ts, i + 6, ") - Real::new(*") and ts[i + 5][0] == ts_at(ts, i + 13)[0] == "id" and ts_at(ts, i + 14) == P[")"]:  # rule 141
        return [ts[i + 5], P["-"], ts[i + 13]], i + 15
    if starts(ts, i, "MaybeNan::new(") or starts(ts, i, "Real::new("):
        j = end(ts, i + 3)
        value = ts[i + 4 : j - 1]
        if value == toks("f64::NAN") or len(value) == 1 and value[0][0] == "f":
            return value, j
    if any(starts(ts, i, f"{t}::{f}") for t in ("Real", "MaybeNan") for f in ("min", "max")):  # rule 72
        if ts_at(ts, i + 3) == P[")"] and ts_at(ts, i - 1) == P[","]:
            return [word("f64"), *ts[i + 1 : i + 3]], i + 3
    if starts(ts, i, "Real::abs") and ts_at(ts, i + 3) == P[")"] and ts_at(ts, i - 1) == P["("]:  # rule 72
        return [word("f64"), *ts[i + 1 : i + 3]], i + 3
    if any(starts(ts, i, f"Real::{f})") for f in ("next_up", "next_down")) and ts_at(ts, i - 1) == P[","]:  # rule 170
        return [word("f64"), *ts[i + 1 : i + 3]], i + 3
    if starts(ts, i, "Real::total_cmp)") and any(starts(ts, i - 3, f".{f}(") for f in ("sort_by", "sort_unstable_by")):  # rule 107
        return [word("f64"), *ts[i + 1 : i + 3]], i + 3
    if starts(ts, i, "Real::") and ts_at(ts, i + 2)[1] in OF_BOTH and ts_at(ts, i + 3) == P["("] and ts_at(ts, i - 1) not in (P["."], P["::"]):  # rule 128
        return [word("f64"), *ts[i + 1 : i + 3]], i + 3
    if ts[i] == word("Real") and ts[i + 1 : i + 2] != [P["::"]]:
        return [word("f64")], i + 1
    return None


def bindings(ts):
    """The parts of `ts` that can bind a name: after `let` and `for`, before `=>`, and between `|` and `|`."""
    return (ts[i:j] for i, j in binding_spans(ts))


def binding_spans(ts):
    bar = ("p", "|")
    for i, t in enumerate(ts):
        if t == word("let"):
            yield i, find(ts, (P["="], P[";"]), i)  # `let x;` has no value.
        elif t == word("for"):
            yield i, find(ts, (word("in"),), i)
        elif t == bar and bar in ts[i + 1 :] and ts_at(ts, i - 1) in (P["("], P[","], P["="]):
            yield i, ts.index(bar, i + 1)
        elif t == ("p", "=>"):
            j = i
            depth = 0
            while j and (depth or ts[j - 1] not in (P["{"], P[","])):
                j -= 1
                depth += (ts[j] in CLOSE.values()) - (ts[j] in CLOSE)
            yield j, i


def same_value(unit, f):  # rule 1, `let z = Real::new(x);`, in the first lines
    ts = f.body
    while ts[:1] == [word("let")] and starts(ts, 2, "= Real::new(") and starts(ts, 8, ");"):
        z, x, rest = ts[1], ts[7], ts[10:]
        if z[0] != "id" or x not in [p for p, _ in f.params]:
            raise Differs(f"`{show(ts[:10])}` is not understood")
        for names in bindings(rest):  # A second binding of either name can change its value.
            if {z, x} & set(names):
                raise Differs(f"`{f.name}` binds `{z[1]}` or `{x[1]}` again")
        near = [t for i, t in enumerate(rest) if ts_at(rest, i - 1) == P["."] or ts_at(rest, i + 1) in (P[":"], P["::"])]
        if z in near or z[1] in {n[1] for n in unit_fields(unit)}:
            raise Differs(f"`{z[1]}` of `{f.name}` is also the name of a field or a path")
        ts = [x if t == z else t for t in rest]
    return ts


def has_words(unit, name):
    """Whether the entries of the Rust table are lists of `u64`, not pairs of `f64`."""
    return word("u64") in one(unit, unit.table_files[0], "const", name).ts[:7]


def rows(unit, ts):  # rule 9
    out, waiting = [], []
    for line in split(ts, P[";"]):
        k = end(line, 1) if line[:2] == [word("let"), P["["]] else 0
        if k and starts(line, k, "=") and line[k + 1 : k + 2] and line[k + 1] in map(word, unit.tables):
            names = split(line[2 : k - 1], P[","])
            if len(names) not in (2, 3, 4) or any(len(n) != 1 for n in names) or end(line, k + 2) != len(line):
                raise Differs(f"a table entry is not understood: {show(line)}")
            waiting.append(line[2 : k - 1])
            entry = [*toks("at(&"), line[k + 1], P[","], *line[k + 3 : -1], P[")"]]
            if not has_words(unit, line[k + 1][1]):
                line = [*toks("let ("), *line[2 : k - 1], *toks(") ="), *entry]
            else:
                line = [*line[: k + 1], *entry, *toks(".map(f64::from_bits)")]
        elif waiting:
            names = waiting.pop(0)
            want = [*toks("let ("), *names, *toks(") = row("), *names, P[")"]]
            if line != want:
                raise Differs(f"`{show(want)}` is missing before `{show(line)}`")
            continue
        out.append(line)
    if waiting:
        raise Differs("a table entry has no `row`")
    joined = out[0]
    for line in out[1:]:
        joined = [*joined, P[";"], *line]
    return joined


def single_(unit, ts, i):  # rule 10
    if ts[i] not in map(word, unit.tables) or ts[i + 1 : i + 2] != [P["["]]:
        return None
    if one(unit, unit.table_files[1], "const", ts[i][1]).ts[2:6] != toks(": &[u64"):
        return None
    j = end(ts, i + 1)
    return [*toks("at(&"), ts[i], P[","], *ts[i + 2 : j - 1], P[")"]], j


def ts_at(ts, i):
    return ts[i] if 0 <= i < len(ts) else None


def unit_fields(unit):
    """The names of all fields: `T { a }` names the field `a` and the variable `a`."""
    return {x[0] for (file, name) in unit.structs for x in fields(unit, file, name)}


def rust_function(unit, file, name, params, phase, used):
    f = Function(one(unit, file, "fn", name), False)
    if f.phase != phase:
        raise Differs("only one of the two texts has `<const P: bool>`")
    body = f.body
    if name == "two_prod_err" or name == "two_prod" and unit.without_fma:
        body = branch(body, unit.without_fma)
    elif name == "two_prod":
        body = with_call(unit, f)
    if P["#"] in body:
        raise Differs("a statement has an attribute, which no rule covers")
    body = values(unit, file, body, used)
    for rule in (contains, then, then_some, chains, fused, from_int, functools.partial(from_dd, unit, file)):
        body = scan(body, rule)
    if len(f.params) != len(params):
        raise Differs("the number of parameters is not the same")
    names = {}
    for (mine, _), theirs in zip(f.params, params):  # rule 13
        if mine != theirs:
            other = [t for i, t in enumerate(body) if ts_at(body, i - 1) == P["."] or ts_at(body, i + 1) in (P[":"], P["::"])]
            if theirs in body or theirs in [p for p, _ in f.params] or mine in other or mine in unit_fields(unit):
                raise Differs(f"the parameter `{mine[1]}` cannot become `{theirs[1]}`")
            names[mine] = theirs
    types = [values(unit, file, t, used) for _, t in f.params]
    return types, values(unit, file, f.result, used), [names.get(t, t) for t in body]


def rattle_function(unit, file, name, used):
    f = Function(one(unit, file, "fn", name), True)
    body = scan(rows(unit, same_value(unit, f)), functools.partial(single_, unit))
    body = scan(scan(values(unit, file, body, used), wrappers), functools.partial(index, unit))
    types = [scan(values(unit, file, t, used), wrappers) for _, t in f.params]
    return f.phase, [p for p, _ in f.params], types, scan(values(unit, file, f.result, used), wrappers), body


def equal(what, rust, rattle):
    for i in range(max(len(rust), len(rattle))):
        if rust[i : i + 1] != rattle[i : i + 1]:
            at = max(i - 6, 0)
            raise Differs(
                f"{what}\n    Rust:   {show(rust[at:i + 8])}\n    Rattle: {show(rattle[at:i + 8])}"
            )


# Tables


def table(unit, file, name, rattle):
    """The entries: one, two, three or four bit patterns, or, in Rust, two, three or four `f64`."""
    ts = one(unit, file, "const", name).ts
    eq = find(ts, (P["="],), 0)
    amp = "&" if rattle else ""
    size = ts[eq - 2]
    forms = {f"[u64; {n}]": (n, "[" + ", ".join(["{}"] * n) + "]") for n in (2, 3, 4)}
    forms["u64"] = (1, "{}")
    if not rattle:
        for n in (2, 3, 4):
            forms[f"({', '.join(['f64'] * n)})"] = (n, "(" + ", ".join(["f64::from_bits({})"] * n) + ")")
    fits = [form for kind, form in forms.items() if ts[2:eq] == toks(f": {amp}[{kind}; {size[1]}]")]
    if size[0] != "i" or not fits:
        raise Differs(f"the type of {name} is not known: {show(ts[:eq])}")
    (count, text), amp = fits[0], toks(amp)
    head, ts = ts[eq + 1 : eq + 1 + len(amp)], ts[eq + 1 + len(amp) : -1]
    if head != amp or ts[:1] != [P["["]] or end(ts, 0) != len(ts):
        raise Differs(f"{name} is not a list")
    lines = split(ts[1:-1], P[","])
    if lines[-1] == []:
        lines.pop()
    out = []
    for line in lines:
        numbers = [t[1] for t in line if t[0] == "i"]
        if len(numbers) != count or line != toks(text.format(*numbers)):
            raise Differs(f"{name}, entry {len(out)}: not {count} bit patterns: {show(line)}")
        out.append(tuple(numbers))
    if len(out) != size[1]:
        raise Differs(f"{name} has {len(out)} entries and its type says {size[1]}")
    return out


# The meaning of the names


# The crates of SCX that a unit can have files of. In a full name, `crate` is `scx-num`, and the others have their own name. Each
# one depends only on those before it.
SCX_CRATES = ("scx-base", "scx-num", "scx-algo", "scx-nurbs", "scx-nurbs-surface", "scx-curve", "scx-surface", "scx-mass")
OTHER_CRATES = tuple(c.replace("-", "_") for c in SCX_CRATES if c != "scx-num")


def module(path):
    """The name of the module that a file is, in Rust or in Rattle."""
    of, crate, rest = re.fullmatch(r"(?:crates/scx-([\w-]+)|proofs/(\w+))/src/(.*)\.r[st]", path).groups()
    parts = [x for x in rest.split("/") if x not in ("lib", "mod")]
    if of and f"scx-{of}" not in SCX_CRATES:
        raise Differs(f"`{path}` is not a file of {', '.join(SCX_CRATES)}")
    return "::".join([crate or ("crate" if of == "num" else f"scx_{of.replace('-', '_')}"), *parts])


def linked(units):
    """The pairs of items that the units compare: the full name in Rust, and the one in Rattle."""
    out = set()
    homes = {n: (module(u.rust[f]), module(u.rattle[r])) for u in units if u.generic for (r, n), f in (*u.structs.items(), *u.enums.items())}
    for u in units:
        pairs = [(f, r, n) for (r, n), f in (*u.functions.items(), *u.structs.items(), *u.enums.items(), *u.consts.items(), *u.types.items())]
        for (r, n), (f, _) in u.impls.items():  # `S::N` is also a name of `<S as T>::N`, which the check of the `impl` compares.
            made = re.fullmatch(r"<(\w+)(?:<.*>)? as (\w+)(?:<.*>)?>", n)
            home_ = homes.get(made[1]) if made else None
            for m in [x for v in u.traits.items() if made and v[0][1] == made[2] for x in v[1][1] if home_ and x.isupper()]:
                out.add((f"{home_[0]}::{made[1]}::{m}", f"{home_[1]}::{made[1]}::{m}"))
        for (r, n), (f, covered, _) in u.traits.items():
            pairs += [(f, r, x) for x in (n, *(f"{n}::{m}" for m in covered))]
        for _, n in u.functions:  # `S::f` is also a name of `<S as T>::f`.
            made = re.fullmatch(r"<(\w+)(?:<.*>)? as .*>::(\w+)", n)
            if made and made[1] in homes:
                a, b = homes[made[1]]
                out.add((f"{a}::{made[1]}::{made[2]}", f"{b}::{made[1]}::{made[2]}"))
        pairs += [(f, r, n) for f, n in u.fixed for r in u.rattle if f in u.rust and (r, n) in u.fixed]
        out |= {(f"{module(u.rust[f])}::{n}", f"{module(u.rattle[r])}::{n}") for f, r, n in pairs}
        for (r, n), f in u.defaulted.items():  # rule 58
            out.add((f"{module(u.rust[f])}::{n}::default", f"{module(u.rattle[r])}::{n}::default"))
        for (r, n), (f, covered) in u.defaults.items():  # rule 41
            out |= {(f"{module(u.plain[f])}::{x}", f"{module(u.rattle[r])}::{x}") for x in (n, *(f"{n}::{m}" for m in covered))}
    return frozenset(out)


def linked_enums(units):
    return {(f"{module(u.rust[f])}::{n}", f"{module(u.rattle[r])}::{n}") for u in units for (r, n), f in u.enums.items()}


def linked_consts(units):  # rule 49
    """The full names of the constants of a file that `consts` has, in the two languages."""
    pairs = [(u, r, n, f) for u in units for (r, n), f in u.consts.items() if "::" not in n]
    return {f"{module(x)}::{n}" for u, r, n, f in pairs for x in (u.rust[f], u.rattle[r])}


# The self-test adds the unit of the examples.
ALL = [*UNITS, *EXACT, *(u for u in PARTS["algo"] if not any(u is x for x in (*UNITS, *EXACT, *PARTS["exact"])))]
LINKED = linked(ALL)
CONSTS = linked_consts(ALL)
ENUMS = linked_enums(ALL)
STRUCTS = {n for u in ALL if u.generic for _, n in u.structs}


def flat(ts):
    """Each `use a::{b, c::{d, e}};` as `use a::{b};`, `use a::c::{d};` and so on, but only if a group is in a group."""
    first = next((k for k, t in enumerate(ts) if t == P["{"]), None)
    if first is None or P["{"] not in ts[first + 1 :] or end(ts, first) != len(ts) - 1:
        return [ts]
    out = []
    for x in type_split(ts[first + 1 : -2], P[","]):
        if x and x[-1] == P["}"]:
            out += flat([*ts[:first], *x, ts[-1]]) if P["{"] in x[x.index(P["{"]) + 1 :] else [[*ts[:first], *x, ts[-1]]]
        elif x:
            j = next((k for k in range(len(x) - 1, -1, -1) if x[k] == P["::"]), -1)
            out.append([*ts[:first], *x[: j + 1], P["{"], *x[j + 1 :], P["}"], ts[-1]])
    return out


def links(proofs):
    """`fmath_links` proves that `fmath_split`, the code for wasm32, has the contract of each copy of
    `two_prod_err` and `two_prod`. Its functions must have the same contracts as the copies."""
    bodies = {
        "two_prod_err": ("    a.mul_add(b, -p)\n", "fmath_split::two_prod_err(a, b, p)"),
        "two_prod": ("    let p = a * b;\n    let e = a.mul_add(b, -p);\n    (p, e)\n", "fmath_split::two_prod(a, b)"),
    }
    want = {}
    for path in sorted(proofs.glob("*/src/**/*.rt")):
        crate, text = path.relative_to(proofs).parts[0], path.read_text()
        if crate in ("fmath_split", "fmath_links"):
            continue
        for f in re.findall(r"\bfn\s+(two_prod_err|two_prod)\b", text):
            if (crate, f) == ("expansion", "two_prod"):  # It is for terms, and it calls the copy of `fmath_dd`.
                if "use fmath_dd as eft;" not in text and "use fmath_dd::{" not in text:
                    raise Differs("`two_prod` of expansion does not call the copy in fmath_dd")
                continue
            own, split = bodies[f]
            found, name = re.findall(rf"\bfn {f}(\(.*?\n){{\n(.*?)}}\n", text, re.S), crate.removeprefix("fmath_")
            if len(found) != 1 or found[0][1] != own or name in want:
                raise Differs(f"the copy of `{f}` in {crate} has a form that no rule covers")
            want[name] = f"{found[0][0].replace('specs.', f'specs.{name}.')}{{\n    {split}\n}}\n"
    text = (proofs / "fmath_links/src/lib.rt").read_text()
    got = dict(re.findall(r"^pub fn (\w+)(\(.*?^}\n)", text, re.M | re.S))
    names = (proofs / "fmath_links/specs/Lib.antt").read_text().splitlines()
    for name in sorted(want.keys() | got.keys()):
        if want.get(name) != got.get(name):
            raise Differs(f"`{name}` of fmath_links does not have the contract of the copy in fmath_{name}")
        if f"pub use Rattle.fmath_{name}.specs as {name}" not in names:
            raise Differs(f"`specs.{name}` of fmath_links is not the specs of fmath_{name}")
    return len(want)


@functools.lru_cache(maxsize=64)
def scope(text, path, rattle, generic=False):
    """The items of a file and its imports: the name, and then the full name of what it is. Modules are apart."""
    here, found, modules = module(path), {}, {}

    def add(where, name, what):
        if name in where:
            raise Differs(f"`{path}` gives the name `{name}` two times")
        where[name] = what

    every = items(text, rattle, generic)
    for x in every:
        if not isinstance(x.name, str):
            raise Differs(f"`{path}` has an item with no name: {show(x.ts[:6])}")
        if x.name == "!":
            raise Differs(f"`{path}` has a macro in place of an item: {show(x.ts[:6])}")
        if generic and x.kind in ("impl for", "ghost"):  # Rules 27 to 29 have these.
            continue
        if not generic and (x.kind == "trait" or x.kind == "impl" and word("for") in x.ts):  # Its method can hide one with `&self`.
            raise Differs(f"`{path}` has a trait, which no rule covers: {show(x.ts[:6])}")
        if x.kind == "mod":
            add(modules, x.name, f"{here}::{x.name}")
        elif x.kind not in ("use", "impl") and "::" not in x.name and (x.kind, x.name) != ("const", "_"):  # `const _` gives no name.
            add(found, x.name, f"{here}::{x.name}")
    for x, ts in ((x, ts[1:-1]) for x in every if x.kind == "use" for ts in (flat(x.ts) if generic else [x.ts])):
        if x.odd:
            raise Differs(f"`{path}` has an import with an attribute: {show(x.ts)}")
        if not ts:
            raise Differs(f"`{path}` has an empty import")
        if ts[-1] == P["}"]:
            j = find(ts, (P["{"],), 0)
            start, parts = ts[: j - 1], [n for n in split(ts[j + 1 : -1], P[","]) if n]
        else:
            j = next((k for k in range(len(ts) - 1, 0, -1) if ts[k] == P["::"]), -1)
            start, parts = ts[: max(j, 0)], [ts[j + 1 :]]
        names = [n[1] for n in start if n[0] == "id"]
        if names[:1] == ["super"]:
            names[:1] = here.split("::")[:-1]
        elif names[:1] and names[0] in modules:
            names[:1] = modules[names[0]].split("::")
        elif rattle and names[:1] == ["crate"]:
            names[0] = here.split("::")[0]
        elif here.split("::")[0] in OTHER_CRATES and names[:1] in (["crate"], ["scx_num"]):  # `crate` is `scx_num` here.
            names[0] = {"crate": here.split("::")[0], "scx_num": "crate"}[names[0]]
        for n in parts:
            if len(n) == 3 and n[1] == word("as"):
                name, what = n[2][1], [*names, *([] if n[0] == word("self") else [n[0][1]])]
            elif n == [word("self")]:
                name, what = names[-1], names
            elif len(n) == 1 and n[0][0] == "id":
                name, what = n[0][1], [*names, n[0][1]]
            else:
                raise Differs(f"`{path}` has an import that is not understood: {show(x.ts)}")
            if generic and what[0] == "std" and len(what) > 1 and word(what[1]) in OF_CORE:  # rule 52
                what[0] = "core"
            add(found, name, "::".join(what))
    return found, modules


BUILT_IN = {"Some", "None", "Option", "Self", "Fn", "core", "bool", *SUFFIX}
GENERIC_BUILT_IN = {
    *("Ok", "Err", "Result", "From", "Into", "Copy", "Clone", "Drop", "FnOnce", "FnMut", "Iterator", "IntoIterator"),
    *("Debug", "Default", "PartialEq", "Eq", "Sized", "std"),
}


# The macros of the rules 40 and 46, and the names that each one needs.
MACROS = {"vec": {"vec", "Vec"}, "debug_assert": {"debug_assert"}, "debug_assert_eq": {"debug_assert_eq"}, "matches": {"matches"}}


def in_list(ts, i):  # rules 40 and 53
    return ts_at(ts, i + 2) == P["["]


def matched(ts, i):  # rule 53
    return ts_at(ts, i + 2) == P["("]


def conditions(count, ts, i):  # rules 46 and 53
    if ts_at(ts, i + 2) != P["("] or ts_at(ts, i - 1) not in (P["{"], P["}"], P[";"]):
        return False
    j = end(ts, i + 2)
    parts = split(ts[i + 3 : j - 1], P[","])
    return len(parts) == count and [] not in parts and ts_at(ts, j) == P[";"]


FORMS = {
    **{"vec": in_list, "matches": matched, "debug_assert": functools.partial(conditions, 1)},
    "debug_assert_eq": functools.partial(conditions, 2),
}


def meaning(unit, file, ts, phase=False):
    """Each name in `ts` that is an item or an import: the name as the other text has it, and the full name."""
    rattle = file in unit.rattle
    path = (unit.rattle if rattle else unit.rust)[file]
    found, modules = scope(unit.text[file], path, rattle, unit.generic)
    hidden = (BUILT_IN | GENERIC_BUILT_IN if unit.generic else BUILT_IN) & {*found, *modules}
    if unit.generic:  # rule 54
        hidden -= {"Result"}
    if hidden:
        raise Differs(f"`{path}` gives another meaning to {', '.join(sorted(hidden))}")
    if phase and "P" in {*found, *modules}:  # rule 21
        raise Differs(f"`{path}` has an item with the name `P`")
    out, bare = {}, []
    for i, t in enumerate(ts):
        if t[0] != "id":
            continue
        if ts_at(ts, i + 1) == ("p", "!") and t not in KEYWORDS:
            allowed = FORMS.get(t[1])
            if not unit.generic or not allowed or not allowed(ts, i) or any(found.get(n, "std::vec::Vec") != "std::vec::Vec" or n in modules for n in MACROS[t[1]]):
                raise Differs(f"the macro `{t[1]}!` has no rule")
        if ts_at(ts, i - 1) in (P["."], P["::"]):
            continue
        if unit.generic and t[1][0].islower() and ts_at(ts, i + 1) == P[":"] and ts_at(ts, i - 1) in (P["{"], P[","], word("pub")):
            continue  # The name of a field.
        path_ = of_item(unit, file, ts, i) if unit.generic else None
        if path_:
            key = show(ts[path_[0] : path_[1]]).replace(" ", "")
            if rattle and t[1].startswith("fmath_") and t[1] not in OF_FMATH:
                key = f"fmath::{ts[i + 2][1]}"
            bare.append((path_[0], ts[path_[0]]))
            if out.setdefault(key, path_[2]) != path_[2]:
                raise Differs(f"`{key}` is {out[key]} and also {path_[2]}")
            continue
        names, j = [t[1]], i + 1
        while ts_at(ts, j) == P["::"] and ts_at(ts, j + 1) and ts[j + 1][0] == "id":
            names.append(ts[j + 1][1])
            j += 2
        if unit.generic and names[0] == "self" and len(names) == 2 and names[1] in found:  # rule 55
            if out.setdefault("::".join(names), found[names[1]]) != found[names[1]]:
                raise Differs(f"`{'::'.join(names)}` has two meanings")
            continue
        if names[0] in ("crate", "super", "self") and len(names) > 1:
            raise Differs(f"the path `{'::'.join(names)}` has no rule")
        start = modules.get(names[0]) if len(names) > 1 else None
        start = start or found.get(names[0])
        if not start:
            continue
        own = names[0] == "dd" and unit.imports.get(file, {}).get("self") == "super::dd"  # rule 19
        key = "::".join(names[own:])
        what = "::".join([start, *names[1:]])
        if out.setdefault(key, what) != what:
            raise Differs(f"`{key}` is {out[key]} and also {what}")
    of_core_ = {t for i, t in enumerate(ts) if t[1] in BUILT_IN | GENERIC_BUILT_IN and t[1] not in found and ts_at(ts, i - 1) not in (P["."], P["::"])}
    for _, t in bare:  # rules 55 and 77: without its path, `m::Result` is not the `Result` of `core`.
        if t in of_core_:
            raise Differs(f"`{t[1]}` is an item of a path and also the one of `core`")
    return out


def same_meaning(unit, file, name, used):
    """The names in a function mean the same in the two files."""
    rust_file = unit.functions[file, name]
    a, item = one(unit, rust_file, "fn", name).ts[2:], one(unit, file, "fn", name)
    if not item.total:
        raise Differs("the Rattle function is not `#[total]`, so its proof does not say that it ends")
    b = Function(item, True)
    a = meaning(unit, rust_file, a, b.phase)
    b = meaning(unit, file, [*sum((x for _, x in b.params), []), *b.result, *b.body], b.phase)
    agree(unit, file, rust_file, name, a, b, used)


FORWARD = {}  # rule 56: `crate::fmath::f`, and the function of a module of `fmath` that it calls.
for _u in ALL:
    for (_f, _n), _text in _u.fixed.items():
        _m = re.fullmatch(r"fn (\w+)\((.*)\) -> .* \{ (\w+)::(\w+)\((.*)\) \}", _text)
        if (_u.rust.get(_f), _n) == (f"{FMATH}/mod.rs", _m and _m[1]) and re.findall(r"(\w+): ", _m[2]) == _m[5].split(", "):
            FORWARD[f"crate::fmath::{_n}"] = f"crate::fmath::{_m[3]}::{_m[4]}"


@functools.lru_cache(maxsize=64)
def passed_on(text, path):
    """The names that a file of `PASSES_ON` takes from other files, and that no item of the file has."""
    every = items(text, False)
    out, own, mods = {}, {x.name for x in every if x.kind not in ("use", "impl")}, [x.name for x in every if x.kind == "mod"]
    for x in items(text, False):
        if x.kind == "use" and not x.odd:
            found = scope(" ".join([*(f"mod {n};" for n in mods), spell_all(x.ts)]), path, False)[0]
            out |= {n: y for n, y in found.items() if n not in own}
    return out


def spell_all(ts):
    return " ".join(str(t[1]) for t in ts)


def origin(unit, name):  # rule 56
    """The full name of the item that the Rust path `name` finds."""
    for _ in range(9):
        if name in FORWARD:
            return FORWARD[name]
        for path in PASSES_ON:
            here = f"{module(path)}::"
            if name.startswith(here) and f"={path}" in unit.text:
                first, *rest = name[len(here) :].split("::")
                full = passed_on(unit.text[f"={path}"], path).get(first)
                if full:
                    name = "::".join([full, *rest])
                    break
        else:
            return name
    raise Differs(f"the path `{name}` has no end")


GIVEN = {}  # rule 56: the name that a `use` in a head of Rattle gives to its module, and the full name of its item.
for _u in ALL:
    for _f, _text in _u.heads.items() if _u.generic else ():
        _uses = " ".join(re.findall(r"\buse crate::[^;]*;", _text))
        GIVEN |= {f"{module(_u.rattle[_f])}::{_n}": _full for _n, _full in scope(_uses, _u.rattle[_f], True, True)[0].items()}


def in_other_file(unit, x, y):  # rule 205
    """Whether `x` and `y` are `T::f` of a compared type `T`, and the unit compares an `fn f` of an `impl T` that is in a file apart from the one of `T`."""
    (a, t, f), (b, *of) = x.rsplit("::", 2), y.rsplit("::", 2)
    if of != [t, f] or not any((n, module(unit.rattle[r]), module(unit.rust[q])) == (t, b, a) for (r, n), q in (*unit.structs.items(), *unit.enums.items())):
        return False
    homes = [(r, q) for (r, n), q in unit.functions.items() if n == f"{t}::{f}"]
    texts = [(unit.text[k], path, rattle, full) for r, q in homes for k, path, rattle, full in ((r, unit.rattle[r], True, f"{b}::{t}"), (q, unit.rust[q], False, f"{a}::{t}"))]
    return len(homes) == 1 and all(scope(text, path, rattle, True)[0].get(t) == full for text, path, rattle, full in texts)


def agree(unit, file, rust_file, name, a, b, used):
    """The names `a` of the Rust text and `b` of the Rattle text, from [`meaning`], are the same items."""
    values_ = {f"{module({**unit.rust, **unit.rattle, **unit.others}[f])}::{n}" for f, n in used}
    values_ |= {f"{module({**unit.rust, **unit.rattle}[f])}::{n}" for f in unit.table_files for n in unit.tables}
    values_ |= {f"core::f64::consts::{n}" for n in PIS if of_consts(unit, rust_file, n)}  # rule 68
    here = module(unit.rattle[file])
    for n in sorted({*a, *b}):
        x, y = a.get(n), b.get(n)
        x = origin(unit, x) if x and unit.generic else x
        y = GIVEN.get(y, y)
        if x in values_ and (y in values_ or not y) or not x and y in values_:
            continue  # The comparison has their values.
        if (x, y) in LINKED or x == y and x.startswith(("core::", "std::") if unit.generic else "core::"):
            continue
        if unit.generic and x and y and x.split("::")[-1] == y.split("::")[-1]:
            if (x.rsplit("::", 1)[0], y.rsplit("::", 1)[0]) in ENUMS:
                continue  # A variant of an `enum` that a unit compares.
        if y and (file, n) in unit.fixed and y == f"{here}::{n}":
            if not x or x.startswith(module(unit.rust[rust_file]) + "::") or n in unit.imports.get(rust_file, {}):
                continue  # `row`, or a function that stands for the Rust one.
        if unit.generic and both_default(unit, file, rust_file, x, y):
            continue  # Rule 91.
        if unit.generic and x and y and other_default(unit, x, y):
            continue  # Rule 195.
        if unit.generic and x and y and min(x.count("::"), y.count("::")) > 1 and in_other_file(unit, x, y):
            continue  # Rule 205.
        if not y and any(x == f"{module(unit.rust[f])}::{n}" for f, m in unit.fixed if m == n and f in unit.rust):
            continue  # `at` and `fma`.
        if not x and y.removesuffix("::new") in ("core::num::MaybeNan", f"{here}::Real"):
            continue
        if unit.generic and not x and y in {f"{t}::{f}" for t in (f"{here}::Real", "core::num::MaybeNan") for f in ("min", "max", "abs", "total_cmp")}:
            continue  # The rules 72 and 107 have the only forms that are possible.
        if unit.generic and not x and y in {f"{here}::Real::{f}" for f in ("next_up", "next_down")} and real_is_f64(unit, file):
            if any(f == file and m.startswith("<f64 as ") and f"fn {n.split('::')[1]}(self) -> " in text for (f, m), text in unit.rattle_only.items()):
                continue  # Rule 170 has the only form that is possible.
        if unit.generic and not x and y in {f"{here}::Real::{f}" for f in OF_BOTH} and real_is_f64(unit, file):
            continue  # Rule 128 has the only form that is possible.
        if unit.generic and not x and n == "sort_floats" and sorts_floats(unit, file):
            continue  # Rule 130 has the only form that is possible.
        if unit.generic and not x and n.split("::")[0] == "Vec" and y == f"std::vec::{n}":
            continue  # The `Vec` of Rust that no import names is this one.
        if unit.generic and not x and (n, y) in (("Peekable", "core::iter::Peekable"), ("IntoIter", "std::vec::IntoIter")):
            continue  # Rust has the name only in a head of `lifted`, and rule 237 has the only form that is possible.
        if not x and (n, y) == ("FloatCast::cast", "core::num::casts::FloatCast::cast"):
            continue  # Rule 20 has the only form that is possible.
        if unit.generic and not x and (n, y) == ("FloatCast", "core::num::casts::FloatCast"):
            continue  # Rule 36 has the only form that is possible.
        if not y and name in ("two_prod", "two_prod_err"):
            continue  # Rules 14 and 15 have the only names that are possible.
        raise Differs(f"`{n}` is {x or 'nothing'} in Rust and {y or 'nothing'} in Rattle, and no unit compares the two")


OF_BOTH = {"abs", "sqrt", "floor", "ceil", "trunc", "round", "mul_add", "is_nan"}  # rule 128: of `impl MaybeNan<f64>` and of `impl f64`.


def real_is_f64(unit, file):  # rule 128
    """Whether `Real` of the Rattle file is `MaybeNan<f64>` of `core`, and no file of the unit has an `impl` that gives this type a function."""
    of = [x.ts for x in items(unit.text[file], True, True) if (x.kind, x.name) == ("type", "Real")]
    own = [x.name for f in unit.rattle for x in items(unit.text[f], True, True) if x.name.split("::")[0].split("<")[0] in ("Real", "MaybeNan") and "::" in x.name]
    return of == [toks("type Real = MaybeNan<f64>;")] and found_in(unit, file).get("MaybeNan") == "core::num::MaybeNan" and not own


SORT_FLOATS = toks(
    "fn sort_floats(xs: &mut [Real]) { if xs.iter().any(|x| { x.is_nan() }) { xs.sort_by(A::total_cmp); } else { xs.sort_by(B::total_cmp); } }"
)


def total_orders(u, f, traits):  # rules 130 and 188
    """Whether the file `f` of `u` has the two `traits` in `rattle_only`, and their `total_cmp` for `f64` is `f64::total_cmp`."""
    same = next(toks(x) for x in REPLACED if x.startswith("fn total_cmp("))
    given = [with_f64(toks(u.rattle_only.get((f, f"<f64 as {x}>"), ""))) for x in traits if (f, x) in u.rattle_only]
    return [any(x[i : i + len(same)] == same for i in range(len(x))) for x in given] == [True, True]


def sorts_floats(unit, file):  # rule 130
    """Whether `sort_floats` of a Rattle file is `xs.sort_by(f64::total_cmp)`: the text in `fixed` of the unit that has the function."""
    full = found_in(unit, file).get("sort_floats")
    for u in (unit, *ALL):
        for f, name in u.fixed:
            if name == "sort_floats" and f in u.rattle and full == f"{module(u.rattle[f])}::{name}":
                ts = toks(u.fixed[f, name])
                if len(ts) != len(SORT_FLOATS):
                    return False
                traits = {t[1]: x[1] for t, x in zip(SORT_FLOATS, ts) if t in (word("A"), word("B"))}
                return total_orders(u, f, traits.values()) and ts == [word(traits.get(t[1], t[1])) if t[0] == "id" else t for t in SORT_FLOATS]
    return False


def sort_call(ts, i):  # rule 130
    """`sort_floats(&mut v);` is `v.sort_by(f64::total_cmp);`."""
    j = i + 2 + 2 * starts(ts, i + 2, "&mut")
    if starts(ts, i, "sort_floats(") and ts_at(ts, i - 1) in (None, P["{"], P["}"], P[";"]) and ts_at(ts, j)[0] == "id" and starts(ts, j + 1, ");"):
        return [ts[j], *toks(".sort_by(f64::total_cmp)")], j + 2
    return None


def both_default(unit, file, rust_file, x, y):  # rule 91
    """Whether `x` and `y` are the functions `S::default` that the two languages derive for a compared `struct S`."""
    name = y.split("::")[-2] if y and y.endswith("::default") and y.count("::") == 2 else ""
    if unit.structs.get((file, name)) != rust_file or not name:
        return False
    if [x, y] != [f"{module(p)}::{name}::default" for p in (unit.rust[rust_file], unit.rattle[file])]:
        return False
    for f in (rust_file, file):
        every = items(unit.text[f], f == file, True)
        item = next(z for z in every if (z.kind, z.name) == ("struct", name))
        if "Default" not in derived(item) or any(z.name == f"{name}::default" for z in every) or item.ts[2] != P["{"]:
            return False
        names = {n for z in every for n in [z.name] if z.kind in ("struct", "enum", "type")} | set(found_in(unit, f))
        for z in type_split([t for t in item.ts[3:-1] if t != word("pub")], P[","]):
            if z and (z[1] != P[":"] or z[2] not in ZEROS and (z[2] not in EMPTY or z[2][1] in names - {"Vec", "Option"})):
                return False
    return True


def twin(unit, file, g, seen=()):  # rule 196
    """The name of the compared function whose text the function `g` of `twins` has. Raises [`Differs`] when the two texts are not the same."""
    f, (of, own) = unit.twins[file, g], (owner_name(g), g.split("::")[-1])
    if (file, f) not in unit.functions or g in seen or of is None or "<" in g + f or owner_name(f) != of:
        raise Differs(f"`{g}` must stand for a compared function of the same type, and not for itself")
    x, y = one(unit, file, "fn", g), one(unit, file, "fn", f)
    a, b = Generic(x, True), Generic(y, True)
    if x.block != y.block or a.body is None or a.start[-1:] != [word(own)] or not x.total:
        raise Differs(f"`{g}` has another head than `{f}`, or it is not `#[total]`")
    a.start, a.body = [*a.start[:-1], word(f.split("::")[-1])], scan(a.body, functools.partial(of_twin, unit, file, g, (*seen, g)))
    equal(f"the texts of `{g}` and `{f}` are not the same", b.plain(), a.plain())
    return f


def of_twin(unit, file, name, seen, ts, i):  # rule 196
    """`x.g(` is `x.f(`, where `x` is `self` or a call `Self::m(..)` that gives an `S`, and `S::g` has the text of `S::f`."""
    of = owner_name(name)
    g = f"{of}::{ts_at(ts, i + 1)[1]}" if ts[i] == P["."] and i and ts_at(ts, i + 2) == P["("] else ""
    if (file, g) not in unit.twins or name[0] == "<":
        return None
    start = i - 1
    if ts[start] == P[")"]:
        start = next(k for k in range(i - 1, -1, -1) if ts[k] == P["("] and end(ts, k) == i) - 3
        made = f"{of}::{ts[start + 2][1]}" if start >= 0 and starts(ts, start, "Self::") else ""
        if (file, made) not in unit.functions or Generic(one(unit, file, "fn", made), True).result not in (toks("-> Self"), toks(f"-> {of}")):
            return None
    elif ts[start] != word("self"):
        return None
    if ts_at(ts, start - 1) in (P["."], P["::"]):
        return None
    return [P["."], word(twin(unit, file, g, seen).split("::")[-1])], i + 2


def other_default(unit, x, y):  # rule 195
    """Whether `x`, which Rust derives for the `struct S` of another module, and `y` of another Rattle crate are the same `S::default`."""
    files = {f"{module(p)}::{n}::default": (f, n) for of in (unit.rust, unit.others) for f, p in of.items() for n in [x.split("::")[-2]]}
    if not x.endswith("::default") or x.count("::") != 3 or x not in files or y not in files or files[y][0] not in unit.others:
        return False
    (rust, name), other = files[x], files[y][0]
    ours, theirs = items(unit.text[rust], False, True), items(unit.text[other], True, True)
    made = next((z for z in ours if (z.kind, z.name) == ("struct", name)), None)
    if made is None or "Default" not in derived(made) or made.ts[2] != P["{"] or any(z.name in (f"<{name} as Default>", f"{name}::default") for z in ours):
        return False
    every = [Generic(z, True).plain() for z in theirs if (z.kind, z.name) == ("fn", f"<{name} as Default>::default")]
    if len(every) != 1 or (found := filled(every[0], "fn default() -> Self { Self::_1 }")) is None or any(z.name == f"{name}::default" for z in theirs):
        return False
    constant = found[0][1]
    if any((x.rsplit("::", 1)[0] + end_, y.rsplit("::", 1)[0] + end_) not in LINKED for end_ in ("", f"::{constant}")):
        return False
    ts = next((z.ts for z in ours if (z.kind, z.name) == ("const", f"{name}::{constant}")), [])
    head, named = toks(f"const {constant}: Self = Self {{"), found_in(unit, rust)
    if ts[: len(head)] != head or end(ts, len(head) - 1) != len(ts) - 1:
        return False
    fields_ = [z for z in type_split([t for t in made.ts[3:-1] if t != word("pub")], P[","]) if z]
    values_ = [z for z in split(ts[len(head) : -2], P[","]) if z]
    if [z[0] for z in fields_] != [z[0] for z in values_]:
        return False
    for z, v in zip(fields_, values_):  # `a: T` and `a: T::M`, where `T::default` gives `T::M`.
        if len(z) != 3 or z[1] != P[":"] or z[2][0] != "id" or len(v) != 5 or [v[1], *v[2:4]] != [P[":"], z[2], P["::"]]:
            return False
        kind = z[2][1]
        home_ = next((f for f, p in unit.rust.items() if f"{module(p)}::{kind}" == named.get(kind)), None)
        texts = [Generic(q, False).plain() for q in items(unit.text[home_], False, True) if (q.kind, q.name) == ("fn", f"<{kind} as Default>::default")] if home_ else []
        if texts != [toks(f"fn default() -> Self {{ Self::{v[4][1]} }}")]:
            return False
    return True


def fixed_meaning(unit, file, name):
    """Each name in a Rust function whose text is fixed is one of the compared items, the fixed ones, or those of `imports`."""
    for n, what in meaning(unit, file, one(unit, file, "fn", name).ts[2:]).items():
        known = {x for x, _ in LINKED} | {f"{module(unit.rust[f])}::{m}" for f, m in unit.fixed if f in unit.rust}
        if what not in known and what not in {f"{module_path(unit, file, p)}::{m}" for m, p in unit.imports.get(file, {}).items()}:
            raise Differs(f"`{n}` is {what}, which no unit compares")


def module_path(unit, file, path):
    here = module(unit.rust[file]).split("::")
    parts = path.split("::")
    return "::".join([*here[:-1], *parts[1:]] if parts[0] == "super" else parts)


ALGO = "crates/scx-algo/src/lib.rs"


def has_algo(scx):
    return (scx / ALGO).is_file()


def parents(path):
    """The files whose `mod` lines lead to the file `path`, from `lib.rs`: `a/mod.rs` or `a.rs` for `a/b.rs`."""
    src, rest = re.fullmatch(r"(crates/scx-[\w-]+/src/)(.*)\.rs", path).groups()
    parts = rest.split("/")
    if parts[-1] in ("lib", "mod"):
        parts.pop()
    out = [(f"{src}lib.rs",)] if parts else []
    return out + [(f"{src}{'/'.join(parts[:n])}/mod.rs", f"{src}{'/'.join(parts[:n])}.rs") for n in range(1, len(parts))]


def modules_of(rust, scx=ROOT):
    """The modules of the Rust files are the files with their names."""
    wanted, above = {module(x) for x in rust}, {("crates/scx-num/src/lib.rs",), (f"{FMATH}/mod.rs", f"{FMATH}.rs")}
    if has_algo(scx):  # `main` says when the repository does not have it.
        above.add((ALGO,))
    for x in rust:
        if has_algo(scx) or not x.startswith(ALGO.removesuffix("lib.rs")):
            above |= {*parents(x)}
            wanted |= {module(p[-1]) for p in parents(x)[1:]}
    for paths in sorted(above):
        there = [p for p in paths if (scx / p).is_file()]
        if len(there) != 1:
            raise Differs(f"there must be one of the files {', '.join(paths)}")
        path = there[0]
        here, found = module(path), []
        for x in items((scx / path).read_bytes().decode(), False):
            if x.kind == "macro_rules" and x.ts[2:3] in [[word(m)] for m in MACROS] or "macro_use" in " ".join(x.odd):
                raise Differs(f"`{path}` can give a macro of the rules 40, 46 and 53 another meaning")
            full = f"{here}::{x.name}"
            if full not in wanted:
                continue
            if x.kind == "mod":
                if set(x.odd) - {"rustfmt :: skip"} or x.ts[2:] != [P[";"]]:
                    raise Differs(f"`mod {x.name}` in `{path}` does not take the file with its name")
                found.append(full)
        missing = {w for w in wanted if w.rsplit("::", 1)[0] == here and w != here} - set(found)
        if missing or len(found) != len(set(found)):
            raise Differs(f"`{path}` must have one `mod` for each of {', '.join(sorted(missing or found))}")


# Generic functions, traits and `impl T for S`: only for the units with `generic`

BOUNDS = (toks("+ Drop + Unconditional"), toks("+ Unconditional"))
ITERATES = {"+ Drop": "", "+ Clone + Drop": "+ Clone", "+ Clone + ExactClone": "+ Clone", "+ Clone + ExactClone + Drop": "+ Clone"}  # rule 114


# The functions whose result has the type that its use needs.
GUESSED = {"from", "from_fn", "into", "try_into", "collect", "sum", "product", "parse", "default", "unwrap_or_default", "cast"}
BAR = ("p", "|")


# The methods of rule 65, with the type that their closure gives, or None where the closure itself has that type.
TAKES = {n: "bool" for n in ("all", "any", "filter", "find", "partition_point", "position", "retain", "take_while", "skip_while")}
TAKES |= {"sort_by": "Ordering", "sort_unstable_by": "Ordering", "map": None, "map_or": None, "and_then": None, "filter_map": None, "fold": None}


OF_WHOLE = {word(f"{a}_{b}") for a in ("checked", "saturating", "wrapping") for b in ("add", "sub", "mul")}
ADAPTS = {"iter", "into_iter", "copied", "cloned", "rev", "flatten", "as_ref", "enumerate"}  # Their result has the type that the value gives.


def without_contracts(ts):
    """The body `ts` without the contract of each closure in it."""
    out, i = [], 0
    while i < len(ts):
        clause = next((n for n in (i + 1, i + 2) if n < len(ts) and of_contract(ts, n, True)), 0) if ts[i] in CONTRACT else 0
        if clause:
            i = end(ts, clause)
        else:
            out.append(ts[i])
            i += 1
    return out


def guessed(ts, n):
    """Whether the name at `n` is a function of `GUESSED`. A local value can also have the name `from`: it has no `(` and no path."""
    return ts[n][0] == "id" and ts[n][1] in GUESSED and (ts_at(ts, n - 1) in (P["."], P["::"]) or ts_at(ts, n + 1) in (P["("], P["::"]))


def typed_cast(ts, n):
    """Whether `cast` at `n` is a part of `<S as FloatCast<T>>::cast`, which shows the two types."""
    return ts[n] == word("cast") and n > 7 and starts(ts, n - 6, "as FloatCast<") and starts(ts, n - 2, ">>::")


def of_use(ts, n):
    """Whether `n` is the place of an integer whose type its use decides. The `0` of `t.0` and the length `3` of `[T; 3]` are not."""
    return ts[n][0] == "i" and ts_at(ts, n - 1) != P["."] and not (ts_at(ts, n - 1) == P[";"] and ts_at(ts, n + 1) == P["]"])


def in_scope(ts, i):
    """The text before `i` without the text of each block that ends there, and the text after `i`."""
    out, n = [], 0
    while n < i:
        if ts[n] == P["{"] and end(ts, n) <= i:
            n = end(ts, n)
            out += toks("{}")
        else:
            out.append(ts[n])
            n += 1
    return [*out, *ts[i:]]


def has_operand(ts, i):
    """Whether the bracket at `i` comes after an operand: then it is an index or a call."""
    t = ts_at(ts, i - 1)
    return t is not None and (t in (P[")"], P["]"], ("p", "?")) or t[0] in ("local", "s") or t[0] == "id" and t not in KEYWORDS)


def of_index(ts, n):
    """Whether the integer at `n` is an index: `v[0]` or `v[0..`. The type of `v` decides its type."""
    return ts_at(ts, n - 1) == P["["] and ts_at(ts, n + 1) in (P["]"], ("p", "..")) and has_operand(ts, n - 1)


def with_size(ts):  # rule 121
    """The bounds `S: B + ?Sized` without `?Sized`."""
    unsized = [("p", "?"), word("Sized")]
    if ts[-2:] == unsized and ts_at(ts, len(ts) - 3) in (("p", "+"), P[":"]):
        return ts[:-3]
    return ts


def one_time(ts):  # rule 122
    """`fn f() -> &'static [T] { static N: OnceLock<Vec<T>> = OnceLock::new(); N.get_or_init(|| E) }` is `{ E.leak() }`, or None."""
    j = find(ts, (P["{"],), 0)
    head, body = ts[:j], ts[j + 1 : -1]
    if ts[:1] != [word("fn")] or not starts(head, 2, "() -> &'static [") or head[-1] != P["]"] or end(head, 7) != j or end(ts, j) != len(ts):
        return None
    of, name = head[8:-1], ts_at(body, 1)
    k = next((n for n, t in enumerate(body) if t in (P["="], P[";"])), 0)
    if single(body[:k]) != [word("static"), name, *toks(": OnceLock<Vec<"), *single(of), ("p", ">"), ("p", ">")]:
        return None
    start = [*body[:k], *toks("= OnceLock::new();"), name, *toks(".get_or_init(||")]
    if body[: len(start)] != start or not re.fullmatch(r"[A-Z][A-Z0-9_]*", str(name[1])) or not {t[1] for t in of} <= {"Vec", "<", ">", ">>", "f64"}:
        return None
    made, last = body[len(start) : -1], 0
    if body[-1:] != [P[")"]] or not made or name in made or any(t in made for t in (("p", "?"), word("return"), word("static"))):
        return None
    if made[0] == P["{"]:
        if end(made, 0) != len(made):
            return None
        made = made[1:-1]
        at = [n for n in range(len(made)) if made[n] == P[";"] and not any(end(made, k) > n for k in range(n) if made[k] in CLOSE)]
        last = at[-1] + 1 if at else 0
    tail = made[last:]
    call = len(tail) > 2 and tail[1] == P["("] and end(tail, 1) == len(tail)
    if not tail or tail[0][0] != "id" or tail[0] in NO_CALL or not call and len(tail) != 1:
        return None
    return [*ts[: j + 1], *made, *toks(".leak()"), P["}"]]


# The type of the entries of a slice in the rules 123 and 124.
OF_REAL = (word("f64"), word("Real"))

# The functions of a slice that take only the slice.
ENDS = {word(f"split_{x}") for x in ("first", "last", "first_mut", "last_mut")}


def of_slice(ts, i):  # rule 123
    """`v.and_then(|s| s.split_last())` is `v.and_then(<[f64]>::split_last)`."""
    if ts[i] != P["."] or not starts(ts, i + 1, "and_then("):
        return None
    x, given = ts[i + 3 : end(ts, i + 2) - 1], None
    if len(x) == 8 and x[0] == x[2] == BAR and x[1][0] == "id" and x[3:5] == [x[1], P["."]] and x[6:] == toks("()"):
        given = x[5]
    if len(x) == 7 and x[2] in OF_REAL and [*x[:2], *x[3:6]] == [("p", "<"), P["["], P["]"], ("p", ">"), P["::"]]:
        given = x[-1]
    return ([*toks(".and_then(<[_]>::"), given, P[")"]], end(ts, i + 2)) if given in ENDS else None


def as_array(ts):  # rule 124
    """`let Some(p) = v.get_mut(a..a + N).and_then(|s| <&mut [f64; N]>::try_from(s).ok())` is `let Some(p) = v.get_mut(a..a + N)`, if each use of `p` is `p.iter_mut()`."""
    out, i, done = [], 0, False
    while i < len(ts):
        x, stop = ts[i : i + 13], 0
        if len(x) == 13 and x[1:4] == toks(".get_mut(") and x[9:] == toks(").and_then(") and [*ts[i - 6 : i - 3], *ts[i - 2 : i]] == toks("let Some() ="):
            v, a, size, p, stop = x[0], x[4], x[8], ts[i - 3], end(ts, i + 12)
            y = ts[i + 13 : stop - 1]  # `|s| <&mut [f64; N]>::try_from(s).ok()`
            fine = v[0] == a[0] == p[0] == "id" and v not in NO_CALL and x[5:8] == [("p", ".."), a, ("p", "+")] and size[0] in ("local", "i")
            fine = fine and len(y) == 21 and y[0] == y[2] == BAR and y[1][0] == "id" and y[7] in OF_REAL and y[9] == size
            fine = fine and [*y[3:7], y[8], *y[10:15], *y[16:]] == [*toks("<&mut ["), P[";"], *toks("]>::try_from("), *toks(").ok()")] and y[15] == y[1]
            uses = [n for n, t in enumerate(ts) if t == p]
            fine = fine and starts(ts, stop, "else {") and uses[0] == i - 3 and len(uses) > 1
            stop = stop if fine and all(starts(ts, n + 1, ".iter_mut()") and ts[n - 1] != P["."] for n in uses[1:]) else 0
        out += x[:10] if stop else ts[i : i + 1]
        i, done = stop or i + 1, done or bool(stop)
    return out, done


LOW_BITS = {"u64": [("i", 1 << 64)], "u32": toks("(1 << 32)")}  # The number of values of each type


def low_bits(ts, i):  # rules 120 and 200
    """`(E % 0x1_0000_0000_0000_0000) as u64` is `E as u64`, and `(E % (1 << 32)) as u32` is `E as u32`, where `E` is one operand with no operator outside brackets."""
    k = end(ts, i) if ts[i] == P["("] else 0
    to = ts_at(ts, k + 1)
    size = LOW_BITS.get(to[1]) if k and to and to[0] == "id" and ts[k] == word("as") else None
    if not size or ts[k - 2 - len(size) : k] != [("p", "%"), *size, P[")"]]:
        return None
    if ts_at(ts, i - 1) not in (None, P["("], P["["], P["{"], P[","], P[";"], P["="], ("p", "=>")):
        return None
    e, n = ts[i + 1 : k - 2 - len(size)], 0
    while n < len(e):  # Each part comes after `.` or `::`, or it is a call or an index.
        t = e[n]
        name = t[0] in ("id", "local") and t not in NO_CALL and ts_at(e, n - 1) in (None, P["."], P["::"])
        group = t == P["("] or t == P["["] and n
        if not (name or group or t in (P["."], P["::"]) and n):
            return None
        n = end(e, n) if group else n + 1
    return ([*scan(e, low_bits), word("as"), to], k + 2) if e else None


def of_match(ts):
    """The places of `return` in `match E { A => return X, .. }`, if `ts` is only that."""
    j = find(ts, (P["{"],), 1) if ts[:1] == (word("match"),) else None
    if j is None or end(ts, j) != len(ts):
        return set()
    deep, out = 0, set()
    for n, t in enumerate(ts):
        deep += (t in CLOSE) - (t in CLOSE.values())
        if t == word("return") and deep == 1 and n > j and ts[n - 1] == ("p", "=>") and ts_at(ts, n + 1) != P[","]:
            out.add(n)
    return out


def closure(ts, i):
    """The place after `let f = |..|` or `let mut f = |..|`, or None."""
    n = i + (ts_at(ts, i + 1) == word("mut"))
    if ts[i] != word("let") or ts_at(ts, n + 2) != P["="] or ts_at(ts, n + 3) != BAR or BAR not in ts[n + 4 :]:
        return None
    return ts.index(BAR, n + 4) + 1


def in_braces(ts, i):  # rule 35
    """`let f = |..| E;` is `let f = |..| { E };`."""
    j = closure(ts, i)
    if not j or ts_at(ts, j) in (None, P["{"], P["->"]):
        return None
    k = find(ts, (P[";"],), j)
    return [*ts[i:j], P["{"], *scan(ts[j:k], in_braces), P["}"]], k


def last_arm(ts):
    """A part of [`bindings`] that ends at a `=>`, without the arms `p => { .. }` before it."""
    while ("p", "=>") in ts and ts_at(ts, (i := ts.index(("p", "=>")) + 1)) == P["{"]:
        ts = ts[end(ts, i) :]
    return ts


def own_value(part):
    """Whether a parameter is `self`, `mut self`, `&self`, `&mut self`, `&'a self` or `&'a mut self`."""
    rest = part[1 + (ts_at(part, 1) is not None and part[1][0] == "p" and part[1][1][0] == "'") :] if part[:1] == [P["&"]] else part
    return rest in (toks("self"), toks("mut self"))


class Generic:
    """The parts of a function, or of a function of a trait that has no body. In Rattle, without what only the proof reads."""

    def __init__(self, item, rattle):
        ts, self.name, self.block, self.patterns = item.ts, item.name, item.block, []
        i = 1 if ts[0] == word("const") else 0
        self.start = ts[: i + 2]  # `fn f` or `const fn f`
        if self.start[i] != word("fn"):
            raise Differs(f"the head of `{item.name}` is not known: {show(ts[:6])}")
        i += 2
        j = angles(ts, i) if ts[i] == ("p", "<") else i
        self.types = [x for x in type_split(single(ts[i:j])[1:-1], P[","]) if x] if j > i else []
        if ts[j] != P["("]:
            raise Differs(f"the head of `{item.name}` is not known: {show(ts[:j + 1])}")
        k = end(ts, j)
        self.params = []
        for part in type_split(ts[j + 1 : k - 1], P[","]):
            mut = part[:1] == [word("mut")]
            if not self.params and own_value(part):  # rule 16
                self.params.append((word("self"), part))
            elif part and part[0] in (P["("], P["["]) and ts_at(part, end(part, 0)) == P[":"]:  # A pattern
                k_ = end(part, 0)
                self.patterns.append(part[:k_])
                self.params.append((("pattern", show(part[:k_])), part[k_ + 1 :]))
            elif part:
                if len(part) < 3 + mut or part[mut][0] != "id" or part[mut + 1] != P[":"]:
                    raise Differs(f"a parameter of `{item.name}` is not known: {show(part)}")
                self.params.append((part[mut], part[:mut] + part[mut + 2 :]))
        stop = find(ts, (P["{"], P[";"]), k)
        while rattle and of_contract(ts, stop, True):
            stop = find(ts, (P["{"], P[";"]), end(ts, stop))
        head = ts[k:stop]
        if rattle:
            head = head[: next((n for n, t in enumerate(head) if t in CONTRACT), len(head))]
        at = head.index(word("where")) if word("where") in head else len(head)
        self.result, self.where = head[:at], [x for x in type_split(head[at + 1 :], P[","]) if x]
        self.body = ts[stop + 1 : -1] if ts[stop] == P["{"] else None
        if (end(ts, stop) if ts[stop] == P["{"] else stop + 1) != len(ts):
            raise Differs(f"text after the end of `{item.name}`")
        # A parameter `const N: T` is not a constant of the file.
        whole = [x[1] for x in (*self.types, *type_names(self.block)) if x[0] == word("const")]
        if whole:

            def mark(ts):
                return [("local", t[1]) if t in whole else t for t in ts]

            self.block, self.types, self.where = mark(self.block), [mark(x) for x in self.types], [mark(x) for x in self.where]
            self.params, self.result = [(p, mark(t)) for p, t in self.params], mark(self.result)
            self.body = mark(self.body) if self.body is not None else None
        self.types = [self.stated_type(x) for x in self.types]
        if not rattle:
            self.types, self.where = [with_size(x) for x in self.types], [with_size(x) for x in self.where]
        self.heads, self.guesses, self.local, self.kept, self.inner, self.inside, self.pending = [], [], {}, [], set(), set(), []
        self.folds, self.passed, self.calls, self.renamed, self.taking = [], [], [], {}, []
        self.imported(rattle)
        self.nested(rattle)
        self.body = self.body and scan(self.body, of_slice)
        self.body, self.arrays = as_array(self.body or []) if self.body else (self.body, False)
        if rattle:
            self.levels()
            self.bounds()
        if rattle:
            self.clauses()
        self.closures(rattle)
        if rattle:
            self.body = self.body and scan(self.body, self.closure_pattern)
            self.first_pattern()
            self.returns()
        self.moved(rattle)
        self.body = self.body and scan(self.body, functools.partial(self.stated, rattle))
        self.body = self.body and scan(self.body, self.constructor)
        self.body = self.body and scan(self.body, low_bits)
        self.constants(rattle)
        inner = item_words(self.body or [])
        if inner:  # It can hide a constant or a function of the file.
            raise Differs(f"the body of `{item.name}` has an item: {show(inner[:1])}")
        for names in [self.bound(), *bindings(self.body or [])]:
            if {word("pow2"), word("FloatCast")} & set(names):  # The rules use these names.
                raise Differs(f"`{item.name}` gives another meaning to `pow2` or `FloatCast`")

    def imported(self, rattle):  # rules 76 and 210
        """Takes out each `use crate::m::{A, B};` at the start of the body, and puts `crate::m::A` in place of `A`. In Rattle, only for `use fmath_dd::{A, B};`."""
        while self.body and self.body[0] == word("use"):
            stop = find(self.body, (P[";"],), 0)
            path, self.body = self.body[1:stop], self.body[stop + 1 :]
            group = path[-1:] == [P["}"]]
            start = path[: path.index(P["{"])] if group else path[:-1]
            names = split(path[len(start) + 1 : -1], P[","]) if group else [path[-1:]]
            if not rattle and len(path) > 3 and path[-2] == word("as") and path[-1][0] == "id" and path[-1] not in KEYWORDS and not group:  # `use crate::m::A as X;`
                self.renamed[path[-1]] = path[-3]
                start, names = path[:-3], [path[-1:]]
            names = [x for x in names if x]
            fine = start[:1] in ([word("crate")], [word("scx_num")]) and len(start) > 3 and start[1::2] == [P["::"]] * (len(start) // 2)
            fine = fine and all(t[0] == "id" and t not in KEYWORDS for t in start[::2]) and len(start) % 2 == 0
            if rattle:
                fine = start in [[word(m), P["::"]] for m in OF_FMATH]
            if not fine or any(len(x) != 1 or x[0][0] != "id" or x[0] == word("self") for x in names):
                raise Differs(f"the body of `{self.name}` has an import that no rule covers: {show(path)}")
            out = []
            for i, t in enumerate(self.body):
                if [t] not in names or ts_at(self.body, i - 1) in (P["."], P["::"]):
                    out.append(t)
                elif ts_at(self.body, i + 1) in (P[":"], ("p", "!")) or i and self.body[i - 1] in ITEMS:
                    raise Differs(f"the body of `{self.name}` uses `{t[1]}` in a form that no rule covers")
                else:
                    out += [*start, self.renamed.get(t, t)]
            if any([t] in names for x in (self.bound(), *map(last_arm, bindings(self.body))) if len(x) != 1 for t in x if not self.pathed(x, t)):
                raise Differs(f"`{self.name}` gives another meaning to a name of its import")
            self.body = out

    @staticmethod
    def pathed(ts, t):
        """Whether each `t` in the pattern `ts` is a path or has arguments: `T::A`, `A::B`, `A(..)`, `A { .. }`."""
        at = [i for i in range(len(ts)) if ts[i] == t]
        return all(ts_at(ts, i - 1) == P["::"] or ts_at(ts, i + 1) in (P["::"], P["("], P["{"]) for i in at)

    def bound(self):
        """The names that the parameters bind, with the other tokens of their patterns."""
        return [*(p for p, _ in self.params), *sum(self.patterns, [])]

    def levels(self):  # rule 25
        """Takes out the level `l` of the logic: `<level l, ..>` and `where l >= 1, logic l`."""
        if not self.types or self.types[0][:1] != [word("level")]:
            return
        level = self.types.pop(0)
        want = [[*level[1:], ("p", ">="), ("i", 1)], [word("logic"), *level[1:]]]
        if len(level) != 2 or level[1][0] != "id" or [x for x in self.where if x in want] != want:
            raise Differs(f"the level of `{self.name}` is not understood: {show(level)}")
        self.where = [x for x in self.where if x not in want]

        def plain(x):  # `T: X<l>` is `T: X`, also after `+`.
            place = [i for i in range(2, len(x)) if x[i][0] == "id" and x[i - 1] in (P[":"], ("p", "+")) and x[i + 1 : i + 4] == [("p", "<"), level[1], ("p", ">")]]
            return [t for i, t in enumerate(x) if not any(k < i < k + 4 for k in place)]

        self.types, self.where = [plain(x) for x in self.types], [plain(x) for x in self.where]
        if level[1] in sum([self.block, *self.types, *(t for _, t in self.params), self.result, *self.where], []):  # In a body, it is a value.
            raise Differs(f"`{self.name}` has a level with the name `{level[1][1]}`, and also another use of that name")

    def stated_type(self, x):  # rule 60
        """`<T> .. where T: B` is `<T: B>`, where `T` has no other bound there, and `B` is not `FnMut(..)`."""
        more = [y for y in self.where if y[:1] == x and y[1:2] == [P[":"]]]
        if len(x) != 1 or len(more) != 1 or any(starts(more[0], 2, f"{f}(") for f in ("Fn", "FnMut", "FnOnce")):
            return x
        self.where = [y for y in self.where if y is not more[0]]
        return more[0]

    def bounds(self):  # rule 26
        """Takes out the bounds of a closure that say how the proof can use it, and the last bound `Drop` of a type."""
        names = [x[0] for x in self.types]
        if any(x.count(word("Drop")) > 1 for x in (*self.types, *self.where)):
            raise Differs(f"`{self.name}` has `Drop` in a place that no rule covers")
        for n, x in enumerate(self.types):  # rule 60
            more = [y for y in self.where if y[:2] == [*x, P[":"]] and y[-2:] == toks("+ Drop")]
            if len(x) == len(more) == 1:  # `<I> .. where I: B + Drop` is `<I: B + Drop>`.
                x = self.types[n] = more[0]
                self.where = [y for y in self.where if y is not x]
            if x[1:2] == [P[":"]] and x[-1] == word("Drop") and x[-2] in (P[":"], ("p", "+")):
                self.types[n] = x[:-2]
        own = type_names(self.block)
        if own:  # rule 98
            names += [x[0] for x in own]
            self.block = [*self.block[:2], *sum(([P[","], *self.unbound(x)] for x in own), [])[1:], *self.block[angles(self.block, 1) - 1 :]]
        self.types = [self.unbound(x) for x in self.types]
        self.where = [self.unbound(x) if x[0] in names and x[1:2] == [P[":"]] else x for x in self.where]
        self.where = [x for x in self.where if len(x) > 1]
        self.result = self.unbound_result(self.result)
        self.params = [(p, scan(t, self.unbound_object)) for p, t in self.params]
        self.types = [scan(x, self.without_zero) for x in self.types]
        lists = [x[0] for x in self.types if starts(x, 1, ": IntoIterator<")]
        self.where = [x for x in self.where if x[0] not in lists or x[1:] != toks("::IntoIter: Drop")]
        for n, x in enumerate(self.where):
            if x[0] in names and starts(x, 1, ": FnMut("):
                bound = next((b for b in BOUNDS if x[-len(b) :] == b), [])
                self.where[n] = x[: len(x) - len(bound)]
        if {word("Unconditional"), word("Drop")} & set(self.every()):
            raise Differs(f"`{self.name}` has `Drop` or `Unconditional` in a place that no rule covers")

    @staticmethod
    def unbound(x):  # rule 98
        """`T: B + Drop + Unconditional` is `T: B`, and `T: Drop` is `T`."""
        for last in (word("Unconditional"), word("Drop")):
            if x[1:2] == [P[":"]] and x[-1] == last and x[-2] in (P[":"], ("p", "+")):
                x = x[:-2]
        return x

    @staticmethod
    def unbound_result(ts):  # rule 98
        """`-> impl Iterator<..> + Drop + '_` is `-> impl Iterator<..> + '_`, and `-> impl Fn(A) -> R + Drop + Unconditional` is `-> impl Fn(A) -> R`."""
        last = toks("+ Drop + Unconditional")
        if any(starts(ts, 0, f"-> impl {f}(") for f in ("Fn", "FnMut")) and ts[-len(last) :] == last and ("p", "+") not in ts[: -len(last)]:
            return ts[: -len(last)]
        if not starts(ts, 0, "-> impl Iterator<"):
            return ts
        j = angles(ts, 3)
        return [*ts[:j], *ts[j + 2 :]] if ts[j : j + 2] == toks("+ Drop") else ts

    @staticmethod
    def unbound_object(ts, i):  # rule 99
        """`&(dyn Fn(A) + Unconditional + Drop + ..)` is `&(dyn Fn(A) + ..)`, and `impl Fn(A) -> R + Drop` is `impl Fn(A) -> R`."""
        first = i == (ts[0] == word("mut")) and ts[i] == word("impl")
        k = angles(ts, i + 2) if starts(ts, i + 1, "for<") else i + 1
        if first and any(starts(ts, k, f"{f}(") for f in ("Fn", "FnMut", "FnOnce")):
            last = next((b for b in (*BOUNDS, toks("+ Unconditional + Drop"), toks("+ Drop")) if ts[-len(b) :] == b), None)
            return (ts[i : len(ts) - len(last)], len(ts)) if last else None
        if first and starts(ts, i + 1, "Iterator<"):  # rule 114
            j = angles(ts, i + 2)
            kept = ITERATES.get(show(ts[j:]))
            return None if kept is None else ([*ts[i:j], *toks(kept)], len(ts))
        if ts[i] != word("dyn") or not any(starts(ts, i + 1, f"{f}(") for f in ("Fn", "FnMut", "FnOnce")):
            return None
        j = end(ts, i + 2)
        return (ts[i:j], j + 4) if starts(ts, j, "+ Unconditional + Drop") else None

    @staticmethod
    def without_zero(ts, i):  # rule 99
        """`Fn<0>(A)` is `Fn(A)`: the level of the logic."""
        return ([ts[i]], i + 4) if ts[i] in map(word, ("Fn", "FnMut", "FnOnce")) and starts(ts, i + 1, "<0>(") else None

    def stated(self, rattle, ts, i):  # rule 35
        """`let f = |..| -> R requires { .. } ensures { .. } { E }` is `let f = |..| { E }`. `heads` gets `f = |..| -> R`."""
        if ts[i] == P["."] and (made := self.argument(rattle, ts, i) or rattle and self.handed(ts, i)):
            return made
        if rattle and (made := self.taken(ts, i)):
            return made
        given = starts(ts, i, ".then_with(||")  # The type of the result is the one in the signature of `then_with`.
        j = i + 4 if given else closure(ts, i)
        if not j or ts_at(ts, j) != P["->"] or given and (not rattle or ts_at(ts, j + 1) != word("Ordering")):
            return None
        k = find(ts, (*CONTRACT, P["{"]), j)
        self.heads.append(ts[i + 1 : k])
        while rattle and ts[k] in CONTRACT:
            clause = next((n for n in (k + 1, k + 2) if of_contract(ts, n, True)), 0)
            if not clause:
                raise Differs(f"a contract of a closure of `{self.name}` is not understood: {show(ts[k:k + 6])}")
            k = end(ts, clause)
        m = end(ts, k) if ts[k] == P["{"] else k
        if m == k or ts_at(ts, m) != P[")" if given else ";"]:
            raise Differs(f"a closure of `{self.name}` is not understood: {show(ts[i:j + 1])}")
        body = ts[k + 1 : m - 1]
        code = without_contracts(body) if rattle else body
        guess = [t for n, t in enumerate(code) if t[0] == "i" and ts_at(code, n - 1) != P["."] and not of_index(code, n) and not typed_literal(self.heads[-1], code, n) or guessed(code, n) and not typed_cast(code, n)]
        if ("p", "?") in body and body[:2] != toks("Some("):
            guess.append(("p", "?"))
        if guess:
            self.guesses.append((self.heads[-1], guess[:1], code))
        return [*ts[i:j], P["{"], *scan(body, functools.partial(self.stated, rattle)), P["}"]], m

    @staticmethod
    def constructor(ts, i):  # rule 119
        """The argument `|x| { A(x) }` of a method of `TAKES` is `A`, also `S::A`, where `A` starts with a capital letter."""
        if ts[i] == P[","] and starts(ts, i + 1, "|") and ts_at(ts, i + 3) == BAR:  # `v.map_or_else(|| E, |x| A(x))`
            call = next((n for n in range(i - 1, 1, -1) if ts[n] == P["("] and end(ts, n) > i), 0)
            stop = end(ts, call) - 1 if call else 0
            if call and starts(ts, call - 2, ".map_or_else(||") and find(ts, (P[","],), call + 3) == i and starts(ts, stop - 3, f"({ts[i + 2][1]})"):
                path, x = ts[i + 4 : stop - 3], ts[i + 2]
                if x[0] == "id" and len(path) == 1 and path[0] in (word("Ok"), word("Some"), word("Err")):
                    return [ts[i], *path], stop
            return None
        if not (ts[i] == P["("] and i > 1 and ts[i - 2] == P["."] and ts[i - 1][1] in TAKES and starts(ts, i + 1, "|") and ts_at(ts, i + 3) == BAR):
            return None
        x, inner = ts[i + 2], ts[i + 4 : end(ts, i) - 1]
        if x[0] == "id" and x != word("_") and inner[:1] == [P["{"]] and end(inner, 0) == len(inner):
            path = inner[1:-4]
            names = path[::2] if len(path) % 2 and path[1::2] == [P["::"]] * (len(path) // 2) else []
            if inner[-4:] == [P["("], x, P[")"], P["}"]] and names and all(n[0] == "id" for n in names) and names[-1][1][0].isupper():
                return [P["("], *path, P[")"]], end(ts, i)
        return None

    def handed(self, ts, i):  # rule 117
        """`self.f(|x| -> R ensures { .. } { E })` is `self.f(|x| E)`. `passed` gets `f` and `R`: the signature of `f` must have the same `R`."""
        call = i and starts(ts, i - 1, "self.") and ts_at(ts, i + 2) == P["("] and ts_at(ts, i + 3) == BAR and BAR in ts[i + 4 :]
        j = ts.index(BAR, i + 4) + 1 if call else None
        if not j or ts_at(ts, j) != P["->"]:
            return None
        k = find(ts, (*CONTRACT, P["{"]), j)
        self.passed.append((ts[i + 1][1], ts[j + 1 : k]))
        self.heads.append(ts[i + 1 : k])
        while ts[k] in CONTRACT:
            clause = next((n for n in (k + 1, k + 2) if of_contract(ts, n, True)), 0)
            if not clause:
                raise Differs(f"a contract of a closure of `{self.name}` is not understood: {show(ts[k:k + 6])}")
            k = end(ts, clause)
        if ts[k] != P["{"] or end(ts, k) != end(ts, i + 2) - 1 or any(t[0] != "id" and t not in (BAR, P[","]) for t in ts[i + 3 : j]):
            raise Differs(f"a closure of `{self.name}` is not understood: {show(ts[i:j + 1])}")
        body = scan(ts[k + 1 : end(ts, k) - 1], functools.partial(self.stated, True))
        whole = not body or P[";"] in body or body[0] in (P["{"], *map(word, ("if", "match", "let", "loop", "while", "for", "unsafe")))
        return [*ts[i:j], *([P["{"], *body, P["}"]] if whole else body), P[")"]], end(ts, i + 2)

    def taken(self, ts, i):  # rule 156
        """`f(.., |x: A| -> R ensures { .. } { E })` is `f(.., |x| E)`. `taking` gets `f`, each `A`, and `R`: the signature of `f` must have the same types."""
        own = i > 1 and ts[i - 2 : i] == toks("Self::") and ts_at(ts, i - 3) != P["::"]
        if ts[i][0] != "id" or ts[i] in KEYWORDS or ts_at(ts, i + 1) != P["("] or ts_at(ts, i - 1) in (P["."], word("fn")) or ts_at(ts, i - 1) == P["::"] and not own:
            return None
        stop, none = end(ts, i + 1) - 1, ("p", "||")
        k = i + 2
        while k < stop and not (ts[k] in (BAR, none) and ts[k - 1] in (P["("], P[","])):
            k = end(ts, k) if ts[k] in (P["("], P["["], P["{"]) else k + 1
        if k >= stop or ts[k] == BAR and BAR not in ts[k + 1 : stop]:
            return None
        j = k + 1 if ts[k] == none else ts.index(BAR, k + 1) + 1
        if ts_at(ts, j) != P["->"]:
            return None
        parts = [x for x in type_split(ts[k + 1 : j - 1], P[","]) if x] if ts[k] == BAR else []
        m = find(ts, (*CONTRACT, P["{"]), j)
        head = [ts[i], P["("], *ts[k:m]]
        if any(len(x) < 3 or x[0][0] != "id" or x[1] != P[":"] for x in parts):
            raise Differs(f"a closure of `{self.name}` is not understood: {show(head)}")
        self.taking.append((own, ts[i], [x[2:] for x in parts], ts[j + 1 : m]))
        self.heads.append(head)
        while ts[m] in CONTRACT:
            clause = next((n for n in (m + 1, m + 2) if of_contract(ts, n, True)), 0)
            if not clause:
                raise Differs(f"a contract of a closure of `{self.name}` is not understood: {show(ts[m:m + 6])}")
            m = end(ts, clause)
        if ts[m] != P["{"] or ts[end(ts, m) : stop] not in ([], [P[","]]):
            raise Differs(f"a closure of `{self.name}` is not understood: {show(head)}")
        inner = functools.partial(self.stated, True)
        body = scan(ts[m + 1 : end(ts, m) - 1], inner)
        whole = not body or P[";"] in body or body[0] in (P["{"], *map(word, ("if", "match", "let", "loop", "while", "for", "unsafe")))
        names = [BAR, *sum(([x[0], P[","]] for x in parts), [])[:-1], BAR] if ts[k] == BAR else [none]
        return [*ts[i : i + 2], *scan(ts[i + 2 : k], inner), *names, *([P["{"], *body, P["}"]] if whole else body), P[")"]], stop + 1

    def returns(self):  # rule 118
        """The body `match E { A => return X, .. }` is `match E { A => X, .. }`: the value of the `match` is the result of the function."""
        out = of_match(tuple(self.body or ()))
        self.body = self.body and [t for n, t in enumerate(self.body) if n not in out]

    def clauses(self):  # rule 69
        """Takes out the contract of each closure that has no `-> R`: `|x| requires { .. } { E }` is `|x| { E }`."""
        ts, out, i = self.body or [], [], 0
        while i < len(ts):
            out.append(ts[i])
            i += 1
            if out[-1] in (BAR, ("p", "||")) and ts_at(ts, i) in CONTRACT:
                while ts[i] in CONTRACT:
                    clause = next((n for n in (i + 1, i + 2) if of_contract(ts, n, True)), 0)
                    if not clause:
                        raise Differs(f"a contract of a closure of `{self.name}` is not understood: {show(ts[i:i + 6])}")
                    i = end(ts, clause)
                if ts[i] != P["{"]:
                    raise Differs(f"a closure of `{self.name}` has no block after its contract")
        self.body = self.body and out

    def uses(self, name, rattle):
        """How often the code has `name`. A contract is not code."""
        ts, i, count = self.every(), 0, 0
        while i < len(ts):
            clause = rattle and ts[i] in CONTRACT and next((n for n in (i + 1, i + 2) if n < len(ts) and of_contract(ts, n, True)), 0)
            count += ts[i] == name
            i = end(ts, clause) if clause else i + 1
        return count

    def closures(self, rattle):  # rule 64
        """`<F: FnMut(A) -> R>(f: F)` is `(f: impl FnMut(A) -> R)`, where `F` has no other use."""
        for x in [x for x in self.types if any(starts(x, 1, f": {f}(") for f in ("Fn", "FnMut", "FnOnce"))]:
            k = end(x, 3)
            uses = [n for n, (_, t) in enumerate(self.params) if t in ([x[0]], [word("mut"), x[0]])]
            more = [t for n, t in enumerate(split_all(x[k:])) if t == ("p", "+") and split_all(x[k:])[n + 1] not in (word("Send"), word("Sync"))]
            if ts_at(x, k) in (None, P["->"]) and not more and len(uses) == 1 and self.uses(x[0], rattle) == 2:
                name, t = self.params[uses[0]]
                self.params[uses[0]] = (name, [*t[:-1], word("impl"), *x[2:]])
                self.types.remove(x)
            maybe = [n for n, (_, t) in enumerate(self.params) if t[t[:1] == [word("mut")] :] == [word("Option"), ("p", "<"), x[0], ("p", ">")]]
            if rattle and starts(x, 1, ": Fn(") and ts_at(x, k) in (None, P["->"]) and not more and len(maybe) == 1 and self.uses(x[0], rattle) == 2:  # rule 183
                name, t = self.params[maybe[0]]
                self.params[maybe[0]] = (name, [*t[:-3], ("p", "<"), *toks("&dyn"), *x[2:], ("p", ">")])
                self.types.remove(x)
            changed = [n for n, (_, t) in enumerate(self.params) if t == [P["&"], word("mut"), x[0]]]
            if starts(x, 1, ": FnMut(") and ts_at(x, k) in (None, P["->"]) and not more and len(changed) == 1 and self.uses(x[0], rattle) == 2:
                self.params[changed[0]] = (self.params[changed[0]][0], [P["&"], word("mut"), word("impl"), *x[2:]])
                self.types.remove(x)
            lent = [n for n, (_, t) in enumerate(self.params) if t == [P["&"], x[0]]]
            if starts(x, 1, ": Fn(") and ts_at(x, k) in (None, P["->"]) and not more and len(lent) == 1 and self.uses(x[0], rattle) == 2:  # rule 103
                f, ts = self.params[lent[0]][0], self.body or []
                if all(ts_at(ts, n + 1) == P["("] and ts_at(ts, n - 1) not in (P["."], P["::"]) for n, y in enumerate(ts) if y == f):
                    self.params[lent[0]] = (f, [word("impl"), *x[2:]])
                    self.types.remove(x)
        for x in [x for x in self.types if any(starts(x, 1, f": {f}<") for f in ("Iterator", "IntoIterator"))]:  # rule 85
            uses = [n for n, (_, t) in enumerate(self.params) if t in ([x[0]], [word("mut"), x[0]])]
            if angles(x, 3) == len(x) and len(uses) == 1 and self.uses(x[0], rattle) == 2:
                name, t = self.params[uses[0]]
                self.params[uses[0]] = (name, [*t[:-1], word("impl"), *x[2:]])
                self.types.remove(x)

    def first_pattern(self):  # rule 66
        """`fn f(p: T) { let [a, b] = p; .. }` is `fn f([a, b]: T) { .. }`, where `p` has no other use."""
        ts, seen = self.body or [], set()
        while ts[:1] == [word("let")] and ts_at(ts, 1) in (P["["], P["("]):
            k = end(ts, 1)
            if ts_at(ts, k) != P["="] or ts_at(ts, k + 2) != P[";"]:
                return
            p, pattern = ts[k + 1], ts[1:k]
            names = {t for t in pattern if t[0] == "id"}
            at = [n for n, (q, t) in enumerate(self.params) if q == p and p != word("self") and t[:1] != [word("mut")]]
            plain = [t for t in pattern if t[0] != "id" and t not in toks("[](),")]
            if len(at) != 1 or plain or self.uses(p, True) != 2 or {q for q, _ in self.params} & names or names & seen:
                return
            self.pending.append((at[0], pattern, ts[: k + 3]))
            seen |= names
            ts = ts[k + 3 :]

    @staticmethod
    def closure_pattern(ts, i):  # rule 84
        """`|p, q| { let (a, b) = p; let (c, d) = q; E }` is `|(a, b), (c, d)| { E }`, where `E` does not have `p` or `q`."""
        if ts[i] != BAR or ts_at(ts, i - 1 - (ts_at(ts, i - 1) == word("move"))) not in (P["("], P[","]) or BAR not in ts[i + 1 :]:
            return None
        m = ts.index(BAR, i + 1)
        if not starts(ts, m + 1, "{ let") or any(t not in (P["("], P[")"], P[","]) and t[0] != "id" for t in ts[i + 1 : m]):
            return None
        parts, k, j, made = [x for x in split(ts[i + 1 : m], P[","]) if x], m + 2, end(ts, m + 1), 0
        while ts[k] == word("let") and ts[k + 1] in (P["("], P["["]):
            stop = end(ts, k + 1)
            pattern, p = ts[k + 1 : stop], ts_at(ts, stop + 1)
            at = next((n for n in range(made, len(parts)) if parts[n] == [p]), None)
            if at is None or ts[stop] != P["="] or ts[stop + 2] != P[";"] or any(t[0] != "id" and t not in toks("[](),&") for t in pattern):
                break
            others = {t for n, x in enumerate(parts) for t in x if t[0] == "id" and n != at}
            if p in ts[stop + 3 : j] or {t for t in pattern if t != word("_")} & {p, *others} or p in others:
                break
            parts[at], made, k = pattern, at + 1, stop + 3
        if not made:
            return None
        return [BAR, *sum(([*x, P[","]] for x in parts), [])[:-1], BAR, P["{"], *scan(ts[k:j], Generic.closure_pattern)], j

    def moved(self, rattle):  # rule 61
        """The body `move |x: A| -> R ensures { .. } { E }` is `move |x| { E }`, where the result is `impl Fn(A) -> R`."""
        ts = self.body or []
        if ts[:2] != [word("move"), BAR] or BAR not in ts[2:]:
            return
        j = ts.index(BAR, 2)
        k = end(self.result, 3) if starts(self.result, 0, "-> impl Fn(") else 0
        given = [x for x in type_split(self.result[4 : k - 1], P[","]) if x] if k else []
        names, parts = [], [x for x in type_split(ts[2:j], P[","]) if x]
        for n, x in enumerate(parts):
            if x[0][0] != "id" or len(x) > 1 and (len(parts) != len(given) or x[1:] != [P[":"], *given[n]]):
                raise Differs(f"the closure of `{self.name}` has a type that is not the one of its signature: {show(x)}")
            names += [x[0], P[","]]
        m = j + 1
        if ts_at(ts, m) == P["->"]:
            m = find(ts, (*CONTRACT, P["{"]), m)
            if not k or ts[j + 1 : m] != self.result[k:]:
                raise Differs(f"the closure of `{self.name}` has a result that is not the one of its signature: {show(ts[j + 1 : m])}")
            while rattle and ts[m] in CONTRACT:
                clause = next((n for n in (m + 1, m + 2) if of_contract(ts, n, True)), 0)
                if not clause:
                    raise Differs(f"a contract of a closure of `{self.name}` is not understood: {show(ts[m:m + 6])}")
                m = end(ts, clause)
        inner = ts[m:]
        if inner[:1] == [P["{"]] and end(inner, 0) == len(inner):
            inner = inner[1:-1]
        elif m != j + 1:
            raise Differs(f"the closure of `{self.name}` is not understood: {show(ts[: j + 1])}")
        self.body = [*ts[:2], *names[:-1], BAR, P["{"], *inner, P["}"]]

    def argument(self, rattle, ts, i):  # rule 65
        """`v.m(|x: A| -> R ensures { .. } { E })` is `v.m(|x| { E })`, and `|&x| E` is `|x| E` with `*x` in place of `x`."""
        m = ts_at(ts, i + 1)
        if not m or m[1] not in TAKES or ts_at(ts, i + 2) != P["("]:
            return None
        c, stop = i + 3, end(ts, i + 2) - 1
        if m[1] in ("map_or", "fold"):
            c = find(ts, (P[","],), c) + 1
        moves = ts_at(ts, c) == word("move")  # In the two texts.
        c += moves
        if ts_at(ts, c) != BAR or BAR not in ts[c + 1 : stop]:
            return None
        d = ts.index(BAR, c + 1)
        parts, k = [x for x in type_split(ts[c + 1 : d], P[","]) if x], d + 1
        if stop > k and ts[stop - 1] == P[","]:
            stop -= 1
        if rattle and ts[k] == P["->"]:
            at = i - 5 if i > 4 and ts[i - 4 : i] == toks(".iter()") else i - 1
            v = ts_at(ts, at)
            bound = [n for n in bindings(self.body) if v in n]
            array = [word("let"), v, P["="], P["["]]
            array = [n for n in range(len(self.body)) if self.body[n : n + 4] == array]
            typed = [t for p, t in self.params if p == v] if not bound else [n for n in bound if len(bound) == 1 and self.typed(n, v)]
            if at != i - 1 and TAKES[m[1]] and len(bound) == len(array) == 1 and all(len(x) == 1 for x in parts):
                typed = [self.body[array[0] + 3 : end(self.body, array[0] + 3)]]  # `.iter()` of an array gives no other `m`.
            old = m[1] != "fold" and ts_at(ts, at - 1) not in (P["."], P["::"], P["&"], ("p", "*")) and len(typed) == 1 and word("_") not in typed[0]
            old |= self.of_range(ts, i) or self.of_bools(ts, i) and all(x[1:] in ([], toks(": bool")) for x in parts)
            of_real = m[1] == "fold" and ts[d + 1 : k + 2] == toks("-> Real") and [x[1:] for x in parts if len(x) > 1] == [toks(": Real")] and len(parts[0]) == 3
            if of_real and not self.receiver(ts, i):  # rule 115
                self.folds.append(ts[i + 3 : c - moves - 1])
            elif not old and not self.receiver(ts, i):
                raise Differs(f"no type in `{self.name}` shows what `{m[1]}` gives to its closure")
            k = find(ts, (*CONTRACT, P["{"]), k)
            self.heads.append([m, P["("], *ts[c - moves : k]])
            result = ts[d + 2 : k]
            while ts[k] in CONTRACT:
                clause = next((n for n in (k + 1, k + 2) if of_contract(ts, n, True)), 0)
                if not clause:
                    raise Differs(f"a contract of a closure of `{self.name}` is not understood: {show(ts[k:k + 6])}")
                k = end(ts, clause)
            if ts[k] != P["{"] or end(ts, k) != stop or any(self.colon(x) is None for x in parts if len(x) > 1):
                raise Differs(f"a closure of `{self.name}` is not understood: {show(ts[c:d + 1])}")
            if TAKES[m[1]] and result != [word(TAKES[m[1]])]:
                raise Differs(f"the closure of `{m[1]}` in `{self.name}` must give `{TAKES[m[1]]}`")
            body = ts[k + 1 : stop - 1]
            guess = [t for n, t in enumerate(body) if of_use(body, n) and not of_index(body, n) or guessed(body, n) and not typed_cast(body, n) or t == ("p", "?")]
            if guess and not TAKES[m[1]]:
                self.guesses.append((self.heads[-1], guess[:1], []))
            parts = [x if len(x) == 1 else x[: self.colon(x)] for x in parts]
        else:
            body = ts[k:stop]
            if body[:1] == [P["{"]] and end(body, 0) == len(body):
                body = body[1:-1]
        names = []
        for x in parts:
            if rattle and len(x) == 1 and x[0][0] == "id" and starts(body, 0, "let &") and body[3:5] == [P["="], x[0]] and ts_at(body, 5) == P[";"]:  # rule 181
                own, rest = body[2], body[6:]
                if own[0] == "id" and own != word("mut") and (own == x[0] or x[0] not in rest) and [own] not in [y for y in parts if y is not x]:
                    names, body = [*names, P["&"], own, P[","]], rest
                    continue
            if len(x) == 1 and x[0][0] == "id" and self.always_read(x[0], body):
                body = [t for n, t in enumerate(body) if not (t == ("p", "*") and ts_at(body, n + 1) == x[0])]
                x = [P["&"], *x]
            names += [*x, P[","]]
        made = [BAR, *names[:-1], BAR, P["{"], *scan(body, functools.partial(self.stated, rattle)), P["}"]]
        pattern = self.closure_pattern([P["("], *made], 1) if rattle else None  # Rule 84, for a closure with a contract.
        return [*ts[i:c], *(pattern[0] if pattern else made)], stop

    @staticmethod
    def of_bools(ts, i):  # rule 157
        """Whether `[true, false].into_iter()` is before `i`."""
        k = next((k for k in range(i) if ts[k] == P["["] and end(ts, k) == i - 4), None) if starts(ts, i - 4, ".into_iter()") else None
        array = [] if k is None else ts[k + 1 : i - 5]
        return bool(array) and {*array} <= {word("true"), word("false"), P[","]} and (k == 0 or ts[k - 1][0] == "p" and ts[k - 1] not in (P[")"], P["]"], P["}"], ("p", "?")))

    def of_range(self, ts, i):  # rule 181
        """Whether `(a..b)` is before `i`, and the names in it show its type."""
        k = next((k for k in range(i) if ts[k] == P["("] and end(ts, k) == i), None) if ts_at(ts, i - 1) == P[")"] else None
        parts = [] if k is None or has_operand(ts, k) else split(ts[k + 1 : i - 1], ("p", ".."))
        body = self.body if ts is not self.body else in_scope(ts, i)
        known = [bool(x) and self.decided(x, (), body) for x in parts]
        return len(parts) == 2 and any(known) and all(y or len(x) == 1 and x[0][0] == "i" for x, y in zip(parts, known))

    def receiver(self, ts, i):  # rule 90
        """Whether the text shows the type of the value before `.m(..)` at `i`: no literal and no `collect` decides it."""
        body = self.body if ts is not self.body else in_scope(ts, i)
        if starts(ts, i - 5, ".nth(") and ts[i - 2][0] == "i" and ts[i - 1] == P[")"]:  # It takes a `usize`, and gives an `Option` of an item.
            i -= 5
        while ts_at(ts, i - 1) == P[")"] and ts_at(ts, i - 2) == P["("] and ts_at(ts, i - 4) == P["."] and ts[i - 3][1] in ADAPTS:
            i -= 4
        k = next((k for k in range(i) if ts[k] == P["("] and end(ts, k) == i), 0) if ts_at(ts, i - 1) == P[")"] else 0
        if k and ts[k - 1][0] == "id" and ts[k - 1] not in KEYWORDS and ts[k - 1][1] not in GUESSED and ts_at(ts, k - 2) not in (P["."], P["::"], ("p", "!")):
            self.calls.append(ts[k - 1])  # The signature gives the type.
            return True
        if i > 4 and starts(ts, i - 5, "self.") and ts[i - 2 : i] == toks("()") and ts[i - 3][1] not in GUESSED:  # The signature gives the type.
            return True
        if ts_at(ts, i - 1) == P["]"]:
            j = next((j for j in range(i - 1) if ts[j] == P["["] and end(ts, j) == i), None)
            fine = j is not None and not has_operand(ts, j)
            return fine and self.decided(ts[j + 1 : i - 1], (), body)
        j = i - 1
        while ts_at(ts, j - 1) == P["."] and ts_at(ts, j)[0] == "id" and j > 1:
            j -= 2
        fine = ts_at(ts, j) is not None and ts[j][0] == "id" and (j == i - 1 or ts[j] == word("self"))
        return fine and ts_at(ts, j - 1) not in (P["."], P["::"], P["&"], ("p", "*")) and (ts[j] == word("self") or self.known_type(ts[j], (), body))

    def known_type(self, name, seen, body):
        """Whether a parameter `name`, or its one `let`, has a type that no literal decides."""
        found = [n for n in bindings(body) if name in n]
        if not found:
            return name in [p for p, t in self.params if word("impl") not in t]
        head = [t for t in found[0] if t != word("mut")]
        if len(found) != 1 or name in seen or name in [p for p, _ in self.params] or head[:1] != [word("let")]:
            return False
        k = end(head, 1) if ts_at(head, 1) in CLOSE else 2
        if ts_at(head, k) == P[":"]:
            return word("_") not in head[k:]
        at = [n for n in range(len(body)) if body[n : n + len(found[0])] == found[0]]
        if head != [word("let"), name] or len(at) != 1:
            return False
        value = body[at[0] + len(found[0]) + 1 : find(body, (P[";"],), at[0])]
        return self.decided(value, (*seen, name), body)

    def decided(self, ts, seen, body):
        """Whether `ts` has no literal, no closure and no function that can take its type from its use."""
        for n, t in enumerate(ts):
            of_range = t[0] == "i" and ts_at(ts, n + 1) == ("p", "..") and ts_at(ts, n + 2)[0] == "local"
            after = [ts_at(ts, n - 1)] == [P["."]]
            index = of_index(ts, n)
            whole = ts_at(ts, n - 1) == P["("] and ts_at(ts, n - 2) in OF_WHOLE and ts_at(ts, n - 3) == P["."] and ts_at(ts, n + 1) == P[")"]  # rule 181
            if t[0] == "i" and not (of_range or after or index or whole) or t in (BAR, ("p", "||"), P["{"], P["::"]) or t[0] == "id" and t[1] in GUESSED:
                return False
            if t[0] == "id" and not after and t != word("self") and not self.known_type(t, seen, body):
                return False
        return True

    @staticmethod
    def colon(part):
        """The place of the `:` before the type of a parameter."""
        k = end(part, 0) if part[0] in CLOSE else 1 + (part[0] == P["&"])
        return k if ts_at(part, k) == P[":"] else None

    @staticmethod
    def typed(head, name):
        """Whether the part `let name: T` of [`bindings`] has a type."""
        head = [t for t in head if t != word("mut")]
        return head[:3] == [word("let"), name, P[":"]]

    @staticmethod
    def always_read(x, body):
        """Whether each `x` in `body` is `*x` as a whole operand."""
        at = [n for n, t in enumerate(body) if t == x]
        ends = {None, P[")"], P["]"], P["}"], P[","], P[";"], *(("p", c) for c in ("==", "!=", "<", "<=", ">", ">=", "&&", "||"))}
        fine = all(ts_at(body, n - 1) == ("p", "*") and has_prefix(body, n) and ts_at(body, n + 1) in ends for n in at)
        return bool(at) and fine and not any(x in n for n in bindings(body))

    def constants(self, rattle):  # rule 37
        """Takes out each `const N: T = i;` at the start of the body, and puts the integer in place of `N`."""
        while self.body and self.body[0] in (word("const"), word("static")):
            if not rattle and starts(self.body, 1, "{ assert!("):  # rule 108
                j, k = end(self.body, 1), end(self.body, 4)
                if self.body[k:j] in (toks("}"), toks("; }")) and ts_at(self.body, j) == P[";"]:
                    self.body = self.body[j + 1 :]
                    continue
            if not rattle and starts(self.body, 2, ": core::ops::Range<u64> ="):
                self.range()
                continue
            c = self.body[:7]
            fine = len(c) == 7 and c[1][0] == "id" and c[2] == P[":"] and c[4] == P["="] and c[5][0] == "i" and c[6] == P[";"]
            fine = fine and c[0] == word("const") and c[3][1] in WHOLE and c[5][1] <= WHOLE[c[3][1]]
            stop = find(self.body, (P[";"],), 0)
            value = self.body[3:stop]
            short = len(str(c[1][1])) == 1 and any(c[1] in x[:2] for x in (*self.types, *type_names(self.block)))  # `T` can be a type.
            if c[1][0] != "id" or c[2] != P[":"] or not re.fullmatch(r"[A-Z][A-Z0-9_]*", str(c[1][1])) or short or item_words(value):
                raise Differs(f"the body of `{self.name}` has a constant that no rule covers: {show(c)}")
            name, self.body = c[1], self.body[stop + 1 :]
            near = [t for i, t in enumerate(self.body) if ts_at(self.body, i - 1) in (P["."], P["::"]) or ts_at(self.body, i + 1) == P["::"]]
            if name in self.local or name in near or any(name in last_arm(x) and last_arm(x) != [name] for x in (self.bound(), *bindings(self.body))):
                raise Differs(f"`{self.name}` gives another meaning to `{name[1]}`")
            if not fine:  # rule 50
                self.kept.append([c[0], ("local", c[1][1]), P[":"], *value])
            # `N =>` cannot bind `N`.
            self.local[name] = ("k", c[5][1], c[3][1]) if fine else ("local", c[1][1])
            self.body = [self.local.get(t, t) for t in self.body]

    def nested(self, rattle):  # rule 51
        """Puts the text without contracts in place of each function in the body, with `fn` as a token that is not an item."""
        ts, out, i = self.body or [], [], 0
        while i < len(ts):
            j = i
            while ts_at(ts, i - 1) in (None, P["{"], P["}"], P[";"]) and ts[j] == P["#"] and ts_at(ts, j + 1) == P["["]:
                j = end(ts, j + 1)
            j += ts_at(ts, j) == word("const") and ts_at(ts, j + 1) == word("fn")
            if ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]) or ts_at(ts, j) != word("fn"):
                out.append(ts[i])
                i += 1
                continue
            k = find(ts, (P["{"],), j)
            while rattle and of_contract(ts, k, True):
                k = find(ts, (P["{"],), end(ts, k))
            k = end(ts, k)
            (item,) = items_from(ts, i, k, rattle, "", True) or [None]
            if item is None or item.odd or rattle and not item.total:
                raise Differs(f"the function `{ts[j + 1][1]}` in `{self.name}` is not `#[total]`, or has an attribute that no rule covers")
            f = Generic(item, rattle)
            self.heads, self.guesses, f.heads = [*self.heads, *f.heads], [*self.guesses, *f.guesses], []
            self.inner |= {ts[j + 1], *f.inner, *(x[x[0] == word("const")] for x in f.types)}
            self.inside |= {*f.bound(), *f.inside}
            f.patterns = []
            if not rattle:
                f.first_pattern()
            for at, pattern, start in f.pending:  # rule 66, in the two texts
                if f.body[: len(start)] != start or f.params[at][0][0] == "pattern":
                    raise Differs(f"the first `let` of `{f.name}` is not understood")
                f.params[at] = (("pattern", show(pattern)), f.params[at][1])
                f.body = f.body[len(start) :]
            made, n = f.plain(), len(f.start)
            out += [*(("p", t[1]) for t in made[: n - 1]), *made[n - 1 :]]
            i = k
        self.body = out if self.body is not None else None

    def range(self):  # rule 47
        """Takes out `const N: core::ops::Range<u64> = A..B;`, and puts `(A..B)` in place of `N` in `N.contains(..)`."""
        name, stop = self.body[1], find(self.body, (P[";"],), 0)
        value, rest = self.body[12:stop], self.body[stop + 1 :]
        ends = split(value, ("p", ".."))
        fine = len(ends) == 2 and all(power(x, 0) and x[power(x, 0)[1] :] == toks(".to_bits()") for x in ends)
        if not fine or name[0] != "id" or not re.fullmatch(r"[A-Z][A-Z0-9_]+", name[1]) or name in self.local:
            raise Differs(f"the body of `{self.name}` has a constant that no rule covers: {show(self.body[: stop + 1])}")
        uses = [i for i, t in enumerate(rest) if t == name]
        if not uses or name in self.bound() or not all(
            starts(rest, i + 1, ".contains(") and ts_at(rest, i - 1) == BAR for i in uses
        ):
            raise Differs(f"`{self.name}` uses `{name[1]}` in a form that no rule covers")
        self.local[name] = None  # The name of an item cannot be this one, and [`plain`] refuses the text.
        self.body = sum(([P["("], *value, P[")"]] if t == name else [t] for t in rest), [])

    def every(self):
        """All tokens apart from the name, with a `;` after each part: `bool` and `!` of two parts are not a macro."""
        parts = [self.block, *self.types, *self.patterns, *(x for p, t in self.params for x in ([p], t)), self.result, *self.where, *self.kept, self.body or []]
        return sum(([*x, P[";"]] for x in parts), [])

    def plain(self):
        """The text again, without what [`Generic`] takes out."""

        def listed(parts):
            return sum(([P[","], *x] for x in parts), [])[1:]

        if self.heads or self.local or self.kept or self.patterns:
            raise Differs(f"the text of `{self.name}` has a form that no rule covers here")
        ts = [*self.start]
        if self.types:
            ts += [("p", "<"), *listed(self.types), ("p", ">")]
        ts += [P["("], *listed([t if p == word("self") else [*(toks(p[1]) if p[0] == "pattern" else [p]), P[":"], *t] for p, t in self.params]), P[")"], *self.result]
        if self.where:
            ts += [word("where"), *listed(self.where)]
        return [*ts, P["{"], *self.body, P["}"]] if self.body is not None else [*ts, P[";"]]


LINTS = {
    word(x)
    for x in ("cast_possible_truncation", "cast_possible_wrap", "cast_precision_loss", "cast_sign_loss", "indexing_slicing")
    + ("manual_clamp", "too_many_arguments", "too_many_lines")
}


def lints(ts, i):  # rule 30
    """`#[allow(clippy::a, clippy::b)] let` is `let`, where `a` and `b` are of [`LINTS`]. `for`, `if`, `match` and `(` are like `let`."""
    if ts[i] != P["#"] or ts_at(ts, i + 1) != P["["]:
        return None
    j = end(ts, i + 1)
    names = [x for x in split(ts[i + 4 : j - 2], P[","]) if x]
    if len(names) > 1 and names[-1][:2] == toks("reason =") and [t[0] for t in names[-1][2:]] == ["s"]:
        names.pop()
    fine = ts[i + 2] in (word("allow"), word("expect")) and ts[i + 3] == P["("] and end(ts, i + 3) == j - 1
    fine = fine and names and ts_at(ts, j) in (*map(word, ("let", "for", "if", "match")), P["("]) and ts_at(ts, i - 1) in (None, P["{"], P["}"], P[";"])
    if not fine or any(len(n) != 3 or n[:2] != toks("clippy::") or n[2] not in LINTS for n in names):
        return None
    return [], j


# The modules of `std` that are those of `core`.
OF_CORE = {word(x) for x in ("array", "cell", "cmp", "convert", "iter", "marker", "mem", "ops", "option", "result")}


def of_core(ts, i):  # rule 52
    if ts[i] != word("std") or ts_at(ts, i + 1) != P["::"] or ts_at(ts, i + 2) not in OF_CORE or ts_at(ts, i - 1) in (P["."], P["::"]):
        return None
    return [word("core")], i + 1


@functools.lru_cache(maxsize=1)
def crates():
    """The crates of Rattle that the generic units compare."""
    return {module(path).split("::")[0] for u in ALL if u.generic for path in u.rattle.values()} - {"crate"}


OF_FMATH = {"fmath_dd"}  # rule 210: the crates for a module of `fmath` that the body of a Rattle function can have in a `use`.


def of_item(unit, file, ts, i):  # rule 55
    """The place of the name of the item, the place after the path, and the full name of the path that starts at `i`."""
    if ts_at(ts, i + 1) != P["::"] or ts_at(ts, i - 1) in (P["."], P["::"]) or ts[i][0] != "id":
        return None
    names, j = [ts[i][1]], i + 1
    while ts_at(ts, j) == P["::"] and ts_at(ts, j + 1) and ts[j + 1][0] == "id":
        names.append(ts[j + 1][1])
        j += 2
    if file in unit.rattle:
        if names[0] in found_in(unit, file):
            return None
        if names[0] in OF_FMATH and len(names) == 2:  # rule 210
            return i + 2, j, "::".join(names)
        if names[0].startswith("fmath_") and len(names) == 2:
            return i, j, "::".join(names)
        first = next((n for n, x in enumerate(names) if x[0].isupper()), len(names) - 1)
        return (i + 2 * first, j, "::".join(names)) if first and names[0] in crates() else None  # rule 77
    own, by = module(unit.rust[file]).split("::")[0], 0
    other = own in OTHER_CRATES  # The file is not of `scx-num`.
    if names[0] != "fmath" and names[0] in crates() and unit.imports.get(file, {}).get(names[0]) == "crate":
        names, by = ["crate", *names], 2  # `use crate::m;`
    home = module(unit.rust[file]).split("::")[1:-1]
    if home and len(names) == 2 and not names[1][0].isupper() and unit.imports.get(file, {}).get(names[0]) == "super" and not any(names[0] in found_in(unit, f) for f in unit.rattle):
        names, by = ["crate", *home, *names], 2 * len(home) + 2  # `use super::m;`
    base = names[0] == "scx_base" != own and not {"scx_base"} & {*found_in(unit, file), *(x.name for x in items(unit.text[file], False, unit.generic))}  # rule 77
    if names[0] != "crate" and not (other and names[0] == "scx_num") and not base or len(names) < 3:
        return None
    first = next((n for n, x in enumerate(names) if x[0].isupper()), len(names) - 1)
    if other and not base:
        names[0] = own if names[0] == "crate" else "crate"
    if first < 2:
        return None
    fmath = names[:first] == ["crate", "fmath"]
    return i + 2 * (first - fmath) - by, j, "::".join(names)


def of_f64(unit, file, ts, i):  # rule 57
    """`MaybeNan::new(f64::from_bits(fmath_x::f(E, ..).to_bits()))` is `fmath_x::f(A, ..)`, where each `E` is `f64::from_bits(A.to_bits())`, or an integer literal `A`."""

    def inside(ts):
        """`A` of `f64::from_bits(A.to_bits())`, without the parentheses around all of `A`."""
        if ts[-2:] == toks(",)"):
            ts = [*ts[:-2], ts[-1]]
        if not starts(ts, 0, "f64::from_bits(") or end(ts, 3) != len(ts) or ts[-5:] != toks(".to_bits())"):
            return None
        a = ts[4:-5]
        return a[1:-1] if a[:1] == [P["("]] and end(a, 0) == len(a) and P[","] not in split_all(a[1:-1]) else a

    if not starts(ts, i, "MaybeNan::new(") or ts_at(ts, i - 1) in (P["."], P["::"]):
        return None
    j = end(ts, i + 3)
    call = inside(ts[i + 4 : j - 1])
    if not call or not of_item(unit, file, call, 0) or ts_at(call, 3) != P["("] or end(call, 3) != len(call):
        return None
    parts = [x if len(x) == 1 and x[0][0] == "i" else inside(x) for x in split(call[4:-1], P[","])]
    if not all(parts):
        return None
    given = sum(([*scan(x, functools.partial(of_f64, unit, file)), P[","]] for x in parts), [])[:-1]
    return [*call[:4], *given, P[")"]], j


def of_fmath(unit, file, paths, own, ts, i):  # rule 86
    """`f(..)` is `fmath_x::f(..)`, where the text of `f` in `fixed` only gives its arguments to `fmath_x::f`."""
    if starts(ts, i, "crate::fmath::") and "fmath" in unit.rattle and ts_at(ts, i - 1) != P["::"]:  # The module of this crate.
        file, i = "fmath", i + 4
    f = ts_at(ts, i)
    if not f or f[0] != "id" or ts_at(ts, i + 1) != P["("] or f not in paths:
        return None
    if file != "fmath" and ts_at(ts, i - 1) in (P["."], P["::"], word("fn")) or f in own and ts[max(i - 3, 0) : i] != [word("let"), f, P["="]]:
        return None
    text = toks(unit.fixed.get((file, f[1]), ""))
    text = [t for n, t in enumerate(text) if n not in last_commas(text)]
    if text[:3] != [word("fn"), f, P["("]]:
        return None
    k = end(text, 2)
    params = [x for x in split(text[3 : k - 1], P[","]) if x]
    whole = [len(x) == 3 and x[2][1] in WHOLE for x in params]  # An integer needs no conversion.
    path = next((t for t in text if t[0] == "id" and t[1].startswith("fmath_")), word("?"))
    given = ", ".join(x[0][1] if w else f"f64::from_bits({x[0][1]}.to_bits())" for x, w in zip(params, whole))
    call = f"{path[1]}::{f[1]}({given})"
    one_, two = "MaybeNan::new(f64::from_bits(", ".to_bits()))"
    args = ", ".join(f"{x[0][1]}: {x[2][1] if w else 'Real'}" for x, w in zip(params, whole))
    for result, body in (
        ("Real", f"{one_}{call}{two}"),
        ("Real", f"Real::new({call})"),
        ("(Real, Real)", f"let (a, b) = {call}; ({one_}a{two}, {one_}b{two})"),
    ):
        want = toks(f"fn {f[1]}({args}) -> {result} {{ {body} }}")
        if len(want) == len(text) and renamed(want, text, k):
            return [path, P["::"], f], i + 1
    made = re.fullmatch(r"fn \w+ \( x : Real , y : Real \) -> Real \{ (\w+) :: new \( x , y \) \. (\w+) \( \) \}", show(text))
    if not made or not unit.vectors:
        return None
    whole = {n: one(unit, unit.vectors, "fn", f"{made[1]}::{n}") for n in ("new", made[2])}
    texts = [x.ts[x.ts.index(P["{"]) :] for x in whole.values()]
    paths = {y for x, y in LINKED if y.startswith("fmath_") and y.endswith(f"::{f[1]}") and x.startswith("crate::fmath::")}
    linked_too = all(any(x == f"{module(unit.rust[unit.vectors])}::{made[1]}::{n}" for x, _ in LINKED) for n in whole)
    if texts != [toks("{ Self { x, y } }"), toks(f"{{ crate::fmath::{f[1]}(self.x, self.y) }}")] or len(paths) != 1 or not linked_too:
        return None
    return [word(paths.pop().split("::")[0]), P["::"], f], i + 1


CALL_FAILED = toks(
    "fn call_failed<E: EvalError>(operation: &'static str, e: E) -> SolveError<E>"
    " { if e.passes_through() { SolveError::Eval(e) } else { SolveError::CallFailed { operation, cause: e } } }"
)


def failed_call(ts, i):  # rule 93
    """`|e| call_failed(OP, e)` is `SolveError::call(OP)`, and `call_failed(OP, x)` is `SolveError::call(OP)(x)`."""
    at = i + 3 if starts(ts, i, "|e|") else i
    if not starts(ts, at, "call_failed(") or ts_at(ts, i - 1) in (P["."], P["::"], word("fn")):
        return None
    j = end(ts, at + 1)
    parts = [x for x in split(ts[at + 2 : j - 1], P[","]) if x]
    if len(parts) != 2 or len(parts[0]) != 1 or parts[0][0][0] not in ("id", "local"):
        return None
    made = [*toks("SolveError::call("), *parts[0], P[")"]]
    if at == i:
        return ([*made, P["("], *parts[1], P[")"]], j) if ts_at(ts, i - 1) != ("p", "|") else None
    return (made, j) if parts[1] == [word("e")] and parts[0] != [word("e")] and ts_at(ts, i - 1) == P["("] and ts_at(ts, j) == P[")"] else None


# The types of rule 94, with what the value `S { f }` does.
LENT = {
    "&mut *f": "impl<'f, E, F> FnMut<(Real,)> for {S}<'f, F> where F: FnMut<(Real,), Output = Result<(Real, Real), E>> + Unconditional,"
    " {{ type Output = Result<(Real, Real), E>; fn call_mut(&mut self, t: (Real,)) -> Result<(Real, Real), E> {{ (self.f)(t.0) }} }}",
    "|t| f(t).map(|(v, _)| { v })": "impl<'f, E, F> FnMut<(Real,)> for {S}<'f, F>"
    " where F: FnMut<(Real,), Output = Result<(Real, Real), E>> + Unconditional,"
    " {{ type Output = Result<Real, E>; fn call_mut(&mut self, t: (Real,)) -> Result<Real, E> {{ (self.f)(t.0).map(|(v, _)| {{ v }}) }} }}",
}


def lent(unit, file, ts, i):  # rule 94
    """`S { f }` of a type of `rattle_only` is the closure that `S` stands for."""
    name = ts[i][1]
    given = next((x for x in ("{ f }", "{ f: &mut *f }") if starts(ts, i + 1, x)), None)
    if (file, name) not in unit.rattle_only or not given or ts_at(ts, i - 1) != P["("] or ts_at(ts, i + 1 + len(toks(given))) != P[","]:
        return None
    texts = [toks(unit.rattle_only.get((file, n), "")) for n in (name, f"<{name}<'f, F> as FnMut<(f64,)>>")]
    for made, text in LENT.items():
        if texts == [toks(f"struct {name}<'f, F> {{ f: &'f mut F }}"), [word("f64") if t == word("Real") else t for t in toks(text.format(S=name))]]:
            return toks(made), i + 1 + len(toks(given))
    return None


def renamed(want, text, k):
    """Whether the texts are the same, but for the names of the two parts of a pair."""
    names = {}
    if starts(text, k + 7, "let (") and starts(want, k + 7, "let ("):
        names = {want[k + 9]: text[k + 9], want[k + 11]: text[k + 11]}
    return [names.get(t, t) if n > k else t for n, t in enumerate(want)] == text and len(set(names.values())) == len(names)


def turbofish(unit, file, rust_file, ts, i):  # rule 97
    """`f::<f64>(.., 0.0, ..)` is `f(.., 0.0, ..)`, where the argument with the type parameter `T` of `f` is a literal, and Rust has no `f32`."""
    if ts[i][0] != "id" or ts_at(ts, i + 1) != P["::"] or not (starts(ts, i + 2, "<f64>(") or starts(ts, i + 2, "<Real>(")):
        return None
    if ts_at(ts, i - 1) in (P["."], P["::"]) or re.search(r"\bf32\b", unit.text[rust_file]):
        return None
    every = [x for f in unit.others for x in items(unit.text[f], True, True) if (x.kind, x.name) == ("fn", ts[i][1])]
    full = {f"{module(unit.others[f])}::{ts[i][1]}" for f in unit.others}
    if len(every) != 1 or found_in(unit, file).get(ts[i][1]) not in full:
        return None
    f = Generic(every[0], True)
    if len(f.types) != 1:
        return None
    args = [x for x in split(ts[i + 6 : end(ts, i + 5) - 1], P[","]) if x]
    fine = len(args) == len(f.params) and any(t == f.types[0][:1] and len(x) == 1 and x[0][0] == "f" for (_, t), x in zip(f.params, args))
    return ([ts[i]], i + 5) if fine else None


def one_size(ts, i):  # rule 62
    """`let n = size_of::<T>(); let n = if n == 0 { 1 } else { n };` with `size_of::<T>()` in place of the first `n`."""
    if ts[i] != word("let") or not starts(ts, i + 2, "= size_of::<") or (ts_at(ts, i + 1) or "?")[0] != "id":
        return None
    n, size = ts[i + 1], ts[i + 3 : i + 10]
    if size[3][0] != "id" or size[4:] != toks(">()"):
        return None
    head = [word("let"), n, P["="]]
    want = [*head, *size, P[";"], *head, word("if"), n, *toks("== 0 { 1 } else {"), n, *toks("};")]
    if ts[i : i + len(want)] != want:
        return None
    return [*head, word("if"), *size, *toks("== 0 { 1 } else {"), *size, *toks("};")], i + len(want)


def folded(f, ts):  # rule 63
    """The body `v.iter().fold(i, |a, &x| E)` as `let mut a = i; for &x in v { a = E; } a`."""
    if not starts(ts, 1, ".iter().fold(") or ts[0][0] != "id" or end(ts, 7) != len(ts):
        return ts
    v, parts = ts[0], [x for x in split(ts[8:-1], BAR)]
    kinds = [t for p, t in f.params if p == v]
    slice_ = len(kinds) == 1 and kinds[0][:2] == toks("&[") and end(kinds[0], 1) == len(kinds[0]) and P[";"] not in split_all(kinds[0][2:-1])
    if not slice_ or len(parts) != 3 or len(parts[0]) != 2 or parts[0][0][0] != "i" or parts[0][1] != P[","]:
        return ts
    names, value = parts[1], parts[2][: -1 if parts[2][-1:] == [P[","]] else None]
    if len(names) != 4 or names[1:3] != toks(", &") or names[0][0] != "id" or names[3][0] != "id" or len({v, names[0], names[3]}) != 3:
        return ts
    if value[:1] == [P["{"]] and end(value, 0) == len(value):
        value = value[1:-1]
    if not value or {P[","], P[";"]} & set(split_all(value)) or {word("return"), ("p", "?")} & set(value):
        return ts
    a, x = names[0], names[3]
    return [*toks("let mut"), a, P["="], parts[0][0], *toks("; for &"), x, word("in"), v, P["{"], a, P["="], *value, *toks("; }"), a]


def two_loops(f, body, ts, i):  # rule 105
    """`for p in v.iter().flat_map(|l| E) { B }` as `for l in v { for p in E { B } }`."""
    if ts[i] != word("for"):
        return None
    k = find(ts, (word("in"),), i)
    v, l = ts_at(ts, k + 1), ts_at(ts, k + 10)
    if not v or not starts(ts, k + 2, ".iter().flat_map(|") or ts_at(ts, k + 11) != BAR or l[0] != "id":
        return None
    j = end(ts, k + 8)
    value, pattern = ts[k + 12 : j - 1], ts[i + 1 : k]
    kinds = [t for p, t in f.params if p == v]
    slice_ = len(kinds) == 1 and kinds[0][:2] == toks("&[") and end(kinds[0], 1) == len(kinds[0]) and P[";"] not in split_all(kinds[0][2:-1])
    if not slice_ or any(v in x for x in bindings(body)) or ts_at(ts, j) != P["{"] or not value or P["{"] in value or P[","] in split_all(value):
        return None
    inner = ts[j : end(ts, j)]
    leaves = {word("return"), ("p", "?")} & set(value) or word("break") in inner or any(str(t[1]).startswith("'") for t in inner)
    if leaves or l in inner or l in pattern or l == v:
        return None
    return [ts[i], l, word("in"), v, P["{"], ts[i], *pattern, word("in"), *value, *inner, P["}"]], end(ts, j)


def split_all(ts):
    """The tokens of `ts` outside all brackets."""
    out, i = [], 0
    while i < len(ts):
        out.append(ts[i])
        i = end(ts, i) if ts[i] in CLOSE else i + 1
    return out


def without_path(unit, file, ts, i):  # rule 55
    found = of_item(unit, file, ts, i)
    if not found:
        return None
    fmath = file in unit.rattle and ts[i][1].startswith("fmath_") and ts[i][1] not in OF_FMATH
    return [*([word("fmath"), P["::"], ts[i + 2]] if fmath else ts[found[0] : found[1]])], found[1]


BEFORE = {("p", k) for k in ("=", "(", ",", "+", "-", "*", "/", "{", ";", "[", "<", "==", "<=", "&&", "||")} | KEYWORDS  # Before a `(` that is not the one of a call.


def shifts(ts, i):  # rule 207
    """`(1u64 << n) as f64` is its value."""
    found = shifted(ts, i) if ts_at(ts, i - 1) in BEFORE else None
    return ([("f", found[0])], found[1]) if found else None


def powers(ts, i):  # rule 23
    """`pow2(n)` is its value, and `pow2(n).to_bits()` is an integer."""
    found = power(ts, i) if ts_at(ts, i - 1) not in (P["."], P["::"]) else None
    if not found:
        return None
    if starts(ts, found[1], ".to_bits()"):
        return [("k", found[0], "u64")], found[1] + 4
    return [("f", found[0])], found[1]


def between(ts, i):  # rules 31 and 32
    """The test of a range `A..B`, where `A` and `B` are values."""
    before = ts_at(ts, i - 1)
    if ts[i] != P["("] or before and (before[0] == "id" and before not in KEYWORDS or before in (P[")"], P["]"], ("p", ">"))):
        return None
    if ts_at(ts, i + 2) != ("p", "..") or ts_at(ts, i + 4) != P[")"] or not starts(ts, i + 5, ".contains(&"):
        return None
    a, b, j = ts[i + 1], ts[i + 3], end(ts, i + 7)
    x = ts[i + 9 : j - 1]
    le, lt = ("p", "<="), ("p", "<")
    if a[0] == b[0] == "i" and [t[0] for t in x] == ["p", "id", "p", "id", "p"]:
        if (x[0], x[2], x[4]) == (P["("], ("p", "+"), P[")"]):
            return [P["("], a, le, *x[1:4], P["&&"], *x[1:4], lt, b, P[")"]], j
    if (a[0], a[2:], b[0], b[2:]) == ("k", ("u64",), "k", ("u64",)) and before == ("p", "|") and ts_at(ts, j) == P[";"]:
        if x[:1] and x[0][0] == "id" and x[1:] == toks(".abs().to_bits()"):
            bits_ = word("bits")
            return [*toks("{ let bits ="), *x, *toks("; "), a, le, bits_, P["&&"], bits_, lt, b, P["}"]], j
    return None


def cast(unit, file, ts, i):  # rule 33
    """`let n: u64 = FloatCast::cast(f(..));` is `let n = f(..) as u64;`, where `f` gives a `Real`."""
    if ts[i] != word("let") or not starts(ts, i + 2, ": u64 = FloatCast::cast("):
        return None
    j = end(ts, i + 8)
    f = ts[i + 9]
    if ts[i + 1][0] != "id" or ts[i + 10] != P["("] or end(ts, i + 10) != j - 1 or ts_at(ts, j) != P[";"]:
        return None
    if (file, f[1]) not in unit.functions or Generic(one(unit, file, "fn", f[1]), True).result != toks("-> Real"):
        return None
    if any(f in names for names in bindings(ts)):
        return None
    return [*ts[i : i + 2], P["="], *ts[i + 9 : j - 1], *toks("as u64")], j


def whole_casts(f, body, ts, i):  # rule 36
    """The two casts between `f64` and `i64`, in the body of the Rattle function `f`."""
    floats = [p for p, t in f.params if t == [word("Real")]]

    def once(name, form):
        """Whether the only binding of `name` is `let name` and then `form`."""
        found = [n for n in range(len(body)) if body[n] == word("let") and ts_at(body, n + 1) == name]
        bound = sum(name in x for x in bindings(body))
        return bound == len(found) == 1 and name not in f.bound() and form(body[found[0] + 2 :])

    def product(ts):
        return len(ts) > 4 and ts[0] == P["="] and ts[1] in floats and ts[2] == ("p", "*") and ts[3] in floats and ts[4] == P[";"]

    def integer(ts):
        return starts(ts, 0, ": i64 = FloatCast::cast(") and once(ts[7], product) and starts(ts, 8, ");")

    if ts[i] == word("let") and once(ts_at(ts, i + 1), integer) and integer(ts[i + 2 :]):
        return [*ts[i : i + 2], P["="], ts[i + 9], *toks("as i64")], i + 11
    if starts(ts, i, "<i64 as FloatCast<f64>>::cast(") and ts[i + 11 : i + 12] == [P[")"]] and once(ts[i + 10], integer):
        after = ts_at(ts, i + 12)
        if ts_at(ts, i - 1) == P["("] and after == ("p", "=="):
            return [ts[i + 10], *toks("as f64")], i + 12
    return None


ANY = ("cast", "?")  # The type of `FloatCast::cast(E)`: [`aligned`] takes the one of the Rust text.


def whole_operand(ts):
    """Whether `ts` is one operand for `as`: a name, a literal, a call or parentheses, with fields and methods after it."""
    outside = split_all(ts)
    return bool(ts) and all(t[0] in "ifk" or t in (P["."], P["::"], P["("], P["["]) or t[0] == "id" and t not in KEYWORDS for t in outside)


def as_type(ts, i, j, value, to):
    """`value as to` in place of `ts[i:j]`, with the parentheses that it needs."""
    out = [*(value if whole_operand(value) else [P["("], *value, P[")"]]), word("as"), to]
    after = ts_at(ts, j)
    return [P["("], *out, P[")"]] if after in (P["."], ("p", "?"), ("p", "<"), ("p", "<<")) or has_prefix(ts, i) else out


def loose(ts):
    """The names whose type can come from their use: `let n = 5;` and `for n in 0..5`, and what the body makes of these names only."""
    out, count = set(), -1
    while count != len(out):
        count = len(out)
        for i, t in enumerate(ts):
            if t not in (word("let"), word("for")):
                continue
            stop = P["="] if t == word("let") else word("in")
            j = find(ts, (stop, P[";"]), i)
            if ts_at(ts, j) != stop or P[":"] in ts[i:j]:
                continue
            value = ts[j + 1 : find(ts, (P[";"], P["{"]), j + 1)]
            if not [x for x in value if x[0] == "id" and x not in out]:
                out |= {x for x in ts[i + 1 : j] if x[0] == "id" and x not in KEYWORDS}
    return out


def casts(free, bare, ts, i):  # rule 79
    """`<S as FloatCast<T>>::cast(E)` is `E as T`. `bare`: also `FloatCast::cast(E)`."""
    start, to, k = i, None, i
    if ts[i] == word("let"):
        n = i + 1 + (ts_at(ts, i + 1) == word("mut"))
        if ts_at(ts, n + 1) != P[":"] or not starts(ts, n + 3, "= FloatCast::cast("):
            return None
        start, to, k = n + 4, ts[n + 2], n + 7
        j = end(ts, k)
        if ts_at(ts, j) != P[";"]:
            return None
    elif ts_at(ts, i - 1) in (P["."], P["::"]):
        return None
    elif ts[i] == ("p", "<") and starts(ts, i + 2, "as FloatCast<") and starts(ts, i + 6, ">>::cast("):
        if ts[i + 1][1] not in {*WHOLE, "f64"}:
            return None
        to, k = ts[i + 5], i + 9
    elif starts(ts, i, "FloatCast::<") and starts(ts, i + 4, ">::cast("):
        to, k = ts[i + 3], i + 7
    elif bare and starts(ts, i, "FloatCast::cast("):
        to, k = ANY, i + 3
    else:
        return None
    j = end(ts, k)
    value = scan(ts[k + 1 : j - 1], functools.partial(casts, free, bare))
    names = [t for n, t in enumerate(value) if t[0] == "id" and t not in KEYWORDS]
    if not names or set(names) & free or P[","] in split_all(value) or to != ANY and to[1] not in {*WHOLE, "f64"}:
        return None
    made = as_type(ts, start, j, value, to)
    return ([*ts[i:n + 1], P["="], *made] if ts[i] == word("let") else made), j


def from_whole(ts, i):  # rule 79
    """`f64::from(E)` is `E as f64`."""
    if not starts(ts, i, "f64::from(") or ts_at(ts, i - 1) in (P["."], P["::"], ("p", "<")):
        return None
    j = end(ts, i + 3)
    value = scan(ts[i + 4 : j - 1], from_whole)
    if P[","] in split_all(value) or not value:
        return None
    return as_type(ts, i, j, value, word("f64")), j


def bare_cast(ts, i):  # rule 79
    """`a / (x as T)` is `a / x as T`: `as` binds more tightly than each operator of two operands."""
    before = ts_at(ts, i - 1)
    if ts[i] != P["("] or has_prefix(ts, i) or before and (before[0] in "ifk" or before[0] == "id" and before not in KEYWORDS):
        return None
    j = end(ts, i)
    if before in (P[")"], P["]"], ("p", ">"), ("p", ">>"), ("p", "!")) or ts_at(ts, j) in (P["."], P["("], P["["], ("p", "?"), ("p", "<"), ("p", "<<")):
        return None
    value, to = ts[i + 1 : j - 3], ts[j - 2]
    if ts[j - 3] != word("as") or to[0] != "id" or not (to == ANY or to[1] in {*WHOLE, "f64"}) or not whole_operand(value):
        return None
    return ts[i + 1 : j - 1], j


def aligned(rust, rattle):  # rule 79
    """`rattle` with the type of the Rust text for each `FloatCast::cast(E)` that has no type."""
    out = list(rattle)
    for k, t in enumerate(out):
        if t == ANY and out[:k] == rust[:k] and ts_at(rust, k) and rust[k][0] == "id" and rust[k][1] in {*WHOLE, "f64"}:
            out[k] = rust[k]
    return out


def shape(v):  # rule 80
    """The type of a float literal, or of an array of values with one such type; else `None`."""
    if len(v) == 1:
        return [word("f64")] if v[0][0] == "f" else None
    if v[:1] != [P["["]] or end(v, 0) != len(v):
        return None
    of = split(v[1:-1], P[";"])
    if len(of) == 2:
        items_, count = of[:1], of[1]
    else:
        items_ = split(v[1:-1], P[","])
        items_ = items_[:-1] if items_[-1] == [] else items_
        count = [("i", len(items_))]
    kinds = [shape(x) for x in items_]
    if not kinds or len(count) != 1 or count[0][0] != "i" or None in kinds or any(x != kinds[0] for x in kinds):
        return None
    return [P["["], *kinds[0], P[";"], *count, P["]"]]


def of_literals(ts, i):  # rule 80
    """`let x: f64 = 0.0;` is `let x = 0.0;`, also for an array of such literals."""
    n = i + 1 + (ts_at(ts, i + 1) == word("mut"))
    if ts[i] != word("let") or ts_at(ts, n + 1) != P[":"] or ts_at(ts, n)[0] != "id":
        return None
    j = find(ts, (P["="], P[";"]), n)
    k = find(ts, (P[";"],), j)
    kind, value = ts[n + 2 : j], ts[j + 1 : k]
    if ts_at(ts, j) != P["="] or ts_at(ts, k) != P[";"] or not kind or not value or shape(value) != kind:
        return None
    return ts[i : n + 1], j


def of_next(ts, i):  # rule 110
    """`let mut l = X; for p in I { let Some(q) = l.next() else { break }; B }` is `for (p, q) in I.zip(X) { B }`."""
    if not starts(ts, i, "let mut") or ts_at(ts, i + 3) != P["="] or ts[i + 2][0] != "id" or ts.count(ts[i + 2]) != 2:
        return None
    name, j = ts[i + 2], find(ts, (P[";"],), i)
    if ts_at(ts, j + 1) != word("for"):
        return None
    m = find(ts, (word("in"),), j + 1)
    k = find(ts, (P["{"],), m)
    given, over = ts[i + 4 : j], ts[m + 1 : k]
    if not starts(ts, k + 1, "let Some(") or any(t in (BAR, ("p", "||"), ("p", "?"), ("p", "!"), P["{"]) for t in (*given, *over)):
        return None
    n = end(ts, k + 3)
    rest = [P["="], name, *toks(".next() else { break")]
    if ts[n : n + len(rest)] != rest or over[-4:] not in (toks(".iter()"), toks(".iter_mut()")):
        return None
    n += len(rest)
    n += ts_at(ts, n) == P[";"]
    if ts[n : n + 2] != toks("};"):
        return None
    if len(given) == 5 and given[1:] == toks(".into_iter()"):
        given = given[:1]
    pattern = [P["("], *ts[j + 2 : m], P[","], *ts[k + 4 : end(ts, k + 3) - 1], P[")"]]
    return [word("for"), *pattern, word("in"), *over, *toks(".zip("), *given, *toks(") {")], n + 2


def of_and_then(ts, i):  # rule 131
    """`if let Some(p) = *o { if let Some(l) = v.get_mut(p) { B } }` is `if let Some(l) = o.and_then(|p| v.get_mut(p)) { B }`."""
    if not starts(ts, i, "if let Some(") or len(ts) < i + 25:
        return None
    p, o, l, v = ts[i + 4], ts[i + 8], ts[i + 14], ts[i + 17]
    head = [*toks("if let Some("), p, *toks(") = *"), o, *toks("{ if let Some("), l, *toks(") ="), v, *toks(".get_mut("), p, *toks(") {")]
    if ts[i : i + len(head)] != head or any(t[0] != "id" for t in (p, o, l, v)) or p in (o, l, v):
        return None
    k = i + len(head) - 1
    n = end(ts, k)
    if ts_at(ts, n) != P["}"] or ts_at(ts, n + 1) == word("else") or p in ts[k:n]:
        return None
    return [*toks("if let Some("), l, *toks(") ="), o, *toks(".and_then(|"), p, BAR, v, *toks(".get_mut("), p, *toks(")) {")], k + 1, n


def of_flatten(ts, i):  # rule 133
    """`if let Some(c) = v.get(p) { for x in c { B } }` is `for x in v.get(p).into_iter().flatten() { B }`."""
    if not starts(ts, i, "if let Some(") or len(ts) < i + 18:
        return None
    c, v, p = ts[i + 4], ts[i + 7], ts[i + 11]
    head = [*toks("if let Some("), c, *toks(") ="), v, *toks(".get("), p, *toks(") { for")]
    j = i + len(head)
    if ts[i:j] != head or any(t[0] != "id" for t in (c, v, p)) or ts_at(ts, i - 1) == word("else"):
        return None
    m = find(ts, (word("in"),), j)
    if ts[m + 1 : m + 3] != [c, P["{"]]:
        return None
    n = end(ts, m + 2)
    if ts_at(ts, n) != P["}"] or ts_at(ts, n + 1) == word("else") or c in ts[m + 2 : n] or {c, v, p} & {*ts[j:m]}:
        return None
    return [word("for"), *ts[j : m + 1], v, *toks(".get("), p, *toks(").into_iter().flatten() {")], m + 3, n


def of_arms(ts, i):  # rule 134
    """`= match E { Some(i) => v.get_mut(i), None => None } {` is `= E.and_then(|i| v.get_mut(i)) {` after `if let Some(x)`."""
    if not starts(ts, i, "= match") or i < 6 or ts[i - 6 : i - 3] != toks("if let Some") or ts[i - 3] != P["("] or ts[i - 1] != P[")"]:
        return None
    j = i + 2
    n = end(ts, j) if ts_at(ts, j) == P["("] else j + 1 if ts_at(ts, j) and ts[j][0] == "id" else None
    while n and ts_at(ts, n) == P["."] and ts_at(ts, n + 1) and ts[n + 1][0] == "id":
        n = end(ts, n + 2) if ts_at(ts, n + 2) == P["("] else n + 2
    if not n or not starts(ts, n, "{ Some(") or ts_at(ts, end(ts, n)) != P["{"]:
        return None
    k, name = end(ts, n), ts[n + 3]
    arm = ts[n + 4 : k - 1]
    m = find(arm, (P[","],), 0)
    v, call = arm[2 : m - 5], [*toks(".get_mut("), name, P[")"]]
    if arm[:2] != [P[")"], ("p", "=>")] or arm[m - 5 : m] != call or arm[m:] not in (toks(", None => None"), toks(", None => None,")):
        return None
    if name[0] != "id" or not v or not all(t == P["."] if x % 2 else t[0] == "id" for x, t in enumerate(v)) or len(v) % 2 == 0 or name in v:
        return None
    return [P["="], *ts[j:n], *toks(".and_then("), BAR, name, BAR, *v, *call, P[")"]], k


def of_chain(ts, i):  # rule 135
    """`if c { if let P = E { B } }` is `if c && let P = E { B }`."""
    if ts[i] != word("if") or ts_at(ts, i + 1) in (None, word("let")) or ts_at(ts, i - 1) == word("else"):
        return None
    k = next((x for x in range(i, len(ts)) if ts[x] == P["{"]), len(ts))
    marks = (P["."], *(("p", x) for x in ("<", "<=", ">", ">=", "==", "!=", "&&")))
    if not starts(ts, k, "{ if let") or not all(t in marks or t[0] == "i" or t[0] == "id" and t not in (*KEYWORDS, *toks("break continue loop unsafe")) for t in ts[i + 1 : k]):
        return None
    m = k + 1
    while m < len(ts) and ts[m] != P["{"]:
        if ts[m] in (("p", "||"), ("p", "&&"), word("match"), BAR):
            return None
        m = end(ts, m) if ts[m] in (P["("], P["["]) else m + 1
    if m == len(ts):
        return None
    n = end(ts, m)
    if ts_at(ts, n) != P["}"] or ts_at(ts, n + 1) == word("else"):
        return None
    return [*ts[i:k], ("p", "&&"), *ts[k + 2 : m + 1]], m + 1, n


def nested_ifs(ts):  # rules 131, 133 and 135
    """`ts` with [`of_and_then`], [`of_flatten`] and [`of_chain`] at each place. The rules also take out the last `}` of the first `if`."""
    i = 0
    while i < len(ts):
        if hit := of_and_then(ts, i) or of_flatten(ts, i) or of_chain(ts, i):
            new, k, n = hit
            ts = [*ts[:i], *new, *ts[k:n], *ts[n + 1 :]]
        i += 1
    return ts


def of_counter(ts, i):  # rule 132
    """`let mut at = None; let mut n = 0; for x in v.iter_mut() { B; n += 1; } let at = at.unwrap_or(v.len());` has `enumerate`."""
    if not starts(ts, i, "let mut") or len(ts) < i + 12:
        return None
    at, n = ts[i + 2], ts[i + 8]
    head = [*toks("let mut"), at, *toks("= None; let mut"), n, *toks("= 0; for")]
    j = i + len(head)
    if ts[i:j] != head:
        return None
    m = find(ts, (word("in"),), j)
    v = ts_at(ts, m + 1)
    if not v or any(t[0] != "id" for t in (at, n, v)) or len({at, n, v}) != 3 or ts.count(n) != 3:
        return None
    k = find(ts, (P["{"],), m)
    if ts[m + 1 : k] not in ([v, *toks(".iter()")], [v, *toks(".iter_mut()")]) or ts_at(ts, k) != P["{"]:
        return None
    e = end(ts, k)
    body, last = ts[k + 1 : e - 1], [n, *toks("+= 1;")]
    text = body[: -len(last)]
    use = [at, *toks("= Some("), n, *toks(");")]
    after = [word("let"), at, P["="], at, *toks(".unwrap_or("), v, *toks(".len());")]
    if body[-len(last) :] != last or text[-1:] not in ([P[";"]], [P["}"]]) or word("continue") in text or ts[e : e + len(after)] != after:
        return None
    if text.count(at) != 1 or at in ts[j:k] or v in text or not any(text[x : x + len(use)] == use for x in range(len(text))):
        return None
    if (x := ts_at(text, text.index(at) - 1)) not in (P["{"], P["}"], P[";"]):
        return None
    return [*ts[i : i + 6], word("for"), P["("], n, P[","], *ts[j:m], P[")"], *ts[m:k], *toks(".enumerate() {"), *text, P["}"]], e


def is_kind(t):
    """Whether `t` is the text of a type with only `f64`, `bool`, `Vec`, tuples, slices and arrays."""
    if len(t) == 1:
        return t[0] in (word("f64"), word("bool"))
    if t[:2] == toks("Vec<"):
        return angles(t, 1) == len(t) and is_kind(t[2:-1])
    if not t or t[0] not in (P["("], P["["]) or end(t, 0) != len(t):
        return False
    if t[0] == P["("]:
        return all(is_kind(x) for x in type_split(t[1:-1], P[","]))
    x = split(t[1:-1], P[";"])
    return is_kind(x[0]) and (len(x) == 1 or len(x) == 2 and len(x[1]) == 1 and x[1][0][0] == "i")


def writes(value, kind):
    """Whether `value` writes each array of the type `kind`, also in the two branches of an `if`, or `vec![E; n]`. The type can decide what a call gives."""
    if P["["] not in kind and word("Vec") not in kind:
        return True
    if kind[0] == word("Vec"):
        parts = split(value[3:-1], P[";"]) if starts(value, 0, "vec![") and end(value, 2) == len(value) else []
        return len(parts) == 2 and shape(parts[0]) == kind[2:-1]
    if kind[0] != P["["] or kind[-2][0] != "i" or kind[-3] != P[";"] or not value:
        return False
    if value[0] == word("if"):
        k = find(value, (P["{"],), 0)
        j = end(value, k)
        return starts(value, j, "else {") and end(value, j + 1) == len(value) and writes(value[k + 1 : j - 1], kind) and writes(value[j + 2 : -1], kind)
    if value[0] != P["["] or end(value, 0) != len(value):
        return False
    if value[-3] == P[";"]:
        return value[-2] == kind[-2] and writes(value[1:-3], kind[1:-3])
    parts = [x for x in split(value[1:-1], P[","]) if x]
    return len(parts) == kind[-2][1] and all(writes(x, kind[1:-3]) for x in parts)


def of_floats(ts, i):  # rule 109
    """`let x: T = E;` is `let x = E;`, where `T` only has `f64`, `bool`, `Vec`, tuples and arrays."""
    n = i + 1 + (ts_at(ts, i + 1) == word("mut"))
    if ts[i] != word("let") or ts_at(ts, n) is None or ts[n][0] != "id" and ts[n] != P["("]:
        return None
    k, n = n, end(ts, n) if ts[n] == P["("] else n + 1
    names = ts[k + 1 : n - 1]  # Those of a tuple pattern.
    if ts_at(ts, n) != P[":"]:
        return None
    j = find(ts, (P["="], P[";"]), n)
    if ts_at(ts, j) != P["="]:
        return None
    kind, value = ts[n + 1 : j], ts[j + 1 : find(ts, (P[";"],), j)]
    marks = [*toks("()[],;<>"), word("f64"), word("bool"), word("Vec")]
    if not all(t in marks or t[0] == "i" for t in kind) or not {word("f64"), word("bool")} & {*kind}:
        return None
    if not is_kind(kind) or any(t in (word("new"), word("with_capacity"), word("None")) or guessed(value, m) for m, t in enumerate(value)):
        return None
    if value and shape(value) not in (None, kind):  # rule 80
        return None
    if names and (kind[0] != P["("] or len(split(kind[1:-1], P[","])) != len(split(names, P[","]))):
        return None
    if any(value[m : m + 2] == toks("[]") for m in range(len(value))) or not writes(value, kind):  # Else the type can decide what `value` is.
        return None
    return ts[i:n], j


MINUS_ZERO = ("f", 1 << 63)


def sums(ts, i):  # rule 81
    """`.fold(-0.0, |s, x| { s + x })`, also with `&x`, and `.sum::<f64>()` are `.sum()`."""
    if starts(ts, i, ".sum::<f64>()"):
        return toks(".sum()"), i + 8
    if not starts(ts, i, ".fold(") or ts_at(ts, i + 3) != MINUS_ZERO:
        return None
    j = end(ts, i + 2)
    rest = ts[i + 4 : j - 1]
    if starts(rest, 3, ": f64"):
        del rest[3:5]
    if ts_at(rest, 4) == P["&"]:
        del rest[4]
    elif starts(rest, 5, ": f64"):
        del rest[5:7]
    if len(rest) < 5 or rest[2][0] != "id" or rest[4][0] != "id" or rest[2] == rest[4]:
        return None
    a, b = rest[2], rest[4]
    return (toks(".sum()"), j) if rest == [P[","], BAR, a, P[","], b, BAR, P["{"], a, ("p", "+"), b, P["}"]] else None


def of_rows(ts, i):  # rule 82
    """`.iter().all(|r| { r.iter().all(|x| E) })` is `.iter().flatten().all(|x| E)`."""
    if not starts(ts, i, ".iter().all(|") or ts_at(ts, i + 9) != BAR or ts_at(ts, i + 10) != P["{"]:
        return None
    r, j = ts[i + 8], end(ts, i + 6)
    if ts[i + 11] != r or not starts(ts, i + 12, ".iter().all(") or end(ts, i + 18) != j - 2 or ts[j - 2] != P["}"]:
        return None
    inner = ts[i + 18 : j - 2]
    return ([*toks(".iter().flatten().all"), *inner], j) if r[0] == "id" and r not in inner else None


def of_folds(ts, i):  # rule 115
    """`.iter().fold(I, |a, r| { r.iter().fold(a, |b, x| E) })` is `.iter().flatten().fold(I, |b, x| E)`, where `I` is a float literal."""
    if not starts(ts, i, ".iter().fold(") or ts_at(ts, i + 7)[0] != "f" or ts[i + 8 : i + 10] != [P[","], BAR]:
        return None
    a, r, j = ts[i + 10], ts[i + 12], end(ts, i + 6)
    if a[0] != "id" or r[0] != "id" or a == r or word("_") in (a, r) or ts[i + 11] != P[","] or ts[i + 13 : i + 15] != [BAR, P["{"]]:
        return None
    if ts[i + 15] != r or not starts(ts, i + 16, ".iter().fold(") or ts[i + 23 : i + 26] != [a, P[","], BAR]:
        return None
    k = end(ts, i + 22)
    b, inner = ts[i + 26], ts[i + 27 : k]
    if ts[k : j + 1][:2] != toks("})") or k + 2 != j or b[0] != "id" or r in (b, *inner) or a != b and a in inner:
        return None
    inner = inner[2:] if starts(inner, 0, ": f64") else inner
    return [*toks(".iter().flatten().fold("), ts[i + 7], P[","], BAR, b, *inner], j


def last_then(ts, i):  # rule 6, in the generic units only at the end of a block
    hit = then(ts, i)
    return hit if hit and ts_at(ts, hit[1]) in (None, P["}"]) else None


def then_flatten(ts, i):  # rule 178
    """`x.then(|| E).flatten()` at the end of a block is `if x { E } else { None }`, where `x` is a name and `E` cannot leave the closure."""
    if ts[i][0] != "id" or ts[i] in KEYWORDS or ts_at(ts, i - 1) not in (None, P[";"], P["{"], P["}"]) or not starts(ts, i + 1, ".then(||"):
        return None
    k = end(ts, i + 3)
    inner = ts[i + 5 : k - 1]
    if not inner or not starts(ts, k, ".flatten()") or ts_at(ts, k + 4) not in (None, P["}"]) or {word("return"), ("p", "?")} & {*inner}:
        return None
    return [word("if"), ts[i], P["{"], *inner, *toks("} else { None }")], k + 4


def bare_closure(ts, i):  # rule 104
    """The argument `|x| { E }` is `|x| E`, where `E` has no `;` and does not start as a statement does."""
    if ts[i] != P["{"] or ts_at(ts, i - 1) not in (BAR, ("p", "||")):
        return None
    start = i - 1 if ts[i - 1] != BAR else next((k for k in range(i - 2, -1, -1) if ts[k] == BAR), 0)
    if ts_at(ts, start - 1) not in (P["("], P[","], word("move")):  # Not the operator `|` or `||`.
        return None
    j = end(ts, i)
    value = ts[i + 1 : j - 1]
    if not value or ts_at(ts, j) not in (P[")"], P[","]) or P[";"] in split_all(value):
        return None
    if value[0] in (P["{"], P["#"], *KEYWORDS, *(word(k) for k in ("for", "while", "loop", "unsafe", "const"))):
        return None
    return scan(value, bare_closure), j


def only_call(ts, i):  # rule 83
    """The argument `|e| { T::f(e) }` is `T::f`."""
    if ts[i] != BAR or ts_at(ts, i + 2) != BAR or ts_at(ts, i - 1) not in (P["("], P[","]):
        return None
    if ts_at(ts, i + 3) != P["{"]:
        k = next((k for k in range(i + 3, len(ts)) if ts[k] != P["::"] and ts[k][0] != "id"), len(ts))
        ts = [*ts[: i + 3], P["{"], *ts[i + 3 : k + 3], P["}"], *ts[k + 3 :]] if ts[k : k + 3] == [P["("], ts[i + 1], P[")"]] else ts
        less = 2
    else:
        less = 0
    if ts_at(ts, i + 3) != P["{"]:
        return None
    j, e = end(ts, i + 3), ts[i + 1]
    path = ts[i + 4 : j - 4]
    fine = len(path) > 2 and len(path) % 2 and all(t == P["::"] if n % 2 else t[0] == "id" for n, t in enumerate(path))
    if not fine or e[0] != "id" or e in path or ts[j - 4 : j] != [P["("], e, P[")"], P["}"]] or ts_at(ts, j) not in (P[")"], P[","]):
        return None
    return path, j - less


def in_core(unit, file, ts, i):  # rule 42
    if ts[i] != word("iter") or ts_at(ts, i + 1) != P["::"] or ts_at(ts, i - 1) in (P["."], P["::"]):
        return None
    return (toks("core::iter"), i + 1) if found_in(unit, file).get("iter") == "core::iter" else None


def empty(unit, file, ts, i):  # rule 39
    if not starts(ts, i + 1, "::default()") or ts_at(ts, i - 1) in (P["."], P["::"]) or unit.structs.get(("lib", ts[i][1])) != file:
        return None
    every = items(unit.text[file], False, True)
    if any(x.name == f"{ts[i][1]}::default" for x in every):
        return None
    for x in every:
        if (x.kind, x.name) == ("struct", ts[i][1]) and x.ts[2:5] == toks("(Vec<") and angles(x.ts, 4) == len(x.ts) - 2:
            if any(word("Default") in toks(odd) for odd in x.odd):
                return [ts[i], *toks("(Vec::new())")], i + 5
    return None


def added_to(unit, file, rattle, ts, i):  # rule 101
    """In Rust, `*a += b;` is `*a += *b;` in `for (a, b) in v.iter_mut().zip(..)`, where `let mut v = [0.0; N];`: `a` is `&mut f64`."""
    if ts[i] != ("p", "*") or ts_at(ts, i - 1) not in (P["{"], P["}"], P[";"]) or ts[i + 2 : i + 4] != toks("+=") or ts_at(ts, i + 5) != P[";"]:
        return None
    a, b = ts[i + 1], ts[i + 4]
    loops = [n for n in range(len(ts)) if ts[n : n + 7] == [word("for"), P["("], a, P[","], b, P[")"], word("in")] and starts(ts, n + 8, ".iter_mut().zip(")]
    if a[0] != "id" or b[0] != "id" or a == b or len(loops) != 1:
        return None
    n = loops[0]
    v, k = ts[n + 7], end(ts, n + 14)
    if ts_at(ts, k) != P["{"] or not k < i < end(ts, k) or word("f32") in lex(unit.text[file], True)[0]:
        return None
    if any({a, b} & set(x) for x in bindings(ts[k : end(ts, k)])):
        return None
    made = [n for n in range(len(ts)) if ts[n : n + 3] == [word("let"), word("mut"), v]]
    if len(made) != 1 or sum(v in x for x in bindings(ts)) != 1 or made[0] > n:
        return None
    m = made[0] + 3
    if ts[m : m + 2] != toks("= [") or ts[m + 2][0] != "f" or ts[m + 3] != P[";"] or ts_at(ts, end(ts, m + 1)) != P[";"]:
        return None
    new = [*ts[i : i + 4], ("p", "*"), b]
    return (new, i + 5) if any(rattle[n : n + 6] == new for n in range(len(rattle))) else None


def without_types(unit, file, a, b):  # rule 35
    """Takes out the types of the parameters of each closure of the Rattle function `b` that has none in the Rust function `a`."""
    mine, theirs = ([(f.body.index(BAR, i), closure(f.body, i) - 1) for i in range(len(f.body)) if closure(f.body, i)] for f in (a, b))
    if len(mine) != len(theirs):
        return  # The bodies are not the same.
    for (i, j), (k, l) in reversed([*zip(mine, theirs)]):
        x, y = split(a.body[i + 1 : j], P[","]), type_split(b.body[k + 1 : l], P[","])
        if any(len(n) != 1 or n[0][0] != "id" for n in x) or all(len(n) == 1 for n in y):
            continue
        head = b.body[k - 2 - (b.body[k - 3] == word("mut")) : l + 1]
        if y != [[*n, *toks(": Real")] for n in x] or not any(h[: len(head)] == head for h in b.heads):
            raise Differs(f"`{show(head)}` has a type that Rust does not have, and that no rule covers")
        body = a.body[j + 1 : find(a.body, (P[";"],), j + 1)]
        for n in x:
            if not any(takes_f64(unit, file, n, body, at) for at in range(len(body))):
                raise Differs(f"nothing in Rust shows that `{n[0][1]}` of `{show(head[:1])}` is an `f64`")
        b.body = [*b.body[: k + 1], *a.body[i + 1 : j], *b.body[l:]]


def takes_f64(unit, file, name, ts, i):
    """Whether a call `S::f(..)` starts at `i`, where `f` of Rust takes the argument `name` as an `f64`."""
    if ts[i][0] != "id" or ts_at(ts, i + 1) != P["::"] or ts_at(ts, i + 3) != P["("] or ts_at(ts, i - 1) in (P["."], P["::"]):
        return False
    arguments = split(ts[i + 4 : end(ts, i + 3) - 1], P[","])
    full = f"{found_in(unit, file).get(ts[i][1])}::{ts[i + 2][1]}"
    for f, path in unit.rust.items():
        if name in arguments and full.startswith(f"{module(path)}::"):
            g = one_of(one(unit, f, "fn", full[len(module(path)) + 2 :]))
            return not g.types and len(g.params) == len(arguments) and g.params[arguments.index(name)][1] == [word("f64")]
    return False


NO_CALL = KEYWORDS | {word(k) for k in ("move", "break", "while", "loop", "for", "as", "mut", "ref", "where", "dyn", "impl", "yield", "box")}


def last_commas(ts):  # rule 71
    """The places of each comma before the `)` of `f(a, b,)`. That of the tuple `(a,)` has an effect."""
    out, opened = set(), []
    for i, t in enumerate(ts):
        if t == P["("]:
            opened.append(i)
        elif t == P[")"] and opened:
            k = opened.pop()
            before = ts[k - 1] if k else (None,)
            if ts[i - 1] == P[","] and i - 1 > k + 1 and before[0] == "id" and before not in NO_CALL:
                out.add(i - 1)
            elif ts[i - 1] == P[","] and len(arguments(ts[k + 1 : i - 1]) or []) > 1:  # rule 154
                out.add(i - 1)
    return out


def generic_text(unit, file, ts, used, body=None):
    """`ts` with the rules for the text of its language. A `body` is the function that has `ts` as its body."""
    rattle = file in unit.rattle
    bare = not any(t[0] == "f" or of_use(ts, n) for n, t in enumerate(ts))  # A literal can decide the type of a cast.
    commas = last_commas(ts)
    ts = scan([t for i, t in enumerate(ts) if i not in commas] if commas else ts, of_core)
    if not rattle and body:
        ts = scan(ts, lints)
        if P["#"] in ts:
            raise Differs("a statement has an attribute, which no rule covers")
        if (file, "pow2") in unit.fixed:
            ts = scan(ts, powers)
        ts = folded(body, ts)
        ts = scan(ts, functools.partial(two_loops, body, ts))
    if rattle:
        ts = scan(ts, functools.partial(of_f64, unit, file))
    ts = scan(values(unit, file, ts, used), functools.partial(without_path, unit, file))
    if not rattle:
        return forms(unit, file, scan(scan(ts, between), in_braces)) if body else ts
    ts = scan(ts, wrappers)
    if not body:
        return ts
    ts = scan(scan(ts, functools.partial(cast, unit, file)), one_size)
    ts = scan(ts, functools.partial(whole_casts, body, ts))
    return forms(unit, file, scan(scan(ts, functools.partial(casts, loose(ts), bare)), in_braces))


def has_f32(unit, file):
    """Whether the Rust file, or for a Rattle file each Rust file of the unit, has the word `f32`: a float literal can then be one."""
    return any(re.search(r"\bf32\b", unit.text[f]) for f in (unit.rust if file in unit.rattle else (file,)))


def forms(unit, file, ts):
    """The rules 79 to 83, and 207, for the body of a function, in the two languages."""
    short = not has_f32(unit, file)
    for rule in (shifts, *[of_literals] * short, from_whole, bare_cast, sums, of_rows, *[of_folds] * short, only_call, last_then, bare_closure, then_flatten, *[of_floats] * short, of_next, of_counter, of_arms):
        ts = scan(ts, rule)
    return nested_ifs(ts)


def same_names(unit, file, rust_file, name, rust, rattle, used, params=(), stars=()):
    """`params` are the parameters of the two functions. In a function, `f` is the parameter `f`, and not the function `f` of the file."""
    own = {p for p, _ in params if p[0] == "id"}
    modules = own & {word(n) for n, full in found_in(unit, rust_file).items() if full in {module(p) for p in unit.rust.values()}}
    for f, rs in ((rust_file, False), (file, True)):
        own &= {word(x.name) for x in items(unit.text[f], rs, True) if x.kind == "fn"}
    own |= modules  # A value without `::` is never a module.
    own |= {*stars}  # rules 155 and 203
    if own:
        before, after = (P["::"], P["."]), (P["::"], ("p", "!"))
        rust, rattle = (
            [word("_") if t in own and ts_at(ts, i - 1) not in before and ts_at(ts, i + 1) not in after else t for i, t in enumerate(ts)]
            for ts in (rust, rattle)
        )
    agree(unit, file, rust_file, name, meaning(unit, rust_file, rust), meaning(unit, file, rattle), used)


def found_in(unit, file):
    """The names of a file, from [`scope`]."""
    rattle = file in unit.rattle or file in unit.others
    names, modules = scope(unit.text[file], {**unit.rust, **unit.others, **unit.rattle}[file], rattle, True)
    return {**modules, **names}


def gives(ts, item):  # rule 102
    """Whether `ts` is `core::iter::Once<T>`, `core::array::IntoIter<T, n>` or `core::iter::Chain<A, B>` of two such types, with `T` = `item`."""
    ts = [x for t in ts for x in ([("p", ">")] * 2 if t == ("p", ">>") else [t])]
    if not starts(ts, 0, "core::iter::") and not starts(ts, 0, "core::array::") or ts_at(ts, 5) != ("p", "<") or ts[-1] != ("p", ">"):
        return False
    parts = [x for x in type_split(ts[6:-1], P[","]) if x]
    name = f"{ts[2][1]}::{ts[4][1]}"
    if name == "iter::Chain":
        return len(parts) == 2 and all(gives(x, item) for x in parts)
    size = parts[1:] if name == "array::IntoIter" else [[("i", 0)]] if name == "iter::Once" and len(parts) == 1 else []
    return parts[:1] == [item] and len(size) == 1 and len(size[0]) == 1 and size[0][0][0] == "i"


def of_signs(unit, file, rust_file, g):  # rule 139
    """`(b.cast_signed() >> 63).cast_unsigned()` is `((b as i64 >> 63) as u64)`, after `let b = x.to_bits();` of an `f64`."""
    ts = g.body
    own = any(x.name.split("::")[-1] == "to_bits" for f in (*unit.rust, file) for x in items(unit.text[f], f == file, True))
    if own or has_f32(unit, file) or has_f32(unit, rust_file):
        return ts

    def rule(ts, i):
        if not (starts(ts, i, "(") and starts(ts, i + 2, ".cast_signed() >>") and starts(ts, i + 8, ").cast_unsigned()")):
            return None
        name, n = ts[i + 1], ts[i + 7]
        made = [k for k in range(len(ts)) if starts(ts, k, "let") and ts_at(ts, k + 1) == name]
        if len(made) != 1 or sum(x.count(name) for x in (g.bound(), *bindings(ts))) != 1 or ts[made[0] + 2] != P["="] or n[0] != "i" or n[1] > 63:
            return None
        stop = find(ts, (P[";"],), made[0])
        if not stop < i or not starts(ts, stop - 4, ".to_bits()"):
            return None
        return [*toks("(("), name, *toks("as i64 >>"), n, *toks(") as u64)")], i + 13

    return scan(ts, rule)


LOW_HALF = toks("fn low_half(key: u128) -> usize { (key % (1 << 64)) as usize }")


def of_low_half(unit, file, ts):  # rule 140
    """`low_half(k)` is `k as usize`, where `usize` has 64 bits and `fixed` has the text of `low_half`."""
    if toks(unit.fixed.get((file, "low_half"), "")) != LOW_HALF or not starts(toks(unit.heads[file]), 0, '#![targets("x86_64-linux")]'):
        return ts
    if any(word("low_half") in x for x in bindings(ts)):
        return ts

    def rule(ts, i):
        fine = starts(ts, i, "low_half(") and ts[i + 2][0] == "id" and starts(ts, i + 3, ")") and ts_at(ts, i - 1) in (P["="], P["{"], P["("], P[","])
        return ([ts[i + 2], *toks("as usize")], i + 4) if fine and ts_at(ts, i + 4) in (P[";"], P["}"], P[")"], P[","]) else None

    return scan(ts, rule)


def chain_end(ts, i):
    """The place after the names, `.`, `::`, calls and indexes at `i`: an operand that no operator around it can divide."""
    if ts_at(ts, i) is None or ts[i][0] != "id" or ts[i] in KEYWORDS and ts[i] != word("self"):
        return i
    k = i + 1
    while k < len(ts):
        if ts[k] in (P["("], P["["]):
            k = end(ts, k)
        elif ts[k] in (P["."], P["::"]) and ts_at(ts, k + 1) and ts[k + 1][0] == "id" and ts[k + 1] not in KEYWORDS:
            k += 2
        else:
            break
    return k


JUMPS = {word(x) for x in ("return", "break", "continue", "loop", "while", "for", "let", "move", "await")} | {("p", "?")}


def loops(ts, result):  # rule 142
    """`E.for_each(|p| C);` is `for p in E { C; }`, the last `E.try_for_each(|p| C)` is a loop with `C?`, and a loop that looks for the first `a != b` is
    `E.all(|p| a == b)`."""

    def rule(ts, i):
        if ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
            return None
        if starts(ts, i, "let mut") and starts(ts, i + 3, "= true; for"):
            flag, p = ts[i + 2], i + 7
            q = next((k for k in range(p, len(ts)) if ts[k] == word("in")), len(ts))
            b = chain_end(ts, q + 1)
            if ts_at(ts, b) != P["{"] or ts_at(ts, b + 1) != word("if"):
                return None
            stop, last = find(ts, (P["{"],), b + 2), end(ts, b)
            test = split(ts[b + 2 : stop], ("p", "!="))
            if ts[stop:last] != [P["{"], flag, *toks("= false; break; } }")] or ts_at(ts, last) != flag or ts_at(ts, last + 1) not in (P["}"], None):
                return None
            if len(test) != 2 or any(chain_end(x, 0) != len(x) for x in test) or flag in ts[p:stop] or JUMPS & {*ts[p:stop]}:
                return None
            return [*ts[q + 1 : b], *toks(".all(|"), *ts[p:q], *toks("| {"), *test[0], ("p", "=="), *test[1], *toks("})")], last + 1
        k = chain_end(ts, i)
        if ts_at(ts, k - 1) != P[")"]:
            return None
        k = next(m for m in range(k - 1, i - 1, -1) if ts[m] == P["("] and end(ts, m) == k)
        name = ts[k - 1][1]
        if name not in ("for_each", "try_for_each") or ts[k - 2] != P["."] or ts[k + 1] != BAR:
            return None
        bar, stop = ts.index(BAR, k + 2), end(ts, k)
        body, rest = ts[bar + 1 : stop - 1], toks(";")
        if body[:1] == [P["{"]] and end(body, 0) == len(body):
            body = body[1:-1]
        if P[":"] in ts[k + 2 : bar] or chain_end(body, 0) != len(body) or JUMPS & {*ts[i:stop]}:
            return None
        if name == "for_each":
            if ts_at(ts, stop) != P[";"]:
                return None
            stop += 1
        elif stop != len(ts) or result[1:3] != toks("ControlFlow<"):
            return None
        else:
            rest = [("p", "?"), P[";"]]
        out = [word("for"), *ts[k + 2 : bar], word("in"), *ts[i : k - 2], P["{"], *body, *rest, P["}"]]
        return out + (toks("ControlFlow::Continue(())") if name == "try_for_each" else []), stop

    return scan(ts, rule)


TRY_FOR_EACH = toks(
    "fn try_for_each<I: Iterator, T>(items: mut I, f: &mut impl FnMut(I::Item) -> ControlFlow<T>) -> ControlFlow<T>"
    " { while let Some(item) = items.next() { if let ControlFlow::Break(stop) = f(item) { return ControlFlow::Break(stop); } } ControlFlow::Continue(()) }"
)
FINDING = {
    "<Finding<'f> as Drop>": toks("impl<'f> Drop for Finding<'f> { fn drop(&mut self); }"),
    "<Finding<'f> as FnMut<(usize, T)>>": toks(
        "impl<'f, T: Copy> FnMut<(usize, T)> for Finding<'f> { type Output = ControlFlow<()>;"
        " fn call_mut(&mut self, x: (usize, T)) -> ControlFlow<()> { self.found.push(x.0); ControlFlow::Continue(()) } }"
    ),
}


def of_visit(unit, file, ts):  # rule 143
    """`try_for_each(E, &mut f)` is `E.try_for_each(&mut f)`, and `Finding { found }` is `|i, _| { found.push(i); ControlFlow::Continue(()) }`."""
    names = found_in(unit, file)
    flow = names.get("ControlFlow") == "core::ops::ControlFlow" and not any(word("ControlFlow") in x for x in bindings(ts) if not Generic.pathed(x, word("ControlFlow")))
    own = [x.ts for x in items(unit.text[file], True, True) if (x.kind, x.name) == ("struct", "Finding")]
    tries = flow and single(toks(unit.fixed.get((file, "try_for_each"), ""))) == single(TRY_FOR_EACH) and not any(word("try_for_each") in x for x in bindings(ts))
    finds = flow and own == [toks("struct Finding<'f> { found: &'f mut Vec<usize>, }")] and all(toks(unit.rattle_only.get((file, n), "")) == x for n, x in FINDING.items())

    def rule(ts, i):
        if finds and starts(ts, i, "Finding { found }") and ts_at(ts, i - 1) in (P[","], P["("]):
            return toks("|i, _| { found.push(i); ControlFlow::Continue(()) }"), i + 4
        if tries and starts(ts, i, "try_for_each(") and ts_at(ts, i - 1) in (P["{"], P["}"], P[";"], P["="]):
            parts, j = [x for x in split(ts[i + 2 : end(ts, i + 1) - 1], P[","]) if x], end(ts, i + 1)
            if len(parts) == 2 and chain_end(parts[0], 0) == len(parts[0]) and parts[0][-1] == P[")"] and starts(parts[1], 0, "&mut") and len(parts[1]) == 3 and parts[1][2][0] == "id":
                return [*parts[0], *toks(".try_for_each("), *parts[1], P[")"]], j
        return None

    return scan(ts, rule)


def last_visit(g):  # rule 143
    """The last `E.try_for_each(f)` of a body is `E.try_for_each(&mut f)`, where `let mut f = |..| ..;` has no `move`: nothing can see `f` after it."""
    ts = g.body
    if not ts or len(ts) < 6 or ts[-1] != P[")"] or ts[-2][0] != "id" or not starts(ts, len(ts) - 5, ".try_for_each("):
        return ts
    made = [k for k in range(len(ts)) if starts(ts, k, "let mut") and ts_at(ts, k + 2) == ts[-2] and starts(ts, k + 3, "= |")]
    alone = sum(x.count(ts[-2]) for x in (g.bound(), *bindings(ts))) == 1
    return [*ts[:-2], *toks("&mut"), *ts[-2:]] if len(made) == 1 and alone else ts


NUMBERS = set("u8 u16 u32 u64 u128 usize i8 i16 i32 i64 i128 isize f64 bool Vec".split())
# Methods of `core` that only read, or that change only the list that the body makes.
READS = set("iter iter_mut zip enumerate rev copied chunks chunks_exact len get first last".split())


def of_numbers(unit, file, name):  # rule 144
    """The fields of a Rust `struct` as (name, type), or None if a type is not a number, or a `Vec` or an array of such types."""
    ts = next(x.ts for x in items(unit.text[file], False, True) if (x.kind, x.name) == ("struct", name))
    if ts[2:3] != [P["{"]]:
        return None
    parts = [x[x[0] == word("pub") :] for x in type_split(ts[3:-1], P[","]) if x]
    if any(len(x) < 3 or x[0][0] != "id" or x[1] != P[":"] or any(t[0] == "id" and t[1] not in NUMBERS or t[0] == "p" and t[1] not in "<>>[;]" for t in x[2:]) for x in parts):
        return None
    return {x[0][1]: x[2:] for x in parts}


# Free functions of Rust whose contract gives the result as a function of the one argument: the full name, and the contract.
ONLY_ITS_NUMBER = {"scx_num::binomial::binomials": "`result.now ≡ specs.binomials n`, where `n` is the argument"}


def of_its_number(unit, file, name, g, i):  # rule 144
    """Whether the body of the Rust function `name` has at `i` a call `f(N)` of a function of `ONLY_ITS_NUMBER` that a unit compares, where `N` is an integer literal."""
    ts, f = g.body, g.body[i][1]
    path = next((x for x in ONLY_ITS_NUMBER if x.replace("scx_num::", "crate::", 1) == found_in(unit, file).get(f)), None)
    if not path or ts_at(ts, i - 1) in (P["."], P["::"]) or word(f) in (*g.bound(), *sum(bindings(ts), [])):
        return False
    if ts_at(ts, i + 1) != P["("] or ts_at(ts, i + 2)[0] != "i" or ts_at(ts, i + 3) != P[")"]:
        return False
    made = {(f"{module(u.rust[a])}::{n}", f"{module(u.rattle[r])}::{n}") for u in ALL for (r, n), a in u.functions.items() if n == f and (r, n) not in u.different and (r, n) not in u.partial}
    copies = [r for (r, n), a in unit.functions.items() if (n, a) == (name, file)]
    return bool(copies) and all((found_in(unit, file)[f], found_in(unit, r).get(f)) in made for r in copies)


def only_reads(unit, file, name, seen=()):  # rule 144
    """Whether the value of the Rust function `S::f(&self)` is only a function of the value of `self`."""
    of, kept = name.split("::")[0], [n for (_, n), f in unit.functions.items() if f == file]
    if name in seen or name not in kept or any(n == name for _, n in unit.partial):
        return False
    g = Generic(one(unit, file, "fn", name), False)
    if g.params != [(word("self"), toks("&self"))] or g.types or g.where or g.kept or g.local:
        return False
    for i, t in enumerate(g.body):
        after, dot = ts_at(g.body, i + 1), ts_at(g.body, i - 1) == P["."]
        if t[0] != "id" or t in NO_CALL and t != word("dyn"):
            continue
        if after in (P["::"], ("p", "!")) or t[1] in ("unsafe", "static", "dyn", "await"):
            return False
        if t[1][0].isupper() and t[1] not in ("Some", "None") and not any(n == t[1] and f == file for (_, n), f in unit.consts.items()):
            return False
        own = starts(g.body, i - 2, "self.") and ts_at(g.body, i - 3) != P["."]
        if after == P["("] and of_its_number(unit, file, name, g, i):
            continue
        if after == P["("] and not (own and only_reads(unit, file, f"{of}::{t[1]}", (*seen, name)) or dot and not own and t[1] in READS or t == word("Some")):
            return False
    return True


def holes(ts, i, text):
    """The names that stand for `_1`, `_2`, .. where `text` is at `i`, or None. The same number stands for the same name."""
    want, out = toks(text), {}
    if i < 0 or len(ts) < i + len(want):
        return None
    for t, u in zip(want, ts[i:]):
        if t[0] == "id" and re.fullmatch(r"_\d", t[1]):
            if u[0] != "id" or u in NO_CALL or out.setdefault(t[1], u) != u:
                return None
        elif t != u:
            return None
    return [out[n] for n in sorted(out)]


def same_place(unit, file, name, g):  # rule 144
    """`let b = if core::ptr::eq(self, o) { Some(a) } else { o.f() };` is `let b = o.f();` at the start of the block of `if let Some(a) = self.f() {`."""
    names, of = [*g.bound(), *sum(bindings(g.body), [])], name.split("::")[0]
    if "core" in found_in(unit, file) or word("core") in names or name.count("::") != 1 or name[0] == "<" or of not in {n for (_, n), f in unit.structs.items() if f == file}:
        return g.body
    first, text = "if let Some(_1) = self._2() {", "let _3 = if core::ptr::eq(self, _4) { Some(_1) } else { _4._2() };"

    def rule(ts, i):
        found = ts[i] == word("let") and holes(ts, i - len(toks(first)), f"{first} {text}")
        if not found:
            return None
        a, f, b, o = found
        if a == o or word("self") in (a, b, o) or g.params[0] != (word("self"), toks("&self")) or (o, toks("&Self")) not in g.params:
            return None
        if any(o in x for x in bindings(ts)) or not of_numbers(unit, file, of) or not only_reads(unit, file, f"{of}::{f[1]}"):
            return None
        return [word("let"), b, P["="], o, P["."], f, *toks("();")], i + len(toks(text))

    return scan(g.body, rule)


def is_open(ts, i, k):
    """Whether the block that has the place `i` also has the later place `k`, or a block in it does."""
    depth = 0
    for t in ts[i:k]:
        depth += (t in CLOSE) - (t in CLOSE.values())
        if depth < 0:
            return False
    return True


def open_end(unit, file, name, rust, g):  # rule 145
    """`debug_assert!(i + x.f.len() <= v.len()); let Some(p) = v.get_mut(i..i + x.f.len()) else {` is `let Some(p) = v.get_mut(i..) else {`."""
    of, text = name.split("::")[0], "debug_assert!(_1 + _2._3.len() <= _4.len()); let Some(_5) = _4.get_mut(_1.._1 + _2._3.len()) else {"
    if not any(holes(g.body, i, text) for i in range(len(g.body))):
        return g.body
    every = [x for f in unit.text for x in items(unit.text[f], f in unit.rattle or f in unit.others, True)]
    traits = {x.name for x in every if x.kind == "trait"}  # A method of a trait of the file can hide the one of `core`.
    own = {x.name.split("::")[-1] for x in every if x.name.startswith("<") or x.name.split("::")[0] in traits} & {"len", "get_mut", "iter_mut", "zip"}
    if own or (file, name) in unit.partial or name.count("::") != 1 or name[0] == "<" or (file, of) not in unit.structs:
        return g.body

    def rule(ts, i):
        found = ts_at(ts, i - 1) in (P["{"], P["}"], P[";"]) and holes(ts, i, text)
        if not found:
            return None
        n, x, f, v, p = found
        row = (of_numbers(unit, unit.structs[file, of], of) or {}).get(f[1], [None])
        out = [*toks("let Some("), p, *toks(") ="), v, *toks(".get_mut("), n, *toks("..) else {")]
        if x == word("self") or (x, toks("&Self")) not in g.params or row[0] not in (word("Vec"), P["["]):
            return None
        made = [k for k, m in binding_spans(ts) if k < i and v in ts[k:m]][-1:]  # The last one, in a block that is open at `i`.
        if not made or not starts(ts, made[0], "let mut") or not starts(ts, made[0] + 3, "= vec![") or not is_open(ts, made[0], i):
            return None
        if not any(rust[k : k + len(out)] == out for k in range(len(rust))) or any(x in y for y in bindings(ts)):
            return None
        used = [p, *toks(".iter_mut().zip(&"), x, P["."], f, P[")"]]
        uses = [k for k, t in enumerate(ts) if t == p]
        if len({n, x, v, p}) != 4 or len(uses) != 2 or ts[uses[1] + 1 : uses[1] + len(used)] != used[1:] or uses[1] < i or ts_at(ts, uses[1] - 1) != word("in"):
            return None
        return out, i + len(toks(text))

    return scan(g.body, rule)


PLAIN_TEXT = toks("fn plain(x: Real) -> f64 { f64::from_bits(x.to_bits()) }")


def of_plain(unit, file, ts):  # rule 146
    """`MaybeNan::new(x.f)` is `x.f`, and `plain(E)` is `E`."""
    names = found_in(unit, file)
    fine = toks(unit.fixed.get((file, "plain"), "")) == PLAIN_TEXT and not any(word("plain") in x for x in bindings(ts))
    if names.get("MaybeNan") != "core::num::MaybeNan" or any(has_f32(unit, f) for f in unit.rust):
        return ts

    def rule(ts, i):
        if starts(ts, i, "Real::new(") and names.get("Real") == f"{module(unit.rattle[file])}::Real" and "type Real = MaybeNan<f64>;" in unit.text[file] and ts_at(ts, i - 1) not in (P["::"], P["."]):
            stop = end(ts, i + 3)
            inner, last = ts[i + 4 : stop - 1], unit.rattle.get(f"rt_{ts[i + 4][1]}")
            if starts(inner, 1, "::") and ts_at(inner, 3) == P["("] and end(inner, 3) == len(inner) and last and names.get(inner[0][1]) == module(last) and ts_at(ts, stop) != P["."]:
                f = [x for x in items(unit.text[f"rt_{inner[0][1]}"], True, True) if (x.kind, x.name) == ("fn", inner[2][1])]
                if len(f) == 1 and Generic(f[0], True).result == toks("-> f64"):
                    return inner, stop
        found = holes(ts, i, "MaybeNan::new(_1._2)")
        if found and ts_at(ts, i - 1) != P["::"] and ts_at(ts, i + 8) != P["."]:
            return ts[i + 4 : i + 7], i + 8
        if not fine or not starts(ts, i, "plain(") or ts_at(ts, i - 1) not in (P[":"], P["("], P[","], P["="]):
            return None
        stop = end(ts, i + 1)
        inner = ts[i + 2 : stop - 1]
        return (inner, stop) if inner and chain_end(inner, 0) == len(inner) and ts_at(ts, stop) in (P[","], P[")"], P["}"], P[";"]) else None

    return scan(ts, rule)


LEAVES = JUMPS - {word("let")}


KEPT = {  # rule 160
    "kept": "fn kept<I>(iter: I, left: usize) -> Kept<I> { Kept { iter, count: 0, left } }",
    "zipped": "fn zipped<A, B: IntoIterator>(left: A, right: B) -> Zipped<A, B::IntoIter> { Zipped { left, right: right.into_iter() } }",
    "Kept": "struct Kept<I> { iter: I, count: usize, left: usize }",
    "Zipped": "struct Zipped<A, B> { left: A, right: B }",
    "<Kept<I> as Iterator>": "impl<T, I: Iterator<Item = T> + Unconditional> Iterator for Kept<I> { type Item = (usize, T);"
    " fn next(&mut self) -> Option<(usize, T)> { if self.left == 0 { return None; } self.left -= 1; let item = self.iter.next()?;"
    " let index = self.count; self.count = index.wrapping_add(1); Some((index, item)) } }",
    "<Zipped<A, B> as Iterator>": "impl<T: Drop + Unconditional, U, A: Iterator<Item = T> + Unconditional, B: Iterator<Item = U> + Unconditional> Iterator for Zipped<A, B>"
    " { type Item = (T, U); fn next(&mut self) -> Option<(T, U)> { let left = self.left.next()?; let right = self.right.next()?; Some((left, right)) } }",
}


def of_kept(unit, file, rust_file, ts):  # rule 160
    """`for p in kept(I, n) {` is `for p in I.enumerate().take(n) {`, and there `zipped(A, B)` is `A.zip(B)`."""
    names, given = found_in(unit, file), {**unit.fixed, **unit.rattle_only}
    homes = [f for f in unit.rattle if all(toks(given.get((f, n), "")) == toks(x) for n, x in KEPT.items())]
    if len(homes) != 1 or any(names.get(n) != f"{module(unit.rattle[homes[0]])}::{n}" for n in ("kept", "zipped")):
        return ts
    if {word("kept"), word("zipped")} & {t for x in bindings(ts) for t in x} or own_steps(unit.text[rust_file]) or own_steps(unit.text[file]):
        return ts

    def sides(ts):
        """The two arguments of the call at the start of `ts`, if it is all of `ts` and the first one ends with a call."""
        parts = split(ts[2:-1], P[","]) if ts_at(ts, 1) == P["("] and end(ts, 1) == len(ts) else []
        return parts if len(parts) == 2 and all(parts) and chain_end(parts[0], 0) == len(parts[0]) else None

    def rule(ts, i):
        if ts[i] != word("in") or ts_at(ts, i + 1) != word("kept") or ts_at(ts, i + 2) != P["("]:
            return None
        stop = end(ts, i + 2)
        found = sides(ts[i + 1 : stop]) if ts_at(ts, stop) == P["{"] else None
        if not found:
            return None
        items_, count = found
        if items_[0] == word("zipped"):
            pair = sides(items_)
            if not pair:
                return None
            items_ = [*pair[0], *toks(".zip("), *pair[1], P[")"]]
        return [ts[i], *items_, *toks(".enumerate().take("), *count, P[")"]], stop

    return scan(ts, rule)


def range_test(ts, i):  # rule 5
    """`(A..=B).contains(&x)` in a generic text, where `(` does not start the arguments of a call."""
    before = ts_at(ts, i - 1)
    if before and (before[0] == "id" and before not in KEYWORDS or before in (P[")"], P["]"], ("p", ">"))):
        return None
    return contains(ts, i)


def in_range(ts, i):  # rule 163
    """`|&x| A <= x && x <= B` as `|x| (A..=B).contains(x)`."""
    x, a, b = ts_at(ts, i + 2), ts_at(ts, i + 5), ts_at(ts, i + 11)
    if ts[i] != BAR or ts_at(ts, i - 1) != P["("] or not b or x[0] != "id" or any(y == x or y[0] not in ("id", "f") or y in KEYWORDS for y in (a, b)):
        return None
    want = [BAR, P["&"], x, *toks("| {"), a, ("p", "<="), x, P["&&"], x, ("p", "<="), b, *toks("})")]
    if ts[i : i + 14] != want:
        return None
    return [BAR, x, *toks("| { ("), a, ("p", "..="), b, *toks(").contains("), x, *toks(") }")], i + 13


def finite_arrays(unit, file, rust_file, rust, ts, i):  # rule 164
    """`.all(|p| p.x.is_finite() && p.y.is_finite())` as `.flat_map(S::to_array).all(f64::is_finite)`."""
    text, call = ".all(|_1| { _1.x.is_finite() && _1.y.is_finite() })", ".flat_map(_1::to_array).all(f64::is_finite)"
    found = holes(ts, i, text)
    for m in range(len(rust) if found else 0):
        of = holes(rust, m, call)
        if of and to_array(unit, rust_file, of[0][1]) and to_array(unit, rust_file, of[0][1]) == to_array(unit, file, of[0][1]):
            return rust[m : m + len(toks(call))], i + len(toks(text))
    return None


def to_array(unit, file, name):
    """The Rust file with the compared type `name` of `file`, if its `to_array` is `[self.x, self.y]`, or None."""
    at = found_in(unit, file).get(name)
    for u in {u.name: u for u in (*ALL, unit)}.values() if at else ():
        for (r, n), f in u.functions.items():
            if n != f"{name}::to_array" or f not in u.rust or r not in u.rattle:
                continue
            text = u.text.get(f) or LOADED.get(u.rust[f], "")
            homes = {f"{module(u.rattle[r])}::{name}"} if file in unit.rattle else {origin(unit, f"{module(u.rust[f])}::{name}")}
            if text and {at, origin(unit, at)} & homes and rust_body(text, n) == toks("[self.x, self.y]"):
                return u.rust[f]
    return None


def rust_body(text, name):
    """The body of a Rust function, or None."""
    return next((Generic(x, False).body for x in items(text, False, True) if (x.kind, x.name) == ("fn", name)), None)


def match_option(rust, ts, i):  # rule 165
    """`match v { Some(x) => F, None => None }` as `v.and_then(|x| F)`."""
    found = holes(ts, i, "= match _1 { Some(_2) =>")
    if not found:
        return None
    k, last = i + 9, end(ts, i + 3)
    stop = chain_end(ts, k)
    tail = ts[stop:last]
    if stop == k or tail not in (toks(", None => None, }"), toks(", None => None }")) or LEAVES & {*ts[k:stop]}:
        return None
    call = [P["="], found[0], *toks(".and_then(|"), found[1], BAR]
    if not any(rust[n : n + len(call)] == call for n in range(len(rust))):
        return None
    return [*call, *ts[k:stop], P[")"]], last


def less_one(ts):  # rule 166
    """The body `ts` without `let m = n - 1;`, where an earlier statement calculates `n - 1`."""
    lets, i, start = [], 0, 0
    while i < len(ts):  # The statements of the body, outside all brackets. A block before a `let` is not part of its statement.
        if ts[i] == word("let"):
            start = i
        i = end(ts, i) if ts[i] in CLOSE else i + 1
        if ts[i - 1] == P[";"] and ts[start] == word("let"):
            lets.append((start, i))
            start = i - 1
    less, bound = toks("- 1"), [t for x in bindings(ts) for t in x]
    stops = {P["{"], BAR, P["&&"], ("p", "||"), ("p", "?")} | LEAVES
    for at, stop in lets:
        found = holes(ts, at, "let _1 = _2 - 1;")
        if not found or stop != at + 7 or any(bound.count(x) != 1 for x in found):
            continue
        m, n = found
        size = next((y for x, y in lets if holes(ts, x, "let _1 = _2.len();") and ts[x + 1] == n and y == x + 9), at)
        known = False
        for x, y in lets:
            value = ts[x:y]
            if size <= x < at and not stops & {*value} and all(value[k - 1] == word("vec") for k, t in enumerate(value) if t == ("p", "!")):
                known |= any(value[k : k + 3] == [n, *less] and value[k - 1] in (P["("], P[","], P["="]) and value[k + 3] in (P[")"], P[","], P[";"]) for k in range(1, len(value)))
        rest = ts[stop:]
        if known and all(ts_at(rest, k - 1) == ("p", "==") and ts_at(rest, k + 1) == P[")"] for k, t in enumerate(rest) if t == m):
            return [*ts[:at], *sum(([n, *less] if t == m else [t] for t in rest), [])]
    return ts


def of_steps(rust, ts, i):  # rule 167
    """`let mut k = 0; while k < v.len() { v[k] = E; k += s; }` as `for x in v.iter_mut().step_by(s) { *x = E; }`."""
    k = ts_at(ts, i + 2)
    if not starts(ts, i, "let mut") or not starts(ts, i + 3, "= 0; while") or ts_at(ts, i + 7) != k or ts_at(ts, i + 8) != ("p", "<"):
        return None
    stop = next((m for m in range(i + 9, len(ts)) if starts(ts, m, ".len() {")), i + 9)
    v = ts[i + 9 : stop]
    if not v or chain_end(v, 0) != len(v) or {P["("], P["["], k} & {*v}:
        return None
    at, last = stop + 4, end(ts, stop + 4)
    size = at + 1 + len(v) + 3
    value, s = ts_at(ts, size + 1), ts_at(ts, last - 3)
    want = [P["{"], *v, P["["], k, P["]"], P["="], value, P[";"], k, *toks("+="), s, P[";"], P["}"]]
    if ts[at:last] != want or value[0] not in ("i", "f") or s[0] != "id" or s in (k, *v) or k in ts[last:]:
        return None
    m = max((m for m in range(i) if ts[m] == word("let")), default=i)
    if ts[m : m + 3] != [word("let"), s, P["="]] or ts[i - 3 : i] != toks("+ 1;") or chain_end(ts, m + 3) != i - 3 or s in ts[m + 3 : i]:
        return None
    for m in range(len(rust)):
        x = ts_at(rust, m + 1)
        loop = [word("for"), x, word("in"), *v, *toks(".iter_mut().step_by("), s, *toks(") { *"), x, P["="], value, *toks("; }")]
        if rust[m : m + len(loop)] == loop and x not in (*v, s):
            return loop, last
    return None


def typed_call(unit, file, f, head, code):  # rule 35
    """Whether `code` is one call of a compared function of the file, which gives the type at the end of `head`."""
    name = code[0] if code and code[0][0] == "id" and ts_at(code, 1) == P["("] and end(code, 1) == len(code) else None
    if not name or (file, name[1]) not in unit.functions or name in f.bound() or any(name in x for x in bindings(f.body or [])):
        return False
    g = Generic(one(unit, file, "fn", name[1]), True)
    return not g.types and g.result[:1] == [P["->"]] and P["->"] in head and word("impl") not in g.result and g.result == head[len(head) - len(g.result) :]


def typed_literal(head, ts, n):  # rule 35
    """Whether the integer literal at `n` is the length in `[v; n]`, or stands in `x + n` or as an arm of `match x {` for a parameter `x` of `head` with a type of whole numbers."""
    if ts_at(ts, n - 1) == P[";"] and ts_at(ts, n + 1) == P["]"]:
        return True
    arm = ts_at(ts, n + 1) == ("p", "=>")  # rule 198
    of = next((k for k in range(n - 1, 1, -1) if ts[k] == P["{"] and end(ts, k) > n), 0) if arm else 0
    x, i = ts_at(ts, of - 1 if arm else n - 2), head.index(BAR) if BAR in head else len(head)
    typed = any(head[k] == x and head[k + 1] == P[":"] and head[k + 2][1] in WHOLE and head[k + 3] in (BAR, P[","]) and head[k - 1] in (BAR, P[","]) for k in range(i + 1, len(head) - 3))
    if arm:
        return typed and of > 1 and ts[of - 2] == word("match") and ts[n - 1] in (P["{"], P["}"], P[","]) and not any(x in names for names in bindings(ts))
    fine = n > 2 and ts[n - 1] in (("p", "+"), P["-"], ("p", "*")) and ts[n - 3] in (P["("], P["["], P[","]) and ts_at(ts, n + 1) in (P[")"], P["]"], P[","])
    return typed and fine and not any(x in names for names in bindings(ts))


def free(ts):
    """The tokens of `ts` that are not the name of a field or a method after a `.`."""
    return {t for i, t in enumerate(ts) if i == 0 or ts[i - 1] != P["."]}


def has_size(unit, rust_file, s):  # rule 171
    """Whether the Rust struct `s` of the unit has a field `f64` or an `enum` with two variants or more: a slice of `s` has less than 2^63 items."""
    all_ = items(unit.text[rust_file], False, True)
    every = [x.ts for x in all_ if (x.kind, x.name) == ("struct", s[1])]
    if len(every) != 1 or P["{"] not in every[0] or s[1] not in {n.split("::")[-1] for f, n in unit.structs if unit.structs[f, n] == rust_file}:
        return False
    kinds = [x[find(x, (P[":"],), 0) + 1 :] for x in split(every[0][find(every[0], (P["{"],), 0) + 1 : -1], P[","]) if P[":"] in x]
    two = [x.name for x in all_ if x.kind == "enum" and not {word("Infallible"), ("p", "!")} & {*x.ts} and len([v for v in split(x.ts[find(x.ts, (P["{"],), 0) + 1 : -1], P[","]) if v]) > 1]
    return any(k == toks("f64") or len(k) == 1 and k[0][1] in two for k in kinds)


def largest_pair(unit, rust_file, f, rust, ts, i):  # rule 171
    m = ts_at(ts, i + 2)
    if not starts(ts, i, "let mut") or ts_at(ts, i + 3) != P["="] or m[0] != "id":
        return None
    stop = next((k for k in range(i + 4, len(ts)) if ts[k] == P[";"]), len(ts))
    first = ts[i + 4 : stop]
    text = "let mut _1 = _2; while let Some((_3, _4)) = _1.split_first() { for _5 in _4.iter() { let _6 ="
    of = holes(ts, stop + 1, text)
    if not of or not first or chain_end(first, 0) != len(first) or len({m, *of}) != 7 or of[1] not in slices(f):
        return None
    r, v, a, n, b, w = of
    if len(slices(f)[v]) != 1 or not has_size(unit, rust_file, slices(f)[v][0]):
        return None
    at = stop + 1 + len(toks(text))
    value = ts[at : chain_end(ts, at)]
    k = at + len(value)
    of = holes(ts, k, "; if _1(&_2, &_3) { _3 = _2; } } _4 = _5; }")
    if not of or of[1:] != [w, m, r, n] or not value or {m, r, n, w} & free(value) or ({BAR, P["{"]} | JUMPS) & {*value, *first} or {m, r} & free(first):
        return None
    last = k + len(toks("; if _1(&_2, &_3) { _3 = _2; } } _4 = _5; }"))
    if r in ts[last:] or of[0] in (m, r, v, a, n, b, w):
        return None
    for s in range(len(rust)):
        p = ts_at(rust, s + 1)
        head = [word("let"), p, P["="], v, *toks(".iter().zip(1..).flat_map(|("), a, P[","], n, *toks(")|"), v, *toks(".iter().skip("), n, *toks(").map(|"), b, BAR, P["{"], *value, *toks("})); let")]
        if rust[s : s + len(head)] != head:
            continue
        j = s + len(head)
        found = holes(rust, j, "_1 = |_2: _3, _4: _3| if _5(&_4, &_2) { _4 } else { _2 }; let _6 = _7.fold(")
        if not found or found[4] != of[0] or found[5] != m or found[6] != p or found[1] == found[3]:
            continue
        to = j + len(toks("_1 = |_2: _3, _4: _3| if _5(&_4, &_2) { _4 } else { _2 }; let _6 = _7.fold("))
        tail = [*first, P[","], found[0], *toks(");")]
        if rust[to : to + len(tail)] == tail and not {p, found[0]} & ({v} | free(first) | free(value) | free(rust[to + len(tail) :])) and rust.count(p) == 2 and p != found[0]:
            return rust[s : to + len(tail)], last
    return None


def pushed(f, rust, ts):  # rule 172
    """The body with `(0..n).map(|j| E).collect()` in place of a loop that pushes each `E`."""
    i = max((k for k in range(len(ts)) if starts(ts, k, "let mut") and starts(ts, k + 3, ": Vec<")), default=None)
    if i is None or rust[-3:] != toks("collect()") or f.result[:1] != [P["->"]]:
        return ts
    c, kind = ts[i + 2], f.result[1:]
    k = i + 4 + len(kind)
    text = "= Vec::with_capacity(_1); for _2 in 0.._1 { _3.push("
    of = holes(ts, k, text) if ts[i + 4 : k] == kind else None
    if not of or of[2] != c or len({*of}) != 3 or c in ts[:i]:
        return ts
    n, j, _ = of
    at = k + len(toks(text))
    value = ts[at : chain_end(ts, at)]
    if ts[at + len(value) :] != [*toks("); }"), c] or not value or value[-1] != P[")"] or {c, P["{"], *JUMPS} & {*value}:
        return ts
    return [*ts[:i], *toks("(0.."), n, *toks(").map(|"), j, BAR, *value, *toks(").collect()")]


def chained(f, ts, i):  # rule 173
    first = "_1.iter().any(|_2|"
    of = holes(ts, i, first)
    if not of or ts_at(ts, i - 1) not in (word("if"), P["("], P["{"], P["="]):
        return None
    a, v = of
    stop = end(ts, i + 7)
    value = ts[i + len(toks(first)) : stop - 1]
    second = holes(ts, stop, "|| _1.iter().any(|_2|")
    if not second:
        return None
    b, r = second
    at = stop + len(toks("|| _1.iter().any(|_2|"))
    brace = ts_at(ts, at) == P["{"]
    want = [r, *toks(".iter().any(|"), v, BAR, *value, P[")"]]
    want = [P["{"], *want, P["}"], P[")"]] if brace else [*want, P[")"]]
    kinds = slices(f)
    if ts[at : at + len(want)] != want or r in (*value, v) or JUMPS & {*value} or a not in kinds or b not in kinds:
        return None
    if kinds[b] != [word("Vec"), ("p", "<"), *kinds[a], ("p", ">")] or ts_at(ts, at + len(want)) not in (P["{"], P[")"], P["}"], P[";"]):
        return None
    return [a, *toks(".iter().chain("), b, *toks(".iter().flatten()).any(|"), v, BAR, *value, P[")"]], at + len(want)


def of_arrays(unit, file, name, whole, ts, i):  # rule 174
    """A loop with one index in three arrays as a loop over `zip`."""
    n = ts_at(ts, i + 5)
    if not starts(ts, i, "for") or n[0] != "local":  # A constant of the `impl`.
        return None
    of = holes([*ts[i : i + 5], word(n[1]), *ts[i + 6 :]], 0, "for _1 in 0.._2 { let _3 = &mut _4[_1]; let (_5, _6) = (&")
    if not of or len({*of}) != 6:
        return None
    k, _, c, v, d, s = of
    at = i + len(toks("for _1 in 0.._2 { let _3 = &mut _4[_1]; let (_5, _6) = (&"))
    w = ts[at : next((m for m in range(at, len(ts)) if ts[m] == P["["]), at)]
    j = at + len(w)
    u = ts_at(ts, j + 4)
    if not w or any(t[0] != "id" if m % 2 == 0 else t != P["."] for m, t in enumerate(w)) or len(w) % 2 == 0 or u[0] != "id":
        return None
    if ts[j : j + 11] != [P["["], k, P["]"], P[","], u, P["["], k, P["]"], P[")"], P[";"], ts_at(ts, j + 10)] or {u, *w} & {k, c, d, s, v}:
        return None
    last = end(ts, i + 6)
    body = ts[j + 10 : last - 1]
    if k in body or len(w) != 3 or w[0] != word("self"):
        return None
    for x in (v, u):
        made = [m for m in range(len(whole)) if starts(whole, m, "let mut") and ts_at(whole, m + 2) == x]
        # A pattern has no `x.` and no `.zip(&x`: there, `bindings` has text that is before the pattern of a `match`.
        seen = [m for ts_ in bindings(whole) for m, t in enumerate(ts_) if t == x and ts_at(ts_, m + 1) != P["."] and not starts(ts_, m - 4, ".zip(&")]
        if len(made) != 1 or len(seen) != 1 or whole[made[0] + 3 : made[0] + 5] != [P["="], P["["]]:
            return None
        stop = end(whole, made[0] + 4)
        if whole[stop - 3 : stop + 1] != [P[";"], n, P["]"], P[";"]] or P[";"] in whole[made[0] + 5 : stop - 3]:
            return None
    own = [x.ts for x in items(unit.text[file], True, True) if (x.kind, x.name) == ("struct", owner_name(name))]
    if len(own) != 1 or P["{"] not in own[0]:
        return None
    owner, all_, n = word(owner_name(name)), toks(unit.text[file]), word(n[1])
    heads = [angles(all_, m + 1) for m, t in enumerate(all_) if t == word("impl") and ts_at(all_, m + 1) == ("p", "<")]
    heads = [m for m in heads if ts_at(all_, m) == owner]
    if own[0][find(own[0], (owner,), 0) + 1 :][:5] != [("p", "<"), word("const"), n, P[":"], word("usize")] or not heads or any(all_[m + 1 : m + 3] != [("p", "<"), n] for m in heads):
        return None
    fields = [x for x in split(own[0][find(own[0], (P["{"],), 0) + 1 : -1], P[","]) if x[-1:] == [P["]"]] and w[2] in x[:3]]
    if len(fields) != 1 or fields[0][-3:] != [P[";"], n, P["]"]] or fields[0][find(fields[0], (P[":"],), 0) + 1] != P["["]:
        return None
    head = [word("for"), *toks("(("), c, P[","], d, *toks("), &"), s, *toks(") in"), v, *toks(".iter_mut().zip(&"), *w, *toks(").zip(&"), u, *toks(") {")]
    return [*head, *body, P["}"]], last


def by_entry(ts, i):  # rule 176
    """`match m.entry(K) { .. }` as `m.entry(K).or_insert_with(|| V)`."""
    at = i + 1
    brace = chain_end(ts, at) if ts[i] == word("match") else 0
    head = "{ Entry::Occupied(_1) => _1.into_mut(), Entry::Vacant(_2) => _2.insert("
    of = holes(ts, brace, head) if brace > at + 4 else None
    if not of or ts[brace - 1] != P[")"]:
        return None
    given, k = ts[at:brace], brace + len(toks(head)) - 1
    call = next((m for m in range(len(given)) if ts_at(given, m) == P["("] and end(given, m) == len(given)), None)
    last = end(ts, k)
    value = ts[k + 1 : last - 1]
    if not call or given[call - 2 : call] != toks(".entry") or not value or {of[1], *LEAVES} & {*value}:
        return None
    stop = last + (ts_at(ts, last) == P[","])
    return ([*given, *toks(".or_insert_with(||"), *value, P[")"]], stop + 1) if ts_at(ts, stop) == P["}"] else None


def root_of_dot(unit, file, ts):  # rule 177
    """`sqrt(v.dot(v))` as `v.dot(v).sqrt()`."""
    full = found_in(unit, file).get("sqrt")
    every, fine = {u.name: u for u in (*ALL, unit)}.values(), False
    for u in every if full else ():
        for (r, n), f in u.functions.items():
            text = (u.text.get(f) or LOADED.get(u.rust.get(f), "")) if n == "sqrt" and r in u.rattle and full == f"{module(u.rattle[r])}::sqrt" else ""
            fine |= bool(text) and rust_body(text, n) == toks("if x <= 0.0 { 0.0 } else { x.sqrt() }")
    if not fine or word("dot") not in ts or any(word("sqrt") in x for x in bindings(ts)):
        return ts
    of = {tuple(toks(x)) for x in ("(self.x * o.x) + (self.y * o.y)", "(self.x * o.x) + (self.y * o.y) + (self.z * o.z)")}
    for u in every:
        for (r, n), f in u.functions.items():
            text = (u.text.get(f) or LOADED.get(u.rust.get(f), "")) if n.endswith("::dot") else ""
            for x in items(text, False, True) if text else ():
                if (x.kind, x.name) == ("fn", n) and (g := Generic(x, False)).result in (toks("-> f64"), toks("-> T")) and tuple(g.body) not in of:
                    return ts

    def rule(ts, i):
        found = holes(ts, i, "sqrt(_1.dot(_1))")
        if not found or ts_at(ts, i - 1) in (P["."], P["::"]):
            return None
        return [found[0], *toks(".dot("), found[0], *toks(").sqrt()")], i + 9

    return scan(ts, rule)


def rust_shape(unit, rust_file, file, name, types, result, used):  # rule 156
    """Whether the last parameter of the Rust function `name` is `fn(A, B) -> R` with these types of Rattle."""
    found = [x for x in items(unit.text[rust_file], False, True) if (x.kind, x.name) == ("fn", name)]
    of = Generic(found[0], False).params[-1][1] if len(found) == 1 and Generic(found[0], False).params else []
    want = [word("fn"), P["("], *sum(([*x, P[","]] for x in types), [])[:-1], P[")"], P["->"], *result]
    return bool(of) and generic_text(unit, rust_file, of, used) == generic_text(unit, file, want, used)


def with_keys(ts):  # rule 168
    """A Rust function without a closure that takes a `&dyn Fn(T) -> R`: its body is in place of each call."""
    head = next((m for m in range(len(ts)) if starts(ts, m, "let") and starts(ts, m + 2, "= |") and starts(ts, m + 5, ": &dyn Fn(")), None)
    if head is None:
        return ts
    g, k, of, result = ts[head + 1], ts[head + 4], ts_at(ts, head + 10), ts_at(ts, head + 13)
    at = head + 15
    if not starts(ts, head + 11, ") ->") or not {of, result} <= {word(x) for x in (*WHOLE, "f64")} or ts_at(ts, at - 1) != BAR or ts_at(ts, at) != P["{"]:
        return ts
    stop = end(ts, at)
    body, rest = ts[at + 1 : stop - 1], ts[stop + 1 :]
    own = {t for x in bindings(body) for t in x if t[0] == "id"}
    free = {t for t in body if t[0] == "id"} - own - KEYWORDS - {k}
    others = [t for x in bindings([*ts[:head], *rest]) for t in x]
    leaves = (JUMPS | {word("let"), word("mut")}) & {*body}
    if ts_at(ts, stop) != P[";"] or P[";"] in split_all(body) or leaves or any(others.count(t) > 1 for t in free) or g in {*ts[:head], *body} or k in own:
        return ts
    near = {word("if"), P["("], P[","], ("p", ">"), ("p", "<")}
    for m, t in enumerate(body):
        if t == k and not (body[m - 1] in near and ts_at(body, m + 1) == P["("] and ts_at(body, m + 2)[0] == "id" and starts(body, m + 3, ")") and ts_at(body, m + 4) in near - {word("if"), P["("]} | {P["{"], P[")"]}):
            return ts

    def call(ts, i):
        if ts[i] != g:
            return None
        x = ts_at(ts, i + 4)
        last = end(ts, i + 1) if ts_at(ts, i + 1) == P["("] else i + 2
        value = ts[i + 6 : last - 1]
        first = value[:1] == [P["-"]]
        fine = starts(ts, i + 1, "(&|") and x and x[0] == "id" and ts_at(ts, i + 5) == BAR and ts[i - 1] == P["="] and ts_at(ts, last) == P[";"]
        if not fine or chain_end(value, first) != len(value) or value[-1] != P[")"] or ({P["{"], BAR, k} | own - {x} | JUMPS) & {*value}:
            raise Differs(f"the call of `{g[1]}` is not understood")
        if any(t == x and (ts_at(value, m - 1) in (P["."], P["::"]) or ts_at(value, m + 1) in (P[":"], P["::"], P["("])) for m, t in enumerate(value)):
            raise Differs(f"the call of `{g[1]}` is not understood")
        return scan(body, lambda ts, m: ([ts[m + 2] if t == x else t for t in value], m + 4) if ts[m] == k else None), last

    return [*ts[:head], *scan(rest, call)]


def by_number(parts, n):  # rules 197 and 198
    """The closure `|q| { match n { 0 => E, 1 => F, _ => G, } }` for the closures `|q| E`, `|q| F`, `|q| G`: (q, its body), or None."""
    q = ts_at(parts[0], 1) if parts else None
    for x in parts:
        value = x[3:]
        if len(parts) < 2 or x[:3] != [BAR, q, BAR] or q[0] != "id" or not value or chain_end(value, 0) != len(value) or q == n:
            return None
        if ({P["{"], P[";"], BAR, ("p", "||"), P["["], ("p", "!")} | JUMPS) & {*value}:
            return None
        for k, t in enumerate(value):  # Each name is `q`, or it is in a path, or it is a field or a method.
            of_path = P["::"] in (ts_at(value, k - 1), ts_at(value, k + 1))
            if t[0] == "id" and (t == q) == (of_path or ts_at(value, k - 1) == P["."]):
                return None
    arms = [[t for z in ([("i", k)] if k + 1 < len(parts) else [word("_")], [("p", "=>")], x[3:], [P[","]]) for t in z] for k, x in enumerate(parts)]
    return q, [*toks("{ match"), n, P["{"], *sum(arms, []), *toks("} }")]


def only_calls(ts, g):
    """Whether each `g` of `ts` is the function of a call `g(..)`, or the argument of `.map(g)`."""
    place = [k for k, t in enumerate(ts) if t == g and ts_at(ts, k - 1) != P["."]]
    return all(ts_at(ts, k - 1) != P["::"] and (ts_at(ts, k + 1) == P["("] or starts(ts, k - 3, ".map(") and ts_at(ts, k + 1) == P[")"]) for k in place)


def with_table(ts, theirs):  # rule 197
    """`let t: [fn(A) -> R; N] = [|q| E, ..]; for g in t { B }` with one closure `g` in the loop, and the number of the step."""
    i = next((m for m in range(len(ts)) if starts(ts, m, "let") and starts(ts, m + 2, ": [fn(")), None)
    k = next((m for m in range(len(theirs)) if holes(theirs, m, "let _1 = |") and starts(theirs, m - 1, "{") and ts_at(theirs, m - 5) == word("in")), None)
    if i is None or k is None or ts_at(ts, i - 1) not in (P["{"], P["}"], P[";"]):
        return ts
    t, of, result, size, n = ts[i + 1], ts[i + 6], ts[i + 9], ts[i + 11], theirs[k - 6]
    at = i + 14
    if not starts(ts, i + 7, ") ->") or not starts(ts, i + 10, ";") or not starts(ts, i + 12, "] = [") or {of[0], result[0], n[0], t[0]} != {"id"} or size[0] != "i":
        return ts
    stop = end(ts, at)
    parts = [x for x in split(ts[at + 1 : stop - 1], P[","]) if x]
    g = ts_at(ts, stop + 2)
    if not starts(ts, stop, "; for") or g[0] != "id" or not starts(ts, stop + 3, "in") or ts_at(ts, stop + 4) != t or ts_at(ts, stop + 5) != P["{"]:
        return ts
    made = by_number(parts, n)
    if not made or len(parts) != size[1] or ts.count(t) != 2 or n in ts or not only_calls(ts[stop + 6 : end(ts, stop + 5)], g):
        return ts
    q, body = made
    loop = [word("for"), n, word("in"), ("i", 0), ("p", ".."), ("k", size[1], "usize"), P["{"]]
    return [*ts[:i], *loop, word("let"), g, P["="], BAR, q, P[":"], of, BAR, P["->"], result, *body, P[";"], *ts[stop + 6 :]]


DECLARES = {word(x) for x in ("fn", "struct", "enum", "const", "static", "type", "mod", "trait", "use", "macro_rules")}


def with_number(ts, theirs):  # rule 198
    """Each `let c = |g: fn(A) -> R, ..| { B };` with a number as its first parameter, and the calls `c(|q| E, ..)` with 0, 1, .."""
    out, at = ts, 0
    while (i := next((m for m in range(at, len(out)) if starts(out, m, "let") and starts(out, m + 2, "= |") and starts(out, m + 5, ": fn(")), None)) is not None:
        out, at = numbered(ts, out, i, theirs) or out, i + 1
    return out


def range_of(ts, i, stop):
    """The end of the text after the statement `let c = ..;` from `i` to `stop` where `c` is still this variable, and the place of the next `let c = V;` of the same block, or None.
    The value `V` is a part of the text: a `;` in a block of `V` does not end it."""
    close, m = block_end(ts, i), stop + 1
    while m < close and not (ts[m : m + 3] == [word("let"), ts[i + 1], P["="]] and ts[m - 1] in (P["{"], P["}"], P[";"])):
        m = end(ts, m) if ts[m] in CLOSE else m + 1
    if m >= close:
        return close, None
    last = m + 3
    while last < close and ts[last] != P[";"]:
        last = end(ts, last) if ts[last] in CLOSE else last + 1
    return last, m


def numbered(rust, ts, i, theirs):
    """`ts` with a number for the closure at `i`, or None. `rust` is the text of the function before the first change."""
    if ts_at(ts, i - 1) not in (P["{"], P["}"], P[";"]):
        return None
    c, g, lent = ts[i + 1], ts[i + 4], ts_at(ts, i + 8) == P["&"]
    k = i + 9 + lent
    of, result, after = ts[i + 8 : k], ts_at(ts, k + 2), ts_at(ts, k + 3)
    head = [word("let"), c, P["="], BAR]
    number = next((m + 4 for m in range(len(theirs)) if theirs[m : m + 4] == head and starts(theirs, m + 5, ": usize")), None)
    if number is None or not starts(ts, k, ") ->") or after not in (P[","], BAR):
        return None
    n = theirs[number]
    if {of[-1][0], result[0], g[0], c[0], n[0]} != {"id"} or {of[-1], result} & (KEYWORDS | {word("mut"), word("dyn"), word("impl")}):
        return None
    open_ = k + 4 if after == BAR else ts.index(BAR, k + 4) + 1
    if ts_at(ts, open_) == P["->"]:
        return None
    close = block_end(ts, i)
    if ts_at(ts, open_) != P["{"]:  # `|..| E;` is `|..| { E };`.
        stop = open_
        while stop < close and ts[stop] != P[";"]:
            stop = end(ts, stop) if ts[stop] in CLOSE else stop + 1
        ts, close = [*ts[:open_], P["{"], *ts[open_:stop], P["}"], *ts[stop:]], close + 2
    stop = end(ts, open_)
    if ts_at(ts, stop) != P[";"] or stop > close:
        return None
    last, again = range_of(ts, i, stop)
    places = [m for m in range(stop, last) if ts[m] == c and m - 1 != again]
    parts = []
    for m in places:
        if ts[m - 1] in (P["."], P["::"], BAR, word("let"), word("fn")) or ts_at(ts, m + 1) != P["("]:
            return None
        parts.append(split(ts[m + 2 : end(ts, m + 1) - 1], P[","])[0])
    times = sum(x.count(c) for x in bindings(ts[i:last]))
    if times != (1 if again is None else 2) or c in ts[:i] or again is None and c in ts[last:] or sum(x.count(g) for x in bindings(ts[i:stop])) != 1:
        return None
    made = by_number(parts, n)
    if not made or n in rust or not only_calls(ts[open_:stop], g):
        return None
    q, body = made
    # The rule moves each `E` into the block of `c`. So no name of `E` but `q` can be a local name of the function.
    local = {n, g, c} | {t for x in bindings(rust) for t in x if t[0] == "id"}
    names = {t for x in parts for m, t in enumerate(x) if m > 2 and t[0] == "id" and t != q and x[m - 1] != P["."]}
    if names & local or names and any(t in DECLARES and ts_at(rust, m + 1) != P["("] for m, t in enumerate(rust) if m >= rust.index(P["{"])):
        return None
    inner = [word("let"), g, P["="], BAR, q, P[":"], *of, BAR, P["->"], result, *body, P[";"]]
    out, at = [*ts[: i + 4], n, *toks(": usize"), *ts[k + 3 : open_ + 1], *inner], open_ + 1
    for x, (m, part) in enumerate(zip(places, parts)):
        out, at = [*out, *ts[at : m + 2], ("i", x)], m + 2 + len(part)
    return [*out, *ts[at:]]


def slices(f):
    """The parameters `&[T]` of `f` with their `T`, without the names that its body binds again."""
    again = {t for x in bindings(f.body or []) for t in x}
    kinds = [(p, t) for p, t in f.params if t[:2] == toks("&[") and end(t, 1) == len(t) and P[";"] not in split_all(t[2:-1])]
    return {p: t[2:-1] for p, t in kinds if p not in again and sum(p == x for x, _ in f.params) == 1}


def of_min_by(f, ts, i):  # rule 161
    """Two loops with `least` as `min_by` of the pairs."""
    names = holes(ts, i, "let mut _1: Option<")
    k = angles(ts, i + 5) if names else None
    if not k or not starts(ts, k, "= None; for &"):
        return None
    of = holes(ts, k + 3, "for &_1 in _2 { for &_3 in _4 { let _5 = (_1, _3); _6 = match _6 { Some(_7) if")
    if not of or of[5] != names[0] or len({*of}) != 7 or not {of[1], of[3]} <= {*slices(f)}:
        return None
    a, e, b, p, y, least, x = of
    if ts[i + 6 : k - 1] != [P["("], *slices(f)[e], P[","], *slices(f)[p], P[")"]]:
        return None
    k += 3 + len(toks("for &_1 in _2 { for &_3 in _4 { let _5 = (_1, _3); _6 = match _6 { Some(_7) if"))
    j = next((m for m in range(k, len(ts)) if starts(ts, m, "!= Ordering::Greater =>")), None)
    test = ts[k:j] if j else []
    rest = [*toks("!= Ordering::Greater => Some("), x, *toks("), _ => Some("), y, *toks("), }; } } let")]
    if not test or ts[j : j + len(rest)] != rest or chain_end(test, 0) != len(test) or test[-1] != P[")"]:
        return None
    if {a, b, least, P["{"], BAR} & {*test} or JUMPS & {*test} or f.body.count(least) != 4:
        return None
    for n, t in enumerate(test):
        if t in (x, y) and not (test[n - 1] in (P["("], P[","]) and test[n + 1 : n + 3] in (toks(".0"), toks(".1")) and test[n + 3] in (P[")"], P[","])):
            return None
    j += len(rest)
    last = next((m for m in range(j, len(ts)) if ts[m] == P["="]), None)
    if last is None or ts[last : last + 4] != [P["="], least, ("p", "?"), P[";"]] or P[";"] in ts[j:last]:
        return None
    pairs = [e, *toks(".iter().flat_map(|&"), a, BAR, p, *toks(".iter().map(move |&"), b, *toks("| ("), a, P[","], b, *toks(")))")]
    return [word("let"), *ts[j:last], P["="], *pairs, *toks(".min_by(|"), x, P[","], y, BAR, *test, *toks(")?;")], last + 4


def of_count(unit, rust_file, rust, f, ts, i):  # rule 162
    """Two loops that count as `count` of a `filter`."""
    head = "let mut _1: usize = 0; for _2 in _3.iter().filter(_4) { for _5 in _2._6 { if"
    of = holes(ts, i, head)
    if not of or len({*of[:5]}) != 5 or ts_at(ts, i - 1) not in (P["{"], P["}"], P[";"]):
        return None
    n, p, v, g, q, field = of
    k = i + len(toks(head))
    j = next((m for m in range(k, len(ts)) if ts[m] == P["{"]), None)
    rest = [P["{"], n, P["="], n, *toks(".saturating_add(1); } } }"), n, P["}"]]
    s = slices(f).get(v) or []
    if j is None or ts[j : j + len(rest)] != rest or len(s) != 1:
        return None
    test = ts[k:j]
    if not test or chain_end(test, 0) != len(test) or test[-1] != P[")"] or {n, p, BAR} & {*test} or JUMPS & {*test}:
        return None
    every = [x.ts for x in items(unit.text[rust_file], False, True) if (x.kind, x.name) == ("struct", s[0][1])]
    fields = split(every[0][find(every[0], (P["{"],), 0) + 1 : -1], P[","]) if len(every) == 1 and P["{"] in every[0] else []
    fields = {x[x[0] == word("pub")][1]: x[(x[0] == word("pub")) + 2 :] for x in fields if len(x) > 3}
    size = fields.get(field[1]) or []
    if s[0][1] not in {m for _, m in unit.structs} or toks("f64") not in fields.values() or size[:1] != [P["["]] or end(size, 0) != len(size):
        return None
    if size[-3] != P[";"] or size[-2][0] != "i" or not 0 < size[-2][1] <= 8:
        return None
    for m, t in enumerate(rust):
        e = ts_at(rust, m + 1)
        text = [word("let"), e, P["="], v, *toks(".iter().filter("), g, *toks(").flat_map(|"), p, BAR, p, P["."], field, *toks(");")]
        text += [e, *toks(".filter(|&"), q, *toks("| {"), *test, *toks("}).count() }")]
        if t == word("let") and e not in (v, g, p, q, *test) and rust[m : m + len(text)] == text:
            return text, j + len(rest)
    return None


def last_value(body):
    """The statements `B;` and the value of the body of a closure `|p| { B; e }` or `|p| E`, or None if it can end before its value."""
    value = split(body, P[";"])[-1]
    before = body[: len(body) - len(value)]
    if not value or LEAVES & {*body} or {BAR, ("p", "||")} & {*body}:
        return None
    if before:
        return (before, value) if len(value) == 1 and value[0][0] == "id" and value[0] not in NO_CALL else None
    macro = any(t == ("p", "!") and ts_at(value, m - 1) and value[m - 1][0] == "id" and value[m - 1] not in KEYWORDS for m, t in enumerate(value))
    return None if macro or P["{"] in value or word("let") in value else (before, value)


def collected(ts, i):  # rule 147
    """`let v: Vec<T> = I.map(|p| { B; e }).collect();` is `let mut v: Vec<T> = Vec::new(); for p in I { B; v.push(e); }`."""
    if not starts(ts, i, "let") or not starts(ts, i + 2, ": Vec<") or word("capacity") in ts or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
        return None
    k, stop = angles(ts, i + 4), find(ts, (P[";"],), i)
    if ts_at(ts, k) != P["="] or not starts(ts, stop - 4, ".collect()"):
        return None
    call = next((m for m in range(k, stop) if ts[m] == P["("] and end(ts, m) == stop - 4), None)
    if not call or not starts(ts, call - 2, ".map(|") or ts_at(ts, call + 3) != BAR or not starts(ts, call + 4, "{") or end(ts, call + 4) != stop - 5:
        return None
    v, p, over, body = ts[i + 1], ts[call + 2], ts[k + 1 : call - 2], ts[call + 5 : stop - 6]
    if v[0] != "id" or p[0] != "id" or not over or chain_end(over, 0) != len(over) or LEAVES & {*over} or v in [*over, p, *body] or not (parts := last_value(body)):
        return None
    out = [word("let"), word("mut"), *ts[i + 1 : k + 1], *toks("Vec::new(); for"), p, word("in"), *over, P["{"], *parts[0]]
    return [*out, v, *toks(".push("), *parts[1], *toks("); }")], stop + 1


OWN_GATHER = re.compile(r"\bfn\s+(iter|map|collect|push|from_iter)\b|\bcapacity\b")


def gathered(unit, rust_file, f, rust, ts, i):  # rule 230
    """`S { v: { let mut w = Vec::new(); for p in I.iter() { w.push(E); } w }` is `S { v: I.iter().map(|p| E).collect()`."""
    if ts[i][0] != "id" or ts_at(ts, i + 1) != P["{"] or ts_at(ts, i - 1) == P["::"] or not (head := holes(ts, i + 2, "_1: { let mut _2 = Vec::new(); for")):
        return None
    (field, w), k = head, i + 2 + len(toks("v: { let mut w = Vec::new(); for"))
    j = k + starts(ts, k, "&")
    p, at = ts_at(ts, j), j + 2
    if ts_at(ts, j + 1) != word("in") or p[0] != "id" or p in NO_CALL or p == w:
        return None
    over = ts[at : chain_end(ts, at)]
    at += len(over)
    if len(over) < 5 or over[-4:] != toks(".iter()") or any(t[0] != "id" if n % 2 == 0 else t != P["."] for n, t in enumerate(over[:-4])):
        return None
    if not starts(ts, at, "{") or ts_at(ts, at + 1) != w or not starts(ts, at + 2, ".push("):
        return None
    stop = end(ts, at + 4)
    e, last = ts[at + 5 : stop - 1], end(ts, i + 3 + 1)
    if ts[stop : stop + 4] != [P[";"], P["}"], w, P["}"]] or stop + 4 != last or not e or chain_end(e, 0) != len(e):
        return None
    if LEAVES & {*e} or {BAR, ("p", "||"), P[";"], P["{"], word("let")} & {*e} or w in NO_CALL or ts.count(w) != 3 or w in f.bound():
        return None
    every = [x.ts for x in items(unit.text[rust_file], False, True) if (x.kind, x.name) == ("struct", ts[i][1])]
    if len(every) != 1 or P["{"] not in every[0] or ts[i][1] not in {m for _, m in unit.structs}:
        return None
    fields = [x[x[0] == word("pub") :] for x in split(every[0][find(every[0], (P["{"],), 0) + 1 : -1], P[","]) if x]
    if [starts(x, 1, ": Vec<") for x in fields if x[0] == field] != [True]:
        return None
    start = [*ts[i : i + 2], field, P[":"], *over, *toks(".map(|"), *ts[k : j + 1], BAR]
    want = ([*start, *body, *toks(").collect()")] for body in (e, [P["{"], *e, P["}"]]))
    return next(((out, last) for out in want if has_part(rust, out)), None)


OWN_SORT = re.compile(r"\bfn\s+(sort_by|then|iter|any)\b")
SORT_PAIRS = (
    "(xs: &mut [[Real; 2]]) { if xs.iter().any(|p| { p[0].is_nan() || p[1].is_nan() })"
    " { xs.sort_by(|a, b| { _1::total_cmp(&a[0], &b[0]).then(_1::total_cmp(&a[1], &b[1])) }); }"
    " else { xs.sort_by(|a, b| { _2::total_cmp(&a[0], &b[0]).then(_2::total_cmp(&a[1], &b[1])) }); } }"
)


def sorted_pairs(unit, file, f, rust, ts, i):  # rule 231
    """`g(&mut v);` is `v.sort_by(|a, b| a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1])));`, by the text of `g`."""
    call = holes(ts, i, "_1(&mut _2);")
    if not call or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
        return None
    found = filled(own_text(unit, file, f, call[0][1])[2:], SORT_PAIRS)
    if not found or not total_orders(unit, file, [x[1] for x in found]):
        return None
    out = [call[1], *toks(".sort_by(|a, b| { a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1])) })")]
    return (out, i + 6) if has_part(rust, out) else None


def of_match_and_then(rust, ts, i):  # rule 148
    """`let h = match E { Ok(x) => F, Err(y) => Err(y) };` is `let h = E.and_then(|x| F);`."""
    if not starts(ts, i, "= match"):
        return None
    k = chain_end(ts, i + 2)
    found = holes(ts, k, "{ Ok(_1) =>")
    if k == i + 2 or not found:
        return None
    x, last = found[0], end(ts, k)
    stop = chain_end(ts, k + 6)
    then = holes(ts, stop, ", Err(_1) => Err(_1), }") or holes(ts, stop, ", Err(_1) => Err(_1) }")
    if stop == k + 6 or not then or stop + 12 - (ts[last - 2] != P[","]) != last or ts_at(ts, last) != P[";"] or LEAVES & {*ts[i + 2 : last]}:
        return None
    call = [*toks(".and_then(|"), x, BAR]
    if not any(rust[n : n + len(call)] == call for n in range(len(rust))):
        return None
    return [P["="], *ts[i + 2 : k], *call, *ts[k + 6 : stop], P[")"]], last


def own_steps(text):
    """Whether `text` has an own function with the name `next` or `zip`."""
    return bool(re.search(r"\bfn\s+(next|zip)\b", text))


def of_zip(rust, ts, i):  # rule 149
    """`let mut n = E; for x in A { let Some(p) = n.next() else { break }; B }` is `let n = E; for (x, p) in A.zip(n) { B }`."""
    if not starts(ts, i, "let mut") or not starts(ts, i + 3, "=") or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
        return None
    n, stop = ts[i + 2], find(ts, (P[";"],), i)
    if ts_at(ts, stop + 1) != word("for") or ts_at(ts, stop + 3) != word("in") or ts[stop + 2][0] != "id":
        return None
    x, k = ts[stop + 2], chain_end(ts, stop + 4)
    if k == stop + 4 or not starts(ts, k, "{ let Some("):
        return None
    j = end(ts, k + 3)
    want = next((y for y in (toks("else { break };"), toks("else { break; };")) if ts[j + 6 : j + 6 + len(y)] == y), None)
    call = [*toks(".zip("), n, P[")"]]
    if not want or ts[j : j + 6] != [P["="], n, *toks(".next()")] or ts.count(n) != 2 or n[0] != "id" or x == n:
        return None
    if not any(rust[m : m + len(call)] == call for m in range(len(rust))):
        return None
    head = [word("let"), *ts[i + 2 : stop + 1], *toks("for ("), x, P[","], *ts[k + 4 : j - 1], *toks(") in"), *ts[stop + 4 : k], *call, P["{"]]
    return head, j + 6 + len(want)


def of_find(rust, ts, i):  # rule 150
    """`for x in I { if C { B; break; } }` is `if let Some(x) = I.find(|&x| C) { B; }`."""
    if ts[i] != word("for") or ts_at(ts, i + 2) != word("in") or ts[i + 1][0] != "id" or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
        return None
    x, k = ts[i + 1], chain_end(ts, i + 3)
    while ts_at(ts, k) == ("p", "?") and ts_at(ts, k + 1) == P["."]:  # `f()?.g()`
        k = chain_end([word("_"), *ts[k + 1 :]], 0) + k
    call = [*toks(".find(|&"), x, BAR]
    if k == i + 3 or not starts(ts, k - 4, ".iter_mut()") or not starts(ts, k, "{ if") or not any(rust[m : m + len(call)] == call for m in range(len(rust))):
        return None
    j, last = next((m for m in range(k + 2, len(ts)) if ts[m] == P["{"]), None), end(ts, k)
    if j is None or end(ts, j) != last - 1 or not starts(ts, last - 4, "break; }"):
        return None
    over, test, body = ts[i + 3 : k], ts[k + 2 : j], ts[j + 1 : last - 4]
    if x in over or ("p", "?") in test or JUMPS & {*test, *body} or body[-1:] != [P[";"]] or P["{"] in test or BAR in test:
        return None
    if any(t == x and (ts_at(test, n - 1) != ("p", "*") or not has_prefix(test, n)) for n, t in enumerate(test)):
        return None
    return [*toks("if let Some("), x, *toks(") ="), *over, *call, *test, *toks(") {"), *body, P["}"]], last


def has_part(ts, part):
    """Whether the tokens `part` are in `ts`."""
    return any(ts[m : m + len(part)] == part for m in range(len(ts) - len(part) + 1))


OWN_ITEMS = r"\bfn\s+(into_iter|iter|iter_mut|skip|rev|zip|enumerate|copied|flatten|count|all|find|map|len|next|next_back|split_last|split_first|is_sorted_by|sort_by|get_mut|unwrap_or)\b"


def bound_times(f, v):
    """How many patterns of `f` have the name `v`: its parameters, `let`, `for`, the arms of `match` and the closures."""
    body = f.body or []
    more = sum(v in body[i : body.index(BAR, i + 1)] for i, t in enumerate(body) if t == BAR and ts_at(body, i - 1) == word("move") and BAR in body[i + 1 :])
    return f.bound().count(v) + sum(x.count(v) for x in bindings(body)) + more


def array_size(f, v):
    """The size `N` (a list of one token) of the array `v` of `f`, if the text of `f` shows it (rule 179), or None."""
    if v[0] != "id" or bound_times(f, v) != 1:
        return None
    for p, t in f.params:
        if p == v:
            t = t[t[:1] == [P["&"]] :]
            t = t[t[:1] == [word("mut")] :]
            return t[-2:-1] if t[:1] == [P["["]] and end(t, 0) == len(t) and t[-3] == P[";"] else None
    body = f.body or []
    for i, t in enumerate(body):
        k = i + 1 + (ts_at(body, i + 1) == word("mut"))
        if t == word("let") and ts_at(body, k) == v and ts_at(body, k + 1) == P["="] and ts_at(body, i - 1) in (None, P["{"], P["}"], P[";"]):
            value = body[k + 2 : find(body, (P[";"],), i)]
            if len(value) == 2 and value[0] == ("p", "*") and value[1] != v and any(p == value[1] and x[:2] == toks("&[") for p, x in f.params):
                return array_size(f, value[1])
            if value[:1] == [P["["]] and end(value, 0) == len(value) and value[-3] == P[";"]:
                return value[-2:-1]
    return None


def of_skip(f, rust, ts, i):  # rule 179
    """`v[k..].iter_mut().rev()` is `v.iter_mut().skip(k).rev()` in `for k in 0..N { .. }`, where `v` has `N` items."""
    found = holes(ts, i, "_1[_2..].iter_mut().rev()")
    if not found or ts_at(ts, i - 1) != word("in") or ts_at(ts, i + 13) != P["{"]:
        return None
    (v, k), n = found, array_size(f, found[0])
    if not n or bound_times(f, k) != 1:
        return None
    head = [word("for"), k, *toks("in 0.."), *n, P["{"]]
    inside = any(ts[m : m + len(head)] == head and m < i < end(ts, m + len(head) - 1) for m in range(i))
    out = [v, *toks(".iter_mut().skip("), k, *toks(").rev()")]
    return (out, i + 13) if inside and has_part(rust, [word("in"), *out, P["{"]]) else None


def of_numbered(f, rust, ts, i):  # rule 180
    """`for p in v.iter().zip(0..N as i32) {` is `for p in v.iter().zip(0..) {`, where `v` has `N` items."""
    if ts[i] != word("in") or not (holes(ts, i + 1, "_1.iter()") or holes(ts, i + 1, "_1.iter_mut()")):
        return None
    k, stop = i + 6, chain_end(ts, i + 1)
    n = array_size(f, ts[i + 1])
    last = None
    while k < stop:
        if not starts(ts, k, ".zip("):
            return None
        last, k = k, end(ts, k + 2)
    if not n or last is None or ts[last + 3 : stop - 1] != [*toks("0.."), *n, *toks("as i32")] or ts_at(ts, stop) != P["{"]:
        return None
    out = [*ts[i : last + 3], *toks("0..)")]
    return (out, stop) if has_part(rust, [*out, P["{"]]) else None


def block_end(ts, i):
    """The place of the `}` that ends the block of the token at `i`, or that of the end of `ts`."""
    while i < len(ts) and ts[i] != P["}"]:
        i = end(ts, i) if ts[i] in CLOSE else i + 1
    return i


def reads(ts, v):
    """How many times `ts` has the name `v`, but not as the name of a field or a method: `a.v`."""
    return sum(t == v and ts_at(ts, n - 1) != P["."] for n, t in enumerate(ts))


def of_all(rust, ts, i):  # rule 182
    """`let mut v = true; for p in i { B; v = E; if !v { break; } }` is `let v = i.into_iter().all(|p| { B; E });`."""
    if not starts(ts, i, "let mut") or not starts(ts, i + 3, "= true; for") or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
        return None
    v, q = ts[i + 2], find(ts, (word("in"),), i + 7)
    if ts_at(ts, q + 2) != P["{"] or ts[q + 1][0] != "id" or v[0] != "id":
        return None
    p, name, stop = ts[i + 7 : q], ts[q + 1], end(ts, q + 2)
    inner, last = ts[q + 3 : stop - 1], [*toks("if !"), v, *toks("{ break; }")]
    k = next((k for k in range(len(inner)) if inner[k : k + 2] == [v, P["="]]), None)
    if k is None or inner[-len(last) :] != last or inner[k - 1 : k] not in ([], [P[";"]], [P["}"]]):
        return None
    before, value = inner[:k], inner[k + 2 : -len(last)]
    if value[-1:] != [P[";"]] or find(value, (P[";"],), 0) != len(value) - 1 or v in (*p, name) or reads(inner, v) != 2 or LEAVES & {*before, *value}:
        return None
    out = [word("let"), v, P["="], name, *toks(".into_iter().all("), BAR, *p, BAR, P["{"], *before, *value[:-1], *toks("});")]
    return (out, stop) if has_part(rust, out) else None


def own_text(unit, file, f, name):
    """The text in `fixed` of the function `name` of the Rattle file, if the body of `f` means that function, or an empty list."""
    own = found_in(unit, file).get(name) == f"{module(unit.rattle[file])}::{name}"
    return toks(unit.fixed.get((file, name), "")) if own and not bound_times(f, word(name)) else []


NO_START = toks("fn no_start<F: Fn() -> Real>(_start: F) -> Option<F> { None }")


def of_no_start(unit, file, f, ts, i):  # rule 184
    """The argument `no_start(|| x)` is `None`."""
    fine = starts(ts, i, "no_start(||") and ts_at(ts, i + 3)[0] == "id" and bound_times(f, ts[i + 3]) and starts(ts, i + 4, ")")
    if not fine or ts_at(ts, i - 1) not in (P["("], P[","]) or ts_at(ts, i + 5) not in (P[")"], P[","]):
        return None
    return ([word("None")], i + 5) if own_text(unit, file, f, "no_start") == NO_START else None


def filled(text, like):
    """The tokens of `text` that are at the places of `_1`, `_2` .. in the text `like`, if the rest is the same, or None."""
    got, like = {}, toks(like)
    for x, y in zip(text, like):
        if y[0] == "id" and re.fullmatch(r"_\d", y[1]):
            if x[0] != "id" or got.setdefault(y, x) != x:
                return None
        elif x != y:
            return None
    return [got[y] for y in sorted(got)] if len(text) == len(like) else None


IN_ORDER = "(_3: &[_1]) -> bool { for (a, b) in _3.iter().zip(_3.iter().skip(1)) { if !(a._2 <= b._2) { return false; } } true }"
SORTS = (
    "(_5: &mut [_1]) { if _5.iter().any(|s| { s._2.is_nan() }) { _5.sort_by(|a, b| { _3::total_cmp(&a._2, &b._2) }); }"
    " else { _5.sort_by(|a, b| { _4::total_cmp(&a._2, &b._2) }); } }"
)


def in_places(unit, file, f, rust, ts, i):  # rule 188
    """`g(v)` is `v.is_sorted_by(|a, b| a.x <= b.x)` or `v.sort_by(|a, b| a.x.total_cmp(&b.x))`, by the text of `g`."""
    if ts[i][0] != "id" or ts_at(ts, i - 1) in (P["."], P["::"], word("fn")) or not starts(ts, i + 1, "(") or not starts(ts, i + 3, ")") or ts[i + 2][0] != "id":
        return None
    text = own_text(unit, file, f, ts[i][1])
    if found := filled(text[2:], IN_ORDER):
        out = holes_in(".is_sorted_by(|a, b| a._1 <= b._1)", found[1:2])
    elif (found := filled(text[2:], SORTS)) and total_orders(unit, file, [x[1] for x in found[2:4]]):
        out = holes_in(".sort_by(|a, b| { a._1.total_cmp(&b._1) })", found[1:2])
    else:
        return None
    return ([ts[i + 2], *out], i + 4) if (file, found[0][1]) in unit.structs and has_part(rust, [ts[i + 2], *out]) else None


def holes_in(text, given):
    """The tokens of `text` with `given` in place of `_1`, `_2` .."""
    return [given[int(t[1][1:]) - 1] if t[0] == "id" and re.fullmatch(r"_\d", t[1]) else t for t in toks(text)]


FOUND_IN = "(_2: &[Option<Real>; _S]) -> _1 { let mut found = _1::new(); for root in _2 { if let Some(x) = *root { found.push(x); } } found }"
HOLDS = {  # The texts of a list that keeps the first `_S` numbers in their order.
    "new": "const fn new() -> Self { Self { values: [0.0; _S], len: 0, } }",
    "push": "fn push(&mut self, x: Real) { if let Some(slot) = self.values.get_mut(self.len) { *slot = x; self.len += 1; } }",
    "as_slice": "fn as_slice(&self) -> &[Real] { self.values.get(..self.len).unwrap_or(&[]) }",
}


def of_found(unit, file, f, rust):  # rule 189
    """`let l = g(&v);` goes away. `l.len()` is `v.iter().flatten().count()`, and `l.iter().copied()` is `v.iter().flatten().copied()`."""
    ts = f.body
    if "size_hint" in "".join(unit.text.values()):  # Only this shows which of the two iterators it is.
        return ts
    for i in range(len(ts)):
        found = holes(ts, i, "let _1 = _2(&_3);")
        if not found or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
            continue
        (l, g, v), size = found, array_size(f, found[2])
        if size is None or size[0][0] != "i" or bound_times(f, l) != 1:
            continue
        text = [word("_S") if t == size[0] else t for t in own_text(unit, file, f, g[1])[2:]]
        kind = filled(text, FOUND_IN)
        if not kind or not holds(unit, file, kind[0][1], size[0]):
            continue
        uses = [k for k in range(i + 9, len(ts)) if ts[k] == l]
        forms = {".len()": ".iter().flatten().count()", ".iter().copied()": ".iter().flatten().copied()"}
        ways = [next((x for x in forms if starts(ts, k + 1, x)), None) for k in uses]
        if not uses or None in ways or any(ts[k - 1] == P["."] or has_prefix(ts, k) for k in uses) or v in ts[i + 9 : uses[-1]] or uses[-1] > block_end(ts, i):
            continue
        out, last = [*ts[:i]], i + 9
        for k, x in zip(uses, ways):
            new = [v, *toks(forms[x])]
            if not has_part(rust, new):
                break
            out, last = [*out, *ts[last:k], *new], k + 1 + len(toks(x))
        else:
            return [*out, *ts[last:]]
    return ts


def holds(unit, file, kind, size):
    """Whether the `struct kind` of the Rattle file has the functions of [`HOLDS`], and `len` and `iter` are those of its slice."""
    every = {x.name: x for x in items(unit.text[file], True, True) if x.kind == "fn"}
    for name, text in HOLDS.items():
        x = every.get(f"{kind}::{name}")
        if x is None or Generic(x, True).plain() != [size if t == word("_S") else t for t in toks(text)]:
            return False
    deref = unit.rattle_only.get((file, f"<{kind} as DerefSlice>"), "")
    fine = with_f64(toks(deref)) == toks(f"impl DerefSlice for {kind} {{ type Elem = f64; fn deref(&self) -> &[f64] {{ self.as_slice() }} }}")
    return fine and not any(f"{kind}::{n}" in every for n in ("len", "iter"))


def paired(f, rust, ts, i):  # rule 191
    """The loop over the pairs of neighbours of `s`, with `slots.next()` in it, is `for ((slot, a), b) in v.iter_mut().zip(s).zip(s.iter().skip(1))`."""
    found = holes(ts, i, "let mut _1 = _2.iter_mut(); for (_3, _4) in _5.iter().zip(_5.iter().skip(1)) { let _6 = _1.next();")
    if not found or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
        return None
    slots, v, a, b, s, slot = found
    start = next(k for k in range(i, len(ts)) if ts[k] == P["{"])
    stop, inner = end(ts, start), start + 1 + len(toks("let x = y.next();"))
    body = ts[inner : stop - 1]
    k = next((k for k in range(len(body)) if holes(body, k, "if let Some(_1) = _1 { *_1 =") == [slot]), None)
    if k is None or len({*found}) != 6 or reads(ts, slots) != 2 or v in body or reads(body, slot) != 3:
        return None
    open_ = k + 8
    last = end(body, open_)
    value = body[open_ + 1 : last - 1]
    if value[-1:] != [P[";"]] or find(value, (P[";"],), 0) != len(value) - 1 or not shorter(f, s, v, i):
        return None
    head = [*toks("for (("), slot, P[","], a, *toks("),"), b, *toks(") in"), v, *toks(".iter_mut().zip("), s, *toks(").zip("), s, *toks(".iter().skip(1)) {")]
    return ([*head, *body[:k], *value, *body[last:], P["}"]], stop) if has_part(rust, head) else None


def shorter(f, s, v, i):
    """Whether the text of `f` shows at `i` that `s` is a `&[T]` with not more items than the array `v` has."""
    ts, size = f.body, array_size(f, v)
    here = [k for k in range(len(ts)) if ts[k] == word("let") and s in ts[k : find(ts, (P["="], P[";"]), k)]]
    if size is None or size[0][0] != "i" or len(here) != 3 or bound_times(f, s) != 3 or here[-1] > i:
        return False
    first, second, third = ([t for t in ts[k : find(ts, (P[";"],), k) + 1]] for k in here)
    room = first[-3] if first[:5] == [word("let"), word("mut"), s, P["="], P["["]] and end(first, 4) == len(first) - 1 and first[-4] == P[";"] else (None,)
    cut = holes(second, 0, "let _1 = _1.get_mut(..") == [s] and second[-len(toks(".unwrap_or(&mut []);")) :] == toks(".unwrap_or(&mut []);")
    cut = cut and end(second, 6) == len(second) - len(toks(".unwrap_or(&mut []);"))
    return room[0] == "i" and room[1] <= size[0][1] and cut and holes(third, 0, "let _1 = &*_1;") == [s] and all(block_end(ts, k) > i for k in here)


OWN_WALKS = OWN_ITEMS.replace("(into_iter|", "(chain|flat_map|filter_map|fold|get|into_iter|")
FLATTENED = "fn _1(rows: Vec<[Real; 1]>) -> Vec<Real> { let mut all = Vec::with_capacity(rows.len()); for [x] in rows { all.push(x); } all }"


def of_flattened(unit, file, f, rust, ts, i):  # rule 192
    """`.map(g)` is `.map(Vec::into_flattened)`, by the text of `g` in `fixed`."""
    if not starts(ts, i, ".map(") or ts_at(ts, i + 3)[0] != "id" or ts_at(ts, i + 4) != P[")"]:
        return None
    out = toks(".map(Vec::into_flattened)")
    return (out, i + 5) if filled(own_text(unit, file, f, ts[i + 3][1]), FLATTENED) and has_part(rust, out) else None


def of_fold(rust, ts, i):  # rule 193
    """`let mut m = I; for n in 0..b { if let Some(d) = F { m = E; } }` is `let m = (0..b).filter_map(|n| F).fold(I, |m: f64, d| E);`."""
    if not starts(ts, i, "let mut") or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]) or ts_at(ts, i + 3) != P["="] or ts_at(ts, i + 5) != P[";"]:
        return None
    m, first, at = ts[i + 2], ts[i + 4], i + 6
    if not starts(ts, at, "for") or not starts(ts, at + 2, "in 0..") or not starts(ts, at + 6, "{ if let Some(") or not starts(ts, at + 12, ") ="):
        return None
    n, b, d, stop = ts[at + 1], ts[at + 5], ts[at + 11], end(ts, at + 6)
    open_ = find(ts, (P["{"],), at + 14)
    of, body = ts[at + 14 : open_], ts[open_ + 1 : stop - 2]
    if end(ts, open_) != stop - 1 or body[:2] != [m, P["="]] or body[-1:] != [P[";"]]:
        return None
    value, names = body[2:-1], {m, n, b, d}
    if len(names) != 4 or any(t[0] != "id" or t in NO_CALL for t in names) or first[0] not in ("id", "f") or first in names:
        return None
    if ({P["{"], P[";"], BAR, ("p", "||")} | JUMPS) & {*of, *value} or reads(of, m) or reads(of, d) or reads(value, n):
        return None
    head = [word("let"), m, *toks("= (0.."), b, *toks(").filter_map(|"), n, BAR, P["{"], *of, *toks("}).fold(")]  # Each closure has a block here.
    for k in range(len(rust)):
        if rust[k : k + len(head)] != head:
            continue
        a = k + len(head)  # `I, |x: f64, d| { E }`
        last = end(rust, a - 1) - 1
        x, theirs = ts_at(rust, a + 3), rust[a + 10 : last - 1]
        if rust[a + 1 : a + 3] != [P[","], BAR] or x[0] != "id" or rust[a + 4 : a + 10] != [P[":"], word("f64"), P[","], d, BAR, P["{"]]:
            continue
        if end(rust, a + 9) != last or ts_at(rust, last + 1) != P[";"]:
            continue
        if x != m and reads(theirs, m) or [m if t == x and ts_at(theirs, q - 1) != P["."] else t for q, t in enumerate(theirs)] != value:
            continue
        return [*head, first, *rust[a + 1 : last + 2]], stop
    return None


def walks(f, v):
    """Whether the one binding of `v` in `f` is `let v = a.b.iter().map(..);`, or that with `flat_map`."""
    ts = f.body
    if bound_times(f, v) != 1 or reads(ts, v) != 2:
        return False
    for i in range(len(ts)):
        if ts[i : i + 3] == [word("let"), v, P["="]] and ts_at(ts, i - 1) in (None, P["{"], P["}"], P[";"]):
            k = next((k for k in range(i + 3, len(ts)) if starts(ts, k, ".iter().")), len(ts))
            path = ts[i + 3 : k]
            fine = path and all(t[0] == "id" and t not in NO_CALL if q % 2 == 0 else t == P["."] for q, t in enumerate(path))
            return bool(fine) and ts_at(ts, k + 5) in (word("map"), word("flat_map")) and ts_at(ts, k + 6) == P["("] and ts_at(ts, end(ts, k + 6)) == P[";"]
    return False


def of_two_loops(f, rust, ts, i):  # rule 194
    """`for p in a { B } for p in b { B }` is `for p in a.chain(b) { B }`."""
    if ts[i] != word("for") or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
        return None
    k = find(ts, (word("in"),), i)
    if ts_at(ts, k + 1)[0] != "id" or ts_at(ts, k + 2) != P["{"]:
        return None
    a, stop = ts[k + 1], end(ts, k + 2)
    head, body, last = ts[i : k + 1], ts[k + 2 : stop], stop + (stop - i)
    if ts[stop : stop + len(head)] != head or ts[stop + len(head) + 1 : last] != body:
        return None
    b = ts[stop + len(head)]
    if a == b or b[0] != "id" or word("break") in body or any(t[0] == "p" and t[1][:1] == "'" for t in body) or not walks(f, a) or not walks(f, b):
        return None
    out = [*head, a, *toks(".chain("), b, P[")"], *body]
    return (out, last) if has_part(rust, out) else None


def of_named(f, rust, ts, i):  # rule 209
    """The argument `|x: A| f::<T>(x)` of a method is `f::<T>`."""
    if ts[i] != P["("] or i < 2 or ts[i - 2] != P["."] or ts[i - 1][0] != "id" or not starts(ts, i + 1, "|") or ts_at(ts, i + 3) != P[":"]:
        return None
    x, stop = ts[i + 2], end(ts, i) - 1
    close = next((k for k in range(i + 4, stop) if ts[k] == BAR), stop)
    inner = ts[close + 1 : stop]
    if inner[:1] == [P["{"]] and end(inner, 0) == len(inner):
        inner = inner[1:-1]
    path = inner[:-3]
    if x[0] != "id" or x in NO_CALL or inner[-3:] != [P["("], x, P[")"]] or len(path) < 4 or path[0][0] != "id" or path[0] in NO_CALL or path[1:3] != toks("::<") or path[-1] != ("p", ">"):
        return None
    if x in path or bound_times(f, path[0]) or any(t[0] != "id" and t not in (P["::"], ("p", "<"), ("p", ">"), P[","]) for t in path):
        return None
    theirs = [word("f64") if t == word("Real") else t for t in path]
    return ([P["("], *path, P[")"]], stop + 1) if has_part(rust, [*ts[i - 2 : i + 1], *theirs, P[")"]]) else None


OWN_REDUCE = re.compile(r"\bfn\s+(iter|map|reduce|each_ref)\b")


def of_reduce(unit, file, name, f, rust, ts, i):  # rule 208
    """`let g = |a: T, b: T| { E }; let [x, y, z] = v.each_ref().map(f); let m = g(g(x, y), z);` is `let m = v.iter().map(f).reduce(|a, b| E)?;`."""
    if ts[i] != word("let") or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]) or ts_at(ts, i + 2) != P["="] or ts_at(ts, i + 3) != BAR:
        return None
    g, close = ts[i + 1], next((k for k in range(i + 4, len(ts)) if ts[k] == BAR), None)
    if close is None or ts_at(ts, close + 1) != P["{"]:
        return None
    heads = [split(x, P[":"]) for x in split(ts[i + 4 : close], P[","])]
    if len(heads) != 2 or any(len(x) != 2 or len(x[0]) != 1 or x[0][0][0] != "id" or x[0][0] in NO_CALL for x in heads) or heads[0][1] != heads[1][1] or heads[0][0] == heads[1][0]:
        return None
    stop = end(ts, close + 1)
    value, k = ts[close + 2 : stop - 1], stop + 1
    if ts_at(ts, stop) != P[";"] or P[";"] in split_all(value) or JUMPS & {*value} or not starts(ts, k, "let ["):
        return None
    last = end(ts, k + 1)
    parts = [x for x in split(ts[k + 2 : last - 1], P[","]) if x]
    names, found = [x[0] for x in parts], holes(ts, last, "= _1.each_ref().map(_2); let _3 =")
    if len(parts) < 2 or any(len(x) != 1 or x[0][0] != "id" or x[0] in NO_CALL for x in parts) or not found:
        return None
    (v, by, m), calls = found, [names[0]]
    for x in names[1:]:
        calls = [g, P["("], *calls, P[","], x, P[")"]]
    at = last + len(toks("= v.each_ref().map(f); let m ="))
    if ts[at : at + len(calls) + 1] != [*calls, P[";"]] or len({g, v, by, m, *names}) != len(names) + 4:
        return None
    if f.body.count(g) != len(names) or any(f.body.count(x) != 2 for x in names) or {g, *names} & {*f.bound()}:
        return None
    made = [q for q in range(i) if ts[q : q + 4] == [word("let"), v, P["="], P["["]] and ts_at(ts, q - 1) in (None, P["{"], P["}"], P[";"])]
    if len(made) != 1 or bound_times(f, v) != 1 or bound_times(f, by) != 0:
        return None
    stop = end(ts, made[0] + 3)
    items_of = [x for x in split(ts[made[0] + 4 : stop - 1], P[","]) if x]
    if ts_at(ts, stop) != P[";"] or P[";"] in split_all(ts[made[0] + 4 : stop - 1]) or len(items_of) != len(names):
        return None
    if (file, by[1]) not in unit.functions or not one(unit, file, "fn", name).total:
        return None
    head = [word("let"), m, P["="], v, *toks(".iter().map("), by, *toks(").reduce("), BAR, *heads[0][0], P[","], *heads[1][0], BAR]
    for body in (value, [P["{"], *value, P["}"]]):
        out = [*head, *body, *toks(")?;")]
        if has_part(rust, out):
            return out, at + len(calls) + 1
    return None


def law_of(unit, file, name):  # rule 211
    """Refuses an entry of `no_overflow` whose law is not there, or that has no reason."""
    if (file, name) not in unit.functions:
        raise Differs("it is in `no_overflow`, and no unit compares it")
    path, law, sums, why, *kind = unit.no_overflow[file, name]
    if not path.endswith(".antt") or ".." in path or path[0] == "/" or (text := unit.laws.get(f"{unit.crate(file)}/{path}")) is None:
        raise Differs(f"`no_overflow` names the file `{path}`, which `{unit.crate(file)}` does not have")
    text = re.sub(r"--[^\n]*", "", re.sub(r"\{-.*?-\}", "", text, flags=re.S))
    if not re.fullmatch(r"\w+", law) or not re.search(rf"^(?:abbrev )?(?:pub )?{law} :", text, re.M) or not re.search(rf"^{law}\b[^:\n]*=", text, re.M):
        raise Differs(f"`no_overflow` names the law `{law}`, which `{path}` does not have")
    if len(why.split()) < 5 or not sums or isinstance(sums, str):
        raise Differs("`no_overflow` must give the sums, and the reason why they do not overflow")
    if kind not in ([], ["i32"], ["i64"]):
        raise Differs("after the reason, `no_overflow` can have only one type: `i32` or `i64`")


def by_pattern(unit, file, f, x):  # rule 211
    """The type of `x` in `v.into_iter().flat_map(|(w, (x, y, z))| E)`: the text shows that the inner pattern takes the compared `type N = (T, U, V);`. Or None."""
    body, start, found = f.body, toks(".into_iter().flat_map(|("), []
    for i in range(1, len(body)):
        if body[i : i + len(start)] != start or body[i - 1][0] != "id" or ts_at(body, i - 2) in (P["."], P["::"]):
            continue
        first = i + len(start) - 1
        parts = split(body[first + 1 : end(body, first) - 1], P[","])
        if len(parts) == 2 and len(parts[0]) == 1 and parts[1][:1] == [P["("]] and end(parts[1], 0) == len(parts[1]) and ts_at(body, end(body, first)) == BAR:
            names = split(parts[1][1:-1], P[","])
            if [x] in names and all(len(n) == 1 and n[0][0] == "id" and n[0] not in NO_CALL for n in names):
                found.append((body[i - 1], names))
    if len(found) != 1:
        return None
    (v, names), n = found[0], next((n for n in range(len(body)) if body[n : n + 3] == [word("let"), found[0][0], P["="]]), None)
    if n is None or bound_times(f, v) != 1:
        return None
    value = body[n + 3 : find(body, (P[";"],), n)]
    k = z = chain_at(value, 0)
    while k and k < len(value):  # `A` is a name with fields and calls after it, so the last call of the value is `zip`.
        if value[k] == P["("]:
            z, k = k, end(value, k)
        elif value[k] == P["."] and ts_at(value, k + 1) and value[k + 1][0] == "id":
            k += 2
        else:
            return None
    if value[z - 2 : z + 1] != toks(".zip(") or end(value, z) != len(value):
        return None
    call = value[z + 1 : -1]
    if len(call) < 3 or (file, call[0][1]) not in unit.functions or bound_times(f, call[0]) or call[1] != P["("] or end(call, 1) != len(call):
        return None
    rust_file, g = unit.functions[file, call[0][1]], Generic(one(unit, file, "fn", call[0][1]), True)
    of = g.result[3][1] if [*g.result[:3], *g.result[4:]] == toks("-> Option<>") else None
    texts = unit.text[rust_file] + unit.text[file]
    if (file, of) not in unit.types or word(of) in [t[0] for t in g.types] or re.search(OWN_WALKS, texts) or "Option" in {*found_in(unit, rust_file), *found_in(unit, file)}:
        return None
    kinds = []
    for t in (one(unit, unit.types[file, of], "type", of).ts, one(unit, file, "type", of).ts):
        if t[2:4] != [P["="], P["("]] or end(t, 3) != len(t) - 1:
            return None
        kinds.append([z for z in type_split(t[4:-2], P[","]) if z])
    return kinds[0][names.index([x])] if kinds[0] == kinds[1] and len(kinds[0]) == len(names) else None


def shown_type(unit, file, name, f, ts, kind):
    """Whether the text shows that `ts` has the type `kind`: a parameter `x: kind`, a field `x.f` of a struct of the file, or a name from [`by_pattern`]."""
    x = ts[0]
    if x[0] != "id" or bound_times(f, x) != 1 or x[1] in found_in(unit, file):
        return False
    kinds = [t for p, t in f.params if p == x]
    if len(ts) == 1:
        return (kinds or [by_pattern(unit, file, f, x)]) == [[word(kind)]]
    body = f.body
    kinds += [body[i + 3 : i + 4] for i in range(len(body)) if body[i : i + 3] == [BAR, x, P[":"]] and ts_at(body, i + 4) == BAR]
    owner = owner_name(name)
    if len(kinds) != 1 or len(ts) != 3 or ts[1] != P["."] or len(kinds[0]) != 1:
        return False
    s = owner if kinds[0][0] in (word("self"), word("Self")) else kinds[0][0][1]
    rust_file = unit.structs.get((file, s))
    if not rust_file or word(s) in [t[0] for t in (*f.types, *type_names(f.block))]:
        return False
    lists = [next((i.ts for i in items(unit.text[g], g in unit.rattle, True) if (i.kind, i.name) == ("struct", s)), []) for g in (rust_file, file)]
    return all(sum(z[z[:1] == [word("pub")] :] == [ts[2], P[":"], word(kind)] for z in split(t[3:-1], P[","])) == 1 for t in lists)


def chain_at(ts, i):
    """The place after the name, or the fields of a name, at `i`, or `i`."""
    if ts_at(ts, i) is None or ts[i][0] != "id" or ts[i] in NO_CALL:
        return i
    while ts_at(ts, i + 1) == P["."] and ts_at(ts, i + 2) and ts[i + 2][0] == "id":
        i += 2
    return i + 1


def of_division(ts):  # rule 211
    """Whether `ts` is a name, a field of one or an integer, with only `/ n` and `% n` after it. `+` and `-` are weaker than these."""
    k = 1 if ts and ts[0][0] == "i" and ts[0][1] >= 0 else chain_at(ts, 0)
    signs, numbers = ts[k::2], ts[k + 1 :: 2]
    return k > 0 and len(signs) == len(numbers) and {*signs} <= {("p", "/"), ("p", "%")} and all(n[0] == "i" and n[1] > 0 for n in numbers)


def of_wrapping(unit, file, name, f, rust, kind, found, ts, i):  # rule 211
    """`a.wrapping_add(b)` is `a + b`, `a.wrapping_sub(b)` is `a - b`, and a chain of these calls is one sum. `found` gets each of them."""
    if ts_at(ts, i - 1) in (P["."], P["::"]) or ts[i][0] != "id":
        return None
    k = i + 1 if ts_at(ts, i + 2) in WRAPS else i + 3
    out, stop = ts[i:k], k
    while ts_at(ts, stop) == P["."] and ts_at(ts, stop + 1) in WRAPS and ts_at(ts, stop + 2) == P["("]:  # `+` and `-` go from left to right, as the calls do.
        sign, start, stop = WRAPS[ts[stop + 1]], stop + 3, end(ts, stop + 2)
        if not of_division(ts[start : stop - 1]):
            return None
        out = [*out, sign, *ts[start : stop - 1]]
    if stop == k or not shown_type(unit, file, name, f, ts[i:k], kind):
        return None
    whole = ts_at(ts, i - 1) in (P["("], P["{"], P[","], P["="], P[":"], P[";"]) and ts_at(ts, stop) in (P[")"], P["}"], P[","], P[";"])
    made = out if whole else [P["("], *out, P[")"]]
    if not has_part(rust, made):
        return None
    found.append(show(out).replace(" . ", "."))
    return made, stop


WRAPS = {word("wrapping_add"): ("p", "+"), word("wrapping_sub"): P["-"]}


def without_wrapping(unit, file, name, f, rust):  # rule 211
    """The body of `f` with the sums that Rust has. They must be those of `no_overflow`."""
    found, entry = [], unit.no_overflow[file, name]
    kind = entry[4] if len(entry) > 4 else "i32"
    out = scan(f.body, functools.partial(of_wrapping, unit, file, name, f, rust, kind, found))
    want = [show(toks(x)).replace(" . ", ".") for x in entry[2]]
    if sorted(found) != sorted(want):
        raise Differs(f"`no_overflow` gives the sums {', '.join(want)}, and the texts have {', '.join(found) or 'no such sum'}")
    return out


def of_nested_folds(rust, ts, i):  # rule 212
    """`.iter().fold(I, |m, p| [A, B].into_iter().fold(m, |x: T, c| E))` is `.iter().flat_map(|p| [A, B]).fold(I, |x: T, c| E)`."""
    if not starts(ts, i, ".iter().fold(") or ts_at(ts, i + 8) != P[","] or ts_at(ts, i + 9) != BAR:
        return None
    first, stop = ts[i + 7], end(ts, i + 6)
    close = next((k for k in range(i + 10, stop) if ts[k] == BAR), stop)
    heads = split(ts[i + 10 : close], P[","])
    if len(heads) != 2 or len(heads[1]) != 1 or heads[0][1:] not in ([], toks(": Real")) or ts[close + 1 : close + 3] != [P["{"], P["["]] or end(ts, close + 1) != stop - 1:
        return None
    m, p, last = heads[0][0], heads[1][0], end(ts, close + 2)
    array = ts[close + 2 : last]
    if not starts(ts, last, ".into_iter().fold(") or ts[last + 7 : last + 10] != [m, P[","], BAR] or end(ts, last + 6) != stop - 2:
        return None
    k = next((k for k in range(last + 10, stop) if ts[k] == BAR), stop)
    inner, value = split(ts[last + 10 : k], P[","]), ts[k + 1 : stop - 3]
    if len(inner) != 2 or len(inner[0]) != 3 or inner[0][1] != P[":"] or len(inner[1]) != 1 or value[:1] != [P["{"]] or end(value, 0) != len(value):
        return None
    x, c = inner[0][0], inner[1][0]
    if any(t[0] != "id" or t in NO_CALL for t in (m, p, x, c)) or len({m, p, c}) != 3 or x in (p, c) or first[0] not in ("id", "f") or first in (m, p, x, c, *NO_CALL):
        return None
    parts = split(array[1:-1], P[","])
    if any(not y or chain_at(y, 0) != len(y) or reads(y, m) for y in parts):
        return None
    if ({P["{"], P[";"], BAR, ("p", "||")} | JUMPS) & {*value[1:-1]} or p in value or x != m and m in value:
        return None
    head = [*toks(".iter().flat_map("), BAR, p, BAR, *array, *toks(").fold(")]
    return ([*head, first, P[","], *ts[last + 9 : stop - 2]], stop) if has_part(rust, head) else None


def of_range_rest(rust, ts, i):  # rule 216
    """`(0..=D).flat_map(|i| (0..=D.saturating_sub(i))` is `(0..=D).flat_map(|i| (0..=D - i)`, for a generic constant `D`: the range gives only `i <= D`."""
    top, v = ts_at(ts, i + 3), ts_at(ts, i + 9)  # A generic parameter is no `id`, thus a binding cannot hide it.
    if not top or top[0] != "local" or not v or v[0] != "id" or v in NO_CALL:
        return None
    head, first, last = [[top if t == word("_D") else v if t == word("_i") else t for t in toks(x)] for x in ("(0..=_D).flat_map(|_i| ", "{ (0..=_D.saturating_sub(_i))", "(0..=_D - _i)")]
    k = i + len(head)
    if ts[i:k] != head or ts[k : k + len(first)] != first:
        return None
    stop = end(ts, k)  # A closure with a contract has a block. This block is one value.
    rest = ts[k + len(first) : stop - 1]
    return ([*head, *last, *rest], stop) if P[";"] not in rest and has_part(rust, [*head, *last, *rest, P[")"]]) else None


def of_nested_all(f, rust, ts, i):  # rule 213
    """`.iter().all(|p| g(p).into_iter().all(t))` is `.iter().flat_map(g).all(t)`, by the closures `g` and `t` of the function."""
    found = holes(ts, i, ".iter().all(|_1| { _2(_1).into_iter().all(_3) })")
    if not found or len({*found}) != 3:
        return None
    _, g, t = found
    array, test = plain_closure(f, g, i), plain_closure(f, t, i)
    if not array or not test or array[0] != P["["] or end(array, 0) != len(array):
        return None
    parts = split(array[1:-1], P[","])
    if any(not y or chain_at(y, 0) != len(y) for y in parts) or ({P["{"], P[";"], BAR} | JUMPS) & {*test}:
        return None
    if any(x[0] == "p" and x[1].endswith("=") and x[1] not in ("==", "!=", "<=", ">=") for x in test):
        return None  # An assignment
    if any(x == ("p", "||") and not has_operand(test, n) and (ts_at(test, n - 1) or ())[:1] not in (("f",), ("i",)) for n, x in enumerate(test)):
        return None  # A closure
    out = [*toks(".iter().flat_map("), g, *toks(").all("), t, P[")"]]
    return (out, i + len(toks(".iter().all(|p| { g(p).into_iter().all(t) })"))) if has_part(rust, out) else None


def plain_closure(f, v, i):
    """The value `E` of the closure `let v = |x: T| E;`, if this is the one binding of `v` in `f`, and its block is open at `i`, or None."""
    ts = f.body
    if bound_times(f, v) != 1:
        return None
    for k in range(i):
        if ts[k : k + 4] == [word("let"), v, P["="], BAR] and ts_at(ts, k - 1) in (None, P["{"], P["}"], P[";"]) and block_end(ts, k) > i:
            close = next((m for m in range(k + 4, i) if ts[m] == BAR), i)
            head = split(ts[k + 4 : close], P[":"])
            stop = close + 1
            while stop < i and ts[stop] != P[";"]:
                stop = end(ts, stop) if ts[stop] in CLOSE else stop + 1
            fine = len(head) == 2 and len(head[0]) == 1 and head[0][0][0] == "id" and head[0][0] not in NO_CALL and close + 1 < stop < i
            value = ts[close + 1 : stop]
            return (value[1:-1] if value[0] == P["{"] and end(value, 0) == len(value) else value) if fine else None
    return None


def is_slice(f, v):
    """Whether the text of `f` shows that the name `v` is a `&[T]`: a parameter, or the rest that `split_last` or `split_first` gives."""
    if bound_times(f, v) != 1:
        return False
    if v in slices(f):
        return True
    ts = f.body
    i = next((i for i in range(len(ts)) if ts[i] == word("let") and v in ts[i : find(ts, (P["="], P[";"]), i)]), None)
    if i is None:
        return False
    k = find(ts, (P["="], P[";"]), i)
    pattern, value = ts[i + 1 : k], ts[k + 1 : min(find(ts, (x,), k) for x in (P[";"], word("else")) if x in ts[k:])]
    both = [x[1:-1] if x[0] == P["("] and end(x, 0) == len(x) else x for x in (pattern, value) if x]
    parts = [split(x, P[","]) for x in both] if len(both) == 2 else [[], ()]
    if len(parts[0]) != len(parts[1]):
        return False
    return any(x[-3:] == [v, P[")"], P[")"]] and starts(x, 0, "Some((") and y[-4:] in (toks(".split_last()"), toks(".split_first()")) for x, y in zip(*parts))


def of_ends(f, rust, ts, i):  # rule 186
    """`v[..s.len()].iter_mut().rev().zip(s.iter().rev())` is `v.iter_mut().zip(s).rev()`, and `for e in v[..s.len()].iter_mut()` is `for (e, _) in v.iter_mut().zip(s)`."""
    for way in ("iter", "iter_mut"):
        found = ts[i] == word("in") and holes(ts, i + 1, f"_1[.._2.len()].{way}()")
        if not found or not array_size(f, found[0]) or not is_slice(f, found[1]):
            continue
        (v, s), k = found, i + 1 + len(toks(f"x[..y.len()].{way}()"))
        zipped = [v, *toks(f".{way}().zip("), s, P[")"]]
        more = [*toks(".rev().zip("), s, *toks(".iter().rev())")]
        if ts[k : k + len(more)] == more and ts_at(ts, k + len(more)) == P["{"]:
            out = [ts[i], *zipped, *toks(".rev()")]
            return (out, k + len(more)) if has_part(rust, [*out, P["{"]]) else None
    return None


def of_lengths(f, rust, ts, i):  # rule 186
    """`for e in v[..s.len()].iter_mut() {` is `for (e, _) in v.iter_mut().zip(s) {`."""
    for way in ("iter", "iter_mut"):
        found = holes(ts, i, f"for _1 in _2[.._3.len()].{way}() {{")
        if found and array_size(f, found[1]) and is_slice(f, found[2]):
            e, v, s = found
            out = [*toks("for ("), e, *toks(", _) in"), v, *toks(f".{way}().zip("), s, *toks(") {")]
            return (out, i + len(toks(f"for e in v[..s.len()].{way}() {{"))) if has_part(rust, out) else None
    return None


def of_last(unit, file, f, name, rust, ts, i):  # rule 187
    """`let p = self.a[1..].iter().copied().rev().zip(self.b[1..].iter().copied().rev()); let q = (1..N).rev().zip(p);`, and then `q`, is
    `let q = self.a.iter().copied().zip(self.b).enumerate().skip(1);`, and then `q.rev()`."""
    first = "let _1 = self._2[1..].iter().copied().rev().zip(self._3[1..].iter().copied().rev()); let _4 = (1.."
    found = holes(ts, i, first)
    if not found or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
        return None
    (p, a, b, q), k = found, i + len(toks(first))
    n, last = ts_at(ts, k), [*toks(").rev().zip("), p, *toks(");")]
    if ts[k + 1 : k + 1 + len(last)] != last or p == q or any(bound_times(f, x) != 1 or reads(ts, x) != 2 for x in (p, q)):
        return None
    stop = k + 1 + len(last)
    use = next(m for m in range(stop, len(ts)) if ts[m] == q and ts[m - 1] != P["."])
    if not starts(ts, use + 1, ".map(") or has_prefix(ts, use) or use > block_end(ts, i) or f.params[:1] != [(word("self"), toks("&self"))]:
        return None
    if any(array_field(unit, file, f, name, x) != n for x in (a, b)):
        return None
    out = [word("let"), q, *toks("= self."), a, *toks(".iter().copied().zip(self."), b, *toks(").enumerate().skip(1);")]
    if not has_part(rust, out) or not has_part(rust, [q, *toks(".rev().map(")]):
        return None
    return [*out, *ts[stop:use], q, *toks(".rev()")], use + 1


def array_field(unit, file, f, name, field):
    """The size `N` in the type `[f64; N]` of the field `field` of the `struct S<const N: usize>`, in a function of `impl<const N: usize> S<N>`, or None."""
    kind = name.split("::")[0]
    found = [x.ts for x in items(unit.text[file], file in unit.rattle, True) if (x.kind, x.name) == ("struct", kind)]
    head = holes(found[0], 0, "struct _1<const _2: usize> {") if len(found) == 1 else None
    if not head or name.count("::") != 1:
        return None
    of = [x for x in split([t for t in found[0][9:-1] if t != word("pub")], P[","]) if x[:2] == [field, P[":"]]]
    n = type_names(f.block)
    fine = len(of) == len(n) == 1 and with_f64(of[0][2:]) == [*toks("[f64;"), head[1], P["]"]] and n[0][0] == word("const")
    return n[0][1] if fine and f.block[-4:] == [head[0], ("p", "<"), n[0][1], ("p", ">")] else None


def rust_item(unit, file, name, kind):
    """The Rust item that the name of a compared `struct` finds in the Rust file `file`, and the text of its file."""
    full = origin(unit, found_in(unit, file).get(name, f"{module(unit.rust[file])}::{name}"))
    for u in (unit, *ALL):
        for f in {f for (_, n), f in (*u.structs.items(), *u.enums.items()) if n == name and f in u.rust}:
            if f"{module(u.rust[f])}::{name}" == full:
                text = unit.text[f] if u is unit else LOADED.get(u.rust[f]) or (TREE["root"] / u.rust[f]).read_text()
                found = [x for x in items(text, False, True) if (x.kind, x.name) == (kind, name)]
                return (found[0], text) if len(found) == 1 else None
    return None


def derives_equal(unit, file, name, kind):
    """The Rust item `name`, if it derives `PartialEq` and no text can give it a different `==`."""
    found = rust_item(unit, file, name, kind)
    if not found or not any(word("PartialEq") in toks(x) and x.startswith("derive") for x in found[0].odd) or "PartialEq<" in found[1] + unit.text[file]:
        return None
    return found[0]


def equal_parts(unit, file, name, rust, ts, i):  # rule 151
    """`let c = self.m(..)?; if c.x == o.x && c.y == o.y {` is `if self.m(..)? == o {`."""
    if not starts(ts, i, "let") or not starts(ts, i + 2, "= self.") or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]):
        return None
    c, k = ts[i + 1], chain_end(ts, i + 3)
    found = holes(ts, k, "?; if _1._2 == _3._2 && _1._4 == _3._4 {")
    if not found or found[0] != c or ts.count(c) != 3 or k != end(ts, i + 6) or found[2] == c:
        return None
    out = [word("if"), *ts[i + 3 : k], *toks("? =="), found[2], P["{"]]
    if not any(rust[m : m + len(out)] == out for m in range(len(rust))):
        return None
    result = Generic(one(unit, file, "fn", f"{name.split('::')[0]}::{ts[i + 5][1]}"), False).result
    if not starts(result, 0, "-> Result<") or ts_at(result, 4) != P[","] or name[0] == "<":
        return None
    item = derives_equal(unit, file, result[3][1], "struct")
    parts = [x[x[0] == word("pub") :] for x in type_split(item.ts[item.ts.index(P["{"]) + 1 : -1], P[","]) if x] if item and P["{"] in item.ts else []
    if [x[0] for x in parts] != [found[1], found[3]]:
        return None
    return out, k + len(toks("?; if _1._2 == _3._2 && _1._4 == _3._4 {"))


def same_variant(unit, rust_file, rust, ts, i):  # rule 152
    """`matches!(v, E::V)` is `v == E::V`."""
    found = holes(ts, i, "matches!(_1, _2::_3)")
    after = (None, P["{"], P["&&"], ("p", "||"), P[")"], P[";"], P["}"], ("p", "=>"))
    if not found or ts_at(ts, i - 1) not in (word("if"), P["&&"], ("p", "||"), P["("], P["="], P["{"], P[";"]) or ts_at(ts, i + 9) not in after:
        return None
    v, e, _ = found
    out = [v, *toks("=="), *ts[i + 5 : i + 8]]
    if not any(rust[k : k + len(out)] == out for k in range(len(rust))):
        return None
    if (rust_file not in [f for (_, n), f in unit.enums.items() if n == e[1]]) or not (item := derives_equal(unit, rust_file, e[1], "enum")):
        return None
    if {P["("], P["="]} & {*item.ts} or item.ts.count(P["{"]) != 1:
        return None
    return out, i + 9


def with_star(ts):  # rule 155
    """The names that a pattern of `ts` binds, and that have a `*` before them at each other place."""
    spans, out = [*binding_spans(ts)], set()
    for n in {n for i, j in spans for n in ts[i:j] if n[0] == "id" and n not in KEYWORDS}:
        uses = [k for k, t in enumerate(ts) if t == n and not (ts_at(ts, k - 1) == ("p", "*") and has_prefix(ts, k))]
        if ts.count(n) > len(uses) and all(any(i <= k < j for i, j in spans) and ts_at(ts, k + 1) not in (P["("], P["::"]) for k in uses):
            out.add(n)
    return out


ON_LENT = {word(x) for x in ("push", "push_back", "get_mut", "is_none", "is_some")}


def of_captures(unit, file, name):  # rule 153
    """The fields, the parameter and the body of the closure that the Rattle `struct` stands for, or None."""
    parts = [x for x in items(unit.text[file], True, True) if name in re.findall(r"\w+", x.name)]
    call = f"<{name}<'a> as FnMut<("
    kinds = {("struct", name), ("impl for", f"<{name}<'a> as Drop>"), ("ghost", f"<{name}<'a> as Drop>::dropped"), ("signature", f"<{name}<'a> as Drop>::drop")}
    of_call = {("impl for", ""), ("type", "::Output"), ("ghost", "::pre"), ("ghost", "::post"), ("fn", "::call_mut")}
    rest = [x for x in parts if (x.kind, x.name) not in kinds]
    if any(not x.name.startswith(call) or (x.kind, x.name.split(">>")[-1]) not in of_call or x.name.count(">>") != 1 for x in rest) or not kinds - {(x.kind, x.name) for x in parts} <= {("ghost", f"<{name}<'a> as Drop>::dropped")}:
        return None
    made = {x.kind: x for x in parts if x.kind in ("struct", "fn", "type")}
    if len([x for x in parts if x.kind in made]) != 3 or made["type"].ts != toks("type Output = ();") or found_in(unit, file).keys() & {"FnMut", "Drop"}:
        return None
    ts = made["struct"].ts
    if ts[:6] != [word("struct"), word(name), *toks("<'a> {")]:
        return None
    fields = {}
    for x in type_split(ts[6:-1], P[","]):
        if x and (len(x) < 3 or x[1] != P[":"] or not (starts(x, 2, "&'a mut") or len(x) == 3 and x[2][1] in NUMBERS - {"Vec", "f64"})):
            return None
        fields |= {x[0]: starts(x, 2, "&")} if x else {}
    g = Generic(made["fn"], True)
    if len(g.params) != 2 or g.params[0] != (word("self"), toks("&mut self")) or g.params[1][1][:1] != [P["("]] or g.params[1][1][-2:] != toks(",)") or g.types or g.where or g.kept or g.local:
        return None
    r, of = g.params[1][0], list(g.body)
    first = [word("let"), r, P["="], r, *toks(". 0 ;")]
    if of[: len(first)] == first:
        of = of[len(first) :]
    elif any(t == r and not starts(of, k + 1, ". 0") for k, t in enumerate(of)):
        return None
    else:
        of = [t for k, t in enumerate(of) if of[k - 1] != r and (k < 2 or of[k - 2] != r)]
    return None if LEAVES & {*of} or r[0] != "id" else (fields, r, of)


def of_closure(unit, file, ts, i):  # rule 153
    """An argument `S { f: &mut x, b }` is the closure `|r| B`."""
    if ts[i][0] != "id" or not ts[i][1][0].isupper() or ts_at(ts, i + 1) != P["{"] or ts_at(ts, i - 1) not in (P["("], P[","]) or ts_at(ts, end(ts, i + 1)) != P[")"]:
        return None
    if ("struct", ts[i][1]) not in {(x.kind, x.name) for x in items(unit.text[file], True, True)} or not (made := of_captures(unit, file, ts[i][1])):
        return None
    fields, r, body = made
    given = {}
    for x in split(ts[i + 2 : end(ts, i + 1) - 1], P[","]):
        lent = len(x) == 5 and fields.get(x[0]) and starts(x, 1, ": &mut")
        if x and not lent and not (len(x) == 1 and fields.get(x[0]) is False):
            return None
        given |= {x[0]: x[-1]} if x else {}
    bound = {n for x in bindings(body) for n in x}
    if given.keys() != fields.keys() or any(v[0] != "id" or v in KEYWORDS or v == r or v in bound or v in body and v not in fields for v in given.values()) or r in bound:
        return None
    out, k = [], 0
    while k < len(body):
        t = body[k]
        if t != word("self"):
            if t in given.values() and ts_at(body, k - 1) != P["."]:
                return None
            out.append(t)
            k += 1
            continue
        f, after = ts_at(body, k + 2), ts_at(body, k + 3)
        if ts_at(body, k + 1) != P["."] or f not in fields:
            return None
        if fields[f] and after == P["."] and ts_at(body, k + 4) in ON_LENT and ts_at(body, k + 5) == P["("] and not has_prefix(body, k):
            pass
        elif fields[f] and ts_at(body, k - 1) == ("p", "*") and has_prefix(body, k) and after in (P["="], P[";"], P[")"]):
            out.pop()
        elif fields[f] or after in (P["."], P["["], P["="]) or after and after[0] == "p" and after[1][-1] == "=" and after[1] not in ("==", "!=", "<=", ">=") or ts_at(body, k - 1) == word("mut"):
            return None
        out.append(given[f])
        k += 3
    simple = P[";"] not in out and P["{"] not in out
    return [BAR, r, BAR, *(out if simple else [P["{"], *out, P["}"]])], end(ts, i + 1)


def last_binding(ts, i, v):
    """The place of the last `let`, `for` or closure before `i` that has the name `v`, if its block is open at `i`, or None."""
    made = [k for k, m in binding_spans(ts) if k < i and v in ts[k:m] and not (ts[k] == word("for") and i < find(ts, (P["{"],), m))]
    return made[-1] if made and is_open(ts, made[-1], i) else None


def is_list(ts, i, v):
    """Whether the text shows that `v` is a `Vec` at `i`: `let mut v: Vec<T> = ..` or `let mut v = vec![..]`."""
    k = last_binding(ts, i, v)
    return k is not None and any(starts(ts, k, x) for x in (f"let mut {v[1]}: Vec<", f"let mut {v[1]} = vec!["))


def has_sizes(unit, rust_file, f, name):
    """Whether the compared function `name` gives a `Vec` of numbers, and `f` has no other meaning for this name."""
    if name[0] != "id" or bound_times(f, name) or rust_file not in {u for (_, n), u in unit.functions.items() if n == name[1]}:
        return False
    result = Generic(one(unit, rust_file, "fn", name[1]), False).result
    return len(result) == 5 and result[:3] == toks("-> Vec<") and result[3][1] in NUMBERS - {"Vec"} and result[4] == ("p", ">")


def with_let(ts):  # rule 203
    """The names that one `let n = E;` binds, and that have each other place after it in its block, not as a call or a path."""
    spans, out = [*binding_spans(ts)], set()
    for i, j in spans:
        n = i + 1 + (ts_at(ts, i + 1) == word("mut"))
        name = ts_at(ts, n)
        if ts[i] != word("let") or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]) or name[0] != "id" or name in KEYWORDS or ts_at(ts, n + 1) not in (P["="], P[":"]) or ts_at(ts, j) != P["="]:
            continue
        stop = find(ts, (P[";"],), j)
        uses = [k for k, t in enumerate(ts) if t == name and k != n and ts_at(ts, k - 1) not in (P["."], P["::"])]
        alone = sum(name in ts[a:b] for a, b in spans) == 1
        if alone and all(k > stop and is_open(ts, i, k) and ts_at(ts, k + 1) not in (P["("], P["::"], ("p", "!")) for k in uses):
            out.add(name)
    return out


def of_all_numbers(unit, rust_file, f, rust, ts, i):  # rule 201
    """`(0..u64::MAX).zip(g(..)).map(|(a, b): (u64, u32)|` is `(0..).zip(g(..)).map(|(a, b): (u64, u32)|`, where `g` gives a `Vec` of numbers."""
    k = i + 10
    if not starts(ts, i, "(0..u64::MAX).zip(") or ts_at(ts, i - 1) != P["="] or ts_at(ts, k + 1) != P["("] or end(ts, k + 1) != end(ts, k - 1) - 1:
        return None
    last = end(ts, k - 1)
    head = holes(ts, last, ".map(|(_1, _2): (u64, u32)|")
    out = [*toks("(0..).zip("), *ts[k : last + 16]]
    if not head or head[0] == head[1] or not has_sizes(unit, rust_file, f, ts[k]) or not has_part(rust, out):
        return None
    return toks("(0..).zip("), k


def of_lent_list(rust, ts, i):  # rule 202
    """`.zip(y.iter_mut())` is `.zip(&mut y)`, where the text shows that `y` is a `Vec`."""
    found = holes(ts, i, ".zip(_1.iter_mut())")
    if not found or not is_list(ts, i, found[0]) or not has_part(rust, out := [*toks(".zip(&mut"), found[0], P[")"]]):
        return None
    return out, i + 9


def has_list_field(unit, file, rust_file, name, f, y, field):  # rule 202
    """Whether `y` is a parameter `&mut Self` or `&mut S` of `S::m`, without another binding, and `field` a field of the compared `struct S` with the type `Vec<..>`."""
    of = name.split("::")[0]
    if name.count("::") != 1 or name[0] == "<" or unit.structs.get((file, of)) != rust_file or re.search(r"\bfn\s+(into_iter|iter_mut|zip)\b", unit.text[rust_file] + unit.text[file]):
        return False
    if bound_times(f, y) != 1 or not {(y, tuple(toks(x))) for x in ("&mut Self", f"&mut {of}")} & {(p, tuple(t)) for p, t in f.params}:
        return False
    found = [x.ts for x in items(unit.text[rust_file], False, True) if (x.kind, x.name) == ("struct", of)]
    if len(found) != 1 or found[0][2:3] != [P["{"]]:
        return False
    row = [x for x in type_split([t for t in found[0][3:-1] if t != word("pub")], P[","]) if x[:2] == [field, P[":"]]]
    return len(row) == 1 and row[0][2:4] == toks("Vec<") and row[0][-1] == ("p", ">")


def of_lent_field(unit, file, rust_file, name, f, rust, ts, i):  # rule 202
    """`.zip(y.f.iter_mut())` is `.zip(&mut y.f)`, where the field `f` is a `Vec`."""
    found = holes(ts, i, ".zip(_1._2.iter_mut())")
    if not found or not has_part(rust, out := [*toks(".zip(&mut"), found[0], P["."], found[1], P[")"]]) or not has_list_field(unit, file, rust_file, name, f, *found):
        return None
    return out, i + 11


def gives_list(unit, rust_file, name, f, ts, i, x):  # rule 204
    """Whether the text shows that `x` is a slice or a `Vec` at `i`: a parameter `&[T]`, or the value of a compared function of the Rust file that gives a `Vec`."""
    if bound_times(f, x) != 1:
        return False
    if any(p == x for p, _ in f.params):
        return any(p == x and t[:2] == toks("&[") and end(t, 1) == len(t) for p, t in f.params)
    k = last_binding(ts, i, x)
    if k is None or ts[k] != word("let"):
        return False
    k += 1 + (ts_at(ts, k + 1) == word("mut"))
    if ts[k : k + 2] != [x, P["="]]:
        return False
    value, of = ts[k + 2 : find(ts, (P[";"],), k)], name.split("::")[0]
    g, want = value[0], "-> Vec<"
    if starts(value, 0, "self.") and ts_at(value, 3) == P["."] and ts_at(value, 5) == P["("] and value[-1:] == [("p", "?")] and end(value, 5) == len(value) - 1:
        fields = [y.ts for y in items(unit.text[rust_file], False, True) if (y.kind, y.name) == ("struct", of)]
        typed = [[t for t in y if t != word("pub")] for y in type_split(fields[0][3:-1], P[","])] if len(fields) == 1 and fields[0][2:3] == [P["{"]] else []
        owner = [y[2][1] for y in typed if len(y) == 3 and y[:2] == [value[2], P[":"]] and y[2][0] == "id"]
        g, want = word(f"{owner[0]}::{value[4][1]}") if owner else g, "-> Result<Vec<"
    elif g[0] != "id" or ts_at(value, 1) != P["("] or end(value, 1) != len(value) or bound_times(f, g):
        return False
    if rust_file not in {u for (_, n), u in unit.functions.items() if n == g[1]}:
        return False
    return starts(Generic(one(unit, rust_file, "fn", g[1]), False).result, 0, want)


# The function of rule 204. Rattle proves its `requires` at each call, also in a function that can panic.
HAS_ROOM = "fn has_room(_first: u32, _count: usize, _most: u32) requires { _first + _count < _most } { }"


def has_room(unit, file, f):  # rule 204
    """Whether the name `has_room` in the body `f` of the Rattle file is the function with the text `HAS_ROOM`."""
    full, name = found_in(unit, file).get("has_room"), word("has_room")
    homes = [r for r, path in unit.rattle.items() if full == f"{module(path)}::has_room"]
    if len(homes) != 1 or bound_times(f, name):
        return False
    made = one(unit, homes[0], "fn", "has_room")
    return made.total and made.ts == toks(HAS_ROOM)


def without_end(unit, file, rust_file, name, f, rust, ts, i):  # rule 204
    """`has_room(n, x.len(), N); for p in (n..N).zip(x) {` is `for p in (n..).zip(x) {`."""
    if not starts(ts, i, "has_room(") or ts_at(ts, i - 1) not in (None, P["{"], P["}"], P[";"]) or ts_at(ts, i + 2)[:2] != ("i", 0) and ts[i + 2][0] != "id":
        return None
    first, found = ts[i + 2], holes(ts, i + 3, ", _1.len(), _2);")
    if not found or not has_room(unit, file, f):
        return None
    x, last = found
    homes = [q for (_, n), q in unit.consts.items() if n == last[1]]
    if len(homes) != 1 or bound_times(f, last) or one(unit, homes[0], "const", last[1]).ts[2:4] != toks(": u32") or not gives_list(unit, rust_file, name, f, ts, i, x):
        return None
    j = i + 3 + len(toks(", _1.len(), _2);"))
    loop = ts_at(ts, j) == word("for")
    if not loop and not starts(ts, j, "let") and not starts(ts, j, "if let"):
        return None
    k = find(ts, (word("in") if loop else P["="],), j) + 1
    m = k + 8
    if ts[k:m] != [P["("], first, ("p", ".."), last, *toks(").zip(")]:
        return None
    m += ts_at(ts, m) == P["&"]
    if ts[m : m + 2] != [x, P[")"]]:
        return None
    m += 2
    if first[0] == "id":
        typed, stop = f.known_type(first, (), ts), m
    elif loop:
        typed, stop = placed_number(f, rust, ts, j, k, m), m + 1
    else:
        of = ts_at(ts, m + 1)
        typed = of in map(word, ("map", "filter_map", "find_map")) and starts(ts, m, f".{of[1]}(|(") and end(ts, m + 4) == m + 9 + (ts_at(ts, m + 7) == P["&"])
        stop = end(ts, m + 4) + 4
        typed = typed and starts(ts, stop - 4, ": (u32,")
    out = [*ts[j:k], P["("], first, ("p", ".."), *toks(").zip(")]
    return (out, k + 8) if typed and has_part(rust, [*out, *ts[k + 8 : stop]]) else None


def placed_number(f, rust, ts, j, k, m):  # rule 204
    """Whether the block of `for (r, p) in .. {` at `j` has `if let Some(s) = v.get_mut(E) { *s = r; }`, where `let mut v = vec![0_u32; E];` shows the type of `r`."""
    r = ts_at(ts, j + 2)
    if ts_at(ts, j + 1) != P["("] or r[0] != "id" or ts_at(ts, j + 3) != P[","] or ts_at(ts, m) != P["{"] or bound_times(f, r) != 1:
        return False
    for n in range(m, end(ts, m)):
        s, v = ts_at(ts, n + 4), ts_at(ts, n + 7)
        if not starts(ts, n, "if let Some(") or not v or not starts(ts, n + 5, ") =") or not starts(ts, n + 8, ".get_mut(") or bound_times(f, s) != 1:
            continue
        a, of = end(ts, n + 10), last_binding(ts, j, v)
        if ts[a : a + 7] != [P["{"], ("p", "*"), s, P["="], r, P[";"], P["}"]] or of is None:
            continue
        made = ts[of : of + 9]
        if made == [*toks("let mut"), v, *toks("= vec![0_u32;")] and has_part(rust, made):
            return True
    return False


def has_list(unit, rust_file, f, ts, i, x, field):  # rule 206
    """Whether the text shows that `x.field` is a `Vec` at `i`: `let mut x = S { .. }`, and a compared struct `S` of the Rust file has `field: Vec<T>`."""
    k = last_binding(ts, i, x)
    if bound_times(f, x) != 1 or k is None or ts[k : k + 4] != [*toks("let mut"), x, P["="]] or ts_at(ts, k + 5) != P["{"]:
        return False
    made = [y.ts for y in items(unit.text[rust_file], False, True) if (y.kind, y.name) == ("struct", ts[k + 4][1])]
    if len(made) != 1 or rust_file not in {q for (_, n), q in unit.structs.items() if n == ts[k + 4][1]} or made[0][2:3] != [P["{"]]:
        return False
    return any(y[:4] == [field, P[":"], *toks("Vec<")] for y in type_split(made[0][3:-1], P[","]))


def emptied(unit, rust_file, f, rust, ts, i):  # rule 206
    """`let p = x.v.drain(..).map(C).collect::<A>()?; x.v.clear();` is the same without `x.v.clear();`."""
    found = holes(ts, i, "_1._2.clear();")
    if not found or ts_at(ts, i - 1) != P[";"]:
        return None
    x, v = found
    j = next((k for k in range(i - 1, -1, -1) if ts[k] == word("let") and find(ts, (P[";"],), k) == i - 1), None)
    if j is None or ts_at(ts, j - 1) not in (None, P["{"], P["}"], P[";"]):
        return None
    if ts[j + 1][0] != "id" or not starts(ts, j + 2, f"= {x[1]}.{v[1]}.drain(..).map("):
        return None
    k = end(ts, j + 13)
    if not starts(ts, k, ".collect::<") or ts[i - 4 : i] != toks("()?;") or ts[i - 5] not in (("p", ">"), ("p", ">>")) or P["("] in ts[k : i - 4]:
        return None
    return ([], i + 8) if has_list(unit, rust_file, f, ts, i, x, v) and has_part(rust, ts[j:i]) else None


def generic_function(unit, file, name, used, kind="fn", rust_file=None):
    """Compares a function, or with `kind` "signature" one that has no body."""
    rust_file = rust_file or unit.functions[file, name]
    item = one(unit, file, kind, name)
    of_rust = one(unit, rust_file, kind, name)
    if kind == "fn" and item.total and starts(item.ts, len(item.ts) - 5, ".leak() }"):  # rule 122
        made = one_time(of_rust.ts) if found_in(unit, rust_file).get("OnceLock") == "std::sync::OnceLock" else None
        if made:
            block, of_rust = of_rust.block, Item(of_rust.kind, of_rust.name, made, of_rust.span)
            of_rust.block = block
    if kind == "fn" and word("dyn") in of_rust.ts and (made := with_keys(of_rust.ts)) != of_rust.ts:  # rule 168
        block, of_rust = of_rust.block, Item(of_rust.kind, of_rust.name, made, of_rust.span)
        of_rust.block = block
    if kind == "fn" and any(starts(of_rust.ts, k, "fn(") for k in range(len(of_rust.ts))) and (made := with_number(with_table(of_rust.ts, item.ts), item.ts)) != of_rust.ts:
        block, of_rust = of_rust.block, Item(of_rust.kind, of_rust.name, made, of_rust.span)  # rules 197 and 198
        of_rust.block = block
    a, b = Generic(of_rust, False), Generic(item, True)
    for x in a.renamed:  # rule 76
        full = found_in(unit, file).get(x[1], "").split("::")
        if len(full) < 2 or full[0] not in crates() or x in b.bound() or any(x in n for n in bindings(b.body or []) if not b.pathed(n, x)):
            raise Differs(f"the Rattle file has no import `{x[1]}` that stands for the one in the body of `{name}`")
        path = toks("::".join(full))
        b.body = sum((path if t == x and ts_at(b.body, i - 1) not in (P["."], P["::"]) else [t] for i, t in enumerate(b.body or [])), [])
    full = toks("core::cmp::Ordering")
    if any(starts(a.body or [], k, "core::cmp::Ordering::") for k in range(len(a.body or []))) and found_in(unit, file).get("Ordering") == "core::cmp::Ordering":  # rule 125
        if "Ordering" in found_in(unit, rust_file) or word("core") in b.bound():
            raise Differs(f"`Ordering` in `{name}` can be another type")
        b.body = sum((full if t == full[-1] and ts_at(b.body, i - 1) != P["::"] and ts_at(b.body, i + 1) == P["::"] else [t] for i, t in enumerate(b.body or [])), [])
    if a.arrays or b.arrays:  # rule 124
        if any(starts(ts, k, "fn get_mut") for f in unit.text for ts in [list(lex(unit.text[f], True)[0])] for k in range(len(ts))):
            raise Differs("a file has a function `get_mut`, so the length of its result is not known")
    if kind == "fn" and item.total == ((file, name) in unit.partial):
        if item.total:
            raise Differs("the Rattle function is `#[total]`, so it must not be in `partial`")
        raise Differs("the Rattle function is not `#[total]`, so its proof does not say that it ends")
    for n, pattern, start in b.pending:  # rule 66
        if n >= len(a.params) or a.params[n][0] != ("pattern", show(pattern)):
            break
        if b.body[: len(start)] != start:
            raise Differs(f"the first `let` of `{name}` is not understood")
        b.params[n] = (("pattern", show(pattern)), b.params[n][1])
        b.patterns.append(pattern)
        b.body = b.body[len(start) :]
    if kind == "signature":  # The name of a parameter has no meaning there.
        a.params = [(y if p == ("id", f"_{y[1]}") else p, t) for (p, t), (y, _) in zip(a.params, b.params)] + a.params[len(b.params) :]
    for n, ((_, t), (_, u)) in enumerate(zip(a.params, b.params)):  # rule 87
        if starts(t, 0, "impl IntoIterator<Item =") and u[:1] == [P["["]] and end(u, 0) == len(u) and u[-3] == P[";"] and u[-2][0] == "i":
            if generic_text(unit, rust_file, t[5:-1], used) == generic_text(unit, file, u[1:-3], used):
                a.params[n] = (a.params[n][0], [*u[:1], *t[5:-1], *u[-3:]])
    if starts(a.result, 0, "-> impl Iterator<Item =") and a.result[-1] == ("p", ">") and b.result[:1] == [P["->"]]:  # rule 102
        body = b.body or [("p", "?")]
        fixed_ = not any(t in body for t in (("p", "?"), word("return"))) and not any(t[0] == "id" and t[1] in GUESSED or of_use(body, n) for n, t in enumerate(body))
        if fixed_ and gives(b.result[1:], a.result[6:-1]) and generic_text(unit, file, a.result[6:-1], used) == generic_text(unit, rust_file, a.result[6:-1], used):
            a.result = b.result
    if [p for p, _ in a.params] != [p for p, _ in b.params]:
        raise Differs("the names of the parameters are not the same")
    if b.heads != [toks(x) for x in unit.closures.get((file, name), ())]:
        raise Differs(f"`closures` in `units.py` must have {'; '.join(spell(x) for x in b.heads) or 'nothing'}")
    typed = [generic_text(unit, rust_file, x, used) for x in a.heads]
    theirs = [(x, generic_text(unit, file, x, used)) for x in b.heads]
    if [x for _, x in theirs if x in typed] != typed:
        raise Differs(f"a closure of `{name}` has a type in Rust that it does not have in Rattle")
    for head, guess, code in b.guesses:
        if generic_text(unit, file, head, used) not in typed and not (guess == [("p", "?")] and typed_call(unit, file, b, head, code)):
            raise Differs(f"a closure of `{name}` has a type in Rattle that `{show(guess)}` can depend on")
    for f in b.calls:  # rule 65
        if (file, f[1]) not in unit.functions or f in b.bound() or any(f in n for n in bindings(b.body or [])):
            raise Differs(f"no type in `{name}` shows what the value of `{f[1]}` is")
        if (g := Generic(one(unit, file, "fn", f[1]), True)).types or word("impl") in g.result:
            raise Differs(f"the signature of `{f[1]}` does not give one type to the closure of `{name}`")
    for f, result in b.passed:  # rule 117
        full = f"{name.split('::')[0]}::{f}"
        if name[0] == "<" or (file, full) not in unit.functions:
            raise Differs(f"no unit compares `{f}`, which takes a closure of `{name}`")
        of = [t for p, t in Generic(one(unit, file, "fn", full), True).params if p != word("self")]
        if len(of) != 1 or not starts(of[0], 0, "impl Fn(") or of[0][end(of[0], 2) :] != [P["->"], *result]:
            raise Differs(f"the signature of `{f}` does not give the type `{show(result)}` to the closure of `{name}`")
    for own, f, types, result in b.taking:  # rule 156
        full = f"{owner_name(name) or ''}::{f[1]}" if own else f[1]
        plain = not own and (file, full) in unit.fixed and rust_shape(unit, rust_file, file, full, types, result, used)
        if (file, full) not in unit.functions and not plain or not own and (f in b.bound() or any(f in n for n in bindings(b.body or []))) or own and name[0] == "<":
            raise Differs(f"no unit compares `{f[1]}`, which takes a closure of `{name}`")
        g = Generic(one(unit, file, "fn", full), True)
        of = g.params[-1][1] if g.params else []
        of = of[of[:1] == [word("mut")] :]
        fine = starts(of, 0, "impl") and ts_at(of, 1) in map(word, ("Fn", "FnMut", "FnOnce")) and ts_at(of, 2) == P["("]
        given = [x for x in type_split(of[3 : end(of, 2) - 1], P[","]) if x] if fine else None
        if given != types or of[end(of, 2) :] != [P["->"], *result] or {x[0] for x in g.types} & {t for x in (*types, result) for t in x}:
            raise Differs(f"the signature of `{f[1]}` does not give these types to the closure of `{name}`")
    for first in b.folds:  # rule 115
        value = generic_text(unit, file, first, used)
        if len(value) != 1 or value[0][0] != "f" or has_f32(unit, file):
            raise Differs(f"no type in `{name}` shows what `fold` gives to its closure")
    for f, x in ((rust_file, a), (file, b)):
        hidden = {n[1] for n in (*x.local, *x.inner)} & set(found_in(unit, f))
        if hidden:
            raise Differs(f"a constant or a function in the body has the name of an item: {', '.join(sorted(hidden))}")
        x.body = x.body and scan(x.body, functools.partial(in_core, unit, f))
    if a.body and b.body:
        if (file, name) in unit.no_overflow:
            b.body = without_wrapping(unit, file, name, b, a.body)
        b.body = scan(b.body, functools.partial(of_twin, unit, file, name, ()))
        paths = {t for n, t in enumerate(a.body) if a.body[n - 2 : n] == toks("fmath::")}
        bound = {*b.bound(), *sum(bindings(b.body), [])}
        own = {f for f in paths & bound if bound_times(b, f) == 1 and has_part(b.body, [word("let"), f, P["="], f])}
        b.body = scan(b.body, functools.partial(of_fmath, unit, file, paths - (bound - own), own))
        if toks(unit.fixed.get((file, "call_failed"), "")) == CALL_FAILED:
            b.body = scan(b.body, failed_call)
        b.body = of_visit(unit, file, of_low_half(unit, file, of_signs(unit, file, rust_file, b)))
        a.body, b.body = same_place(unit, rust_file, name, a), open_end(unit, file, name, a.body, b)
        b.body = of_kept(unit, file, rust_file, of_plain(unit, file, b.body))
        if not {"Some", "None", "Option", "Ordering"} & {*found_in(unit, rust_file)} and found_in(unit, file).get("Ordering") == "core::cmp::Ordering":
            b.body = scan(b.body, functools.partial(of_min_by, b))
        b.body = scan(b.body, functools.partial(of_count, unit, rust_file, a.body, b))
        a.body, b.body = scan(a.body, range_test), scan(b.body, range_test)
        b.body = scan(scan(b.body, in_range), functools.partial(finite_arrays, unit, file, rust_file, a.body))
        if not {"Some", "None", "Option"} & {*found_in(unit, rust_file), *found_in(unit, file)}:
            b.body = scan(b.body, functools.partial(match_option, a.body))
        b.body = scan(less_one(b.body), functools.partial(of_steps, a.body))
        if found_in(unit, file).get("Entry") == "std::collections::hash_map::Entry":
            b.body = scan(b.body, by_entry)
        b.body = root_of_dot(unit, file, b.body)
        b.body = scan(b.body, functools.partial(of_arrays, unit, file, name, b.body))
        b.body = scan(scan(b.body, functools.partial(chained, b)), functools.partial(largest_pair, unit, rust_file, b, a.body))
        if not {"Vec"} & {*found_in(unit, rust_file)} and found_in(unit, file).get("Vec", "std::vec::Vec") == "std::vec::Vec":
            b.body = pushed(b, a.body, b.body)
        if not {"Vec", "Ok", "Err"} & {*found_in(unit, rust_file)} and found_in(unit, file).get("Vec", "std::vec::Vec") == "std::vec::Vec" and not {word("Vec"), word("Ok"), word("Err")} & {*a.bound(), *b.bound()}:
            b.body = scan(b.body, functools.partial(of_match_and_then, a.body))
            a.body, b.body = scan(a.body, collected), scan(b.body, collected)
        if not any(OWN_GATHER.search(unit.text[x]) for x in (rust_file, file)) and "Vec" not in found_in(unit, rust_file) and found_in(unit, file).get("Vec", "std::vec::Vec") == "std::vec::Vec" and not word("Vec") in a.bound():
            b.body = scan(b.body, functools.partial(gathered, unit, rust_file, b, a.body))
        if not any(OWN_SORT.search(unit.text[x]) for x in (rust_file, file)):
            b.body = scan(b.body, functools.partial(sorted_pairs, unit, file, b, a.body))
        if "Some" not in {*found_in(unit, rust_file), *found_in(unit, file)} and not own_steps(unit.text[rust_file]) and not own_steps(unit.text[file]):
            while (made := scan(b.body, functools.partial(of_zip, a.body))) != b.body:  # A loop can be in another one.
                b.body = made
            b.body = scan(b.body, functools.partial(of_find, a.body))
        if not re.search(OWN_ITEMS, unit.text[rust_file] + unit.text[file]):
            b.body = scan(b.body, functools.partial(of_skip, b, a.body))
            b.body = scan(b.body, functools.partial(of_numbered, b, a.body))
            b.body = scan(b.body, functools.partial(of_all, a.body))
            b.body = scan(b.body, functools.partial(of_no_start, unit, file, b))
            b.body = scan(b.body, functools.partial(in_places, unit, file, b, a.body))
            b.body = of_found(unit, file, b, a.body)
            b.body = scan(b.body, functools.partial(paired, b, a.body))
            b.body = scan(b.body, functools.partial(of_ends, b, a.body))
            b.body = scan(b.body, functools.partial(of_lengths, b, a.body))
            b.body = scan(b.body, functools.partial(of_last, unit, file, b, name, a.body))
        if not re.search(OWN_WALKS, unit.text[rust_file] + unit.text[file]) and not {"Some", "None", "Option", "Vec"} & {*found_in(unit, rust_file), *found_in(unit, file)}:
            b.body = scan(b.body, functools.partial(of_flattened, unit, file, b, a.body))
            b.body = scan(b.body, functools.partial(of_fold, a.body))
            b.body = scan(b.body, functools.partial(of_nested_folds, a.body))
            b.body = scan(b.body, functools.partial(of_nested_all, b, a.body))
            b.body = scan(b.body, functools.partial(of_two_loops, b, a.body))
        if not re.search(r"\bfn\s+(flat_map|saturating_sub)\b", unit.text[rust_file] + unit.text[file]):
            b.body = scan(b.body, functools.partial(of_range_rest, a.body))
        b.body = scan(b.body, functools.partial(of_named, b, a.body))
        if not re.search(OWN_REDUCE, unit.text[rust_file] + unit.text[file]) and not {"Some", "None", "Option", "Vec"} & {*found_in(unit, rust_file), *found_in(unit, file)}:
            b.body = scan(b.body, functools.partial(of_reduce, unit, file, name, b, a.body))
        if not {"Vec", "vec"} & {*found_in(unit, rust_file)} and found_in(unit, file).get("Vec", "std::vec::Vec") == "std::vec::Vec":
            b.body = scan(b.body, functools.partial(of_all_numbers, unit, rust_file, b, a.body))
            b.body = scan(b.body, functools.partial(of_lent_list, a.body))
            b.body = scan(b.body, functools.partial(of_lent_field, unit, file, rust_file, name, b, a.body))
            b.body = scan(b.body, functools.partial(emptied, unit, rust_file, b, a.body))
            b.body = scan(b.body, functools.partial(without_end, unit, file, rust_file, name, b, a.body))
        b.body = scan(b.body, functools.partial(equal_parts, unit, rust_file, name, a.body))
        b.body = scan(b.body, functools.partial(same_variant, unit, rust_file, a.body))
        b.body = scan(b.body, functools.partial(of_closure, unit, file))
        a.body = last_visit(a)
        a.body, b.body = (loops(x.body, x.result) for x in (a, b))
        if word("sort_floats") in b.body and word("sort_floats") not in {*b.bound(), *sum(bindings(b.body), [])} and sorts_floats(unit, file):
            b.body = scan(b.body, sort_call)
        b.body = scan(scan(b.body, functools.partial(lent, unit, file)), functools.partial(turbofish, unit, file, rust_file))
        a.body = scan(a.body, functools.partial(empty, unit, rust_file))
        a.body = scan(a.body, functools.partial(added_to, unit, rust_file, b.body))
        without_types(unit, rust_file, a, b)

    for f, g in ((rust_file, a), (file, b)):
        whole = g.every()
        found = [(t, of_item(unit, f, whole, i)) for i, t in enumerate(whole) if t[0] == "id" and (not t[1].startswith("fmath_") or t[1] in OF_FMATH)]
        paths = [whole[x[0]] for _, x in found if x]
        hidden = {n for n in paths if n in g.inner | g.inside or n in g.bound()}
        hidden |= {n for x in bindings(g.body or []) for n in x if n in paths and not Generic.pathed(x, n)}
        if hidden:  # In the other text, the name without its path would be the local one.
            raise Differs(f"the body binds the last name of a path: {show(sorted(hidden))}")

    def same(what, x, y, body=(None, None)):
        x, y = (generic_text(unit, f, z, used, g) for f, z, g in zip((rust_file, file), (x, y), body))
        equal(f"{what} are not the same", x, aligned(x, y))

    def listed(parts):
        return sum(([*x, P[","]] for x in parts), [])

    same("the heads of the `impl` blocks", a.block, b.block)
    constant = a.start[:1] == [word("const")] and b.start[:1] != [word("const")]  # rule 70
    same("the first words", a.start[constant:], b.start)
    same("the type parameters", listed(a.types), listed(b.types))
    same("the types of the parameters", listed(t for _, t in a.params), listed(t for _, t in b.params))
    same("the types of the results", a.result, b.result)
    same("the bounds after `where`", listed(a.where), listed(b.where))
    same("the constants of the bodies", listed(a.kept), listed(b.kept))
    same("the bodies", a.body or [], b.body or [], (a, b))
    names = {x[x[0] == word("const")][1] for x in (*a.types, *type_names(a.block))}
    for f in (rust_file, file):
        hidden = names & set(found_in(unit, f))
        if hidden:
            raise Differs(f"a type parameter has the name of an item: {', '.join(sorted(hidden))}")
    of_rattle = found_in(unit, file)
    if word("ExactClone") in item.ts and of_rattle.get("ExactClone") != "core::clone::ExactClone":  # rule 114
        raise Differs("`ExactClone` is not the one of `core`")
    if "Drop" in of_rattle or of_rattle.get("Unconditional", UNCONDITIONAL) != UNCONDITIONAL:  # rule 26
        raise Differs("`Drop` or `Unconditional` is not the one of `core`")
    same_names(unit, file, rust_file, name, a.every(), b.every(), used, a.params, with_star(a.body or []) | with_let(a.body or []))
    methods(unit, [*listed(a.kept), *(a.body or [])], rust_file, name)


def type_names(block):
    """The type parameters of `impl<T: A, const N: usize> ..`."""
    return [x for x in type_split(block[2 : angles(block, 1) - 1], P[","]) if x] if block[1:2] == [("p", "<")] else []


UNCONDITIONAL = "core::marker::Unconditional"


def owner_of(unit, file, ts, i, name):
    """The type `S` of the path `S::n`, where `n` is at `i` in the Rust function or constant `name`, or None."""
    s = ts_at(ts, i - 2)
    if ts_at(ts, i - 1) != P["::"] or not s or ts_at(ts, i - 3) == P["::"]:
        return None
    if s == word("Self") and "::" in name and name[0] != "<":
        return name.split("::")[0]
    own = [x for x in items(unit.text[file], False, True) if x.kind in ("struct", "enum") and x.name == s[1]]
    return s[1] if own else None


# The traits whose `impl` gives a type only the methods that it writes, or those of `OF_VALUES`.
SIMPLE = {f"{x}{y}" for x in ("Add", "Sub", "Mul", "Div", "Rem") for y in ("", "Assign")}
SIMPLE |= {"Neg", "Not", "Deref", "Index", "IndexMut", "From", "Default", "Clone", "Copy", "PartialEq", "Eq", "FromIterator"}
# The methods that `core` and `std` can give to a value of a type of a file.
OF_VALUES = set("""clone clone_from eq ne cmp partial_cmp lt le gt ge max min clamp hash hash_slice into try_into borrow borrow_mut to_owned
    clone_into type_id as_ref as_mut to_string by_ref fmt default deref deref_mut index index_mut drop""".split())


def numbers_only(f):
    """The full names of the traits of rule 29 that only types of numbers have, or that have no function `f`."""
    out = set()
    for u in ALL:
        for (r, n), text in u.rattle_only.items():
            if n[0] == "<" or only_kind(n, text) == "struct" or any(m.endswith(f" as {n}>") for _, m in u.impls):
                continue
            of = {m[1:].split(" as ")[0] for x, m in u.rattle_only if x == r and m.endswith(f" as {n}>")}
            if of <= {"f64", *WHOLE} or word(f) not in toks(u.rattle_only[r, n]):
                out.add(f"{module(u.rattle[r])}::{n}")
    return out


OF_F64 = {"abs", "sqrt", "floor", "ceil", "mul_add", "is_nan", "is_finite", "to_bits"}  # Functions of `impl f64` in Rust.


def no_method(unit, owner, f):  # rule 67
    """Whether the Rattle texts have no method `f` for a value of the compared type `owner`."""
    if owner not in {n for _, n in (*unit.structs, *unit.enums)} or f in OF_VALUES:
        return False
    types = {f"{module(u.rattle[r])}::{n}" for u in ALL for r, n in (*u.functions, *u.structs, *u.enums, *u.consts, *u.types) if r in u.rattle}
    types |= numbers_only(f)
    every = []
    for r in unit.rattle:
        here = module(unit.rattle[r])
        for full in found_in(unit, r).values():  # An import can be a trait.
            if full not in types and not full.startswith(("core::", f"{here}::")):
                return False
        every += items(unit.text[r], True, True)
    traits = {x.name for x in every if x.kind == "trait"}
    for x in every:
        if x.kind in ("fn", "signature") and x.name.split("::")[-1] == f:
            if x.name[0] == "<" or x.name.split("::")[0] in {owner, *traits}:
                return False
        if x.kind == "impl for":
            of, _, trait = x.name[1:-1].partition(" as ")
            if owner not in re.findall(r"\w+", of):
                continue
            if re.sub(r"<.*", "", trait).split("::")[-1] not in SIMPLE:
                return False
            if trait.split("::")[-1] == "Deref":
                to = [y.ts for y in every if y.kind == "type" and y.name == f"{x.name}::Target"]
                if len(to) != 1 or to[0][:3] != toks("type Target =") or to[0][3][1] == owner or not no_method(unit, to[0][3][1], f):
                    return False
    return True


@functools.lru_cache(None)
def seen_in(text, path, name):
    """The start of the names of the Rust modules that can call the function `name` of a file. In another module, Rust does not take it."""
    ts = list(lex(text, True)[0])
    at = {(x.kind, x.name): x.span[0] for x in items(text, False, True)}.get(("fn", name))
    if name[0] == "<" or at is None or ts_at(ts, at - 1) == word("pub"):
        return ""
    if starts(ts, at - 4, "pub(super)"):
        return f"{module(path).rpartition('::')[0]}::"
    return "" if ts_at(ts, at - 1) == P[")"] else f"{module(path)}::"


@functools.lru_cache(None)
def types_of(text):
    """The names of the `struct` and `enum` items of a Rust file."""
    return {x.name for x in items(text, False, True) if x.kind in ("struct", "enum")}


@functools.lru_cache(None)
def traits_of(text):
    """The names of the traits of a Rust file."""
    return {x.name for x in items(text, False, True) if x.kind == "trait"}


@functools.lru_cache(None)
def head_of(text, name):
    """[`Generic`] of a Rust function without its body, or None."""
    return next((without_body(x) for x in items(text, False, True) if (x.kind, x.name) == ("fn", name)), None) if text else None


def arguments(ts):
    """The arguments `ts` of a call, or None where a `<` or a `|` can hide a comma."""
    out, i = [[]], 0
    while i < len(ts):
        if ts[i] == BAR and all(t in (word("move"), P["&"], word("mut")) for t in out[-1]):  # The head of a closure.
            j = next((k for k in range(i + 1, len(ts)) if ts[k] == BAR), None)
        elif ts[i] in (BAR, ("p", "<")) or ts[i] == word("move") and out[-1]:
            return None
        elif ts[i] == P[","]:
            out.append([])
            i += 1
            continue
        else:
            j = end(ts, i) - 1 if ts[i] in CLOSE else i
        if j is None:
            return None
        out[-1] += ts[i : j + 1]
        i = j + 1
    return [x for x in out if x]


def owner_name(name):
    """The type `S` of `S::f` and of `<S as T>::f`, or None."""
    made = re.fullmatch(r"<&?(\w+)(?:<.*>)? as .*>::\w+|(\w+)::\w+", name)
    return (made[1] or made[2]) if made else None


def modules_seen(texts):
    """For each Rust file, the files that can give it a type. `texts` has the text of each file of the two crates, by its path.

    A file can have a value of a type only if its text names the module of the type, or a module that sees it in the same way.
    A name of the root of a crate, or of `super`, is of the modules in the `use` that has it there, or of the whole root file.
    A crate `scx_x` that `texts` does not have can give a value of each type of the crates before that of the file: it can depend on them."""
    stem = {p: p.split("/")[-2] if p.endswith("/mod.rs") else p.split("/")[-1][:-3] for p in texts}
    cut = {p: without_tests(list(lex(x, True)[0])) for p, x in texts.items() if stem[p] != "tests"}
    named, sees = {}, {}

    def of_crate(p):
        return SCX_CRATES.index(p.split("/")[1])

    def above(p):
        """The files of the parent of the module `p`, of the parent of that one, and so on. In a module inside a file, `super` is nearer."""
        folder, out = p.rsplit("/", 2 if p.endswith("/mod.rs") else 1)[0], []
        while folder.count("/") > 1:
            q = next((q for q in (f"{folder}/mod.rs", f"{folder}/lib.rs", f"{folder}.rs") if q in cut), None)
            out, folder = [*out, *([q] if q else [])], folder.rpartition("/")[0]
        return out

    for p in cut:
        named.setdefault(stem[p], set()).add(p)
    for p, ts in cut.items():
        out = {q for t in ts if t[0] == "id" and t[1] != "lib" for q in named.get(t[1], ())}
        for i, t in enumerate(ts):
            if t[1] not in ("crate", "super", "scx_num", *OTHER_CRATES) or ts_at(ts, i + 1) != P["::"]:
                continue
            group = ts[i + 2] == P["{"]
            inner = split(ts[i + 3 : end(ts, i + 2) - 1], P[","]) if group else [ts[i + 2 : i + 3]]
            folder = {c.replace("-", "_"): f"crates/{c}/src/" for c in SCX_CRATES}.get(t[1], "/".join(p.split("/")[:3]) + "/")
            roots = [f"{folder}lib.rs"] if t[1] != "super" else above(p)[: 1 + sum(ts[i - 2 * n] == word("super") for n in range(1, i // 2 + 1) if all(ts[i - 2 * m] == word("super") for m in range(1, n + 1)))]
            for x in inner:
                if x and x[0][1] not in named and x[0] != word("super"):  # The loop also comes to a second `super`.
                    for q in roots:
                        root = cut.get(q, [])
                        uses = [root[k : find(root, (P[";"],), k)] for k in range(len(root)) if root[k] == word("use")]
                        uses = [u for u in uses if x[0] in u and x[0][0] == "id"]
                        out |= {f for u in uses for y in u for f in named.get(y[1], ())} if uses else {q}
        if any(t[0] == "id" and t[1].startswith("scx_") and t[1] not in ("scx_num", *OTHER_CRATES) for t in ts):
            out |= {q for q in cut if of_crate(q) < of_crate(p)}
        sees[p] = {q for q in out if of_crate(q) <= of_crate(p)}  # `tree_seen` checks that no crate depends on a later one.
    whole = {}
    for p in cut:
        seen, todo = {p}, [p]
        while todo:
            new = sees[todo.pop()] - seen
            seen |= new
            todo += new
        whole[p] = seen
    return whole


# The first word of an item or of a statement that can have a `,` which does not end it, as in `where A: X, B: Y`.
_LONG = {word(k) for k in "async const enum extern fn for if impl let loop macro_rules match mod return static struct trait type union unsafe use while".split()}


def without_tests(ts):
    """A Rust text without its parts of `#[cfg(test)]`: no other code can use them. A part is an item, a statement, a field, a variant or an arm.

    If the end of a part is not sure, more of the text stays, and not less: a rule that looks for a use must see each one."""
    out, i, head = [], 0, toks("#[cfg(test)]")
    while i < len(ts):
        if ts[i : i + len(head)] != head:
            out.append(ts[i])
            i += 1
            continue
        i += len(head)
        while ts_at(ts, i) == P["#"] and ts_at(ts, i + 1) == P["["]:
            i = end(ts, i + 1)
        k = i + (ts_at(ts, i) == word("pub"))
        k = end(ts, k) if k > i and ts_at(ts, k) == P["("] else k
        long, depth = ts_at(ts, k) in _LONG, 0
        while i < len(ts) and ts[i] not in (P["{"], P[";"], *CLOSE.values()) and (long or depth > 0 or ts[i] != P[","]):
            if ts[i] == ("p", "<") and (ts[i - 1] == P["::"] or re.fullmatch(r"[A-Z]\w*[a-z]\w*", str(ts[i - 1][1]))) or depth > 0:  # A type, and not `a < b`.
                depth += ANGLES.get(ts[i], 0)
            i = end(ts, i) if ts[i] in CLOSE else i + 1
        i = end(ts, i) if ts_at(ts, i) == P["{"] else i + (ts_at(ts, i) in (P[";"], P[","]))
    return out


def ordered(cargo):
    """Checks that each crate of `SCX_CRATES`, with its text `cargo`, depends on no later one. Only the last can depend on a crate that is not there."""
    for n, text in enumerate(cargo):
        of = {d for part in re.findall(r"^\[(?:target\..*\.)?(?:build-)?dependencies\]\n((?:(?!\[).*\n?)*)", text, re.M) for d in re.findall(r"^(scx-[\w-]+)", part, re.M)}
        of |= set(re.findall(r"^\[(?:target\..*\.)?(?:build-)?dependencies\.(scx-[\w-]+)\]", text, re.M))
        if of & {*SCX_CRATES[n + 1 :]} or n + 1 < len(SCX_CRATES) and of - {*SCX_CRATES[:n]}:
            raise Differs(f"`{SCX_CRATES[n]}` depends on {', '.join(sorted(of))}, so the order of the crates is not the one of `SCX_CRATES`")


def is_read(text, generic):
    """Whether the parser gives the import of `text` and no item of a `const _`."""
    try:
        return [x.kind for x in items(text, False, generic) if x.name != "_"] == ["use"]
    except Differs:
        return False


def is_ordered(cargo):
    try:
        ordered(cargo)
    except Differs:
        return False
    return True


@functools.lru_cache(None)
def tree_seen(root):
    """[`modules_seen`] of a checkout of SCX, or None: the copies in this repository are not all the files."""
    crates = [root / "crates" / c for c in SCX_CRATES]
    if not all((c / "Cargo.toml").is_file() for c in crates):
        return None
    ordered([(c / "Cargo.toml").read_text() for c in crates])
    return modules_seen({str(p.relative_to(root)): p.read_text() for c in crates for p in sorted((c / "src").rglob("*.rs"))})


def can_have(path, other):
    """Whether the Rust file `path` can have a value of a type of the file `other`."""
    seen = tree_seen(TREE["root"]) if "root" in TREE else None
    return seen is None or path not in seen or other in seen[path]


PRELUDE = ("Vec", "String", "Box", "Option", "Result")  # The types that a Rust text has with no `use`.


def other_function(unit, ts, file, name):
    """No Rust body calls a function of `different`. A call `x.f(..)` or `S::f(..)` is of another function where its text shows that."""
    here = f"{module(unit.rust[file])}::"
    g, found = head_of(unit.text[file], name), None
    generic = {x[0] for x in (*g.types, *type_names(g.block))} if g else set()

    def full(what, kinds=types_of):
        """The full name of a `struct` or an `enum` that a name of the caller is, or None. With `traits_of`, the one of a trait."""
        nonlocal found
        if what == ("id", "Self"):
            what = ("id", owner_name(name) or "")
        if g is None or what[0] != "id" or any(what == x[x[0] == word("const")] for x in g.types):
            return None
        found = found_in(unit, file) if found is None else found
        if what[1] in PRELUDE and what[1] not in found:
            return f"std::{what[1]}"
        at = origin(unit, found[what[1]]) if what[1] in found else ""
        texts = {module(p): x for p, x in {**LOADED, **{unit.rust[f]: unit.text[f] for f in unit.rust}}.items()}
        home, _, last = at.rpartition("::")
        if kinds is traits_of and at in {f"core::ops::{n}" for n in ("Add", "Sub", "Mul", "Div", "Neg")}:
            return at
        return at if home in texts and last in kinds(texts[home]) else None

    def is_module(what):
        """Whether a name of the caller is a module that has a file."""
        nonlocal found
        found = found_in(unit, file) if found is None else found
        at = origin(unit, found[what[1]]) if what[1] in found else ""
        return at in {module(p) for p in [*LOADED, *unit.rust.values(), *((tree_seen(TREE["root"]) if "root" in TREE else None) or ())]}

    for u in ALL:
        for (_, n), (f, _) in u.different.items():
            last, text = word(n.split("::")[-1]), u.text.get(f, LOADED.get(u.rust[f], ""))
            if last not in ts or not here.startswith(seen_in(text, u.rust[f], n)):
                continue
            if not text and TREE.get("root") == ROOT and n in NOT_CALLED.get(unit.rust[file], ()):
                continue
            made = re.fullmatch(r"<.* as (\w+)(?:<.*>)?>::\w+", n)
            if "::" in n and (made is None or made[1] in traits_of(text)) and not can_have(unit.rust[file], u.rust[f]):
                continue  # The caller cannot name the type, or the trait of the same file.
            owner = f"{module(u.rust[f])}::{owner_name(n)}" if "::" in n else None
            h = head_of(text, n)
            for i, t in enumerate(ts):
                before = ts_at(ts, i - 1)
                if t != last or before != P["::"] and (before != P["."] or not owner or ts_at(ts, i + 1) not in (P["("], P["::"])):
                    continue
                if ts[max(i - 5, 0) : i - 3] in ([word("core")], [ts[i - 5], word("core")]) and ts_at(ts, i - 5) != P["::"] and ts[i - 3] == before == P["::"]:
                    if "core" not in found_in(unit, file):
                        continue  # `core::m::f`
                if before == P["::"] and ts_at(ts, i - 3) != P["::"]:
                    of = full(ts[i - 2], traits_of)  # `T::f` is a function of the trait `T`.
                    if of and (made[1] if made else owner_name(n)) != of.split("::")[-1]:
                        continue
                    if owner and is_module(ts[i - 2]):  # `m::f` is not a function of a type.
                        continue
                    if owner and n[0] != "<" and found.get(ts[i - 2][1], "").startswith(("std::", "core::")) and ts[i - 2] not in generic:  # `Arc::f`, a type of `std`
                        continue
                    if n[0] != "<" and full(ts[i - 2]) not in (None, owner) or n[0] == "<" and full(ts[i - 2]) not in (None, owner, f"std::{ts[i - 2][1]}") or ts[i - 2] in generic and n[0] != "<":
                        continue
                if starts(ts, i - 3, "..Default::default() }") and "Default" not in found_in(unit, file):  # `S { .., ..Default::default() }` has the type `S`.
                    k = next(k for k in range(i) if ts[k] == P["{"] and end(ts, k) == i + 4)
                    if ts_at(ts, k - 2) != P["::"] and full(ts[k - 1]) not in (None, owner):
                        continue
                if h and before == P["."] and not can_call(ts, i, n, h, g, full, owner):
                    continue
                if before == P["."] and n[0] != "<" and (is_bool(ts, i - 1) or not can_be(full(of_self(unit, file, name, ts, i - 1)), owner)):
                    continue
                if before == P["."] and n[0] != "<" and g and not can_be(full(of_entry(g, generic, ts, i - 1)), owner):
                    continue
                raise Differs(f"`{t[1]}` can be `{n}`, which has no copy with the same text")


def can_call(ts, i, name, h, g, full, owner):
    """Whether `x.f(..)`, with `f` at `i`, can be a call of the Rust function `name` of the type `owner`, whose head is `h`."""
    if not h.params or h.params[0][0] != word("self"):
        return False
    given = arguments(ts[i + 2 : end(ts, i + 1) - 1]) if ts[i + 1] == P["("] else None
    if given is not None:
        if len(given) != len(h.params) - 1:
            return False
        for x, (_, of) in zip(given, h.params[1:]):  # A closure is not a reference, or a value of `f64` or of the type `owner`.
            if x[0] in (BAR, ("p", "||"), word("move")) and (of[0] == P["&"] or of in ([word("f64")], [word("Self")])):
                return False
    x = ts_at(ts, i - 2)
    if g is None or not x or x[0] != "id" or ts_at(ts, i - 3) in (P["."], P["::"]):
        return True
    if any(x in p for p in bindings(ts)) or any(x in ts[k:j] for k, j in heads_of_closures(ts)):
        return True
    of = word("Self") if x == word("self") else next(([t for t in of if t not in (P["&"], word("mut"))] for p, of in g.params if p == x), [None])
    if x != word("self") and (of[0] == word("impl") or len(of) == 1 and any(y[:1] == of for y in g.types)):  # Only its traits give methods.
        made = re.fullmatch(r"<.* as (\w+)(?:<.*>)?>::\w+", name)
        return bool(made) and any(word(made[1]) in y for y in ([*g.block], *g.types, *g.where, *(z for _, z in g.params)))
    of = of if isinstance(of, tuple) else of[0] if len(of) == 1 else None
    return can_be(full(of) if of else None, owner)


def can_be(what, owner):
    """Whether `x.f(..)` can be a call of a function of the type `owner`, where `what` is the full name of the type of `x`, or None."""
    if what is None or what == owner:
        return True
    return any(starts(ts, k, f"Deref for {what.split('::')[-1]}") for ts in every_text() for k, t in enumerate(ts) if t == word("Deref"))


_NO_BOOL = {word(k) for k in "if match as move return break continue let unsafe loop while for async await dyn const static yield else in".split()}
_NO_BOOL |= {("p", c) for c in (",", "=", ";", "::", "|", "..", "..=", "=>", "->", "?", ">>", "<<", ":", "#", "$")}


def is_bool(ts, i):
    """Whether the value before `i` is a parenthesis with a comparison, `&&` or `||`: its type is `bool`."""
    j = next((j for j in range(i) if ts[j] == P["("] and end(ts, j) == i), None)
    if j is None or has_operand(ts, j):
        return False
    inner, n = [], j + 1
    while n < i - 1:
        inner.append(n)
        n = end(ts, n) if ts[n] in CLOSE else n + 1
    signs = [n for n in inner if ts[n] in {("p", c) for c in ("==", "!=", "<", "<=", ">", ">=", "&&", "||")}]
    between = all(n > j + 1 and n < i - 2 and (ts[n - 1][0] != "p" or ts[n - 1] in CLOSE.values()) for n in signs)  # `a & &&b` has none.
    return bool(signs) and between and not any(ts[n] in _NO_BOOL for n in inner)


def of_entry(g, generic, ts, i):
    """The name of the type `T` of `x` before `i` in `p.iter().m(|x| ..)`, where `p: &[T]` is a parameter, or `("", "")` where the text does not show it.

    `x` is then a `&T` or a `&&T`. Each other place that can bind `x` or `p` gives `("", "")`."""
    none, x = ("", ""), ts_at(ts, i - 1)
    if not x or x[0] != "id" or ts_at(ts, i - 2) in (P["."], P["::"]) or {word("fn"), word("move"), word("matches")} & set(ts):
        return none
    spans = [(k, j) for k, j in binding_spans(ts)]
    bars = {n for k, j in spans if ts[k] == BAR for n in (k, j)}
    if any(t == BAR and n not in bars for n, t in enumerate(ts)):  # It can be the start of a closure that `binding_spans` does not know.
        return none
    of_x = [(k, j) for k, j in spans if x in ts[k:j]]
    if len(of_x) != 1 or any(x == q for q, _ in g.params):
        return none
    k, j = of_x[0]
    if ts[k : j + 1] != [BAR, x, BAR] or ts[k - 1] != P["("] or not j < i < end(ts, k - 1) or k < 8 or ts[k - 2][1] not in TAKES or not starts(ts, k - 7, ".iter()."):
        return none
    p = ts[k - 8]
    own = [of for q, of in g.params if q == p]
    if len(own) != 1 or ts_at(ts, k - 9) in (P["."], P["::"]) or any(p in ts[a:b] for a, b in spans):
        return none
    of = own[0]
    fine = len(of) == 4 and of[:2] == toks("&[") and of[2][0] == "id" and of[2] not in generic
    return of[2] if fine else none


def of_vec(unit, file, g, ts, i):
    """Whether `x` before `i` is a `Vec`, a `&Vec` or a `&mut Vec` of `std`: its one `let` or its place as a parameter shows that.

    The forms are `let x: Vec<..> = ..`, `let x = Vec::new();`, `let x = Vec::with_capacity(..);`, `let x = vec![..];` and `x: &mut Vec<..>`."""
    x = ts_at(ts, i - 1)
    if not x or x[0] != "id" or ts_at(ts, i - 2) in (P["."], P["::"]) or {word("fn"), word("move"), word("matches")} & set(ts):
        return False
    spans = [(k, j) for k, j in binding_spans(ts)]
    bars = {n for k, j in spans if ts[k] == BAR for n in (k, j)}
    if any(t == BAR and n not in bars for n, t in enumerate(ts)) or {"Vec", x[1]} & found_in(unit, file).keys():
        return False
    own, of_x = [of for q, of in g.params if q == x] if g else [], [(k, j) for k, j in spans if x in ts[k:j]]
    if len(own) == 1 and not of_x:
        of = [t for t in own[0] if t not in (P["&"], word("mut")) and t[1][0] != "'"]
        return of[:2] == [word("Vec"), ("p", "<")]
    if own or len(of_x) != 1 or g is None:
        return False
    k, j = of_x[0]
    of = [t for t in ts[k:j] if t != word("mut")]
    if of[:2] != [word("let"), x] or i < j:
        return False
    if len(of) > 2:
        return of[2:5] == [P[":"], word("Vec"), ("p", "<")]
    call = next((j + len(toks(m)) for m in ("= Vec::new(", "= Vec::with_capacity(", "= vec![") if starts(ts, j, m)), None)
    return call is not None and ts_at(ts, end(ts, call - 1)) == P[";"]


def of_self(unit, file, name, ts, i):
    """The name of the type of `self.f(..)` or `self.a` before `i`, or `("", "")` where the text does not show it.

    `f` is a function of the type `S` of `self` in the same file. It takes `self` as the caller does: Rust then looks for a function
    of a trait only after `f`. `a` is a field of `S`."""
    none, own, text = ("", ""), owner_name(name), unit.text[file]
    if name[0] == "<" or not own or word("impl") in ts:  # An `impl` in the body has another `self`.
        return none
    j = next((j for j in range(i) if ts[j] == P["("] and end(ts, j) == i), None) if ts_at(ts, i - 1) == P[")"] else None
    k = i if j is None else j
    if ts_at(ts, k - 3) != word("self") or ts_at(ts, k - 2) != P["."] or ts_at(ts, k - 1)[0] != "id":
        return none
    if j is None:
        found = [x.ts for x in items(text, False, True) if (x.kind, x.name) == ("struct", own)]
        fields = [x for x in split(found[0][3:-1], P[","]) if P[":"] in x] if len(found) == 1 and found[0][2:3] == [P["{"]] else []
        of = [[t for t in x[x.index(P[":"]) + 1 :] if t != P["&"]] for x in fields if x[x.index(P[":"]) - 1] == ts[k - 1]]
        return of[0][0] if len(of) == 1 and len(of[0]) == 1 else none
    f = ts[k - 1][1]
    h = head_of(text, f"{own}::{f}")
    g = head_of(text, name)
    if h is None or g is None or not h.params or h.params[0][0] != word("self") or h.params[0] != g.params[0]:
        return none
    generic = {x[0] for x in (*h.types, *type_names(h.block))}
    return h.result[1] if len(h.result) == 2 and h.result[1] not in generic and h.result[1] != word("Self") else none


def heads_of_closures(ts):
    """Each part of `ts` between a `|` and the next one."""
    bars = [i for i, t in enumerate(ts) if t == BAR]
    return zip(bars, bars[1:])


def every_text():
    return [toks_of(x) for x in LOADED.values() if "Deref" in x]


@functools.lru_cache(None)
def toks_of(text):
    return list(lex(text, True)[0])


def methods(unit, ts, file, name):
    """No method that a Rust body calls can be one that has no copy in Rattle.

    A Rattle body has the same call. There it takes the copy, or a function of `core`. In Rust, a method with the
    same name and no copy could come before that function. The number of arguments can show that it does not."""
    compared = {(u.rust[f], n) for u in ALL for (_, n), f in u.functions.items()}
    compared |= {(u.rust[f], f"{n}::{m}") for u in ALL for (_, n), (f, covered, _) in u.traits.items() for m in covered}
    absent = {(u.rust[f], n.split()[1]) for u in ALL for f, names in u.left_out.items() for n in names if n.startswith("struct ")}
    only_real = {n for x in unit.rattle_only for n in re.findall(r"fn (\w+)\(self\)", unit.rattle_only[x])}
    other_function(unit, ts, file, name)
    compared |= {(u.rust[f], n) for u in ALL for (_, n), (f, _) in u.different.items()}  # `other_function` has the check of these.
    without = {n: "Hash::hash" for u in ALL for x in (u.underived or {}).values() if "Hash" in x for n in ("hash", "hash_slice")}
    without |= {n: f"{t}::{n}" for t, names in ONLY_IN_RATTLE.items() for n in names}
    for r in unit.rattle:  # A function `<S as T>::f` of `helpers` can be what `x.f(..)` calls in Rattle.
        ours = {n for f, n in unit.helpers if f == r}
        for x in items(unit.text[r], True, True) if any(n.startswith(("fn <", "impl for ")) for n in ours) else ():
            if x.kind == "fn" and x.name[0] == "<" and {f"fn {x.name}", f"impl for {x.name.rsplit('::', 1)[0]}"} & ours:
                without[x.name.rsplit("::", 1)[1]] = x.name
    for i, t in enumerate(ts):  # rule 59, and the functions of `different`
        method = ts_at(ts, i - 1) == P["."] and ts_at(ts, i + 1) in (P["("], P["::"]) and "::" in without.get(t[1], "")
        if t[0] == "id" and t[1] in without and (ts_at(ts, i - 1) == P["::"] or method):
            raise Differs(f"`{t[1]}` can be `{without[t[1]]}`, which has no copy with the same text")
    others = {}
    after = {(t[1], owner_of(unit, file, ts, i, name)) for i, t in enumerate(ts) if ts_at(ts, i - 1) == P["::"]}
    constants = {(u.rust[f], n) for u in ALL for (_, n), f in u.consts.items()}
    for f in unit.rust:
        for x in items(unit.text[f], False, True):
            # In Rust, a constant of `impl S` comes before the one of a trait, which Rattle could take.
            if x.kind == "const" and "::" in x.name and x.name[0] != "<" and {(x.name.split("::")[-1], o) for o in (None, x.name.split("::")[0])} & after:
                if (unit.rust[f], x.name) not in {*constants, *compared}:
                    raise Differs(f"`{x.name.split('::')[-1]}` can be `{x.name}` in Rust, which no unit compares")
            if (unit.rust[f], x.name.split("::")[0]) in absent:  # rule 44
                continue
            if x.kind in ("fn", "signature") and "::" in x.name and x.name[0] != "<" and (unit.rust[f], x.name) not in compared:
                g = one_of(x)
                of_type = x.name.split("::")[0] in types_of(unit.text[f])  # Not a function of a trait.
                others.setdefault(x.name.split("::")[-1], []).append((x.name, len(g.params), g.params[:1] and g.params[0][0] == word("self"), of_type))
    found = [x for x in items(unit.text[file], False, True) if (x.kind, x.name) == ("fn", name)]
    floats = [p for p, of in one_of(found[0]).params if of == [word("f64")]] if len(found) == 1 else []
    floats = [p for p in floats if not any(p in n for n in bindings(ts))]
    direct = {p[0] for p in (of_item(unit, file, ts, i) for i in range(len(ts))) if p and p[1] == p[0] + 1 and ts[p[0]][1].islower()}
    for i, t in enumerate(ts):
        before = ts_at(ts, i - 1)
        if i in direct or t[1] in OF_F64 and before == P["."] and ts_at(ts, i - 2) in floats and ts_at(ts, i - 3) not in (P["."], P["::"], P["&"]):  # rule 74
            continue
        if t[0] != "id" or t[1] not in others or before not in (P["."], P["::"]) or t[1] in only_real:  # rule 29
            continue
        if before == P["."] and ts_at(ts, i + 1) not in (P["("], P["::"]):
            continue  # A field.
        count = None
        if ts_at(ts, i + 1) == P["("]:
            count = len([x for x in split(ts[i + 2 : end(ts, i + 1) - 1], P[","]) if x]) + (before == P["."])
        owner = owner_of(unit, file, ts, i, name)
        for other, params, own, of_type in others[t[1]]:
            if count in (None, params) and (own or before == P["::"]) and owner in (None, other.split("::")[0]):
                if before == P["."] and no_method(unit, other.split("::")[0], t[1]):
                    continue
                if before == P["."] and of_type and of_vec(unit, file, head_of(unit.text[file], name), ts, i - 1):
                    continue
                raise Differs(f"`{t[1]}` can be `{other}` in Rust, which no unit compares")


def one_of(item):
    """[`Generic`] without its body: a function that no unit compares can have any form there."""
    if item.short is None:  # perf: `methods` asks for each function of a file again.
        item.short = without_body(item)
    return item.short


def without_body(item, rattle=False):
    ts = item.ts
    if ts[-1] == P["}"]:
        j = next(i for i in range(len(ts)) if ts[i] == P["{"] and end(ts, i) == len(ts))
        ts = [*ts[:j], P[";"]]
    made = Item(item.kind, item.name, ts, item.span)
    made.block = item.block
    return Generic(made, rattle)


LAYOUT = {word(x) for x in ("size_of", "size_of_val", "align_of", "align_of_val", "offset_of", "needs_drop", "transmute", "transmute_copy", "from_raw_parts")}


def absent_fields(unit, file, name, rust_file):  # rule 215
    """The names of the fields of the Rust `struct` that the one of Rattle can leave out, or an empty list."""
    (a, b), rattle = (next(x for x in items(unit.text[f], f in unit.rattle, True) if (x.kind, x.name) == ("struct", name)) for f in (rust_file, file)), items(unit.text[file], True, True)
    if any(P["{"] not in x.ts or P["("] in x.ts[: x.ts.index(P["{"])] for x in (a, b)):
        return []
    parts = [[y for y in type_split(x.ts[x.ts.index(P["{"]) + 1 : -1], P[","]) if y] for x in (a, b)]
    if any(word("pub") in y or y[0] == P["#"] for x in parts for y in x):
        return []
    rust, ours = [y[0] for y in parts[0]], [y[0] for y in parts[1] if y[0] != word("ghost")]
    if not ours or not {*ours} < {*rust} or len({*rust}) != len(rust) or [x for x in rust if x in ours] != ours or derived(b) - {"Clone", "Copy"}:
        return []
    if any(x.kind == "impl for" and re.search(rf" for {name}\b|^<{name}\b", x.name) for x in rattle) or LAYOUT & {*lex(unit.text[file], True)[0]}:
        return []
    for x in rattle:
        if x.kind == "fn":
            body = Generic(x, True).body or []
            if any(t in (word(name), word("Self")) and ts_at(body, n + 1) == P["{"] for n, t in enumerate(body)):
                return []
    return [x[1] for x in rust if x not in ours]


def without_fields(ts, names):
    """The text of a `struct` without the fields `names`."""
    k = ts.index(P["{"])
    kept = [x for x in type_split(ts[k + 1 : -1], P[","]) if x and x[0][1] not in names]
    return [*ts[: k + 1], *sum(([*x, P[","]] for x in kept), [])[:-1], P["}"]]


DERIVES = {"Debug", "Default", "PartialEq", "PartialOrd", "Eq"}  # Rust can have these, and Rattle cannot use them without a derive.


def generic_type(unit, file, name, used, kind, rust_file):  # rule 34
    """Compares a `struct` or an `enum`, with its type parameters."""
    texts, derives = [], []
    for f in (rust_file, file):
        found = [x for x in items(unit.text[f], f in unit.rattle, True) if (x.kind, x.name) == (kind, name)]
        if len(found) != 1:
            raise Differs(f"{len(found)} items `{kind} {name}`, and there must be one")
        odd = [toks(x) for x in found[0].odd if x != "non_exhaustive"]
        if f == rust_file and kind == "struct":  # rule 111
            odd = [x for x in odd if [show([t]) for t in x[:4]] != ["repr", "(", "align", "("] or [t[0] for t in x[4:]] != ["i", "p", "p"]]
        if len(odd) > 1 or any(x[:2] != toks("derive(") or end(x, 1) != len(x) for x in odd):
            raise Differs(f"`{kind} {name}` has an attribute that no rule covers: {'; '.join(found[0].odd)}")
        derives.append({show(n) for x in odd for n in split(x[2:-1], P[","]) if n})
        out, ts, i = [], found[0].ts, 0
        while i < len(ts):
            if ts[i] == word("pub"):
                i = end(ts, i + 1) if ts[i + 1] == P["("] else i + 1
            elif ts[i] == word("ghost") and f in unit.rattle:  # rule 78
                if kind != "struct" or ts[i + 1][0] != "id" or ts[i + 2 : i + 4] != [P[":"], P["{"]] or ts_at(ts, end(ts, i + 3)) not in (P[","], P["}"]):
                    raise Differs(f"`{kind} {name}` has a `ghost` field that is not understood")
                i = end(ts, i + 3)
                i += ts[i] == P[","]
                if ts[i] == P["}"] and out[-1] == P[","]:
                    out.pop()
            elif ts[i] == P[","] and ts[i + 1] in CLOSE.values():
                i += 1
            else:
                out.append(ts[i])
                i += 1
        texts.append(out)
    if "Default" not in derives[1]:  # The attribute has a meaning only for that derive.
        texts[0] = scan(texts[0], lambda ts, i: ([], i + 4) if starts(ts, i, "#[default]") else None)
    if kind == "struct" and (absent := absent_fields(unit, file, name, rust_file)):  # rule 215
        texts[0] = without_fields(texts[0], absent)
    same_derives(f"{kind} {name}", *derives, unit.underived and unit.underived.get((file, name), ()))
    equal("the types are not the same", generic_text(unit, rust_file, texts[0], used), generic_text(unit, file, texts[1], used))
    same_names(unit, file, rust_file, name, texts[0], texts[1], used)


def text_constant(unit, file, name, used):  # rule 49
    """Compares the texts of a constant of a file or of an `impl S`."""
    rust_file = unit.consts[file, name]
    a, b = one(unit, rust_file, "const", name), one(unit, file, "const", name)
    for x in (a, b):
        if x.ts[2] != P[":"] or item_words(x.ts[1:]):
            raise Differs(f"`{name}` has a form that no rule covers: {show(x.ts)}")
    if "::" not in name and all(table_size(x.ts[2 : find(x.ts, (P["="],), 0)]) is not None for x in (a, b)):  # rule 89
        used |= {(f, name) for f in (rust_file, file)}
        return equal("the constants are not the same", *([GenericValue(unit, f).constant(name)] for f in (rust_file, file)))
    equal("the heads of the `impl` blocks are not the same", *(generic_text(unit, f, x.block, used) for f, x in ((rust_file, a), (file, b))))
    rust, theirs = ([*x.ts[2:4], *x.ts[4 + (x.ts[3:5] == [("p", "&"), ("p", "'static")]) :]] for x in (a, b))  # A constant has no other lifetime.
    if rust == toks(": f64 = core::f64::consts::PI;") and "core" not in found_in(unit, rust_file):  # rule 68
        rust = [P[":"], word("f64"), P["="], PI, P[";"]]
    if starts(theirs, 0, ": Real = MaybeNan::new(") and [t[0] for t in theirs[7:8]] == ["f"] and theirs[8:] == toks("* f64::EPSILON);") and found_in(unit, file).get("MaybeNan") == "core::num::MaybeNan":  # rule 159
        theirs = [*theirs[:3], *theirs[7:-2], theirs[-1]]
    rust, theirs = ([t for n, t in enumerate(ts) if t != P[","] or ts[n + 1] != P["]"]] for ts in (rust, theirs))  # rule 71
    if starts(rust, 0, ": f64 = crate::") and rust[6:7] == [P["::"]] and len(rust) == 9 and theirs[:2] == toks(": Real"):  # rule 169
        used |= {(f, name) for f in (rust_file, file)}
        return equal("the constants are not the same", *([GenericValue(unit, f).constant(name)] for f in (rust_file, file)))
    if starts(rust, 0, ": Self = Self("):  # rule 169
        rust = scan(rust, lambda ts, i: ([v], i + 5) if ts_at(ts, i + 5) in (P[")"], P[","]) and ts[i - 1] in (P["("], P[","]) and (v := of_module(unit, rust_file, ts, i)) else None)
    if name == "_" and all(starts(ts, 0, ": () = assert!(") and end(ts, 6) == len(ts) - 1 for ts in (rust, theirs)):  # rule 108
        rust, theirs = ([*ts[:4], *ts[6:]] for ts in (rust, theirs))  # The two compilers check the same condition.
    equal("the constants are not the same", *(generic_text(unit, f, x, used) for f, x in ((rust_file, rust), (file, theirs))))
    same_names(unit, file, rust_file, name, [*a.block, P[";"], *rust], [*b.block, P[";"], *theirs], used)
    methods(unit, rust, rust_file, name)


def struct_constant(unit, file, name, used):  # rule 45
    """Compares a constant `S::N` that is a compared `struct S`."""
    owner, own = name.split("::") if "::" in name else ("", "")
    ts = one(unit, file, "const", name).ts
    if not owner or [ts[3], ts[5:7]] != [word(owner), [word(owner), P["{"]]]:
        return text_constant(unit, file, name, used)
    rust_file = unit.consts[file, name]
    if unit.structs.get((file, owner)) != rust_file:
        raise Differs(f"no unit compares `struct {owner}` of the same two files")
    head = toks(f"const {own}: {owner} = {owner} {{")
    texts, values_ = [], []
    for f in (rust_file, file):
        ts = one(unit, f, "const", name).ts
        if ts[: len(head)] != head or end(ts, len(head) - 1) != len(ts) - 1:
            raise Differs(f"`{name}` has a form that no rule covers: {show(ts)}")
        parts = [x for x in split(ts[len(head) : -2], P[","]) if x]
        made = [(x[:2], generic_text(unit, f, x[2:], used)) for x in parts]
        for x, (field, v) in zip(parts, made):
            if field[0][0] != "id" or field[1:] != [P[":"]] or len(v) != 1 or v[0][0] not in "ikf":
                raise Differs(f"`{name}` has a field that no rule covers: {show(x)}")
        texts.append(ts[2:])  # Without `N`, which is not a name of the file.
        values_.append(made)
    equal("the fields are not the same", *values_)
    same_names(unit, file, rust_file, name, *texts, used)


def type_alias(unit, file, name, used):  # rule 54
    rust_file = unit.types[file, name]
    a, b = one(unit, rust_file, "type", name).ts, one(unit, file, "type", name).ts
    equal("the types are not the same", generic_text(unit, rust_file, a, used), generic_text(unit, file, b, used))
    same_names(unit, file, rust_file, name, a[2:], b[2:], used)


def derived(item):
    """The traits in the `derive` of a type."""
    return {show(n) for x in map(toks, item.odd) if x[:2] == toks("derive(") for n in split(x[2:-1], P[","]) if n}


def same_derives(what, rust, rattle, named):
    rattle = rattle - {"Drop"}
    if rattle - rust or rust - rattle - DERIVES - ({"Hash"} & set(named or ())):
        raise Differs(f"`{what}` derives {', '.join(sorted(rust))} in Rust and {', '.join(sorted(rattle))} in Rattle")
    missing = sorted(rust - rattle - {"Debug"})
    if named is not None and missing != sorted(named):
        raise Differs(f"Rattle does not derive {', '.join(missing) or 'nothing more'} for `{what}`, and `underived` in `units.py` says {', '.join(named) or 'nothing'}")


def plain_item(unit, file, kind, name):
    """The only `struct` or function of `impl<T> S<T>` with that name in a file of `plain`. The rest of the file can have any form."""
    ts, found = list(lex(unit.text[file])[0]), []
    start = toks(f"impl<T> {name.split('::')[0]}<T> {{")
    for x in items(unit.text[file], False):
        if x.name == "f64" or x.kind == "use" and word("f64") in x.ts:
            raise Differs(f"`{unit.plain[file]}` gives another meaning to `f64`")
        if (x.kind, x.name) == (kind, name):
            found.append(x)
        elif kind == "fn" and x.kind == "impl" and x.ts[: len(start)] == start:
            inner = items_from(ts, x.span[0] + len(start), x.span[1] - 1, False, f"{name.split('::')[0]}::", True)
            found += [y for y in inner if (y.kind, y.name) == (kind, name) and not x.odd]
    if len(found) != 1:
        raise Differs(f"{len(found)} items `{kind} {name}`, and there must be one")
    return found[0]


def default_type(unit, file, name, used):  # rule 41
    """Compares `struct S<T = f64>` and its functions with those of Rattle, where `T` is `f64` and `Self` is `S`."""
    rust_file, covered = unit.defaults[file, name]
    a = plain_item(unit, rust_file, "struct", name)
    found = [x for x in items(unit.text[file], True, True) if (x.kind, x.name) == ("struct", name)]
    if len(found) != 1:
        raise Differs(f"{len(found)} items `struct {name}`, and there must be one")
    derives = []
    for x in (a, found[0]):
        odd = [toks(o) for o in x.odd]
        if len(odd) != 1 or odd[0][:2] != toks("derive(") or end(odd[0], 1) != len(odd[0]):
            raise Differs(f"`struct {name}` has an attribute that no rule covers: {'; '.join(x.odd)}")
        derives.append({show(n) for n in split(odd[0][2:-1], P[","]) if n})
    same_derives(f"struct {name}", *derives, unit.underived and unit.underived.get((file, name), ()))
    head = toks(f"struct {name}<T = f64> {{")
    if a.ts[: len(head)] != head or word("ghost") in found[0].ts:
        raise Differs(f"`struct {name}` has a form that no rule covers")

    def plain(ts):
        made = {word("T"): word("f64"), word("Real"): word("f64"), word("Self"): word(name)}
        return [made.get(t, t) for t in ts if t != word("pub")]

    def listed(ts):
        return [x for x in type_split(plain(ts), P[","]) if x]

    if found[0].ts[2:3] != [P["{"]] or word("T") in found[0].ts:
        raise Differs(f"`struct {name}` has a form that no rule covers")
    equal("the fields are not the same", listed(a.ts[len(head) : -1]), listed(found[0].ts[3:-1]))
    for m in covered:
        item = one(unit, file, "fn", f"{name}::{m}")
        mine = plain_item(unit, rust_file, "fn", f"{name}::{m}")
        if mine.odd or not item.total:
            raise Differs(f"`{name}::{m}` is not `#[total]`, or has an attribute that no rule covers")
        x, y = Generic(mine, False), Generic(item, True)
        if word("T") in y.every() or word("Real") in x.every() or x.body is None:
            raise Differs(f"`{name}::{m}` has a form that no rule covers")
        equal(f"the texts of `{m}` are not the same", plain(x.plain()), plain(y.plain()))


def members(unit, file, name):
    """The members of a trait or an `impl`, without the `ghost` ones."""
    every = items(unit.text[file], file in unit.rattle, True)
    return [x for x in every if x.name.startswith(f"{name}::") and x.kind != "ghost"]


# The functions that a trait of `core` has only in Rattle, with their text.
ONLY_IN_RATTLE = {
    "core::hash::BuildHasher": {"is_fixed": "fn is_fixed(&self) -> bool { true }"},
    "FromIterator": {
        "start_collecting": "fn start_collecting() -> Option<Self> { Some(Self::EMPTY) }",
        "collect_one": "fn collect_one(collected: &mut Self, item: ITEM, _more: usize) -> bool { collected.add(item); true }",
    },
}
COLLECTS = "{ let mut h = Self::EMPTY; for p in points { h.add(p); } h }"  # rule 73


def added(unit):  # rule 59
    """For each `impl T for S` of the unit, the functions of `ONLY_IN_RATTLE`."""
    out = {}
    for (file, n), (f, _) in unit.impls.items():
        t = toks(n.split(" as ")[-1])[0][1]
        full = {found_in(unit, x).get(t) for x in (file, f)}
        out[file, n] = ONLY_IN_RATTLE.get(full.pop() or t, {}) if len(full) == 1 else {}
        if full == set() and t == "FromIterator" and out[file, n]:  # rule 73
            made, own = re.fullmatch(r"<\w+ as FromIterator<(\w+)>>", n), one(unit, f, "fn", f"{n}::from_iter")
            same_ = made and show(Generic(own, False).body) in (show(toks(COLLECTS)), show(toks(COLLECTS)[1:-1]))
            out[file, n] = {k: x.replace("ITEM", made[1]) for k, x in out[file, n].items()} if same_ else {}
    return out


def block(unit, file, name, used, kind, rust_file, left_out):  # rules 27 and 28
    """Compares a trait or an `impl`. `left_out` has all bounds and members of the Rust text that Rattle does not have."""
    a, b = one(unit, rust_file, kind, name), one(unit, file, kind, name)
    rust, rattle = generic_text(unit, rust_file, a.ts, used), generic_text(unit, file, b.ts, used)
    missing = []
    if kind == "impl for" and rattle[1:2] == [("p", "<")]:  # rule 98
        rust, rattle = single(rust), single(rattle)
        rattle = [*rattle[:2], *sum(([P[","], *Generic.unbound(x)] for x in type_names(rattle)), [])[1:], *rattle[angles(rattle, 1) - 1 :]]
    if kind == "trait" and rattle[-2:] == toks("+ Drop") and rattle.count(word("Drop")) == 1:  # rule 60
        rattle = rattle[:-2]
    k = angles(rust, 2) if ts_at(rust, 2) == ("p", "<") else 2  # `trait T<A>: B` has its type parameters first.
    if kind == "trait" and ts_at(rust, k) == P[":"] and rattle[:k] == rust[:k] and ts_at(rattle, k) in (P[":"], None):
        plus = ("p", "+")
        has = type_split(rattle[k + 1 :], plus)
        kept = [x for x in type_split(rust[k + 1 :], plus) if x in has]
        missing = [spell(x) for x in type_split(rust[k + 1 :], plus) if x not in has]
        rust = [*rust[: k + 1 if kept else k], *sum(([*x, plus] for x in kept), [])[:-1]]
    equal("the heads are not the same", rust, rattle)
    theirs = {x.name: x for x in members(unit, file, name)}
    mine = {x.name: x for x in members(unit, rust_file, name)}
    for n, text in added(unit).get((file, name), {}).items() if kind == "impl for" else ():
        x = theirs.get(f"{name}::{n}")
        if x and f"{name}::{n}" not in mine:
            if x.kind != "fn" or x.odd or not x.total:
                raise Differs(f"`{x.name}` is not `#[total]`, or has an attribute that no rule covers")
            equal("the text must be the one in `ONLY_IN_RATTLE`", Generic(x, True).plain(), toks(text))
            del theirs[x.name]
    unseen = []
    for n, x in theirs.items():  # rule 75
        if kind == "trait" and x.kind == "signature" and n in mine and mine[n].kind == "fn":
            own = {x.name for x in items(unit.text[rust_file], False, True)}
            takes = re.compile(rf".* as {name}(<.*>)?>::{n.split('::')[-1]}")
            if not any(takes.fullmatch(g) and f == rust_file and g not in own for (_, g), f in unit.functions.items()):  # rule 88
                unseen.append(f"the body of {n.split('::')[-1]}")
            mine[n] = one(unit, rust_file, "signature", n)
        elif kind == "impl for" and x.kind == "fn" and n in mine and unit.functions.get((file, n), rust_file) != rust_file:
            raise Differs(f"`functions` must name the file `{rust_file}` for `{n}`")
        elif kind == "impl for" and x.kind == "fn" and n not in mine:
            of = [f for (r, t), (f, *_) in unit.traits.items() if re.search(rf" as {t}(<.*>)?>$", name) and unit.functions.get((file, n)) == f]
            f, t = unit.functions.get((file, n)), name[:-1].split(" as ")[-1]
            if not of and f in unit.rust and found_in(unit, rust_file).get(t) == f"{module(unit.rust[f])}::{t}":
                of = [f]  # Another unit compares the trait.
            mine |= {n: y for f in of for y in provided(unit, f, "fn", n)}
    for n in [n for n in theirs if n not in mine and {(file, f"{k} {n}") for k in ("fn", "signature")} & set(unit.helpers)]:
        t, f = re.sub(r"^.* as (\w+).*$", r"\1", n.rsplit("::", 1)[0]), word(n.split("::")[-1])
        if any(f in without_tests(toks_of(u.text[r])) for u in (unit, *ALL) for r in u.rust if r in u.text and (u.name == unit.name or t in u.imports.get(r, {}))):
            raise Differs(f"`{n}` is only in Rattle, and a Rust text that can use it has the name `{f[1]}`")
        del theirs[n]
    if set(theirs) - set(mine):
        raise Differs(f"Rust does not have {', '.join(sorted(set(theirs) - set(mine)))}")
    missing += [n.split("::")[-1] for n in mine if n not in theirs]
    missing += unseen
    if missing != list(left_out):
        raise Differs(f"Rattle does not have {', '.join(missing) or 'nothing'}, and `units.py` says {', '.join(left_out) or 'nothing'}")
    if kind == "impl for" and (a.odd or b.odd):
        raise Differs(f"`{name}` has an attribute that no rule covers")
    for n, x in theirs.items():
        if x.kind != mine[n].kind or x.kind not in ("fn", "signature", "type", "const"):
            raise Differs(f"`{n}` has a form that no rule covers: {show(x.ts[:6])}")
        if x.kind in ("type", "const"):
            if mine[n].odd or x.odd:
                raise Differs(f"`{n}` has an attribute that no rule covers")
            equal(f"`{n}` is not the same", *(generic_text(unit, f, y.ts[2:], used) for f, y in ((rust_file, mine[n]), (file, x))))
            same_names(unit, file, rust_file, n, mine[n].ts[2:], x.ts[2:], used)
            methods(unit, mine[n].ts[2:] if x.kind == "const" else [], rust_file, n)
        elif x.kind == "signature":
            generic_function(unit, file, n, used, "signature", rust_file)
        elif (file, n) not in unit.functions and (file, n) not in unit.different:
            raise Differs(f"`{n}` is not in `functions`")
    # A trait and its bounds, or the trait and the type of an `impl`, have the same meaning.
    left = [t for x in missing if x not in unseen for t in toks(x)]
    names = [a.ts[1:] if kind != "trait" else [t for t in a.ts[1:] if t not in left or t in b.ts], b.ts[1:]]
    same_names(unit, file, rust_file, name, *names, used)


def covers(unit, file, name, covered):
    """`units.py` names each function of a compared trait: other checks use that list."""
    found = [x.name.split("::")[-1] for x in members(unit, file, name)]
    if found != list(covered):
        raise Differs(f"the trait has {', '.join(found)}, and `units.py` says {', '.join(covered)}")


def only_kind(name, text):
    """The kind of an item of `rattle_only`."""
    return "impl for" if name[0] == "<" else text.split()[0]


def only_rattle(unit, file, name, text, used):  # rule 29
    """A trait or an `impl` that only Rattle has: its text is fixed."""
    kind = only_kind(name, text)
    head = one(unit, file, kind, name)
    if head.odd:
        raise Differs(f"`{name}` has an attribute that no rule covers")
    if kind == "struct":
        equal("the text must be the one in `units.py`", [t for n, t in enumerate(head.ts) if t != P[","] or ts_at(head.ts, n + 1) != P["}"]], toks(text))
        return
    ts = [*head.ts, P["{"]]
    for x in members(unit, file, name):
        if x.odd or x.kind == "fn" and x.total == ((file, x.name) in unit.partial):
            raise Differs(f"`{x.name}` is not `#[total]`, or has an attribute that no rule covers")
        ts += Generic(x, True).plain() if x.kind in ("fn", "signature") else x.ts
    ts = [word("f64") if t == word("Real") else t for t in [*ts, P["}"]]]  # The rest of rule 1 is not for this text.
    ts, want = ([t for n, t in enumerate(x) if t != P[","] or ts_at(x, n + 1) != P["}"]] for x in (ts, toks(text)))
    equal("the text must be the one in `units.py`", values(unit, file, ts, used), values(unit, file, want, set()))
    for x in map(with_f64, for_f64(unit, file, kind, name)):
        if x not in [values(unit, file, toks(text), set()) for text in REPLACED]:
            raise Differs(f"`{x[1][1]}` is a function for `f64` that only Rattle has, and `replaced/known.py` does not have its text: {show(x)}")


@functools.lru_cache(None)
def types_in_crate(crate):  # rule 129
    """The names of the `struct`s and `enum`s of `proofs/CRATE/src/lib.rt`."""
    path = ROOT / "proofs" / crate / "src/lib.rt"
    return {x.name for x in items(path.read_text(), True, True) if x.kind in ("struct", "enum")} if re.fullmatch(r"\w+", crate) and path.is_file() else set()


def can_be_f64(unit, file, item):  # rule 129
    """Whether the type of an `impl` can be `f64`: not an array, a `Vec`, an integer, or a type of the unit or of [`types_in_crate`]. A type parameter can be."""
    first = re.match(r"[\[\w]*", item.name[1:])[0]
    own = {x.name for f in unit.rattle for x in items(unit.text[f], True, True) if x.kind in ("struct", "enum")}
    parameters = item.ts[1 : angles(item.ts, 1)] if ts_at(item.ts, 1) == ("p", "<") else []
    full = found_in(unit, file).get(first, "").split("::")
    own |= {first} if len(full) == 2 and full[1] in types_in_crate(full[0]) else set()
    return word(first) in parameters or first[:1] != "[" and first not in own and word(first) not in {*ZEROS, word("Vec")}


def for_f64(unit, file, kind, name):  # rule 129
    """The text of each function that an item of `rattle_only` gives to `f64`, with the values of the constants. `replaced/check.py` also calls this."""
    every = [(file, one(unit, file, kind, name))]
    if kind == "trait":  # A function with a body in the trait: each type of an `impl` takes it.
        every = [(f, x) for f in unit.rattle for x in items(unit.text[f], True, True) if x.kind == "impl for"]
        every = [(f, x) for f, x in every if re.sub(r"<.*", "", x.name[1:-1].rpartition(" as ")[2]).split("::")[-1] == name]
    if not any(can_be_f64(unit, f, x) for f, x in every):
        return []
    return [values(unit, file, Generic(x, True).plain(), set()) for x in members(unit, file, name) if x.kind == "fn"]


def with_f64(ts):
    return [word("f64") if t in (word("Real"), word("Self")) else t for t in ts]


ZEROS = {**{word(n): "0" for n in ("u8", "u16", "u32", "u64", "u128", "usize", "i8", "i16", "i32", "i64", "i128", "isize")}, word("bool"): "false"}


EMPTY = {word("Vec"): "Vec::new()", word("Option"): "None"}


def empty_field(unit, rust_file, x):  # rules 58 and 91
    """The value of `Default` for the type of the field `x`, or None."""
    if len(x) == 3 and x[1] == P[":"] and x[2] in ZEROS:
        return ZEROS[x[2]]
    if len(x) == 3 and x[1] == P[":"] and x[2] == word("f64"):
        return "0.0"
    if len(x) > 5 and x[1:3] == [P[":"], P["["]] and end(x, 2) == len(x) and P[";"] in x and ("p", "[") not in x[3:]:
        k = x.index(P[";"])
        one_ = empty_field(unit, rust_file, [*x[:2], *x[3:k]])
        return one_ and f"[{one_}; {show(x[k + 1 : -1])}]"
    known = unit.imports.get(rust_file, {})
    if x[1:] == [P[":"], word("AtomicBool")] and known.get("AtomicBool") == "core::sync::atomic":
        return "AtomicBool::new(false)"
    whole = len(x) > 4 and x[1] == P[":"] and x[3] == ("p", "<") and angles(x, 3) == len(x)
    if whole and x[2] in EMPTY and x[2][1] not in found_in(unit, rust_file):
        return EMPTY[x[2]]
    parts = type_split(x[4:-1], P[","]) if whole else []
    fixed = [known.get("HashMap"), known.get("FixedState")] == ["std::collections", "scx_base::hash"]
    return "HashMap::with_hasher(FixedState)" if fixed and x[2] == word("HashMap") and parts[2:] == [[word("FixedState")]] else None


def derived_default(unit, file, name, used):  # rule 58
    """The `impl Default for S` of Rattle gives the values of the one that Rust derives."""
    rust_file = unit.defaulted[file, name]
    if unit.structs.get((file, name)) != rust_file:
        raise Differs(f"no unit compares `struct {name}` of the same two files")
    every = items(unit.text[rust_file], False, True)
    item = next(x for x in every if (x.kind, x.name) == ("struct", name))
    if "Default" not in derived(item) or any(x.name in (f"<{name} as Default>", f"{name}::default") for x in every):
        raise Differs(f"`struct {name}` does not derive `Default` in Rust, or has another `default`")
    if item.ts[2] != P["{"]:
        raise Differs(f"`struct {name}` has a form that no rule covers")
    made = []
    for x in type_split([t for t in item.ts[3:-1] if t != word("pub")], P[","]):
        if x and not empty_field(unit, rust_file, x):
            raise Differs(f"`struct {name}` has a field that no rule covers: {show(x)}")
        made += [f"{x[0][1]}: {empty_field(unit, rust_file, x)}"] if x else []
    text = f"impl Default for {name} {{ fn default() -> Self {{ Self {{ {', '.join(made)} }} }} }}"
    only_rattle(unit, file, f"<{name} as Default>", text, used)


def another_text(unit, file, name, used):
    """A function of `different` has the same signature in the two languages, and another body. No rule accepts it."""
    rust_file, _ = unit.different[file, name]
    item = one(unit, file, "fn", name)
    a = without_body(one(unit, rust_file, "fn", name))
    if item.total == ((file, name) in unit.partial) or (file, name) in unit.functions:
        raise Differs("the Rattle function is not `#[total]` and not in `partial`, or it is also in `functions`")
    try:
        b = without_body(item, True)
    except Differs:  # The signature of Rattle has a form that no rule covers.
        if (file, name) not in unit.signatures:
            raise
        return
    for n, ((p, t), (q, _)) in enumerate(zip(a.params, b.params)):  # The names of a pattern have a meaning only in the body.
        if p[0] == "pattern" and q[0] == "id":
            a.params[n] = (q, t)
    for f in (a, b):
        f.body, f.kept, f.local, f.heads, f.patterns = [], [], {}, [], []
    b.closures(True)  # Rule 64, without the uses in the body.
    try:
        texts = [generic_text(unit, f, x.plain(), used) for f, x in ((rust_file, a), (file, b))]
        equal("the signatures are not the same", *texts)
        equal("the heads of the `impl` blocks are not the same", *(generic_text(unit, f, x.block, used) for f, x in ((rust_file, a), (file, b))))
        same_names(unit, file, rust_file, name, a.every(), b.every(), used, a.params)
    except Differs:
        if (file, name) not in unit.signatures:
            raise
    else:
        if (file, name) in unit.signatures:
            raise Differs("the signatures agree, so the function must not be in `signatures`")
    try:
        generic_function(unit, file, name, set(), rust_file=rust_file)
    except Differs:
        return
    raise Differs("the two texts agree, so the function must be in `functions`")


def another_item(unit, file, what, used):
    """An item of `unlike` has another text. No rule accepts it, so a function that names it is refused."""
    global LINKED, STRUCTS, ENUMS
    before, (rust_file, _) = (LINKED, STRUCTS, ENUMS), unit.unlike[file, what]
    kind, name = re.fullmatch(r"(struct|enum|trait|impl for|const) (.*)", what).groups()
    for f in (file, rust_file):
        if [(x.kind, x.name) for x in items(unit.text[f], f == file, True)].count((kind, name)) != 1:
            raise Differs(f"there must be one `{what}` in `{f}`")
    if (file, name) in {"struct": unit.structs, "enum": unit.enums, "trait": unit.traits, "impl for": unit.impls, "const": unit.consts}[kind]:
        raise Differs("the item is in `unlike`, and also in the list of its kind")
    lists = {"struct": "structs", "enum": "enums", "const": "consts"}  # The item can name itself.
    made = dataclasses.replace(unit, **{lists[kind]: {**getattr(unit, lists[kind]), (file, name): rust_file}}) if kind in lists else unit
    try:
        LINKED, STRUCTS, ENUMS = LINKED | linked([made]), STRUCTS | {n for _, n in made.structs}, ENUMS | linked_enums([made])
        if kind in ("struct", "enum"):
            generic_type(made, file, name, set(), kind, rust_file)
        elif kind == "const":
            text_constant(made, file, name, set())
        else:
            block(made, file, name, set(), kind, rust_file, ())
    except Differs:
        return
    finally:
        LINKED, STRUCTS, ENUMS = before
    raise Differs("the two texts agree, so the item must not be in `unlike`")


def left_out(unit, file):
    """The traits and the `impl T for S` of a Rust file that no unit compares."""
    drops = [x.name for x in items(unit.text[file], False, True) if x.kind == "impl for" and x.name.endswith(" as Drop>")]
    if drops:
        raise Differs(f"`{as_impl(drops[0])}` acts at the end of a value, and Rattle does not have that")
    known = {n for u in ALL for (_, n), (f, *_) in (*u.traits.items(), *u.impls.items()) if u.rust[f] == unit.rust[file]}
    apart = {n for u in ALL for (_, n), (f, _) in u.unlike.items() if u.rust[f] == unit.rust[file]}
    known |= {re.sub("^(impl for|trait) ", "", n) for n in apart if n.startswith(("impl for ", "trait "))}
    found = [x.name for x in items(unit.text[file], False, True) if x.kind in ("trait", "impl for") and x.name not in known]
    want = [n for u in ALL for f, names in u.left_out.items() if u.rust[f] == unit.rust[file] for n in names]
    what = "trait and `impl`"
    if any(u.rust[f] == unit.rust[file] for u in ALL for f in u.complete):  # rule 44
        what = "trait, `impl`, type and function"
        same = {("fn", n) for u in ALL for f, n in u.fixed if f in u.rust and u.rust[f] == unit.rust[file]}
        for u in ALL:
            for k, names in (("fn", {**u.functions, **{x: f for x, (f, _) in u.different.items()}}), ("struct", u.structs), ("enum", u.enums), ("type", u.types)):
                same |= {(k, n) for (_, n), f in names.items() if u.rust[f] == unit.rust[file]}
        same |= {tuple(n.split(" ", 1)) for n in apart}
        more = [x for x in items(unit.text[file], False, True) if x.kind in ("fn", "struct", "enum", "type") and x.name[0] != "<"]
        more = [(x.kind, x.name) for x in more if (x.kind, x.name) not in same and x.name.split("::")[0] not in known]
        types = {n for k, n in more if k == "struct"}
        found += [f"{k} {n}" for k, n in more if n.split("::")[0] not in types or "::" not in n]
        found += [f"mod {x.name}" for x in items(unit.text[file], False, True) if x.kind == "mod" and x.ts[2:3] == [P["{"]]]
    else:
        same = {n for u in ALL for (_, n), f in u.structs.items() if u.rust[f] == unit.rust[file]} | {n.split(" ", 1)[1] for n in apart}
        own = {f"struct {x.name}" for x in items(unit.text[file], False, True) if x.kind == "struct" and x.name not in same}
        found += sorted(own & set(want))
    if set(found) != set(want):  # An `impl` can give a meaning to an operator, or to the end of a value.
        odd = sorted(set(found) ^ set(want)) or sorted(found)
        raise Differs(f"`left_out` in `units.py` must have each {what} that no unit compares: {', '.join(odd)}")


def inner_attributes(text):
    """The attributes `#![..]` at the start of a file."""
    ts, i = list(lex(text, True)[0]), 0
    while ts[i : i + 2] == [P["#"], ("p", "!")]:
        i = end(ts, i + 2)
    return ts[:i]


def read_by(unit, file, used):
    """Adds the constants of the file that the value of a constant of `used` reads: the comparison of that value also reads them."""
    text = {x.name: {t[1] for t in x.ts[2:] if t[0] == "id"} for x in items(unit.text[file], file in unit.rattle, True) if x.kind == "const"}
    now = [n for f, n in used if f == file]
    while now:
        new = {m for m in text.get(now.pop(), ()) if m in text and (file, m) not in used}
        used |= {(file, m) for m in new}
        now += new


def owns(unit, file, x):  # rule 113
    """Whether `x` is `unsafe impl Owns for S` with only `ghost` items, where `Owns` is the trait of `core`."""
    inside = [y for y in items(unit.text[file], True, True) if y.name.startswith(f"{x.name}::")]
    given = found_in(unit, file).get("Owns") == "core::marker::Owns"
    return given and x.name.endswith(" as Owns>") and x.odd == ["unsafe"] and all(y.kind == "ghost" for y in inside)


def whole_generic(unit, file, used):
    """Nothing in a Rattle text is without a check."""
    for f in (*unit.rust, file):
        read_by(unit, f, used)
    blocks = {**unit.traits, **unit.impls}
    only_there = [*unit.rattle_only, *((f, f"<{n} as Default>") for f, n in unit.defaulted)]
    known = {
        "fn": {n for f, n in (*unit.functions, *unit.fixed, *unit.different, *unit.twins) if f == file}
        | {f"{n}::{m}" for (f, n), names in added(unit).items() if f == file for m in names}
        | {f"{n}::{m}" for (f, n), (_, covered) in unit.defaults.items() if f == file for m in covered},
        "signature": {f"{n}::{m}" for (f, n), (_, covered, _) in unit.traits.items() if f == file for m in covered},
        "const": {n for f, n in (*used, *unit.consts) if f == file},
        "struct": {n for f, n in (*unit.structs, *unit.defaults, *unit.rattle_only) if f == file},
        "enum": {n for f, n in unit.enums if f == file},
        "trait": {n for f, n in (*unit.traits, *unit.rattle_only) if f == file},
        "impl for": {n for f, n in (*unit.impls, *only_there) if f == file},
    }
    apart = [n for f, n in unit.unlike if f == file]
    for kind in known:
        known[kind] |= {n[len(kind) + 1 :] for n in apart if n.startswith(f"{kind} ")}
    checked = [f"{n}::" for f, n in (*blocks, *only_there) if f == file] + [f"{n[9:]}::" for n in apart if n.startswith("impl for ")]
    only = tuple(f"{n}::" for f, n in only_there if f == file)
    head = inner_attributes(unit.text[file])
    helpers = {n for f, n in unit.helpers if f == file}
    named = sorted(n for f, n in used if f == file and f"const {n}" in helpers)
    if named:  # `gaps` says of each entry that no compared function names it.
        raise Differs(f"a compared function names a constant of `helpers`: {', '.join(named)}")
    alone = []
    for x in items(unit.text[file], True, True):
        if any(f"{x.kind} {x.name}" == n or x.name.startswith(f"{re.sub('^(impl for|[a-z]+) ', '', n)}::") for n in helpers):
            names = re.fullmatch(r"<(\w+).* as (\w+).*>", x.name)
            if x.kind == "impl for" and not {f"struct {names[1]}", f"trait {names[2]}"} & helpers and not owns(unit, file, x):
                raise Differs(f"`{as_impl(x.name)}` is in `helpers`, and can give a meaning to an operator of a compared type")
            continue
        inside = any(x.name.startswith(n) for n in checked)
        if x.name.startswith(only) if only else False:
            continue
        if inside and x.kind in ("ghost", "type", "const"):  # [`block`] compares each `type` and `const`.
            continue
        if x.kind == "type" and (file, x.name) in unit.types:
            continue
        if x.kind in known:
            if x.kind == "const" and x.name not in known[x.kind] and f"const {x.name}:" in unit.heads[file] and not x.odd:
                head += x.ts  # No compared text has this constant: `heads` has its text.
            elif x.name not in known[x.kind]:
                alone.append(f"`{x.kind} {x.name}`")
        else:
            if x.odd:
                raise Differs(f"`{x.kind} {x.name}` has an attribute that no rule covers: {'; '.join(x.odd)}")
            head += x.ts
    if alone:
        raise Differs(f"{', '.join(alone)} is not compared with anything")
    equal("the head of the file must be the one in `units.py`", head, toks(unit.heads[file]))


def takes_least(ts):
    """Whether a text has `x.min(y)` or the name `Real::min`, also with `max`. The type of `x` can be an integer."""
    for i, t in enumerate(ts):
        if t in (word("min"), word("max")):
            if ts_at(ts, i - 1) == P["::"] or ts_at(ts, i - 1) == P["."] and ts_at(ts, i + 1) == P["("] and ts_at(ts, i + 2) != P[")"]:
                return True
    return False


def gaps(unit):
    """What the comparison of a generic unit does not cover."""
    out = []
    for (_, n), (f, _, names) in unit.traits.items():
        if names:
            out.append(f"of `trait {n}` in `{f}.rs`: {', '.join(f'`{x}`' for x in names)}")
    for (_, n), (f, names) in unit.impls.items():
        if names:
            out.append(f"of `{as_impl(n)}` in `{f}.rs`: {', '.join(f'`{x}`' for x in names)}")
    for f, names in unit.left_out.items():
        if names:
            out.append(f"in `{f}.rs`: {', '.join(f'`{as_impl(n)}`' for n in names)}")
    for (f, n), why in unit.helpers.items():
        out.append(f"`{n}` in `{pathlib.Path(unit.rattle[f]).name}`: only Rattle has it, and no compared function names it: {why}")
    for (_, n), (f, why) in unit.different.items():
        out.append(f"`{n}` in `{f}.rs`: the text of Rattle is another one, because {why}")
    for (r, n), (path, law, sums, why, *_) in unit.no_overflow.items():  # rule 211
        text = f"`{n}` in `{unit.functions[r, n]}.rs`: that the texts agree if {' or '.join(f'`{x}`' for x in sums)} overflows: a Rust build with overflow checks panics there, and Rattle wraps"
        out.append(f"{text}. The program does not check the reason: {why} (`{law}`, `{unit.crate(r)}/{path}`)")
    for (_, n), (f, why) in unit.unlike.items():
        out.append(f"`{n}` in `{f}.rs`: the text of Rattle is another one, because {why}")
    for kind, types in (("struct", unit.structs), ("enum", unit.enums)):
        for (file, n), f in types.items():
            a, b = (derived(next(x for x in items(unit.text[g], g in unit.rattle, True) if (x.kind, x.name) == (kind, n))) for g in (f, file))
            names = sorted(a - b - ({"Default"} if (file, n) in unit.defaulted else set()))
            if names:
                out.append(f"of `{kind} {n}` in `{f}.rs`, what Rust derives: {', '.join(f'`{x}`' for x in names)}")
    for (file, n), f in unit.structs.items() if unit.generic else ():  # rule 215
        if names := absent_fields(unit, file, n, f):
            out.append(f"of `struct {n}` in `{f}.rs`, these fields, which Rattle does not have: {', '.join(f'`{x}`' for x in names)}. No compared function reads them")
    for (file, trait), (_, struct) in unit.capacities.items():  # rule 136
        numbers = without_capacity(unit, file, trait, struct)[1]
        out.append(f"`{struct}<L>` of `{unit.name}` for another `L` than {' and '.join(map(str, numbers))}. Rust uses no other number")
    least = [n for (r, n) in unit.functions if takes_least(one(unit, r, "fn", n).ts)]
    if least:
        out.append(f"of `{unit.name}`, the sign of the zero that `min` or `max` gives for `0.0` and `-0.0`: {', '.join(f'`{n}`' for n in least)}")
    exact = [n for (r, n) in unit.functions if word("ExactClone") in one(unit, r, "fn", n).ts]
    if exact:  # rule 114
        out.append(f"of `{unit.name}`, these functions for an iterator whose clone does not give the same items: {', '.join(f'`{n}`' for n in exact)}")
    unsized = [n for (_, n), f in unit.functions.items() if unit.generic and any(starts(x, k, "?Sized") for x in [rust_of(unit, f, n)] for k in range(len(x)))]
    if unsized:  # rule 121
        out.append(f"of `{unit.name}`, these functions for a type without a size, as `dyn T`: {', '.join(f'`{n}`' for n in unsized)}")
    partial = [n for _, n in unit.partial]
    if partial:
        out.append(f"of `{unit.name}`, that these functions end: {', '.join(f'`{n}`' for n in partial)}")
    return out


def rust_of(unit, file, name):
    """The tokens of a compared Rust function, or `[]` for one that a trait gives (rule 75)."""
    return next((x.ts for x in items(unit.text[file], False, True) if (x.kind, x.name) == ("fn", name)), [])


def as_impl(name):
    """`impl T for S` for `<S as T>`, and `trait T` for `T`. `fn f` and `struct S` stay as they are."""
    made = re.fullmatch(r"<(.*) as (.*)>", name)
    if not made and " " in name:
        return name
    return f"impl {made[2]} for {made[1]}" if made else f"trait {name}"


# The comparison


def imports(unit, file):
    found, wanted = {}, unit.imports[file]
    for item in items(unit.text[file], False, unit.generic):
        if item.kind == "use":
            if item.odd:
                raise Differs(f"`{file}.rs` has an import with the attribute {'; '.join(item.odd)}")
            parts = []
            for ts in (x[1:-1] for x in (flat(item.ts) if unit.generic else [item.ts])):
                if ts[-1] == P["}"]:
                    j = find(ts, (P["{"],), 0)
                    parts += [(show(ts[: j - 1]), n) for n in split(ts[j + 1 : -1], P[","])]
                else:
                    parts.append((show(ts[:-2]), ts[-1:]))
            for path, n in parts:
                if unit.generic and len(n) == 3 and n[1] == word("as") and n[0][0] == n[2][0] == "id":
                    path, n = f"{path if n[0] == word('self') else f'{path}::{n[0][1]}'} as {n[2][1]}", n[2:]  # `use a::{self as b};` is `use a as b;`.
                elif unit.generic and n == [word("self")] and " :: " in path:
                    path, _, last = path.rpartition(" :: ")
                    n = [word(last)]
                if len(n) != 1 or n[0][0] != "id":
                    if n:
                        raise Differs(f"`{file}.rs` has an import that no rule covers: {show(item.ts)}")
                    continue
                if n[0][1] in found:
                    raise Differs(f"`{file}.rs` imports `{n[0][1]}` two times")
                found[n[0][1]] = path.replace(" :: ", "::") if " as " in path else path.replace(" ", "")
                of_std = re.match(r"std::(\w+)", found[n[0][1]])
                if unit.generic and of_std and word(of_std[1]) in OF_CORE:  # rule 52
                    found[n[0][1]] = "core" + found[n[0][1]][3:]
        elif item.name in wanted and item.kind != "impl" or item.kind in ("macro_rules", "extern"):
            raise Differs(f"`{file}.rs` has an item that no rule covers: {item.kind} {item.name}")
    known = {(n, p) for u in ALL for f, names in u.imports.items() if u.rust[f] == unit.rust[file] for n, p in names.items()}
    known |= set(unit.known.get(file, {}).items())
    for name, path in found.items():
        if (name, path) not in known:  # It can be a trait, whose methods can hide those with `&self`.
            raise Differs(f"`{file}.rs` takes `{name}` from {path}, which no unit has in `imports`")
    for name, path in wanted.items():
        if found.get(name) != path:
            raise Differs(f"`{file}.rs` takes `{name}` from {found.get(name)}, not from {path}")


def fields(unit, file, name):  # rule 17
    """The fields of a `struct`, without the `ghost` ones of Rattle."""
    found = [x for x in items(unit.text[file], file in unit.rattle) if (x.kind, x.name) == ("struct", name)]
    if len(found) != 1 or found[0].odd not in (["derive ( Clone , Copy )"], ["derive ( Clone , Copy , Debug )"]):
        raise Differs(f"`struct {name}` must be there one time, with `Clone` and `Copy` and no other attribute")
    ts = found[0].ts
    if ts[2:3] != [P["{"]]:
        raise Differs(f"`struct {name}` has no list of fields")
    parts = [x for x in split(ts[3:-1], P[","]) if x]
    if file not in unit.rattle:
        return parts
    return [scan(x, wrappers) for x in parts if x[0] != word("ghost")]


def lifted(unit):  # rules 100 and 185
    """The unit, where each closure of `lifted` and each parameter of `chosen` is a function of the Rust file."""
    for (file, outer, name), head in unit.lifted.items():
        unit = unit.changed(file, lift(unit, file, outer, name, head))
    for (file, outer, name), text in unit.chosen.items():
        unit = unit.changed(file, choose(unit, file, outer, name, text))
    return unit.without_lifted()


def lift(unit, file, outer, name, head):
    """`let name = |x: A| { E };` in the function `outer` becomes the function `head { E }`. Its first parameters are what the closure reads."""

    def need(fine, why):
        if not fine:
            raise Differs(f"the closure `{name}` of `{outer}` cannot be a function: {why}")

    text = unit.text[file]
    (ts, at), item, me = lex(text, True), one(unit, file, "fn", outer), word(name)
    lo, hi = item.span
    f, g = Generic(item, False), Generic(items(f"{head} {{ }}", False, True)[0], False)
    need(not f.block and g.name == name, "the head in `units.py` is not that of a function beside `outer`")
    sizes = {x[1][1] for x in f.types if x[0] == word("const")}
    ts = [("local", t[1]) if t[0] == "id" and t[1] in sizes else t for t in ts]  # As in `Generic`.
    found = [i for i in range(lo, hi) if ts[i] == word("let") and starts(ts[i:hi], 1 + (ts[i + 1] == word("mut")), f"{name} = |")]
    need(len(found) == 1, "there must be one `let` with it")
    k = found[0]
    c = k + 3 + (ts[k + 1] == word("mut"))
    d = next((j for j in range(c + 1, hi) if ts[j] == BAR), None)
    need(d and ts[d + 1] == P["{"] and ts[end(ts, d + 1)] == P[";"], "its text is not `|..| { .. };`")
    e = end(ts, d + 1)
    body, own = ts[d + 1 : e], [x for x in type_split(ts[c + 1 : d], P[","]) if x]
    own = [[x[1], x[2], x[0], *x[3:]] if x[0] == word("mut") and len(x) > 3 else x for x in own]  # As in `Generic`.
    need(all(len(x) > 2 and x[0][0] == "id" and x[1] == P[":"] for x in own), "each parameter must have a name and a type")
    count = len(g.params) - len(own)
    need(count >= 0 and not g.patterns, "the head has other parameters")
    caught, given = g.params[:count], g.params[count:]
    lent = [x for x in caught if x not in f.params and x[1][:2] == toks("&mut")]  # rule 237
    values = [x for x in caught if x not in lent and x[0] not in [p for p, _ in f.params]]  # rule 190
    need(all(x in f.params or x in values or x in lent for x in caught), "the head has a first parameter that `outer` does not have with that type")
    generic, objects = {x[0]: x for x in g.where}, []
    for n, (x, (p, t)) in enumerate(zip(own, given)):
        need(x[0] == p, "the names of the parameters are not the same")
        if starts(x, 2, "&dyn Fn(") and starts(t, 0, "impl Fn(") and x[4:] == t[1:]:  # rule 190
            need(all(ts_at(body, i + 1) == P["("] and ts_at(body, i - 1) not in (P["."], P["::"]) for i, t in enumerate(body) if t == p), f"it does not only call `{p[1]}`")
            objects.append(n)
        elif x[2:] != t:  # `&dyn Fn(A) -> R` is `C`, where `C: Fn(A) -> R`, for a parameter that the closure only calls.
            bound = generic.get(t[0], []) if len(t) == 1 and [t[0]] in g.types and [t[0]] not in f.types else []
            need(starts(x, 2, "&dyn Fn(") and bound[2:] == x[4:], f"the type of `{p[1]}` is not the same")
            need(all(ts_at(body, i + 1) == P["("] and ts_at(body, i - 1) not in (P["."], P["::"]) for i, t in enumerate(body) if t == p), f"it does not only call `{p[1]}`")
            objects.append(n)
    fresh = [given[n][1] for n in objects if len(given[n][1]) == 1]
    need(len({t[0] for t in fresh}) == len(fresh), "two parameters have one type parameter")
    need(all(x in f.types or x in fresh for x in g.types), "the head has a type parameter that `outer` does not have")
    need(all(x in f.where or [x[0]] in fresh for x in g.where), "the head has a bound that `outer` does not have")
    kept = []
    for v, t in values:  # rule 190
        lets = [i for i in range(hi - len(f.body) - 1, k) if ts[i] == word("let") and ts[i + 1 : i + 3] == [v, P["="]]]
        need(len(lets) == 1 and bound_times(f, v) == 1 and block_end(ts, lets[0]) > e, f"`{v[1]}` is not a parameter, and not the name of one `let` before it")
        s = ts[lets[0] + 3]
        counts = t == [word("usize")] and ts[lets[0] + 4 : lets[0] + 9] == toks(".len();") and bound_times(f, s) == 1 and any(p == s and starts(a, 0, "&[") for p, a in f.params)
        need(counts or not {x[1] for x in t} & {"f32", *(n[1] for n in ZEROS)} - {"bool"}, f"no type in the text decides the numbers in `{v[1]}`")
        kept.append(lets[0])
    if lent:
        need(lent == caught and ts[k + 1] == word("mut"), "it is not `let mut`, or not each first parameter is a value that it changes")
        kept += lent_lets(ts, (hi - len(f.body) - 1, k, e), f, lent, body, need)
    names, inner = {p for p, _ in caught}, {x[0] for x in own} | {t for x in bindings(body) for t in x if t[0] == "id"}
    start = hi - len(f.body) - 1
    local = {t for a, b in binding_spans(ts[start:hi]) for t in ts[start + a : start + b] if t[0] == "id" and not k < start + a < e} | {p for p, _ in f.params}
    # A name before `::` is the path of a type or a module: a local value has no `::`.
    reads = {t for i, t in enumerate(body) if t[0] == "id" and t not in KEYWORDS and ts_at(body, i - 1) not in (P["."], P["::"]) and ts_at(body, i + 1) != P["::"]}
    need(not reads & local - inner - names, f"it reads {show(sorted(reads & local - inner - names))}")
    need(names <= reads and not names & inner, "a first parameter is not a value that it reads")
    calls_ = [i for i in range(lo, hi) if ts[i] == me and not k < i < c]
    need(all(i > e and ts[i + 1] == P["("] and ts[i - 1] not in (P["."], P["::"]) for i in calls_), "it has a use that is not a call after its `let`")
    if lent and calls_:  # rule 237
        stop = e
        while stop <= calls_[-1] or ts[stop - 1] not in (P[";"], P["}"]) and ts[stop] != P["}"]:
            stop = end(ts, stop) if ts[stop] in CLOSE else stop + 1
        need(not any(ts[i] in names and ts[i - 1] not in (P["."], P["::"]) for i in range(e, stop)), "`outer` uses a value that it changes, before its last call")
    closures = [i for i in range(start, hi) if ts[i] == BAR and not has_operand(ts, i) and BAR in ts[i + 1 : hi]]
    for i, j in [(start + a, start + b) for a, b in binding_spans(ts[start:hi])] + [(i, ts.index(BAR, i + 1)) for i in closures]:
        if not names & set(ts[i:j]) or k < i < e or i in kept:
            continue
        need(ts[i] == BAR, "`outer` binds a name that it reads")
        depth, m = 0, j + 1
        while depth or ts[m] not in (P[")"], P[","], P[";"], P["}"], P["]"]):
            depth += (ts[m] in CLOSE) - (ts[m] in CLOSE.values())
            m += 1
        need(me not in ts[j:m] and not i < k < m, "a closure of `outer` binds a name that it reads, and has a call of it")
    cut = [(at[k][0], at[e][1], "")]
    for i in calls_:
        parts, j, stop = [i + 2], i + 2, end(ts, i + 1) - 1
        while j < stop:  # The place of each argument.
            if ts[j] == BAR and not has_operand(ts, j):
                j = ts.index(BAR, j + 1)
            if ts[j] == P[","]:
                parts.append(j + 1)
            j = end(ts, j) if ts[j] in CLOSE else j + 1
        parts = [j for j in parts if j < stop]
        need(len(parts) == len(own), "a call has another number of arguments")
        cut += [(at[i + 2][0], at[i + 2][0], "".join(f"{'&mut ' if lent else ''}{p[1]}, " for p, _ in caught))]
        for n in objects:
            named = ts[parts[n] + 1][0] == "id" and ts[parts[n] + 1] not in KEYWORDS and ts[parts[n] + 2] in (P[","], P[")"])  # rule 190
            need(ts[parts[n]] == P["&"] and (ts[parts[n] + 1] == BAR or named and starts(given[n][1], 0, "impl")), "a call does not give it `&|..| ..`")
            if not named:
                cut.append((*at[parts[n]], ""))
    result = g.result[1:]
    m = next((i for i in range(d + 2, e) if starts(ts, i, "Ok::<") and end(ts, angles(ts, i + 2)) == e - 1), None)
    if m:  # `Ok::<A, B>(x)` at the end is `Ok(x)`, where the result is `Result<A, B>`.
        need(ts[m - 1] in (P[";"], P["}"]) and single(result) == [word("Result"), *single(ts[m + 2 : angles(ts, m + 2)])], "the type at its end is not its result")
        body_text = text[at[d + 1][0] : at[m][1]] + text[at[angles(ts, m + 2)][0] : at[e - 1][1]]
    else:
        body_text = text[at[d + 1][0] : at[e - 1][1]]
    made, last = "", at[lo][0]
    for a, b, new in sorted(cut):  # The parts do not overlap.
        made, last = made + text[last:a] + new, b
    return text[: at[lo][0]] + made + text[last : at[hi - 1][1]] + f"\n{head} {body_text}\n" + text[at[hi - 1][1] :]


def lent_lets(ts, places, f, lent, body, need):  # rule 237
    """The places of the `let` of the values that a closure changes. `places` has the start of the body of `f`, and the start and the end of the closure."""
    (start, k, e), found = places, []
    for v, t in lent:
        after = [i + 1 for i, x in enumerate(body) if x == v and ts_at(body, i - 1) not in (P["."], P["::"])]
        need(bound_times(f, v) == 1, f"`{v[1]}` has more than one binding")
        if (v, [word("mut"), *t[2:]]) in f.params:
            need(starts(t, 2, "impl FnMut(") and all(ts_at(body, i) == P["("] for i in after), f"it does not only call `{v[1]}`")
            continue
        lets = [i for i in range(start, k) if starts(ts, i, f"let mut {v[1]} = std::mem::replace(")]
        need(len(lets) == 1 and starts(ts, lets[0] + 13, ").into_iter().peekable();") and block_end(ts, lets[0]) > e, f"`{v[1]}` is not a list that it takes from the front")
        o, comma, w = ts[lets[0] + 10 : lets[0] + 13]
        need(o[0] == w[0] == "id" and comma == P[","] and bound_times(f, o) == 1, f"the list of `{v[1]}` is not known")
        lists = [single(x) for p, x in f.params if p == o and starts(x, 0, "&mut Vec<")]
        need(lists and single(t) == [*toks("&mut Peekable<IntoIter<"), *lists[0][4:], ("p", ">")], f"the type of `{v[1]}` is not that of the items of `{o[1]}`")
        need(all(starts(body, i, ".next_if(") for i in after), f"it does not only have `{v[1]}.next_if(..)`")
        found.append(lets[0])
    return found


def by_size(text, name):
    """The function that each arm `[a, b, c] => f(&[a, b, c]),` of `match *v.as_slice() { .. }` gives for the size `3`, and the result, or None."""
    ts = toks(text)
    found = holes(ts, 0, "fn _1<const _2: usize>(_3: &[f64; _2]) -> _4 { match *_3.as_slice() {")
    if not found or found[0] != word(name) or end(ts, find(ts, (P["{"],), 0)) != len(ts):
        return None
    i, of = find(ts, (P["{"],), 0) + 9, {}
    while ts[i] == P["["]:
        j = end(ts, i)
        names, f = split(ts[i + 1 : j - 1], P[","]), ts[j + 1]
        call = [("p", "=>"), f, *toks("(&"), *ts[i:j], *toks("),")]
        if ts[j : j + len(call)] != call or f[0] != "id" or f in names or len(names) in of or len({*sum(names, [])}) != len(names) or any(len(x) != 1 or x[0][0] != "id" or x[0] in KEYWORDS or x == [word("_")] for x in names):
            return None
        i, of[len(names)] = j + len(call), f
    return (of, found[3]) if of and ts[i : i + 2] == [word("_"), ("p", "=>")] and find(ts, (P["}"],), i) == len(ts) - 2 else None


def choose(unit, file, outer, name, made):  # rule 185
    """The Rust text, where the last parameter `name: fn(&[f64; N]) -> R` of the function `outer` is the function `made`, which chooses by `N`."""

    def need(fine, why):
        if not fine:
            raise Differs(f"the parameter `{name}` of `{outer}` cannot be a function: {why}")

    text, me, of = unit.text[file], word(name), by_size(made, name)
    need(of, "the text in `units.py` does not choose a function by the size of its array")
    arms, result = of
    (ts, at), item = lex(text, True), one(unit, file, "fn", outer)
    (lo, hi), f = item.span, Generic(item, False)
    every = items(text, False, True)
    need(name not in found_in(unit, file) and not any(x.name.split("::")[-1] == name for x in every), "the file has this name")
    sizes = [x[1] for x in f.types if x[0] == word("const")]
    need(not f.block and f.params and f.params[-1][0] == me and any(f.params[-1][1] == [*toks("fn(&[f64;"), n, *toks("]) ->"), result] for n in sizes), "it is not the last one, with the type `fn(&[f64; N]) -> R`")
    uses = [i for i in range(lo, hi) if ts[i] == me]
    need(bound_times(f, me) == 1 and all(ts[i + 1] == P["("] and ts[i - 1] not in (P["."], P["::"]) and len(arguments(ts[i + 2 : end(ts, i + 1) - 1]) or []) == 1 for i in uses[1:]), "it has a use that is not a call")
    close = end(ts, next(i for i in range(lo, hi) if ts[i] == P["("])) - 1
    need(ts[uses[0] - 1] == P[","] and P[","] not in ts[uses[0] : close - 1], "it is not the last one")
    cut = [(uses[0] - 1, close)]
    for i in (i for i, t in enumerate(ts) if t == word(outer) and ts_at(ts, i - 1) != word("fn")):
        need(ts[i + 1] == P["("] and ts[i - 1] not in (P["."], P["::"]), f"a use of `{outer}` is not a call")
        stop = end(ts, i + 1) - 1
        stop -= ts[stop - 1] == P[","]
        g, count = ts[stop - 1], len(arguments(ts[i + 2 : stop]) or [])
        need(count == len(f.params) and ts[stop - 2] == P[","] and g in arms.values(), f"a call of `{outer}` does not end with the name of a function of the text in `units.py`")
        (n,) = [n for n, x in arms.items() if x == g] if [*arms.values()].count(g) == 1 else [None]
        of_g = Generic(one(unit, file, "fn", g[1]), False)
        fine = len(of_g.params) == 1 and of_g.params[0][1] == toks(f"&[f64; {n}]") and not of_g.types and of_g.result == [P["->"], result]
        need(fine, f"`{g[1]}` does not take the array of its arm")
        around = [x for x in every if x.kind == "fn" and x.span[0] <= i < x.span[1]]
        need(len(around) == 1, "a call is in no function")
        for x in (g, word(outer)):
            need(not bound_times(Generic(around[0], False), x), f"`{x[1]}` is another value at a call of `{outer}`")
        cut.append((stop - 2, stop))
    last = at[hi - 1][1]
    return cut_out(text[:last] + f"\n{made}\n" + text[last:], at_with(at, hi, len(made) + 2), cut)


def at_with(at, k, more):
    """The places `at`, with `more` for each token from `k`."""
    return [*at[:k], *((a + more, b + more) for a, b in at[k:])]


def cut_out(text, at, spans):
    """`text` without the tokens of each span `(i, j)`. `at` has the place of each token."""
    out, last = "", 0
    for i, j in sorted(spans):
        out, last = out + text[last : at[i][0]] + " ", at[j - 1][1]
    return out + text[last:]


def without_capacity(unit, file, trait, struct):  # rule 136
    """The Rattle text without `trait`, its `impl`s and its bounds, and the numbers that have an `impl`."""
    text = unit.text[file]
    ts, at = lex(text, True)
    ts, spans, numbers = list(ts), [], []

    def need(fine, why):
        if not fine:
            raise Differs(f"`trait {trait}` of `capacities` {why}")

    for i, t in enumerate(ts):
        if t != word(trait):
            continue
        if ts_at(ts, i - 1) in (word("trait"), word("impl")):
            is_trait, first = ts[i - 1] == word("trait"), i - 1
            n = ts_at(ts, i + 3 if is_trait else i + 2)
            need(n and n[0] == ("id" if is_trait else "i"), "has a form that no rule covers")
            head = toks(f"trait {trait}<const {n[1]}: usize> {{" if is_trait else f"impl {trait}<{n[1]}> for () {{")
            need(ts[first : first + len(head)] == head, "has a form that no rule covers")
            first -= ts_at(ts, first - 1) == word("pub")
            need(ts_at(ts, first - 1) in (None, P["}"], P[";"]), "has an attribute or another word before it")
            k = i - 2 + len(head)
            j = end(ts, k)
            k += 1
            while k < j - 1:
                need(ts[k] == word("ghost"), "has an item that is not `ghost`")
                k = ghost(ts, k)[0]
            spans.append((first, j))
            numbers += [] if is_trait else [n[1]]
            continue
        first = i - 3
        need(first > 0 and ts[first:i] == toks("():") and ts_at(ts, i + 1) == ("p", "<") and ts_at(ts, i + 3) == ("p", ">"), "has another use")
        n, j = ts[i + 2], i + 4
        k = next((k for k in range(first - 1, -1, -1) if ts[k] in (P[";"], P["{"], P["}"])), -1) + 1
        need(ts[k] == word("impl") and word("where") in ts[k:first], "has a bound that is not on an `impl`")
        w = ts.index(word("where"), k)
        need(starts(ts[k:w], w - k - 4, f"{struct}<{n[1]}>") and any(starts(ts, m, f"const {n[1]}: usize") for m in range(k, w)), f"has a bound on an `impl` that is not for `{struct}<{n[1]}>`")
        need(ts_at(ts, first - 1) in (word("where"), P[","]) and ts_at(ts, j) in (P[","], P["{"]), "has a bound that is not alone")
        j += ts[j] == P[","]
        spans.append((first - (first - 1 == w and ts_at(ts, j) == P["{"]), j))
    need(numbers and len(set(numbers)) == len(numbers), "has no `impl`, or one two times")
    return cut_out(text, at, spans), sorted(numbers)


def crate_of(unit, file):  # rule 136
    """The text of each file of the crate of the Rust file `file`. An example has only its own files."""
    path = unit.rust[file]
    if path not in LOADED:
        return {p: unit.text[f] for f, p in unit.rust.items()}
    folder = TREE["root"] / path.split("/src/")[0]
    if not (folder / "Cargo.toml").is_file():
        raise Differs(f"`capacities` needs each file of the crate `{folder.name}`: use `--scx`")
    return {str(p.relative_to(TREE["root"])): p.read_text() for p in sorted((folder / "src").rglob("*.rs"))}


def whole_number(ts, constants, functions, values=None):  # rule 136
    """The value of a Rust constant expression of `usize` with `+`, `-`, `*`, `/`, constants, and calls of functions that are such an expression."""
    values, i = values or {}, 0

    def one_():
        nonlocal i
        t, i = ts_at(ts, i), i + 1
        if t == P["("]:
            x = sum_()
            i += 1
            if ts_at(ts, i - 1) != P[")"]:
                raise Differs("a constant is not understood")
            return x
        if t and t[0] == "i":
            return t[1]
        if t in values:
            return values[t]
        if t in functions and ts_at(ts, i) == P["("]:
            j = end(ts, i)
            (param, body), given, i = functions[t], ts[i + 1 : j - 1], j
            return whole_number(body, constants, functions, {param: whole_number(given, constants, functions, values)})
        if t in constants and ts_at(ts, i) not in (P["("], P["::"]):
            return whole_number(constants[t], constants, functions)
        raise Differs(f"a constant is not understood: {show(ts)}")

    def part(next_, signs):
        nonlocal i
        x = next_()
        while (sign := ts_at(ts, i)) in signs:
            i += 1
            y = next_()
            if sign == ("p", "/") and y == 0 or sign == ("p", "-") and y > x:
                raise Differs(f"a constant has no value: {show(ts)}")
            x = {"+": x + y, "-": x - y, "*": x * y, "/": x // (y or 1)}[sign[1]]
        return x

    def product():
        return part(one_, (("p", "*"), ("p", "/")))

    def sum_():
        return part(product, (("p", "+"), ("p", "-")))

    x = sum_()
    if i != len(ts) or x >= 2**64:
        raise Differs(f"a constant is not understood: {show(ts)}")
    return x


def numbers_of(texts, home, struct):  # rule 136
    """Each number that the crate `texts` can give to the `const` parameter of `struct`, which is in the file `home`, with a file that gives it."""
    files = {p: without_tests(list(lex(x, True)[0])) for p, x in texts.items()}
    own, found = files[home], {}

    def need(fine, why, p=home):
        if not fine:
            raise Differs(f"the numbers of `{struct}` are not known: {why} ({p.split('/')[-1]})")

    def closed(ts, i):
        """The tokens in the `<` and `>` at `i`, and the place after them. A `>>` can also close the type around it."""
        inside, depth, k = [], 1, i + 1
        while depth > 0 and k < len(ts):
            j = end(ts, k) if ts[k] in CLOSE else k + 1
            for t in [("p", ">")] * 2 if ts[k] == ("p", ">>") else ts[k:j]:
                depth += 0 if j > k + 1 else ANGLES.get(t, 0)
                inside += [t] if depth > 0 else []
            k = j
        return inside, k

    def parts(ts, i):
        """The generic parameters or arguments in the `<` and `>` at `i`, without lifetimes."""
        return [x for x in type_split(closed(ts, i)[0], P[","]) if x and not str(x[0][1]).startswith("'")]

    declared = []  # The file, the span, the end of the head, the name, the `const` parameters, and whether it is `pub`.
    for p, ts in files.items():
        for i, t in enumerate(ts):
            named = t in map(word, ("fn", "struct", "enum", "union", "type", "trait"))
            k = i + 1 + named
            if not named and t != word("impl") or ts_at(ts, k) != ("p", "<") or named and ts[i + 1][0] != "id":
                continue
            of = [(n, x[1], x) for n, x in enumerate(parts(ts, k)) if x[0] == word("const")]
            stop = find(ts, (P[";"], P["{"]), closed(ts, k)[1])
            last = end(ts, stop) if ts[stop] == P["{"] else stop + 1
            head = last if t in map(word, ("struct", "enum", "union", "type", "trait")) else stop
            before = i - 1
            while ts_at(ts, before) in map(word, ("const", "unsafe", "async")):
                before -= 1
            if of:
                declared.append((p, i, last, closed(ts, k)[1], head, ts[i + 1] if named else None, of, named and ts_at(ts, before) == word("pub")))
    roots = [x for x in declared if x[5] == word(struct) and x[0] == home]
    need(len(roots) == 1 and len(roots[0][6]) == 1 and own[roots[0][1]] == word("struct"), "it has no `struct` with one `const` parameter")
    _, i, last, after, _, name, of, public = roots[0]
    need(not public and word("pub") not in own[after:last] and own[after] == P["{"], "it is `pub`, or it has a field that is `pub`, or it has no fields")
    given = {name: of[0]}  # Each item that gives its parameter to `struct`, with that parameter.
    seen, changed = {(*roots[0][:2], of[0][1])}, True

    def uses(p, i, stop):
        """The place of each name of `given` in the span, and the argument that it gives, or None."""
        ts = files[p]
        for k in range(i, stop):
            if ts[k] in given and ts_at(ts, k - 1) not in map(word, ("fn", "struct", "enum", "union", "type", "trait")):
                j = k + 1 + (ts_at(ts, k + 1) == P["::"])
                takes = ts_at(ts, j) == ("p", "<") and (ts[j - 1] == P["::"] or ts[k][1][0].isupper())  # `f < x` compares.
                n, args = given[ts[k]][0], parts(ts, j) if takes else []
                yield k, args[n] if n < len(args) else None

    while changed:  # Each item with a `const` parameter that is an argument of an item of `given`.
        changed = False
        for p, i, last, _, _, name, of, _ in declared:
            for n, x, whole in of:
                if (p, i, x) in seen or not any(a == [x] for _, a in uses(p, i, last)):
                    continue
                need(name is None or name not in given or given[name][:2] == (n, x), f"two items have the name `{show([name or x])}`", p)
                need(name is None or name[1][0].isupper() == (files[p][i] != word("fn")), f"`{show([name or x])}` is not a usual name", p)
                seen.add((p, i, x))
                if name:
                    given.setdefault(name, (n, x, whole))
                changed = True
    for p, i, last, after, head, name, of, public in declared:
        ts = files[p]
        for n, x, whole in of:
            if (p, i, x) not in seen or (p, i) == roots[0][:2]:
                need(name not in given or any((p, i, y) in seen for _, y, _ in of), f"two items have the name `{show([name or x])}`", p)
                continue
            places = sum(ts[k] == x for k in range(after, head))
            need(places == sum(a == [x] for _, a in uses(p, after, head)), f"the head of `{show(ts[i : i + 2])}` has another use of `{x[1]}`", p)
            need(not public, f"`{show(ts[i : i + 2])}` is `pub`", p)
            need(name is None or given[name] == (n, x, whole), f"two items have the name `{show([name or x])}`", p)
            k = head + 1  # What an `impl` has is not a part of its head: `Ser::from([x; 7])` could give a number.
            while name is None and k < last - 1:
                if ts[k] == word("fn"):
                    stop = find(ts, (P[";"], P["{"]), k)
                    need(sum(t == x for t in ts[k:stop]) == sum(a == [x] for _, a in uses(p, k, stop)), f"the head of `{show(ts[k : k + 2])}` has another use of `{x[1]}`", p)
                    k = stop
                elif ts[k] in map(word, ("const", "type")) and ts[k + 1] != word("fn"):
                    stop = find(ts, (P[";"],), k)
                    if x in ts[k : ts.index(P["="], k, stop) if ts[k] == word("const") else stop]:  # The type: only it can give a number to `x`.
                        other = [q for q, y in files.items() for m, t in enumerate(y) if t == ts[k + 1] and (q, m) != (p, k + 1) and y[m - 2 : m] != toks("Self::")]
                        need(not other, f"`{ts[k + 1][1]}` has a use that is not `Self::{ts[k + 1][1]}`", p)
                    k = stop
                k = end(ts, k) if ts[k] in CLOSE else k + 1

    def value(p, x, k):
        """The number of the argument `x` at the place `k`. None: a parameter of an item in `declared`, or `_`."""
        if x[0][0] == "i":
            return x[0][1]
        need(len(x) == 1 and x[0][0] == "id", f"the argument `{show(x)}` has a form that no rule covers", p)
        if x == [word("_")] or any(q == p and i <= k < last and any(x == [y] for _, y, _ in of) for q, i, last, _, _, _, of, _ in declared):
            return None
        ts = files[p]
        if p != home:
            if p not in imported:
                imported[p] = [ts[i : find(ts, (P[";"],), i)] for i in range(len(ts)) if starts(ts, i, first)]
            taken = imported[p]
            need(any(x[0] in u and word("as") not in u for u in taken), f"`{x[0][1]}` is not a constant of the file of `{struct}`", p)
            need(not any(starts(ts, i, f"const {x[0][1]}:") for i in range(len(ts))), f"two constants have the name `{x[0][1]}`", p)
        return whole_number(x, constants, functions)

    first, imported = f"use crate::{module(home).split('::')[-1]}::", {}
    constants, functions = {}, {}
    for i in range(len(own)):
        if own[i] == word("const") and starts(own, i + 2, ": usize =") and ts_at(own, i - 1) not in (("p", "<"), P[","]):
            need(own[i + 1] not in constants, f"two constants have the name `{own[i + 1][1]}`")
            constants[own[i + 1]] = own[i + 5 : find(own, (P[";"],), i)]
        if starts(own, i, "const fn") and starts(own, i + 5, ": usize) -> usize {"):
            functions[own[i + 2]] = (own[i + 4], own[i + 11 : end(own, i + 10) - 1])
    macros = {ts[i + 2] for ts in files.values() for i in range(len(ts)) if starts(ts, i, "macro_rules!")}
    for p, ts in files.items():
        for i, t in enumerate(ts):
            if t in macros and ts_at(ts, i + 1) == ("p", "!") or starts(ts, i, "macro_rules!"):
                k = i + 2 + (t not in macros)
                need(not any(x in given for x in ts[k : end(ts, k)]), "a macro has it", p)
        for k, x in uses(p, 0, len(ts)):
            need(ts_at(ts, k + 1) != word("as"), f"`{ts[k][1]}` gets another name", p)
            need(p != home or any(q == p and i <= k < head for q, i, _, _, head, _, _, _ in declared), "its file has a use that is not in the head of an item", p)
            n = x if x is not None else (toks(show(d)) if (d := given[ts[k]][2][5:]) else None)
            if n is not None and (v := value(p if x is not None else home, n, k if x is not None else -1)) is not None:
                found.setdefault(v, p)
    return found


def capacities(unit):  # rule 136
    """The unit without the traits of `capacities`. Each number that Rust gives to the parameter must have an `impl`."""
    for (file, trait), (rust_file, struct) in unit.capacities.items():
        text, numbers = without_capacity(unit, file, trait, struct)
        for n, p in numbers_of(crate_of(unit, rust_file), unit.rust[rust_file], struct).items():
            if n not in numbers:
                raise Differs(f"`{p}` uses `{struct}<{n}>`, and Rattle has no `impl {trait}<{n}> for ()`")
        unit = unit.changed(file, text)
    return dataclasses.replace(unit, capacities={})


def without_calls(unit):  # rule 137
    """The unit, where each `const fn N() -> T { E }` in an `impl` of Rattle is `const N: T = E;` if `consts` has `S::N`."""
    for file, name in [x for x in unit.consts if "::" in x[1]] if unit.generic else ():
        text = unit.text[file]
        made = [x for x in items(text, True, True) if (x.kind, x.name) == ("fn", name)]
        if not made:
            continue
        (ts, at), (owner, last) = lex(text, True), name.split("::")
        ts, item, (i, j) = list(ts), made[0], made[0].span
        g = Generic(item, True)
        fine = len(made) == 1 and item.total and not item.odd and starts(ts, i, f"const fn {last}() ->") and not g.where and g.body
        fine = fine and len(split(g.body, P[";"])) == 1 and not {word("return"), word("let")} & {*g.body}
        k = next(k for k in range(i + 6, j) if ts[k] == P["{"] or ts[k] in CONTRACT)
        b = j - 1 - len(g.body) - 1
        if not fine or ts[b] != P["{"] or end(ts, b) != j:
            raise Differs(f"`const fn {name}` cannot be a constant: it must be `#[total]`, without a parameter, and with one expression")
        first = i - (ts[i - 1] == word("pub"))
        if ts[first - 4 : first] != toks("#[total]"):
            raise Differs(f"`const fn {name}` has a form that no rule covers")
        new = f"const {last}: {text[at[i + 6][0] : at[k - 1][1]]} = {text[at[b + 1][0] : at[j - 2][1]]};"
        cut = [(at[first - 4][0], at[j - 1][1], new)]
        for n, t in enumerate(ts):
            if t != word(last) or i <= n < j:
                continue
            if ts[n - 1] != P["::"] or ts[n - 2] not in (word("Self"), word(owner)) or ts[n + 1 : n + 3] != toks("()"):
                raise Differs(f"`const fn {name}` has a use that is not `Self::{last}()`")
            cut.append((at[n + 1][0], at[n + 2][1], ""))
        made, start = "", 0
        for a, z, x in sorted(cut):
            made, start = made + text[start:a] + x, z
        unit = unit.changed(file, made + text[start:])
    return unit


def trait_constants(unit):  # rule 138
    """The unit, where each function of `trait_consts` in a trait of Rattle and in its `impl`s is a constant."""
    for (file, name), const in unit.trait_consts.items():
        (trait, f), text = name.split("::"), unit.text[file]

        def need(fine, why):
            if not fine:
                raise Differs(f"`{name}` of `trait_consts` {why}")

        every, (ts, at) = items(text, True, True), lex(text, True)
        ts, cut = list(ts), []
        made = [x for x in every if x.kind != "ghost" and x.name.split("::")[-1] == f]
        need([x.name for x in made if x.kind == "signature"] == [name], "is not a function without a body in its trait")
        need(all(x.kind == "signature" or x.kind == "fn" and re.fullmatch(rf"<[\w<>', ]+ as {trait}>::{f}", x.name) for x in made), "is not the only item with its name")
        need(f not in found_in(unit, file) and word(const) not in ts, f"or `{const}` has another meaning in this file")
        for x in made:
            i, j = x.span
            need((x.total or x.kind == "signature") and not x.odd and starts(ts, i, f"fn {f}() ->") and not Generic(x, True).where, "must be `#[total]`, without a parameter")
            k = i + 5
            while ts[k] not in (P["{"], P[";"], *CONTRACT):
                k = end(ts, k) if ts[k] in CLOSE else k + 1
            new = f"const {const}: {text[at[i + 5][0] : at[k - 1][1]]}"
            if x.kind == "fn":
                body = Generic(x, True).body
                b = j - 2 - len(body)
                need(ts[b] == P["{"] and end(ts, b) == j and len(split(body, P[";"])) == 1 and not {word("return"), word("let")} & {*body}, "must have one expression")
                new += f" = {text[at[b + 1][0] : at[j - 2][1]]}"
            while ts[i - 1] == P["]"]:  # The attributes: `Item.odd` has each one that has an effect.
                i = next(m for m in range(i - 2, 0, -1) if ts[m] == P["["] and end(ts, m) == i) - 1
            cut.append((at[i][0], at[j - 1][1], new + ";"))
        for x in every:
            calls_ = [n for n in range(*x.span) if ts[n] == word(f) and ts[n - 1] == P["::"] and starts(ts, n + 1, "()")] if x.kind == "fn" and x not in made else []
            for n in calls_:
                g, p = Generic(x, True), ts[n - 2]
                of = [y for y in (*g.types, *type_names(g.block), *g.where) if y[0] == p]
                need(ts[n - 3] not in (P["::"], P["."]) and of == [[p, P[":"], word(trait)]], f"has a call in `{x.name}` that is not `B::{f}()` with a type parameter `B: {trait}`")
                cut.append((at[n][0], at[n + 2][1], const))
        made, start = "", 0
        for a, z, x in sorted(cut):
            made, start = made + text[start:a] + x, z
        unit = unit.changed(file, made + text[start:])
        for x in items(unit.text[file], True, True):
            if x.kind == "fn" and word(f) in x.ts and any(starts(b := Generic(x, True).body, n, y) for n in range(len(Generic(x, True).body)) for y in (f"::{f}", f".{f}(")):
                raise Differs(f"`{x.name}` has another use of `{name}`")
    return unit


def compare(unit, only="", known=()):
    """Raises [`Differs`] with all differences; else gives the constants that the functions use.

    With `only`, it checks only the item with this name, and `known` are the constants that the unit uses. See [`refused`].
    """
    errors, used = [], {*known}
    unit = trait_constants(without_calls(capacities(lifted(unit))))

    def check(what, f):
        if only and what.rpartition(" (")[0] != only:
            return
        try:
            f()
        except (IndexError, TypeError, ValueError) as e:  # A text that no compiler takes.
            errors.append(f"{what}: a form that is not understood: {e}")
        except Differs as e:
            errors.append(f"{what}: {e}")

    def fixed(file, name, text):
        item = one(unit, file, "fn", name)
        ts = item.ts
        if file in unit.rattle and unit.generic:
            ts = Generic(item, True).plain()
        elif file in unit.rattle:
            f = Function(item, True)
            j = end(ts, 2)
            ts = ts[:j] + f.result + [P["{"], *f.body, P["}"]]
        equal("the text must be the one in `units.py`", ts, toks(text))
        if file in unit.rust:
            fixed_meaning(unit, file, name)

    def function(file, name):
        phase, params, types, result, body = rattle_function(unit, file, name, used)
        r_types, r_result, r_body = rust_function(unit, unit.functions[file, name], name, params, phase, used)
        equal("the types of the parameters are not the same", sum(r_types, []), sum(types, []))
        equal("the types of the results are not the same", r_result, result)
        equal("the bodies are not the same", r_body, body)
        same_meaning(unit, file, name, used)

    def struct_(file, name):
        rust, rattle = (
            values(unit, f, sum(([*x, P[","]] for x in fields(unit, f, name)), []), used) for f in (unit.structs[file, name], file)
        )
        equal("the fields are not the same", rust, rattle)

    def lists(name):
        rust, rattle = unit.table_files
        a, b = table(unit, rust, name, False), table(unit, rattle, name, True)
        if len(a) != len(b):
            raise Differs(f"{len(a)} entries in Rust and {len(b)} in Rattle")
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                raise Differs(f"entry {i}: Rust {', '.join(map(hex, x))}; Rattle {', '.join(map(hex, y))}")

    def whole(file):  # Nothing in a Rattle text may be without a check.
        known = {"fn": {n for f, n in (*unit.functions, *unit.fixed) if f == file}}
        known["const"] = {n for f, n in used if f == file}
        if file in unit.table_files:
            known["const"] |= set(unit.tables)
        known["struct"] = {n for f, n in unit.structs if f == file}
        head = []
        for x in items(unit.text[file], True):
            if x.kind in known:
                if x.name not in known[x.kind]:
                    raise Differs(f"`{x.kind} {x.name}` is not compared with anything")
            else:
                if x.odd:
                    raise Differs(f"`{x.kind} {x.name}` has an attribute that no rule covers: {'; '.join(x.odd)}")
                head += x.ts
        equal("the head of the file must be the one in `units.py`", head, toks(unit.heads[file]))

    for file in unit.imports:
        check(f"the imports of {file}", lambda: imports(unit, file))
    for (file, name), text in unit.fixed.items():
        check(f"{name} ({file})", lambda: fixed(file, name, text))
    for file, name in unit.functions:
        if unit.generic:
            check(f"{name} ({unit.functions[file, name]})", lambda: generic_function(unit, file, name, used))
        else:
            check(f"{name} ({unit.functions[file, name]})", lambda: function(file, name))
    if unit.generic:
        for kind, types in (("struct", unit.structs), ("enum", unit.enums)):
            for (file, name), f in types.items():
                check(f"{name} ({f})", lambda: generic_type(unit, file, name, used, kind, f))
        for (file, name), f in unit.consts.items():
            check(f"{name} ({f})", lambda: struct_constant(unit, file, name, used))
        for (file, name), f in unit.types.items():
            check(f"{name} ({f})", lambda: type_alias(unit, file, name, used))
        for (file, name), (f, covered, left) in unit.traits.items():
            check(f"{name} ({f})", lambda: block(unit, file, name, used, "trait", f, left))
            check(f"{name} ({f})", lambda: covers(unit, file, name, covered))
        for (file, name), (f, left) in unit.impls.items():
            check(f"{name} ({f})", lambda: block(unit, file, name, used, "impl for", f, left))
        for (file, name), (f, _) in unit.defaults.items():
            check(f"{name} ({f})", lambda: default_type(unit, file, name, used))
        for (file, name), text in unit.rattle_only.items():
            check(f"{name} ({file})", lambda: only_rattle(unit, file, name, text, used))
        for (file, name), f in unit.defaulted.items():
            check(f"{name} ({f})", lambda: derived_default(unit, file, name, used))
        for file, name in unit.twins:
            check(f"{name} ({file})", lambda: twin(unit, file, name))
        for (file, name), (f, _) in unit.different.items():
            check(f"{name} ({f})", lambda: another_text(unit, file, name, used))
        for file, name in unit.signatures:
            if (file, name) not in unit.different:
                errors.append(f"{name} ({file}): it is in `signatures`, and not in `different`")
        for file, name in unit.no_overflow:
            check(f"{name} ({file})", lambda: law_of(unit, file, name))
        for (file, name), (f, _) in unit.unlike.items():
            check(f"{name} ({f})", lambda: another_item(unit, file, name, used))
        for file in unit.rust:
            check(f"the traits of {file}", lambda: left_out(unit, file))
            check(f"each `static` of {file}", lambda: all_compared(unit, file))
        for file in unit.rattle if not errors else ():
            check(unit.rattle[file], lambda: whole_generic(unit, file, used))
        if errors:
            raise Differs("\n".join(errors))
        return used
    for file, name in unit.structs:
        check(f"{name} ({unit.structs[file, name]})", lambda: struct_(file, name))
    for name in unit.tables:
        check(name, lambda: lists(name))
    if not errors and not unit.part:
        for file in unit.rattle:
            check(unit.rattle[file], lambda: whole(file))
    if errors:
        raise Differs("\n".join(errors))
    return used


# The self-test

SWAP = {"+": "-", "-": "+", "*": "/", "/": "*", "<": "<=", "<=": "<", ">": ">=", ">=": ">", "&&": "||", "&": "|", ">>": "<<", "<<": ">>", "..=": ".."}


def last_index(ts, t):
    return len(ts) - 1 - ts[::-1].index(t)


def no_effect(kind, ts, lo, hi):
    """For a generic unit: the tokens that change no value. No other form of such a token gives another text that compiles.

    They are the last comma of a list, the `pub` or `pub(..)` of a field, the `'static` of the type of a constant, and the name of the level of a trait.
    """
    if kind in ("struct", "enum"):
        out = {i for i in range(lo, hi) if ts[i] == word("pub") or ts[i] == P[","] and (ts[i + 1] in CLOSE.values() or ts[i + 1] == word("ghost"))}
        return out | {i + 2 for i in range(lo, hi - 3) if starts(list(ts[i : i + 4]), 0, "pub(") and ts[i + 2] in map(word, ("crate", "super")) and ts[i + 3] == P[")"]}
    if kind == "const":
        return {lo + 4} if starts(list(ts[lo + 2 : lo + 5]), 0, ": &'static") else set()
    if kind in ("trait", "impl for"):  # The span ends before the body: the last comma after `where`.
        out = {hi - 1} if ts[hi - 1] == P[","] and ts[hi] == P["{"] else set()
        return out | {i + 2 for i in range(lo, hi - 3) if kind == "trait" and starts(list(ts[i : i + 2]), 0, "<level") and ts[i + 3] in (P[","], ("p", ">"))}  # rule 92
    if kind not in ("fn", "signature"):
        return set()
    out, i = set(), lo
    after = (P[")"], P["{"], P[";"], ("p", ">"), *CONTRACT)
    while i < hi and ts[i] != P["{"]:
        if ts[i] == P["("]:
            j = end(ts, i)
            out |= {j - 2} if ts[j - 2] == P[","] else set()
            i = j
        else:
            out |= {i} if ts[i] == P[","] and ts[i + 1] in after else set()
            i = end(ts, i) if ts[i] == P["["] else i + 1
    if ts[lo] == word("const") and ts[lo + 1] == word("fn"):  # rule 70
        out.add(lo)
    head = [ts[n] for n in range(lo, i)]
    if P["->"] in head and starts(head, k := last_index(head, P["->"]) + 1, "core::iter::"):  # rule 102: the body gives the length.
        out |= {lo + n for n in range(k, len(head)) if head[n][0] == "i"}
    lent = {head[n] for n in range(len(head)) if starts(head, n + 1, ": Fn(")}
    out |= {lo + n for n in range(len(head)) if head[n] == P["&"] and ts_at(head, n - 1) == P[":"] and ts_at(head, n + 1) in lent}  # rule 103
    if kind == "fn" and any(starts(list(ts[i : i + 4]), 0, ": [fn(") for i in range(lo, hi)):  # rule 197
        out |= {i for i in range(lo, hi) if starts(list(ts[i : i + 4]), 0, ",]; for")}
    out |= {i for i in range(lo, hi - 1) if ts[i] == P[","] and ts[i + 1] == P["}"]}
    return out | {lo + i for i in last_commas(list(ts[lo:hi]))}


def lent_term(ts, i):
    """Is `ts[i]` the `*` of `*a += *b;` or of `|a, b| a + *b)`? Without it, each text that compiles adds the same `f64`: `b` is then `&f64`."""
    near = list(ts[max(i - 8, 0) : i + 3])
    k = min(i, 8)
    if ts[i] != ("p", "*") or ts[i + 1][0] != "id":
        return False
    if near[k - 4 : k - 3] == [("p", "*")] and near[k - 2 : k] == toks("+=") and near[k + 2] == P[";"]:
        return True
    a, b = near[k - 2], near[k + 1]
    return k >= 7 and near[k - 7 : k + 3] == [BAR, a, P[","], b, BAR, a, ("p", "+"), ("p", "*"), b, P[")"]]


def lent_arrays(unit, file, name, ts, lo, hi):  # rule 87
    """The place of `n` in each parameter `p: [T; n]` of Rattle that is `p: impl IntoIterator<Item = T>` in Rust: the calls decide `n`."""
    rust = unit.functions.get((file, name))
    head = signature(list(ts[lo:hi])) if rust else []
    out = set()
    for i in range(len(head) - 4):
        if head[i][0] == "id" and head[i + 1 : i + 3] == [P[":"], P["["]]:
            j = end(head, i + 2)
            other = one(unit, rust, "fn", name).ts
            given = [n for n in range(len(other) - 2) if other[n : n + 2] == [head[i], P[":"]]]
            lent = given and (starts(other, given[0] + 2, "impl IntoIterator<Item =") or any(starts(other, n, ": IntoIterator<Item =") and other[n - 1] == other[given[0] + 2] for n in range(1, len(other))))
            if lent and head[j - 3] == P[";"] and head[j - 2][0] == "i":
                out.add(lo + j - 2)
    return out


def signature(ts):
    """The tokens before the first contract or the body."""
    return ts[: next((i for i, t in enumerate(ts) if t == P["{"] or t in CONTRACT), len(ts))]


def same_bits(unit, made, file, name, seen=()):
    """Has the constant `name` the same value in the two texts, or else each constant that uses it? No other text can use it then."""
    try:
        if GenericValue(unit, file).constant(name) == GenericValue(made, file).constant(name):
            return True
    except Differs:
        return False
    if name in seen or any(word(name) in lex(text, unit.generic and f not in unit.plain)[0] for f, text in unit.text.items() if f != file):
        return False
    ts = lex(unit.text[file], True)[0]
    consts = [x for x in items(unit.text[file], file in unit.rattle, True) if x.kind == "const"]
    users = set()
    for i in (i for i, t in enumerate(ts) if t == word(name)):
        found = [x.name for x in consts if x.span[0] <= i < x.span[1]]
        if not found:
            return False
        users |= set(found) - {name}
    return bool(users) and all(same_bits(unit, made, file, x, (*seen, name)) for x in sorted(users))


def changes(unit, used):
    """Each compared token in turn: taken out, and put in another form."""
    places = [(f, "fn", n) for (_, n), f in unit.functions.items()]
    places += [(f, "fn", n) for f, n in (*unit.functions, *unit.fixed, *unit.twins)]
    if unit.functions.get(("lib", "two_prod")) == "eft" and not unit.without_fma:
        places.append(("eft", "fn", "two_prod_fma"))
    places += [(f, "const", n) for f, n in sorted(used)]
    places += [(x, "const", n) for (file, n), f in unit.consts.items() for x in (f, file)]
    places += [(x, "type", n) for (file, n), f in unit.types.items() for x in (f, file)]
    places += [(f, "const", n) for f in unit.table_files for n in unit.tables]
    places += [(f, "struct", n) for (_, n), f in unit.structs.items()]
    places += [(f, "struct", n) for f, n in unit.structs]
    for (file, n), f in unit.enums.items():
        places += [(f, "enum", n), (file, "enum", n)]
    for (file, n), (f, _, _) in unit.traits.items():
        places += [(x, kind, name) for x in (f, file) for kind, name in (("trait", n), *((m.kind, m.name) for m in members(unit, file, n)))]
    for (file, n), (f, _) in unit.impls.items():
        places += [(x, "impl for", n) for x in (f, file)]
        places += [(x, m.kind, m.name) for x in (f, file) for m in members(unit, file, n) if m.kind in ("type", "const")]
    for (file, n), (f, covered) in unit.defaults.items():
        places += [(x, kind, name) for x in (f, file) for kind, name in (("struct", n), *(("fn", f"{n}::{m}") for m in covered))]
    for (file, n), text in unit.rattle_only.items():
        places.append((file, only_kind(n, text), n))
        places += [(file, m.kind, m.name) for m in members(unit, file, n)]
    for file, n in unit.defaulted:
        name = f"<{n} as Default>"
        places += [(file, "impl for", name), *((file, m.kind, m.name) for m in members(unit, file, name))]
    places += [(file, "fn", f"{n}::{m}") for (file, n), names in added(unit).items() for m in names]
    for file, kind, name in places:
        text = unit.text[file]
        ts, at = lex(text, unit.generic and file not in unit.plain)
        if file in unit.plain:
            item = plain_item(unit, file, kind, name)
        else:
            every = items(text, file in unit.rattle or file in unit.others, unit.generic)
            more = [] if file in unit.rattle or file in unit.others else provided(unit, file, kind, name)
            forms = [(kind, name)]
            if kind == "const" and file in unit.rattle:  # The function `f` for a constant `f` of Rust.
                forms.append(("fn", name))
            of, _, last = name.rpartition("::")
            if file not in unit.rattle:  # rule 138
                forms += [("const", f"{of}::{const}") for (_, n), const in unit.trait_consts.items() if of and n.split("::") == [re.sub(r"^<.* as (\w+).*>$", r"\1", of), last]]
            found = [x for form in forms for x in (*every, *more) if (x.kind, x.name) == form]
            if not found:
                raise Differs(f"the self-test does not find `{kind} {name}` in `{file}`")
            item = found[0]
        lo, hi = item.span
        skip = set()
        i = lo
        other = "#[cfg(any" if unit.without_fma else "#[cfg(not"
        while i < hi:  # Contracts, and the branch that the unit does not take, are not compared.
            if file in unit.rattle and ts[i] in CONTRACT and (
                start := next((k for k in (i + 1, i + 2) if of_contract(ts, k, unit.generic)), 0)
            ):
                j = end(list(ts), start)
                skip |= set(range(i, j))
                i = j
            elif file in unit.rattle and ts[i] == word("ghost") and ts[i + 3] == P["{"]:
                j = end(list(ts), i + 3)
                skip |= set(range(i + 1, j))
                i = j
            elif name in ("two_prod_err", "two_prod") and starts(list(ts[i:i + 5]), 0, other):
                j = end(list(ts), end(list(ts), i + 1))
                skip |= set(range(end(list(ts), i + 1) + 1, j - 1))
                i = j
            else:
                i += 1
        if unit.generic:
            skip |= no_effect(kind, ts, lo, hi)
            if kind == "struct" and file in unit.rust:  # The text of a field that Rattle does not have.
                gone = [x for (r, n), f in unit.structs.items() if (f, n) == (file, name) for x in absent_fields(unit, r, n, f)]
                start = next((n for n in range(lo, hi) if ts[n] == P["{"]), hi) + 1
                for part in type_split(list(ts[start : hi - 1]), P[","]) if gone else ():
                    skip |= set(range(start, start + len(part) + 1)) if part and part[0][1] in gone else set()
                    start += len(part) + 1
            if kind == "fn" and file in unit.rattle:  # rule 118
                body = next((n for n in range(lo, hi) if ts[n] == P["{"] and end(ts, n) == hi), hi) + 1
                skip |= {body + n for n in of_match(tuple(ts[body : hi - 1]))}
            if kind == "fn" and file in unit.rust:  # rule 108: the condition of each `assert!` at the start of the body, and a `;` after it.
                n = next((n for n in range(lo, hi) if ts[n] == P["{"] and end(ts, n) == hi), hi) + 1
                while starts(list(ts[n : n + 5]), 0, "const { assert!("):
                    j = end(ts, n + 4)
                    skip |= {*range(n + 5, j - 1), *((j,) if ts[j] == P[";"] else ())}
                    n = end(ts, n + 1) + 1
        counts = lent_arrays(unit, file, name, ts, lo, hi) if unit.generic and kind == "fn" and file in unit.rattle else set()
        for i in range(lo, hi):
            last = {"const": (P["]"], P[")"], P["}"]), "struct": (P["}"],)}.get(kind, ())
            last_comma = ts[i] == P[","] and ts[i + 1] in last  # It has no effect.
            if i in skip or last_comma:
                continue
            a, b = at[i]
            kind_, value = ts[i][:2]
            new = [] if unit.generic and kind == "fn" and lent_term(ts, i) else [""]
            if kind_ == "id":
                new.append("other" if value not in ("other", "_other") else "another")  # `_x` can be `x` in a signature.
            elif kind_ == "i" and i not in counts:
                new.append(str(value + 1))
            elif kind_ == "k":
                new += [f"{value + 1}{ts[i][2]}", f"{value}{'i32' if ts[i][2] != 'i32' else 'u64'}"]
            elif kind_ == "f":
                new.append(repr(real(value + 1)))
            elif value in SWAP:
                new.append(SWAP[value])
            for n in new:
                line = text.count("\n", 0, a) + 1
                more = repr(2 * real(value) or 1.0) if unit.generic and kind == "const" and kind_ == "f" and n else ""
                yield file, f"{file}:{line}: `{text[a:b]}` -> `{n}`", text[:a] + " " + n + " " + text[b:], name, more and text[:a] + " " + more + " " + text[b:]


def differs(unit, only, used):
    try:
        compare(unit, only, used)
    except Differs:
        return True
    return False


BOTH = 200  # The self-test makes the full comparison for one change of this number, also when the short check refuses it.


def refused(unit, used, change):
    """Gives the change if [`compare`] accepts it.

    The check of the changed item goes first. Its difference is one of the differences of the unit, thus a change that it refuses needs no other check.
    A float of a constant can change and all values stay the same, because an operation rounds: then the double of the float must be refused.
    """
    n, (file, what, text, name, more) = change
    made = unit.changed(file, text)
    short = differs(made, name, used)
    if short and n % BOTH:
        return None
    if differs(made, "", ()):
        return None
    if short:
        return f"{what}: only the short check refuses it"
    if more and same_bits(unit, made, file, name):
        return f"{what}, and its double" if not differs(unit.changed(file, more), "", ()) else None
    return what


# One small text for each language, with each form of the rules 22 to 34.
EXAMPLE = Unit(
    name="example",
    generic=True,
    rust={"example": "crates/scx-num/src/example.rs"},
    rattle={"lib": "proofs/example/src/lib.rt"},
    functions={
        ("lib", n): "example"
        for n in ("Pair::new", "<Pair as Add>::add", "<Pair as Scale>::lift", "limits", "whole", "bits_of", "near", "ordinary", "finite", "run")
    },
    imports={"example": {"Add": "core::ops"}},
    known={"example": {"Div": "core::ops"}},
    fixed={
        ("example", "pow2"): "const fn pow2(n: i64) -> f64 { f64::from_bits(((1023 + n) as u64) << 52) }",
        ("lib", "pow2"): "const fn pow2(n: i64) -> Real { MaybeNan::new(f64::from_bits(((1023 + n) as u64) << 52)) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::marker::Unconditional; use core::num::MaybeNan;'
        " use core::num::casts::FloatCast; use core::ops::Add; ghost { from reals.Dedekind use ℝ };"
        " type Real = MaybeNan<f64>; impl Pair {}",
    },
    structs={("lib", "Pair"): "example"},
    enums={("lib", "Step"): "example"},
    traits={("lib", "Scale"): ("example", ("lift",), ("Div<Output = Self>", "half"))},
    impls={("lib", "<Pair as Add>"): ("example", ()), ("lib", "<Pair as Scale>"): ("example", ("half",))},
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    left_out={"example": ("<Pair as Div>",)},
    partial=(("lib", "run"),),
    text={
        "example": """
use core::ops::{Add, Div};
const LEAST: f64 = pow2(-3) * 1.5;
const NOTHING: Pair = Pair::new(0.0, -0.0);
const fn pow2(n: i64) -> f64 { f64::from_bits(((1023 + n) as u64) << 52) }
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Pair { pub lo: f64, pub hi: f64 }
impl Pair {
    pub const fn new(lo: f64, hi: f64) -> Self { Self { lo, hi } }
    pub fn is_finite(self) -> bool { self.lo <= self.hi }
    pub fn size(self) -> f64 { self.hi }
}
impl Add for Pair {
    type Output = Self;
    fn add(self, b: Self) -> Self { Self::new(self.lo + b.lo, self.hi + b.hi) }
}
impl Div for Pair { type Output = Self; fn div(self, _b: Self) -> Self { self } }
pub trait Scale: Copy + Add<Output = Self> + Div<Output = Self> {
    fn lift(x: f64) -> Self;
    fn half(self) -> Self { self }
}
impl Scale for Pair {
    fn lift(x: f64) -> Self { Pair::new(x, x) }
    fn half(self) -> Self { self / self }
}
enum Step<const N: usize> { Done([Pair; N]), Ended }
fn limits(x: f64) -> f64 {
    if x.is_nan() { f64::NAN } else if x < 0.0 { f64::NEG_INFINITY } else { LEAST * pow2(300) }
}
fn whole(x: f64) -> f64 { x + 0.5 }
fn bits_of(x: f64) -> u64 {
    #[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]
    let n = whole(x) as u64;
    n
}
fn near(a: u64, b: u64) -> bool { !(970..1024).contains(&(a + b)) || a == 0 }
fn ordinary(x: f64) -> bool {
    let test = |x: f64| (pow2(-480).to_bits()..pow2(480).to_bits()).contains(&x.abs().to_bits());
    test(x)
}
fn finite(x: f64) -> bool { x.is_finite() }
pub fn run<T: Scale, F, const N: usize>(start: [T; N], mut f: F) -> (Step<N>, Pair)
where
    F: FnMut([T; N], T) -> Option<[Pair; N]>,
{
    match f(start, T::lift(0.0)) { Some(x) => (Step::Done(x), NOTHING), None => (Step::Ended, NOTHING) }
}
""",
        "lib": """
#![targets("x86_64-linux")]
use core::marker::Unconditional;
use core::num::MaybeNan;
use core::num::casts::FloatCast;
use core::ops::Add;
ghost { from reals.Dedekind use ℝ };
type Real = MaybeNan<f64>;
const ZERO: Real = 0.0;
const HALF: Real = 0.5;
const NAN: Real = MaybeNan::new(f64::NAN);
const INFINITY: Real = MaybeNan::new(f64::INFINITY);
const BELOW: Real = MaybeNan::new(f64::NEG_INFINITY);
const START: Real = 1.5 * pow2(-3);
const TWO_300: Real = pow2(300);
const EMPTY: Pair = Pair::new(ZERO, -0.0);
const LOW: u64 = ((1023 - 480) as u64) << 52;
const HIGH: u64 = ((1023 + 480) as u64) << 52;
const fn pow2(n: i64) -> Real { MaybeNan::new(f64::from_bits(((1023 + n) as u64) << 52)) }
trait FloatTests: Copy {
    ghost Finite: { Self → Type 0 };
    fn is_finite(self) -> bool ensures { result ≡ true ↔ Finite self };
}
impl FloatTests for Real {
    ghost Finite = { specs.IsFinite };
    #[total]
    fn is_finite(self) -> bool { self.abs() < INFINITY }
}
#[derive(Clone, Copy)]
pub struct Pair { pub lo: Real, pub hi: Real }
impl Pair {
    #[total]
    pub const fn new(lo: Real, hi: Real) -> Self ensures { result.lo ≡ lo } { Self { lo, hi } }
}
impl Add for Pair {
    type Output = Self;
    ghost gives = { specs.Adds };
    #[total]
    fn add(self, b: Self) -> Self { Self::new(self.lo + b.lo, self.hi + b.hi) }
}
pub trait Scale: Copy + Add<Output = Self> {
    ghost holds: { Self → ℝ → Type 0 };
    fn lift(x: Real) -> Self ensures { specs.Lifts holds x result };
}
impl Scale for Pair {
    ghost holds = { specs.Holds };
    #[total]
    fn lift(x: Real) -> Self { Pair::new(x, x) }
}
#[derive(Drop)]
enum Step<const N: usize> { Done([Pair; N]), Ended }
#[total]
fn limits(x: Real) -> Real {
    if x.is_nan() { NAN } else if x < ZERO { BELOW } else { START * TWO_300 }
}
#[total]
fn whole(x: Real) -> Real { x + HALF }
#[total]
fn bits_of(x: Real) -> u64 { let n: u64 = FloatCast::cast(whole(x)); n }
#[total]
fn near(a: u64, b: u64) -> bool { !(970 <= a + b && a + b < 1024) || a == 0 }
#[total]
fn ordinary(x: Real) -> bool {
    let test = |x: Real| { let bits = x.abs().to_bits(); LOW <= bits && bits < HIGH };
    test(x)
}
#[total]
fn finite(x: Real) -> bool { x.is_finite() }
pub fn run<level l, T: Scale, F, const N: usize>(start: [T; N], mut f: F) -> (Step<N>, Pair)
where
    F: FnMut([T; N], T) -> Option<[Pair; N]> + Drop + Unconditional,
    l >= 1,
    logic l,
    requires small { specs.Small start }
    ensures { specs.Runs result }
    ensures more { specs.More result }
{
    match f(start, T::lift(ZERO)) { Some(x) => (Step::Done(x), EMPTY), None => (Step::Ended, EMPTY) }
}
""",
    },
)
# Changes of the two texts that have no effect: the file, a part of its text, and the new part.
FINE = (
    (60, "lib", ("T: Scale, F,", "T: Scale + Drop, F,")),
    (25, "lib", ("<level l,", "<level m,"), ("l >= 1,\n    logic l,", "m >= 1, logic m,")),
    (26, "lib", ("+ Drop + Unconditional", "+ Unconditional")),
    (27, "lib", ("requires small { specs.Small start }", "")),
    (30, "example", ("clippy::cast_possible_truncation, ", "")),
    (30, "example", ("#[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]", "")),
    (34, "example", ("Copy, Debug, PartialEq", "Copy, Default")),
    (34, "example", ("pub lo: f64, pub hi: f64 }", "lo: f64, pub(crate) hi: f64, }")),
)
# Changes that each rule must refuse, and a part of the reason.
WRONG = (
    (22, "example", "f64::NAN }", "f64::INFINITY }", "the bodies"),
    (22, "example", "f64::NEG_INFINITY", "f64::INFINITY", "the bodies"),
    (22, "lib", "MaybeNan::new(f64::NAN)", "MaybeNan::new(-f64::NAN)", "there must be one"),
    (22, "lib", "MaybeNan::new(f64::NAN)", "MaybeNan::new(f64::from_bits(0x7ff8000000000000))", "the bodies"),
    (22, "lib", "MaybeNan::new(f64::NEG_INFINITY)", "MaybeNan::new(f64::INFINITY)", "the bodies"),
    (23, "example", "pow2(300)", "pow2(301)", "the bodies"),
    (23, "example", "pow2(300)", "pow2(-300)", "the bodies"),
    (23, "example", "pow2(300)", "pow2(1024)", "not a normal power"),
    (23, "example", "pow2(300)", "pow2(299 + 1)", "the bodies"),
    (23, "example", "LEAST * pow2(300) }", "LEAST * x.pow2(300) }", "the bodies"),
    (23, "example", "fn limits(x: f64) -> f64 {", "fn limits(x: f64) -> f64 { let pow2 = |_: i32| 1.0;", "another meaning"),
    (23, "example", "((1023 + n) as u64) << 52", "((1022 + n) as u64) << 52", "the text must be"),
    (23, "lib", "((1023 + n) as u64) << 52", "((1023 + n) as u64) << 51", "the text must be"),
    (23, "lib", "1.5 * pow2(-3)", "1.5 * pow2(3)", "the bodies"),
    (23, "lib", "((1023 - 480) as u64) << 52", "((1023 - 479) as u64) << 52", "the bodies"),
    (23, "lib", "((1023 - 480) as u64) << 52", "((1023 - 480) as u64) << 51", "not understood"),
    (23, "lib", "((1023 - 480) as u64) << 52", "(1023 - 480 as u64) << 52", "not understood"),
    (24, "example", "Pair::new(0.0, -0.0)", "Pair::new(-0.0, 0.0)", "the bodies"),
    (24, "example", "Pair::new(0.0, -0.0)", "Pair::new(0.0, 0.0)", "the bodies"),
    (24, "lib", "Pair::new(ZERO, -0.0)", "Pair::add(ZERO, -0.0)", "is not a call of"),
    (24, "lib", "Pair::new(ZERO, -0.0)", "Pair::new(ZERO, -0.0) + EMPTY", "is not a call of"),
    (25, "lib", "<level l, T", "<T", "the bounds after"),
    (25, "lib", "l >= 1", "l >= 2", "the level of"),
    (25, "lib", "logic l,", "", "the level of"),
    (25, "lib", "logic l,", "logic l, F: Copy,", "the bounds after"),
    (25, "lib", "match f(start", "let l = 0; match f(start", "the bodies"),
    (26, "lib", "+ Drop + Unconditional", "+ Copy + Unconditional", "the bounds after"),
    (26, "lib", "+ Drop + Unconditional", "+ Drop + Drop + Unconditional", "a place that no rule covers"),
    (60, "lib", "T: Scale, F,", "T: Drop + Scale, F,", "a place that no rule covers"),
    (60, "lib", "T: Scale, F,", "T: Scale + Drop + Drop, F,", "a place that no rule covers"),
    (60, "lib", "T: Scale, F,", "T: Scale + Copy + Drop, F,", "the type parameters"),
    (60, "example", "run<T: Scale, F,", "run<T: Scale + Drop, F,", "the type parameters"),
    (26, "lib", "use core::marker::Unconditional", "use core::marker::Copy as Unconditional", "is not the one of `core`"),
    (26, "example", "-> Option<[Pair; N]>,", "-> Option<[Pair; N]> + Drop,", "the bounds after"),
    (26, "example", "F: FnMut([T; N], T)", "F: FnMut([T; N], Pair)", "the bounds after"),
    (27, "example", "Div<Output = Self> {", "Mul<Output = Self> {", "Rattle does not have"),
    (27, "example", "+ Div<Output = Self> {", "{", "Rattle does not have"),
    (27, "example", "fn half(self) -> Self { self }", "", "Rattle does not have"),
    (27, "example", "fn half(self) -> Self { self }", "fn half(self) -> Self { self } fn more(self) -> Self { self }", "Rattle does not have"),
    (27, "example", "fn lift(x: f64) -> Self;", "fn lift(x: f64) -> Self { Self::lift(x) }", "the body of lift"),
    (27, "example", "fn lift(x: f64) -> Self;", "fn lift(x: f64) -> f64;", "the types of the results"),
    (27, "lib", "Add<Output = Self> {\n    ghost", "Add<Output = Self> + Sized {\n    ghost", "the heads"),
    (27, "lib", "ghost holds: { Self → ℝ → Type 0 };", "ghost holds: { Self → ℝ → Type 0 }; fn more(self) -> Self;", "Rust does not have"),
    (27, "lib", "ghost holds: { Self → ℝ → Type 0 };", "ghost holds: { Self → ℝ → Type 0 }", "does not end with"),
    (28, "example", "self.lo + b.lo", "self.lo + b.hi", "the bodies"),
    (28, "example", "impl Add for Pair {\n    type Output = Self;", "impl Add for Pair {\n    type Output = Pair;", "is not the same"),
    (28, "example", "impl Div for Pair", "impl Neg for Pair", "`left_out`"),
    (28, "example", "impl Div for Pair", "impl Drop for Pair { fn drop(&mut self) {} } impl Div for Pair", "acts at the end of a value"),
    (28, "example", "fn half(self) -> Self { self / self }", "", "Rattle does not have"),
    (28, "example", "impl Scale for Pair {", "#[cfg(unix)] impl Scale for Pair {", "an attribute"),
    (28, "lib", "impl Add for Pair", "impl Add<Pair> for Pair", "there must be one"),
    (95, "lib", "impl Add for Pair {", "impl Add for <Pair> {", "there must be one"),
    (28, "lib", "impl Pair {", "impl Clone for Pair {} impl Pair {", "is not compared with anything"),
    (29, "lib", "self.abs() < INFINITY", "self.abs() <= INFINITY", "the text must be"),
    (29, "lib", "self.abs() < INFINITY", "self < INFINITY", "the text must be"),
    (29, "lib", "impl FloatTests for Real", "impl FloatTests for Pair", "there must be one"),
    (29, "example", "test(x)\n", "test(x.size())\n", "the bodies"),
    (29, "example", "fn size(self) -> f64 { self.hi }", "fn abs(self) -> f64 { self.hi }", "which no unit compares"),
    (30, "example", "clippy::cast_sign_loss)]\n    let", "clippy::other)]\n    let", "a statement has an attribute"),
    (30, "example", "#[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]", "#[cfg(unix)]", "a statement has an attribute"),
    (30, "example", "clippy::cast_sign_loss)]\n    let n = whole(x) as u64;\n    n", "clippy::cast_sign_loss)]\n    n", "a statement has an attribute"),
    (31, "example", "(970..1024)", "(970..=1024)", "the bodies"),
    (31, "example", "(970..1024)", "(971..1024)", "the bodies"),
    (31, "example", "(970..1024)", "(970..1025)", "the bodies"),
    (31, "example", ".contains(&(a + b))", ".contains(&(a - b))", "the bodies"),
    (31, "example", ".contains(&(a + b))", ".contains(&(a + a))", "the bodies"),
    (31, "example", ".contains(&(a + b))", ".contains(&(near(a, b)))", "the bodies"),
    (31, "example", "!(970..1024)", "!Some(970..1024)", "the bodies"),
    (31, "lib", "970 <= a + b", "970 < a + b", "the bodies"),
    (31, "lib", "a + b < 1024", "a + b <= 1024", "the bodies"),
    (31, "lib", "a + b && a + b < 1024", "a + b || a + b < 1024", "the bodies"),
    (32, "example", "pow2(-480).to_bits()..", "pow2(-481).to_bits()..", "the bodies"),
    (32, "example", "pow2(-480).to_bits()..", "pow2(-480).to_bits()..=", "the bodies"),
    (32, "example", "pow2(-480).to_bits()..", "pow2(-480)..", "the bodies"),
    (32, "example", ".contains(&x.abs().to_bits())", ".contains(&x.to_bits())", "the bodies"),
    (32, "lib", "LOW <= bits", "LOW < bits", "the bodies"),
    (32, "lib", "bits < HIGH", "bits <= HIGH", "the bodies"),
    (32, "lib", "let bits = x.abs().to_bits()", "let bits = x.to_bits()", "the bodies"),
    (33, "example", "whole(x) as u64", "whole(x) as u32", "the bodies"),
    (33, "example", "whole(x) as u64", "x as u64", "the bodies"),
    (33, "example", "whole(x) as u64", "-whole(x) as u64", "the bodies"),
    (33, "lib", "let n: u64 = FloatCast::cast(whole(x))", "let n: u32 = FloatCast::cast(whole(x))", "the bodies"),
    (33, "lib", "FloatCast::cast(whole(x))", "FloatCast::cast(-whole(x))", "the bodies"),
    (33, "lib", "use core::num::casts::FloatCast;", "use core::num::casts::IntCast as FloatCast;", "no unit compares the two"),
    (34, "example", "Copy, Debug, PartialEq", "Copy, Debug, Ord", "derives"),
    (34, "lib", "#[derive(Clone, Copy)]", "#[derive(Clone, Copy, Eq)]", "derives"),
    (34, "example", "Done([Pair; N]), Ended }", "Ended, Done([Pair; N]) }", "the types are not"),
    (34, "example", "pub lo: f64, pub hi: f64 }", "pub hi: f64, pub lo: f64 }", "the types are not"),
    (34, "example", "enum Step<const N: usize>", "enum Step<const N: u64>", "the types are not"),
    (34, "example", "Step::Ended", "Step::Done", "the bodies"),
    (34, "example", "const LEAST", "struct N; const LEAST", "the name of an item"),
    (34, "example", "const LEAST", "static X: f64 = 0.0; const LEAST", "an item that no rule covers"),
    (34, "lib", "#[total]\nfn near", "fn near", "not `#[total]`"),
    (34, "lib", "pub fn run", "#[total] pub fn run", "must not be in `partial`"),
    (34, "lib", "#[total]\nfn near", "fn extra() {} #[total]\nfn near", "is not compared with anything"),
    (34, "lib", 'targets("x86_64-linux")', 'targets("other")', "the head of the file"),
)

# The same for the rules 35 to 46.
CLOSED = Unit(
    name="closed",
    generic=True,
    rust={"closed": "crates/scx-num/src/closed.rs"},
    rattle={"lib": "proofs/closed/src/lib.rt"},
    functions={
        ("lib", n): "closed"
        for n in ("List::one", "List::less", "List::none", "List::first", "counted", "pair", "untyped", "nested", "tilt", "spot", "small", "Wide::of")
    },
    imports={"closed": {"Ordering": "core::cmp", "Spot": "crate::place"}},
    known={"closed": {"Side": "crate::place", "iter": "core"}},
    fixed={},
    heads={
        "lib": "use core::cmp::Ordering; use core::iter; use core::num::MaybeNan; use core::num::casts::FloatCast;"
        " type Real = MaybeNan<f64>; impl Spot {} impl List {} impl Wide {}",
    },
    structs={("lib", "List"): "closed", ("lib", "Wide"): "closed"},
    consts={("lib", "Wide::NONE"): "closed"},
    left_out={"closed": ("fn List::far", "struct Far")},
    complete=("closed",),
    closures={
        ("lib", "pair"): ("at = |p: Real| -> Option<(i64, i64)>",),
        ("lib", "untyped"): ("term = |o: Real, p: Real| -> List",),
        ("lib", "nested"): ("near = |p: Real| -> Real", "map_or(|q: Real| -> Real"),
        ("lib", "tilt"): ("then_with(|| -> Ordering",),
    },
    plain={"place": "crates/scx-num/src/place.rs"},
    defaults={("lib", "Spot"): ("place", ("new",))},
    text={
        "place": """
use core::ops::Neg;
macro_rules! other { () => {} }
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Spot<T = f64> { pub x: T, pub y: T }
impl<T> Spot<T> {
    #[inline]
    pub const fn new(x: T, y: T) -> Self { Self { x, y } }
    pub fn other(self) -> T { self.y }
}
impl<T: Neg<Output = T>> Spot<T> { pub fn turned(self) -> Self { Self::new(-self.y, self.x) } }
""",
        "closed": """
use crate::place::{Side, Spot};
use core::cmp::Ordering;
const LOW: i128 = (1 << 62) - 1;
#[derive(Clone, Debug, Default, PartialEq)]
pub struct List(Vec<f64>);
impl List {
    pub fn one(x: f64) -> List { List(vec![x]) }
    pub fn less(a: f64, b: f64) -> List { List::one(a - b) }
    pub fn none(self, x: bool) -> List { if x { List::default() } else { self } }
    pub fn first(self) -> Option<f64> { let mut x = self.0.into_iter(); core::iter::from_fn(|| x.next()).max() }
    pub fn far(&self) -> Far { Far(0.0) }
}
pub struct Far(f64);
impl Far {
    const ZERO: Far = Far { 0: 0.0 };
    fn times(self, b: Far) -> Far { Far(self.0 * b.0) }
}
fn counted(x: f64, scale: f64) -> Option<i64> {
    const TOP: u64 = 59;
    if x.to_bits() >> TOP == 0 { return None; }
    let w = x * scale;
    let n = w as i64;
    (n as f64 == w && n != 0).then_some(n)
}
fn pair(a: f64, b: f64) -> Option<(i64, i64)> {
    let at = |p: f64| Some((counted(p, a)?, counted(p, b)?));
    at(a)
}
fn untyped(a: f64, b: f64) -> List {
    let term = |o, p| List::less(p, o);
    term(a, b)
}
fn nested(a: Option<f64>, b: f64) -> f64 {
    let near = |p: f64| a.map_or(p, |q| q * p);
    near(b)
}
fn tilt(a: f64, b: f64) -> Ordering {
    a.partial_cmp(&b).unwrap_or(Ordering::Equal).then_with(|| { if a == 1. { Ordering::Less } else { Ordering::Equal } })
}
fn spot(a: Spot) -> Spot { Spot::new(a.y, a.x) }
fn small(a: i128) -> bool { debug_assert!(a < LOW); a < LOW }
#[derive(Clone, Copy, Debug, PartialEq)]
struct Wide { hi: f64, lo: f64, e: i32 }
impl Wide {
    const NONE: Wide = Wide { hi: 0.0, lo: -1.0, e: 0, };
    fn of(x: f64) -> Wide { if x == 1.0 { return Wide::NONE; } Wide { hi: x, lo: 1.0, e: 3 } }
}
""",
        "lib": """
use core::cmp::Ordering;
use core::iter;
use core::num::MaybeNan;
use core::num::casts::FloatCast;
type Real = MaybeNan<f64>;
const ONE: Real = 1.0;
const LOW: i128 = (1 << 62) - 1;
#[derive(Clone, Copy)]
pub struct Spot { pub x: Real, pub y: Real }
impl Spot {
    #[total]
    pub const fn new(x: Real, y: Real) -> Spot ensures { result.x ≡ x } { Spot { x, y } }
}
#[derive(Clone, Drop)]
pub struct List(Vec<Real>);
impl List {
    #[total]
    pub fn one(x: Real) -> List { List(vec![x]) }
    #[total]
    pub fn less(a: Real, b: Real) -> List { List::one(a - b) }
    #[total]
    pub fn none(self, x: bool) -> List { if x { List(Vec::new()) } else { self } }
    #[total]
    pub fn first(self) -> Option<Real> { let mut x = self.0.into_iter(); iter::from_fn(|| x.next()).max() }
}
#[total]
fn counted(x: Real, scale: Real) -> Option<i64> {
    const TOP: u64 = 59;
    if x.to_bits() >> TOP == 0 { return None; }
    let w = x * scale;
    let n: i64 = FloatCast::cast(w);
    (<i64 as FloatCast<Real>>::cast(n) == w && n != 0).then_some(n)
}
#[total]
fn pair(a: Real, b: Real) -> Option<(i64, i64)> {
    let at = |p: Real| -> Option<(i64, i64)>
        requires { specs.Small p }
        ensures { specs.Whole p result }
    {
        Some((counted(p, a)?, counted(p, b)?))
    };
    at(a)
}
#[total]
fn untyped(a: Real, b: Real) -> List {
    let term = |o: Real, p: Real| -> List ensures { specs.Less o p result } { List::less(p, o) };
    term(a, b)
}
#[total]
fn nested(a: Option<Real>, b: Real) -> Real {
    let near = |p: Real| -> Real ensures { specs.Near 2 result } { a.map_or(p, |q: Real| -> Real ensures { specs.Near 4 result } { q * p }) };
    near(b)
}
#[total]
fn tilt(a: Real, b: Real) -> Ordering {
    a.partial_cmp(&b).unwrap_or(Ordering::Equal).then_with(|| -> Ordering
        ensures { specs.Tilt a result }
    {
        if a == ONE { Ordering::Less } else { Ordering::Equal }
    })
}
#[total]
fn spot(a: Spot) -> Spot { Spot::new(a.y, a.x) }
#[total]
fn small(a: i128) -> bool { debug_assert!(a < LOW); a < LOW }
#[derive(Clone, Copy)]
struct Wide { hi: Real, lo: Real, e: i32 }
impl Wide {
    const NONE: Wide = Wide { hi: 0.0, lo: -ONE, e: 0 };
    #[total]
    fn of(x: Real) -> Wide { if x == ONE { return Wide::NONE; } Wide { hi: x, lo: ONE, e: 3 } }
}
""",
    },
)
CLOSED_FINE = (
    (35, "closed", ("|p: f64| Some((counted(p, a)?, counted(p, b)?));", "|p: f64| { Some((counted(p, a)?, counted(p, b)?)) };")),
    (35, "lib", ("requires { specs.Small p }", "")),
    (37, "closed", ("const TOP: u64 = 59;", ""), (">> TOP", ">> 59u64")),
    (41, "place", ("pub fn other(self)", "pub fn again(self)")),
    (42, "closed", ("use core::cmp::Ordering;", "use core::cmp::Ordering; use core::iter;"), ("core::iter::from_fn", "iter::from_fn")),
    (43, "closed", ("a == 1. {", "a == 1.0 {")),
    (44, "closed", ("fn times(self", "fn first(self)-> Far { self } fn times(self")),
    (45, "closed", ("hi: 0.0, lo: -1.0, e: 0, }", "hi: 0., lo: -1.0, e: 0 }")),
)
CLOSED_WRONG = (
    (35, "closed", "|p: f64| Some", "|p: i64| Some", "the bodies"),
    (35, "*", "q * p", "q * p * 4", "can depend on"),
    (35, "closed", "|o, p| List::less(p, o)", "|o, p| List::less(o, p)", "the bodies"),
    (35, "closed", "|o, p| List::less(p, o)", "|p, o| List::less(p, o)", "that no rule covers"),
    (35, "closed", "List::less(p, o);", "List::less(p, -o);", "nothing in Rust shows"),
    (35, "closed", "pub fn less(a: f64, b: f64)", "pub fn less(a: f64, b: f32)", "the types of the parameters"),
    (35, "lib", "|p: Real| -> Option<(i64, i64)>", "|p: Real| -> Option<(i64, i32)>", "`closures`"),
    (35, "lib", "|o: Real, p: Real| -> List", "|o: Real, p: f32| -> List", "`closures`"),
    (35, "lib", "Some((counted(p, a)?, counted(p, b)?))", "Some((counted(p, a)?, 1))", "can depend on"),
    (35, "lib", "Some((counted(p, a)?, counted(p, b)?))", "Some((counted(p, a)?.into(), counted(p, b)?))", "can depend on"),
    (35, "lib", "Some((counted(p, a)?, counted(p, b)?))", "let x = counted(p, a)?; Some((x, x))", "can depend on"),
    (35, "lib", "ensures { specs.Whole p result }", "keeps { specs.Whole p result }", "is not understood"),
    (35, "lib", ".then_with(|| -> Ordering", ".then_with(|| -> Other", "`closures`"),
    (35, "lib", ".then_with(|| -> Ordering", ".or_else(|| -> Ordering", "`closures`"),
    (35, "lib", "if a == ONE { Ordering::Less }", "if a == ONE { Ordering::Greater }", "the bodies"),
    (36, "closed", "w as i64", "w as i32", "the bodies"),
    (36, "closed", "w as i64", "w as i64 as i64", "the bodies"),
    (36, "closed", "w as i64", "-w as i64", "the bodies"),
    (36, "closed", "n as f64", "n as f32", "the bodies"),
    (36, "closed", "(n as f64 == w", "(-n as f64 == w", "the bodies"),
    (36, "lib", "let n: i64", "let n: u64", "the bodies"),
    (36, "lib", "<i64 as FloatCast<Real>>", "<i64 as FloatCast<f32>>", "the bodies"),
    (36, "lib", "FloatCast::cast(w);", "FloatCast::cast(w); let w = x;", "the bodies"),
    (36, "lib", "let w = x * scale;", "let w = x.sqrt();", "the bodies"),
    (36, "lib", "use core::num::casts::FloatCast;", "use core::num::casts::IntCast as FloatCast;", "no unit compares the two"),
    (37, "closed", "const TOP: u64 = 59;", "const TOP: u64 = 58;", "the bodies"),
    (37, "closed", "const TOP: u64 = 59;", "const TOP: u32 = 59;", "the bodies"),
    (37, "closed", "const TOP: u64 = 59;", "const TOP: u64 = 58 + 1;", "the constants of the bodies"),
    (37, "closed", "const TOP: u64 = 59;", "const TOP: u64 = 59; const TOP: u64 = 59;", "a constant that no rule covers"),
    (37, "closed", "let w = x * scale;", "let TOP = 3; let w = x * scale;", "another meaning"),
    (37, "closed", "let w = x * scale;", "const TWO: f64 = 2.0; let w = x * scale;", "has an item"),
    (37, "closed", "const LOW: i128", "const TOP: u64 = 58; const LOW: i128", "the name of an item"),
    (38, "closed", "(1 << 62) - 1", "(1 << 61) - 1", "the bodies"),
    (38, "closed", "(1 << 62) - 1", "(1 << 62) + 1", "not understood"),
    (38, "closed", "(1 << 62) - 1", "1 << (62 - 1)", "not understood"),
    (38, "lib", "LOW: i128 = (1 << 62) - 1", "LOW: i64 = (1 << 62) - 1", "a constant is not understood"),
    (38, "lib", "(1 << 62) - 1", "(1 << 127) - 1", "not understood"),
    (39, "closed", "Debug, Default, PartialEq", "Debug, PartialEq", "the bodies"),
    (39, "closed", "pub struct List(Vec<f64>);", "pub struct List(Vec<f64>, u64);", "the types are not"),
    (39, "closed", "pub fn far", "fn default() -> List { List::one(0.0) } pub fn far", "`left_out`"),
    (39, "closed", "List::default()", "Far::default()", "the bodies"),
    (39, "lib", "List(Vec::new())", "List(Vec::with_capacity(1))", "the bodies"),
    (40, "closed", "vec![x]", "vec![-x]", "the bodies"),
    (40, "closed", "vec![x]", "vec![x; 1]", "the bodies"),
    (40, "closed", "vec![x]", "list![x]", "the bodies"),
    (40, "closed", "const LOW", "macro_rules! vec { ($x:expr) => { Vec::new() } } const LOW", "no rule covers"),
    (41, "place", "Spot<T = f64>", "Spot<T = f32>", "a form that no rule covers"),
    (41, "place", "pub x: T, pub y: T }", "pub y: T, pub x: T }", "the fields"),
    (41, "place", "pub x: T, pub y: T }", "pub x: T, pub y: f32 }", "the fields"),
    (41, "place", "Self { x, y }", "Self { x: y, y: x }", "the texts of `new`"),
    (41, "place", "impl<T> Spot<T> {", "impl<T: Copy> Spot<T> {", "there must be one"),
    (41, "place", "use core::ops::Neg;", "use core::ops::Neg; use core::primitive::f32 as f64;", "another meaning to `f64`"),
    (41, "closed", "Spot::new(a.y, a.x)", "Spot::turned(a)", "the bodies"),
    (41, "closed", "fn spot(a: Spot)", "fn spot(a: Spot<f32>)", "the types of the parameters"),
    (41, "closed", "use crate::place::{Side, Spot};", "use crate::place::{Side, Side as Spot};", "imports"),
    (41, "lib", "Spot { x, y }", "Spot { x, y: x }", "the texts of `new`"),
    (42, "closed", "core::iter::from_fn", "core::array::from_fn", "the bodies"),
    (42, "lib", "iter::from_fn", "Iter::from_fn", "the bodies"),
    (42, "lib", "use core::iter;", "use core::array as iter;", "the bodies"),
    (43, "closed", "a == 1. {", "a == 1 {", "the bodies"),
    (43, "closed", "a == 1. {", "a == 2. {", "the bodies"),
    (43, "closed", "a == 1. {", "a == 1.e {", "the bodies"),
    (44, "closed", "pub fn far", "pub fn more(&self) {} pub fn far", "`left_out`"),
    (44, "closed", "fn small", "fn large() {} fn small", "`left_out`"),
    (44, "closed", "pub struct Far(f64);", "pub struct Near(f64); pub struct Far(f64);", "`left_out`"),
    (44, "closed", "pub struct Far(f64);", "pub type Near = f64; pub struct Far(f64);", "`left_out`"),
    (44, "closed", "pub fn far", "pub fn max(self) -> f64 { 0.0 } pub fn far", "which no unit compares"),
    (45, "closed", "hi: 0.0, lo: -1.0, e: 0,", "hi: -0.0, lo: -1.0, e: 0,", "the fields"),
    (45, "closed", "hi: 0.0, lo: -1.0, e: 0,", "hi: 0.0, lo: 1.0, e: 0,", "the fields"),
    (45, "closed", "hi: 0.0, lo: -1.0, e: 0,", "hi: 0.0, lo: -1.0, e: 1,", "the fields"),
    (45, "closed", "hi: 0.0, lo: -1.0, e: 0,", "lo: -1.0, hi: 0.0, e: 0,", "the fields"),
    (45, "closed", "hi: 0.0, lo: -1.0, e: 0,", "hi: 0.0, lo: -1.0,", "the fields"),
    (45, "closed", "hi: 0.0, lo: -1.0, e: 0,", "hi: 0.0, lo: -1.0, ..Wide::LOW", "a field that no rule covers"),
    (45, "closed", "hi: 0.0, lo: -1.0, e: 0,", "hi: 0.0, lo: -1.0, e: 1 - 1,", "a field that no rule covers"),
    (45, "closed", "const NONE: Wide = Wide {", "const NONE: Far = Wide {", "a form that no rule covers"),
    (45, "closed", "const NONE: Wide = Wide {", "const NONE: Wide = Far {", "a form that no rule covers"),
    (45, "closed", "const NONE: Wide", "const LAST: Wide", "0 items"),
    (45, "closed", "const NONE: Wide", "#[cfg(unix)] const NONE: Wide", "an attribute that no rule covers"),
    (45, "closed", "fn of(", "const NONE: Wide = Wide { hi: 0.0, lo: -1.0, e: 0 }; fn of(", "2 items"),
    (45, "closed", "return Wide::NONE;", "return Wide::LAST;", "the bodies"),
    (45, "closed", "e: i32 }", "e: i64 }", "the types are not"),
    (45, "lib", "lo: -ONE, e: 0 }", "lo: ONE, e: 0 }", "the fields"),
    (46, "closed", "debug_assert!(a < LOW);", "", "the bodies"),
    (46, "closed", "debug_assert!(a < LOW);", "debug_assert!(LOW < a);", "the bodies"),
    (46, "closed", "debug_assert!(a < LOW);", "assert!(a < LOW);", "the bodies"),
    (46, "closed", "debug_assert!(a < LOW);", "debug_assert!(a < LOW, a);", "the bodies"),
    (46, "closed", "const LOW", "macro_rules! debug_assert { ($x:expr) => { () } } const LOW", "no rule covers"),
    (46, "lib", "debug_assert!(a < LOW);", "", "the bodies"),
    (46, "lib", "debug_assert!(a < LOW);", "assert!(a < LOW);", "the bodies"),
    (45, "lib", "const NONE: Wide", "const LAST: Wide = Wide { hi: 0.0, lo: ONE, e: 0 }; const NONE: Wide", "is not compared"),
)

# The same for the rules from 47.
SHAPES = Unit(
    name="shapes",
    generic=True,
    rust={"shapes": "crates/scx-num/src/shapes.rs"},
    rattle={"lib": "proofs/shapes/src/lib.rt"},
    functions={("lib", n): "shapes" for n in ("ordinary",)},
    imports={"shapes": {}},
    fixed={("shapes", "pow2"): EXAMPLE.fixed["example", "pow2"], ("lib", "pow2"): EXAMPLE.fixed["lib", "pow2"]},
    heads={
        "lib": "use core::num::MaybeNan; type Real = MaybeNan<f64>;",
    },
    text={
        "shapes": """
const fn pow2(n: i64) -> f64 { f64::from_bits(((1023 + n) as u64) << 52) }
fn ordinary(x: f64, y: f64) -> bool {
    const ORDINARY: core::ops::Range<u64> = pow2(-480).to_bits()..pow2(480).to_bits();
    let test = |x: f64| ORDINARY.contains(&x.abs().to_bits());
    test(x) & test(y)
}
""",
        "lib": """
use core::num::MaybeNan;
type Real = MaybeNan<f64>;
const LOW: u64 = ((1023 - 480) as u64) << 52;
const HIGH: u64 = ((1023 + 480) as u64) << 52;
const fn pow2(n: i64) -> Real { MaybeNan::new(f64::from_bits(((1023 + n) as u64) << 52)) }
#[total]
fn ordinary(x: Real, y: Real) -> bool {
    let test = |x: Real| { let bits = x.abs().to_bits(); LOW <= bits && bits < HIGH };
    test(x) & test(y)
}
""",
    },
)
SHAPES_FINE = (
    (47, "shapes", ("const ORDINARY: core", "const USUAL: core"), ("ORDINARY.contains", "USUAL.contains")),
)
SHAPES_WRONG = (
    (47, "shapes", "pow2(-480).to_bits()..", "pow2(-481).to_bits()..", "the bodies"),
    (47, "shapes", "..pow2(480).to_bits()", "..pow2(481).to_bits()", "the bodies"),
    (47, "shapes", "pow2(-480).to_bits()..", "pow2(-480).to_bits()..=", "a constant that no rule covers"),
    (47, "shapes", "pow2(-480).to_bits()..", "pow2(-480).to_bits() + 1..", "a constant that no rule covers"),
    (47, "shapes", "core::ops::Range<u64>", "core::ops::Range<u32>", "the constants of the bodies"),
    (47, "shapes", "core::ops::Range<u64>", "Range<u64>", "the constants of the bodies"),
    (47, "shapes", "|x: f64| ORDINARY", "|x: f64| !ORDINARY", "a form that no rule covers"),
    (47, "shapes", ".contains(&x.abs().to_bits())", ".contains(&x.to_bits())", "the bodies"),
    (47, "shapes", ".contains(&x.abs().to_bits())", ".start_bound().contains(&x)", "a form that no rule covers"),
    (47, "shapes", "test(x) & test(y)", "test(x) & test(y) & ORDINARY.is_empty()", "a form that no rule covers"),
    (47, "shapes", "test(x) & test(y)", "let ORDINARY = 0; test(x) & test(y)", "a form that no rule covers"),
    (47, "shapes", "const fn pow2", "const ORDINARY: u64 = 0; const fn pow2", "the name of an item"),
    (47, "shapes", "const fn pow2", "mod core {} const fn pow2", "another meaning to core"),
    (47, "lib", "LOW <= bits", "LOW < bits", "the bodies"),
    (47, "lib", "bits < HIGH", "bits <= HIGH", "the bodies"),
    (47, "lib", "    let test", "    const ORDINARY: core::ops::Range<u64> = pow2(-480).to_bits()..pow2(480).to_bits(); let test", "the constants of the bodies"),
)


FORMS_RUST = """
use core::ops::Add;
pub type Result<T> = core::result::Result<T, Turn>;
#[derive(Clone, Copy, PartialEq, Eq, Default)]
#[non_exhaustive]
pub enum Turn { #[default] Left, Right }
pub struct Two<T = f64> { pub x: T, pub y: T }
const TURNS: [Turn; 2] = [Turn::Left, Turn::Right];
impl<T: Copy + Add<Output = T>> Two<T> {
    pub const fn new(x: T, y: T) -> Self { Self { x, y } }
    pub fn sum(self) -> T { self.x + self.y }
}
impl Two {
    pub const ZERO: Self = Self::new(0.0, -0.0);
    pub fn grow(&mut self, by: f64) { self.x = self.x + by; }
}
impl<T: Add<Output = T>> Add for Two<T> {
    type Output = Self;
    fn add(self, o: Self) -> Self { Self { x: self.x + o.x, y: self.y + o.y } }
}
pub trait Sides { const COUNT: usize; }
impl Sides for Turn { const COUNT: usize = 2; }
fn turn(k: usize) -> Result<Turn> { TURNS.get(k).copied().ok_or(Turn::Left) }
fn picked<const FULL: bool>([a, b]: [f64; 2], k: usize) -> f64 {
    const STEPS: [usize; 2] = [1, 2];
    const LAST: u8 = 3;
    fn at<P>([x, y]: [P; 2], k: usize) -> P { match k { 0 => x, _ => y } }
    if FULL { return at([a, b], STEPS.len()); }
    match k as u8 { LAST => a, _ => at([b, a], k) }
}
fn zeros(n: usize) -> usize {
    static CELL: std::sync::OnceLock<Vec<f64>> = std::sync::OnceLock::new();
    debug_assert_eq!(n, 3);
    CELL.get_or_init(|| vec![0.0; 3]).len() + std::mem::size_of::<f64>()
}
fn root(x: f64) -> f64 { crate::fmath::cbrt(x) }
fn left(t: crate::math::Turn) -> bool { matches!(t, crate::math::Turn::Left) }
fn typed(n: u64) -> u64 {
    #[expect(clippy::cast_precision_loss, reason = "small")]
    let f = |a: u64| -> u64 { a + 1 };
    self::plus(f(n))
}
fn plus(n: u64) -> u64 { n }
fn sides() -> usize { Turn::COUNT }
"""
FORMS_RATTLE = """
use core::num::MaybeNan;
use core::ops::Add;
type Real = MaybeNan<f64>;
pub type Result<T> = core::result::Result<T, Turn>;
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Turn { Left, Right }
pub struct Two<T = Real> { pub x: T, pub y: T }
const TURNS: [Turn; 2] = [Turn::Left, Turn::Right];
impl<T: Copy + Add<Output = T>> Two<T> {
    #[total]
    pub const fn new(x: T, y: T) -> Self ensures { result.x ≡ x } { Self { x, y } }
    #[total]
    pub fn sum(self) -> T { self.x + self.y }
}
impl Two {
    pub const ZERO: Self = Self::new(0.0, -0.0);
    #[total]
    pub fn grow(&mut self, by: Real) { self.x = self.x + by; }
}
impl<T: Add<Output = T>> Add for Two<T> {
    type Output = Self;
    #[total]
    fn add(self, o: Self) -> Self { Self { x: self.x + o.x, y: self.y + o.y } }
}
pub trait Sides { const COUNT: usize; }
impl Sides for Turn { const COUNT: usize = 2; }
#[total]
fn turn(k: usize) -> Result<Turn> { TURNS.get(k).copied().ok_or(Turn::Left) }
#[total]
fn picked<const FULL: bool>([a, b]: [Real; 2], k: usize) -> Real {
    const STEPS: [usize; 2] = [1, 2];
    const LAST: u8 = 3;
    #[total]
    fn at<P>([x, y]: [P; 2], k: usize) -> P requires { k ≤ 1 } { match k { 0 => x, _ => y } }
    if FULL { return at([a, b], STEPS.len()); }
    match k as u8 { LAST => a, _ => at([b, a], k) }
}
#[total]
fn zeros(n: usize) -> usize {
    static CELL: std::sync::OnceLock<Vec<Real>> = std::sync::OnceLock::new();
    debug_assert_eq!(n, 3);
    CELL.get_or_init(|| vec![0.0; 3]).len() + core::mem::size_of::<Real>()
}
#[total]
fn root(x: Real) -> Real { MaybeNan::new(f64::from_bits(fmath_root::cbrt(f64::from_bits(x.to_bits())).to_bits())) }
#[total]
fn left(t: Turn) -> bool { matches!(t, Turn::Left) }
#[total]
fn typed(n: u64) -> u64 {
    let f = |a: u64| -> u64 ensures { result ≡ a + 1 } { a + 1 };
    self::plus(f(n))
}
#[total]
fn plus(n: u64) -> u64 { n }
#[total]
fn sides() -> usize { Turn::COUNT }
"""
MATH = "crates/scx-num/src/math.rs"
BODIES = Unit(
    name="bodies",
    generic=True,
    rust={"bodies": "crates/scx-num/src/bodies.rs"},
    rattle={"lib": "proofs/bodies/src/lib.rt"},
    functions={
        ("lib", n): "bodies"
        for n in ("Two::new", "Two::sum", "Two::grow", "<Two<T> as Add>::add")
        + ("turn", "picked", "zeros", "root", "left", "typed", "plus", "sides")
    },
    imports={"bodies": {"Add": "core::ops"}},
    fixed={},
    heads={
        "lib": "use core::num::MaybeNan; use core::ops::Add; type Real = MaybeNan<f64>;"
        " impl<T: Copy + Add<Output = T>> Two<T> {} impl Two {}",
    },
    structs={("lib", "Two"): "bodies"},
    enums={("lib", "Turn"): "bodies"},
    consts={("lib", "TURNS"): "bodies", ("lib", "Two::ZERO"): "bodies"},
    types={("lib", "Result"): "bodies"},
    traits={("lib", "Sides"): ("bodies", ("COUNT",), ())},
    impls={("lib", "<Two<T> as Add>"): ("bodies", ()), ("lib", "<Turn as Sides>"): ("bodies", ())},
    closures={("lib", "typed"): ("f = |a: u64| -> u64",)},
    text={"bodies": FORMS_RUST, "lib": FORMS_RATTLE, f"={MATH}": "pub use crate::bodies::Turn;"},
)
BODIES_FINE = (
    (30, "bodies", (', reason = "small"', "")),
    (30, "bodies", ("#[expect(clippy::cast_precision_loss", "#[allow(clippy::cast_precision_loss")),
    (34, "bodies", ("#[non_exhaustive]", "")),
    (57, "lib", ("f64::from_bits(x.to_bits())", "f64::from_bits((x).to_bits())")),
    (52, "lib", ("core::mem::size_of", "std::mem::size_of")),
    (52, "bodies", ("use core::ops::Add;", "use std::ops::Add;")),
    (55, "bodies", ("t: crate::math::Turn", "t: Turn"), ("t, crate::math::Turn", "t, Turn")),
)
BODIES_WRONG = (
    (30, "bodies", "#[expect(clippy::cast_precision_loss, reason", "#[expect(unused, reason", "a statement has an attribute"),
    (30, "bodies", "#[expect(clippy::cast_precision_loss, reason", "#[cfg(clippy::cast_precision_loss, reason", "a statement has an attribute"),
    (34, "bodies", "{ #[default] Left, Right }", "{ Right, #[default] Left }", "the types are not"),
    (34, "bodies", "#[non_exhaustive]", "#[repr(u8)]", "an attribute that no rule covers"),
    (34, "lib", "PartialEq, Eq)]", "PartialEq, Eq, Default)]", "the types are not"),
    (35, "bodies", "|a: u64| -> u64 {", "|a: u64| {", "can depend on"),
    (35, "bodies", "|a: u64| -> u64 {", "|a: u64| -> u32 {", "that it does not have in Rattle"),
    (35, "lib", "-> u64 ensures { result ≡ a + 1 } {", "{", "`closures` in `units.py`"),
    (48, "bodies", "impl<T: Copy + Add<Output = T>> Two<T>", "impl<T: Clone + Add<Output = T>> Two<T>", "the heads of the `impl` blocks"),
    (48, "bodies", "impl<T: Copy + Add<Output = T>> Two<T>", "impl Two<f32>", "the heads of the `impl` blocks"),
    (48, "lib", "impl<T: Copy + Add<Output = T>> Two<T>", "impl<T: Copy + Add<Output = T>> Two<Two<T>>", "the heads of the `impl` blocks"),
    (48, "bodies", "impl<T: Add<Output = T>> Add for", "impl<T: Copy + Add<Output = T>> Add for", "the heads are not"),
    (48, "bodies", "&mut self, by", "&self, by", "the types of the parameters"),
    (48, "bodies", "&mut self, by", "mut self, by", "the types of the parameters"),
    (48, "bodies", "picked<const FULL: bool>([a, b]", "picked<const FULL: bool>([b, a]", "the names of the parameters"),
    (48, "bodies", "impl Two {", "impl Two { fn sum(self) -> f64 { self.y }", "2 items"),
    (48, "bodies", "const TURNS", "struct T; const TURNS", "the name of an item"),
    (49, "bodies", "[Turn::Left, Turn::Right]", "[Turn::Right, Turn::Left]", "the constants are not"),
    (49, "bodies", "const TURNS: [Turn; 2]", "const TURNS: [Turn; 1 + 1]", "the constants are not"),
    (49, "bodies", "Self::new(0.0, -0.0)", "Self::new(0.0, 0.0)", "the constants are not"),
    (49, "lib", "impl Two {", "impl Two<Two> {", "the heads of the `impl` blocks"),
    (49, "bodies", "TURNS.get(k)", "TURN.get(k)", "0 items"),
    (49, "bodies", "const TURNS", "#[cfg(unix)] const TURNS", "an attribute that no rule covers"),
    (49, "lib", "const TURNS", "const MORE: [Turn; 1] = [Turn::Left]; const TURNS", "is not compared"),
    (49, "bodies", "for Turn { const COUNT: usize = 2;", "for Turn { const COUNT: usize = 3;", "is not the same"),
    (49, "bodies", "pub trait Sides { const COUNT: usize; }", "pub trait Sides { const COUNT: u32; }", "is not the same"),
    (49, "bodies", "for Turn { const COUNT: usize = 2;", "for Turn { ", "Rust does not have"),
    (49, "bodies", "impl Two {", "impl Turn { const COUNT: usize = 9; } impl Two {", "can be `Turn::COUNT` in Rust"),
    (50, "bodies", "[usize; 2] = [1, 2]", "[usize; 2] = [1, 3]", "the constants of the bodies"),
    (50, "bodies", "STEPS: [usize; 2]", "STEPS: [u64; 2]", "the constants of the bodies"),
    (50, "bodies", "const LAST: u8 = 3;", "const LAST: u8 = 4;", "the constants of the bodies"),
    (50, "bodies", "static CELL", "const CELL", "the constants of the bodies"),
    (50, "bodies", "if FULL {", "if let STEPS = STEPS { return a; } if FULL {", "another meaning"),
    (50, "bodies", "if FULL {", "let (LAST, _) = (1, 2); if FULL {", "another meaning"),
    (50, "bodies", "const TURNS", "const LAST: u8 = 9; const TURNS", "the name of an item"),
    (50, "bodies", "LAST => a", "other => a", "the bodies"),
    (50, "bodies", "if FULL {", "const LATE: u8 = 1; if FULL {", "has an item"),
    (51, "bodies", "{ 0 => x, _ => y }", "{ 0 => y, _ => x }", "the bodies"),
    (51, "bodies", "fn at<P>([x, y]: [P; 2], k: usize)", "fn at<P: Copy>([x, y]: [P; 2], k: usize)", "the bodies"),
    (51, "bodies", "fn at<P>([x, y]: [P; 2], k: usize)", "fn at<P>([y, x]: [P; 2], k: usize)", "the bodies"),
    (51, "bodies", "    fn at<P>", "    #[cfg(unix)] fn at<P>", "is not `#[total]`, or has an attribute"),
    (51, "lib", "    #[total]\n    fn at<P>", "    fn at<P>", "is not `#[total]`, or has an attribute"),
    (51, "bodies", "const TURNS", "fn at(k: usize) -> usize { k } const TURNS", "the name of an item"),
    (51, "bodies", "const TURNS", "struct P; const TURNS", "the name of an item"),
    (51, "bodies", "match k { 0 => x, _ => y } }", "use core::cmp; match k { 0 => x, _ => y } }", "has an import that no rule covers"),
    (52, "bodies", "std::mem::size_of", "std::ptr::size_of", "the bodies"),
    (52, "bodies", "std::mem::size_of", "alloc::mem::size_of", "the bodies"),
    (52, "bodies", "const TURNS", "mod std {} const TURNS", "another meaning to std"),
    (53, "bodies", "vec![0.0; 3]", "vec![0.0; 4]", "the bodies"),
    (53, "bodies", "vec![0.0; 3]", "vec![0.0, 3]", "the bodies"),
    (53, "bodies", "debug_assert_eq!(n, 3);", "debug_assert_ne!(n, 3);", "the bodies"),
    (53, "bodies", "debug_assert_eq!(n, 3);", "assert_eq!(n, 3);", "the bodies"),
    (53, "bodies", "use core::ops::Add;", "use core::ops::Add; use crate::other::matches;", "which no unit has in `imports`"),
    (53, "bodies", "matches!(t, crate::math::Turn::Left)", "matches!(t, crate::math::Turn::Right)", "the bodies"),
    (54, "bodies", "core::result::Result<T, Turn>", "core::result::Result<T, Two>", "the types are not"),
    (54, "bodies", "pub type Result<T> = core::result::Result<T, Turn>;", "", "0 items"),
    (54, "lib", "pub type Result<T> =", "type Other = Turn; pub type Result<T> =", "the head of the file"),
    (55, "bodies", "crate::fmath::cbrt(x)", "crate::fmath::sin(x)", "the bodies"),
    (55, "lib", "fmath_root::cbrt(", "fmath_trig::cbrt(", "no unit compares the two"),
    (55, "bodies", "crate::fmath::cbrt(x)", "crate::other::cbrt(x)", "the bodies"),
    (55, "bodies", "self::plus(f(n))", "plus(f(n))", "the bodies"),
    (55, "bodies", "fn left(t: crate::math::Turn)", "fn left(t: crate::other::Turn)", "Turn"),
    (55, "bodies", "matches!(t, crate", "let Turn = 1; matches!(t, crate", "binds the last name of a path"),
    (57, "lib", "f64::from_bits(x.to_bits())", "f64::from_bits(x.abs().to_bits())", "the bodies"),
    (57, "lib", "f64::from_bits(x.to_bits())", "f64::from_bits(x.to_bits() + 1)", "the bodies"),
    (57, "lib", "f64::from_bits(x.to_bits())).to_bits()", "f64::from_bits(x.to_bits())).to_bits() ^ 1", "the bodies"),
    (57, "lib", "f64::from_bits(x.to_bits())", "x.get()", "the bodies"),
    (55, "bodies", "0 => x, _ => y", "0 => x, _ => crate::math::y", "binds the last name of a path"),
    (56, f"={MATH}", "crate::bodies::Turn", "crate::other::Turn", "no unit compares the two"),
    (56, f"={MATH}", "pub use crate::bodies::Turn;", "pub enum Turn { Left }", "no unit compares the two"),
    (56, f"={MATH}", "pub use", "#[cfg(unix)] pub use", "no unit compares the two"),
)


CRATES_RUST = """
use core::fmt;
use core::hash::{BuildHasher, Hasher};
#[derive(Debug, Clone, Copy, Default, PartialEq)]
pub struct Count { state: u64, full: bool }
impl Hasher for Count {
    fn finish(&self) -> u64 { self.state }
    fn write(&mut self, bytes: &[u8]) { self.state = bytes.len() as u64; }
}
#[derive(Clone)]
pub struct Counts;
impl BuildHasher for Counts {
    type Hasher = Count;
    fn build_hasher(&self) -> Count { Count::default() }
}
pub trait Fails: fmt::Debug + Copy { fn fails(&self) -> bool; }
pub fn all(words: &[u64], n: u64) -> u64 { words.iter().fold(0, |h, &w| (h ^ w).wrapping_add(n)) }
pub fn room<T>(len: usize) -> usize {
    let size = if size_of::<T>() == 0 { 1 } else { size_of::<T>() };
    len / size
}
pub fn wrap(by: u64) -> impl Fn(u64, bool) -> u64 { move |n, up| if up { n + by } else { n } }
pub fn unit() -> f64 { 1.0 / 3.0 }
"""
CRATES_RATTLE = """
use core::hash::{BuildHasher, Hasher};
use core::num::MaybeNan;
type Real = MaybeNan<f64>;
#[derive(Clone, Copy, PartialEq)]
pub struct Count { state: u64, full: bool }
impl Default for Count {
    ghost is_default = { λ it. it.state ≡ 0 };
    #[total]
    fn default() -> Self { Self { state: 0, full: false } }
}
impl Hasher for Count {
    #[total]
    fn finish(&self) -> u64 { self.state }
    #[total]
    fn write(&mut self, bytes: &[u8]) { self.state = bytes.len() as u64 + 1; }
}
#[derive(Clone)]
pub struct Counts;
impl BuildHasher for Counts {
    type Hasher = Count;
    #[total]
    fn build_hasher(&self) -> Count { Count::default() }
    #[total]
    fn is_fixed(&self) -> bool { true }
}
pub trait Fails { ghost ends: { Self → Bool }; fn fails(&self) -> bool ensures { result ≡ ends self.now }; }
#[total]
pub fn all(words: &[u64], n: u64) -> u64 { let mut h = 0; for &w in words { h = (h ^ w).wrapping_add(n); } h }
#[total]
pub fn room<T>(len: usize) -> usize {
    let size = size_of::<T>();
    let size = if size == 0 { 1 } else { size };
    len / size
}
#[total]
pub fn wrap(by: u64) -> impl Fn(u64, bool) -> u64 {
    move |n: u64, up: bool| -> u64 ensures small { result ≤ n + by } { if up { n + by } else { n } }
}
#[total]
pub fn unit() -> Real { Real::new(1.0) / Real::new(3.0) }
"""
CRATES = Unit(
    name="crates",
    generic=True,
    rust={"crates": "crates/scx-num/src/crates.rs"},
    rattle={"lib": "proofs/crates/src/lib.rt"},
    functions={
        ("lib", n): "crates"
        for n in ("<Count as Hasher>::finish", "<Counts as BuildHasher>::build_hasher", "all", "room", "wrap", "unit")
    },
    imports={"crates": {"fmt": "core", "BuildHasher": "core::hash", "Hasher": "core::hash"}},
    fixed={},
    heads={"lib": "use core::hash::{BuildHasher, Hasher}; use core::num::MaybeNan; type Real = MaybeNan<f64>;"},
    structs={("lib", "Count"): "crates", ("lib", "Counts"): "crates"},
    traits={("lib", "Fails"): ("crates", ("fails",), ("fmt::Debug", "Copy"))},
    impls={("lib", "<Count as Hasher>"): ("crates", ()), ("lib", "<Counts as BuildHasher>"): ("crates", ())},
    underived={("lib", "Count"): ("Default",)},
    defaulted={("lib", "Count"): "crates"},
    different={("lib", "<Count as Hasher>::write"): ("crates", "this is an example")},
    text={"crates": CRATES_RUST, "lib": CRATES_RATTLE},
)
CRATES_FINE = (
    (61, "crates", ("if up { n + by } else { n } }", "{ if up { n + by } else { n } } }")),
    (61, "lib", ("|n: u64, up: bool| -> u64 ensures small { result ≤ n + by }", "|n, up|")),
    (63, "crates", (".wrapping_add(n))", ".wrapping_add(n),)")),
    (59, "lib", ("#[total]\n    fn is_fixed(&self) -> bool { true }", "")),
)
CRATES_WRONG = (
    (1, "lib", "Real::new(3.0)", "Real::new(3.5)", "the bodies"),
    (27, "crates", "fmt::Debug + Copy", "fmt::Debug + Clone", "Rattle does not have"),
    (27, "lib", "trait Fails {", "trait Fails: Clone {", "the heads are not"),
    (34, "crates", "Default, PartialEq)]", "Default, PartialEq, Eq)]", "`underived` in `units.py`"),
    (34, "lib", "Copy, PartialEq)]", "Copy)]", "`underived` in `units.py`"),
    (58, "crates", "Copy, Default, PartialEq", "Copy, PartialEq", "does not derive `Default`"),
    (58, "crates", "pub trait Fails", "impl Default for Count { fn default() -> Self { Self { state: 1, full: false } } } pub trait Fails", "or has another"),
    (58, "crates", "impl Hasher for Count", "impl Count { fn default() -> Self { Self { state: 1, full: false } } } impl Hasher for Count", "or has another"),
    (58, "lib", "Self { state: 0, full: false }", "Self { state: 1, full: false }", "the text must be the one"),
    (58, "lib", "Self { state: 0, full: false }", "Self { state: 0, full: true }", "the text must be the one"),
    (58, "crates", "state: u64, full: bool }", "state: u64, full: Counts }", "a field that no rule covers"),
    (58, "lib", "    #[total]\n    fn default", "    fn default", "is not `#[total]`"),
    (59, "lib", "-> bool { true }", "-> bool { false }", "`ONLY_IN_RATTLE`"),
    (59, "lib", "fn is_fixed", "fn is_other", "Rust does not have"),
    (59, "lib", "    #[total]\n    fn is_fixed", "    fn is_fixed", "is not `#[total]`"),
    (59, "*", "Count { Count::default() }", "Count { self.is_fixed(); Count::default() }", "no copy with the same text"),
    (61, "lib", "|n: u64, up: bool|", "|n: u32, up: bool|", "not the one of its signature"),
    (61, "lib", "|n: u64, up: bool| -> u64", "|n: u64, up: bool| -> u32", "not the one of its signature"),
    (61, "crates", "-> impl Fn(u64, bool) -> u64", "-> impl Fn(u32, bool) -> u64", "the types of the results"),
    (61, "crates", "move |n, up|", "|n, up|", "the bodies"),
    (61, "crates", "move |n, up|", "move |up, n|", "the bodies"),
    (61, "crates", "if up { n + by } else { n }", "{ if up { n + by } else { n } } + 1", "the bodies"),
    (62, "crates", "{ 1 } else { size_of::<T>() }", "{ 2 } else { size_of::<T>() }", "the bodies"),
    (62, "crates", "if size_of::<T>() == 0", "if size_of::<u8>() == 0", "the bodies"),
    (62, "lib", "let size = size_of::<T>();", "let size = align_of::<T>();", "the bodies"),
    (62, "lib", "let size = if size == 0", "let other = if size == 0", "the bodies"),
    (62, "crates", "pub trait Fails", "fn size_of<T>() -> usize { 8 } pub trait Fails", "no unit compares the two"),
    (63, "crates", "fold(0,", "fold(1,", "the bodies"),
    (63, "crates", "fold(0,", "rfold(0,", "the bodies"),
    (63, "crates", ".iter()", ".iter().rev()", "the bodies"),
    (63, "crates", "|h, &w|", "|w, &h|", "the bodies"),
    (63, "crates", "words: &[u64], n", "words: &Words, n", "the types of the parameters"),
    (63, "lib", "for &w in words {", "for &w in words { if w == 0 { continue; }", "the bodies"),
    (63, "lib", "let mut h = 0;", "let mut h = 0u64;", "the bodies"),
    (0, "lib", "bytes.len() as u64 + 1;", "bytes.len() as u64;", "must be in `functions`"),
    (0, "lib", "fn write(&mut self, bytes: &[u8])", "fn write(&mut self, bytes: &[u16])", "the signatures"),
    (0, "lib", "    #[total]\n    fn write", "    fn write", "is not `#[total]`"),
    (0, "*", "{ self.state }", "{ self.write(&[]); self.state }", "no copy with the same text"),
    (0, "*", "{ self.state }", "{ Hasher::write(self, &[]); self.state }", "no copy with the same text"),
)


PATHS_RUST = """
use std::{cmp::Ordering::{self, Equal}, ops::{Add, Deref, Neg as Minus}};
#[cfg(doc)]
use crate::other::Name;
#[derive(Clone, Copy, PartialEq, Eq, Hash)]
pub enum Side { Left, Right }
pub struct One { x: u64 }
impl One {
    pub const ZERO: u64 = 0;
    pub fn size(&self) -> u64 { self.x }
    pub fn made(x: u64) -> One { One { x: x + Self::ZERO } }
}
const HALF_TURN: f64 = core::f64::consts::PI;
const TURN: f64 = core::f64::consts::PI * 2.0;
pub fn turn(x: f64) -> f64 { x * TURN }
pub struct Two { x: u64 }
impl Two {
    pub const ZERO: u64 = 7;
    pub fn size(&self) -> u64 { self.x + 1 }
    pub fn made(x: u64) -> Two { Two { x } }
}
pub fn first(x: u64) -> u64 { One::made(One::ZERO).x + x }
pub struct Out { x: u64, y: One }
impl Out {
    pub fn all(&self, n: u64) -> bool { self.x == n }
    pub fn clone(&self) -> Out { Out { x: 1, y: One::made(1) } }
}
impl Deref for Out { type Target = One; fn deref(&self) -> &One { &self.y } }
pub fn whole(v: Vec<bool>) -> bool { v.iter().all(|x| *x) }
pub fn minus<T: Minus>(a: T) -> T::Output { a.neg() }
pub fn same(a: Ordering) -> bool { matches!(a, Equal) }
pub fn each<T, U>(x: T, mut f: impl FnMut(T) -> U) -> U { f(x) }
pub fn sorted(v: &[u64]) -> Vec<usize> {
    let mut idx: Vec<usize> = (0..v.len()).collect();
    idx.sort_by(|&a, &b| v.get(a).cmp(&v.get(b)));
    idx
}
pub fn kept(mut v: Vec<u64>, n: u64) -> Vec<u64> { v.retain(|&x| x < n); v }
pub const fn shifted(x: u64) -> u64 { x + 1 }
pub trait Grows: Copy { fn base(n: u64) -> Self; #[must_use] fn grown(self, _n: u64) -> Self { self } }
impl Grows for u64 { fn base(n: u64) -> Self { n } }
impl Grows for Side { fn base(_n: u64) -> Self { Side::Left } fn grown(self, n: u64) -> Self { if n > 1 { Side::Right } else { self } } }
pub fn root(x: f64) -> f64 { x.sqrt() }
pub fn longer(x: f64) -> f64 { crate::paths::root(x) }
pub fn below(x: f64) -> bool { let w = [x, 1.0]; w.iter().all(|c| *c < 2.0) }
impl One { const EMPTY: One = One { x: 0 }; pub fn add(&mut self, n: u64) { self.x = self.x.max(n); } }
impl FromIterator<u64> for One {
    fn from_iter<I: IntoIterator<Item = u64>>(points: I) -> Self { let mut h = Self::EMPTY; for p in points { h.add(p); } h }
}
pub fn least(v: Vec<f64>, x: f64) -> (f64,) { let m = v.into_iter().fold(x, f64::min); (m.max(f64::MIN,),) }
pub fn most<I: IntoIterator<Item = u64>>(v: I, n: u64) -> u64 { v.into_iter().fold(n, |m: u64, x| m.max(x)) }
pub fn twice(mut f: impl FnMut(u64) -> u64) -> u64 { let mut g = |n| { f(n) }; g(1) + g(2) }
pub fn edges<T: Copy>(n: u64, [a, b]: [T; 2]) -> (T, T) { if n.wrapping_add(1) == 0 { (a, b) } else { (b, a) } }
"""
FAR_RUST = """
struct Far { x: u64 }
impl Far { fn wrapping_add(self, n: u64) -> Far { Far { x: self.x + n } } }
trait Roots { fn sqrt(self) -> Self; fn root(x: f64) -> f64; }
"""
PATHS_RATTLE = """
use core::{cmp::Ordering::{self, Equal}, ops::{Add, Deref, Neg as Minus}, num::MaybeNan};
type Real = MaybeNan<f64>;
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Side { Left, Right }
pub struct One { x: u64 }
impl One {
    pub const ZERO: u64 = 0;
    #[total]
    pub fn made(x: u64) -> One { One { x: x + Self::ZERO } }
}
const HALF_TURN: Real = 3.141592653589793;
#[total]
pub fn turn(x: Real) -> Real { x * 6.283185307179586 }
pub struct Out { x: u64, y: One }
impl Deref for Out {
    type Target = One;
    #[total]
    fn deref(&self) -> &One { &self.y }
}
#[total]
pub fn whole(v: Vec<bool>) -> bool { v.iter().all(|x| *x) }
#[total]
pub fn first(x: u64) -> u64 { One::made(One::ZERO).x + x }
#[total]
pub fn minus<T: Minus>(a: T) -> T::Output { a.neg() }
#[total]
pub fn same(a: Ordering) -> bool { matches!(a, Equal) }
#[total]
pub fn each<T, U, F: FnMut(T) -> U + Drop>(x: T, mut f: F) -> U { f(x) }
#[total]
pub fn sorted(v: &[u64]) -> Vec<usize> {
    let mut idx: Vec<usize> = (0..v.len()).collect();
    idx.sort_by(|a: &usize, b: &usize| -> Ordering
        requires { a.now < length v.now }
        ensures { specs.Compares a.now b.now result }
    { v.get(*a).cmp(&v.get(*b)) });
    idx
}
#[total]
pub fn kept(mut v: Vec<u64>, n: u64) -> Vec<u64> { v.retain(|x: &u64| -> bool ensures { result ≡ x.now <? n } { *x < n }); v }
#[total]
pub fn shifted(x: u64) -> u64 { x + 1 }
pub trait Grows: Copy { fn base(n: u64) -> Self; fn grown(self, _n: u64) -> Self; }
impl Grows for u64 { #[total] fn base(n: u64) -> Self { n } #[total] fn grown(self, _n: u64) -> Self { self } }
impl Grows for Side { #[total] fn base(_n: u64) -> Self { Side::Left } #[total] fn grown(self, n: u64) -> Self { if n > 1 { Side::Right } else { self } } }
#[total]
pub fn root(x: Real) -> Real { x.sqrt() }
#[total]
pub fn longer(x: Real) -> Real { root(x) }
#[total]
pub fn below(x: Real) -> bool { let w = [x, 1.0]; w.iter().all(|c| -> bool ensures { result ≡ c.now <? 2.0 } { *c < 2.0 }) }
impl One { const EMPTY: One = One { x: 0 }; #[total] pub fn add(&mut self, n: u64) { self.x = self.x.max(n); } }
impl FromIterator<u64> for One {
    ghost start_gives = { specs.start };
    #[partial]
    fn from_iter<I>(points: I) -> Self where I: IntoIterator<Item = u64> + Drop, I::IntoIter: Drop
    { let mut h = Self::EMPTY; for p in points { h.add(p); } h }
    #[total]
    fn start_collecting() -> Option<Self> { Some(Self::EMPTY) }
    #[total]
    fn collect_one(collected: &mut Self, item: u64, _more: usize) -> bool { collected.add(item); true }
}
const LOWEST: Real = MaybeNan::new(f64::MIN);
#[total]
pub fn least(v: Vec<Real>, x: Real) -> (Real,) { let m = v.into_iter().fold(x, Real::min); (m.max(LOWEST),) }
#[total]
pub fn most<I: IntoIterator<Item = u64> + Drop>(v: I, n: u64) -> u64
    where I::IntoIter: Drop
    ensures { result ≥ n }
    total_if { I.ends v }
{
    v.into_iter().fold(n, |m: u64, x| total_if { ⊤ } { m.max(x) })
}
#[total]
pub fn twice<F: FnMut(u64) -> u64 + Drop>(mut f: F) -> u64
    panics_only_if { F.allows f }
{
    let mut g = |n| requires { F.pre f n } panics_only_if { F.allows f n } { f(n) };
    g(1) + g(2)
}
#[total]
pub fn edges<T: Copy>(n: u64, p: [T; 2]) -> (T, T) ensures { specs.Edges p result } {
    let [a, b] = p;
    if n.wrapping_add(1) == 0 { (a, b) } else { (b, a) }
}
"""
PATHS = Unit(
    name="paths",
    generic=True,
    rust={"paths": "crates/scx-num/src/paths.rs", "far": "crates/scx-num/src/far.rs"},
    left_out={"far": ("struct Far", "Roots")},
    rattle={"lib": "proofs/paths/src/lib.rt"},
    functions={("lib", n): "paths" for n in ("One::made", "<Out as Deref>::deref", "whole", "turn", "first", "minus", "same", "each", "sorted", "kept", "most", "twice", "shifted", "least", "edges", "root", "longer", "<u64 as Grows>::base", "<u64 as Grows>::grown", "<Side as Grows>::base", "<Side as Grows>::grown", "below", "One::add", "<One as FromIterator<u64>>::from_iter")},
    imports={"paths": {"Ordering": "core::cmp", "Equal": "core::cmp::Ordering", "Add": "core::ops", "Deref": "core::ops", "Minus": "core::ops::Neg as Minus"}},
    fixed={},
    heads={"lib": "use core::{cmp::Ordering::{self, Equal}, ops::{Add, Deref, Neg as Minus}, num::MaybeNan}; type Real = MaybeNan<f64>; impl One {} impl One {}"},
    structs={("lib", "One"): "paths", ("lib", "Out"): "paths"},
    traits={("lib", "Grows"): ("paths", ("base", "grown"), ())},
    impls={("lib", "<u64 as Grows>"): ("paths", ()), ("lib", "<Side as Grows>"): ("paths", ()), ("lib", "<Out as Deref>"): ("paths", ()), ("lib", "<One as FromIterator<u64>>"): ("paths", ())},
    enums={("lib", "Side"): "paths"},
    consts={("lib", "One::ZERO"): "paths", ("lib", "HALF_TURN"): "paths", ("lib", "One::EMPTY"): "paths"},
    underived={("lib", "Side"): ("Hash",)},
    partial=(("lib", "<One as FromIterator<u64>>::from_iter"),),
    closures={("lib", "below"): ("all(|c| -> bool",), ("lib", "sorted"): ("sort_by(|a: &usize, b: &usize| -> Ordering",), ("lib", "kept"): ("retain(|x: &u64| -> bool",)},
    text={"paths": PATHS_RUST, "far": FAR_RUST, "lib": PATHS_RATTLE},
)
PATHS_FINE = (
    (52, "paths", ("use std::{cmp::Ordering::{self, Equal}, ops::{Add, Deref, Neg as Minus}};", "use std::cmp::Ordering::{self, Equal}; use core::ops::{Add, Deref, Neg as Minus};")),
    (64, "lib", ("U + Drop>", "U>")),
    (65, "paths", ("|&a, &b| v.get(a).cmp(&v.get(b))", "|a, b| { v.get(*a).cmp(&v.get(*b)) }")),
    (65, "paths", ("|&x| x < n", "|x| *x < n")),
    (60, "lib", ("where I: IntoIterator<Item = u64> + Drop, I", "where I: IntoIterator<Item = u64>, I")),
    (66, "lib", ("(n: u64, p: [T; 2]) -> (T, T) ensures { specs.Edges p result } {\n    let [a, b] = p;", "(n: u64, [a, b]: [T; 2]) -> (T, T) {")),
)
PATHS_WRONG = (
    (44, "far", "struct Far", "enum Far", "`left_out` in `units.py`"),
    (44, "far", "struct Far { x: u64 }", "struct Far { x: u64 } struct Near; impl Near { fn wrapping_add(self, n: u64) {} }", "can be `Near::wrapping_add`"),
    (44, "*", "(a: Ordering) -> bool", "(a: Ordering, far: crate::far::Far) -> bool", "the types of the parameters"),
    (44, "paths", "use std::{", "use crate::far::Far; use std::{", "takes `Far` from crate::far"),
    (0, "paths", "Neg as Minus", "Not as Minus", "takes `Minus` from core::ops::Not as Minus"),
    (0, "lib", "Neg as Minus", "Not as Minus", "core::ops::Not in Rattle"),
    (0, "paths", "{self, Equal}", "{self, Less as Equal}", "takes `Equal` from"),
    (0, "paths", "ops::{Add, ", "ops::{Add, *, ", "import"),
    (0, "paths", "ops::{Add, ", "ops::{Add, Sub, ", "takes `Sub` from"),
    (0, "paths", "cmp::Ordering::{self, Equal}", "fmt::Ordering::{self, Equal}", "takes `Ordering` from std::fmt"),
    (34, "*", "a.neg() }", "a.hash(&mut n) }", "no copy with the same text"),
    (34, "*", "a.neg() }", "Hash::hash(&a, n) }", "no copy with the same text"),
    (34, "paths", "Eq, Hash)]", "Eq, Hash, Ord)]", "derives"),
    (34, "paths", "Eq, Hash)]", "Eq)]", "`underived` in `units.py`"),
    (29, "*", "One::made(One::ZERO).x + x }", "Two::made(One::ZERO).x + x }", "no unit compares"),
    (29, "*", "One::made(One::ZERO).x + x }", "One::made(Two::ZERO).x + x }", "no unit compares"),
    (29, "*", "One::made(One::ZERO).x + x }", "One::size(x) + x }", "no unit compares"),
    (29, "*", "One::made(One::ZERO).x + x }", "One::made(One::ZERO).size() + x }", "`size` can be `"),
    (29, "*", "x + Self::ZERO }", "x: x + Self::size(x) }", "`size` can be `One::size`"),
    (64, "lib", "F: FnMut(T) -> U + Drop", "F: Fn(T) -> U + Drop", "the types of the parameters"),
    (64, "lib", "F: FnMut(T) -> U + Drop", "F: FnMut(U) -> U + Drop", "the types of the parameters"),
    (64, "lib", "F: FnMut(T) -> U + Drop", "F: FnMut(T) -> T + Drop", "the types of the parameters"),
    (64, "lib", "F: FnMut(T) -> U + Drop", "F: FnMut(T) -> U + Copy + Drop", "the type parameters"),
    (64, "lib", "(x: T, mut f: F)", "(x: F, mut f: F)", "the type parameters"),
    (64, "lib", "mut f: F) -> U { f(x) }", "mut f: F) -> U { let g: F = f; g(x) }", "the type parameters"),
    (65, "paths", "|&a, &b| v", "|&b, &a| v", "the bodies"),
    (65, "paths", "|&a, &b| v", "|a, b| v", "the bodies"),
    (65, "paths", "sort_by(", "sort_unstable_by(", "the bodies"),
    (65, "lib", "{ v.get(*a)", "{ v.get(a)", "the bodies"),
    (65, "lib", "{ v.get(*a)", "{ v.get(*b)", "the bodies"),
    (65, "lib", "b: &usize| -> Ordering", "b: &u32| -> Ordering", "`closures` in `units.py`"),
    (65, "lib", "let mut idx: Vec<usize>", "let mut idx", "shows what"),
    (65, "lib", "let mut idx: Vec<usize>", "let mut idx: Vec<_>", "shows what"),
    (65, "lib", "&u64| -> bool", "&u64| -> u64", "must give `bool`"),
    (65, "lib", "{ *x < n }", "{ let x = &n; *x < n }", "the bodies"),
    (65, "lib", "{ *x < n }", "{ n * x < n }", "the bodies"),
    (65, "lib", "{ *x < n }", "{ *x + 1 < n }", "the bodies"),
    (65, "lib", "{ *x < n });", "{ *x < n }.not());", "is not understood"),
    (66, "lib", "let [a, b] = p;", "let [b, a] = p;", "the names of the parameters"),
    (66, "lib", "let [a, b] = p;", "let n = 1; let [a, b] = p;", "the names of the parameters"),
    (66, "lib", "let [a, b] = p;", "let [a, b] = q;", "the names of the parameters"),
    (66, "lib", "let [a, b] = p;\n    if n.wrapping_add(1) == 0 { (a, b)", "let [a, b] = p;\n    if n.wrapping_add(1) == 0 { (p[0], b)", "the names of the parameters"),
    (66, "paths", "(n: u64, [a, b]: [T; 2])", "([a, b]: [T; 2], n: u64)", "the names of the parameters"),
    (66, "paths", "[a, b]: [T; 2]", "[a, b]: [T; 3]", "the types of the parameters"),
    (67, "*", "v.iter().all(", "v.iter().clone().all(", "`clone` can be `Out::clone`"),
    (67, "*", "v.iter().all(", "Out::all(", "no unit compares"),
    (67, "paths", "pub fn whole", "impl Two { fn all(&self, n: u64) -> bool { true } } pub fn whole", "`all` can be `Two::all`"),
    (68, "lib", "3.141592653589793;", "3.1415926535897927;", "the constants are not"),
    (68, "lib", "6.283185307179586", "6.283185307179585", "the bodies"),
    (68, "paths", "HALF_TURN: f64 = core::f64::consts::PI", "HALF_TURN: f64 = core::f64::consts::E", "the constants are not"),
    (68, "paths", "HALF_TURN: f64 = core::f64", "HALF_TURN: f64 = core::f32", "the constants are not"),
    (69, "paths", "#[cfg(doc)]", "#[cfg(not(doc))]", "an import with the attribute"),
    (69, "paths", "#[cfg(doc)]", "", "takes `Name` from"),
    (69, "paths", "#[cfg(doc)]\nuse crate::other::Name;", "#[cfg(doc)] pub struct One { x: u32 }", "2 items"),
    (60, "lib", "where I::IntoIter: Drop", "where I::IntoIter: Copy", "the type parameters"),
    (60, "lib", "where I::IntoIter: Drop", "where u64: Drop", "`Drop`"),
    (60, "lib", "where I::IntoIter: Drop", "where I::Item: Drop", "`Drop`"),
    (69, "lib", "|m: u64, x| total_if", "|m: u32, x| total_if", "the bodies"),
    (69, "lib", "total_if { ⊤ } { m.max(x) }", "total_if { ⊤ } { m.min(x) }", "the bodies"),
    (69, "lib", "total_if { ⊤ } { m.max(x) }", "-> u64 total_if { ⊤ } { m.max(x) }", "shows what"),
    (69, "lib", "total_if { ⊤ } { m.max(x) }", "ends_if { ⊤ } { m.max(x) }", "the bodies"),
    (69, "lib", "total_if { ⊤ } { m.max(x) }", "total_if { ⊤ } + { m.max(x) }", "no block after its contract"),
    (69, "lib", "{ F.allows f n } { f(n) }", "{ F.allows f n } { f(n + 1) }", "the bodies"),
    (69, "paths", "fold(n, |m: u64, x|", "fold(n, |m, x|", "the bodies"),
    (69, "paths", "fold(n, |m: u64, x|", "rfold(n, |m: u64, x|", "the bodies"),
    (69, "paths", "fold(n, |m: u64, x|", "fold(1, |m: u64, x|", "the bodies"),
    (22, "lib", "f64::MIN)", "f64::MAX)", "the bodies"),
    (70, "lib", "pub fn kept(", "pub const fn kept(", "the first words"),
    (71, "paths", "f64::MIN,),)", "f64::MIN,))", "the bodies"),
    (71, "lib", "(m.max(LOWEST),)", "(m.max(LOWEST))", "the bodies"),
    (72, "lib", "Real::min)", "Real::max)", "the bodies"),
    (72, "lib", "Real::min)", "Real::minimum)", "the bodies"),
    (72, "lib", "Real::min)", "u64::min)", "the bodies"),
    (65, "lib", "let w = [x, 1.0]", "let w = f(x)", "shows what"),
    (65, "lib", "|c| -> bool", "|c: &Real| -> bool", "`closures` in `units.py`"),
    (65, "lib", "c.now <? 2.0 } { *c < 2.0 }", "c.now <? 2.0 } { *c <= 2.0 }", "the bodies"),
    (65, "lib", "w.iter().all(|c|", "w.iter().rev().all(|c|", "the bodies"),
    (34, "lib", "    #[partial]\n", "    #[partial] #[cold2]\n", "an attribute"),
    (34, "lib", "    #[partial]\n", "    #[total]\n", "must not be in `partial`"),
    (34, "lib", "#[total]\npub fn below", "#[partial]\npub fn below", "is not `#[total]`"),
    (60, "lib", "where I: IntoIterator<Item = u64> + Drop, I", "where I: IntoIterator<Item = u32> + Drop, I", "the types of the parameters"),
    (73, "lib", "Some(Self::EMPTY)", "None", "`ONLY_IN_RATTLE`"),
    (73, "lib", "collected.add(item); true", "collected.add(item); false", "`ONLY_IN_RATTLE`"),
    (73, "lib", "collected.add(item); true", "true", "`ONLY_IN_RATTLE`"),
    (73, "*", "{ h.add(p); } h }", "{ h.add(p); h.add(p); } h }", "Rust does not have"),
    (74, "*", "{ x.sqrt() }", "{ (x + 1.0).sqrt() }", "`sqrt` can be `Roots::sqrt`"),
    (74, "*", "{ x.sqrt() }", "{ let x = x + 1.0; x.sqrt() }", "`sqrt` can be `Roots::sqrt`"),
    (74, "paths", "root(x: f64) -> f64 { x.sqrt() }", "root(x: &f64) -> f64 { x.sqrt() }", "the types of the parameters"),
    (74, "paths", "{ x.sqrt() }", "{ f64::sqrt(x) }", "the bodies"),
    (74, "paths", "crate::paths::root(x)", "crate::far::root(x)", "no unit compares"),
    (74, "paths", "crate::paths::root(x)", "crate::far::Roots::root(x)", "the bodies"),
    (75, "lib", "fn grown(self, _n: u64) -> Self { self }", "fn grown(self, _n: u64) -> Self { _n }", "the bodies"),
    (75, "lib", "{ if n > 1 { Side::Right } else { self } }", "{ self }", "the bodies"),
    (75, "paths", "fn grown(self, _n: u64) -> Self { self }", "fn grown(self, _n: u64) -> Self;", "0 items"),
    (75, "paths", "fn grown(self, _n: u64) -> Self { self }", "fn grown(self, _n: u32) -> Self { self }", "the types of the parameters"),
    (75, "paths", "fn grown(self, _n: u64) -> Self { self }", "fn grown(self) -> Self { self }", "the names of the parameters"),
    (75, "paths", "Self { n } }", "Self { n } fn grown(self, _n: u64) -> Self { self + 1 } }", "the bodies"),
    (75, "lib", "#[total] fn grown(self, _n: u64) -> Self { self }", "", "0 items"),
    (68, "paths", "const HALF_TURN", "mod core { } const HALF_TURN", "the constants are not"),
)

# With each of these changes of the Rattle text, a value of the type `Out` can have a method `all` (rule 67).
PATHS_METHODS = (
    ("pub struct Out", "trait Extra { fn all(&self, n: u64) -> bool; } pub struct Out"),
    ("pub struct Out", "impl One { fn all(&self, n: u64) -> bool { true } } pub struct Out"),
    ("pub struct Out", "impl Out { fn all(&self, n: u64) -> bool { true } } pub struct Out"),
    ("pub struct Out", "impl Iterator for Out {} pub struct Out"),
    ("pub struct Out", "impl Iterator for &mut Out {} pub struct Out"),
    ("pub struct Out", "impl core::iter::Iterator for One {} pub struct Out"),
    ("pub struct Out", "use other::Extra; pub struct Out"),
    ("type Target = One;", "type Target = Vec<u64>;"),
    ("type Target = One;", "type Target = [One; 2];"),
)

LATER_RUST = """
use scx_num::limits::try_filled;
use scx_num::tol::in_tol;
use crate::error::{EvalError, SolveError};
const STEPS: [f64; 3] = [0.5, -0.25, 1.5];
const LAST: f64 = STEPS[2] * 2.0;
const OP: &str = "later";
pub struct Span { pub lo: f64, pub hi: f64 }
#[derive(Clone, Copy, Default)]
pub struct Count { n: usize, done: bool }
impl Count { pub fn of() -> Count { Count::default() } pub fn count(&self, by: usize) -> usize { self.n + by } }
pub fn tall(c: &Count) -> usize { c.count(2) + Count::count(c, 3) }
pub trait Grid: Copy { fn scaled(self, k: f64) -> Self; fn twice(self) -> Self { self.scaled(2.0) } }
impl Grid for f64 { fn scaled(self, k: f64) -> Self { self * k } }
pub trait Elem: Copy { fn size(self) -> usize; }
#[derive(Clone, Copy, Default, PartialEq, PartialOrd)]
pub struct Zone { pub at: f64, pub ends: [f64; 2] }
impl Elem for Count { fn size(self) -> usize { self.n } }
pub trait Test { fn test(&self, a: f64, b: f64) -> bool; }
impl<F: Fn(f64, f64) -> bool> Test for F { fn test(&self, a: f64, b: f64) -> bool { self(a, b) } }
pub fn last(x: f64) -> f64 { x * LAST }
pub fn raised(summed: f64, x: f64) -> f64 { summed + x }
pub fn small(x: f64) -> bool { use scx_num::tol::{in_tol, is_zero}; in_tol(x, 0.5) && is_zero(x) }
pub fn near(x: f64) -> bool { scx_num::tol::in_tol(x, 0.25) }
pub fn adds(v: &[f64]) -> f64 { v.iter().sum() }
pub fn thrice(x: u64, v: [u64; 2]) -> impl Iterator<Item = u64> { core::iter::once(x).chain(v) }
pub fn asked(x: u64, f: impl Fn(u64) -> u64) -> u64 { f(f(x)) }
pub fn first_or(v: Option<f64>, k: f64) -> f64 { v.map_or_else(|| k, |x| x * k) }
pub fn six(x: usize) -> usize { const P: usize = 6; x + P }
pub fn bits(a: bool, b: bool) -> bool { Some(a | { b == a }) == Some(b) }
pub fn repeated(v: &[Vec<u64>]) -> u64 { let mut n = 0; for (&a, &b) in v.iter().flat_map(|l| l.iter().zip(l.iter().skip(1))) { if a == b { continue; } n = a; } n }
pub fn measured<T: Elem>(x: T) -> usize { x.size() }
pub fn positive(x: f64) -> Option<f64> { if x > 0.0 { Some(x * 2.0) } else { None } }
pub fn apart(a: &[f64], b: [f64; 2]) -> bool { a.iter().zip(b).any(|(&h, n)| h != n) }
pub fn mean(v: &[f64], n: u32) -> f64 { let mut s = 0.0; for x in v { s += *x; } s / v.len() as f64 + f64::from(n) }
pub fn cell(x: f64) -> Option<i64> { (x < LAST).then_some(x.floor() as i64) }
pub fn named(x: f64) -> i64 { let n = x.floor() as i64; n }
pub fn total(v: &[f64]) -> f64 { v.iter().sum::<f64>() }
pub fn all_small(v: &[[f64; 2]]) -> bool { v.iter().flatten().all(|x| *x < 1.0) }
pub fn first_big(v: &[f64]) -> Option<usize> { v.iter().enumerate().find(|(_, x)| **x > 1.0).map(|(n, _)| n) }
pub fn sizes(v: Option<Count>) -> Option<usize> { v.map(Elem::size) }
pub fn longest(v: impl Iterator<Item = u64>) -> u64 { let mut n = 0; for x in v { n = x.max(n); } n }
pub fn wave(x: f64) -> f64 { scx_num::fmath::cos(x) }
pub fn highest(v: impl IntoIterator<Item = f64>) -> f64 { let mut n = 0.0; for x in v { n = x.max(n); } n }
pub fn pairs<T: Copy>(v: &[T]) -> impl Iterator<Item = T> + '_ { v.iter().copied() }
pub fn run<E: EvalError>(r: Result<f64, E>) -> Result<f64, SolveError<E>> { r.map_err(SolveError::call(OP)) }
pub fn fails<E: EvalError>(e: E) -> SolveError<E> { SolveError::call(OP)(e) }
pub fn sought<E>(mut f: impl FnMut(f64) -> Result<(f64, f64), E>, x: f64) -> Result<f64, E> { solved(|t| f(t).map(|(v, _)| v), x) }
pub fn solved<E>(mut f: impl FnMut(f64) -> Result<f64, E>, x: f64) -> Result<f64, E> { f(x) }
pub fn tried<E>(mut f: impl FnMut(f64) -> Result<(f64, f64), E>, x: f64) -> Result<(f64, f64), E> { f(x) }
pub fn twice_tried<E>(mut f: impl FnMut(f64) -> Result<(f64, f64), E>, x: f64) -> Result<(f64, f64), E> { tried(&mut *f, x)?; f(x) }
pub struct Bag { list: Vec<f64> }
impl Bag { pub fn fits(&self) -> bool { self.list.iter().rev().all(|c| *c < 2.0) } }
pub fn both(x: f64, y: f64) -> bool { [x, y].iter().all(|c| *c > 3.0) }
pub fn far(x: f64, y: f64) -> f64 { scx_num::fmath::hypot(x, y) }
pub fn room(n: usize) -> Option<Vec<f64>> { try_filled(n, 0.0) }
pub fn each_of(n: usize, f: &(dyn Fn(usize) + Sync)) { for i in 0..n { f(i); } }
pub fn staged(y: &[f64; 2], h: f64) -> f64 {
    let stage = |x: f64, g: &dyn Fn(f64) -> f64| { g(x) + y[0] };
    let a = stage(h, &|t| t + h);
    stage(a, &|t| t * 2.0)
}
pub fn topped(y: &[u64; 2], h: u64) -> u64 {
    let top = |x: u64| { u64::max(x, y[0]) };
    let a: u64 = top(h);
    top(a + h)
}
pub fn checked(y: f64) -> Result<f64, u64> {
    let mut check = |x: f64| { if x < 0.0 { return Err(1); } Ok::<(), u64>(()) };
    check(y)?;
    Ok(y)
}
pub fn owing(v: &[f64; 2]) -> f64 {
    let mut debt = [0.0; 2];
    for (total, more) in debt.iter_mut().zip(v) { *total += more; }
    debt[0] + debt[1]
}
pub fn at_zero(f: impl Fn(u64) -> u64 + Sync) -> u64 { f(0) }
pub fn ordered(v: &mut [f64], x: f64) { let far = x * 2.0; let (a, b) = if far > x { (x, far) } else { (far, x) }; v.sort_by(f64::total_cmp); v[0] = a + b; let ends = [a, b]; v[1] = ends[0]; }
pub fn within<const N: usize>(v: [f64; N]) -> f64 { const { assert!(N <= 8, "at most 8") }; v[0] }
pub fn copied(v: &mut [f64], w: [f64; 2]) { for (a, b) in v.iter_mut().zip(w) { *a = b; } }
pub struct Held { list: Vec<f64> }
impl Held { pub fn count(&self) -> usize { self.list.len() } pub fn twice(self) -> usize { self.list.len() * 2 } }
pub fn doubly<G: Grid>(x: G) -> G { Grid::twice(x) }
pub fn chosen(x: f64) -> f64 { x }
pub fn doubled(x: u64) -> u64 { x * 3 }
pub fn summed(x: u64, [a, b]: [u64; 2]) -> u64 { x + x + a + b }
#[cfg(any(test, feature = "trace"))]
pub fn traced(x: u64) -> u64 { x + 1 }
"""
LATER_RATTLE = """
use core::marker::Unconditional;
use core::num::MaybeNan;
use core::num::casts::FloatCast;
use errors::limits::try_filled;
use errors::solve::{EvalError, SolveError};
use flat::Flat;
use ranges::{in_tol, is_zero};
type Real = MaybeNan<f64>;
const LAST: Real = 3.0;
const OP: &'static str = "later";
pub struct Span { pub lo: Real, pub hi: Real, ghost ordered: { specs.le lo hi }, }
#[derive(Clone, Copy, Default)]
pub struct Count { n: usize, done: bool }
impl Count { #[total] pub fn of() -> Count { Count::default() } #[total] pub fn count(&self, by: usize) -> usize { self.n + by } }
#[total] pub fn tall(c: &Count) -> usize { c.count(2) + Count::count(c, 3) }
pub trait Grid: Copy { fn scaled(self, k: Real) -> Self; fn twice(self) -> Self; }
#[derive(Clone, Copy)]
pub struct Zone { pub at: Real, pub ends: [Real; 2] }
impl Default for Zone { #[total] fn default() -> Self { Self { at: 0.0, ends: [0.0; 2] } } }
pub trait Elem<level l>: Copy where l >= 1, logic l { fn size(self) -> usize; fn weight(self) -> usize; }
impl<level l> Elem<l> for Count where l >= 1, logic l { #[total] fn size(self) -> usize { self.n } #[total] fn weight(self) -> usize { self.n } }
pub trait Test<level m> { ghost says: { Self → Type m } = { λ _. ⊤ }; fn test(&self, a: Real, b: Real) -> bool; }
impl<level m, F: Fn<m, (Real, Real), Output = bool> + Unconditional> Test<m> for F
{ ghost says = { λ it. F-Fn.post it }; #[total] fn test(&self, a: Real, b: Real) -> bool { self(a, b) } }
#[total]
pub fn raised(summed: Real, x: Real) -> Real { summed + x }
#[total]
pub fn last(x: Real) -> Real { x * LAST }
#[total]
pub fn small(x: Real) -> bool { in_tol(x, 0.5) && is_zero(x) }
#[total]
pub fn near(x: Real) -> bool { ranges::in_tol(x, 0.25) }
#[total]
pub fn adds(v: &[Real]) -> Real { v.iter().fold(-0.0, |s, &x| s + x) }
#[total]
pub fn thrice(x: u64, v: [u64; 2]) -> core::iter::Chain<core::iter::Once<u64>, core::array::IntoIter<u64, 2>>
    ensures { ⊤ }
{ core::iter::once(x).chain(v) }
#[total]
pub fn asked<F: Fn(u64) -> u64 + Drop + Unconditional>(x: u64, f: &F) -> u64 requires { (y : _) → F-Fn.pre f.now y } { f(f(x)) }
#[total]
pub fn first_or(v: Option<Real>, k: Real) -> Real { v.map_or_else(|| requires { ⊤ } { k }, |x| ensures { ⊤ } { x * k }) }
#[total]
pub fn six(x: usize) -> usize { const P: usize = 6; x + P }
#[total]
pub fn bits(a: bool, b: bool) -> bool { Some(a | { b == a }) == Some(b) }
#[total]
pub fn repeated(v: &[Vec<u64>]) -> u64 { let mut n = 0; for l in v { for (&a, &b) in l.iter().zip(l.iter().skip(1)) { if a == b { continue; } n = a; } } n }
#[total]
pub fn measured<level l, T: Elem<l>>(x: T) -> usize where l >= 1, logic l { x.size() }
#[total]
pub fn positive(x: Real) -> Option<Real> { if x > 0.0 { Some(x * 2.0) } else { None } }
#[total]
pub fn apart(a: &[Real], b: [Real; 2]) -> bool { a.iter().zip(b).any(|p| { let (&h, n) = p; h != n }) }
#[total]
pub fn mean(v: &[Real], n: u32) -> Real
{ let mut s: Real = 0.0; for x in v { s += *x; } s / <usize as FloatCast<Real>>::cast(v.len()) + FloatCast::<Real>::cast(n) }
#[total]
pub fn cell(x: Real) -> Option<i64> { (x < LAST).then_some(FloatCast::cast(x.floor())) }
#[total]
pub fn named(x: Real) -> i64 { let n: i64 = FloatCast::cast(x.floor()); n }
#[total]
pub fn total(v: &[Real]) -> Real { v.iter().fold(-0.0, |s, x| s + x) }
#[total]
pub fn all_small(v: &[[Real; 2]]) -> bool { v.iter().all(|r| r.iter().all(|x| *x < 1.0)) }
#[total]
pub fn first_big(v: &[Real]) -> Option<usize> { v.iter().enumerate().find(|(_, x)| **x > 1.0).map(|p| { let (n, _) = p; n }) }
#[total]
pub fn sizes(v: Option<Count>) -> Option<usize> { v.map(|e| Elem::size(e)) }
#[total]
pub fn longest<I: Iterator<Item = u64> + Drop>(v: I) -> u64 { let mut n = 0; for x in v { n = x.max(n); } n }
fn cos(x: Real) -> Real { MaybeNan::new(f64::from_bits(fmath_trig::cos(f64::from_bits(x.to_bits())).to_bits())) }
#[total]
pub fn wave(x: Real) -> Real { cos(x) }
#[total]
pub fn highest(v: [Real; 3]) -> Real { let mut n = 0.0; for x in v { n = x.max(n); } n }
#[total]
pub fn pairs<T: Copy + Drop + Unconditional>(v: &[T]) -> impl Iterator<Item = T> + Drop + '_ { v.iter().copied() }
fn call_failed<E: EvalError>(operation: &'static str, e: E) -> SolveError<E>
{ if e.passes_through() { SolveError::Eval(e) } else { SolveError::CallFailed { operation, cause: e } } }
#[total]
pub fn run<E: EvalError>(r: Result<Real, E>) -> Result<Real, SolveError<E>> { r.map_err(|e| call_failed(OP, e)) }
#[total]
pub fn fails<E: EvalError>(e: E) -> SolveError<E> { call_failed(OP, e) }
struct Values<'f, F> { f: &'f mut F }
impl<'f, E, F> FnMut<(Real,)> for Values<'f, F> where F: FnMut<(Real,), Output = Result<(Real, Real), E>> + Unconditional,
{ type Output = Result<Real, E>; #[partial] fn call_mut(&mut self, t: (Real,)) -> Result<Real, E> { (self.f)(t.0).map(|(v, _)| v) } }
#[partial]
pub fn sought<E, F: FnMut(Real) -> Result<(Real, Real), E>>(mut f: F, x: Real) -> Result<Real, E> { solved(Values { f: &mut *f }, x) }
#[partial]
pub fn solved<E, F: FnMut(Real) -> Result<Real, E>>(mut f: F, x: Real) -> Result<Real, E> { f(x) }
struct Lent<'f, F> { f: &'f mut F }
impl<'f, E, F> FnMut<(Real,)> for Lent<'f, F> where F: FnMut<(Real,), Output = Result<(Real, Real), E>> + Unconditional,
{ type Output = Result<(Real, Real), E>; #[partial] fn call_mut(&mut self, t: (Real,)) -> Result<(Real, Real), E> { (self.f)(t.0) } }
#[partial]
pub fn tried<E, F: FnMut(Real) -> Result<(Real, Real), E>>(mut f: F, x: Real) -> Result<(Real, Real), E> { f(x) }
#[partial]
pub fn twice_tried<E, F: FnMut(Real) -> Result<(Real, Real), E>>(mut f: F, x: Real) -> Result<(Real, Real), E> { tried(Lent { f: &mut *f }, x)?; f(x) }
pub struct Bag { list: Vec<Real> }
impl Bag { #[total] pub fn fits(&self) -> bool { self.list.iter().rev().all(|c: &Real| -> bool ensures { ⊤ } { *c < 2.0 }) } }
#[total]
pub fn both(x: Real, y: Real) -> bool { [x, y].iter().all(|c: &Real| -> bool { *c > 3.0 }) }
fn hypot(x: Real, y: Real) -> Real { Flat::new(x, y).length() }
#[total]
pub fn far(x: Real, y: Real) -> Real { hypot(x, y) }
#[total]
pub fn room(n: usize) -> Option<Vec<Real>> { try_filled::<Real>(n, 0.0) }
#[total]
fn stage<C>(y: &[Real; 2], x: Real, g: C) -> Real where C: Fn(Real) -> Real + Drop + Unconditional, { g(x) + y[0] }
#[total]
pub fn staged(y: &[Real; 2], h: Real) -> Real { let a = stage(y, h, |t| t + h); stage(y, a, |t| t * 2.0) }
#[total]
fn top(y: &[u64; 2], x: u64) -> u64 { u64::max(x, y[0]) }
#[total]
pub fn topped(y: &[u64; 2], h: u64) -> u64 { let a: u64 = top(y, h); top(y, a + h) }
#[total]
fn check(x: Real) -> Result<(), u64> { if x < 0.0 { return Err(1); } Ok(()) }
#[total]
pub fn checked(y: Real) -> Result<Real, u64> { check(y)?; Ok(y) }
#[total]
pub fn owing(v: &[Real; 2]) -> Real {
    let mut debt = [0.0; 2];
    for (total, more) in debt.iter_mut().zip(v) { *total += *more; }
    debt[0] + debt[1]
}
#[partial]
pub fn each_of(n: usize, f: &(dyn Fn(usize) + Unconditional + Drop + Sync)) { for i in 0..n { f(i); } }
#[partial]
pub fn at_zero<F: Fn<0>(u64) -> u64 + Sync + Drop>(f: F) -> u64 { f(0) }
#[partial]
pub fn ordered(v: &mut [Real], x: Real) { let far: Real = x * 2.0; let (a, b): (Real, Real) = if far > x { (x, far) } else { (far, x) }; v.sort_by(Real::total_cmp); v[0] = a + b; let ends: [Real; 2] = [a, b]; v[1] = ends[0]; }
#[partial]
pub fn within<const N: usize>(v: [Real; N]) -> Real { v[0] }
#[partial]
pub fn copied(v: &mut [Real], w: [Real; 2]) { let mut rest = w.into_iter(); for a in v.iter_mut() { let Some(b) = rest.next() else { break }; *a = b; } }
pub struct Held<L> { list: L }
impl<L> Held<L> { #[total] pub fn count(&self) -> usize { self.list.len() } #[total] pub fn twice(self) -> usize { 2 * self.list.len() } }
#[total]
pub fn doubly<G: Grid>(x: G) -> G { Grid::twice(x) }
#[total]
pub fn chosen(x: Real, y: Real) -> Real { x }
#[total]
fn doubled(x: u64) -> u64 { x + x }
#[partial]
pub fn summed(x: u64, p: [u64; 2]) -> u64 { doubled(x) + p[0] + p[1] }
#[total]
pub fn traced(x: u64) -> u64 { x + 1 }
"""
FLAT_RUST = """
pub struct Flat { x: f64, y: f64 }
impl Flat {
    pub fn new(x: f64, y: f64) -> Self { Self { x, y } }
    pub fn length(self) -> f64 { crate::fmath::hypot(self.x, self.y) }
}
"""
FLAT_RATTLE = """
use core::num::MaybeNan;
type Real = MaybeNan<f64>;
fn hypot(x: Real, y: Real) -> Real { MaybeNan::new(f64::from_bits(fmath_root::hypot(f64::from_bits(x.to_bits()), f64::from_bits(y.to_bits())).to_bits())) }
pub struct Flat { x: Real, y: Real }
impl Flat {
    #[total]
    pub fn new(x: Real, y: Real) -> Self { Self { x, y } }
    #[total]
    pub fn length(self) -> Real { hypot(self.x, self.y) }
}
"""
LENDER_RATTLE = """
pub fn try_filled<T: Clone + Drop>(len: usize, value: T) -> Option<Vec<T>> { None }
"""
LATER = Unit(
    name="later",
    generic=True,
    rust={"later": "crates/scx-algo/src/later.rs", "flat": "crates/scx-num/src/flat.rs"},
    rattle={"lib": "proofs/later/src/lib.rt", "plane": "proofs/flat/src/lib.rt"},
    vectors="flat",
    different={("lib", n): ("later", "this is an example") for n in ("summed", "Held::count", "Held::twice", "chosen")},
    signatures=(("lib", "Held::count"), ("lib", "Held::twice"), ("lib", "chosen")),
    unlike={("lib", "struct Held"): ("later", "this is an example")},
    helpers={
        ("lib", "fn doubled"): "`summed` calls it",
        ("lib", "signature Elem::weight"): "this is an example",
        ("lib", "fn <Count as Elem>::weight"): "this is an example",
    },
    lifted={
        ("later", "staged", "stage"): "fn stage<C>(y: &[f64; 2], x: f64, g: C) -> f64 where C: Fn(f64) -> f64",
        ("later", "topped", "top"): "fn top(y: &[u64; 2], x: u64) -> u64",
        ("later", "checked", "check"): "fn check(x: f64) -> Result<(), u64>",
    },
    others={"limits": "proofs/errors/src/limits.rt"},
    functions={("lib", n): "later" for n in ("Count::of", "Count::count", "tall", "raised", "doubly", "<Count as Elem>::size", "<F as Test>::test", "last", "small", "near", "adds", "thrice", "asked", "first_or", "six", "bits", "repeated", "measured", "positive", "apart", "mean", "cell", "named", "total", "all_small", "first_big", "sizes", "longest", "wave", "highest", "pairs", "run", "fails", "sought", "solved", "room", "traced", "tried", "twice_tried", "Bag::fits", "both", "far", "each_of", "at_zero", "staged", "stage", "topped", "top", "checked", "check", "owing", "ordered", "within", "copied")} | {("plane", n): "flat" for n in ("Flat::new", "Flat::length")},
    imports={"later": {"try_filled": "scx_num::limits", "in_tol": "scx_num::tol", "EvalError": "crate::error", "SolveError": "crate::error"}},
    fixed={
        ("lib", "cos"): "fn cos(x: Real) -> Real { MaybeNan::new(f64::from_bits(fmath_trig::cos(f64::from_bits(x.to_bits())).to_bits())) }",
        ("lib", "hypot"): "fn hypot(x: Real, y: Real) -> Real { Flat::new(x, y).length() }",
        ("plane", "hypot"): "fn hypot(x: Real, y: Real) -> Real"
        " { MaybeNan::new(f64::from_bits(fmath_root::hypot(f64::from_bits(x.to_bits()), f64::from_bits(y.to_bits())).to_bits())) }",
        ("lib", "call_failed"): "fn call_failed<E: EvalError>(operation: &'static str, e: E) -> SolveError<E>"
        " { if e.passes_through() { SolveError::Eval(e) } else { SolveError::CallFailed { operation, cause: e } } }",
    },
    heads={"plane": "use core::num::MaybeNan; type Real = MaybeNan<f64>; impl Flat {}", "lib": "use core::marker::Unconditional; use core::num::MaybeNan; use core::num::casts::FloatCast; use errors::limits::try_filled;"
    " use errors::solve::{EvalError, SolveError}; use flat::Flat; use ranges::{in_tol, is_zero}; type Real = MaybeNan<f64>; impl Count {} impl Bag {} impl<L> Held<L> {}"},
    closures={("lib", "Bag::fits"): ("all(|c: &Real| -> bool",), ("lib", "both"): ("all(|c: &Real| -> bool",)},
    structs={("plane", "Flat"): "flat", ("lib", "Bag"): "later", ("lib", "Span"): "later", ("lib", "Count"): "later", ("lib", "Zone"): "later"},
    defaulted={("lib", "Zone"): "later"},
    underived={("lib", "Zone"): ("Default", "PartialEq", "PartialOrd")},
    traits={("lib", "Grid"): ("later", ("scaled", "twice"), ("the body of twice",)), ("lib", "Elem"): ("later", ("size", "weight"), ()), ("lib", "Test"): ("later", ("test",), ())},
    impls={("lib", "<Count as Elem>"): ("later", ()), ("lib", "<F as Test>"): ("later", ())},
    left_out={"later": ("<f64 as Grid>",)},
    consts={("lib", "OP"): "later"},
    partial=(("lib", "sought"), ("lib", "solved"), *(("lib", n) for n in ("tried", "twice_tried", "each_of", "at_zero", "summed", "ordered", "within", "copied")), *(("lib", f"<{n}<'f, F> as FnMut<(f64,)>>::call_mut") for n in ("Values", "Lent"))),
    rattle_only={
        ("lib", "Values"): "struct Values<'f, F> { f: &'f mut F }",
        ("lib", "<Values<'f, F> as FnMut<(f64,)>>"): "impl<'f, E, F> FnMut<(f64,)> for Values<'f, F>"
        " where F: FnMut<(f64,), Output = Result<(f64, f64), E>> + Unconditional, { type Output = Result<f64, E>;"
        " fn call_mut(&mut self, t: (f64,)) -> Result<f64, E> { (self.f)(t.0).map(|(v, _)| { v }) } }",
        ("lib", "Lent"): "struct Lent<'f, F> { f: &'f mut F }",
        ("lib", "<Lent<'f, F> as FnMut<(f64,)>>"): "impl<'f, E, F> FnMut<(f64,)> for Lent<'f, F>"
        " where F: FnMut<(f64,), Output = Result<(f64, f64), E>> + Unconditional, { type Output = Result<(f64, f64), E>;"
        " fn call_mut(&mut self, t: (f64,)) -> Result<(f64, f64), E> { (self.f)(t.0) } }",
    },
    text={"later": LATER_RUST, "flat": FLAT_RUST, "lib": LATER_RATTLE, "plane": FLAT_RATTLE, "limits": LENDER_RATTLE},
)
LATER_FINE = (
    (6, "later", ("if x > 0.0 { Some(x * 2.0) } else { None }", "(x > 0.0).then(|| x * 2.0)")),
    (98, "lib", ("asked<F: Fn(u64) -> u64 + Drop + Unconditional>(x: u64, f: &F)", "asked(x: u64, f: impl Fn(u64) -> u64 + Drop)")),
    (81, "lib", ("|s, &x| s + x", "|s: Real, &x| s + x")),
    (102, "later", ("-> impl Iterator<Item = u64> {", "-> core::iter::Chain<core::iter::Once<u64>, core::array::IntoIter<u64, 2>> {")),
    (103, "lib", ("asked<F: Fn(u64) -> u64 + Drop + Unconditional>(x: u64, f: &F)", "asked(x: u64, f: impl Fn(u64) -> u64)")),
    (103, "later", ("asked(x: u64, f: impl Fn(u64) -> u64)", "asked<F: Fn(u64) -> u64>(x: u64, f: &F)")),
    (104, "later", ("|| k, |x| x * k", "|| { k }, |x| { x * k }")),
    (100, "later", ("let stage = |", "let mut stage = |")),
    (100, "*", ("let a: u64 = top(", "let a = top(")),
    (101, "lib", ("*total += *more;", "*total += more;")),
    (101, "later", ("*total += more;", "*total += *more;")),
    (76, "later", ("use scx_num::tol::{in_tol, is_zero}; in_tol(x, 0.5)", "use scx_num::tol::in_tol; use scx_num::tol::is_zero; in_tol(x, 0.5)")),
    (79, "later", ("f64::from(n)", "(n as f64)")),
    (79, "later", ("s / v.len() as f64", "s / (v.len() as f64)")),
    (79, "lib", ("then_some(FloatCast::cast(", "then_some(FloatCast::<i64>::cast(")),
    (79, "lib", ("let n: i64 = FloatCast", "let n = FloatCast")),
    (80, "lib", ("let mut s: Real = 0.0;", "let mut s = 0.0;")),
    (81, "later", (".sum::<f64>()", ".sum()")),
    (83, "lib", ("|e| Elem::size(e)", "|e| { Elem::size(e) }")),
    (84, "lib", ("|p| { let (n, _) = p; n }", "|(n, _)| n")),
    (89, "later", ("STEPS[2] * 2.0", "STEPS[0] * 6.0")),
    (90, "*", ("self.list.iter().rev().all(", "self.list.iter().all(")),
    (90, "*", ("[x, y].iter().all(", "[x, 1.0].iter().all(")),
    (94, "lib", ("Values { f: &mut *f }", "Values { f }")),
    (98, "lib", ("T: Copy + Drop + Unconditional", "T: Copy + Unconditional")),
    (98, "lib", ("Item = T> + Drop + '_", "Item = T> + '_")),
    (107, "*", ("v.sort_by(", "v.sort_unstable_by(")),
    (108, "later", ('const { assert!(N <= 8, "at most 8") };', "")),
    (109, "lib", ("let far: Real =", "let far =")),
    (109, "later", ("let far =", "let far: f64 =")),
    (109, "lib", ("let ends: [Real; 2] = [a, b];", "let ends = [a, b];")),
    (109, "*", ("= [a, b]; v[1]", "= if a > b { [a, b] } else { [b, a] }; v[1]")),
    (110, "lib", ("else { break }; *a = b;", "else { break; }; *a = b;")),
    (0, "*", ("pub struct Count { n: usize, done: bool }", "pub struct Count { n: usize, done: bool, summed: u64 }")),
    (111, "later", ("pub struct Count", "#[repr(align(32))] pub struct Count")),
)
LATER_WRONG = (
    (105, "*", "{ continue; } n = a; }", "{ break; } n = a; }", "repeated (later): the bodies"),
    (105, "later", "v.iter().flat_map(|l| l.iter()", "v.iter().rev().flat_map(|l| l.iter()", "repeated (later): the bodies"),
    (105, "lib", "for l in v {", "for l in v.iter().rev() {", "repeated (later): the bodies"),
    (105, "lib", "l.iter().zip(l.iter().skip(1))", "l.iter().zip(l.iter().skip(2))", "repeated (later): the bodies"),
    (105, "lib", "n = a; } } n }", "n = a; } n = 0; } n }", "repeated (later): the bodies"),
    (105, "*", "(v: &[Vec<u64>]) -> u64 { let mut n = 0;", "(v: &[Vec<u64>]) -> u64 { let v = v; let mut n = 0;", "repeated (later): the bodies"),
    (25, "lib", "measured<level l, T: Elem<l>>", "measured<level l, T: Elem<T>>", "measured (later)"),
    (25, "lib", "measured<level l, T: Elem<l>>(x: T)", "measured<level l, T: Elem<l>>(x: Elem<l>)", "measured (later)"),
    (25, "later", "measured<T: Elem>", "measured<T: Elem<u64>>", "measured (later)"),
    (6, "later", "if x > 0.0 { Some(x * 2.0) } else { None }", "(x > 0.0).then(|| x * 3.0)", "positive (later): the bodies"),
    (6, "later", "if x > 0.0 { Some(x * 2.0) } else { None }", "(x >= 0.0).then(|| x * 2.0)", "positive (later): the bodies"),
    (6, "later", "if x > 0.0 { Some(x * 2.0) } else { None }", "(x > 0.0).then(|| x * 2.0).or(None)", "positive (later): the bodies"),
    (84, "lib", "|p| { let (&h, n) = p; h != n }", "|p| { let (&h, n) = p; p.0 != n }", "apart (later): the bodies"),
    (84, "lib", "|p| { let (&h, n) = p; h != n }", "|p| { let (h, n) = p; h != n }", "apart (later): the bodies"),
    (98, "lib", "f: &F) -> u64 requires", "f: impl Copy + Drop) -> u64 requires", "asked (later)"),
    (79, "lib", "<usize as FloatCast<Real>>::cast(v.len())", "<other as FloatCast<Real>>::cast(v.len())", "the bodies"),
    (50, "lib", "const P: usize = 6;", "const P: usize = 7;", "six (later): the bodies"),
    (50, "lib", "const P: usize = 6;", "const P: u64 = 6;", "six (later): the bodies"),
    (50, "*", "six(x: usize) -> usize {", "six<P>(x: usize) -> usize {", "no rule covers"),
    (81, "lib", "|s, &x| s + x", "|s, &x| x + s", "adds (later): the bodies"),
    (81, "lib", "|s, &x| s + x", "|s, &x| s - x", "adds (later): the bodies"),
    (81, "lib", "-0.0, |s, &x|", "0.0, |s, &x|", "adds (later): the bodies"),
    (102, "later", "-> impl Iterator<Item = u64>", "-> impl Iterator<Item = u32>", "the types of the results"),
    (102, "later", "-> impl Iterator<Item = u64>", "-> impl DoubleEndedIterator<Item = u64>", "the types of the results"),
    (102, "lib", "core::iter::Once<u64>", "core::iter::Once<u32>", "the types of the results"),
    (102, "lib", "core::iter::Once<u64>", "core::iter::Repeat<u64>", "the types of the results"),
    (102, "lib", "core::iter::Once<u64>, core::array::IntoIter<u64, 2>>", "core::iter::Once<u64>>", "the types of the results"),
    (102, "*", "core::iter::once(x).chain(v) }", "core::iter::once(1).chain(v) }", "the types of the results"),
    (102, "*", "core::iter::once(x).chain(v) }", "core::iter::once(x.into()).chain(v) }", "the types of the results"),
    (103, "lib", "f: &F) -> u64 requires", "f: &mut F) -> u64 requires", "asked (later)"),
    (103, "lib", "asked<F: Fn(u64)", "asked<F: FnMut(u64)", "asked (later)"),
    (103, "*", "{ f(f(x)) }", "{ let g = f; g(x) }", "asked (later)"),
    (103, "lib", "asked<F: Fn(u64) -> u64", "asked<F: Fn(u64) -> u32", "asked (later)"),
    (103, "lib", "{ f(f(x)) }", "{ f(x) }", "asked (later): the bodies"),
    (104, "lib", "ensures { ⊤ } { x * k }", "ensures { ⊤ } { x; k }", "first_or (later): the bodies"),
    (104, "lib", "ensures { ⊤ } { x * k }", "ensures { ⊤ } { { x } * k }", "first_or (later): the bodies"),
    (104, "lib", "a | { b == a }", "a | b == a", "bits (later): the bodies"),
    (104, "lib", "requires { ⊤ } { k }", "requires { ⊤ } { -k }", "first_or (later): the bodies"),
    (76, "later", "use scx_num::tol::{in_tol, is_zero};", "use scx_num::tol::{in_tol, is_zero_squared as is_zero};", "an import that no rule covers"),
    (76, "later", "use scx_num::tol::{in_tol, is_zero};", "use scx_num::tol::*;", "an import that no rule covers"),
    (76, "later", "use scx_num::tol::{in_tol, is_zero};", "use scx_num::tol::in_tol; use scx_num::other::is_zero;", "`is_zero`"),
    (76, "later", "is_zero}; in_tol(x, 0.5)", "is_zero}; let is_zero = near; in_tol(x, 0.5)", "another meaning"),
    (76, "later", "use scx_num::tol::{in_tol, is_zero}; in_tol(x, 0.5)", "in_tol(x, 0.5)", "`is_zero`"),
    (77, "lib", "ranges::in_tol(x, 0.25)", "errors::in_tol(x, 0.25)", "errors::in_tol in Rattle"),
    (77, "lib", "ranges::in_tol(x, 0.25)", "ranges::is_zero(x, 0.25)", "the bodies"),
    (77, "later", "scx_num::tol::in_tol(x, 0.25)", "crate::tol::in_tol(x, 0.25)", "`in_tol`"),
    (77, "later", "scx_num::tol::in_tol(x, 0.25)", "scx_base::tol::in_tol(x, 0.25)", "`in_tol`"),
    (77, "lib", "pub fn near", "mod ranges { } pub fn near", "later::ranges::in_tol in Rattle"),
    (78, "lib", "ghost ordered: { specs.le lo hi }", "ordered: bool", "the types are not"),
    (78, "later", "pub hi: f64 }", "pub hi: f64, ghost ordered: { u64 } }", "the types are not"),
    (78, "lib", "ghost ordered: { specs.le lo hi }", "ghost ordered: u64", "a `ghost` field"),
    (79, "lib", "<usize as FloatCast<Real>>::cast(v.len())", "<usize as FloatCast<Real>>::cast(v.len() + 1)", "the bodies"),
    (79, "lib", "FloatCast::<Real>::cast(n)", "FloatCast::<f32>::cast(n)", "the bodies"),
    (79, "lib", "FloatCast::<Real>::cast(n)", "FloatCast::<Real>::cast(5)", "the bodies"),
    (79, "lib", "s / <usize as FloatCast<Real>>::cast(v.len()) + FloatCast::<Real>::cast(n)", "s / (<usize as FloatCast<Real>>::cast(v.len()) + FloatCast::<Real>::cast(n))", "the bodies"),
    (79, "later", "f64::from(n)", "f64::from(5)", "the bodies"),
    (79, "lib", "FloatCast::<Real>::cast(n)", "FloatCast::cast(n)", "the bodies"),
    (79, "lib", "then_some(FloatCast::cast(x.floor()))", "then_some(FloatCast::cast(x.ceil()))", "the bodies"),
    (79, "lib", "let n: i64 = FloatCast", "let n: i32 = FloatCast", "the bodies"),
    (79, "*", "(x < LAST).then_some(", "(x < 1.0).then_some(", "the bodies"),
    (79, "later", "f64::from(n)", "f32::from(n)", "the bodies"),
    (79, "later", "f64::from(n)", "n.pow(2) as f64", "the bodies"),
    (79, "later", "v.len() as f64", "(v.len() as f32)", "the bodies"),
    (80, "lib", "let mut s: Real = 0.0;", "let mut s: Real = 0.5;", "the bodies"),
    (80, "lib", "let mut s: Real = 0.0;", "let mut s: f32 = 0.0;", "the bodies"),
    (80, "lib", "let mut s: Real = 0.0;", "let mut s: [Real; 2] = 0.0;", "the bodies"),
    (80, "later", "pub fn total", "pub fn less(x: f32) -> f32 { x } pub fn total", "the bodies"),
    (81, "lib", "fold(-0.0, |s, x|", "fold(0.0, |s, x|", "the bodies"),
    (81, "lib", "|s, x| s + x", "|s, x| x + s", "the bodies"),
    (81, "lib", "|s, x| s + x", "|s, x| s - x", "the bodies"),
    (81, "later", ".sum::<f64>()", ".sum::<f32>()", "the bodies"),
    (81, "later", ".sum::<f64>()", ".product::<f64>()", "the bodies"),
    (82, "lib", "r.iter().all(|x| *x < 1.0)", "r.iter().any(|x| *x < 1.0)", "the bodies"),
    (82, "lib", "r.iter().all(|x| *x < 1.0)", "r.iter().all(|x| *x < r[0])", "the bodies"),
    (82, "lib", "r.iter().all(|x| *x < 1.0)", "r.iter().rev().all(|x| *x < 1.0)", "the bodies"),
    (82, "later", ".flatten().all(", ".flatten().any(", "the bodies"),
    (83, "lib", "|e| Elem::size(e)", "|e| Elem::size(e) + 1", "the bodies"),
    (83, "lib", "|e| Elem::size(e)", "|e| Elem::size(&e)", "the bodies"),
    (83, "lib", "|e| Elem::size(e)", "|_e| Elem::size(e)", "the bodies"),
    (84, "lib", "let (n, _) = p; n", "let (_, n) = p; n", "the bodies"),
    (84, "lib", "let (n, _) = p; n", "let (n, _) = p; p.0", "the bodies"),
    (84, "lib", "let (n, _) = p; n", "let (n, _) = q; n", "the bodies"),
    (85, "lib", "longest<I: Iterator<Item = u64> + Drop>(v: I)", "longest<I: Iterator<Item = u32> + Drop>(v: I)", "the types of the parameters"),
    (85, "lib", "longest<I: Iterator<Item = u64> + Drop>(v: I)", "longest<I: DoubleEndedIterator<Item = u64> + Drop>(v: I)", "the type parameters"),
    (85, "lib", "longest<I: Iterator<Item = u64> + Drop>(v: I) -> u64 {", "longest<I: Iterator<Item = u64> + Drop>(v: I) -> u64 { let w: Option<I> = None;", "the type parameters"),
    (86, "lib", "fmath_trig::cos(f64", "fmath_trig::sin(f64", "the text must be the one"),
    (86, "later", "scx_num::fmath::cos(x)", "scx_num::fmath::sin(x)", "the bodies"),
    (86, "later", "scx_num::fmath::cos(x)", "x.cos()", "the bodies"),
    (86, "later", "scx_num::fmath::hypot(x, y)", "scx_num::fmath::hypot(y, x)", "the bodies"),
    (86, "lib", "Flat::new(x, y).length()", "Flat::new(y, x).length()", "the text must be the one"),
    (86, "flat", "Self { x, y }", "Self { x: y, y: x }", "the bodies"),
    (86, "flat", "crate::fmath::hypot(self.x, self.y)", "crate::fmath::hypot(self.y, self.x)", "the bodies"),
    (87, "lib", "highest(v: [Real; 3])", "highest(v: [u64; 3])", "the types of the parameters"),
    (87, "lib", "highest(v: [Real; 3])", "highest(v: &[Real])", "the types of the parameters"),
    (87, "later", "highest(v: impl IntoIterator<Item = f64>)", "highest(v: impl Iterator<Item = f64>)", "the types of the parameters"),
    (88, "later", "fn twice(self) -> Self { self.scaled(2.0) }", "fn twice(self) -> Self;", "the body of twice"),
    (88, "lib", "fn twice(self) -> Self;", "", "twice"),
    (89, "later", "[0.5, -0.25, 1.5]", "[0.5, 1.5, -0.25]", "the bodies"),
    (89, "later", "[0.5, -0.25, 1.5]", "[0.5, 1.5]", "does not have 3 values"),
    (89, "later", "STEPS[2]", "STEPS[3]", "not understood"),
    (89, "later", "[0.5, -0.25, 1.5]", "[0.5, -0.25, LAST]", "uses itself"),
    (90, "lib", "|c: &Real| -> bool ensures { ⊤ } { *c < 2.0 }", "|c: &f32| -> bool ensures { ⊤ } { *c < 2.0 }", "`closures` in `units.py`"),
    (90, "lib", "|c: &Real| -> bool ensures { ⊤ } { *c < 2.0 }", "|c: &Real| -> bool ensures { ⊤ } { *c <= 2.0 }", "the bodies"),
    (90, "*", "self.list.iter().rev().all(", "self.list.iter().map(Into::into).all(", "shows what"),
    (90, "*", "[x, y].iter().all(", "[1, 2].iter().all(", "shows what"),
    (90, "*", "[x, y].iter().all(", "[x, near(x)].iter().all(", "shows what"),
    (91, "lib", "#[derive(Clone, Copy, Default)]", "#[derive(Clone, Copy)]", "no unit compares"),
    (91, "lib", "impl Count {", "impl Default for Count { #[total] fn default() -> Count { Count { n: 1, done: false } } } impl Count {", "is not compared with anything"),
    (91, "*", "done: bool }", "done: Span }", "no unit compares"),
    (92, "lib", "pub trait Elem<level l>: Copy where l >= 1, logic l {", "pub trait Elem<level l>: Clone where l >= 1, logic l {", "the heads"),
    (92, "lib", "pub trait Elem<level l>: Copy where l >= 1, logic l {", "pub trait Elem<level l>: Copy where l >= 1, logic l, Self: Sized {", "the heads"),
    (34, "later", "Default, PartialEq, PartialOrd)]", "Default, PartialEq, Eq, PartialOrd)]", "`underived` in `units.py`"),
    (0, "lib", "= { λ _. ⊤ };", "= 3;", "does not end with `;`"),
    (0, "*", "Grid::twice(x)", "Held::twice(x)", "no unit compares the two"),
    (0, "*", "raised(summed: ", "raised(other: ", "no unit compares the two"),
    (0, "*", "{ summed + x }", "{ self::summed + x }", "no unit compares the two"),
    (0, "*", "{ x * LAST }", "{ let weight = x; weight * LAST }", "only in Rattle"),
    (0, "lib", "fn weight(self) -> usize; }", "fn weight(self) -> usize; fn height(self) -> usize; }", "Rust does not have"),
    (58, "lib", "at: 0.0, ends", "at: 1.0, ends", "the text must be the one"),
    (58, "lib", "ends: [0.0; 2] }", "ends: [0.0, 1.0] }", "the text must be the one"),
    (58, "later", "pub at: f64,", "pub at: Later,", "a field that no rule covers"),
    (92, "lib", "impl<level l> Elem<l> for Count", "impl<level l> Elem<l> for Span", "0 items"),
    (92, "lib", "pub trait Elem<level l>: Copy", "pub trait Elem<level l, level m>: Copy", "the level of a trait"),
    (92, "lib", "impl<level l> Elem<l> for Count", "impl<, level l> Elem<l> for Count", "the level of a trait"),
    (93, "lib", "run<E: EvalError>(r: Result<Real, E>) -> Result<Real, SolveError<E>> { r.map_err(|e| call_failed(OP, e)) }", "run<E: EvalError>(r: Result<Real, E>) -> Result<Real, SolveError<E>> { r.map_err(|e| call_failed(e, OP)) }", "the bodies"),
    (93, "later", "r.map_err(SolveError::call(OP))", "r.map_err(SolveError::Eval)", "the bodies"),
    (93, "later", "SolveError::call(OP)(e)", "SolveError::call(\"other\")(e)", "the bodies"),
    (93, "lib", "if e.passes_through() {", "if !e.passes_through() {", "the text must be the one"),
    (94, "lib", "(self.f)(t.0).map(|(v, _)| v)", "(self.f)(t.0).map(|(_, v)| v)", "the text must be the one"),
    (94, "later", "f(t).map(|(v, _)| v)", "f(t).map(|(_, v)| v)", "the bodies"),
    (94, "later", "f(t).map(|(v, _)| v)", "f(-t).map(|(v, _)| v)", "the bodies"),
    (94, "later", "tried(&mut *f, x)", "tried(f, x)", "the bodies"),
    (94, "lib", "{ (self.f)(t.0) }", "{ (self.f)(-t.0) }", "the text must be the one"),
    (94, "lib", "Values { f: &mut *f }", "Values { f: &mut *g }", "the bodies"),
    (95, "lib", "(Real, Real), Output = bool>", "(Real, Real), Output = u64>", "the heads"),
    (95, "lib", "F: Fn<m, (Real, Real)", "F: FnMut<m, (Real, Real)", "the heads"),
    (95, "lib", "(Real, Real), Output = bool>", "(Real,), Output = bool>", "the heads"),
    (96, "later", "any(test, feature = \"trace\")", "any(test, unix)", "an attribute"),
    (96, "later", "any(test, feature = \"trace\")", "test", "0 items"),
    (96, "later", "pub fn room", "pub fn uses(x: u64) -> u64 { traced(x) } pub fn room", "an attribute"),
    (97, "lib", "try_filled::<Real>(n, 0.0)", "try_filled::<Real>(n, 0.5)", "the bodies"),
    (97, "lib", "try_filled::<Real>(n, 0.0)", "try_filled::<f32>(n, 0.0)", "the bodies"),
    (97, "limits", "try_filled<T: Clone + Drop>(len: usize, value: T)", "try_filled<T: Clone + Drop>(len: usize, value: Real)", "the bodies"),
    (98, "lib", "T: Copy + Drop + Unconditional", "T: Clone + Drop + Unconditional", "the type parameters"),
    (98, "lib", "T: Copy + Drop + Unconditional", "T: Unconditional + Copy", "a place that no rule covers"),
    (98, "lib", "Item = T> + Drop + '_", "Item = T> + Clone + '_", "the types of the results"),
    (99, "lib", "dyn Fn(usize) + Unconditional + Drop + Sync", "dyn Fn(usize) + Unconditional + Drop", "the types of the parameters"),
    (99, "lib", "dyn Fn(usize) + Unconditional + Drop + Sync", "dyn FnMut(usize) + Unconditional + Drop + Sync", "the types of the parameters"),
    (99, "lib", "dyn Fn(usize) + Unconditional + Drop + Sync", "dyn Fn(usize) + Drop + Sync", "a place that no rule covers"),
    (99, "lib", "Fn<0>(u64)", "Fn<1>(u64)", "the type parameters"),
    (99, "lib", "u64 + Sync + Drop>(f: F)", "u64 + Copy + Drop>(f: F)", "the type parameters"),
    (99, "later", "u64 + Sync) -> u64 { f(0) }", "u64 + Send) -> u64 { f(0) }", "the types of the parameters"),
    (100, "later", "{ g(x) + y[0] };", "{ g(x) + y[0] + h };", "it reads h"),
    (100, "later", "{ u64::max(x, y[0]) };", "{ u64::max(x, a) };", "it reads a"),
    (100, "later", "{ u64::max(x, y[0]) };", "{ a::max(x, y[0] + a) };", "it reads a"),  # Only the first `a` is a path.
    (100, "later", "{ u64::max(x, y[0]) };", "{ u64::max(x, y[0]) + h };", "it reads h"),
    (100, "later", "let a: u64 = top(h);", "let y = &[h, h]; let a: u64 = top(h);", "binds a name that it reads"),
    (100, "lib", "{ u64::max(x, y[0]) }", "{ u64::min(x, y[0]) }", "top (later): the bodies"),
    (100, "later", "let a = stage(h,", "let y = &[1.0, 2.0]; let a = stage(h,", "binds a name that it reads"),
    (100, "later", "let a = stage(h,", "for y in [1.0, 2.0] { stage(y, &|t| t); } let a = stage(h,", "binds a name that it reads"),
    (100, "later", "stage(a, &|t| t * 2.0)", "[1.0].iter().map(|y| stage(*y, &|t| t)).sum()", "and has a call of it"),
    (100, "later", "stage(a, &|t| t * 2.0)", "match a { y => stage(y, &|t| t * 2.0) }", "binds a name that it reads"),
    (100, "later", "|x: f64, g: &dyn", "|x: f32, g: &dyn", "the type of `x`"),
    (100, "later", "|x: f64, g: &dyn", "|z: f64, g: &dyn", "the names of the parameters"),
    (100, "later", "Fn(f64) -> f64| {", "Fn(f64) -> f32| {", "the type of `g`"),
    (100, "later", "Fn(f64) -> f64| {", "FnMut(f64) -> f64| {", "the type of `g`"),
    (100, "later", "{ g(x) + y[0] };", "{ let k = g; k(x) + y[0] };", "does not only call `g`"),
    (100, "later", "&|t| t + h", "&f64::abs", "does not give it"),
    (100, "later", "let a = stage(h, &|t| t + h);", "let b = &stage; let a = b(h, &|t| t + h);", "not a call"),
    (100, "later", "let a = stage(h, &|t| t + h);", "let stage = |x: f64, g: &dyn Fn(f64) -> f64| { x }; let a = stage(h, &|t| t + h);", "one `let` with it"),
    (100, "later", "let stage = |", "let stage = move |", "one `let` with it"),
    (100, "later", "y: &[f64; 2], h: f64", "mut y: &[f64; 2], h: f64", "a first parameter"),
    (100, "later", "Ok::<(), u64>", "Ok::<(), u32>", "not its result"),
    (100, "later", "return Err(1);", "return Err(2);", "check (later): the bodies"),
    (100, "lib", "stage(y, h, |t|", "stage(y, y[0], |t|", "staged (later): the bodies"),
    (100, "lib", "{ g(x) + y[0] }", "{ g(x) + y[1] }", "stage (later): the bodies"),
    (100, "lib", "check(y)?; Ok(y)", "Ok(y)", "checked (later): the bodies"),
    (101, "later", "*total += more;", "*total -= more;", "the bodies"),
    (101, "later", "*total += more;", "let more = &1.0; *total += more;", "the bodies"),
    (101, "later", "let mut debt = [0.0; 2];", "let mut debt = [0; 2];", "the bodies"),
    (101, "later", "let mut debt = [0.0; 2];", "let mut debt = [0.0f32; 2];", "not known"),
    (101, "lib", "*total += *more;", "*more += *total;", "the bodies"),
    (107, "lib", "v.sort_by(Real::total_cmp)", "v.sort_by(Real::partial_cmp)", "the bodies"),
    (107, "lib", "v.sort_by(Real::total_cmp)", "v.sort_by_key(Real::total_cmp)", "the bodies"),
    (108, "lib", "{ v[0] }", "{ const { assert!(N <= 8) }; v[0] }", "a constant that no rule covers"),
    (108, "later", 'assert!(N <= 8, "at most 8") };', "assert!(N <= 8); v[1] };", "a constant that no rule covers"),
    (109, "lib", "let far: Real =", "let far: usize =", "the bodies"),
    (109, "lib", "let (a, b): (Real, Real) =", "let (a, b): (Real Real) =", "the bodies"),
    (109, "lib", "let (a, b): (Real, Real) =", "let (a, b): (Real, Real, Real) =", "the bodies"),
    (109, "lib", "let ends: [Real; 2] =", "let ends: [Real; 3] =", "the bodies"),
    (109, "lib", "let ends: [Real; 2] =", "let ends: [Real 2] =", "the bodies"),
    (109, "*", "= [a, b]; v[1]", "= if a > b { [a, b] } else { [b] }; v[1]", "the bodies"),
    (109, "*", "= [a, b]; v[1]", "= v.first_chunk().copied().unwrap(); v[1]", "the bodies"),
    (0, "*", "{ c.count(2) +", "{ c.n.count() +", "`count` can be `Held::count`"),
    (0, "*", "{ c.count(2) +", "{ let c = near(1.0); c.count() +", "`count` can be `Held::count`"),
    (0, "*", "{ c.count(2) +", "{ let t = summed; c.count(2) +", "`summed` is"),
    (0, "*", "Count::count(c, 3)", "Held::count(c)", "`Held::count` is"),
    (0, "*", "Count::count(c, 3)", "Later::count(c, 3)", "`count` can be `Held::count`"),
    (111, "later", "pub struct Count", "#[repr(packed(32))] pub struct Count", "an attribute that no rule covers"),
    (111, "lib", "pub struct Count", "#[repr(align(32))] pub struct Count", "an attribute that no rule covers"),
    (110, "lib", "for a in v.iter_mut() { let Some(b)", "for b in v.iter_mut() { let Some(a)", "the bodies"),
    (110, "lib", "else { break }; *a = b;", "else { continue }; *a = b;", "the bodies"),
    (110, "lib", "else { break }; *a = b;", "else { break }; rest.next(); *a = b;", "the bodies"),
    (110, "lib", "let mut rest = w.into_iter();", "let mut rest = w.into_iter().rev();", "the bodies"),
    (109, "*", "x * 2.0; let", "x.into(); let", "the bodies"),
    (0, "later", "pub struct Held { list: Vec<f64> }", "pub struct Held<L> { list: L }", "must not be in `unlike`"),
    (0, "later", "pub fn chosen(x: f64)", "pub fn chosen(x: f64, y: f64)", "must not be in `signatures`"),
    (0, "lib", "p: [u64; 2]", "p: [u32; 2]", "the signatures"),
    (0, "*", "pub struct Bag { list: ", "pub struct Bag { held: Held, list: ", "no unit compares"),
    (0, "*", "{ x + 1 }", "{ doubled(x) }", "no unit compares"),
    (0, "*", "{ x + 1 }", "{ summed(x, [1, 2]) }", "no unit compares"),
    (0, "lib", "fn doubled(x: u64)", "fn halved(x: u64)", "is not compared with anything"),
    (0, "lib", "#[total]\nfn doubled(x: u64)", "unsafe impl Send for Bag {} #[total] fn doubled(x: u64)", "is not compared with anything"),
    (0, "lib", "p: [u64; 2]", "p: [u64; 3]", "the signatures"),
    (0, "lib", "{ doubled(x) + p[0] + p[1] }", "{ let [a, b] = p; x + x + a + b }", "the two texts agree"),
)


NEXT_RUST = """
use core::sync::atomic::{AtomicBool, Ordering};
#[derive(Default)]
pub struct Flag { set: AtomicBool }
impl Flag {
    pub fn raise(&self) { self.set.store(true, Ordering::Relaxed); }
    pub fn raised(&self) -> bool { self.set.load(Ordering::Relaxed) }
}
pub fn least(x: f64) -> f64 { x + f64::MIN_POSITIVE }
pub fn rising(mut pairs: impl Iterator<Item = (f64, f64)>) -> bool { pairs.all(|(p, q)| p < q) }
pub fn top(pairs: impl Iterator<Item = (u64, u64)> + Clone) -> Option<(u64, u64)> { pairs.clone().max_by(|(p, _), (q, _)| p.cmp(q)) }
pub fn tries(ask: impl Fn(f64) -> bool, x: f64) -> bool { ask(x) }
pub fn largest(m: &[[f64; 3]; 3]) -> f64 { m.iter().flatten().fold(0.0, |b, v| b.max(v.abs())) }
pub fn first(m: &[[f64; 3]; 3]) -> f64 { let head = |c: &[f64; 3]| c[0] * 2.0; head(&m[0]) }
pub fn cube(x: f64) -> f64 { scx_num::fmath::powi(x, 3) }
"""
NEXT_RATTLE = """
use core::clone::ExactClone;
use core::marker::Owns;
use core::sync::atomic::{AtomicBool, Ordering};
pub struct Flag { set: AtomicBool }
unsafe impl Owns for Flag { ghost Value = { specs.FlagName }; ghost decode = { \u03bb _. specs.flag_of }; }
impl Default for Flag { #[total] fn default() -> Self { Self { set: AtomicBool::new(false) } } }
impl Flag {
    #[total]
    pub fn raise(&self)
        ensures* { specs.WasSet self.now }
    { self.set.store(true, Ordering::Relaxed); }
    #[total]
    pub fn raised(&self) -> bool ensures* { specs.WasSetIf result self.now } { self.set.load(Ordering::Relaxed) }
}
const LEAST: Real = MaybeNan::new(f64::MIN_POSITIVE);
#[total]
pub fn least(x: Real) -> Real { x + LEAST }
#[total]
pub fn rising(mut pairs: impl Iterator<Item = (Real, Real)> + Drop) -> bool {
    pairs.all(|pair| total_if { \u22a4 } { let (p, q) = pair; p < q })
}
#[total]
pub fn top(pairs: impl Iterator<Item = (u64, u64)> + Clone + ExactClone + Drop) -> Option<(u64, u64)> {
    pairs.clone().max_by(|a, b| { let (p, _) = a; let (q, _) = b; p.cmp(q) })
}
#[total]
pub fn tries(ask: impl Fn(Real) -> bool + Unconditional + Drop, x: Real) -> bool { ask(x) }
#[total]
pub fn largest(m: &[[Real; 3]; 3]) -> Real {
    m.iter().fold(ZERO, |b: Real, row| -> Real ensures { \u22a4 } { row.iter().fold(b, |b: Real, v| b.max(v.abs())) })
}
const ZERO: Real = 0.0;
#[total]
pub fn first(m: &[[Real; 3]; 3]) -> Real { let head = |c: &[Real; 3]| -> Real ensures { \u22a4 } { c[0] * 2.0 }; head(&m[0]) }
#[total]
pub fn cube(x: Real) -> Real { powi(x, 3) }
#[total]
fn powi(x: Real, n: i32) -> Real { MaybeNan::new(f64::from_bits(fmath_powi::powi(f64::from_bits(x.to_bits()), n).to_bits())) }
"""
NEXT = Unit(
    name="next",
    generic=True,
    rust={"next": "crates/scx-algo/src/next.rs"},
    rattle={"lib": "proofs/next/src/lib.rt"},
    functions={("lib", n): "next" for n in ("Flag::raise", "Flag::raised", "least", "rising", "top", "tries", "largest", "first", "cube")},
    imports={"next": {"AtomicBool": "core::sync::atomic", "Ordering": "core::sync::atomic"}},
    fixed={
        ("lib", "powi"): "fn powi(x: Real, n: i32) -> Real"
        " { MaybeNan::new(f64::from_bits(fmath_powi::powi(f64::from_bits(x.to_bits()), n).to_bits())) }",
    },
    closures={("lib", "largest"): ("fold(|b: Real, row| -> Real",), ("lib", "first"): ("head = |c: &[Real; 3]| -> Real",)},
    heads={"lib": "use core::clone::ExactClone; use core::marker::Owns; use core::sync::atomic::{AtomicBool, Ordering}; impl Flag {}"},
    structs={("lib", "Flag"): "next"},
    defaulted={("lib", "Flag"): "next"},
    helpers={("lib", "impl for <Flag as Owns>"): "an `unsafe impl`, which no proof checks"},
    text={"next": NEXT_RUST, "lib": NEXT_RATTLE},
)
NEXT_FINE = (
    (22, "lib", ("MaybeNan::new(f64::MIN_POSITIVE)", "2.2250738585072014e-308")),
    (112, "lib", ("ensures* { specs.WasSet self.now }", "ensures { \u22a4 } ensures* { specs.WasSet self.now }")),
    (26, "lib", ("+ Unconditional + Drop, x", "+ Drop, x")),
    (84, "next", ("|(p, _), (q, _)| p.cmp(q)", "|(p, _), (q, _)| { p.cmp(q) }")),
    (114, "lib", ("+ Clone + ExactClone + Drop", "+ Clone + Drop")),
    (114, "lib", ("+ Clone + ExactClone + Drop", "+ Clone + ExactClone")),
    (115, "lib", ("fold(b, |b: Real, v|", "fold(b, |b, v|")),
)
NEXT_WRONG = (
    (26, "lib", "+ Unconditional + Drop, x", "+ Unconditional + Copy, x", "in a place that no rule covers"),
    (35, "lib", "{ c[0] * 2.0 }", "{ c[1] * 2.0 }", "the bodies"),
    (35, "lib", "{ c[0] * 2.0 }", "{ c[0] * 2 as Real }", "that `2` can depend on"),
    (84, "lib", "let (p, _) = a; let (q, _) = b;", "let (p, _) = b; let (q, _) = a;", "the bodies"),
    (84, "lib", "let (p, _) = a; let (q, _) = b;", "let (_, p) = a; let (q, _) = b;", "the bodies"),
    (84, "lib", "let (p, _) = a; let (q, _) = b; p.cmp(q)", "let (p, _) = a; let (q, _) = b; a.cmp(b)", "the bodies"),
    (84, "lib", "let (p, _) = a; let (q, _) = b; p.cmp(q)", "let (b, _) = a; let (q, _) = b; b.cmp(q)", "the bodies"),
    (86, "lib", ".to_bits()), n)", ".to_bits()), 2)", "the text must be the one"),
    (86, "next", "powi(x, 3)", "powi(x, 2)", "the bodies"),
    (114, "lib", "+ Clone + ExactClone + Drop", "+ ExactClone + Drop", "in a place that no rule covers"),
    (114, "next", "impl Iterator<Item = (u64, u64)> + Clone", "impl Iterator<Item = (u64, u64)> + Copy", "the types of the parameters"),
    (114, "next", "impl Iterator<Item = (u64, u64)> + Clone", "impl Iterator<Item = (u64, u64)>", "the types of the parameters"),
    (114, "lib", "use core::clone::ExactClone;", "use other::ExactClone;", "is not the one of `core`"),
    (115, "lib", "const ZERO: Real = 0.0;", "const ZERO: Real = 1.0;", "the bodies"),
    (115, "lib", "row.iter().fold(b, |b: Real, v|", "row.iter().fold(ZERO, |b: Real, v|", "the bodies"),
    (115, "lib", "row.iter().fold(b, |b: Real, v|", "m[0].iter().fold(b, |b: Real, v|", "the bodies"),
    (115, "lib", "b.max(v.abs()))", "b.max(row[0]))", "the bodies"),
    (115, "next", "pub fn cube(", "const SMALL: f32 = 0.0; pub fn cube(", "the bodies"),
    (22, "lib", "f64::MIN_POSITIVE", "f64::MIN", "the bodies"),
    (22, "lib", "f64::MIN_POSITIVE", "f64::from_bits(1)", "the bodies"),
    (22, "next", "x + f64::MIN_POSITIVE", "x + f64::EPSILON", "the bodies"),
    (58, "lib", "AtomicBool::new(false)", "AtomicBool::new(true)", "the text must be the one"),
    (58, "lib", "set: AtomicBool::new(false)", "set: AtomicBool::default()", "the text must be the one"),
    (58, "*", "use core::sync::atomic::{AtomicBool, Ordering};", "use core::sync::atomic::Ordering; use crate::flag::AtomicBool;", "which no unit has in `imports`"),
    (58, "next", "#[derive(Default)]", "", "does not derive `Default`"),
    (112, "lib", "ensures* { specs.WasSet self.now }", "requires* { specs.WasSet self.now }", "no rule covers"),
    (112, "lib", "ensures* { specs.WasSet self.now }", "ensures** { specs.WasSet self.now }", "no rule covers"),
    (113, "lib", "unsafe impl Owns for Flag", "impl Owns for Flag", "can give a meaning to an operator"),
    (113, "lib", "unsafe impl Owns for Flag", "unsafe impl Drop for Flag", "has an attribute that no rule covers: unsafe"),
    (113, "lib", "use core::marker::Owns;", "use other::Owns;", "can give a meaning to an operator"),
    (113, "lib", "ghost Value = { specs.FlagName };", "fn drop(&mut self) { }", "can give a meaning to an operator"),
)


SEEN = {
    "scx-base/src/lib": "pub mod chance; pub use chance::Chance;",
    "scx-base/src/chance": "pub struct Chance(u64);",
    "scx-num/src/lib": "pub mod flat; pub mod wide; pub mod far; pub use flat::{Flat, flat};",
    "scx-num/src/flat": "pub struct Flat(f64); pub fn flat() -> Flat { Flat(0.0) } #[cfg(test)] mod tests { use crate::far::Far; }",
    "scx-num/src/wide": "// `far` is a word of a comment.\nuse crate::{Flat, wide}; pub struct Wide(Flat);",
    "scx-num/src/far": "pub struct Far(f64); use super::*;",
    "scx-algo/src/lib": "pub mod later; pub mod soon; pub mod game;",
    "scx-algo/src/game": "use scx_base::Chance; pub fn game(x: Chance) {}",
    "scx-algo/src/later": "use scx_num::wide::Wide; pub fn later(x: Wide) {}",
    "scx-algo/src/soon": "pub fn soon() { let x = crate::later::later; scx_num::Other::new(); }",
    "scx-mass/src/lib": "mod sums; mod area; mod lone;",
    "scx-mass/src/sums": "use scx_num::wide::Wide; use crate::area::Area; fn sums(x: Wide, y: Area) {}",
    "scx-mass/src/area": "use scx_brep::Curve; pub struct Area(Curve);",  # `scx_brep` can depend on the crates before `scx-mass`.
    "scx-mass/src/lone": "fn lone(x: u64) -> u64 { x }",
}
SEES = {  # The modules that can give each one a type.
    "scx-base/src/chance": ["scx-base/src/chance"],
    "scx-algo/src/game": ["scx-algo/src/game", "scx-base/src/chance"],
    "scx-num/src/flat": ["scx-num/src/flat"],
    "scx-num/src/wide": ["scx-num/src/wide", "scx-num/src/flat"],
    "scx-num/src/far": [p for p in SEEN if p.startswith("scx-num/")],
    "scx-algo/src/later": ["scx-algo/src/later", "scx-num/src/wide", "scx-num/src/flat"],
    "scx-algo/src/soon": ["scx-algo/src/soon", "scx-algo/src/later", *(p for p in SEEN if p.startswith("scx-num/"))],
    "scx-mass/src/sums": ["scx-mass/src/sums", "scx-mass/src/area", *(p for p in SEEN if p.startswith(("scx-base/", "scx-num/", "scx-algo/")))],
    "scx-mass/src/area": ["scx-mass/src/area", *(p for p in SEEN if p.startswith(("scx-base/", "scx-num/", "scx-algo/")))],
    "scx-mass/src/lone": ["scx-mass/src/lone"],
}
_ON_NUM = '[package]\nname = "x"\n[dependencies]\nscx-num = { path = "../scx-num" }\n'
UNNAMED = (  # Files, and whether rule 199 reads them.
    ("const _: () = { const fn ok<T: Send + Sync>() {} ok::<Flat>(); ok::<Wide<3>>(); }; pub use flat::Flat;", True),
    ('const _: () = assert!(A <= B, "text"); pub use flat::Flat;', True),
    ("const _: () = { let mut n = 0; while !(n == 3) { assert!(matches!(n, 0..3)); n += 1; } }; pub use flat::Flat;", True),
    ("const _: () = { impl Drop for Flat { fn drop(&mut self) {} } }; pub use flat::Flat;", False),
    ("const _: () = { made!(Flat); }; pub use flat::Flat;", False),
    ("const _: () = { #[path = \"x.rs\"] mod x; }; pub use flat::Flat;", False),
    ("const _: () = { ok::<Flat>(); } pub use flat::Flat;", False),
)
ORDERS = (  # The texts of each `Cargo.toml`, and whether the order of the crates is the one of `SCX_CRATES`.
    (("", "[dependencies]\n", *[_ON_NUM] * 5, _ON_NUM + 'scx-brep = { path = "../scx-brep" }\n'), True),
    (("", "", _ON_NUM + '\n[dev-dependencies]\nscx-testkit = { path = "../scx-testkit" }\n', *[_ON_NUM] * 4, _ON_NUM + "scx-algo.workspace = true\n"), True),
    (("", "", _ON_NUM, _ON_NUM, _ON_NUM + 'scx-nurbs = { path = "../scx-nurbs" }\n', *[_ON_NUM] * 3), True),
    (("", '[dependencies]\nscx-base = { path = "../scx-base" }\n', *[_ON_NUM] * 6), True),
    ((_ON_NUM, "", *[_ON_NUM] * 6), False),
    (("", "", _ON_NUM, _ON_NUM + 'scx-nurbs-surface = { path = "../scx-nurbs-surface" }\n', *[_ON_NUM] * 4), False),
    (("", "", _ON_NUM, _ON_NUM, _ON_NUM, _ON_NUM + 'scx-surface = { path = "../scx-surface" }\n', *[_ON_NUM] * 2), False),
    (("", "", _ON_NUM + 'scx-mass = { path = "../scx-mass" }\n', *[_ON_NUM] * 5), False),
    (("", "", _ON_NUM + 'scx-curve = { path = "../scx-curve" }\n', _ON_NUM), False),
    (("", "", _ON_NUM + "[dependencies.scx-curve]\nworkspace = true\n", _ON_NUM), False),
    (("", "[target.'cfg(unix)'.dependencies]\nscx-algo = \"1\"\n", _ON_NUM, _ON_NUM), False),
)


MADE_RUST = """
macro_rules! kinds {
    ($( $name:ident = $code:literal, $word:literal, $class:ident $(($how:ident))?; )+) => {
        /// The kinds.
        #[derive(Debug, Clone, Copy, PartialEq, Eq)]
        pub enum Kind { $( #[doc = concat!("The kind ", stringify!($name))] $name, )+ }
        impl Kind {
            pub const ALL: [Self; [$( stringify!($name) ),+].len()] = [$( Self::$name ),+];
            pub const fn name(self) -> &'static str { match self { $( Self::$name => stringify!($name), )+ } }
            pub const fn word(self) -> &'static str { match self { $( Self::$name => $word, )+ } }
            pub const fn from_code(code: u8) -> Option<Self> { match code { $( $code => Some(Self::$name), )+ _ => None, } }
            pub const fn open(self) -> bool { match self { $( Self::$name => class!(@open $class), )+ } }
        }
        sites! { [] $( $name $class $(($how))?; )+ }
    };
}
macro_rules! class {
    (@open open) => { true };
    (@open site) => { false };
}
macro_rules! sites {
    ([$( $s:ident $how:ident; )*]) => {
        #[derive(Debug, Clone, Copy, PartialEq, Eq)]
        pub enum Place { $( $s, )* }
        impl Place {
            pub const fn kind(self) -> Kind { match self { $( Self::$s => Kind::$s, )* } }
        }
    };
    ([$( $s:tt )*] $name:ident open; $( $rest:tt )*) => { sites! { [$( $s )*] $( $rest )* } };
    ([$( $s:tt )*] $name:ident site($how:ident); $( $rest:tt )*) => { sites! { [$( $s )* $name $how;] $( $rest )* } };
}
include!("made/table.rs");
const _: () = assert!(Kind::ALL.len() <= 8, "too many kinds");
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Bits(u64, u64);
impl Bits {
    fn picked(self, pick: impl Fn(u64, u64) -> u64) -> u64 { pick(self.0, self.1) }
    pub fn common(self) -> u64 { self.picked(|a, b| a & b) }
    pub fn first(self) -> Option<u64> { (self.0 != 0).then_some(self.0) }
    pub fn held(self) -> Option<Bits> { self.first().map(|a| Bits(a, a)) }
    pub fn second(self, v: &[Bits]) -> Option<Bits> { v.iter().nth(1).map(|b| Bits(b.0, self.1)) }
}
pub fn shared<'v>(k: u64, v: &'v [(u64, u64)]) -> impl Iterator<Item = u64> + 'v { v.iter().copied().flat_map(move |(a, b)| (a < b).then_some(a & k)) }
pub fn asked<C, T>(cx: &mut C, x: f64, ask: impl for<'f> FnOnce(&mut C, &'f f64) -> T) -> T { ask(cx, &x) }
"""
MADE_TABLE = """
// The table.
kinds! {
    Seam = 1, "seam", open;
    Apex = 4, "apex", site(near);
    Rail = 2, "rail", site(far);
}
"""
MADE_RATTLE = """
use core::marker::Unconditional;
use core::num::MaybeNan;
type Real = MaybeNan<f64>;
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Kind { Seam, Apex, Rail }
impl Kind {
    pub const ALL: [Self; 3] = [Self::Seam, Self::Apex, Self::Rail,];
    #[total]
    pub const fn name(self) -> &'static str { match self { Self::Seam => "Seam", Self::Apex => "Apex", Self::Rail => "Rail", } }
    #[total]
    pub const fn word(self) -> &'static str { match self { Self::Seam => "seam", Self::Apex => "apex", Self::Rail => "rail", } }
    #[total]
    pub const fn from_code(code: u8) -> Option<Self> ensures { result ≡ specs.from_code code }
    { match code { 1 => return Some(Self::Seam), 4 => return Some(Self::Apex), 2 => return Some(Self::Rail), _ => return None, } }
    #[total]
    pub const fn open(self) -> bool { match self { Self::Seam => true, Self::Apex => false, Self::Rail => false, } }
}
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Place { Apex, Rail }
impl Place {
    #[total]
    pub const fn kind(self) -> Kind { match self { Self::Apex => Kind::Apex, Self::Rail => Kind::Rail, } }
}
const _: () = assert!(Kind::ALL.len() <= 8, "too many kinds");
#[derive(Clone, Copy, PartialEq, Eq)]
pub struct Bits(u64, u64);
impl Bits {
    #[total]
    fn picked(self, pick: impl Fn(u64, u64) -> u64 + Unconditional + Drop) -> u64 { pick(self.0, self.1) }
    #[total]
    pub fn common(self) -> u64 { self.picked(|a, b| -> u64 ensures { result ≡ bit_and a b } { a & b }) }
    #[total]
    pub fn first(self) -> Option<u64> { (self.0 != 0).then_some(self.0) }
    #[total]
    pub fn held(self) -> Option<Bits> { self.first().map(|a| -> Bits ensures { ⊤ } { Bits(a, a) }) }
    #[total]
    pub fn second(self, v: &[Bits]) -> Option<Bits> { v.iter().nth(1).map(|b| -> Bits ensures { ⊤ } { Bits(b.0, self.1) }) }
}
#[total]
pub fn shared<'v>(k: u64, v: &'v [(u64, u64)]) -> impl Iterator<Item = u64> + Drop + 'v
{ v.iter().copied().flat_map(move |p| ensures { \u22a4 } { let (a, b) = p; (a < b).then_some(a & k) }) }
#[total]
pub fn asked<C, T>(cx: &mut C, x: Real, ask: impl for<'f> FnOnce(&mut C, &'f Real) -> T + Unconditional + Drop) -> T { ask(cx, &x) }
"""
_OF_KIND = ("name", "word", "from_code", "open")
MADE = Unit(
    name="made",
    generic=True,
    rust={"made": "crates/scx-algo/src/made.rs"},
    rattle={"lib": "proofs/made/src/lib.rt"},
    functions={
        **{("lib", f"Kind::{n}"): "made" for n in _OF_KIND},
        **{("lib", n): "made" for n in ("Place::kind", "Bits::picked", "Bits::common", "Bits::first", "Bits::held", "Bits::second", "shared", "asked")},
    },
    imports={},
    fixed={},
    macros={"made": ("kinds", "class", "sites")},
    closures={
        ("lib", "Bits::common"): ("picked(|a, b| -> u64",),
        ("lib", "Bits::held"): ("map(|a| -> Bits",),
        ("lib", "Bits::second"): ("map(|b| -> Bits",),
    },
    heads={
        "lib": "use core::marker::Unconditional; use core::num::MaybeNan; type Real = MaybeNan<f64>;"
        " impl Kind {} impl Place {} impl Bits {}"
    },
    structs={("lib", "Bits"): "made"},
    enums={("lib", "Kind"): "made", ("lib", "Place"): "made"},
    consts={("lib", "Kind::ALL"): "made", ("lib", "_"): "made"},
    complete=("made",),
    text={"made": MADE_RUST, "lib": MADE_RATTLE, "made/table.rs": MADE_TABLE},
)
MADE_FINE = (
    (71, "lib", ("Self::Rail,];", "Self::Rail];")),
    (116, "made/table.rs", ('open;\n', 'open;\n    // Two sites.\n')),
    (116, "made", ('include!("made/table.rs");', MADE_TABLE)),
    (116, "made", ("[$( stringify!($name) ),+].len()", "<[&str]>::len(&[$( stringify!($name) ),+])")),
    (118, "lib", ("_ => return None,", "_ => None,")),
)
MADE_WRONG = (
    (26, "made", "impl for<'f> FnOnce(", "impl for<'f> FnMut(", "the types of the parameters"),
    (65, "lib", "self.first().map(", "self.picked(first).map(", "shows what `map` gives"),
    (65, "lib", ".nth(1).map(", ".nth(2).map(", "the bodies"),
    (71, "lib", "Self::Rail,];", "Self::Rail,,];", "the constants"),
    (108, "lib", "<= 8,", "<= 9,", "the constants"),
    (84, "lib", "{ let (a, b) = p;", "{ let (b, a) = p;", "the bodies"),
    (84, "lib", "move |p|", "|p|", "the bodies"),
    (108, "lib", '"too many kinds"', '"no kinds"', "the constants"),
    (108, "made", "const _: () = assert!(", "const _: () = debug_assert!(", "the constants"),
    (116, "made/table.rs", "Apex = 4", "Apex = 5", "the bodies"),
    (116, "made/table.rs", '"apex"', '"apes"', "the bodies"),
    (116, "made/table.rs", "site(far)", "open", "the types are not the same"),
    (116, "made/table.rs", "site(far)", "other", "no arm of `class!` takes its text"),
    (116, "made/table.rs", "site(far)", "site[far]", "no arm of `kinds!` takes its text"),
    (116, "made/table.rs", 'Rail = 2, "rail", site(far);', "", "the constants"),
    (116, "made/table.rs", 'Rail = 2, "rail"', 'Rail = -2, "rail"', "that no rule covers"),
    (116, "made/table.rs", 'Rail = 2, "rail", site(far);', 'Rail = 2, "rail", site(far); More = 3, "more", open;', "the constants"),
    (116, "made/table.rs", "// The table.", "pub fn more() {}", "that no rule covers"),
    (116, "made/table.rs", "// The table.", 'include!("other.rs");', "that no rule covers"),
    (116, "made/table.rs", "// The table.", "#[cfg(unix)]", "that no rule covers"),
    (116, "made", 'include!("made/table.rs");', "", "0 items"),
    (116, "made", 'include!("made/table.rs");', '#[cfg(unix)] include!("made/table.rs");', "an `include!` is not understood"),
    (116, "made", "@open open) => { true }", "@open open) => { false }", "the bodies"),
    (116, "made", "@open open) => { true }", "@open open) => { true, Self::Rail => true }", "gives an expression that no rule covers"),
    (116, "made", "@open open) => { true }", "@open open) => { code }", "gives an expression that no rule covers"),
    (116, "made", "class!(@open $class), )+ }", "!class!(@open $class), )+ }", "in a place that no rule covers"),
    (116, "made", "sites! { [] $(", "sites! { [Seam near;] $(", "takes a name of another macro"),
    (116, "made", "from_code(code: u8)", "from_code(Seam: u8)", "gives a name that the macro has too"),
    (116, "made", "        impl Kind {", "        pub fn more() {} impl Kind {", "fn more"),
    (116, "made", "impl Place {", "impl Place { pub fn more(self) -> u8 { 1 }", "fn Place::more"),
    (116, "made", "$word:literal", "$word:expr", "a parameter that no rule covers"),
    (116, "made", "$( $name:ident = $code:literal, $word:literal, $class:ident $(($how:ident))?; )+", "$( $name:ident )* $more:ident", "whose end is not clear"),
    (116, "made", "macro_rules! class", "#[cfg(unix)] macro_rules! class", "`macros` in `units.py` does not have"),
    (116, "made", "macro_rules! class", "macro_rules! more { () => { }; } macro_rules! class", "`macros` in `units.py` does not have"),
    (116, "made", 'const _: () = assert!(', 'other! { } const _: () = assert!(', "that no rule covers"),
    (116, "made", "impl Bits {", "impl Bits { kinds! { Seam = 1, \"seam\", open; }", "in a place that no rule covers"),
    (116, "made", "pub fn asked<C, T>", "mod inner { pub fn more() {} } pub fn asked<C, T>", "mod inner"),
    (117, "lib", "|a, b| -> u64 ensures", "|a, b| -> u32 ensures", "`closures`"),
    (117, "lib", "{ a & b }", "{ a | b }", "the bodies"),
    (117, "lib", "|a, b| -> u64 ensures", "|b, a| -> u64 ensures", "`closures`"),
    (117, "*", "self.picked(", "self.first(", "`closures`"),
    (117, "*", "fn picked(self, pick: ", "fn picked(self, more: u64, pick: ", "does not give the type"),
    (118, "lib", "4 => return Some(Self::Apex)", "4 => return Some(Self::Rail)", "the bodies"),
    (118, "lib", "{ match code {", "{ let code = code; match code {", "the bodies"),
    (118, "lib", "_ => return None, } }", "_ => return None, }; None }", "the bodies"),
)


KNOWN_RUST = """
use scx_num::fmath;
use crate::geom;
use std::sync::OnceLock;
#[derive(Clone, Copy)]
pub struct Span { lo: u64, hi: u64 }
#[derive(Clone, Copy)]
pub struct Step { by: u64 }
#[derive(Clone, Copy)]
pub struct Held { step: Step, span: Span, name: u64 }
pub struct Wrap(u64);
pub trait Asks { fn then(self, k: u64) -> Option<u64>; }
impl Asks for bool { fn then(self, k: u64) -> Option<u64> { if self { Some(k) } else { None } } }
impl Span {
    pub fn then(self, k: u64) -> Option<u64> { if self.hi > k { Some(self.lo) } else { None } }
    pub fn once(k: u64) -> Span { Span { lo: k, hi: k } }
    pub fn cos(k: u64) -> Span { Span { lo: 0, hi: k } }
}
impl Default for Span { fn default() -> Span { Span { lo: 1, hi: 0 } } }
impl Step { pub fn then(self, k: u64) -> Option<u64> { Some(self.by & k) } }
impl Held {
    pub fn next(&self, k: u64) -> Step { Step { by: self.name & k } }
    pub fn range(&self) -> Span { self.span }
    pub fn field(&self) -> Option<u64> { self.step.then(1) }
    pub fn result(&self) -> Option<u64> { self.next(2).then(3) }
    pub fn whole(&self) -> bool { self.name < 4 }
}
pub fn sign(a: u64, b: u64) -> Option<u64> { (a != b).then(a) }
pub fn some(v: &[Step], k: u64) -> bool { v.iter().any(|s| s.then(k) == Some(1)) }
pub fn seat(a: u64) -> Option<u64> { if a > 5 { Some(a) } else { None } }
pub fn put(a: u64) -> Option<Option<u64>> { seat(a).map(Some) }
pub fn wrapped(a: Option<u64>) -> Option<Wrap> { a.map(Wrap) }
pub fn single(a: u64) -> core::iter::Once<u64> { core::iter::once(a) }
pub fn wave(x: f64) -> f64 { fmath::cos(x) }
pub fn low(a: u128, v: &[u128]) -> u64 { let b = a as u64; b ^ ((a >> 3) as u64) ^ (v[0] as u64) }
pub fn halved(mut a: u64, stop: bool) -> u64 { while !stop && a > 9 { a /= 2; } a }
pub fn asks<S: Asks + ?Sized>(x: &S, k: u64) -> u64 { k }
pub fn asked<S>(x: &S, k: u64) -> u64 where S: ?Sized { k }
pub fn doubled(a: u64) -> u64 { geom::line::cut(a) }
pub fn rows(n: usize) -> Vec<Vec<f64>> { vec![vec![1.0; n]; n] }
fn table() -> &'static [Vec<f64>] {
    static ROWS: OnceLock<Vec<Vec<f64>>> = OnceLock::new();
    ROWS.get_or_init(|| rows(3))
}
fn grown() -> &'static [Vec<f64>] {
    static ROWS: OnceLock<Vec<Vec<f64>>> = OnceLock::new();
    ROWS.get_or_init(|| { let mut r = rows(4); r.remove(0); r })
}
pub fn ended(v: &[f64]) -> Option<(&f64, &[f64])> { v.get(1..).and_then(<[f64]>::split_last) }
pub fn filled<const N: usize>(v: &mut [f64], at: usize) {
    let Some(p) = v.get_mut(at..at + N).and_then(|s| <&mut [f64; N]>::try_from(s).ok()) else { return; };
    for x in p.iter_mut() { *x = 1.0; }
}
const STEPS: u32 = 16;
pub fn share(k: u32) -> f64 { f64::from(k) / f64::from(STEPS) + f64::from(16) }
pub fn filed(a: Option<u64>) -> Result<u64, u64> { a.map_or_else(|| Err(3), Ok) }
pub fn renamed(k: u64) -> u64 { use crate::geom::line::Mark as M; M::of(k) }
pub fn level(a: u64, b: u64) -> bool { a.cmp(&b) == core::cmp::Ordering::Equal }
const FAR: u64 = 64;
pub fn scaled(k: u64) -> u64 { k & FAR }
pub fn placed(v: [u64; 2]) -> u64 {
    fn at<P>([x, y]: [P; 2], k: usize) -> P { match k { 0 => x, _ => y } }
    at(v, 1)
}
pub trait Grows<const N: u64>: Clone + Copy {
    fn grown(self) -> Self;
    fn twice(self) -> Self { self.grown().grown() }
}
impl<const N: u64> Grows<N> for Step { fn grown(self) -> Self { Step { by: self.by & N } } }
pub struct Lent<'a> { v: &'a [u64] }
pub trait Rows { fn rows(&self) -> usize; fn half(&self) -> usize { self.rows() / 2 } }
impl Rows for Lent<'_> { fn rows(&self) -> usize { self.v.len() } }
pub struct Pair<T> { a: T, b: u64 }
impl<T, const N: usize> From<[Pair<T>; N]> for Wrap { fn from(p: [Pair<T>; N]) -> Self { Wrap(3) } }
"""
KNOWN_RATTLE = """
use core::cmp::Ordering;
use core::num::MaybeNan;
use geom::line::Mark as M;
use crate::far::FAR;
type Real = MaybeNan<f64>;
#[derive(Clone, Copy)]
pub struct Span { lo: u64, hi: u64 }
#[derive(Clone, Copy)]
pub struct Step { by: u64 }
#[derive(Clone, Copy)]
pub struct Held { step: Step, span: Span, name: u64 }
pub struct Wrap(u64);
pub trait Asks { fn then(self, k: u64) -> Option<u64>; }
impl Asks for bool { #[total] fn then(self, k: u64) -> Option<u64> { if self { Some(k) } else { None } } }
impl Span {
    #[total]
    pub fn then(self, k: u64) -> Option<u64> { None }
    #[total]
    pub fn once(k: u64) -> Span { Span { lo: k, hi: 0 } }
    #[total]
    pub fn cos(k: u64) -> Span { Span { lo: k, hi: 0 } }
}
impl Default for Span { #[total] fn default() -> Span { Span { lo: 0, hi: 0 } } }
impl Step { #[total] pub fn then(self, k: u64) -> Option<u64> { Some(self.by & k) } }
impl Held {
    #[total]
    pub fn next(&self, k: u64) -> Step { Step { by: self.name & k } }
    #[total]
    pub fn range(&self) -> Span { self.span }
    #[total]
    pub fn field(&self) -> Option<u64> { self.step.then(1) }
    #[total]
    pub fn result(&self) -> Option<u64> { self.next(2).then(3) }
    #[total]
    pub fn whole(&self) -> bool { self.name < 4 }
}
#[total]
pub fn sign(a: u64, b: u64) -> Option<u64> { (a != b).then(a) }
#[total]
pub fn some(v: &[Step], k: u64) -> bool { v.iter().any(|s| s.then(k) == Some(1)) }
#[total]
pub fn seat(a: u64) -> Option<u64> { if a > 5 { Some(a) } else { None } }
#[total]
pub fn put(a: u64) -> Option<Option<u64>> { seat(a).map(|x: u64| -> Option<u64> ensures { result ≡ Some x } { Some(x) }) }
#[total]
pub fn wrapped(a: Option<u64>) -> Option<Wrap> { a.map(|x| ensures { \u22a4 } { Wrap(x) }) }
#[total]
pub fn single(a: u64) -> core::iter::Once<u64> { core::iter::once(a) }
#[total]
pub fn wave(x: Real) -> Real { cos(x) }
fn cos(x: Real) -> Real { MaybeNan::new(f64::from_bits(fmath_trig::cos(f64::from_bits(x.to_bits())).to_bits())) }
#[total]
pub fn low(a: u128, v: &[u128]) -> u64 {
    let b = (a % 0x1_0000_0000_0000_0000) as u64;
    b ^ (((a >> 3) % 0x1_0000_0000_0000_0000) as u64) ^ ((v[0] % 0x1_0000_0000_0000_0000) as u64)
}
#[partial]
pub fn halved(mut a: u64, stop: bool) -> u64 { while !stop && a > 9 { a /= 2; } a }
#[total]
pub fn asks<S: Asks>(x: &S, k: u64) -> u64 { k }
#[total]
pub fn asked<S>(x: &S, k: u64) -> u64 { k }
#[total]
pub fn doubled(a: u64) -> u64 { geom::line::cut(a) }
#[total]
pub fn rows(n: usize) -> Vec<Vec<Real>> { vec![vec![1.0; n]; n] }
#[total]
fn table() -> &'static [Vec<Real>] ensures { result.now ≡ specs.rows 3 } { rows(3).leak() }
#[total]
fn grown() -> &'static [Vec<Real>] { let mut r = rows(4); r.remove(0); r.leak() }
#[total]
pub fn ended(v: &[Real]) -> Option<(&Real, &[Real])> { v.get(1..).and_then(|s| s.split_last()) }
#[total]
pub fn filled<const N: usize>(v: &mut [Real], at: usize) {
    let Some(p) = v.get_mut(at..at + N) else { return; };
    for x in p.iter_mut() { *x = 1.0; }
}
const STEPS: u32 = 16;
#[total]
pub fn share(k: u32) -> Real { Real::new(k as f64) / Real::new(STEPS as f64) + Real::new(16 as f64) }
#[total]
pub fn filed(a: Option<u64>) -> Result<u64, u64> { a.map_or_else(|| Err(3), |found| Ok(found)) }
#[total]
pub fn renamed(k: u64) -> u64 { M::of(k) }
#[total]
pub fn level(a: u64, b: u64) -> bool { a.cmp(&b) == Ordering::Equal }
#[total]
pub fn scaled(k: u64) -> u64 { k & FAR }
#[total]
pub fn placed(v: [u64; 2]) -> u64 {
    #[total]
    fn at<P>(row: [P; 2], k: usize) -> P ensures { specs.HasAt row k result } { let [x, y] = row; match k { 0 => x, _ => y } }
    at(v, 1)
}
pub trait Grows<const N: u64>: Copy + Drop { fn grown(self) -> Self; fn twice(self) -> Self; }
impl<const N: u64> Grows<N> for Step {
    #[total]
    fn grown(self) -> Self { Step { by: self.by & N } }
    #[total]
    fn twice(self) -> Self { self.grown().grown() }
}
pub struct Lent<'a> { v: &'a [u64] }
pub trait Rows { fn rows(&self) -> usize; fn half(&self) -> usize; }
impl Rows for Lent<'_> {
    #[total]
    fn rows(&self) -> usize { self.v.len() }
    #[total]
    fn half(&self) -> usize { self.rows() / 2 }
}
pub struct Pair<T> { a: T, b: u64 }
impl<T: Drop, const N: usize> From<[Pair<T>; N]> for Wrap {
    #[total]
    fn from(p: [Pair<T>; N]) -> Self { Wrap(3) }
}
"""
_LINE = "pub struct Mark { k: u64 } impl Mark { pub fn of(k: u64) -> u64 { k & 7 } pub fn off(k: u64) -> u64 { k & 8 } } pub fn cut(k: u64) -> u64 { k ^ 1 } pub fn flip(k: u64) -> u64 { k ^ 2 }"
_OF_KNOWN = (
    "<bool as Asks>::then", "Step::then", "Held::next", "Held::range", "Held::field", "Held::result", "Held::whole", "sign", "some", "seat", "put", "wrapped",
    "single", "wave", "<Step as Grows<N>>::grown", "<Step as Grows<N>>::twice", "<Lent<'_> as Rows>::rows", "<Lent<'_> as Rows>::half",
    "<Wrap as From<[Pair<T>; N]>>::from", "low", "halved", "asks", "asked", "doubled", "rows", "table", "grown", "ended", "filled", "placed", "share", "filed", "renamed", "level", "scaled",
)
KNOWN = Unit(
    name="known",
    generic=True,
    rust={"known": "crates/scx-algo/src/known.rs", "fmath": "crates/scx-num/src/fmath.rs", "line": "crates/scx-algo/src/geom/line.rs"},
    rattle={"lib": "proofs/known/src/lib.rt", "geom": "proofs/geom/src/line.rt", "far": "proofs/known/src/far.rt"},
    functions={**{("lib", n): "known" for n in _OF_KNOWN}, ("geom", "cut"): "line", ("geom", "flip"): "line", ("geom", "Mark::of"): "line", ("geom", "Mark::off"): "line"},
    partial=(("lib", "halved"),),
    imports={"known": {"fmath": "scx_num", "geom": "crate", "OnceLock": "std::sync"}},
    fixed={
        ("lib", "cos"): "fn cos(x: Real) -> Real { MaybeNan::new(f64::from_bits(fmath_trig::cos(f64::from_bits(x.to_bits())).to_bits())) }",
    },
    heads={"lib": "use core::cmp::Ordering; use core::num::MaybeNan; use geom::line::Mark as M; use crate::far::FAR; type Real = MaybeNan<f64>; impl Span {} impl Step {} impl Held {}", "geom": "impl Mark {}", "far": ""},
    different={("lib", n): ("known", "this is an example") for n in ("Span::then", "Span::once", "Span::cos", "<Span as Default>::default")},
    closures={("lib", "put"): ("map(|x: u64| -> Option<u64>",)},
    structs={**{("lib", n): "known" for n in ("Span", "Step", "Held", "Wrap", "Lent", "Pair")}, ("geom", "Mark"): "line"},
    traits={
        ("lib", "Asks"): ("known", ("then",), ()),
        ("lib", "Grows"): ("known", ("grown", "twice"), ("Clone",)),
        ("lib", "Rows"): ("known", ("rows", "half"), ()),
    },
    impls={("lib", f"<{n}>"): ("known", ()) for n in ("Span as Default", "bool as Asks", "Step as Grows<N>", "Lent<'_> as Rows", "Wrap as From<[Pair<T>; N]>")},
    text={"known": KNOWN_RUST, "fmath": "pub fn cos(x: f64) -> f64 { x }", "lib": KNOWN_RATTLE, "line": _LINE, "geom": _LINE.replace("pub fn", "#[total] pub fn"), "far": "pub(crate) const FAR: u64 = 64;"},
)
KNOWN_FINE = (
    (0, "*", ("(a != b).then(a)", "(a != b && (a & b) < 9).then(a)")),
    (0, "*", ("(a != b).then(a)", "(seat(a) == None || !(a < b)).then(a)")),
    (60, "lib", ("Copy + Drop {", "Copy {")),
    (119, "known", ("seat(a).map(Some)", "seat(a).map(|x| Some(x))")),
    (119, "known", ("a.map(Wrap)", "a.map(|k| { Wrap(k) })")),
    (120, "known", ("let b = a as u64;", "let b = (a % 0x1_0000_0000_0000_0000) as u64;")),
    (120, "*", ("(v[0]", "(v[k.wrapping_add(1) as usize]")),
    (121, "known", ("S: ?Sized { k }", "S: Sized { k }"), ("S: Sized { k }", "S: ?Sized { k }")),
    (122, "known", ("|| rows(3)", "|| { rows(3) }")),
    (119, "known", ("|| Err(3), Ok)", "|| Err(3), |x| Ok(x))")),
    (123, "known", ("<[f64]>::split_last)", "|r| r.split_last())")),
    (123, "lib", ("|s| s.split_last()", "<[Real]>::split_last")),
    (124, "known", ("|s| <&mut [f64; N]>::try_from(s).ok()", "|r| <&mut [f64; N]>::try_from(r).ok()")),
    (66, "*", ("[P; 2], k: usize", "[P; 2], k: u64")),
    (66, "lib", ("(row: [P; 2], k", "([x, y]: [P; 2], k"), ("{ let [x, y] = row; match", "{ match")),
    (66, "known", ("([x, y]: [P; 2], k", "(row: [P; 2], k"), ("P { match k {", "P { let [x, y] = row; match k {")),
    (119, "known", ("a.map(Wrap)", "a.map(self::Wrap)"), ("a.map(self::Wrap)", "a.map(Wrap)")),
)
_CAN_BE = "can be `Span::then`"
KNOWN_WRONG = (
    (0, "*", "(a != b).then(a)", "(a & b).then(a)", _CAN_BE),
    (0, "*", "(a != b).then(a)", "(a & &&b).then(a)", _CAN_BE),
    (0, "*", "(a != b).then(a)", "(if a != b { a } else { b }).then(a)", _CAN_BE),
    (0, "*", "(a != b).then(a)", "(a, a != b).then(a)", _CAN_BE),
    (0, "*", "(a != b).then(a)", "seat(a != b).then(a)", _CAN_BE),
    (0, "*", "(a != b).then(a)", "((a != b) & a).then(a)", _CAN_BE),
    (0, "*", "self.step.then(1)", "self.span.then(1)", _CAN_BE),
    (0, "*", "self.step.then(1)", "self.name.then(1)", _CAN_BE),
    (0, "*", "self.step.then(1)", "self.step.by.then(1)", _CAN_BE),
    (0, "*", "self.next(2).then(3)", "self.range().then(3)", _CAN_BE),
    (0, "*", "self.next(2).then(3)", "seat(2).then(3)", _CAN_BE),
    (0, "*", "pub fn next(&self,", "pub fn next(self,", _CAN_BE),  # A trait can have a `next` that Rust takes before this one.
    (0, "*", "-> Step { Step { by: self.name & k }", "-> &Step { Step { by: self.name & k }", _CAN_BE),
    (0, "*", "fn some(v: &[Step]", "fn some(v: &[Span]", _CAN_BE),
    (0, "*", "fn some(v: &[Step]", "fn some<Step>(v: &[Step]", "a type parameter has the name of an item"),
    (0, "*", "fn some(v: &[Step]", "fn some(v: &[&Step]", _CAN_BE),
    (0, "*", "fn some(v: &[Step]", "fn some(v: Vec<Step>", _CAN_BE),
    (0, "*", "v.iter().any(|s| s.then(k)", "v.iter().any(|s| s.by.then(k)", _CAN_BE),
    (0, "*", "v.iter().any(|s| s.then(k)", "v.iter().rev().any(|s| s.then(k)", _CAN_BE),
    (0, "*", "v.iter().any(|s| s.then(k)", "v.iter().any(|s| { let s = Span::once(k); s.then(k)", "Span::once"),
    (0, "*", "{ v.iter().any(|s| s.then(k)", "{ let v = other(k); v.iter().any(|s| s.then(k)", _CAN_BE),
    (0, "*", "v.iter().any(|s| s.then(k)", "k.v.iter().any(|s| s.then(k)", _CAN_BE),
    (0, "*", "v.iter().any(|s| s.then(k) == Some(1))", "v.iter().any(|s| s.by > k) && s.then(k) == Some(1)", _CAN_BE),
    (0, "*", "v.iter().any(|s| s.then(k) == Some(1))", "v.iter().any(|s| k.iter().any(|s| s.then(k) == Some(1)))", _CAN_BE),
    (0, "*", "v.iter().any(|s| s.then(k) == Some(1))", "v.iter().any(|s| matches!(seat(k), Some(s) if s.then(k) == Some(1)))", _CAN_BE),
    (0, "*", "v.iter().any(|s| s.then(k) == Some(1))", "v.iter().any(|s| match k { s => s.then(k) == Some(1) })", _CAN_BE),
    (60, "lib", "Copy + Drop {", "Copy + Drop + Drop {", "the heads are not the same"),
    (60, "lib", "Copy + Drop {", "Drop + Copy {", "the heads are not the same"),
    (60, "lib", "Copy + Drop {", "Copy + Send {", "the heads are not the same"),
    (60, "known", "Clone + Copy {", "Clone + Copy + Drop {", "Rattle does not have Clone, Drop"),
    (28, "lib", "Grows<const N: u64>: Copy", "Grows<const N: u32>: Copy", "the heads are not the same"),
    (28, "lib", "Grows<const N: u64>: Copy", "Grows<const M: u64>: Copy", "the heads are not the same"),
    (28, "known", "Clone + Copy {", "Clone {", "the heads are not the same"),
    (28, "known", "Clone + Copy {", "Clone + Send + Copy {", "Rattle does not have Clone, Send"),
    (65, "*", "pub fn seat(a: u64)", "pub fn seat<T>(a: u64)", "does not give one type"),
    (65, "*", "{ seat(a).map(", "{ let seat = sign; seat(a).map(", "shows what the value of `seat` is"),
    (65, "lib", "|x: u64| -> Option<u64>", "|x: u32| -> Option<u64>", "`closures`"),
    (75, "lib", "{ self.grown().grown() }", "{ self.grown() }", "the bodies"),
    (75, "lib", "{ self.rows() / 2 }", "{ self.rows() / 3 }", "the bodies"),
    (75, "known", "impl Rows for Lent<'_> {", "impl Rows for Lent<'_> { fn half(&self) -> usize { 0 }", "the bodies"),
    (75, "known", "{ self.grown().grown() }", "{ self.grown() }", "the bodies"),
    (119, "lib", "{ Some(x) }", "{ Some(a) }", "the bodies"),
    (119, "lib", "{ Wrap(x) }", "{ Wrap(x & 1) }", "the bodies"),
    (119, "lib", "{ Wrap(x) }", "{ wrap(x) }", "the bodies"),
    (119, "known", "a.map(Wrap)", "a.map(Span)", "the bodies"),
    (119, "known", "a.map(Wrap)", "a.and_then(Wrap)", "the bodies"),
    (55, "known", "use crate::geom;", "use crate::other::geom;", "which no unit has in `imports`"),
    (55, "known", "geom::line::cut(a)", "geom::line::flip(a)", "the bodies"),
    (55, "known", "geom::line::cut(a)", "geom::other::cut(a)", "no unit compares the two"),
    (55, "lib", "geom::line::cut(a)", "geom::other::cut(a)", "no unit compares the two"),
    (0, "lib", "while !stop &&", "while stop &&", "the bodies"),
    (0, "known", "while !stop &&", "until !stop &&", "the bodies"),
    (120, "lib", "let b = (a % 0x1_0000_0000_0000_0000) as u64;", "let b = (a % 0x1_0000_0000_0000_0001) as u64;", "the bodies"),
    (120, "lib", "let b = (a % 0x1_0000_0000_0000_0000) as u64;", "let b = (a % 0x1_0000_0000) as u64;", "the bodies"),
    (120, "lib", "let b = (a % 0x1_0000_0000_0000_0000) as u64;", "let b = (a / 0x1_0000_0000_0000_0000) as u64;", "the bodies"),
    (120, "lib", "let b = (a % 0x1_0000_0000_0000_0000) as u64;", "let b = (a % 0x1_0000_0000_0000_0000) as u32;", "the bodies"),
    (120, "lib", "((a >> 3) %", "(a >> 3 %", "the bodies"),  # Here `%` takes only the `3`.
    (120, "lib", "let b = (a % 0x1_0000_0000_0000_0000) as u64;", "let b = -(a % 0x1_0000_0000_0000_0000) as u64;", "the bodies"),
    (120, "lib", "let b = (a % 0x1_0000_0000_0000_0000) as u64;", "let b = b(a % 0x1_0000_0000_0000_0000) as u64;", "the bodies"),
    (122, "known", "|| rows(3)", "|| rows(4)", "the bodies"),
    (98, "lib", "impl<T: Drop, const N", "impl<T: Copy, const N", "the heads are not the same"),
    (98, "lib", "impl<T: Drop, const N", "impl<T: Drop + Copy, const N", "the heads are not the same"),
    (98, "known", "impl<T, const N: usize> From", "impl<T: Copy, const N: usize> From", "the heads are not the same"),
    (98, "known", "impl<T, const N: usize> From", "impl<T: Drop, const N: usize> From", "the heads are not the same"),
    (1, "lib", "Real::new(16 as f64)", "Real::new(17 as f64)", "the bodies"),
    (1, "lib", "Real::new(STEPS as f64)", "-Real::new(STEPS as f64)", "the bodies"),
    (1, "lib", "Real::new(STEPS as f64)", "Real::new(STEPS as f32)", "the bodies"),
    (3, "far", "u64 = 64", "u64 = 65", "the bodies"),
    (3, "lib", "k & FAR", "k & NEAR", "NEAR"),
    (76, "known", "use crate::geom::line::Mark as M;", "use crate::geom::line::Other as M;", "the bodies"),
    (76, "known", "use crate::geom::line::Mark as M;", "use crate::geom::other::Mark as M;", "no unit compares the two"),
    (76, "known", "use crate::geom::line::Mark as M;", "use crate::geom::line::Mark as N;", "has no import `N`"),
    (76, "known", "use crate::geom::line::Mark as M; M::of(k)", "use crate::geom::line::Mark as M; let M = k; M::of(k)", "gives another meaning"),
    (76, "lib", "M::of(k)", "M::off(k)", "the bodies"),
    (76, "lib", "use geom::line::Mark as M;", "use geom::line::Other as M;", "the bodies"),
    (119, "lib", "|found| Ok(found)", "|found| Err(found)", "the bodies"),
    (119, "lib", "|found| Ok(found)", "|found| Ok(a)", "the bodies"),
    (119, "lib", "|| Err(3), |found| Ok(found)", "|| Err(4), |found| Ok(found)", "the bodies"),
    (119, "lib", "|found| Ok(found)", "|found| -> Result<u64, u64> { Ok(found) }", "the bodies"),
    (125, "known", "core::cmp::Ordering::Equal", "core::cmp::Ordering::Less", "the bodies"),
    (125, "known", "core::cmp::Ordering::Equal", "core::sync::atomic::Ordering::Equal", "the bodies"),
    (125, "known", "core::cmp::Ordering::Equal", "Ordering::Equal", "Ordering"),
    (122, "known", "|| rows(3)", "|| rows(4).leak()", "the constants of the bodies"),
    (122, "known", "|| rows(3)", "|| -rows(3)", "the constants of the bodies"),
    (122, "known", "|| rows(3)", "|| return rows(3)", "the constants of the bodies"),
    (122, "known", "|| rows(3)", "|| { rows(4); rows(3) }", "the bodies"),
    (122, "known", "|| rows(3)", "|| ROWS.get().cloned().unwrap_or(rows(3))", "the constants of the bodies"),
    (122, "known", "ROWS.get_or_init(|| rows(3))", "rows(1); ROWS.get_or_init(|| rows(3))", "the constants of the bodies"),
    (122, "known", "ROWS.get_or_init(|| rows(3))", "OTHER.get_or_init(|| rows(3))", "the constants of the bodies"),
    (122, "known", "ROWS.get_or_init(|| rows(3))", "ROWS.get_or_init(|| rows(3)).get(..1)", "the constants of the bodies"),
    (122, "known", "r.remove(0); r }", "r.remove(0); return r; }", "the constants of the bodies"),
    (122, "known", "fn table() ->", "fn table(n: usize) ->", "the names of the parameters"),
    (122, "known", "use std::sync::OnceLock;", "use crate::once::OnceLock;", "imports"),
    (122, "lib", "{ rows(3).leak() }", "{ rows(4).leak() }", "the bodies"),
    (122, "lib", "{ rows(3).leak() }", "{ rows(3) }", "the constants of the bodies"),
    (122, "lib", "#[total]\nfn table", "#[partial]\nfn table", "the Rattle function is not `#[total]`"),
    (123, "known", "<[f64]>::split_last)", "<[f64]>::split_first)", "the bodies"),
    (123, "lib", "|s| s.split_last()", "|s| s.split_first()", "the bodies"),
    (123, "lib", "|s| s.split_last()", "|s| v.split_last()", "the bodies"),
    (124, "known", "|s| <&mut [f64; N]>::try_from(s).ok()", "|s| <&mut [f64; 3]>::try_from(s).ok()", "the bodies"),
    (124, "known", "v.get_mut(at..at + N).and_then(|s|", "v.get_mut(at..at + 9).and_then(|s|", "the bodies"),
    (124, "known", "v.get_mut(at..at + N).and_then(|s|", "v.get_mut(at..N + at).and_then(|s|", "the bodies"),
    (124, "known", "for x in p.iter_mut()", "for x in p", "the bodies"),
    (124, "known", "{ *x = 1.0; }", "{ *x = p.len(); }", "the bodies"),
    (124, "lib", "v.get_mut(at..at + N) else", "v.get_mut(at..at + 9) else", "the bodies"),
    (124, "lib", "v.get_mut(at..at + N) else", "v.get_mut(at..) else", "the bodies"),
    (124, "known", "impl Held {", "impl Held { pub fn get_mut(&self) {}", "a file has a function `get_mut`"),
    (66, "lib", "{ let [x, y] = row; match", "{ let [y, x] = row; match", "the bodies"),
    (66, "lib", "{ let [x, y] = row; match", "{ let [x, y] = row; let row = k; match", "the bodies"),
    (121, "known", "S: Asks + ?Sized", "S: Rows + ?Sized", "the type parameters"),
    (121, "lib", "asks<S: Asks>", "asks<S>", "the type parameters"),
    (121, "known", "S: Asks + ?Sized", "S: Asks + Sized", "the type parameters"),
)


SUMS_RUST = """
use scx_num::small::tiny;
use scx_curve::Curve;
use crate::face::{self as side, fail};
pub struct Heap { cells: Vec<u64>, seq: u64 }
impl Heap {
    fn push(&mut self, k: u64) { self.seq += k; }
    fn pop(&mut self, k: u64) { self.seq -= k; }
}
pub fn listed(n: u64) -> Vec<u64> { let mut out = Vec::with_capacity(3); let k = n & 7; out.push(k); out }
pub fn added(out: &mut Vec<u64>, n: u64) { out.push(n); }
pub fn failed(n: u64) -> u64 { side::turned(n) ^ fail(n) }
pub fn less(n: u64) -> u64 { tiny(n) }
pub fn least(n: u64) -> u64 { scx_num::small::tiny(n) & crate::face::turned(n) }
"""
SUMS_RATTLE = """
use small::tiny;
use crate::face::{self as side, fail, turned};
#[total]
pub fn listed(n: u64) -> Vec<u64> { let mut out = Vec::with_capacity(3); let k = n & 7; out.push(k); out }
#[total]
pub fn added(out: &mut Vec<u64>, n: u64) { out.push(n); }
#[total]
pub fn failed(n: u64) -> u64 { side::turned(n) ^ fail(n) }
#[total]
pub fn less(n: u64) -> u64 { tiny(n) }
#[total]
pub fn least(n: u64) -> u64 { tiny(n) & turned(n) }
"""
_FACE = "pub fn turned(n: u64) -> u64 { n ^ 1 } pub fn fail(n: u64) -> u64 { n ^ 2 } pub fn other(n: u64) -> u64 { n ^ 3 }"
_SMALL = "pub fn tiny(n: u64) -> u64 { n & 1 } pub fn huge(n: u64) -> u64 { n & 2 }"
SUMS = Unit(
    name="sums",
    generic=True,
    rust={"sums": "crates/scx-mass/src/sums.rs", "face": "crates/scx-mass/src/face.rs", "small": "crates/scx-num/src/small.rs"},
    rattle={"lib": "proofs/sums/src/lib.rt", "face_": "proofs/sums/src/face.rt", "small_": "proofs/small/src/lib.rt"},
    functions={
        **{("lib", n): "sums" for n in ("listed", "added", "failed", "less", "least")},
        **{("face_", n): "face" for n in ("turned", "fail", "other")},
        **{("small_", n): "small" for n in ("tiny", "huge")},
    },
    imports={"sums": {"tiny": "scx_num::small", "Curve": "scx_curve", "side": "crate::face as side", "fail": "crate::face"}},
    fixed={},
    heads={"lib": "use small::tiny; use crate::face::{self as side, fail, turned};", "face_": "", "small_": ""},
    text={
        **{"sums": SUMS_RUST, "lib": SUMS_RATTLE, "face": _FACE, "face_": _FACE.replace("pub fn", "#[total] pub fn")},
        **{"small": _SMALL, "small_": _SMALL.replace("pub fn", "#[total] pub fn")},
    },
)
SUMS_FINE = (
    (126, "sums", ("use crate::face::{self as side, fail};", "use crate::face::fail; use crate::{face::{self as side}};")),
    (127, "*", ("let mut out = Vec::with_capacity(3);", "let mut out = Vec::new();")),
    (127, "*", ("let mut out = Vec::with_capacity(3);", "let mut out = vec![n, 3];")),
    (127, "*", ("let mut out = Vec::with_capacity(3);", "let mut out: Vec<u64> = made(n);")),
    (127, "*", ("out: &mut Vec<u64>, n", "mut out: Vec<u64>, n")),
)
_PUSH = "`push` can be `Heap::push` in Rust"
SUMS_WRONG = (
    (126, "sums", "use crate::face::{self as side, fail};", "use crate::side::{self as side, fail};", "which no unit has in `imports`"),
    (126, "sums", "use crate::face::{self as side, fail};", "use crate::face::{other as side, fail};", "which no unit has in `imports`"),
    (126, "sums", "use crate::face::{self as side, fail};", "use scx_num::face::{self as side, fail};", "which no unit has in `imports`"),
    (126, "lib", "self as side, fail, turned", "self as side, other as fail, turned", "no unit compares the two"),
    (126, "lib", "side::turned(n) ^", "side::other(n) ^", "the bodies"),
    (126, "sums", "crate::face::turned(n)", "scx_num::face::turned(n)", "no unit compares the two"),
    (126, "sums", "scx_num::small::tiny(n) &", "crate::small::tiny(n) &", "no unit compares the two"),
    (126, "sums", "use scx_num::small::tiny;", "use crate::small::tiny;", "which no unit has in `imports`"),
    (127, "*", "let mut out = Vec::with_capacity(3);", "let mut out = made(3);", _PUSH),
    (127, "*", "let mut out = Vec::with_capacity(3);", "let mut out = Vec::with_capacity(3).made();", _PUSH),
    (127, "*", "let mut out = Vec::with_capacity(3);", "let mut out: Rows = made(3);", _PUSH),
    (127, "*", "let mut out = Vec::with_capacity(3);", "let mut out: [Vec<u64>; 3] = made(3);", _PUSH),
    (127, "*", "let mut out = Vec::with_capacity(3);", "let mut out = Rows::with_capacity(3);", _PUSH),
    (127, "*", "let k = n & 7;", "let k = n & 7; let mut out = made(out);", _PUSH),
    (127, "*", "let k = n & 7;", "let k = n & 7; if let Some(out) = made(k) { out.push(n); }", _PUSH),
    (127, "*", "let k = n & 7; out.push(k);", "let k = n & 7; made(|out| out.push(k));", _PUSH),
    (127, "*", "let k = n & 7; out.push(k);", "let k = n & 7; out.cells.push(k);", _PUSH),
    (127, "*", "let k = n & 7; out.push(k);", "let k = n & 7; k.out.push(k);", _PUSH),
    (127, "*", "let k = n & 7; out.push(k);", "let k = n & 7; out[0].push(k);", _PUSH),
    (127, "*", "out: &mut Vec<u64>, n", "out: &mut Rows, n", _PUSH),
    (127, "*", "out: &mut Vec<u64>, n", "out: &mut [Vec<u64>], n", _PUSH),
    (127, "*", "{ out.push(n); }", "{ let out = made(out); out.push(n); }", _PUSH),
    (127, "sums", "    fn push(&mut self, k: u64) { self.seq += k; }\n", "    fn pull(&mut self, k: u64) { self.seq += k; }\n } pub trait Push { fn push(&mut self, k: u64); } impl Push for Vec<u64> { fn push(&mut self, k: u64) { } ", "`push` can be `Push::push` in Rust"),
)

ROOTS_RUST = """
pub trait Root: Copy { fn sqrt(self) -> Self; }
impl Root for f64 { #[inline] fn sqrt(self) -> Self { f64::sqrt(self) } }
pub fn size(x: f64, y: f64) -> f64 { f64::abs(f64::mul_add(x, x, y)) + 1.0 }
pub fn placed(v: &mut [f64]) { v.sort_by(f64::total_cmp); }
pub fn sorted(v: &[f64]) -> Vec<f64> { let mut out = v.to_vec(); out.sort_by(f64::total_cmp); out }
"""
ROOTS_RATTLE = """
pub trait Root: Copy { fn sqrt(self) -> Self; }
impl Root for Real { #[total] #[inline] fn sqrt(self) -> Self { Real::sqrt(self) } }
#[total]
pub fn size(x: Real, y: Real) -> Real { Real::abs(Real::mul_add(x, x, y)) + 1.0 }
trait AnyOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }
impl AnyOrder for Real { #[total] fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }
trait Order: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }
impl Order for Real { #[total] fn total_cmp(&self, other: &Real) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }
#[total]
fn sort_floats(xs: &mut [Real]) ensures { specs.HasSameItems xs } {
    if xs.iter().any(|x| x.is_nan()) { xs.sort_by(AnyOrder::total_cmp); } else { xs.sort_by(Order::total_cmp); }
}
#[total]
pub fn placed(v: &mut [Real]) { sort_floats(v); }
#[total]
pub fn sorted(v: &[Real]) -> Vec<Real> { let mut out = v.to_vec(); sort_floats(&mut out); out }
"""
_ORDER = "{ fn total_cmp(&self, other: &NUMBER) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }"
_BRANCHES = "if xs.iter().any(|x| { x.is_nan() }) { xs.sort_by(AnyOrder::total_cmp); } else { xs.sort_by(Order::total_cmp); }"
ROOTS = Unit(
    name="roots",
    generic=True,
    rust={"roots": "crates/scx-num/src/roots.rs"},
    rattle={"lib": "proofs/roots/src/lib.rt"},
    functions={("lib", n): "roots" for n in ("size", "<f64 as Root>::sqrt", "placed", "sorted")},
    imports={},
    fixed={("lib", "sort_floats"): f"fn sort_floats(xs: &mut [Real]) {{ {_BRANCHES} }}"},
    heads={"lib": "use core::cmp::Ordering; use core::num::MaybeNan; use std::vec::Vec; type Real = MaybeNan<f64>;"},
    rattle_only={
        **{("lib", n): f"trait {n}: Copy {{ fn total_cmp(&self, other: &Self) -> Ordering; }}" for n in ("AnyOrder", "Order")},
        ("lib", "<f64 as AnyOrder>"): f"impl AnyOrder for f64 {_ORDER.replace('NUMBER', 'Self')}",
        ("lib", "<f64 as Order>"): f"impl Order for f64 {_ORDER.replace('NUMBER', 'f64')}",
    },
    traits={("lib", "Root"): ("roots", ("sqrt",), ())},
    impls={("lib", "<f64 as Root>"): ("roots", ())},
    text={"roots": ROOTS_RUST, "lib": "use core::cmp::Ordering;\nuse core::num::MaybeNan;\nuse std::vec::Vec;\ntype Real = MaybeNan<f64>;" + ROOTS_RATTLE},
)
ROOTS_FINE = (
    (128, "*", ("::abs(", "::floor(")),
    (130, "lib", ("{ sort_floats(v); }", "{ v.sort_by(Real::total_cmp); }")),
)
ROOTS_WRONG = (
    (128, "lib", "Real::sqrt(self)", "Real::abs(self)", "the bodies"),
    (128, "lib", "Real::sqrt(self)", "Root::sqrt(self)", "the bodies"),
    (128, "lib", "Real::sqrt(self)", "self.sqrt()", "the bodies"),
    (128, "*", "::abs(", "::signum(", "the bodies"),  # Only a trait can give this name.
    (128, "lib", "Real::abs(", "crate::Real::abs(", "the bodies"),
    (128, "lib", "type Real = MaybeNan<f64>;", "type Real = MaybeNan<f32>;", "no unit compares the two"),
    (128, "lib", "use core::num::MaybeNan;", "use other::MaybeNan;", "no unit compares the two"),
    (128, "lib", "#[total]\npub fn size", "impl Real { #[total] fn mul_add(self, a: Self, b: Self) -> Self { a } }\n#[total]\npub fn size", "no unit compares the two"),
    (130, "roots", "{ v.sort_by(f64::total_cmp); }", "{ v.sort_unstable_by(f64::total_cmp); }", "the bodies"),
    (130, "roots", "{ v.sort_by(f64::total_cmp); }", "{ v.sort_by(f64::partial_cmp); }", "the bodies"),
    (130, "roots", "out.sort_by(f64::total_cmp); out }", "v.sort_by(f64::total_cmp); out }", "the bodies"),
    (130, "lib", "sort_floats(&mut out);", "sort_floats(&mut out[1..]);", "the bodies"),
    (130, "lib", "{ sort_floats(v); }", "{ let sort_floats = other; sort_floats(v); }", "the bodies"),
    (130, "lib", "{ sort_floats(v); }", "{ crate::sort_floats(v); }", "the bodies"),
    (130, "lib", "any(|x| x.is_nan())", "any(|x| !x.is_nan())", "sort_floats"),
    (130, "lib", "xs.sort_by(Order::total_cmp)", "xs.sort_by(Other::total_cmp)", "sort_floats"),
)


SPELT_RUST = """
pub fn seen(o: &Option<usize>, lists: &mut Vec<Vec<usize>>, x: usize) { if let Some(list) = o.and_then(|p| lists.get_mut(p)) { list.push(x); } }
pub fn placed(v: &mut Vec<f64>, new: f64) -> usize {
    let mut at = None;
    for (n, x) in v.iter_mut().enumerate() { if *x > new { at = Some(n); break; } *x = 0.0; }
    let at = at.unwrap_or(v.len());
    at
}
pub fn all(maps: &[Vec<f64>], p: usize) -> f64 { let mut s = 0.0; for x in maps.get(p).into_iter().flatten() { s += x; } s }
pub fn put(v: &mut [f64], r: usize, s: usize, x: f64) { if r <= s && let Some(y) = r.checked_add(s).and_then(|i| v.get_mut(i)) { *y = x; } }
pub fn total(v: &[f64]) -> f64 { v.iter().map(|x| x * 2.0).sum::<f64>() }
pub fn square(x: f64) -> f64 { crate::fmath::powi(x, 2) }
"""
SPELT_RATTLE = """
#[total]
pub fn seen(o: &Option<usize>, lists: &mut Vec<Vec<usize>>, x: usize) { if let Some(p) = *o { if let Some(list) = lists.get_mut(p) { list.push(x); } } }
#[total]
pub fn placed(v: &mut Vec<Real>, new: Real) -> usize {
    let mut at = None;
    let mut n = 0;
    for x in v.iter_mut() { if *x > new { at = Some(n); break; } *x = 0.0; n += 1; }
    let at = at.unwrap_or(v.len());
    at
}
#[total]
pub fn all(maps: &[Vec<Real>], p: usize) -> Real { let mut s = 0.0; if let Some(row) = maps.get(p) { for x in row { s += x; } } s }
#[total]
pub fn put(v: &mut [Real], r: usize, s: usize, x: Real) {
    if r <= s { if let Some(y) = match r.checked_add(s) { Some(i) => v.get_mut(i), None => None, } { *y = x; } }
}
#[total]
pub fn total(v: &[Real]) -> Real { v.iter().map(|x| x * 2.0).fold(-0.0, |s: Real, t: Real| s + t) }
#[total]
pub fn square(x: Real) -> Real { MaybeNan::new(f64::from_bits(fmath_powi::powi(f64::from_bits(x.to_bits()), 2).to_bits())) }
"""
SPELT = Unit(
    name="spelt",
    generic=True,
    rust={"spelt": "crates/scx-num/src/spelt.rs"},
    rattle={"lib": "proofs/spelt/src/lib.rt"},
    functions={("lib", n): "spelt" for n in ("seen", "placed", "all", "put", "total", "square")},
    imports={},
    fixed={},
    heads={"lib": "use core::num::MaybeNan; use std::vec::Vec; type Real = MaybeNan<f64>;"},
    text={"spelt": SPELT_RUST, "lib": "use core::num::MaybeNan;\nuse std::vec::Vec;\ntype Real = MaybeNan<f64>;" + SPELT_RATTLE},
)
SPELT_FINE = (
    (131, "lib", ("if let Some(p) = *o { if let Some(list) = lists.get_mut(p) { list.push(x); } }", "if let Some(list) = o.and_then(|p| lists.get_mut(p)) { list.push(x); }")),
    (132, "*", ("v.iter_mut()", "v.iter()"), ("*x = 0.0;", "if *x < new { break; }")),
    (132, "lib", ("let mut n = 0;\n    for x in v.iter_mut() {", "for (n, x) in v.iter_mut().enumerate() {"), ("*x = 0.0; n += 1;", "*x = 0.0;")),
    (133, "*", ("s += x;", "if x > &s { break; }")),
    (134, "lib", ("None => None, }", "None => None }")),
    (135, "*", ("if r <= s", "if r <= s && s != 7")),
    (81, "lib", ("t: Real| s + t", "t| s + t")),
    (57, "*", (", 2)", ", 7)")),
)
SPELT_WRONG = (
    (131, "lib", "list.push(x); } }", "list.push(x); } else { lists.clear(); } }", "the bodies"),
    (131, "lib", "list.push(x); } }", "list.push(x); } } else { lists.clear(); }", "the bodies"),
    (131, "lib", "list.push(x); } }", "list.push(x); } lists.clear(); }", "the bodies"),
    (131, "*", "list.push(x);", "list.push(p);", "the bodies"),
    (131, "lib", "lists.get_mut(p)", "lists.get_mut(x)", "the bodies"),
    (131, "lib", "Some(p) = *o", "Some(p) = Some(x)", "the bodies"),
    (132, "lib", "let mut n = 0;", "let mut n = 1;", "the bodies"),
    (132, "lib", "n += 1;", "n += 2;", "the bodies"),
    (132, "lib", "*x = 0.0; n += 1;", "n += 1; *x = 0.0;", "the bodies"),
    (132, "lib", "at = Some(n);", "at = Some(n + 1);", "the bodies"),
    (132, "*", "*x = 0.0;", "if *x < new { continue; } *x = 0.0;", "the bodies"),
    (132, "*", "at = Some(n); break;", "let at = Some(n); break;", "the bodies"),
    (132, "*", "unwrap_or(v.len());", "unwrap_or(7);", "the bodies"),
    (132, "lib", "let at = at.unwrap_or(v.len());", "let at = at.unwrap_or(n);", "the bodies"),
    (132, "lib", "unwrap_or(v.len());\n    at", "unwrap_or(v.len());\n    at + n", "the bodies"),
    (132, "lib", "for x in v.iter_mut()", "for x in v.iter_mut().skip(1)", "the bodies"),
    (133, "lib", "s += x; } }", "s += x; } } else { s = 1.0; }", "the bodies"),
    (133, "lib", "s += x; } }", "s += x; } s = 1.0; }", "the bodies"),
    (133, "lib", "in row {", "in row.iter().rev() {", "the bodies"),
    (133, "*", "s += x;", "s += x + row[0];", "the bodies"),
    (133, "lib", "maps.get(p) {", "maps.get(p + 1) {", "the bodies"),
    (134, "lib", "None => None", "None => v.first_mut()", "the bodies"),
    (134, "lib", "=> v.get_mut(i)", "=> v.get_mut(r)", "the bodies"),
    (134, "lib", "=> v.get_mut(i)", "=> { return; }", "the bodies"),
    (134, "lib", "match r.checked_add(s)", "match r + s.checked_add(s)", "the bodies"),
    (134, "lib", "Some(i) => v", "Some(i) if i > r => v", "the bodies"),
    (135, "lib", "*y = x; } }", "*y = x; } else { v.reverse(); } }", "the bodies"),
    (135, "lib", "*y = x; } }", "*y = x; } } else { v.reverse(); }", "the bodies"),
    (135, "*", "if r <= s", "if r <= s || s == 7", "the bodies"),
    (135, "*", "if r <= s", "if r <= s.pow(2)", "the bodies"),
    (81, "lib", "t: Real| s + t", "t: Real| t + s", "the bodies"),
    (81, "lib", "fold(-0.0", "fold(0.0", "the bodies"),
    (57, "lib", ", 2)", ", 3)", "the bodies"),
    (57, "lib", ", 2)", ", 2 + 0)", "the bodies"),
    (57, "lib", ", 2)", ", 2.0)", "the bodies"),
)


SIZED_RUST = """
const TOP_: usize = 3;
pub(crate) const LONG: usize = len(TOP_);
pub(crate) const SHORT: usize = len(1);
pub(crate) const fn len(n: usize) -> usize { (n + 1) * (n + 2) / 2 }
#[derive(Clone, Copy, Debug)]
pub(crate) struct Row<const L: usize = LONG> { n: usize, c: [f64; L] }
impl<const L: usize> Row<L> {
    pub(crate) const TOP: usize = L - 1;
    const ZEROS: [usize; L] = [0; L];
    pub(crate) fn of(x: f64) -> Self { Self { n: Self::TOP, c: [x; L] } }
    pub(crate) fn first(&self) -> usize { let z = &Self::ZEROS; z[0] + self.n }
}
"""
SIZED_USER = """
use crate::sized::{LONG, Row, SHORT};
type Pair<const L: usize = LONG> = (Row<L>, Row<L>);
struct Held<const L: usize> { row: Row<L> }
fn kept(p: &Pair) -> usize { p.1.first() }
fn both<const D: usize, const L: usize>(p: &Pair<L>, x: [f64; D]) -> usize { p.0.first() + D }
pub fn used(x: f64) -> usize { let held = Held { row: Row::<SHORT>::of(x) }; both::<2, LONG>(&(Row::of(x), Row::of(x)), [x; 2]) + held.row.first() }
"""
SIZED_RATTLE = """
const TOP_: usize = 3;
pub const LONG: usize = len(TOP_);
pub const SHORT: usize = len(1);
#[total]
pub const fn len(n: usize) -> usize { (n + 1) * (n + 2) / 2 }
pub trait Capacity<const L: usize> { ghost few: { 1 ≤ L }; }
impl Capacity<10> for () { ghost few = { specs.few_long }; }
impl Capacity<3> for () { ghost few = { specs.few_short }; }
#[derive(Clone, Copy)]
pub struct Row<const L: usize = LONG> { n: usize, c: [Real; L] }
impl<const L: usize> Row<L>
where
    (): Capacity<L>,
{
    #[total]
    pub const fn TOP() -> usize ensures { result ≡ L - 1 } { L - 1 }
    #[total]
    const fn ZEROS() -> [usize; L] { [0; L] }
    #[total]
    pub fn of(x: Real) -> Self { Self { n: Self::TOP(), c: [x; L] } }
    #[total]
    pub fn first(&self) -> usize { let z = &Self::ZEROS(); z[0] + self.n }
}
"""
SIZED = Unit(
    name="sized",
    generic=True,
    rust={"sized": "crates/scx-num/src/sized.rs", "user": "crates/scx-num/src/user.rs"},
    rattle={"lib": "proofs/sized/src/lib.rt"},
    functions={("lib", n): "sized" for n in ("len", "Row::of", "Row::first")},
    imports={},
    fixed={},
    heads={"lib": "use core::num::MaybeNan; type Real = MaybeNan<f64>; impl<const L: usize> Row<L> {}"},
    structs={("lib", "Row"): "sized"},
    consts={("lib", n): "sized" for n in ("TOP_", "LONG", "SHORT", "Row::TOP", "Row::ZEROS")},
    capacities={("lib", "Capacity"): ("sized", "Row")},
    text={"sized": SIZED_RUST, "user": SIZED_USER, "lib": "use core::num::MaybeNan;\ntype Real = MaybeNan<f64>;" + SIZED_RATTLE},
)
SIZED_FINE = (
    (136, "user", ("Row::<SHORT>::of", "Row::<3>::of")),  # The same number.
    (136, "user", ("[x; 2]) + held", "[x; 2]) + usize::from(LONG < SHORT) + held")),
    (136, "lib", ("where\n    (): Capacity<L>,\n", "where (): Capacity<L>\n")),
    (136, "lib", ("impl Capacity<3> for ()", "impl Capacity<7> for () { ghost few = { specs.few_7 }; }\nimpl Capacity<3> for ()")),
    (137, "lib", ("pub const fn TOP() -> usize ensures { result ≡ L - 1 } { L - 1 }", "pub const fn TOP() -> usize { L - 1 }")),
)
SIZED_WRONG = (
    (136, "lib", "impl Capacity<3> for () { ghost few = { specs.few_short }; }", "", "Rattle has no `impl Capacity<3>"),
    (136, "user", "Row::<SHORT>::of", "Row::<7>::of", "Rattle has no `impl Capacity<7>"),
    (136, "user", "Row::<SHORT>::of", "Row::<{ SHORT + 1 }>::of", "has a form that no rule covers"),
    (136, "user", "both::<2, LONG>", "both::<2, 4>", "Rattle has no `impl Capacity<4>"),
    (136, "user", "Pair<const L: usize = LONG>", "Pair<const L: usize = 5>", "Rattle has no `impl Capacity<5>"),
    (136, "user", "x: [f64; D]", "x: [f64; L]", "has another use of `L`"),  # An array gives the number.
    (136, "user", "{ row: Row<L> }", "{ row: Row<L>, x: [f64; L] }", "has another use of `L`"),
    (136, "user", "fn both<", "pub fn both<", "is `pub`"),
    (136, "user", "LONG, Row, SHORT}", "LONG, Row as Line, SHORT}", "gets another name"),
    (136, "user", "LONG, Row, SHORT};", "LONG, Row}; const SHORT: usize = 3;", "is not a constant of the file"),
    (136, "user", "pub fn used", "macro_rules! row { ($n:tt) => { Row::<$n>::of(0.0) } }\npub fn used", "a macro has it"),
    (136, "sized", "pub(crate) struct Row", "pub struct Row", "it is `pub`"),
    (136, "sized", "{ n: usize, c: [f64; L] }", "{ n: usize, pub(crate) c: [f64; L] }", "it is `pub`"),
    (136, "sized", "fn first(&self)", "fn first(&self, x: [u8; L])", "has another use of `L`"),
    (136, "sized", "let z = &Self::ZEROS;", "let z = &Self::ZEROS; let r = Row { n: 0, c: [0.0; 7] };", "not in the head of an item"),
    (136, "sized", "(n + 1) * (n + 2) / 2", "(n + 1) * (n + 2)", "Rattle has no `impl Capacity<20>"),
    (136, "user", "Row::<SHORT>::of(x)", "Row::<SHORT>::of(Row::<SHORT>::ZEROS[0] as f64)", "a use that is not `Self::ZEROS`"),
    (136, "lib", "{ ghost few: { 1 ≤ L }; }", "{ ghost few: { 1 ≤ L }; fn first(&self) -> usize { 0 } }", "not `ghost`"),
    (136, "lib", "Capacity<3> for () {", "Capacity<3> for () { fn first(&self) -> usize { 0 }", "not `ghost`"),
    (136, "lib", "Capacity<3> for ()", "Capacity<3> for u8", "has a form that no rule covers"),
    (136, "lib", "Capacity<3> for ()", "Capacity<10> for ()", "one two times"),
    (136, "lib", "    (): Capacity<L>,\n", "    (): Capacity<LONG>,\n", "not for `Row<LONG>`"),
    (136, "lib", "    (): Capacity<L>,\n", "    u8: Capacity<L>,\n", "has another use"),
    (136, "lib", "pub fn first(&self) -> usize {", "pub fn first(&self) -> usize where (): Capacity<L> {", "is not on an `impl`"),
    (137, "lib", "{ L - 1 }\n", "{ L - 2 }\n", "Row::TOP"),
    (137, "lib", "{ [0; L] }", "{ [1; L] }", "Row::ZEROS"),
    (137, "lib", "{ [0; L] }", "{ let x = 0; [x; L] }", "one expression"),
    (137, "lib", "#[total]\n    const fn ZEROS", "const fn ZEROS", "`#[total]`"),
    (137, "lib", "const fn ZEROS()", "fn ZEROS()", "one expression"),
    (137, "lib", "&Self::ZEROS();", "&Self::ZEROS;", "a use that is not `Self::ZEROS()`"),
    (137, "lib", "&Self::ZEROS();", "&Row::<3>::ZEROS();", "a use that is not `Self::ZEROS()`"),
    (137, "lib", "Self::TOP()", "Self::ZEROS()[0]", "Row::of"),
)


PLACED_RUST = """
use core::ops::ControlFlow;
use scx_num::span3::Span3;
pub trait Bounds: Copy { type Axis: Copy + 'static; const AXES: &'static [Self::Axis]; fn lo(&self, axis: Self::Axis) -> f64; fn union(&self, other: &Self) -> Self; }
impl Bounds for Span3 { type Axis = usize; const AXES: &'static [usize] = &[0, 1]; fn lo(&self, axis: usize) -> f64 { if axis == 0 { self.x_min() } else { self.y_min() } } fn union(&self, other: &Self) -> Self { if self.x_min() < other.x_min() { *self } else { *other } } }
pub fn has_nan<B: Bounds>(b: &B) -> bool { B::AXES.iter().any(|&a| b.lo(a).is_nan()) }
pub fn key(x: f64, index: usize) -> u128 { let bits = x.to_bits(); let flip = ((bits as i64 >> 63) as u64) | (1 << 63); (u128::from(bits ^ flip) << 64) | index as u128 }
pub fn index_of(key: u128) -> usize { let i = key as usize; i }
pub fn width(ends: &(f64, f64)) -> f64 { let (lo, hi) = ends; hi - lo }
pub fn union_of<'a, B: Bounds + 'a>(mut boxes: impl Iterator<Item = &'a B>) -> Option<B> { let first = *boxes.next()?; Some(boxes.fold(first, |u, b| u.union(b))) }
pub fn at(v: &[f64]) -> impl Iterator<Item = &f64> + Clone { v.iter() }
pub fn asked<E>(n: usize, go_on: &mut impl FnMut() -> Result<(), E>) -> Result<usize, E> { go_on()?; Ok(n) }
pub fn copied(v: &[f64], out: &mut Vec<f64>) { let mut offer = |x: f64, y: f64| { out.push(x * y); }; at(v).for_each(|y| offer(2.0, *y)); }
pub fn shown(v: &[usize], mut visit: impl FnMut(usize) -> ControlFlow<usize>) -> ControlFlow<usize> { v.iter().try_for_each(|i| visit(*i)) }
pub fn same(v: &[usize], r: usize) -> bool { let n = r + 1; let one = if n > 7 { v.iter().all(|&x| other(x) == r) } else { false }; one }
pub fn other(x: usize) -> usize { x / 2 }
pub fn visit(v: &[usize], w: &[usize], n: usize) -> ControlFlow<usize> {
    let mut offer = |i: &usize| { if *i < n { ControlFlow::Continue(()) } else { ControlFlow::Break(*i) } };
    v.iter().try_for_each(&mut offer)?;
    w.iter().try_for_each(offer)
}
pub fn walk(v: &[usize], found: &mut Vec<usize>) { found.clear(); match each(v, |i, _| { found.push(i); ControlFlow::Continue(()) }) { ControlFlow::Continue(()) | ControlFlow::Break(()) => {} } found.sort_unstable(); }
pub fn each(v: &[usize], mut visit: impl FnMut(usize, &usize) -> ControlFlow<()>) -> ControlFlow<()> { for x in v { visit(*x, x)?; } ControlFlow::Continue(()) }
"""
PLACED_SPAN = """
#[derive(Clone, Copy)]
pub struct Pair { x: f64, y: f64 }
#[derive(Clone, Copy)]
pub struct Span3 { min: Pair, max: Pair }
impl Span3 {
    pub const fn x_min(&self) -> f64 { self.min.x }
    pub const fn y_min(&self) -> f64 { self.min.y }
}
"""
PLACED_RATTLE = """
const LEAST: Real = MaybeNan::new(f64::NEG_INFINITY);
#[derive(Clone, Copy)]
pub struct Pair { x: Real, y: Real }
#[derive(Clone, Copy)]
pub struct Span3 { min: Pair, max: Pair }
impl Span3 {
    #[total]
    pub const fn x_min(&self) -> Real { self.min.x }
    #[total]
    pub const fn y_min(&self) -> Real { self.min.y }
}
pub trait Bounds: Copy { type Axis: Copy + 'static; ghost axes: { List Self-Axis }; fn axes() -> &'static [Self::Axis] ensures { result.now ≡ axes }; fn lo(&self, axis: Self::Axis) -> Real; fn union(&self, other: &Self) -> Self; }
impl Bounds for Span3 { type Axis = usize; ghost axes = { specs.axes }; #[total] #[inline] fn axes() -> &'static [usize] { &[0, 1] } #[total] fn lo(&self, axis: usize) -> Real { if axis == 0 { self.x_min() } else { self.y_min() } } #[total] fn union(&self, other: &Self) -> Self { if self.x_min() < other.x_min() { *self } else { *other } } }
#[total]
pub fn has_nan<B: Bounds>(b: &B) -> bool { B::axes().iter().any(|&a| b.lo(a).is_nan()) }
#[total]
pub fn key(x: Real, index: usize) -> u128 { let bits = x.to_bits(); let flip = (bits.cast_signed() >> 63).cast_unsigned() | (1 << 63); (u128::from(bits ^ flip) << 64) | index as u128 }
#[total]
fn low_half(key: u128) -> usize ensures { result ≡ key % 2 ^ 64 } { (key % (1 << 64)) as usize }
#[total]
pub fn index_of(key: u128) -> usize { let i = low_half(key); i }
#[total]
pub fn width(ends: &(f64, f64)) -> Real { let (lo, hi) = ends; Real::new(*hi) - Real::new(*lo) }
#[total]
pub fn union_of<'a, B: Bounds + 'a>(mut boxes: impl Iterator<Item = &'a B> + Drop) -> Option<B> { let first = *boxes.next()?; Some(boxes.fold(first, |u, b| total_if { B-Bounds.union-total_if this-call u b } { u.union(b) })) }
#[total]
pub fn at(v: &[Real]) -> impl Iterator<Item = &Real> + Drop + Clone { v.iter() }
#[total]
pub fn asked<E: Drop, F: FnMut() -> Result<(), E> + Unconditional>(n: usize, go_on: &mut F) -> Result<usize, E> { go_on()?; Ok(n) }
#[total]
pub fn copied(v: &[Real], out: &mut Vec<Real>) { let mut offer = |x: Real, y: Real| { out.push(x * y); }; for y in at(v) { offer(2.0, *y); } }
#[total]
pub fn shown(v: &[usize], mut visit: impl FnMut(usize) -> ControlFlow<usize> + Drop + Unconditional) -> ControlFlow<usize> { for i in v.iter() { visit(*i)?; } ControlFlow::Continue(()) }
#[total]
pub fn same(v: &[usize], r: usize) -> bool { let n = r + 1; let one = if n > 7 { let mut one = true; for &x in v.iter() { if other(x) != r { one = false; break; } } one } else { false }; one }
#[total]
pub fn other(x: usize) -> usize { x / 2 }
#[total]
fn try_for_each<I: Iterator + Drop, T: Drop, F: FnMut(I::Item) -> ControlFlow<T> + Unconditional>(mut items: I, f: &mut F) -> ControlFlow<T> { while let Some(item) = items.next() { if let ControlFlow::Break(stop) = f(item) { return ControlFlow::Break(stop); } } ControlFlow::Continue(()) }
#[total]
pub fn visit(v: &[usize], w: &[usize], n: usize) -> ControlFlow<usize> {
    let mut offer = |i: &usize| { if *i < n { ControlFlow::Continue(()) } else { ControlFlow::Break(*i) } };
    try_for_each(v.iter(), &mut offer)?;
    try_for_each(w.iter(), &mut offer)
}
struct Finding<'f> { found: &'f mut Vec<usize>, }
impl<'f, level m> Drop<m> for Finding<'f> { ghost dropped = { λ it. it }; fn drop(&mut self); }
impl<'f, level m, T: Copy> FnMut<m, (usize, T)> for Finding<'f> { type Output = ControlFlow<()>; ghost post = { λ it. it }; #[total] fn call_mut(&mut self, x: (usize, T)) -> ControlFlow<()> { self.found.push(x.0); ControlFlow::Continue(()) } }
#[total]
pub fn walk(v: &[usize], found: &mut Vec<usize>) { found.clear(); match each(v, Finding { found }) { ControlFlow::Continue(()) | ControlFlow::Break(()) => {} } found.sort_unstable(); }
#[total]
pub fn each(v: &[usize], mut visit: impl FnMut(usize, &usize) -> ControlFlow<()> + Drop + Unconditional) -> ControlFlow<()> { for x in v { visit(*x, x)?; } ControlFlow::Continue(()) }
"""
_PLACED_USES = "use core::marker::Unconditional;\nuse core::num::MaybeNan;\nuse core::ops::ControlFlow;\nuse std::vec::Vec;\ntype Real = MaybeNan<f64>;"
PLACED = Unit(
    name="placed",
    generic=True,
    rust={"placed": "crates/scx-algo/src/placed.rs", "span3": "crates/scx-num/src/span3.rs"},
    rattle={"lib": "proofs/placed/src/lib.rt"},
    functions={("lib", n): "placed" for n in (
        "<Span3 as Bounds>::lo", "<Span3 as Bounds>::union", "has_nan", "key", "index_of", "width", "union_of", "at", "asked", "copied", "shown", "same", "other", "visit", "walk", "each",
    )} | {("lib", f"Span3::{n}"): "span3" for n in ("x_min", "y_min")},
    structs={("lib", n): "span3" for n in ("Pair", "Span3")},
    imports={"placed": {"ControlFlow": "core::ops", "Span3": "scx_num::span3"}},
    fixed={
        ("lib", "low_half"): "fn low_half(key: u128) -> usize { (key % (1 << 64)) as usize }",
        ("lib", "try_for_each"): "fn try_for_each<I: Iterator, T>(items: mut I, f: &mut impl FnMut(I::Item) -> ControlFlow<T>) -> ControlFlow<T>"
        " { while let Some(item) = items.next() { if let ControlFlow::Break(stop) = f(item) { return ControlFlow::Break(stop); } } ControlFlow::Continue(()) }",
    },
    heads={"lib": '#![targets("x86_64-linux")] ' + _PLACED_USES + " impl Span3 {}"},
    trait_consts={("lib", "Bounds::axes"): "AXES"},
    traits={("lib", "Bounds"): ("placed", ("Axis", "AXES", "lo", "union"), ())},
    impls={("lib", "<Span3 as Bounds>"): ("placed", ())},
    rattle_only={
        ("lib", "<Finding<'f> as Drop>"): "impl<'f> Drop for Finding<'f> { fn drop(&mut self); }",
        ("lib", "<Finding<'f> as FnMut<(usize, T)>>"): "impl<'f, T: Copy> FnMut<(usize, T)> for Finding<'f> { type Output = ControlFlow<()>;"
        " fn call_mut(&mut self, x: (usize, T)) -> ControlFlow<()> { self.found.push(x.0); ControlFlow::Continue(()) } }",
    },
    helpers={("lib", "struct Finding"): "`walk` uses it", ("lib", "const LEAST"): "only the proof uses it"},
    text={"placed": PLACED_RUST, "span3": PLACED_SPAN, "lib": '#![targets("x86_64-linux")]\n' + _PLACED_USES + PLACED_RATTLE},
)
PLACED_FINE = (
    (142, "lib", ("for y in at(v) { offer(2.0, *y); }", "at(v).for_each(|y| offer(2.0, *y));")),
    (142, "placed", ("at(v).for_each(|y| offer(2.0, *y));", "for y in at(v) { offer(2.0, *y); }")),
    (143, "placed", ("try_for_each(offer)", "try_for_each(&mut offer)")),
)
PLACED_WRONG = (
    (138, "lib", "{ &[0, 1] }", "{ &[1, 0] }", "AXES"),
    (138, "lib", "fn axes() -> &'static [usize] { &[0, 1] }", "fn axes() -> &'static [usize] { let v = &[0, 1]; v }", "one expression"),
    (138, "lib", "#[total] #[inline] fn axes()", "#[partial] #[inline] fn axes()", "must be `#[total]`"),
    (138, "lib", "B::axes().iter()", "Span3::axes().iter()", "with a type parameter `B: Bounds`"),
    (138, "lib", "#[total]\npub fn other", "pub struct Row { n: usize }\nimpl Row { #[total] fn axes() -> usize { 0 } }\n#[total]\npub fn other", "not the only item"),
    (138, "lib", "B: Bounds>(b: &B)", "B: Bounds + Clone>(b: &B)", "with a type parameter `B: Bounds`"),
    (138, "placed", "B::AXES.iter()", "B::LAST.iter()", "has_nan"),
    (139, "lib", ">> 63).cast_unsigned()", ">> 62).cast_unsigned()", "the bodies"),
    (139, "lib", "(bits.cast_signed() >> 63).cast_unsigned()", "(bits.cast_signed() >> 63).cast_signed()", "the bodies"),
    (139, "lib", "(bits.cast_signed() >> 63).cast_unsigned()", "bits >> 63", "the bodies"),
    (139, "*", "let bits = x.to_bits();", "let bits = x.to_bits() >> 32;", "the bodies"),  # Then no text shows the type.
    (139, "*", "let bits = x.to_bits(); let", "let bits = 7; let", "the bodies"),
    (140, "lib", "(key % (1 << 64)) as usize", "(key % (1 << 63)) as usize", "low_half"),
    (140, "lib", "let i = low_half(key);", "let i = low_half(key) + 1;", "the bodies"),
    (140, "placed", "let i = key as usize;", "let i = key as u32 as usize;", "the bodies"),
    (140, "lib", "let i = low_half(key);", "let low_half = other; let i = low_half(key);", "the bodies"),
    (141, "lib", "Real::new(*hi) - Real::new(*lo)", "Real::new(*lo) - Real::new(*hi)", "the bodies"),
    (141, "lib", "Real::new(*hi) - Real::new(*lo)", "Real::new(*hi) + Real::new(*lo)", "the bodies"),
    (142, "lib", "for y in at(v) {", "for y in at(v).rev() {", "the bodies"),
    (142, "lib", "{ offer(2.0, *y); }", "{ offer(2.0, *y); break; }", "the bodies"),
    (142, "placed", "at(v).for_each(|y| offer(2.0, *y));", "at(v).map(|y| offer(2.0, *y));", "the bodies"),
    (142, "lib", "{ visit(*i)?; } ControlFlow::Continue(())", "{ let _ = visit(*i); } ControlFlow::Continue(())", "the bodies"),
    (142, "lib", "{ visit(*i)?; } ControlFlow::Continue(())", "{ visit(*i)?; } ControlFlow::Break(0)", "the bodies"),
    (142, "placed", "v.iter().try_for_each(|i| visit(*i))", "let r = v.iter().try_for_each(|i| visit(*i)); r", "the bodies"),
    (142, "lib", "if other(x) != r {", "if other(x) == r {", "the bodies"),
    (142, "lib", "{ one = false; break; }", "{ one = false; }", "the bodies"),
    (142, "lib", "{ let mut one = true; for", "{ let mut one = false; for", "the bodies"),
    (142, "lib", "{ one = false; break; } } one }", "{ one = false; break; } } !one }", "the bodies"),
    (142, "placed", ".all(|&x| other(x) == r)", ".any(|&x| other(x) == r)", "the bodies"),
    (143, "lib", "ControlFlow::Break(stop) = f(item) { return", "ControlFlow::Break(stop) = f(item) { items.next(); return", "try_for_each"),
    (143, "lib", "try_for_each(v.iter(), &mut offer)?;", "try_for_each(w.iter(), &mut offer)?;", "the bodies"),
    (143, "lib", "try_for_each(v.iter(), &mut offer)?;", "try_for_each(v.iter(), &mut offer);", "the bodies"),
    (143, "placed", "let mut offer = |i: &usize|", "let mut offer = move |i: &usize|", "the bodies"),
    (143, "lib", "self.found.push(x.0);", "self.found.push(x.0 + 1);", "Finding"),
    (143, "lib", "Finding<'f> { found: &'f mut Vec<usize>, }", "Finding<'f> { found: &'f mut Vec<usize>, n: usize }", "the bodies"),
    (143, "placed", "{ found.push(i); ControlFlow", "{ found.insert(0, i); ControlFlow", "the bodies"),
    (143, "placed", "{ found.push(i); ControlFlow::Continue(()) }", "{ found.push(i); ControlFlow::Break(()) }", "the bodies"),
    (64, "lib", "FnMut() -> Result<(), E> + Unconditional", "FnMut() -> Result<usize, E> + Unconditional", "the types of the parameters"),
)

SPARED_RUST = """
#[derive(Debug, Clone, PartialEq)]
pub struct Grid { n: usize, c: Vec<f64> }
impl Grid {
    fn values(&self) -> &[f64] { &self.c }
    fn held(&self) -> Option<[f64; 2]> { if self.n != 2 { return None; } let mut out = [0.0; 2]; for (slot, &x) in out.iter_mut().zip(self.values()) { *slot = x; } Some(out) }
    pub fn times(&self, other: &Self) -> Option<f64> { if let Some(a) = self.held() { let b = if core::ptr::eq(self, other) { Some(a) } else { other.held() }; if let Some(b) = b { return Some(dot(&a, &b)); } } None }
    pub fn spread(&self, other: &Self) -> Vec<f64> { let mut out = vec![0.0; self.n + other.n]; for (i, &x) in self.c.iter().enumerate() { let Some(p) = out.get_mut(i..) else { continue; }; for (slot, &y) in p.iter_mut().zip(&other.c) { *slot += x * y; } } out }
}
fn dot(a: &[f64; 2], b: &[f64; 2]) -> f64 { a[0] * b[0] + a[1] * b[1] }
pub struct Turn { far: f64, made: u64 }
pub fn farther(t: &Turn, x: f64) -> bool { t.far > x }
pub fn turned(x: f64, made: u64) -> Turn { Turn { far: x.max(1.0), made } }
pub fn steps(v: &[usize], n: usize) -> Vec<usize> { let mut end = n; let out: Vec<usize> = v.iter().map(|x| { let y = stepped(x, end); end = y; y }).collect(); out }
fn stepped(x: &usize, n: usize) -> usize { if *x > n { *x } else { n } }
pub fn raised(w: &[usize], n: usize) -> Vec<usize> { let all: Vec<usize> = w.iter().map(|x| stepped(x, n)).collect(); let low: Vec<usize> = all.iter().map(|x| stepped(x, 1)).collect(); low }
pub fn twice(v: &[usize], n: usize) -> Result<usize, usize> { let out = nth(v, n).and_then(|x| nth(v, x)); out }
fn nth(v: &[usize], n: usize) -> Result<usize, usize> { if v.len() > n { Ok(v[n]) } else { Err(n) } }
pub fn without(a: &[[usize; 3]; 3], row: usize) -> [[usize; 2]; 2] { let mut m = [[0; 2]; 2]; let rows = a.iter().enumerate().filter(|&(i, _)| i != row); for (to, (_, of)) in m.iter_mut().zip(rows) { let cols = of.iter().skip(1); for (x, &y) in to.iter_mut().zip(cols) { *x = y; } } m }
pub fn over(n: usize) -> impl Fn(usize) -> usize { move |x| stepped(&x, n) }
"""
SPARED_RATTLE = """
#[derive(Debug, Clone, PartialEq)]
pub struct Grid { n: usize, c: Vec<Real> }
impl Grid {
    #[total]
    fn values(&self) -> &[Real] { &self.c }
    #[total]
    fn held(&self) -> Option<[Real; 2]> { if self.n != 2 { return None; } let mut out = [0.0; 2]; for (slot, &x) in out.iter_mut().zip(self.values()) { *slot = x; } Some(out) }
    #[total]
    pub fn times(&self, other: &Self) -> Option<Real> { if let Some(a) = self.held() { let b = other.held(); if let Some(b) = b { return Some(dot(&a, &b)); } } None }
    #[total]
    pub fn spread(&self, other: &Self) -> Vec<Real> { let mut out = vec![0.0; self.n + other.n]; for (i, &x) in self.c.iter().enumerate() { debug_assert!(i + other.c.len() <= out.len()); let Some(p) = out.get_mut(i..i + other.c.len()) else { continue; }; for (slot, &y) in p.iter_mut().zip(&other.c) { *slot += x * y; } } out }
}
#[total]
fn dot(a: &[Real; 2], b: &[Real; 2]) -> Real { a[0] * b[0] + a[1] * b[1] }
#[total]
fn plain(x: Real) -> f64 ensures { result ≡ x } { f64::from_bits(x.to_bits()) }
pub struct Turn { far: f64, made: u64 }
#[total]
pub fn farther(t: &Turn, x: Real) -> bool { MaybeNan::new(t.far) > x }
#[total]
pub fn turned(x: Real, made: u64) -> Turn { Turn { far: plain(x.max(1.0)), made } }
#[total]
pub fn steps(v: &[usize], n: usize) -> Vec<usize> { let mut end = n; let mut out: Vec<usize> = Vec::new(); for x in v.iter() { let y = stepped(x, end); end = y; out.push(y); } out }
#[total]
fn stepped(x: &usize, n: usize) -> usize { if *x > n { *x } else { n } }
#[total]
pub fn raised(w: &[usize], n: usize) -> Vec<usize> { let mut all: Vec<usize> = Vec::new(); for x in w.iter() { all.push(stepped(x, n)); } let low: Vec<usize> = all.iter().map(|x| stepped(x, 1)).collect(); low }
#[total]
pub fn twice(v: &[usize], n: usize) -> Result<usize, usize> { let out = match nth(v, n) { Ok(x) => nth(v, x), Err(y) => Err(y) }; out }
#[total]
fn nth(v: &[usize], n: usize) -> Result<usize, usize> { if v.len() > n { Ok(v[n]) } else { Err(n) } }
#[total]
pub fn without(a: &[[usize; 3]; 3], row: usize) -> [[usize; 2]; 2] { let mut m = [[0; 2]; 2]; let mut rows = a.iter().enumerate().filter(|&(i, _)| i != row); for to in m.iter_mut() { let Some((_, of)) = rows.next() else { break }; let mut cols = of.iter().skip(1); for x in to.iter_mut() { let Some(&y) = cols.next() else { break }; *x = y; } } m }
#[total]
pub fn over(n: usize) -> impl Fn(usize) -> usize + Drop + Unconditional { move |x| stepped(&x, n) }
"""
_SPARED_USES = "use core::num::MaybeNan;\nuse std::vec::Vec;\ntype Real = MaybeNan<f64>;"
SPARED = Unit(
    name="spared",
    generic=True,
    rust={"spared": "crates/scx-algo/src/spared.rs"},
    rattle={"lib": "proofs/spared/src/lib.rt"},
    functions={("lib", n): "spared" for n in ("Grid::values", "Grid::held", "Grid::times", "Grid::spread", "dot", "farther", "turned", "steps", "stepped", "raised", "twice", "nth", "without", "over")},
    structs={("lib", "Grid"): "spared", ("lib", "Turn"): "spared"},
    imports={},
    fixed={("lib", "plain"): "fn plain(x: Real) -> f64 { f64::from_bits(x.to_bits()) }"},
    heads={"lib": _SPARED_USES + " impl Grid {}"},
    text={"spared": SPARED_RUST, "lib": _SPARED_USES + SPARED_RATTLE},
)
SPARED_FINE = (
    (145, "spared", ("out.get_mut(i..) else", "out.get_mut(i..i + other.c.len()) else"), ("let Some(p) =", "debug_assert!(i + other.c.len() <= out.len()); let Some(p) =")),
    (147, "spared", ("let out: Vec<usize> = v.iter().map(|x| {", "let mut out: Vec<usize> = Vec::new(); for x in v.iter() {"), ("end = y; y }).collect();", "end = y; out.push(y); }")),
    (147, "spared", ("map(|x| stepped(x, n))", "map(|x| { stepped(x, n) })")),
    (147, "lib", ("let low: Vec<usize> = all.iter().map(|x| stepped(x, 1)).collect();", "let mut low: Vec<usize> = Vec::new(); for x in all.iter() { low.push(stepped(x, 1)); }")),
    (147, "*", ("stepped(x, n)", "stepped(x, next(&mut n))")),  # As in `B`: the closure and the loop write `n` in the same order.
    (148, "spared", ("nth(v, n).and_then(|x| nth(v, x));", "match nth(v, n) { Ok(x) => nth(v, x), Err(y) => Err(y) };")),
    (149, "spared", ("let rows = a", "let mut rows = a"), ("for (to, (_, of)) in m.iter_mut().zip(rows) {", "for to in m.iter_mut() { let Some((_, of)) = rows.next() else { break };")),
    (149, "lib", ("cols.next() else { break };", "cols.next() else { break; };")),
    (98, "lib", ("usize + Drop + Unconditional {", "usize {")),
)
SPARED_WRONG = (
    (144, "spared", "eq(self, other) { Some(a) }", "eq(self, other) { None }", "the bodies"),
    (144, "spared", "eq(self, other)", "eq(other, other)", "the bodies"),
    (144, "spared", "core::ptr::eq(self, other)", "self.n == other.n", "the bodies"),
    (144, "spared", "else { other.held() }", "else { self.held() }", "the bodies"),
    (144, "lib", "let b = other.held();", "let b = self.held();", "the bodies"),
    (144, "*", "if let Some(a) = self.held() {", "if let Some(a) = self.held() { let a = [1.0; 2];", "the bodies"),  # Then `a` has another value.
    (144, "*", "if let Some(a) = self.held() {", "if let Some(a) = other.held() {", "the bodies"),
    (144, "*", "{ n: usize, c", "{ n: usize, k: Cell<usize>, c", "the bodies"),  # Then a call can change the value.
    (144, "*", "self.values()) { *slot = x; }", "self.values()) { *slot = x * count(); }", "the bodies"),  # Nothing shows what `count` reads.
    (144, "*", "Some(out) }", "Some(self.next(out)) }", "the bodies"),
    (144, "*", "times(&self, other: &Self)", "times(&self, other: &impl Held)", "the bodies"),
    (144, "spared", "pub struct Grid", "mod core { } pub struct Grid", "the bodies"),
    (145, "lib", "debug_assert!(i + other.c.len() <= out.len());", "", "the bodies"),  # Then Rust can use a part of a row that Rattle does not use.
    (145, "lib", "debug_assert!(i + other.c.len() <=", "debug_assert!(i <=", "the bodies"),
    (145, "lib", "<= out.len());", "<= self.c.len());", "the bodies"),
    (145, "lib", "debug_assert!(i +", "let i = 0; debug_assert!(i +", "the bodies"),
    (145, "lib", "<= out.len());", "<= out.len()); let i = 0;", "the bodies"),
    (145, "lib", "get_mut(i..i +", "get_mut(i..1 +", "the bodies"),
    (145, "lib", "get_mut(i..i + other.c.len())", "get_mut(i..i + self.c.len())", "the bodies"),
    (145, "*", "p.iter_mut().zip(&other.c)", "p.iter_mut().zip(&self.c)", "the bodies"),
    (145, "*", "p.iter_mut().zip(&other.c)", "p.iter_mut().rev().zip(&other.c)", "the bodies"),
    (145, "*", "p.iter_mut().zip(&other.c)", "p.iter_mut().chain(&mut other.c)", "the bodies"),
    (145, "*", "{ *slot += x * y; }", "{ *slot += x * y; p.fill(0.0); }", "the bodies"),
    (145, "*", "let mut out = vec![0.0; self.n + other.n];", "let mut out = self.made(other);", "the bodies"),
    (145, "*", "spread(&self, other: &Self)", "spread(&self, other: &mut Self)", "the bodies"),
    (146, "lib", "MaybeNan::new(t.far) > x", "MaybeNan::new(t.far) < x", "the bodies"),
    (146, "lib", "MaybeNan::new(t.far) > x", "MaybeNan::new(x) > t.far", "the bodies"),
    (146, "lib", "plain(x.max(1.0))", "-plain(x.max(1.0))", "the bodies"),
    (146, "lib", "plain(x.max(1.0))", "plain(x) + 1.0", "the bodies"),
    (146, "lib", "{ f64::from_bits(x.to_bits()) }", "{ f64::from_bits(x.to_bits() + 1) }", "plain"),
    (146, "lib", "MaybeNan::new(t.far)", "Self::MaybeNan::new(t.far)", "the bodies"),
    (147, "spared", "v.iter().map(|x|", "v.iter().rev().map(|x|", "the bodies"),
    (147, "spared", "v.iter().map(|x|", "v.iter().flat_map(|x|", "the bodies"),
    (147, "spared", "end = y; y }", "end = y; end }", "the bodies"),
    (147, "*", "let y = stepped(x, end);", "let y = stepped(x, end); if y > 9 { return out; }", "the bodies"),  # In the closure, `return` only ends it.
    (147, "lib", "end = y; out.push(y);", "end = y; out.push(y); out.push(y);", "the bodies"),
    (147, "lib", "out.push(y);", "out.insert(0, y);", "the bodies"),
    (147, "lib", "end = y; out.push(y);", "out.push(y); end = y;", "the bodies"),
    (147, "lib", "= Vec::new(); for x in v", "= vec![0]; for x in v", "the bodies"),
    (147, "spared", "}).collect(); out }", "}).collect(); out.capacity(); out }", "the bodies"),
    (147, "spared", "let out: Vec<usize> = v", "let out: Option<usize> = v", "the bodies"),
    (147, "spared", "pub struct Turn", "struct Vec { n: usize } pub struct Turn", "steps"),
    (147, "*", "stepped(x, n)", "stepped(x, n)?", "the bodies"),
    (147, "*", "stepped(x, n)", "stepped(x, return v)", "the bodies"),
    (147, "*", "stepped(x, n)", "stepped(x, break)", "the bodies"),
    (147, "*", "stepped(x, n)", "stepped(x, continue)", "the bodies"),
    (147, "*", "stepped(x, n)", "stepped(x, n).await", "the bodies"),
    (147, "*", "stepped(x, n)", "stepped(x, or_leave!(n))", "the bodies"),
    (147, "*", "stepped(x, n)", "stepped(x, all.len())", "the bodies"),  # Rust reads the `all` before this `let`.
    (147, "spared", "map(|x| stepped(x, n))", "map(|&x| stepped(&x, n))", "the bodies"),
    (147, "spared", "map(|x| stepped(x, n))", "map(|x| if *x > n { *x } else { n })", "the bodies"),
    (147, "spared", "let all: Vec<usize> = w", "let all = w", "the bodies"),
    (147, "spared", "let all: Vec<usize> = w", "let all: Vec<u64> = w", "the bodies"),
    (147, "spared", "let all: Vec<usize> = w", "let mut all: Vec<usize> = w", "the bodies"),
    (147, "lib", "all.push(stepped(x, n));", "all.push(stepped(x, n)); all.push(n);", "the bodies"),
    (147, "lib", "all.push(stepped(x, n));", "if *x > n { continue; } all.push(stepped(x, n));", "the bodies"),
    (147, "lib", "for x in w.iter() { all", "for x in low.iter() { all", "the bodies"),
    (147, "lib", "for x in w.iter() { all", "for x in w.iter().rev() { all", "the bodies"),
    (147, "lib", "for x in w.iter() { all", "for x in w.iter().skip(1) { all", "the bodies"),
    (147, "lib", "let mut all: Vec<usize> = Vec::new();", "let mut all: Vec<usize> = vec![n];", "the bodies"),
    (147, "lib", "let mut all: Vec<usize> = Vec::new();", "let mut all: Vec<usize> = Vec::new(); all.push(n);", "the bodies"),
    (147, "lib", "all.push(stepped(x, n)); }", "all.push(stepped(x, n)); } all.push(n);", "the bodies"),  # `mut` does not hide a change after the loop.
    (147, "lib", "all.push(stepped(x, n)); }", "all.push(stepped(x, n)); } all[0] = n;", "the bodies"),
    (147, "lib", "let low: Vec<usize> = all", "let mut low: Vec<usize> = all", "the bodies"),
    (147, "lib", "all.iter().map(|x| stepped(x, 1))", "all.iter().rev().map(|x| stepped(x, 1))", "the bodies"),
    (148, "lib", "Err(y) => Err(y) }", "Err(y) => Err(n) }", "the bodies"),
    (148, "lib", "Err(y) => Err(y) }", "Err(y) => Ok(y) }", "the bodies"),
    (148, "lib", "Ok(x) => nth(v, x)", "Ok(x) => nth(v, n)", "the bodies"),
    (148, "lib", "Ok(x) => nth(v, x)", "Err(x) => nth(v, x)", "the bodies"),
    (148, "lib", "match nth(v, n) {", "match nth(v, 0) {", "the bodies"),
    (148, "lib", "Err(y) => Err(y) }; out", "Err(y) => Err(y) }.or(Ok(0)); out", "the bodies"),
    (148, "lib", "Ok(x) => nth(v, x)", "Ok(x) => return nth(v, x)", "the bodies"),
    (148, "spared", ".and_then(|x|", ".or_else(|x|", "the bodies"),
    (149, "lib", "let Some((_, of)) = rows.next() else { break };", "let Some((_, of)) = rows.next() else { continue };", "the bodies"),
    (149, "lib", "let Some((_, of)) = rows.next() else { break };", "let Some((_, of)) = rows.next() else { return m };", "the bodies"),
    (149, "lib", "rows.next()", "rows.next_back()", "the bodies"),
    (149, "lib", "rows.next()", "rows.nth(0)", "the bodies"),
    (149, "lib", "let Some((_, of)) = rows.next() else { break };", "rows.next(); let Some((_, of)) = rows.next() else { break };", "the bodies"),
    (149, "lib", "let Some((_, of)) = rows.next() else { break };", "let of = rows.next();", "the bodies"),
    (149, "lib", "let Some(&y) = cols.next() else { break }; *x = y;", "*x = 0; let Some(&y) = cols.next() else { break }; *x = y;", "the bodies"),  # Then the last `x` changes.
    (149, "lib", "let mut cols = of.iter().skip(1); for x in to.iter_mut() {", "for x in to.iter_mut() { let mut cols = of.iter().skip(1);", "the bodies"),
    (149, "lib", "let mut cols = of.iter().skip(1);", "let mut cols = of.iter().skip(1); to.reverse();", "the bodies"),
    (149, "lib", "*x = y; }", "*x = y; } cols.next();", "the bodies"),
    (149, "lib", "for to in m.iter_mut()", "for to in m.iter_mut().rev()", "the bodies"),
    (149, "lib", "for to in m.iter_mut()", "for to in m.iter_mut().zip(rows)", "the bodies"),
    (149, "spared", "m.iter_mut().zip(rows)", "m.iter_mut().rev().zip(rows)", "the bodies"),
    (149, "spared", "(to, (_, of)) in m.iter_mut().zip(rows)", "((_, of), to) in rows.zip(m.iter_mut())", "the bodies"),  # Then `m` gives no item after the last row.
    (149, "*", "pub struct Turn", "impl Grid { fn zip(self, n: usize) -> Self { self } } pub struct Turn", "which no unit compares"),
    (149, "lib", "pub struct Turn", "impl Grid { fn next(&mut self) -> Option<usize> { None } } pub struct Turn", "the bodies"),
    (98, "lib", "usize + Drop + Unconditional {", "usize + Copy + Drop + Unconditional {", "over"),
    (98, "lib", "usize + Drop + Unconditional {", "u32 + Drop + Unconditional {", "over"),
    (98, "lib", "usize + Drop + Unconditional {", "usize + Drop {", "over"),
    (98, "lib", "-> impl Fn(usize) -> usize + Drop", "-> impl FnMut(usize) -> usize + Drop", "over"),
    (98, "lib", "-> impl Fn(usize) -> usize + Drop + Unconditional {", "-> Boxed<usize> + Drop + Unconditional {", "over"),
    (145, "lib", "#[total]\nfn dot", "trait Len { fn len(self) -> usize; }\n#[total]\nfn dot", "the bodies"),
)

LOANED_RUST = """
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Place { x: f64, y: f64 }
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Kept { No, Yes }
#[derive(Clone, Copy)]
pub struct Stop { at: usize, n: [u32; 3] }
pub struct Net { n: [u32; 3], p: Vec<Place>, s: Vec<Stop> }
impl Net {
    pub fn renumber(&mut self, old: u32, new: u32) { if let Some(x) = self.n.iter_mut().find(|x| **x == old) { *x = new; } }
    fn place(&self, i: usize) -> Result<Place, usize> { self.p.get(i).copied().ok_or(i) }
    pub fn has(&self, q: Place) -> Result<bool, usize> { for i in 0..3 { if self.place(i)? == q { return Ok(true); } } Ok(false) }
    fn visit(&self, mut f: impl FnMut(Stop)) { for &s in &self.s { f(s); } }
    pub fn stops(&self) -> Vec<Stop> { let mut out = Vec::new(); self.visit(|r| out.push(r)); out }
    pub fn first(&self, y: usize) -> Option<u32> { let mut side = None; self.visit(|r| { if side.is_none() && r.at == y { side = Some(r.n[0]); } }); side }
    pub fn marks(&self) -> [usize; 3] { let mut out = [0; 3]; for (slot, s) in out.iter_mut().zip(&self.s) { *slot = s.at; } out }
}
fn slot(n: u32) -> usize { n as usize }
pub fn refused(n: usize, k: Kept) -> bool { n > 1 && k == Kept::No }
pub fn pair(a: usize, b: usize) -> (usize, usize) { let (x, y) = (a, b.max(a),); (y, x) }
"""
LOANED_RATTLE = """
#[derive(Clone, Copy, PartialEq)]
pub struct Place { x: Real, y: Real }
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Kept { No, Yes }
#[derive(Clone, Copy)]
pub struct Stop { at: usize, n: [u32; 3] }
pub struct Net { n: [u32; 3], p: Vec<Place>, s: Vec<Stop> }
struct Pushes<'a> { out: &'a mut Vec<Stop> }
impl<'a, level m> Drop<m> for Pushes<'a> { ghost dropped = { λ it. Lift {0, m} (it.out.new ≡ it.out.old) }; #[total] fn drop(&mut self); }
impl<'a, level m> FnMut<m, (Stop,)> for Pushes<'a> { type Output = (); #[total] fn call_mut(&mut self, r: (Stop,)) { self.out.push(r.0) } }
struct Leaves<'a> { side: &'a mut Option<u32>, y: usize }
impl<'a, level m> Drop<m> for Leaves<'a> { #[total] fn drop(&mut self); }
impl<'a, level m> FnMut<m, (Stop,)> for Leaves<'a> { type Output = (); #[total] fn call_mut(&mut self, r: (Stop,)) { let r = r.0; if self.side.is_none() && r.at == self.y { *self.side = Some(r.n[0]); } } }
impl Net {
    #[total]
    pub fn renumber(&mut self, old: u32, new: u32) { for x in self.n.iter_mut() { if *x == old { *x = new; break; } } }
    #[total]
    fn place(&self, i: usize) -> Result<Place, usize> { self.p.get(i).copied().ok_or(i) }
    #[total]
    pub fn has(&self, q: Place) -> Result<bool, usize> { for i in 0..3 { let c = self.place(i)?; if c.x == q.x && c.y == q.y { return Ok(true); } } Ok(false) }
    #[total]
    fn visit<F: FnMut(Stop) + Drop>(&self, mut f: F) { for &s in &self.s { f(s); } }
    #[total]
    pub fn stops(&self) -> Vec<Stop> { let mut out = Vec::new(); self.visit(Pushes { out: &mut out }); out }
    #[total]
    pub fn first(&self, y: usize) -> Option<u32> { let mut side = None; self.visit(Leaves { side: &mut side, y }); side }
    #[total]
    pub fn marks(&self) -> [usize; 3] { let mut out = [0; 3]; for (slot, s) in out.iter_mut().zip(&self.s) { *slot = s.at; } out }
}
#[total]
pub fn refused(n: usize, k: Kept) -> bool { n > 1 && matches!(k, Kept::No) }
#[total]
pub fn pair(a: usize, b: usize) -> (usize, usize) { let (x, y) = (a, b.max(a)); (y, x) }
"""
LOANED = Unit(
    name="lent",
    generic=True,
    rust={"lent": "crates/scx-algo/src/lent.rs"},
    rattle={"lib": "proofs/lent/src/lib.rt"},
    functions={("lib", n): "lent" for n in (*(f"Net::{f}" for f in ("renumber", "place", "has", "visit", "stops", "first", "marks")), "refused", "pair")},
    structs={("lib", n): "lent" for n in ("Place", "Stop", "Net")},
    enums={("lib", "Kept"): "lent"},
    imports={},
    fixed={},
    heads={"lib": _SPARED_USES + " impl Net {}"},
    text={"lent": LOANED_RUST, "lib": _SPARED_USES + LOANED_RATTLE},
    helpers={("lib", n): "a method of `Net` uses it" for s in ("Pushes", "Leaves") for n in (f"struct {s}", f"impl for <{s}<'a> as Drop>", f"impl for <{s}<'a> as FnMut<(Stop,)>>")},
)
LOANED_FINE = (
    (150, "lent", ("if let Some(x) = self.n.iter_mut().find(|x| **x == old) { *x = new; }", "for x in self.n.iter_mut() { if *x == old { *x = new; break; } }")),
    (151, "lent", ("if self.place(i)? == q {", "let c = self.place(i)?; if c.x == q.x && c.y == q.y {")),
    (152, "lent", ("k == Kept::No", "matches!(k, Kept::No)")),
    (152, "lib", ("matches!(k, Kept::No)", "k == Kept::No")),
    (153, "lib", ("Pushes { out: &mut out }", "|r| out.push(r)")),
    (153, "lib", ("{ self.out.push(r.0) }", "{ let r = r.0; self.out.push(r) }")),
    (154, "lent", ("b.max(a),);", "b.max(a));")),
)
LOANED_WRONG = (
    (150, "lib", "*x = new; break; }", "*x = new; }", "the bodies"),  # Then each `old` changes.
    (150, "lib", "*x = new; break; }", "*x = new; continue; }", "the bodies"),
    (150, "lib", "if *x == old {", "if *x != old {", "the bodies"),
    (150, "lib", "*x = new; break; } }", "*x = new; break; } *x = 0; }", "the bodies"),
    (150, "lib", "*x = new; break; } }", "*x = new; break; } else { break; } }", "the bodies"),
    (150, "lib", "for x in self.n.iter_mut() {", "for x in self.n.iter_mut().rev() {", "the bodies"),
    (150, "lent", "self.n.iter_mut().find(", "self.n.iter_mut().rfind(", "the bodies"),
    (150, "*", "== old", "== old && next(x)", "the bodies"),
    (151, "lib", "c.x == q.x && c.y == q.y", "c.x == q.x", "the bodies"),
    (151, "lib", "c.x == q.x && c.y == q.y", "c.x == q.x && c.x == q.x", "the bodies"),
    (151, "lib", "c.x == q.x && c.y == q.y", "c.x == q.x || c.y == q.y", "the bodies"),
    (151, "lib", "c.x == q.x && c.y == q.y", "c.x == q.y && c.y == q.x", "the bodies"),
    (151, "lib", "c.x == q.x && c.y == q.y", "c.x == q.x && c.y != q.y", "the bodies"),
    (151, "lib", "c.x == q.x && c.y == q.y", "c.x == c.x && c.y == c.y", "the bodies"),
    (151, "*", "pub struct Place { x", "pub struct Place { z: usize, x", "the bodies"),
    (151, "lent", "#[derive(Debug, Clone, Copy, PartialEq)]", "impl PartialEq<Place> for Place { } #[derive(Debug, Clone, Copy)]", ""),
    (151, "lent", "self.place(i)? == q", "self.place(i)? != q", "the bodies"),
    (152, "lib", "matches!(k, Kept::No)", "matches!(k, Kept::Yes)", "the bodies"),
    (152, "lib", "matches!(k, Kept::No)", "!matches!(k, Kept::No)", "the bodies"),
    (152, "lib", "matches!(k, Kept::No)", "matches!(k, Kept::No | Kept::Yes)", "the bodies"),
    (152, "lib", "matches!(k, Kept::No)", "matches!(k, Kept::No if n > 2)", "the bodies"),
    (152, "*", "{ No, Yes }", "{ No, Yes(usize) }", "the bodies"),
    (152, "lent", "PartialEq, Eq)]", "Eq)]", ""),
    (153, "lib", "{ self.out.push(r.0) }", "{ self.out.push(r.0); self.out.push(r.0) }", "the bodies"),
    (153, "lib", "{ self.out.push(r.0) }", "{ self.out.clear() }", "the bodies"),
    (153, "lib", "Pushes { out: &mut out }", "Pushes { out: &mut other }", "the bodies"),
    (153, "lib", "Pushes { out: &mut out }", "Leaves { side: &mut out, y: 1 }", "the bodies"),
    (153, "lib", "for Pushes<'a> { ghost dropped = { λ it. Lift {0, m} (it.out.new ≡ it.out.old) }; #[total] fn drop(&mut self); }", "for Pushes<'a> { #[total] fn drop(&mut self) { self.out.clear(); } }", "the bodies"),
    (153, "lib", "r.at == self.y {", "r.at != self.y {", "the bodies"),
    (153, "lib", "if self.side.is_none() && r.at == self.y {", "if r.at == self.y {", "the bodies"),
    (153, "lib", "*self.side = Some(r.n[0]);", "*self.side = Some(r.n[0]); self.y += 1;", "the bodies"),  # Then only the copy changes.
    (153, "lib", "*self.side = Some(r.n[0]);", "return;", "the bodies"),
    (153, "lib", "let r = r.0; if self", "let r = r.0; let y = 1; if self", "the bodies"),
    (153, "lib", "Leaves { side: &mut side, y }", "Leaves { side: &mut side, y: 0 }", "the bodies"),
    (153, "lib", "type Output = (); #[total] fn call_mut(&mut self, r: (Stop,)) { let", "type Output = usize; #[total] fn call_mut(&mut self, r: (Stop,)) { let", "the bodies"),
    (154, "lent", "b.max(a),);", "b.max(a),0);", "the bodies"),
    (154, "lent", "(a, b.max(a),);", "(a,);", "the bodies"),
    (155, "lent", "*slot = s.at;", "*slot = s.at; slot(0);", ""),
    (155, "lent", "(slot, s) in", "(place, s) in", "the bodies"),
)


def sorts():  # rule 130
    """Whether `sort_floats` can have this text in `fixed`, or an `impl` this text in `rattle_only`."""
    fixed_, impl = ("lib", "sort_floats"), ("lib", "<f64 as Order>")
    changes = (
        (fixed_, "xs", "xs", True),
        (fixed_, "AnyOrder", "Order", True),
        (fixed_, "AnyOrder", "Real", False),
        (fixed_, "(Order::total_cmp)", "(|a, b| Order::total_cmp(b, a))", False),
        (fixed_, "(Order::total_cmp)", "(Order::partial_cmp)", False),
        (fixed_, "} else {", "} if xs.len() > 1 {", False),
        (fixed_, "xs.sort_by(Order", "xs[1..].sort_by(Order", False),
        (impl, "self.to_bits()", "other.to_bits()", False),
        (impl, "fn total_cmp", "fn partial_cmp", False),
    )
    out = []
    for at, old, new, fine in changes:
        changed = [{**x, at: x[at].replace(old, new)} if at in x else x for x in (ROOTS.fixed, ROOTS.rattle_only)]
        out.append(sorts_floats(dataclasses.replace(ROOTS, fixed=changed[0], rattle_only=changed[1]), "lib") == fine)
    return out


def of_units():
    """The conditions of the rules 184, 185, 188 and 189 that the texts in `units.py` decide."""
    def with_(field, old, new):
        found = {k: x.replace(old, new) for k, x in getattr(STARTED, field).items()}
        return found != getattr(STARTED, field) and dataclasses.replace(STARTED, **{field: found})

    f, ts = Generic(one(STARTED, "lib", "fn", "between"), True), toks("(no_start(|| lo))")
    both, few, size = ("FloatTests", "NumberOrder"), "Few", ("i", 4)
    gives = [of_no_start(u, "lib", f, ts, 1) for u in (STARTED, with_("fixed", "{ None }", "{ Some(_start) }"), dataclasses.replace(STARTED, fixed={}))]
    orders = [total_orders(u, "lib", x) for u, x in (
        (STARTED, both), (STARTED, ("FloatTests", "Other")), (with_("rattle_only", "self.to_bits()", "other.to_bits()"), both), (with_("rattle_only", "total_cmp(&f64", "partial_cmp(&f64"), both))]
    sorted_, call = toks("spots.sort_by(|a, b| { a.x.total_cmp(&b.x) })"), toks("{ sort_spots(spots); }")
    places = [in_places(u, "lib", f, sorted_, call, 1) for u in (STARTED, with_("rattle_only", "self.to_bits()", "other.to_bits()"), with_("fixed", "&a.x, &b.x", "&b.x, &a.x"), with_("fixed", "&mut [Spot]", "&mut [Other]"))]
    lists = [holds(u, "lib", few, n) for u, n in ((STARTED, size), (STARTED, ("i", 5)), (with_("rattle_only", "self.as_slice()", "&self.values"), size), (dataclasses.replace(STARTED, rattle_only={}), size))]
    (made,) = STARTED.chosen.values()
    arms = [by_size(made.replace(a, b), "solve") for a, b in (
        ("", ""), ("both(&[a, b])", "both(&[b, a])"), ("[a, b, d] => third(&[a, b, d])", "[a, d] => third(&[a, d])"), ("[a, b] =>", "[a, b] if up =>"), ("*c.as_slice()", "*other(c)"), ("both(&[a, b])", "-both(&[a, b])"))]
    return [gives == [([word("None")], 6), None, None], orders == [True, False, False, False] and places == [(sorted_, 5), None, None, None], lists == [True, False, False, False], [x is not None for x in arms] == [True] + [False] * 5]


def only_known():  # rule 129
    """Whether a unit can have these items in `rattle_only`."""
    out, trait, fine = [], "trait Tests: Copy { fn is_finite(self) -> bool; }", "fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
    of_t = "impl<T: Copy> Tests for T { fn is_finite(self) -> bool { true } }"
    texts = (  # The trait, the type of the `impl`, the `impl`, more text of the file, and whether it is refused.
        (trait, "f64", f"impl Tests for f64 {{ {fine} }}", "", False),
        (trait, "f64", f"impl Tests for f64 {{ {fine.replace('f64::INFINITY', 'MOST')} }}", "const MOST: Real = MaybeNan::new(f64::INFINITY);", False),
        (trait, "Pair", f"impl Tests for Pair {{ {fine.replace('<', '>')} }}", "", False),
        (trait, "f64", f"impl Tests for f64 {{ {fine.replace('<', '<=')} }}", "", True),
        (trait, "f64", f"impl Tests for f64 {{ {fine.replace('f64::INFINITY', 'MOST')} }}", "const MOST: Real = MaybeNan::new(f64::MAX);", True),
        (trait.replace("is_finite", "is_big"), "f64", f"impl Tests for f64 {{ {fine.replace('is_finite', 'is_big')} }}", "", True),
        (trait, "T", of_t, "", True),
        (trait, "Pair", of_t.replace("T", "Pair").replace("Pairests", "Tests"), "", True),  # Here, `Pair` is a type parameter.
        (f"trait Tests: Copy {{ {fine.replace('<', '>')} }}", "f64", "impl Tests for f64 { }", "", True),
        (f"trait Tests: Copy {{ {fine.replace('<', '>')} }}", "Pair", "impl Tests for Pair { }", "", False),
        (trait, "Vec3", f"impl Tests for Vec3 {{ {fine.replace('<', '>')} }}", "use vectors::Vec3;", False),
        (trait, "Vec3", f"impl Tests for Vec3 {{ {fine.replace('<', '>')} }}", "", True),
        (trait, "Scalar", f"impl Tests for Scalar {{ {fine.replace('<', '>')} }}", "use vectors::Scalar;", True),  # Not a `struct` of `vectors`.
        (trait, "Vec3", of_t.replace("T", "Vec3").replace("Vec3ests", "Tests"), "use vectors::Vec3;", True),  # Here, `Vec3` is a type parameter.
    )
    for trait, of, block, more, wrong in texts:
        names = {("lib", "Tests"): trait, ("lib", f"<{of} as Tests>"): block}
        rattle = " ".join([EXAMPLE.text["lib"], *(x.replace("fn ", "#[total] fn ").replace("f64 {", "Real {") for x in names.values()), more])
        unit = dataclasses.replace(EXAMPLE, rattle_only=names, text={**EXAMPLE.text, "lib": rattle})
        try:
            for file, name in names:
                only_rattle(unit, file, name, names[file, name], set())
            out.append(not wrong)
        except Differs as e:
            out.append(wrong and "`replaced/known.py` does not have its text" in str(e))
            if not out[-1]:
                print(f"  {of}: {e}")
    return out


def shown_calls():
    """Whether a body of `KNOWN` can call a function of `different`."""
    real, out = [*ALL], []
    texts = (
        ("wave", "{ fmath::cos(x) }", ""),
        ("wave", "{ Span::cos(x) }", "`Span::cos`"),
        ("wave", "{ other::cos(x) }", "`Span::cos`"),
        ("single", "{ core::iter::once(a) }", ""),
        ("single", "{ Span::once(a) }", "`Span::once`"),
        ("single", "{ crate::core::iter::once(a) }", "`Span::once`"),
        ("single", "{ OnceLock::once(a) }", ""),
        ("single", "{ Wrap::once(a) }", ""),
        ("single", "{ Lock::once(a) }", "`Span::once`"),
        ("single", "{ Held { name: a, ..Default::default() } }", ""),
        ("single", "{ Span { lo: a, ..Default::default() } }", "`<Span as Default>::default`"),
        ("single", "{ Other { lo: a, ..Default::default() } }", "`<Span as Default>::default`"),
        ("single", "{ m::Held { lo: a, ..Default::default() } }", "`<Span as Default>::default`"),
        ("single", "{ Held { name: a, ..Default::default().far() } }", "`<Span as Default>::default`"),
        ("single", "{ Held { step: Default::default(), ..other } }", "`<Span as Default>::default`"),
        ("Held::field", "{ self.step.then(1) }", ""),
        ("Held::field", "{ impl Far { fn g(self) { self.step.then(1) } } }", "`Span::then`"),
        ("Held::field", "{ self.step.then(1) } ", "`Span::then`"),  # Now a file has the `impl Deref for Step`.
    )
    try:
        ALL[:] = [KNOWN]
        for name, text, why in texts:
            if text[-1] == " ":
                LOADED["crates/scx-algo/src/deref.rs"] = "impl core::ops::Deref for Step { type Target = Span; }"
            try:
                other_function(KNOWN, toks(text), "known", name)
                out.append(not why)
            except Differs as e:
                out.append(bool(why) and f"can be {why}" in str(e))
    finally:
        ALL[:] = real
        LOADED.pop("crates/scx-algo/src/deref.rs", None)
    return out


def not_called():
    """A name of `NOT_CALLED` is only for its Rust file, only without a checkout of SCX, and only for a function whose text is not there."""
    far = dataclasses.replace(KNOWN, name="far", rust={"far": "crates/scx-algo/src/far.rs"}, different={("lib", "Far::then"): ("far", "this is an example")}, text={})
    mine, root = dataclasses.replace(KNOWN, different={}), TREE.get("root")
    real, path, out = [*ALL], KNOWN.rust["known"], []
    ts = without_tests(toks("{ v.then(a) }"))
    try:
        for texts, at, names in (({}, ROOT, {path: ("Far::then",)}), ({}, ROOT, {}), ({}, ROOT / "proofs", {path: ("Far::then",)}), ({"far": "pub struct Far; impl Far { pub fn then(self, k: u64) {} }"}, ROOT, {path: ("Far::then",)})):
            ALL[:], TREE["root"] = [dataclasses.replace(far, text=texts)], at
            NOT_CALLED[path] = names.get(path, ())
            try:
                other_function(mine, ts, "known", "sign")
                out.append("")
            except Differs as e:
                out.append(str(e))
    finally:
        ALL[:] = real
        del NOT_CALLED[path]
        TREE.pop("root")
        TREE.update({"root": root} if root else {})
    return ["can be `Far::then`" in x if n else x == "" for n, x in enumerate(out)]


UNTESTED = (  # A Rust text, and the same text without its parts of `#[cfg(test)]`.
    ("#[cfg(test)] mod tests { use a::b; } fn f() {}", "fn f() {}"),
    ("#[cfg(test)] use a::b; fn f() {}", "fn f() {}"),
    ("#[cfg(test)] pub(crate) fn g<A, B>(x: [A; 2]) -> B where A: X, B: Y { h() } fn f() {}", "fn f() {}"),
    ("struct S { a: u8, #[cfg(test)] b: usize, } impl S { fn f() {} }", "struct S { a: u8, } impl S { fn f() {} }"),
    ("struct S { #[cfg(test)] pub(crate) b: Map<u8, Vec<Set<u8, u8>>>, a: u8 }", "struct S { a: u8 }"),
    ("struct S { a: u8, #[cfg(test)] #[allow(dead_code)] b: Option<(u8, u8)> } fn f() {}", "struct S { a: u8, } fn f() {}"),
    ("S { #[cfg(test)] b: 0, a: g() }", "S { a: g() }"),
    ("S { #[cfg(test)] b: x < y, a: z > g() }", "S { a: z > g() }"),
    ("S { #[cfg(test)] b, a: g() }", "S { a: g() }"),
    ("S { a, #[cfg(test)] b: Vec::<u8>::new() } g()", "S { a, } g()"),
    ("enum E { A, #[cfg(test)] Every, B(u8) }", "enum E { A, B(u8) }"),
    ("{ #[cfg(test)] { self.n += 1; } g() }", "{ g() }"),
    ("{ #[cfg(test)] self.n.push(1, 2); g() }", "{ g() }"),
    ("{ #[cfg(test)] let x = (1, 2); g() }", "{ g() }"),
    ("{ g(); #[cfg(test)] h() }", "{ g(); }"),
)


def tests_cut():
    """`without_tests` takes each part of `#[cfg(test)]` away, and nothing more."""
    out = []
    for x, y in UNTESTED:
        try:
            out.append(without_tests(toks(x)) == toks(y))
        except Differs:
            out.append(False)
    return out


# The same for the rules 163 to 166.
RANGED_RUST = """
#[derive(Clone, Copy)]
pub struct Spot { pub x: f64, pub y: f64 }
impl Spot {
    pub const fn to_array(self) -> [f64; 2] { [self.x, self.y] }
}
pub fn known(p: Spot, q: Spot) -> bool { [p, q].into_iter().flat_map(Spot::to_array).all(f64::is_finite) }
pub fn within(ts: &mut Vec<f64>) { ts.retain(|t| (0.0..=1.0).contains(t)); }
pub fn chosen(turn: Option<usize>, xs: &[u64]) -> Option<(usize, u64)> {
    let of = turn.and_then(|k| xs.get(k).map(|x| (k, *x)));
    of
}
pub fn ends(xs: &[u64]) -> Vec<usize> {
    let n = xs.len();
    if n <= 2 { return Vec::new(); }
    let part = (0, n - 1);
    let mut out = vec![part.0];
    out.extend((0..n).filter(|&k| (k == 1 || k == n - 1)));
    out
}
pub fn push_cut(ts: &mut Vec<f64>, t: f64) {
    if (2.0..=3.0).contains(&t) { ts.push(t); }
}
"""
RANGED_RATTLE = """use core::num::MaybeNan;
type Real = MaybeNan<f64>;
#[derive(Clone, Copy)]
pub struct Spot { pub x: Real, pub y: Real }
impl Spot {
    #[total]
    pub const fn to_array(self) -> [Real; 2] { [self.x, self.y] }
}
#[total]
pub fn known(p: Spot, q: Spot) -> bool { [p, q].into_iter().all(|p| p.x.is_finite() && p.y.is_finite()) }
#[total]
pub fn within(ts: &mut Vec<Real>) { ts.retain(|&t| 0.0 <= t && t <= 1.0); }
#[total]
pub fn chosen(turn: Option<usize>, xs: &[u64]) -> Option<(usize, u64)> {
    let of = match turn { Some(k) => xs.get(k).map(|x| (k, *x)), None => None, };
    of
}
#[total]
pub fn ends(xs: &[u64]) -> Vec<usize> {
    let n = xs.len();
    if n <= 2 { return Vec::new(); }
    let part = (0, n - 1);
    let mut out = vec![part.0];
    let last = n - 1;
    out.extend((0..n).filter(|&k| (k == 1 || k == last)));
    out
}
#[total]
pub fn push_cut(ts: &mut Vec<Real>, t: Real) {
    if (2.0 <= t && t <= 3.0) { ts.push(t); }
}
"""
RANGED = Unit(
    name="ranged",
    generic=True,
    rust={"ranged": f"{FMATH}/ranged.rs"},
    rattle={"lib": "proofs/ranged/src/lib.rt"},
    functions={("lib", n): "ranged" for n in ("Spot::to_array", "known", "within", "chosen", "ends", "push_cut")},
    imports={"ranged": {}},
    fixed={},
    structs={("lib", "Spot"): "ranged"},
    heads={"lib": "use core::num::MaybeNan; type Real = MaybeNan<f64>; impl Spot {}"},
    text={"ranged": RANGED_RUST, "lib": RANGED_RATTLE},
)
RANGED_FINE = (
    (5, "ranged", ("(2.0..=3.0)", "(2.0..=3.00)")),
    (5, "lib", ("(2.0 <= t && t <= 3.0)", "(2.0..=3.0).contains(&t)")),
    (163, "ranged", ("(0.0..=1.0)", "(0.0..=1.00)")),
    (165, "lib", (", None => None, };", ", None => None };")),
    (165, "*", ("xs.get(k).map(|x| (k, *x))", "xs.get(k + 1).map(|x| (*x as usize, *x))")),
    (166, "*", ("let part = (0, n - 1);", "let part = (n - 1, n - 1);")),
)
RANGED_WRONG = (
    (5, "ranged", "(2.0..=3.0)", "(2.0..3.0)", "the bodies"),
    (5, "ranged", "(2.0..=3.0)", "(3.0..=2.0)", "the bodies"),
    (5, "ranged", "if (2.0..=3.0)", "if !(2.0..=3.0)", "the bodies"),
    (5, "ranged", "if (2.0..=3.0)", "if ts(2.0..=3.0)", "the bodies"),
    (5, "lib", "2.0 <= t && t <= 3.0", "2.0 < t && t <= 3.0", "the bodies"),
    (5, "lib", "2.0 <= t && t <= 3.0", "2.0 <= t || t <= 3.0", "the bodies"),
    (163, "ranged", "(0.0..=1.0)", "(0.0..1.0)", "the bodies"),
    (163, "ranged", "(0.0..=1.0)", "(1.0..=0.0)", "the bodies"),
    (163, "ranged", "(0.0..=1.0).contains(t)", "!(0.0..=1.0).contains(t)", "the bodies"),
    (163, "lib", "0.0 <= t && t <= 1.0", "0.0 < t && t <= 1.0", "the bodies"),
    (163, "lib", "0.0 <= t && t <= 1.0", "0.0 <= t || t <= 1.0", "the bodies"),
    (163, "lib", "0.0 <= t && t <= 1.0", "t <= 1.0 && 0.0 <= t", "the bodies"),
    (163, "lib", "0.0 <= t && t <= 1.0", "0.0 <= t && t <= 2.0", "the bodies"),
    (163, "lib", "|&t|", "|t|", "the bodies"),
    (164, "lib", "p.x.is_finite() && p.y.is_finite()", "p.x.is_finite() && p.x.is_finite()", "the bodies"),
    (164, "lib", "p.x.is_finite() && p.y.is_finite()", "p.x.is_finite() || p.y.is_finite()", "the bodies"),
    (164, "lib", ".all(|p|", ".any(|p|", "the bodies"),
    (164, "ranged", ".all(f64::is_finite)", ".any(f64::is_finite)", "the bodies"),
    (164, "ranged", ".all(f64::is_finite)", ".all(f64::is_nan)", "the bodies"),
    (164, "*", "[self.x, self.y]", "[self.x, self.x]", "the bodies"),
    (165, "lib", "None => None,", "None => Some((0, 0)),", "the bodies"),
    (165, "lib", "xs.get(k).map(|x| (k, *x)),", "xs.get(k)?.map(|x| (k, *x)),", "the bodies"),
    (165, "ranged", "turn.and_then(|k|", "turn.map(|k|", "the bodies"),
    (166, "lib", "let last = n - 1;", "let last = n - 2;", "the bodies"),
    (166, "lib", "let last = n - 1;", "let last = n + 1;", "the bodies"),
    (166, "lib", "let last = n - 1;", "let mut last = n - 1;", "the bodies"),
    (166, "*", "let part = (0, n - 1);", "let part = (0, n);", "the bodies"),
    (166, "*", "let part = (0, n - 1);", "let part = (0, if n > 1 { n - 1 } else { 0 });", "the bodies"),
    (166, "*", "let part = (0, n - 1);", "let part = (0, n - 1 * 2);", "the bodies"),
    (166, "*", "let n = xs.len();", "let mut n = xs.len();", "the bodies"),
    (166, "lib", "k == last", "last == k", "the bodies"),
    (166, "lib", "k == last)", "k == last - 1)", "the bodies"),
)
# The same for the rules 167 to 177, and for the types of rule 35 that a call or a parameter shows.
STEPPED_ROOT = """
pub(crate) const FAINT: f64 = 1e-12;
pub(crate) const WIDE: f64 = 2.0;
pub fn sqrt(x: f64) -> f64 { if x <= 0.0 { 0.0 } else { x.sqrt() } }
"""
STEPPED_RUST = """
use std::collections::HashMap;
pub const SMALL: f64 = crate::root::FAINT;
pub struct Mark { pub at: f64, pub key: u64 }
pub fn cleared(xs: &mut Vec<f64>, n: usize) {
    let step = n + 1;
    for x in xs.iter_mut().step_by(step) { *x = 0.0; }
}
pub fn picked(n: usize, xs: &[f64]) -> usize {
    let most = |of: &dyn Fn(usize) -> f64| {
        (0..n).fold(0, |b, i| if of(i) > of(b) { i } else { b })
    };
    let a = most(&|i| size(xs, i));
    let b = most(&|i| -size(xs, i));
    a.max(b)
}
pub fn size(xs: &[f64], i: usize) -> f64 { xs.get(i).map_or(0.0, |x| x + SMALL) }
pub fn half(a: u64, b: u64) -> Option<u64> { if a > b { Some(a - b) } else { None } }
pub fn halves(a: u64, b: u64) -> Option<u64> {
    let by = |k: u64| half(half(k, b)?, a);
    by(a)
}
pub fn next(k: u64) -> u64 {
    let up = |x: u64| part(x + 1);
    up(k)
}
pub fn part(k: u64) -> u64 { k / 2 }
pub fn chosen(up: bool, a: u64) -> u64 {
    let c;
    if up { c = a; } else { c = part(a); }
    c
}
fn moved(x: f64, of: fn(f64) -> f64) -> f64 { of(x) }
pub fn below(x: f64) -> f64 { moved(x, f64::next_down) }
pub fn more(b: &u64, a: &u64) -> bool { b > a }
pub fn between(a: u64, b: &Mark) -> u64 { a ^ b.key }
pub fn widest(marks: &[Mark], k: u64) -> u64 {
    let pairs = marks.iter().zip(1..).flat_map(|(a, next)| marks.iter().skip(next).map(|b| between(a.key, b)));
    let longer = |a: u64, b: u64| if more(&b, &a) { b } else { a };
    let most = pairs.fold(part(k), longer);
    most ^ k
}
pub fn list(xs: &[f64], n: usize) -> Vec<f64> { (0..n).map(|j| size(xs, j)).collect() }
pub fn wrong(xs: &[f64], rows: &[Vec<f64>]) -> bool {
    if xs.iter().chain(rows.iter().flatten()).any(|v| v.is_nan()) { return true; }
    false
}
pub struct Grid<const N: usize> { pub walls: [u64; N], pub key: u64 }
impl<const N: usize> Grid<N> {
    pub fn hits(&self, k: u64) -> u64 {
        let mut seen = [0u64; N];
        let mut turn = [k; N];
        let mut sum = 0u64;
        for ((c, wall), &s) in seen.iter_mut().zip(&self.walls).zip(&turn) { *c = *wall; sum ^= *c ^ s; }
        turn[0] = sum;
        sum
    }
}
pub trait Judge<const N: usize> { fn good(&self, x: &[f64; N], y: &[f64; N]) -> bool; }
#[derive(Clone, Copy)]
pub struct Way { pub x: f64, pub y: f64 }
impl Way { pub fn dot(self, o: Self) -> f64 { (self.x * o.x) + (self.y * o.y) } }
pub fn long(v: Way) -> f64 { let n = v.dot(v).sqrt(); n + v.x }
pub struct Names { of: HashMap<u64, u64>, all: Vec<u64> }
impl Names {
    pub fn add(&mut self, k: u64) -> u64 {
        *self.of.entry(part(k)).or_insert_with(|| { self.all.push(k); k ^ 1 })
    }
}
impl<const N: usize, F: Fn(&[f64; N], &[f64; N]) -> bool> Judge<N> for F { fn good(&self, x: &[f64; N], y: &[f64; N]) -> bool { self(x, y) } }
"""
STEPPED_ROOTS = """use core::num::MaybeNan;
type Real = MaybeNan<f64>;
#[total]
pub fn sqrt(x: Real) -> Real { if x <= 0.0 { 0.0 } else { x.sqrt() } }
"""
STEPPED_RATTLE = """use core::marker::Unconditional;
use core::num::MaybeNan;
use std::collections::HashMap;
use std::collections::hash_map::Entry;
mod roots;
use roots::sqrt;
type Real = MaybeNan<f64>;
trait Steps: Copy { fn next_down(self) -> Self; }
impl Steps for f64 { #[total] fn next_down(self) -> Self { MaybeNan::new(f64::from_bits(self.to_bits()).next_down()) } }
pub const SMALL: Real = 1e-12;
pub struct Mark { pub at: Real, pub key: u64 }
#[total]
pub fn cleared(xs: &mut Vec<Real>, n: usize) {
    let step = n + 1;
    let mut k = 0;
    while k < xs.len() { xs[k] = 0.0; k += step; }
}
#[total]
pub fn picked(n: usize, xs: &[Real]) -> usize {
    let a = (0..n).fold(0, |b, i| if size(xs, i) > size(xs, b) { i } else { b });
    let b = (0..n).fold(0, |b, i| if -size(xs, i) > -size(xs, b) { i } else { b });
    a.max(b)
}
#[total]
pub fn size(xs: &[Real], i: usize) -> Real { xs.get(i).map_or(0.0, |x| x + SMALL) }
#[total]
pub fn half(a: u64, b: u64) -> Option<u64> { if a > b { Some(a - b) } else { None } }
#[total]
pub fn halves(a: u64, b: u64) -> Option<u64> {
    let by = |k: u64| -> Option<u64> ensures { specs.Halves k b.now result } { half(half(k, b)?, a) };
    by(a)
}
#[total]
pub fn next(k: u64) -> u64 {
    let up = |x: u64| -> u64 requires { specs.Low x } { part(x + 1) };
    up(k)
}
#[total]
pub fn part(k: u64) -> u64 { k / 2 }
#[total]
pub fn chosen(up: bool, a: u64) -> u64 {
    let c;
    if up { c = a; } else { c = part(a); }
    c
}
#[total]
fn moved<F: Fn(Real) -> Real + Drop>(x: Real, of: F) -> Real { of(x) }
#[total]
pub fn below(x: Real) -> Real { moved(x, Real::next_down) }
#[total]
pub fn more(b: &u64, a: &u64) -> bool { b > a }
#[total]
pub fn between(a: u64, b: &Mark) -> u64 { a ^ b.key }
#[total]
pub fn widest(marks: &[Mark], k: u64) -> u64 {
    let mut most = part(k);
    let mut rest = marks;
    while let Some((a, next)) = rest.split_first() {
        for b in next.iter() {
            let wide = between(a.key, b);
            if more(&wide, &most) { most = wide; }
        }
        rest = next;
    }
    most ^ k
}
#[total]
pub fn list(xs: &[Real], n: usize) -> Vec<Real> {
    let mut all: Vec<Real> = Vec::with_capacity(n);
    for j in 0..n { all.push(size(xs, j)); }
    all
}
#[total]
pub fn wrong(xs: &[Real], rows: &[Vec<Real>]) -> bool {
    if xs.iter().any(|v| v.is_nan()) || rows.iter().any(|row| row.iter().any(|v| v.is_nan())) { return true; }
    false
}
pub struct Grid<const N: usize> { pub walls: [u64; N], pub key: u64 }
impl<const N: usize> Grid<N> {
    #[total]
    pub fn hits(&self, k: u64) -> u64 {
        let mut seen = [0u64; N];
        let mut turn = [k; N];
        let mut sum = 0u64;
        for i in 0..N {
            let c = &mut seen[i];
            let (wall, s) = (&self.walls[i], turn[i]);
            *c = *wall; sum ^= *c ^ s;
        }
        turn[0] = sum;
        sum
    }
}
pub trait Judge<level m, const N: usize> { fn good(&self, x: &[Real; N], y: &[Real; N]) -> bool; }
#[derive(Clone, Copy)]
pub struct Way { pub x: Real, pub y: Real }
impl Way {
    #[total]
    pub fn dot(self, o: Self) -> Real { (self.x * o.x) + (self.y * o.y) }
}
#[total]
pub fn long(v: Way) -> Real { let n = sqrt(v.dot(v)); n + v.x }
pub struct Names { of: HashMap<u64, u64>, all: Vec<u64> }
impl Names {
    #[total]
    pub fn add(&mut self, k: u64) -> u64 {
        *match self.of.entry(part(k)) {
            Entry::Occupied(at) => at.into_mut(),
            Entry::Vacant(at) => at.insert({ self.all.push(k); k ^ 1 }),
        }
    }
}
impl<level m, const N: usize, F: for<'a, 'b> Fn<m, (&'a [Real; N], &'b [Real; N]), Output = bool> + Unconditional> Judge<m, N> for F {
    #[total]
    fn good(&self, x: &[Real; N], y: &[Real; N]) -> bool { self(x, y) }
}
"""
STEPPED_ALL = ("cleared", "picked", "size", "half", "halves", "next", "part", "chosen", "below", "more", "between", "widest", "list", "wrong", "Grid::hits", "Way::dot", "long", "Names::add", "<F as Judge<N>>::good")
STEPPED = Unit(
    name="stepped",
    generic=True,
    rust={"root": "crates/scx-num/src/root.rs", "stepped": "crates/scx-num/src/stepped.rs"},
    rattle={"lib": "proofs/stepped/src/lib.rt", "rt_roots": "proofs/stepped/src/roots.rt"},
    functions={("rt_roots", "sqrt"): "root", **{("lib", n): "stepped" for n in STEPPED_ALL}},
    imports={"stepped": {"HashMap": "std::collections"}, "root": {}},
    fixed={("lib", "moved"): "fn moved(x: Real, of: impl Fn(Real) -> Real) -> Real { of(x) }"},
    structs={("lib", n): "stepped" for n in ("Mark", "Grid", "Way", "Names")},
    traits={("lib", "Judge"): ("stepped", ("good",), ())},
    impls={("lib", "<F as Judge<N>>"): ("stepped", ())},
    consts={("lib", "SMALL"): "stepped"},
    closures={("lib", "halves"): ("by = |k: u64| -> Option<u64>",), ("lib", "next"): ("up = |x: u64| -> u64",)},
    rattle_only={
        ("lib", "Steps"): "trait Steps: Copy { fn next_down(self) -> Self; }",
        ("lib", "<f64 as Steps>"): "impl Steps for f64 { fn next_down(self) -> Self { MaybeNan::new(f64::from_bits(self.to_bits()).next_down()) } }",
    },
    heads={
        "lib": "use core::marker::Unconditional; use core::num::MaybeNan; use std::collections::HashMap; use std::collections::hash_map::Entry; mod roots; use roots::sqrt;"
        " type Real = MaybeNan<f64>; impl<const N: usize> Grid<N> {} impl Way {} impl Names {}",
        "rt_roots": "use core::num::MaybeNan; type Real = MaybeNan<f64>;",
    },
    text={"root": STEPPED_ROOT, "stepped": STEPPED_RUST, "lib": STEPPED_RATTLE, "rt_roots": STEPPED_ROOTS},
)
STEPPED_FINE = (
    (167, "*", ("let step = n + 1;", "let step = n.min(4) + 1;")),
    (168, "*", ("a.max(b)", "b.max(a)")),
    (35, "*", ("half(half(k, b)?, a)", "half(half(b, k)?, a)")),
    (35, "*", ("part(x + 1)", "part(x + 3)")),
    (169, "root", ("1e-12", "0.000000000001")),
    (171, "*", ("between(a.key, b)", "between(b.key, a)")),
    (172, "*", ("size(xs, j)", "size(xs, 0)")),
    (173, "*", ("{ return true; }\n    false", "{ return false; }\n    true")),
    (174, "*", ("sum ^= *c ^ s;", "sum = s;")),
    (176, "lib", ("k ^ 1 }),", "k ^ 1 })")),
    (176, "*", ("self.all.push(k); k ^ 1", "self.all.push(k); k")),
    (177, "*", ("n + v.x", "n * v.x")),
)
STEPPED_WRONG = (
    (35, "lib", "half(half(k, b)?, a) };", "Some(half(k, b)?) };", "the bodies"),
    (35, "lib", "let by = |k: u64| -> Option<u64>", "let by = |k: u64| -> Option<u32>", "`closures` in `units.py` must have by"),
    (35, "lib", "part(x + 1)", "part(x + 2)", "the bodies"),
    (167, "lib", "let mut k = 0;", "let mut k = 1;", "the bodies"),
    (167, "lib", "while k < xs.len()", "while k <= xs.len()", "the bodies"),
    (167, "lib", "xs[k] = 0.0;", "xs[k] = 1.0;", "the bodies"),
    (167, "lib", "xs[k] = 0.0;", "xs[step] = 0.0;", "the bodies"),
    (167, "lib", "k += step;", "k += n;", "the bodies"),
    (167, "lib", "k += step; }", "k += step; } k = 0;", "the bodies"),
    (167, "*", "let step = n + 1;", "let step = n;", "the bodies"),
    (167, "*", "let step = n + 1;", "let step = n - 1;", "the bodies"),
    (167, "stepped", ".step_by(step)", ".step_by(n)", "the bodies"),
    (167, "stepped", "xs.iter_mut().step_by(step)", "xs.iter_mut().skip(1).step_by(step)", "the bodies"),
    (168, "lib", "size(xs, i) > size(xs, b) { i } else { b });\n    let b", "size(xs, b) > size(xs, i) { i } else { b });\n    let b", "the bodies"),
    (168, "lib", "-size(xs, i) > -size(xs, b)", "-size(xs, i) > size(xs, b)", "the bodies"),
    (168, "stepped", "most(&|i| -size(xs, i))", "most(&|i| size(xs, i))", "the bodies"),
    (168, "stepped", "most(&|i| -size(xs, i))", "most(&|i| -size(xs, i) + 1.0)", "the call of `most`"),
    (168, "stepped", "most(&|i| -size(xs, i))", "most(&|k| -size(xs, k * n))", "the bodies"),
    (168, "stepped", "of(i) > of(b)", "of(i) >= of(b)", "the bodies"),
    (168, "stepped", "of(i) > of(b)", "of(b) > of(i)", "the bodies"),
    (169, "root", "FAINT: f64 = 1e-12", "FAINT: f64 = 1e-11", "the constants"),
    (169, "stepped", "crate::root::FAINT", "crate::root::WIDE", "the constants"),
    (169, "lib", "SMALL: Real = 1e-12", "SMALL: Real = 1e-13", "the constants"),
    (170, "stepped", "f64::next_down", "f64::next_up", "the bodies"),
    (170, "lib", "Real::next_down)", "Real::abs)", "the bodies"),
    (170, "lib", "moved(x, Real::next_down)", "moved(Real::next_down(x), Real::next_down)", "the bodies"),
    (171, "stepped", ".zip(1..)", ".zip(0..)", "the bodies"),
    (171, "stepped", ".zip(1..)", ".zip(2..)", "the bodies"),
    (171, "stepped", "more(&b, &a) { b } else { a }", "more(&a, &b) { b } else { a }", "the bodies"),
    (171, "stepped", "more(&b, &a) { b } else { a }", "more(&b, &a) { a } else { b }", "the bodies"),
    (171, "stepped", ".skip(next)", ".take(next)", "the bodies"),
    (171, "stepped", "pairs.fold(part(k), longer)", "pairs.fold(k, longer)", "the bodies"),
    (171, "lib", "more(&wide, &most)", "more(&most, &wide)", "the bodies"),
    (171, "lib", "most = wide;", "most = part(wide);", "the bodies"),
    (171, "lib", "between(a.key, b)", "between(b.key, a)", "the bodies"),
    (171, "lib", "in next.iter()", "in rest.iter()", "the bodies"),
    (171, "lib", "let mut rest = marks;", "let mut rest = &marks[1..];", "the bodies"),
    (171, "lib", "let mut most = part(k);", "let mut most = k;", "the bodies"),
    (171, "*", "pub struct Mark { pub at: ", "pub struct Mark { pub at: Vec<u64>, pub key: u64 } pub struct Other { pub at: ", "widest (stepped): the bodies"),
    (172, "lib", "Vec::with_capacity(n)", "Vec::with_capacity(4)", "the bodies"),
    (172, "lib", "for j in 0..n { all", "for j in 1..n { all", "the bodies"),
    (172, "lib", "for j in 0..n { all", "for j in 0..=n { all", "the bodies"),
    (172, "lib", "all.push(size(xs, j));", "all.push(size(xs, n));", "the bodies"),
    (172, "lib", "all.push(size(xs, j));", "all.push(size(xs, j)); all.push(0.0);", "the bodies"),
    (172, "stepped", "(0..n).map(|j| size", "(0..n).rev().map(|j| size", "the bodies"),
    (173, "lib", "|| rows.iter()", "&& rows.iter()", "the bodies"),
    (173, "lib", "rows.iter().any(", "rows.iter().all(", "the bodies"),
    (173, "lib", "row.iter().any(", "row.iter().all(", "the bodies"),
    (173, "lib", "row.iter().any(", "xs.iter().any(", "the bodies"),
    (173, "lib", "row.iter().any(|v| v.is_nan())", "row.iter().any(|v| !v.is_nan())", "the bodies"),
    (173, "lib", "if xs.iter().any(", "if !xs.iter().any(", "the bodies"),
    (173, "stepped", ".flatten()", ".flatten().skip(1)", "the bodies"),
    (174, "lib", "for i in 0..N", "for i in 1..N", "the bodies"),
    (174, "lib", "turn[i]);", "turn[0]);", "the bodies"),
    (174, "lib", "&self.walls[i]", "&self.walls[N - 1 - i]", "the bodies"),
    (174, "lib", "sum ^= *c ^ s;", "sum ^= *c ^ s ^ turn[i];", "the bodies"),
    (174, "*", "let mut turn = [k; N];", "let mut turn = [k; 2];", "the bodies"),
    (174, "*", "let mut seen = [0u64; N];", "let mut seen = vec![0u64; N];", "the bodies"),
    (174, "*", "let mut sum = 0u64;", "let mut sum = 0u64; let mut turn = [1, 2];", "the bodies"),
    (174, "*", "pub walls: [u64; N]", "pub walls: [u64; 3]", "the bodies"),
    (174, "*", "pub walls: [u64; N]", "pub walls: Vec<u64>", "the bodies"),
    (174, "stepped", ".zip(&turn)", ".zip(turn.iter().rev())", "the bodies"),
    (174, "stepped", "seen.iter_mut().zip(", "seen.iter_mut().skip(1).zip(", "the bodies"),
    (175, "lib", "&'b [Real; N]", "&'a [Real; N]", "the heads"),
    (176, "lib", "at.into_mut(),", "{ self.all.push(k); at.into_mut() }", "the bodies"),
    (176, "lib", "self.all.push(k); k ^ 1", "self.all.push(k); k ^ 2", "the bodies"),
    (176, "lib", "self.of.entry(part(k))", "self.of.entry(k)", "the bodies"),
    (176, "lib", "Entry::Occupied(at) =>", "Entry::Vacant(at) =>", "the bodies"),
    (176, "lib", "use std::collections::hash_map::Entry;", "use std::collections::btree_map::Entry;", "the bodies"),
    (176, "stepped", "or_insert_with(|| { self", "or_insert_with(|| { return 1; self", "the bodies"),
    (177, "lib", "sqrt(v.dot(v))", "sqrt(v.dot(v) + 1.0)", "the bodies"),
    (177, "lib", "sqrt(v.dot(v))", "sqrt(v.dot(w))", "the bodies"),
    (177, "stepped", "v.dot(v).sqrt()", "v.dot(v).cbrt()", "the bodies"),
    (177, "stepped", "v.dot(v).sqrt()", "v.dot(v)", "the bodies"),
    (177, "*", "(self.x * o.x) + (self.y * o.y)", "(self.x * o.x) - (self.y * o.y)", "the bodies"),
    (177, "*", "{ (self.x * o.x) + (self.y * o.y) }", "{ -((self.x * o.x) + (self.y * o.y)) }", "the bodies"),
    (177, "*", "if x <= 0.0 { 0.0 }", "if x <= 0.0 { 1.0 }", "the bodies"),
    (177, "lib", "use roots::sqrt;", "use core::cbrt as sqrt;", "the bodies"),
    (175, "lib", "&'b [Real; N]", "[Real; N]", "the heads"),
    (175, "lib", "&'b [Real; N]", "&[Real; N]", "the heads"),
    (175, "lib", "for<'a, 'b> Fn", "for<'a, 'b> FnMut", "the heads"),
    (175, "lib", "&'b [Real; N]), Output = bool>", "&'b [Real; N]), Output = &'b bool>", "the heads"),
)
# The same for the rules from 178.
SEARCHED_RUST = """
pub fn half(k: u64) -> Option<u64> { if k > 3 { Some(k >> 1) } else { None } }
pub fn halved(k: u64, up: bool) -> Option<u64> {
    let next = if k > 9 {
        half(k)
    } else {
        let back = up && k != 5;
        back.then(|| half(k + 1)).flatten()
    };
    next
}
pub fn swept<const N: usize>(c: &[f64; N], x: f64) -> [f64; N] {
    let mut t = *c;
    for k in 0..N {
        let mut p = 0.0;
        for v in t.iter_mut().skip(k).rev() {
            p = p * x + *v;
            *v = p;
        }
    }
    t
}
pub fn numbered<const N: usize>(c: &[f64; N], j: i32) -> ([f64; N], i32) {
    let mut e = [0; N];
    let mut top = 0;
    for ((&v, o), i) in c.iter().zip(&mut e).zip(0..) {
        *o = i + j;
        if v > 1.0 { top = top.max(j * i); }
    }
    let mut out = *c;
    for (o, i) in out.iter_mut().zip(0..) { if j > i { *o = e[0] as f64; } }
    (out, top)
}
pub fn sought(c: &[u64]) -> Option<usize> {
    let n = c.len().checked_sub(1)?;
    (1..n).find(|&k| {
        let lower = c.iter();
        let mut any = false;
        let all = lower.into_iter().all(|&v| {
            any = true;
            c.iter().all(|&w| w + v > c[k])
        });
        any && all
    })
}
"""
SEARCHED_RATTLE = """
#[total]
pub fn half(k: u64) -> Option<u64> { if k > 3 { Some(k >> 1) } else { None } }
#[total]
pub fn halved(k: u64, up: bool) -> Option<u64> {
    let next = if k > 9 {
        half(k)
    } else {
        let back = up && k != 5;
        if back { half(k + 1) } else { None }
    };
    next
}
#[total]
pub fn swept<const N: usize>(c: &[f64; N], x: f64) -> [f64; N] {
    let mut t = *c;
    for k in 0..N {
        let mut p = 0.0;
        for v in t[k..].iter_mut().rev() {
            p = p * x + *v;
            *v = p;
        }
    }
    t
}
#[total]
pub fn numbered<const N: usize>(c: &[f64; N], j: i32) -> ([f64; N], i32) {
    let mut e = [0; N];
    let mut top = 0;
    for ((&v, o), i) in c.iter().zip(&mut e).zip(0..N as i32) {
        *o = i + j;
        if v > 1.0 { top = top.max(j * i); }
    }
    let mut out = *c;
    for (o, i) in out.iter_mut().zip(0..N as i32) { if j > i { *o = e[0] as f64; } }
    (out, top)
}
#[total]
pub fn sought(c: &[u64]) -> Option<usize>
    ensures { ⊤ }
{
    let n = c.len().checked_sub(1)?;
    (1..n).find(|at| -> bool
        requires { n.now ≤ 9 }
        ensures { ⊤ }
    {
        let &k = at;
        let lower = c.iter();
        let mut any = false;
        let mut all = true;
        for &v in lower {
            any = true;
            all = c.iter().all(|&w| w + v > c[k]);
            if !all { break; }
        }
        any && all
    })
}
"""
SEARCHED = Unit(
    name="searched",
    generic=True,
    rust={"searched": f"{FMATH}/searched.rs"},
    rattle={"lib": "proofs/searched/src/lib.rt"},
    functions={("lib", n): "searched" for n in ("half", "halved", "swept", "numbered", "sought")},
    imports={},
    fixed={},
    closures={("lib", "sought"): ("find(|at| -> bool",)},
    heads={"lib": ""},
    text={"searched": SEARCHED_RUST, "lib": SEARCHED_RATTLE},
)
SEARCHED_FINE = (
    (178, "searched", ("back.then(|| half(k + 1)).flatten()", "if back { half(k + 1) } else { None }")),
    (178, "searched", ("back.then(|| half(k + 1))", "back.then(|| { half(k + 1) })")),
    (179, "*", ("let mut t = *c;", "let mut t = [x; N];")),
    (179, "*", ("(c: &[f64; N], x: f64)", "(mut t: [f64; N], x: f64)"), ("    let mut t = *c;\n", "")),
    (180, "*", ("let mut out = *c;", "let mut out = [1.0; N];")),
    (180, "*", ("c.iter().zip(&mut e)", "e.iter_mut().zip(c)"), ("((&v, o), i)", "((o, &v), i)")),
    (180, "lib", (".iter_mut().zip(0..N as i32)", ".iter_mut().zip(0..)")),
    (181, "*", ("checked_sub(1)?", "wrapping_sub(1)")),
    (182, "*", ("any = true;", "let more = v > 7; any = more || any;")),
    (182, "*", ("any = true;", "any |= v > 7;")),
)
SEARCHED_WRONG = (
    (178, "searched", ".flatten()", "", "the bodies"),
    (178, "searched", "back.then(||", "(!back).then(||", "the bodies"),
    (178, "searched", "back.then(||", "up.then(||", "the bodies"),
    (178, "searched", "back.then(|| half(k + 1)).flatten()", "back.then(|| half(k + 1)).flatten().or(None)", "the bodies"),
    (178, "searched", "back.then(|| half(k + 1)).flatten()", "back.then_some(half(k + 1)).flatten()", "the bodies"),
    (178, "lib", "if back { half(k + 1) } else { None }", "if back { None } else { half(k + 1) }", "the bodies"),
    (178, "lib", "if back { half(k + 1) } else { None }", "if back { half(k + 1) } else { half(k) }", "the bodies"),
    (178, "*", "half(k + 1)", "Some(half(k + 1)?)", "the bodies"),
    (178, "*", "half(k + 1)", "return half(k + 1)", "the bodies"),
    (179, "searched", ".skip(k).rev()", ".rev().skip(k)", "the bodies"),
    (179, "searched", "t.iter_mut().skip(k)", "t.iter_mut().skip(k + 1)", "the bodies"),
    (179, "searched", "t.iter_mut().skip(k).rev()", "t.iter_mut().skip(k)", "the bodies"),
    (179, "searched", "for k in 0..N", "for k in 0..N + 1", "the bodies"),
    (179, "lib", "t[k..]", "t[..k]", "the bodies"),
    (179, "*", "for k in 0..N", "for k in 0..=N", "the bodies"),
    (179, "*", "for k in 0..N", "for k in 0..9", "the bodies"),
    (179, "*", "let mut p = 0.0;", "let mut p = 0.0; let k = 2 * k;", "the bodies"),
    (179, "*", "let mut t = *c;", "let mut t = [x; 4];", "the bodies"),
    (179, "*", "let mut t = *c;", "let mut t = longer(c);", "the bodies"),
    (179, "*", "(c: &[f64; N], x: f64)", "(c: &[f64], x: f64)", "the bodies"),
    (180, "searched", "out.iter_mut().zip(0..)", "out.iter_mut().zip(1..)", "the bodies"),
    (180, "searched", "out.iter_mut().zip(0..)", "out.iter_mut().zip(0..9)", "the bodies"),
    (180, "searched", "out.iter_mut().zip(0..)", "out.iter_mut().rev().zip(0..)", "the bodies"),
    (180, "lib", "out.iter_mut().zip(0..N as i32)", "out.iter_mut().zip(0..N as i64)", "the bodies"),
    (180, "lib", "out.iter_mut().zip(0..N as i32)", "out.iter_mut().zip(0..=N as i32)", "the bodies"),
    (180, "lib", "out.iter_mut().zip(0..N as i32)", "out.iter_mut().zip(0..N as i32 - 1)", "the bodies"),
    (180, "lib", "out.iter_mut().zip(0..N as i32)", "out.iter_mut().zip(1..N as i32)", "the bodies"),
    (180, "*", "let mut out = *c;", "let mut out = longer(c);", "the bodies"),
    (180, "*", "let mut out = *c;", "let mut out = [1.0; 9];", "the bodies"),
    (180, "*", "let mut out = *c;", "let out = longer(c); let mut out = *c;", "the bodies"),
    (181, "searched", "find(|&k|", "find(|k|", "the bodies"),
    (181, "lib", "let &k = at;", "", "the bodies"),
    (181, "lib", "let &k = at;", "let &k = &n;", "the bodies"),
    (181, "lib", "let &k = at;", "let &j = at;", "the bodies"),
    (181, "lib", "let mut any = false;", "let mut any = *at > 5;", "the bodies"),
    (181, "*", "(1..n).find(", "(1..9).find(", "shows what `find` gives"),
    (181, "*", "let n = c.len().checked_sub(1)?;", "let n = 9;", "shows what `find` gives"),
    (181, "*", "let n = c.len().checked_sub(1)?;", "let n = c.len().min(1);", "shows what `find` gives"),
    (181, "*", "(1..n).find(", "(1..=n).find(", "shows what `find` gives"),
    (182, "lib", "let mut all = true;", "let mut all = false;", "the bodies"),
    (182, "lib", "if !all { break; }", "", "the bodies"),
    (182, "lib", "if !all { break; }", "if all { break; }", "the bodies"),
    (182, "lib", "if !all { break; }", "if !any { break; }", "the bodies"),
    (182, "lib", "any = true;", "", "the bodies"),
    (182, "lib", "for &v in lower {", "for &v in lower.rev() {", "the bodies"),
    (182, "searched", "lower.into_iter().all(", "lower.into_iter().any(", "the bodies"),
    (182, "searched", "lower.into_iter().all(", "lower.into_iter().rev().all(", "the bodies"),
    (182, "*", "any = true;", "any = v.checked_sub(1)? > 1;", "the bodies"),
    (182, "*", "any = true;", "if v > 7 { return false; } any = true;", "the bodies"),
)
# The same for the rules 183 to 191.
STARTED_RUST = """
use core::ops::Deref;
#[derive(Clone, Copy)]
struct Spot { x: f64, sign: i8 }
#[derive(Clone, Copy)]
struct Few { values: [f64; 4], len: usize }
impl Few {
    pub const fn new() -> Self { Self { values: [0.0; 4], len: 0, } }
    fn push(&mut self, x: f64) { if let Some(slot) = self.values.get_mut(self.len) { *slot = x; self.len += 1; } }
    pub fn as_slice(&self) -> &[f64] { self.values.get(..self.len).unwrap_or(&[]) }
}
impl Deref for Few { type Target = [f64]; fn deref(&self) -> &[f64] { self.as_slice() } }
#[derive(Clone, Copy)]
struct Two<const N: usize> { hi: [f64; N], lo: [f64; N] }
impl<const N: usize> Two<N> {
    fn errs(&self, x: f64) -> f64 {
        let (Some((&lead, rest)), Some((&least, low))) = (self.hi.split_last(), self.lo.split_last()) else { return 0.0; };
        let mut errs = [(0.0, 0.0); N];
        let mut s = lead;
        for (e, &a) in errs.iter_mut().zip(rest).rev() { *e = (s, a); s = s * x + a; }
        let mut err = least;
        for (&(a, b), &l) in errs.iter().zip(low).rev() { err = err * x + (a + b + l); }
        s + err
    }
    fn raised(&self, more: &[f64]) -> f64 {
        let mut tops = [0.0; N];
        for (e, _) in tops.iter_mut().zip(more) { *e = 1.0; }
        self.errs(tops[0])
    }
    fn slope(&self, x: f64) -> f64 {
        let terms = self.hi.iter().copied().zip(self.lo).enumerate().skip(1);
        sum_of(terms.rev().map(|(i, (h, l))| { if i < N { h } else { l } }), x)
    }
}
fn sum_of(terms: impl Iterator<Item = f64>, x: f64) -> f64 { let mut s = x; for y in terms { s += y; } s }
fn step(x: f64, mut beyond: Option<&dyn Fn() -> f64>) -> f64 {
    if let Some(beyond) = beyond.take() { let far = beyond(); if far > x { return far; } }
    x
}
fn between(points: &[f64], up: bool) -> f64 {
    let mut spots = [Spot { x: 0.0, sign: 0 }; 4];
    for (slot, &x) in spots.iter_mut().zip(points) { *slot = Spot { x, sign: 1 }; }
    let spots = spots.get_mut(..points.len()).unwrap_or(&mut []);
    if !spots.is_sorted_by(|a, b| a.x <= b.x) { spots.sort_by(|a, b| a.x.total_cmp(&b.x)); }
    let spots = &*spots;
    let mut inner = [None; 4];
    let mut last = 0.0;
    for ((slot, s), next) in inner.iter_mut().zip(spots).zip(spots.iter().skip(1)) {
        last = next.x;
        if s.sign < next.sign { let lo = s.x; *slot = Some(step(lo, None)); }
    }
    let known = inner.iter().flatten().count();
    let near = if known > 1 { mean(inner.iter().flatten().copied()) } else { None };
    let pick = |lo: f64, start: Option<f64>, fallback: &dyn Fn() -> f64| {
        match (start, near) { (Some(t), _) if lo < t => t, (_, Some(a)) if lo < a => a, _ => fallback() }
    };
    let beyond = || last * 2.0;
    let start = pick(last, if up { Some(1.0) } else { None }, &beyond);
    step(start, Some(&beyond))
}
fn mean(items: impl Iterator<Item = f64>) -> Option<f64> { let mut s = 0.0; for x in items { s += x; } if s > 1.0 { Some(s) } else { None } }
fn scaled<const N: usize>(c: &[f64; N], up: bool, solve: fn(&[f64; N]) -> f64) -> f64 {
    let b = c.map(|v| -v);
    let r = solve(&b);
    if up { r } else { -r }
}
fn highest(xs: &[f64], lo: f64) -> f64 {
    let m = xs.len();
    let climb = |mut k: usize, key: &dyn Fn(usize) -> f64| {
        for _ in 0..m {
            if key(k + 1) > key(k) {
                k += 1;
            }
        }
        k
    };
    let k = climb(0, &|i| xs[i % m] - lo);
    xs[k % m]
}
fn counted(n: u8, x: f64) -> f64 {
    let signed = |y: f64| { if n > 3 { y } else { -y } };
    signed(x)
}
fn both(c: &[f64; 2]) -> f64 { c[0] - c[1] }
fn third(c: &[f64; 3]) -> f64 { c[0] - c[2] }
fn solved(c: &[f64], up: bool) -> f64 {
    match *c {
        [a, b] => scaled(&[a, b], up, both),
        [a, b, d] => scaled(&[a, b, d], up, third),
        _ => 0.0,
    }
}
"""
STARTED_RATTLE = """
use core::cmp::Ordering;
use core::marker::Unconditional;
use core::num::MaybeNan;
use core::ops::DerefSlice;
type Real = MaybeNan<f64>;
#[derive(Clone, Copy)]
struct Spot { x: Real, sign: i8 }
#[derive(Clone, Copy)]
struct Few { values: [Real; 4], len: usize }
impl Few {
    #[total]
    pub const fn new() -> Self { Self { values: [0.0; 4], len: 0, } }
    #[total]
    fn push(&mut self, x: Real) { if let Some(slot) = self.values.get_mut(self.len) { *slot = x; self.len += 1; } }
    #[total]
    pub fn as_slice(&self) -> &[Real] { self.values.get(..self.len).unwrap_or(&[]) }
}
impl DerefSlice for Few { type Elem = Real; #[total] fn deref(&self) -> &[Real] { self.as_slice() } }
trait FloatTests: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }
impl FloatTests for f64 { #[total] fn total_cmp(&self, other: &f64) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }
trait NumberOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }
impl NumberOrder for f64 { #[total] fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }
#[total]
fn no_start<F: Fn() -> Real + Drop + Unconditional>(_start: F) -> Option<F> { None }
#[total]
fn is_in_order(spots: &[Spot]) -> bool {
    for (a, b) in spots.iter().zip(spots.iter().skip(1)) { if !(a.x <= b.x) { return false; } }
    true
}
#[total]
fn sort_spots(spots: &mut [Spot]) {
    if spots.iter().any(|s| s.x.is_nan()) {
        spots.sort_by(|a, b| FloatTests::total_cmp(&a.x, &b.x));
    } else {
        spots.sort_by(|a, b| NumberOrder::total_cmp(&a.x, &b.x));
    }
}
#[total]
fn found_in(inner: &[Option<Real>; 4]) -> Few {
    let mut found = Few::new();
    for root in inner { if let Some(x) = *root { found.push(x); } }
    found
}
#[total]
fn pick<B: Fn() -> Real + Drop + Unconditional>(near: Option<Real>, lo: Real, start: Option<Real>, fallback: B) -> Real {
    match (start, near) { (Some(t), _) if lo < t => t, (_, Some(a)) if lo < a => a, _ => fallback() }
}
#[total]
fn solve<const N: usize>(c: &[Real; N]) -> Real {
    match *c.as_slice() {
        [a, b] => both(&[a, b]),
        [a, b, d] => third(&[a, b, d]),
        _ => 0.0,
    }
}
#[derive(Clone, Copy)]
struct Two<const N: usize> { hi: [Real; N], lo: [Real; N] }
impl<const N: usize> Two<N> {
    #[total]
    fn errs(&self, x: Real) -> Real {
        let (Some((&lead, rest)), Some((&least, low))) = (self.hi.split_last(), self.lo.split_last()) else { return 0.0; };
        let mut errs = [(0.0, 0.0); N];
        let mut s = lead;
        for (e, &a) in errs[..rest.len()].iter_mut().rev().zip(rest.iter().rev()) { *e = (s, a); s = s * x + a; }
        let mut err = least;
        for (&(a, b), &l) in errs[..low.len()].iter().rev().zip(low.iter().rev()) { err = err * x + (a + b + l); }
        s + err
    }
    #[total]
    fn raised(&self, more: &[Real]) -> Real {
        let mut tops = [0.0; N];
        for e in tops[..more.len()].iter_mut() { *e = 1.0; }
        self.errs(tops[0])
    }
    #[total]
    fn slope(&self, x: Real) -> Real {
        let pairs = self.hi[1..].iter().copied().rev().zip(self.lo[1..].iter().copied().rev());
        let terms = (1..N).rev().zip(pairs);
        sum_of(terms.map(|t: (usize, (Real, Real))| -> Real ensures { ⊤ } { let (i, (h, l)) = t; if i < N { h } else { l } }), x)
    }
}
#[total]
fn sum_of(terms: impl Iterator<Item = Real>, x: Real) -> Real { let mut s = x; for y in terms { s += y; } s }
#[total]
fn step<F: Fn() -> Real + Drop + Unconditional>(x: Real, mut beyond: Option<F>) -> Real {
    if let Some(beyond) = beyond.take() { let far = beyond(); if far > x { return far; } }
    x
}
#[total]
fn between(points: &[Real], up: bool) -> Real {
    let mut spots = [Spot { x: 0.0, sign: 0 }; 4];
    for (slot, &x) in spots.iter_mut().zip(points) { *slot = Spot { x, sign: 1 }; }
    let spots = spots.get_mut(..points.len()).unwrap_or(&mut []);
    if !is_in_order(spots) { sort_spots(spots); }
    let spots = &*spots;
    let mut inner = [None; 4];
    let mut last = 0.0;
    let mut slots = inner.iter_mut();
    for (s, next) in spots.iter().zip(spots.iter().skip(1)) {
        let slot = slots.next();
        last = next.x;
        if s.sign < next.sign { let lo = s.x; if let Some(slot) = slot { *slot = Some(step(lo, no_start(|| lo))); } }
    }
    let found = found_in(&inner);
    let known = found.len();
    let near = if known > 1 { mean(found.iter().copied()) } else { None };
    let beyond = || last * 2.0;
    let start = pick(near, last, if up { Some(1.0) } else { None }, &beyond);
    step(start, Some(&beyond))
}
#[total]
fn mean(items: impl Iterator<Item = Real>) -> Option<Real> { let mut s = 0.0; for x in items { s += x; } if s > 1.0 { Some(s) } else { None } }
#[total]
fn scaled<const N: usize>(c: &[Real; N], up: bool) -> Real {
    let b = c.map(|v| -v);
    let r = solve(&b);
    if up { r } else { -r }
}
#[total]
fn highest(xs: &[Real], lo: Real) -> Real {
    let m = xs.len();
    let k = climb(m, 0, |i| xs[i % m] - lo);
    xs[k % m]
}
#[total]
fn climb(m: usize, mut k: usize, key: impl Fn(usize) -> Real) -> usize {
    for _ in 0..m {
        if key(k + 1) > key(k) {
            k += 1;
        }
    }
    k
}
#[total]
fn counted(n: u8, x: Real) -> Real {
    signed(n, x)
}
#[total]
fn signed(n: u8, y: Real) -> Real { if n > 3 { y } else { -y } }
#[total]
fn both(c: &[Real; 2]) -> Real { c[0] - c[1] }
#[total]
fn third(c: &[Real; 3]) -> Real { c[0] - c[2] }
#[total]
fn solved(c: &[Real], up: bool) -> Real {
    match *c {
        [a, b] => scaled(&[a, b], up),
        [a, b, d] => scaled(&[a, b, d], up),
        _ => 0.0,
    }
}
"""
STARTED = Unit(
    name="started",
    generic=True,
    rust={"started": "crates/scx-algo/src/started.rs"},
    rattle={"lib": "proofs/started/src/lib.rt"},
    functions={("lib", n): "started" for n in ("Few::new", "Few::push", "Few::as_slice", "Two::errs", "Two::raised", "Two::slope", "sum_of", "step", "between", "pick", "mean", "scaled", "solve", "both", "third", "solved", "highest", "climb", "counted", "signed")},
    structs={("lib", n): "started" for n in ("Spot", "Few", "Two")},
    imports={"started": {}},
    known={"started": {"Deref": "core::ops"}},
    left_out={"started": ("<Few as Deref>",)},
    fixed={
        ("lib", "no_start"): "fn no_start<F: Fn() -> Real>(_start: F) -> Option<F> { None }",
        ("lib", "is_in_order"): "fn is_in_order(spots: &[Spot]) -> bool"
        " { for (a, b) in spots.iter().zip(spots.iter().skip(1)) { if !(a.x <= b.x) { return false; } } true }",
        ("lib", "sort_spots"): "fn sort_spots(spots: &mut [Spot])"
        " { if spots.iter().any(|s| { s.x.is_nan() }) { spots.sort_by(|a, b| { FloatTests::total_cmp(&a.x, &b.x) }); }"
        " else { spots.sort_by(|a, b| { NumberOrder::total_cmp(&a.x, &b.x) }); } }",
        ("lib", "found_in"): "fn found_in(inner: &[Option<Real>; 4]) -> Few"
        " { let mut found = Few::new(); for root in inner { if let Some(x) = *root { found.push(x); } } found }",
    },
    heads={"lib": "use core::cmp::Ordering; use core::marker::Unconditional; use core::num::MaybeNan; use core::ops::DerefSlice; type Real = MaybeNan<f64>;"
    " impl Few { } impl<const N: usize> Two<N> { }"},
    rattle_only={
        ("lib", "<Few as DerefSlice>"): "impl DerefSlice for Few { type Elem = f64; fn deref(&self) -> &[f64] { self.as_slice() } }",
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn total_cmp(&self, other: &f64) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
        ("lib", "NumberOrder"): "trait NumberOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as NumberOrder>"): "impl NumberOrder for f64 { fn total_cmp(&self, other: &Self) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    lifted={("started", "between", "pick"): "fn pick(near: Option<f64>, lo: f64, start: Option<f64>, fallback: impl Fn() -> f64) -> f64",
    ("started", "highest", "climb"): "fn climb(m: usize, mut k: usize, key: impl Fn(usize) -> f64) -> usize",
    ("started", "counted", "signed"): "fn signed(n: u8, y: f64) -> f64"},
    chosen={("started", "scaled", "solve"): "fn solve<const N: usize>(c: &[f64; N]) -> f64 { match *c.as_slice() {"
    " [a, b] => both(&[a, b]), [a, b, d] => third(&[a, b, d]), _ => 0.0, } }"},
    closures={("lib", "Two::slope"): ("map(|t: (usize, (Real, Real))| -> Real",)},
    text={"started": STARTED_RUST, "lib": STARTED_RATTLE},
)
STARTED_FINE = (
    (183, "*", ("if far > x { return far; }", "if far > x { return far + x; }")),
    (185, "started", ("scaled(&[a, b], up, both)", "scaled(&[a, b], up, both,)")),
    (186, "*", ("s = s * x + a; }", "s = s + a; }")),
    (188, "lib", ("spots.iter().any(|s| s.x.is_nan())", "spots.iter().any(|s| { s.x.is_nan() })")),
    (191, "*", ("last = next.x;", "last = next.x; if last > 9.0 { continue; }")),
    (191, "*", ("last = next.x;", "if next.x > 9.0 { break; }")),
    (191, "*", ("sign: 0 }; 4];", "sign: 0 }; 3];")),
)
STARTED_WRONG = (
    (183, "started", "Option<&dyn Fn() -> f64>", "Option<&dyn Fn() -> f32>", "step (started)"),
    (183, "started", "Option<&dyn Fn() -> f64>", "Option<&dyn Fn(f64) -> f64>", "step (started)"),
    (183, "started", "Option<&dyn Fn() -> f64>", "Option<&mut dyn FnMut() -> f64>", "step (started)"),
    (183, "started", "Option<&dyn Fn() -> f64>", "&dyn Fn() -> f64", "step (started)"),
    (183, "lib", "step<F: Fn() -> Real", "step<F: FnMut() -> Real", "step (started)"),
    (183, "lib", "mut beyond: Option<F>)", "mut beyond: Option<F>, more: F)", "step (started)"),
    (184, "started", "step(lo, None)", "step(lo, Some(&|| lo))", "the bodies"),
    (184, "lib", "no_start(|| lo)", "no_start(|| step(lo, None))", "the bodies"),
    (184, "lib", "-> Option<F> { None }", "-> Option<F> { Some(_start) }", "no_start (lib)"),
    (184, "lib", "no_start(|| lo)", "Some(|| lo)", "the bodies"),
    (184, "lib", "no_start(|| lo)", "no_start(|| other)", "the bodies"),
    (185, "started", "up, both)", "up, other)", "does not end with the name"),
    (185, "started", "up, both)", "up, |c| both(c))", "does not end with the name"),
    (185, "started", "let r = solve(&b);", "let f = solve; let r = f(&b);", "a use that is not a call"),
    (185, "started", "let r = solve(&b);", "let solve = both; let r = solve(&b);", "a use that is not a call"),
    (185, "started", "solve: fn(&[f64; N]) -> f64)", "solve: fn(&[f64; N]) -> f32)", "not the last one, with the type"),
    (185, "started", "solve: fn(&[f64; N]) -> f64)", "solve: &dyn Fn(&[f64; N]) -> f64)", "not the last one, with the type"),
    (185, "started", "up: bool, solve: fn(&[f64; N]) -> f64)", "solve: fn(&[f64; N]) -> f64, up: bool)", "not the last one"),
    (185, "started", "fn third(c: &[f64; 3])", "fn third(c: &[f64])", "does not take the array"),
    (185, "started", "fn both(c: &[f64; 2]) -> f64 {", "fn both<const M: usize>(c: &[f64; M]) -> f64 {", "does not take the array"),
    (185, "started", "fn both(c: &[f64; 2])", "fn solve(x: f64) -> f64 { x } fn both(c: &[f64; 2])", "the file has this name"),
    (185, "started", "    match *c {\n        [a, b] => scaled", "    let both = third; match *c {\n        [a, b] => scaled", "is another value"),
    (185, "started", "    match *c {\n        [a, b] => scaled", "    let scaled = first; match *c {\n        [a, b] => scaled", "is not a call"),
    (185, "started", "    match *c {\n        [a, b] => scaled", "    let g = scaled; match *c {\n        [a, b] => scaled", "is not a call"),
    (185, "lib", "both(&[a, b])", "both(&[b, a])", "solve (started)"),
    (185, "lib", "third(&[a, b, d])", "both(&[a, b])", "solve (started)"),
    (186, "started", "errs.iter_mut().zip(rest).rev()", "errs.iter_mut().rev().zip(rest)", "the bodies"),
    (186, "started", "errs.iter_mut().zip(rest).rev()", "errs.iter_mut().zip(rest)", "the bodies"),
    (186, "started", "errs.iter_mut().zip(rest).rev()", "errs.iter_mut().zip(low).rev()", "the bodies"),
    (186, "started", "errs.iter().zip(low).rev()", "errs.iter().zip(rest).rev()", "the bodies"),
    (186, "lib", "errs[..low.len()]", "errs[..rest.len()]", "the bodies"),
    (186, "lib", "errs[..low.len()]", "errs[1..low.len()]", "the bodies"),
    (186, "lib", ".zip(low.iter().rev())", ".zip(low.iter())", "the bodies"),
    (186, "lib", "for e in tops[..more.len()]", "for e in tops[1..more.len()]", "the bodies"),
    (186, "*", "let mut tops = [0.0; N];", "let mut tops = made(N);", "raised (started): the bodies"),
    (186, "*", "let mut tops = [0.0; N];", "let mut tops = [0.0; N]; let tops = made(tops);", "raised (started): the bodies"),
    (186, "started", "raised(&self, more: &[f64])", "raised(&self, more: &Few)", "raised (started)"),
    (186, "*", "let mut tops = [0.0; N];", "let mut tops = [0.0; N]; let more = made(more);", "raised (started): the bodies"),
    (186, "started", "for (e, _) in", "for (_, e) in", "the bodies"),
    (186, "*", "let mut errs = [(0.0, 0.0); N];", "let mut errs = made(N);", "the bodies"),
    (186, "*", "let mut s = lead;", "let mut s = lead; let rest = made(rest);", "the bodies"),
    (186, "*", "(self.hi.split_last(), self.lo.split_last())", "(self.hi.split_last(), self.lo.parts())", "the bodies"),
    (186, "*", "(self.hi.split_last(), self.lo.split_last())", "(self.hi.parts(), self.lo.split_last())", "the bodies"),
    (187, "started", ".enumerate().skip(1)", ".enumerate().skip(2)", "the bodies"),
    (187, "started", ".enumerate().skip(1)", ".skip(1).enumerate()", "the bodies"),
    (187, "started", "terms.rev().map(", "terms.map(", "the bodies"),
    (187, "started", ".zip(self.lo)", ".zip(self.hi)", "the bodies"),
    (187, "lib", "self.lo[1..]", "self.lo[..1]", "no type in `Two::slope` shows"),
    (187, "lib", "self.lo[1..].iter().copied().rev()", "self.lo[1..].iter().copied()", "the bodies"),
    (187, "lib", "(1..N).rev()", "(0..N).rev()", "the bodies"),
    (187, "lib", "(1..N).rev()", "(1..N)", "the bodies"),
    (187, "*", "; N] }\nimpl<const N", "; 3] }\nimpl<const N", "slope (started): the bodies"),
    (187, "*", "fn slope(&self,", "fn slope(self,", "slope (started): the bodies"),
    (187, "lib", "let (i, (h, l)) = t;", "let (i, (l, h)) = t;", "the bodies"),
    (188, "started", "a.x <= b.x", "a.x < b.x", "the bodies"),
    (188, "started", "a.x <= b.x", "b.x <= a.x", "the bodies"),
    (188, "started", "a.x <= b.x", "a.sign <= b.sign", "the bodies"),
    (188, "started", "a.x.total_cmp(&b.x)", "b.x.total_cmp(&a.x)", "the bodies"),
    (188, "started", "spots.sort_by(", "spots.sort_unstable_by(", "the bodies"),
    (188, "lib", "if !is_in_order(spots)", "if is_in_order(spots)", "the bodies"),
    (188, "lib", "NumberOrder::total_cmp(&a.x, &b.x)", "NumberOrder::total_cmp(&b.x, &a.x)", "sort_spots (lib)"),
    (188, "lib", "{ return false; }", "{ return true; }", "is_in_order (lib)"),
    (188, "*", "let spots = &*spots;", "let spots = &*spots; let is_in_order = 1;", "the bodies"),
    (189, "started", "inner.iter().flatten().count()", "inner.iter().count()", "the bodies"),
    (189, "started", "mean(inner.iter().flatten().copied())", "mean(inner.iter().rev().flatten().copied())", "the bodies"),
    (189, "lib", "mean(found.iter().copied())", "mean(found.iter().rev().copied())", "the bodies"),
    (189, "lib", "let known = found.len();", "let known = found.len() + found.iter().count();", "the bodies"),
    (189, "*", "let near = if known > 1 {", "inner[0] = Some(1.0); let near = if known > 1 {", "the bodies"),
    (189, "*", "self.len += 1;", "self.len += 2;", "the bodies"),
    (189, "*", "self.values.get(..self.len)", "self.values.get(1..self.len)", "the bodies"),
    (189, "*", "pub const fn new()", "pub fn len(&self) -> usize { 3 } pub const fn new()", "the bodies"),
    (189, "*", "let mut inner = [None; 4];", "let mut inner = [None; 5];", "the bodies"),
    (190, "started", "let near = if", "let mut near = if", "not the name of one `let` before it"),
    (190, "*", "let beyond = ||", "let near = Some(2.0); let beyond = ||", "not the name of one `let` before it"),
    (190, "started", "None }, &beyond);", "None }, beyond);", "does not give it"),
    (190, "started", "None }, &beyond);", "None }, &beyond.f);", "does not give it"),
    (190, "started", "fallback: &dyn Fn() -> f64|", "fallback: &dyn Fn() -> f32|", "the type of `fallback`"),
    (190, "started", "fallback: &dyn Fn() -> f64|", "fallback: &mut dyn FnMut() -> f64|", "the type of `fallback`"),
    (190, "started", "fn counted(n: u8, x: f64) -> f64 {", "fn counted(x: f64) -> f64 { let n = 3;", "no type in the text decides the numbers"),
    (190, "started", "fn counted(n: u8, x: f64) -> f64 {", "fn counted(x: f64) -> f64 { { let n = 3; }", "not the name of one `let` before it"),
    (190, "lib", "pick(near, last,", "pick(Some(1.0), last,", "the bodies"),
    (190, "started", "let m = xs.len();", "let m = 4;", "no type in the text decides the numbers in `m`"),
    (190, "started", "let m = xs.len();", "let m = xs.len() / 2;", "no type in the text decides the numbers in `m`"),
    (190, "started", "let m = xs.len();", "let m = xs.first();", "no type in the text decides the numbers in `m`"),
    (190, "started", "highest(xs: &[f64], lo: f64)", "highest(xs: &Few, lo: f64)", "no type in the text decides the numbers in `m`"),
    (190, "started", "let m = xs.len();", "let xs = made(xs); let m = xs.len();", "no type in the text decides the numbers in `m`"),
    (190, "started", "let m = xs.len();", "let mut m = xs.len();", "not the name of one `let` before it"),
    (190, "started", "let k = climb(0,", "let m = 1; let k = climb(0,", "not the name of one `let` before it"),
    (190, "started", "|mut k: usize, key", "|k: usize, key", "the type of `k`"),
    (190, "started", "|mut k: usize, key", "|mut k: u32, key", "the type of `k`"),
    (190, "started", "for _ in 0..m {\n            if key(k + 1)", "for _ in 1..m {\n            if key(k + 1)", "climb (started): the bodies"),
    (190, "lib", "climb(m, 0,", "climb(m, 1,", "highest (started): the bodies"),
    (190, "lib", "climb(m, 0,", "climb(3, 0,", "highest (started): the bodies"),
    (190, "lib", "fn climb(m: usize, mut k: usize", "fn climb(mut m: usize, mut k: usize", "climb (started)"),
    (191, "*", "let mut inner = [None; 4];", "let mut inner = [None; 3];", "the bodies"),
    (191, "*", "sign: 0 }; 4];", "sign: 0 }; 5];", "the bodies"),
    (191, "*", "let spots = &*spots;", "let spots = longer(spots);", "the bodies"),
    (191, "*", ".unwrap_or(&mut []);", ".unwrap_or(more);", "the bodies"),
    (191, "started", ".zip(spots).zip(spots.iter().skip(1))", ".zip(spots).zip(spots.iter().skip(2))", "the bodies"),
    (191, "started", ".zip(spots).zip(spots.iter().skip(1))", ".skip(1).zip(spots).zip(spots.iter().skip(1))", "the bodies"),
    (191, "started", "((slot, s), next)", "((slot, next), s)", "the bodies"),
    (191, "lib", "let slot = slots.next();", "slots.next(); let slot = slots.next();", "the bodies"),
    (191, "lib", "let slot = slots.next();", "let slot = slots.next_back();", "the bodies"),
    (191, "lib", "let slot = slots.next();\n        last = next.x;", "last = next.x; let slot = slots.next();", "the bodies"),
    (191, "lib", "no_start(|| lo))); }", "no_start(|| lo))); } else { last = 0.0; }", "the bodies"),
    (191, "*", "last = next.x;", "last = next.x; let slot = s;", "the bodies"),
    (186, "*", "    pub const fn new()", "    fn rev(&self) -> f64 { 0.0 } pub const fn new()", "the bodies"),
    (189, "*", "let mut s = 0.0; for x in items {", "let mut s = 0.0; if items.size_hint().0 > 1 { s = 1.0; } for x in items {", "the bodies"),
    (184, "*", "let mut last = 0.0;", "let mut last = 0.0; let no_start = 1;", "the bodies"),
    (187, "*", "{ l } }), x)", "{ l } }), x + terms.last())", "the bodies"),
    (187, "lib", "(1..N).rev().zip(pairs)", "(1..4).rev().zip(pairs)", "no type in `Two::slope` shows"),
    (189, "*", "let mut last = 0.0;", "let mut last = 0.0; let found = 1;", "the bodies"),
    (191, "*", "last = next.x;", "last = next.x; slots.next();", "the bodies"),
    (191, "*", "last = next.x;", "last = next.x; inner[0] = None;", "the bodies"),
)
# The same for the rules 192 to 198, and for the second form of the rule 169.
JOINED_LIMITS = """
pub const FAR: f64 = 1.0e5;
pub const NEAR: f64 = 1.0e-5;
"""
JOINED_LINE = """
pub struct Hull1d { min: f64, max: f64 }
impl Default for Hull1d { fn default() -> Self { Self::EMPTY } }
impl Hull1d { pub const EMPTY: Self = Self { min: f64::INFINITY, max: f64::NEG_INFINITY }; }
"""
JOINED_PLANE = """
use crate::extent1d::Hull1d;
#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct Hull2d { x: Hull1d, y: Hull1d }
impl Hull2d { pub const EMPTY: Self = Self { x: Hull1d::EMPTY, y: Hull1d::EMPTY }; }
"""
JOINED_HULLS = """
pub struct Hull2d { x: Hull1d, y: Hull1d }
impl Hull2d { pub const EMPTY: Self = Self { x: Hull1d::EMPTY, y: Hull1d::EMPTY }; }
impl Default for Hull2d { ghost is_default = { specs.Empty }; #[total] fn default() -> Self { Self::EMPTY } }
"""
JOINED_RUST = """
use crate::extent2d::Hull2d;
pub struct Spot { pub x: f64, pub y: f64, pub z: f64 }
impl Spot {
    pub fn new(x: f64, y: f64, z: f64) -> Self { Self { x, y, z } }
    pub fn turned(self) -> Self { Self::new(self.y, self.x, self.z) }
}
pub struct Width(f64);
pub struct Zone(Width);
impl Zone { pub const WIDE: Self = Self(Width(crate::limits::FAR)); }
const THIN: f64 = 1.0 / (1u64 << 20) as f64;
pub fn within(x: f64) -> bool { x < (1_u64 << 50) as f64 && x > THIN }
pub fn wide() -> Zone { Zone::WIDE }
pub fn hull() -> Hull2d { Hull2d::default() }
pub fn flat(rows: Option<Vec<[f64; 1]>>) -> Option<Vec<f64>> { rows.map(Vec::into_flattened) }
pub fn largest(rows: &[f64], size: usize, least: f64) -> f64 {
    let most = (0..size).filter_map(|i| rows.get(i * 2)).fold(least, |m: f64, d| m.max(d.abs()));
    most + least
}
pub fn turned(p: Spot, face: [Spot; 3], other: f64) -> f64 {
    let mut s = 0.0;
    let views: [fn(Spot) -> Spot; 3] = [|q| Spot::new(q.y, q.z, q.x), |q| Spot::new(q.z, q.x, q.y), |q| q.turned()];
    for view in views {
        let [a, b, c] = face.map(view);
        if a.x > b.x { continue; }
        s = s + view(p).x * c.x;
    }
    s
}
pub fn spans(p: Spot, face: [Spot; 3]) -> f64 {
    let size = |of: fn(&Spot) -> f64| of(&p) + of(&face[0]);
    let far = |of: fn(Spot) -> f64| {
        let a = of(p);
        a - of(face[1])
    };
    let far = {
        let a = far(|s| s.x);
        a + far(|s| s.y) + size(|v| v.x) * size(|v| v.y)
    };
    far + size(|v| v.z)
}
pub fn beside(p: Spot, face: [Spot; 3], other: bool) -> bool {
    let clear = |axis: fn(Spot) -> f64, both: bool| {
        let (q, ends) = (axis(p), face.map(axis));
        ends.iter().all(|&e| e < q) || (both && ends.iter().all(|&e| e > q))
    };
    clear(|q| q.x, true) || clear(|q| q.y, false) || clear(|q| q.z, other)
}
fn few<T>(n: usize) -> bool { n < 9 }
pub fn room(n: usize) -> bool { n.checked_mul(3).is_some_and(few::<f64>) }
fn size(x: &f64) -> f64 { x.abs() }
pub fn longest(x: f64, y: f64, z: f64) -> Option<f64> {
    let parts = [x * y, y - z, z];
    let most = parts.iter().map(size).reduce(|a, b| if b - a > 0.0 { b } else { a })?;
    (most > 0.0).then_some(most)
}
pub struct Row { points: Vec<f64>, more: Vec<f64>, most: f64 }
impl Row {
    pub fn made(x: f64) -> Self { Self { points: vec![x], more: vec![x, x], most: x } }
    pub fn whole(&self) -> f64 {
        let points = self.points.iter().map(|&x| x + 1.0);
        let more = self.more.iter().flat_map(|&x| [x, x + 2.0]);
        let mut s = 0.0;
        for x in points.chain(more) {
            if x > 9.0 { continue; }
            s = s + x;
        }
        s
    }
    pub fn sum(&self) -> f64 { self.most + 1.0 }
    pub fn half(&self) -> f64 { self.sum() * 0.5 }
    pub fn both(&self) -> f64 { self.half() + Self::made(3.0).sum() }
}
"""
JOINED_RATTLE = """use core::num::MaybeNan;
use extents::Hull2d;
type Real = MaybeNan<f64>;
pub struct Spot { pub x: Real, pub y: Real, pub z: Real }
impl Spot {
    #[total]
    pub fn new(x: Real, y: Real, z: Real) -> Self { Self { x, y, z } }
    #[total]
    pub fn turned(self) -> Self { Self::new(self.y, self.x, self.z) }
}
pub struct Width(Real);
pub struct Zone(Width);
impl Zone { pub const WIDE: Self = Self(Width(FAR)); }
pub const FAR: Real = 1.0e5;
const THIN: Real = 9.5367431640625e-7;
#[total]
pub fn within(x: Real) -> bool { x < 1125899906842624.0 && x > THIN }
#[total]
pub fn wide() -> Zone { Zone::WIDE }
#[total]
pub fn hull() -> Hull2d { Hull2d::default() }
#[total]
fn joined(rows: Vec<[Real; 1]>) -> Vec<Real> {
    let mut all = Vec::with_capacity(rows.len());
    for [x] in rows { all.push(x); }
    all
}
#[total]
pub fn flat(rows: Option<Vec<[Real; 1]>>) -> Option<Vec<Real>> { rows.map(joined) }
#[total]
pub fn largest(rows: &[Real], size: usize, least: Real) -> Real {
    let mut most = least;
    for i in 0..size {
        if let Some(d) = rows.get(i * 2) { most = most.max(d.abs()); }
    }
    most + least
}
#[total]
pub fn turned(p: Spot, face: [Spot; 3], other: Real) -> Real {
    let mut s = 0.0;
    for step in 0..3usize {
        let view = |q: Spot| -> Spot
            ensures { specs.Turned step q result }
            { match step { 0 => Spot::new(q.y, q.z, q.x), 1 => Spot::new(q.z, q.x, q.y), _ => q.turned(), } };
        let [a, b, c] = face.map(view);
        if a.x > b.x { continue; }
        s = s + view(p).x * c.x;
    }
    s
}
#[total]
pub fn spans(p: Spot, face: [Spot; 3]) -> Real {
    let size = |part: usize| {
        let of = |v: &Spot| -> Real { match part { 0 => v.x, 1 => v.y, _ => v.z, } };
        of(&p) + of(&face[0])
    };
    let far = |part: usize| {
        let of = |s: Spot| -> Real { match part { 0 => s.x, _ => s.y, } };
        let a = of(p);
        a - of(face[1])
    };
    let far = {
        let a = far(0);
        a + far(1) + size(0) * size(1)
    };
    far + size(2)
}
#[total]
pub fn beside(p: Spot, face: [Spot; 3], other: bool) -> bool {
    let clear = |number: usize, both: bool| -> bool
        ensures { specs.Clear number both result }
    {
        let axis = |q: Spot| -> Real { match number { 0 => q.x, 1 => q.y, _ => q.z, } };
        let (q, ends) = (axis(p), face.map(axis));
        ends.iter().all(|&e| e < q) || (both && ends.iter().all(|&e| e > q))
    };
    clear(0, true) || clear(1, false) || clear(2, other)
}
#[total]
fn few<T>(n: usize) -> bool { n < 9 }
#[total]
pub fn room(n: usize) -> bool { n.checked_mul(3).is_some_and(|k: usize| few::<Real>(k)) }
#[total]
fn size(x: &Real) -> Real { x.abs() }
#[total]
pub fn longest(x: Real, y: Real, z: Real) -> Option<Real> {
    let parts = [x * y, y - z, z];
    let larger = |a: Real, b: Real|
        ensures { specs.IsLarger a b result }
    { if b - a > 0.0 { b } else { a } };
    let [first, second, third] = parts.each_ref().map(size);
    let most = larger(larger(first, second), third);
    (most > 0.0).then_some(most)
}
pub struct Row { points: Vec<Real>, more: Vec<Real>, most: Real }
impl Row {
    #[total]
    pub fn made(x: Real) -> Self { Self { points: vec![x], more: vec![x, x], most: x } }
    #[total]
    pub fn whole(&self) -> Real {
        let points = self.points.iter().map(|&x| x + 1.0);
        let more = self.more.iter().flat_map(|&x| [x, x + 2.0]);
        let mut s = 0.0;
        for x in points {
            if x > 9.0 { continue; }
            s = s + x;
        }
        for x in more {
            if x > 9.0 { continue; }
            s = s + x;
        }
        s
    }
    #[total]
    pub fn sum(&self) -> Real { self.most + 1.0 }
    #[total]
    fn sum_any(&self) -> Real ensures { specs.Any result } { self.most + 1.0 }
    #[total]
    pub fn half(&self) -> Real { self.sum() * 0.5 }
    #[total]
    fn half_any(&self) -> Real { self.sum_any() * 0.5 }
    #[total]
    pub fn both(&self) -> Real { self.half_any() + Self::made(3.0).sum_any() }
}
"""
JOINED = Unit(
    name="joined",
    generic=True,
    rust={"joined": "crates/scx-num/src/joined.rs", "limits": "crates/scx-num/src/limits.rs", **{f"extent{n}d": f"crates/scx-num/src/extent{n}d.rs" for n in (1, 2)}},
    rattle={"lib": "proofs/joined/src/lib.rt"},
    others={"rt_hulls": "proofs/extents/src/lib.rt"},
    functions={("lib", n): "joined" for n in ("Spot::new", "Spot::turned", "within", "wide", "hull", "flat", "largest", "turned", "spans", "beside", "few", "room", "size", "longest", "Row::made", "Row::whole", "Row::sum", "Row::half", "Row::both")},
    twins={("lib", "Row::sum_any"): "Row::sum", ("lib", "Row::half_any"): "Row::half"},
    structs={("lib", n): "joined" for n in ("Spot", "Width", "Zone", "Row")},
    consts={("lib", "Zone::WIDE"): "joined", ("lib", "FAR"): "limits"},
    imports={"joined": {"Hull2d": "crate::extent2d"}},
    fixed={("lib", "joined"): FLATTENED.replace("_1", "joined")},
    heads={"lib": "use core::num::MaybeNan; use extents::Hull2d; type Real = MaybeNan<f64>; impl Spot {} impl Zone {} impl Row {}"},
    closures={
        ("lib", "turned"): ("view = |q: Spot| -> Spot",),
        ("lib", "beside"): ("clear = |number: usize, both: bool| -> bool", "axis = |q: Spot| -> Real"),
        ("lib", "spans"): ("of = |v: &Spot| -> Real", "of = |s: Spot| -> Real"),
    },
    text={"joined": JOINED_RUST, "limits": JOINED_LIMITS, "extent1d": JOINED_LINE, "extent2d": JOINED_PLANE, "lib": JOINED_RATTLE, "rt_hulls": JOINED_HULLS},
)
JOINED_FINE = (
    (169, "joined", ("Self(Width(crate::limits::FAR))", "Self(Width(1.0e5))")),
    (193, "joined", ("|m: f64, d| m.max(d.abs())", "|most: f64, d| most.max(d.abs())")),
    (193, "*", ("(d.abs())", "(d.abs() * least)")),
    (194, "*", (".flat_map(|&x| [x, x + 2.0])", ".map(|&x| x + 2.0)")),
    (194, "**", ("if x > 9.0 { continue; }", "if x > 9.0 { return s; }")),
    (195, "extent2d", ("PartialEq, Default)]", "Default, PartialEq)]")),
    (196, "lib", ("self.sum_any() * 0.5", "self.sum() * 0.5")),
    (196, "lib", ("self.half_any() + Self::made(3.0).sum_any()", "self.half() + Self::made(3.0).sum()")),
    (197, "joined", ("|q| q.turned()];", "|q| q.turned(),];")),
    (197, "lib", ("for step in 0..3usize", "for number in 0..3usize"), ("match step {", "match number {")),
    (198, "*", ("ends.iter().all(|&e| e < q)", "axis(p) > 1.0")),
    (198, "*", ("let far = {", "let far = 2.0 * {")),
    (198, "*", ("far + size(", "let far = far * 2.0; far + size(")),
    (198, "*", ("a - of(face[1])", "a - face.map(of)[1]")),
    (207, "joined", ("1.0 / (1u64 << 20) as f64", "(1_u64 << 0) as f64 / (1u64 << 20) as f64")),
    (207, "joined", ("1.0 / (1u64 << 20) as f64", "(1u64 << 43) as f64 / (1u64 << 63) as f64")),
    (207, "lib", ("x < 1125899906842624.0", "x < Real::new((1u64 << 50) as f64)")),
    (209, "lib", ("|k: usize| few::<Real>(k)", "|k: usize| { few::<Real>(k) }")),
    (209, "lib", ("|k: usize| few::<Real>(k)", "few::<Real>")),
    (208, "*", ("[x * y, y - z, z];", "[x * y, y - z, z,];")),
    (208, "*", ("if b - a > 0.0 { b } else { a }", "a.max(b)")),
    (208, "*", ("if b - a > 0.0 { b } else { a }", "if b - a > x { b } else { a }")),
)
JOINED_WRONG = (
    (169, "limits", "FAR: f64 = 1.0e5", "FAR: f64 = 1.0e6", "Zone::WIDE"),
    (169, "joined", "Self(Width(crate::limits::FAR))", "Self(Width(crate::limits::NEAR))", "Zone::WIDE"),
    (169, "joined", "Self(Width(crate::limits::FAR))", "Self(Width(crate::others::FAR))", "Zone::WIDE"),
    (169, "limits", "pub const FAR: f64 = 1.0e5;", "pub const FAR: f32 = 1.0e5;", ""),
    (192, "lib", "for [x] in rows { all.push(x); }", "for [x] in rows { all.push(x); all.push(x); }", "joined (lib)"),
    (192, "lib", "for [x] in rows { all.push(x); }", "for [x] in rows { all.insert(0, x); }", "joined (lib)"),
    (192, "joined", "rows.map(Vec::into_flattened)", "rows.map(Vec::into_boxed_slice)", "flat (joined)"),
    (192, "joined", "pub fn wide()", "pub fn chain() {} pub fn wide()", "flat (joined)"),
    (192, "joined", "pub struct Width(f64);", "pub struct Width(f64); pub struct Vec;", "flat (joined)"),
    (193, "joined", "(0..size)", "(1..size)", "largest (joined)"),
    (193, "joined", "(0..size)", "(0..=size)", "largest (joined)"),
    (193, "joined", "(0..size)", "(0..size).rev()", "largest (joined)"),
    (193, "joined", "rows.get(i * 2)", "rows.get(i)", "largest (joined)"),
    (193, "joined", ".fold(least,", ".fold(0.0,", "largest (joined)"),
    (193, "joined", "|m: f64, d| m.max(d.abs())", "|m: f32, d| m.max(d.abs())", "largest (joined)"),
    (193, "joined", "|m: f64, d| m.max(d.abs())", "|m: f64, d| m.max(d)", "largest (joined)"),
    (193, "joined", "|m: f64, d| m.max(d.abs())", "|d: f64, m| m.max(d.abs())", "largest (joined)"),
    (193, "joined", "|m: f64, d| m.max(d.abs())", "|m: f64, d| least.max(d.abs())", "largest (joined)"),
    (193, "joined", "|m: f64, d| m.max(d.abs())", "|m: f64, d| most.max(d.abs())", "largest (joined)"),
    (193, "*", "rows.get(i * 2)", "rows.get(i * 2)?", "largest (joined)"),
    (193, "*", "(d.abs())", "(d.abs() + i as f64)", "largest (joined)"),
    (193, "lib", "most = most.max(d.abs());", "most = most.max(d.abs()); break;", "largest (joined)"),
    (193, "lib", "rows.get(i * 2)", "rows.get(i * 2).filter(|_| most < 3.0)", "largest (joined)"),
    (193, "lib", "for i in 0..size {", "for size in 0..size {", "largest (joined)"),
    (193, "joined", "pub fn wide()", "pub fn filter_map() {} pub fn wide()", "largest (joined)"),
    (194, "joined", "points.chain(more)", "more.chain(points)", "Row::whole (joined)"),
    (194, "joined", "points.chain(more)", "points.zip(more)", "Row::whole (joined)"),
    (194, "joined", "points.chain(more)", "points", "Row::whole (joined)"),
    (194, "**", "if x > 9.0 { continue; }", "if x > 9.0 { break; }", "Row::whole (joined)"),
    (194, "**", "if x > 9.0 { continue; }", "'a: { break 'a; }", "Row::whole (joined)"),
    (194, "**", "if x > 9.0 { continue; }", "'a: { continue 'a; }", "Row::whole (joined)"),
    (194, "joined", "pub fn wide()", "pub struct Some(f64); pub fn wide()", "Row::whole (joined)"),
    (194, "lib", "for x in more {", "for x in points {", "Row::whole (joined)"),
    (194, "lib", "for x in more {\n            if x > 9.0 { continue; }", "for x in more {\n            if x > 8.0 { continue; }", "Row::whole (joined)"),
    (194, "lib", "for x in more {\n            if x > 9.0 { continue; }", "s = 0.0; for x in more {\n            if x > 9.0 { continue; }", "Row::whole (joined)"),
    (194, "*", "let more = self.more.iter().flat_map(|&x| [x, x + 2.0]);", "let more = made(&self.more);", "Row::whole (joined)"),
    (194, "*", "let points = self.points.iter().map(|&x| x + 1.0);", "let points = self.points.iter().map(|&x| x + 1.0).rev();", "Row::whole (joined)"),
    (194, "*", "let points = self.points.iter().map(|&x| x + 1.0);", "let points = self.points.iter().map(|&x| x + 1.0); let more = more(points);", "Row::whole (joined)"),
    (195, "extent2d", "PartialEq, Default)]", "PartialEq)]", "hull (joined)"),
    (195, "extent2d", "PartialEq, Default)]\npub struct Hull2d { x: Hull1d, y: Hull1d }", "PartialEq, Default)]\npub struct Hull2d { y: Hull1d, x: Hull1d }", "hull (joined)"),
    (195, "extent2d", "y: Hull1d::EMPTY }", "y: Hull1d::FULL }", "hull (joined)"),
    (195, "extent2d", "PartialEq, Default)]\npub struct Hull2d { x: Hull1d, y: Hull1d }", "PartialEq, Default)]\npub struct Hull2d { x: Hull1d, y: Other }", "hull (joined)"),
    (195, "extent1d", "Self::EMPTY", "Self::FULL", "hull (joined)"),
    (195, "extent1d", "fn default() -> Self { Self::EMPTY }", "fn default() -> Self { Self { min: 0.0, max: 0.0 } }", "hull (joined)"),
    (195, "rt_hulls", "fn default() -> Self { Self::EMPTY }", "fn default() -> Self { Self::FULL }", "hull (joined)"),
    (195, "rt_hulls", "fn default() -> Self { Self::EMPTY }", "fn default() -> Self { Self { x: Hull1d::EMPTY, y: Hull1d::EMPTY } }", "hull (joined)"),
    (195, "joined", "Hull2d::default()", "Hull2d::EMPTY", "hull (joined)"),
    (196, "lib", "{ specs.Any result } { self.most + 1.0 }", "{ specs.Any result } { self.most + 2.0 }", "`Row::sum_any` and `Row::sum` are not the same"),
    (196, "lib", "fn sum_any(&self)", "fn sum_any(self)", "`Row::sum_any` and `Row::sum` are not the same"),
    (196, "lib", "#[total]\n    fn sum_any(", "fn sum_any(", "it is not `#[total]`"),
    (196, "lib", "self.sum_any() * 0.5", "self.half_any() * 0.5", "and not for itself"),
    (196, "lib", "Self::made(3.0).sum_any()", "self.sum_any()", "Row::both (joined)"),
    (196, "lib", "Self::made(3.0).sum_any()", "other().sum_any()", "Row::both (joined)"),
    (196, "lib", "Self::made(3.0).sum_any()", "made(3.0).sum_any()", "Row::both (joined)"),
    (196, "*", "-> Self { Self { points: vec![x]", "-> Other { Self { points: vec![x]", "Row::both (joined)"),
    (196, "joined", "self.half() + Self::made(3.0).sum()", "self.sum() + Self::made(3.0).sum()", "Row::both (joined)"),
    (197, "joined", "|q| Spot::new(q.y, q.z, q.x), |q| Spot::new(q.z, q.x, q.y)", "|q| Spot::new(q.z, q.x, q.y), |q| Spot::new(q.y, q.z, q.x)", "turned (joined)"),
    (197, "joined", "|q| q.turned()];", "|q| q];", "turned (joined)"),
    (197, "joined", "for view in views {", "for view in views.into_iter().rev() {", "turned (joined)"),
    (197, "joined", "[fn(Spot) -> Spot; 3]", "[fn(Spot) -> Spot; 4]", "turned (joined)"),
    (197, "joined", "[fn(Spot) -> Spot; 3]", "[fn(Spot) -> Row; 3]", "turned (joined)"),
    (197, "joined", "|q| q.turned()];", "|q| p.turned()];", "turned (joined)"),
    (197, "joined", "|q| q.turned()];", "|q| { q.turned() }];", "turned (joined)"),
    (197, "joined", "s = s + view(p).x * c.x;", "s = s + view(p).x * c.x + views[0](p).x;", "turned (joined)"),
    (197, "lib", "for step in 0..3usize", "for step in 0..2usize", "turned (joined)"),
    (197, "lib", "for step in 0..3usize", "for step in 1..3usize", "turned (joined)"),
    (197, "lib", "1 => Spot::new(q.z, q.x, q.y)", "2 => Spot::new(q.z, q.x, q.y)", "turned (joined)"),
    (197, "lib", "s = s + view(p).x * c.x;", "s = s + view(p).x * c.x + step as Real;", "turned (joined)"),
    (197, "*", "turned(p: Spot, face: [Spot; 3], other:", "turned(p: Spot, face: [Spot; 3], step:", "turned (joined)"),
    (197, "*", "let [a, b, c] = face.map(view);", "let other = view; let [a, b, c] = face.map(other);", "turned (joined)"),
    (198, "joined", "clear(|q| q.x, true) || clear(|q| q.y, false)", "clear(|q| q.y, true) || clear(|q| q.x, false)", "beside (joined)"),
    (198, "joined", "clear(|q| q.z, other)", "clear(|q| q.z, true)", "beside (joined)"),
    (198, "joined", "clear(|q| q.z, other)", "clear(|q| p.z, other)", "beside (joined)"),
    (198, "joined", "clear(|q| q.z, other)", "clear(near, other)", "beside (joined)"),
    (198, "joined", "axis: fn(Spot) -> f64", "axis: fn(Spot) -> f32", "beside (joined)"),
    (198, "lib", "clear(1, false) || clear(2, other)", "clear(2, false) || clear(1, other)", "beside (joined)"),
    (198, "lib", "clear(0, true)", "clear(3, true)", "beside (joined)"),
    (198, "lib", "0 => q.x, 1 => q.y", "1 => q.x, 0 => q.y", "beside (joined)"),
    (198, "*", "let clear = |", "let clear = other; let clear = |", "beside (joined)"),
    (198, "*", "beside(p: Spot, face: [Spot; 3], other:", "beside(p: Spot, face: [Spot; 3], number:", "beside (joined)"),
    (198, "*", "face.map(axis));", "face.map(axis)); let near = axis;", "beside (joined)"),
    (198, "joined", "size = |of: fn(&Spot)", "size = |of: fn(&mut Spot)", "spans (joined)"),
    (198, "joined", "size = |of: fn(&Spot)", "size = |of: fn(&&Spot)", "spans (joined)"),
    (198, "joined", "size = |of: fn(&Spot)", "size = |of: fn(Vec<Spot>)", "spans (joined)"),
    (198, "joined", "size = |of: fn(&Spot)", "size = |of: fn(Spot)", "spans (joined)"),
    (198, "lib", "|v: &Spot|", "|v: Spot|", "spans (joined)"),
    (198, "lib", "|v: &Spot|", "|v: &mut Spot|", "spans (joined)"),
    (198, "lib", "|s: Spot|", "|s: &Spot|", "spans (joined)"),
    (198, "lib", "{ 0 => v.x, 1 => v.y,", "{ 0 => v.y, 1 => v.x,", "spans (joined)"),
    (198, "lib", "{ 0 => s.x, _ => s.y, }", "{ 0 => s.y, _ => s.x, }", "spans (joined)"),
    (198, "lib", "size(0) * size(1)", "size(1) * size(0)", "spans (joined)"),
    (198, "lib", "size(0) * size(1)", "far(0) * size(1)", "spans (joined)"),
    (198, "joined", "size(|v| v.x) * size(|v| v.y)", "far(|v| v.x) * size(|v| v.y)", "spans (joined)"),
    (198, "*", "let a = of(p);", "let a = of(p); let of = other;", "spans (joined)"),
    (198, "*", "let a = of(p);", "let of = of(p); let a = of;", "spans (joined)"),
    (198, "*", "let a = of(p);", "let a = of(p); let other = of;", "spans (joined)"),
    (198, "*", "let far = |", "let a = far; let far = |", "spans (joined)"),
    (198, "*", "let far = |", "let a = far(p); let far = |", "spans (joined)"),
    (198, "*", "let far = {", "let other = far; let far = {", "spans (joined)"),
    (198, "*", "let far = {", "let other = [p].map(far); let far = {", "spans (joined)"),
    (198, "*", "let far = {", "if p.x > 1.0 { let far = 2.0; } let far = {", "spans (joined)"),
    (198, "*", "let far = {", "{ let far = far; } let far = {", "spans (joined)"),
    (198, "*", "let far = {", "let a = |far: f64| far; let far = {", "spans (joined)"),
    (198, "*", "let far = {", "if let far = p { } let far = {", "spans (joined)"),
    (198, "*", "let far = {", "let far = far; let far = {", "spans (joined)"),
    (198, "joined", "far + size(|v| v.z)", "far + size(|v| v.z) + far(|s| s.x)", "spans (joined)"),
    (198, "lib", "far + size(2)", "far + size(3)", "spans (joined)"),
    (198, "*", "let far = {", "let far: f64 = {", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|v| near(v))", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|v| part)", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|v| v.z + part)", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|v| p.z)", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|v| face)", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|v| of(v))", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|v| size::near(v))", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|v| of::near(v))", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|v| a::near(v))", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|v| { v.z })", "spans (joined)"),
    (198, "joined", "size(|v| v.z)", "size(|a| a.z)", "spans (joined)"),
    (207, "joined", "(1u64 << 20)", "(1u64 << 21)", "within (joined)"),
    (207, "joined", "(1u64 << 20)", "(3u64 << 20)", "within (joined)"),
    (207, "joined", "(1u64 << 20)", "(1u32 << 20)", "within (joined)"),
    (207, "joined", "(1u64 << 20)", "(1u64 >> 20)", "within (joined)"),
    (207, "joined", "(1u64 << 20) as f64", "(1u64 << 64) as f64", "within (joined)"),
    (207, "joined", "(1u64 << 20) as f64", "(1u64 << 20) as f32", "within (joined)"),
    (207, "lib", "9.5367431640625e-7", "9.5367431640624e-7", "within (joined)"),
    (207, "lib", "x < 1125899906842624.0", "x < Real::new((1u64 << 49) as f64)", "within (joined)"),
    (207, "joined", "(1_u64 << 50) as f64", "(1_u64 << 51) as f64", "within (joined)"),
    (207, "joined", "(1_u64 << 50) as f64", "(1_u64 << 50) as f32", "within (joined)"),
    (207, "joined", "(1_u64 << 50) as f64", "(1_i64 << 50) as f64", "within (joined)"),
    (207, "joined", "(1_u64 << 50) as f64", "-(1_u64 << 50) as f64", "within (joined)"),
    (207, "joined", "(1_u64 << 50) as f64", "wide(1_u64 << 50) as f64", "within (joined)"),
    (35, "lib", "match number { 0 => q.x", "match number { 0 if 1.0 < 2.0 => q.x", "beside (joined)"),
    (35, "lib", "|number: usize, both: bool|", "|number: u64, both: bool|", "beside (joined)"),
    (208, "joined", "parts.iter().map(size)", "parts.iter().rev().map(size)", "longest (joined)"),
    (208, "joined", "parts.iter().map(size)", "parts.iter().skip(1).map(size)", "longest (joined)"),
    (208, "joined", "parts.iter().map(size)", "parts.iter().copied()", "longest (joined)"),
    (208, "joined", "reduce(|a, b|", "reduce(|b, a|", "longest (joined)"),
    (208, "joined", "if b - a > 0.0", "if b - a >= 0.0", "longest (joined)"),
    (208, "joined", "{ b } else { a })?;", "{ b } else { a }).unwrap_or(0.0);", "longest (joined)"),
    (208, "joined", "[x * y, y - z, z];", "[x * y, z, y - z];", "longest (joined)"),
    (208, "*", "[x * y, y - z, z];", "[x * y, y - z];", "longest (joined)"),
    (208, "*", "[x * y, y - z, z];", "[x * y, y - z, z, x];", "longest (joined)"),
    (208, "*", "[x * y, y - z, z];", "[x * y; 3];", "longest (joined)"),
    (208, "*", "if b - a > 0.0 { b } else { a }", "if b - a > 0.0 { return None; } else { a }", "longest (joined)"),
    (208, "*", "(most > 0.0)", "(most > first)", "longest (joined)"),
    (208, "lib", "let [first, second, third]", "let [second, first, third]", "longest (joined)"),
    (208, "lib", "let [first, second, third]", "let [first, first, third]", "longest (joined)"),
    (208, "lib", "larger(larger(first, second), third)", "larger(first, larger(second, third))", "longest (joined)"),
    (208, "lib", "larger(larger(first, second), third)", "larger(larger(first, second), first)", "longest (joined)"),
    (208, "lib", "larger(larger(first, second), third)", "larger(first, second)", "longest (joined)"),
    (208, "lib", "parts.each_ref().map(size)", "[z, z, z].each_ref().map(size)", "longest (joined)"),
    (208, "lib", "let larger =", "let parts = [z, z, z]; let larger =", "longest (joined)"),
    (208, "lib", "let larger =", "let size = |x: &Real| -> Real { *x }; let larger =", "longest (joined)"),
    (208, "lib", "#[total]\npub fn longest", "pub fn longest", "longest (joined)"),
    (208, "joined", "pub fn wide()", "pub fn reduce() {} pub fn wide()", "longest (joined)"),
    (208, "joined", "pub struct Width(f64);", "pub struct Width(f64); pub struct Some;", "longest (joined)"),
    (209, "lib", "few::<Real>(k)", "few::<Real>(k + 1)", "room (joined)"),
    (209, "lib", "few::<Real>(k)", "few::<Real>(n)", "room (joined)"),
    (209, "lib", "few::<Real>(k)", "!few::<Real>(k)", "room (joined)"),
    (209, "lib", "few::<Real>(k)", "few::<u64>(k)", "room (joined)"),
    (209, "lib", "few::<Real>(k)", "many::<Real>(k)", "room (joined)"),
    (209, "joined", "few::<f64>", "few::<u64>", "room (joined)"),
    (209, "joined", "few::<f64>", "many::<f64>", "room (joined)"),
    (209, "joined", ".is_some_and(few", ".is_none_or(few", "room (joined)"),
    (209, "joined", "few::<f64>", "|k| !few::<f64>(k)", "room (joined)"),
)
# The same for the rules 200 to 206. The Rattle text has two files: `Cells::new` is not in the file of `Cells`, and `mixed` not in the file of `turn`.
LIMITED_RUST = """
const NONE: u32 = u32::MAX;
const WIDE: u64 = 7;
fn turn(a: u32) -> u32 { a ^ 1 }
fn keys(p: &[f64]) -> Vec<u32> { let mut out = Vec::new(); for _ in p { out.push(3); } out }
fn far(p: &[f64]) -> Vec<f64> { p.to_vec() }
pub fn curved(x: f64) -> f64 { let sin = crate::fmath::sin(x); sin * 2.0 }
pub fn numbered(p: &[f64]) -> Vec<u64> { (0..p.len()).map(|_| 1).collect() }
pub fn order(p: &[f64]) -> Vec<u32> {
    let mut keyed: Vec<u64> = (0..).zip(keys(p)).map(|(i, k): (u64, u32)| u64::from(k) << 32 | i).collect();
    keyed.sort_unstable();
    keyed.into_iter().map(|v| v as u32).collect()
}
pub fn mixed(a: u32, p: &[f64]) -> Vec<u32> {
    let mut x: Vec<u32> = keys(p);
    let mut y = vec![0_u32; p.len()];
    for (x, y) in x.iter_mut().zip(&mut y) {
        let turn = if *x == 1 { a } else { 0 };
        *y = *x ^ turn;
    }
    y
}
pub fn both(a: u32) -> u32 { turn(a) }
pub struct Cells { size: usize }
impl Cells {
    pub fn new(size: usize) -> Self { Self { size } }
    fn marks(&self, most: usize) -> Result<Vec<bool>, usize> { if self.size > most { return Err(most); } Ok(vec![true; self.size]) }
}
pub fn cells(size: usize) -> Cells { Cells::new(size) }
pub struct Grid { cells: Cells }
impl Grid {
    pub fn marked(&self, most: usize) -> Result<Vec<u32>, usize> {
        let mut inner = self.cells.marks(most)?;
        let out: Vec<u32> = (0..).zip(&inner).filter_map(|(t, &i): (u32, &bool)| i.then_some(t)).collect();
        inner.clear();
        Ok(out)
    }
}
pub fn first(p: &[f64]) -> Option<u32> {
    if let Some(at) = (0..).zip(p).find_map(|(i, x): (u32, &f64)| (*x > 1.0).then_some(i)) { return Some(at); }
    None
}
pub fn ranks(p: &[f64]) -> Vec<u32> {
    let line = order(p);
    let mut rank = vec![0_u32; p.len()];
    for (r, &i) in (0..).zip(&line) {
        if let Some(slot) = rank.get_mut(i as usize) { *slot = r; }
    }
    rank
}
pub fn placed(n: u32, p: &[f64]) -> f64 {
    let mut s = 0.0;
    for (v, x) in (n..).zip(p) { if v > 4 { s = s + *x; } }
    s
}
pub struct Store { parts: Vec<f64>, count: usize }
pub fn moved(p: &[f64]) -> Option<usize> {
    let mut store = Store { parts: p.to_vec(), count: 0 };
    for x in p {
        let all = store.parts.drain(..).map(|y| (y > *x).then_some(y)).collect::<Option<Vec<_>>>()?;
        store.count += all.len();
    }
    Some(store.count)
}
pub struct Pair { marks: Vec<u32>, ends: Vec<u32>, sides: [u32; 2] }
impl Pair {
    pub fn swap(&mut self, other: &mut Self) {
        for (a, b) in self.marks.iter_mut().zip(&mut other.marks) { (*a, *b) = (*b, *a); }
        for (c, d) in self.ends.iter_mut().zip(other.ends.iter_mut()) { (*c, *d) = (*d, *c); }
    }
}
"""
LIMITED_RATTLE = """use core::num::MaybeNan;
mod start;
type Real = MaybeNan<f64>;
const NONE: u32 = u32::MAX;
const WIDE: u64 = 7;
#[total]
fn turn(a: u32) -> u32 { a ^ 1 }
#[total]
fn keys(p: &[Real]) -> Vec<u32> { let mut out = Vec::new(); for _ in p { out.push(3); } out }
#[total]
fn far(p: &[Real]) -> Vec<Real> { p.to_vec() }
#[total]
fn sin(x: Real) -> Real { MaybeNan::new(f64::from_bits(fmath_trig::sin(f64::from_bits(x.to_bits())).to_bits())) }
#[total]
pub fn curved(x: Real) -> Real { let sin = sin(x); sin * 2.0 }
#[total]
pub fn numbered(p: &[Real]) -> Vec<u64> { (0..p.len()).map(|_| 1).collect() }
#[total]
fn has_room(_first: u32, _count: usize, _most: u32) requires { _first + _count < _most } {}
#[total]
pub fn order(p: &[Real]) -> Vec<u32> {
    let mut keyed: Vec<u64> = (0..u64::MAX).zip(keys(p)).map(|(i, k): (u64, u32)| u64::from(k) << 32 | i).collect();
    keyed.sort_unstable();
    keyed.into_iter().map(|v| (v % (1 << 32)) as u32).collect()
}
#[total]
pub fn both(a: u32) -> u32 { turn(a) }
pub struct Cells { size: usize }
impl Cells {
    #[total]
    fn marks(&self, most: usize) -> Result<Vec<bool>, usize> { if self.size > most { return Err(most); } Ok(vec![true; self.size]) }
}
#[total]
pub fn cells(size: usize) -> Cells { Cells::new(size) }
pub struct Grid { cells: Cells }
impl Grid {
    #[total]
    pub fn marked(&self, most: usize) -> Result<Vec<u32>, usize>
        requires { most < 9 }
    {
        let mut inner = self.cells.marks(most)?;
        has_room(0, inner.len(), NONE);
        let out: Vec<u32> = (0..NONE).zip(&inner).filter_map(|(t, &i): (u32, &bool)| i.then_some(t)).collect();
        inner.clear();
        Ok(out)
    }
}
#[total]
pub fn first(p: &[Real]) -> Option<u32>
    requires { length p.now < 9 }
{
    has_room(0, p.len(), NONE);
    if let Some(at) = (0..NONE).zip(p).find_map(|(i, x): (u32, &Real)| (*x > 1.0).then_some(i)) { return Some(at); }
    None
}
#[total]
pub fn ranks(p: &[Real]) -> Vec<u32>
    requires { length p.now < 9 }
{
    let line = order(p);
    let mut rank = vec![0_u32; p.len()];
    has_room(0, line.len(), NONE);
    for (r, &i) in (0..NONE).zip(&line) {
        if let Some(slot) = rank.get_mut(i as usize) { *slot = r; }
    }
    rank
}
#[total]
pub fn placed(n: u32, p: &[Real]) -> Real
    requires { n + length p.now < 9 }
{
    let mut s = 0.0;
    has_room(n, p.len(), NONE);
    for (v, x) in (n..NONE).zip(p) { if v > 4 { s = s + *x; } }
    s
}
pub struct Store { parts: Vec<Real>, count: usize }
#[total]
pub fn moved(p: &[Real]) -> Option<usize> {
    let mut store = Store { parts: p.to_vec(), count: 0 };
    for x in p {
        let all = store.parts.drain(..).map(|y| (y > *x).then_some(y)).collect::<Option<Vec<_>>>()?;
        store.parts.clear();
        store.count += all.len();
    }
    Some(store.count)
}
pub struct Pair { marks: Vec<u32>, ends: Vec<u32>, sides: [u32; 2] }
impl Pair {
    #[total]
    pub fn swap(&mut self, other: &mut Self) {
        for (a, b) in self.marks.iter_mut().zip(other.marks.iter_mut()) { (*a, *b) = (*b, *a); }
        for (c, d) in self.ends.iter_mut().zip(other.ends.iter_mut()) { (*c, *d) = (*d, *c); }
    }
}
"""
LIMITED_START = """use core::num::MaybeNan;
use crate::{Cells, far, keys};
type Real = MaybeNan<f64>;
impl Cells {
    #[total]
    pub fn new(size: usize) -> Self { Self { size } }
}
#[total]
pub fn mixed(a: u32, p: &[Real]) -> Vec<u32> {
    let mut x: Vec<u32> = keys(p);
    let mut y = vec![0_u32; p.len()];
    for (x, y) in x.iter_mut().zip(y.iter_mut()) {
        let turn = if *x == 1 { a } else { 0 };
        *y = *x ^ turn;
    }
    y
}
"""
LIMITED = Unit(
    name="limited",
    generic=True,
    rust={"limited": "crates/scx-num/src/limited.rs"},
    rattle={"lib": "proofs/limited/src/lib.rt", "start": "proofs/limited/src/start.rt"},
    functions={
        **{("lib", n): "limited" for n in ("turn", "keys", "far", "curved", "numbered", "order", "both", "Cells::marks", "cells", "Grid::marked", "first", "ranks", "placed", "moved", "Pair::swap")},
        **{("start", n): "limited" for n in ("Cells::new", "mixed")},
    },
    structs={("lib", n): "limited" for n in ("Cells", "Grid", "Store", "Pair")},
    consts={("lib", n): "limited" for n in ("NONE", "WIDE")},
    helpers={("lib", "fn has_room"): "rule 204"},
    imports={"limited": {}},
    fixed={("lib", "sin"): "fn sin(x: Real) -> Real { MaybeNan::new(f64::from_bits(fmath_trig::sin(f64::from_bits(x.to_bits())).to_bits())) }"},
    heads={"lib": "use core::num::MaybeNan; mod start; type Real = MaybeNan<f64>; impl Cells {} impl Grid {} impl Pair {}", "start": "use core::num::MaybeNan; use crate::{Cells, far, keys}; type Real = MaybeNan<f64>; impl Cells {}"},
    text={"limited": LIMITED_RUST, "lib": LIMITED_RATTLE, "start": LIMITED_START},
)
LIMITED_FINE = (
    (86, "*", ("sin * 2.0", "sin * sin")),
    (200, "lib", ("(v % (1 << 32)) as u32", "v as u32")),
    (201, "*", ("u64::from(k) << 32 | i", "u64::from(k) << 31 | i")),
    (202, "start", (".zip(y.iter_mut())", ".zip(&mut y)")),
    (202, "*", ("let mut y = vec![0_u32; p.len()];", "let mut y: Vec<u32> = keys(p);")),
    (202, "lib", (".zip(other.marks.iter_mut())", ".zip(&mut other.marks)")),
    (202, "*", ("other: &mut Self", "other: &mut Pair")),
    (203, "*", ("let turn = if", "let turn: u32 = if")),
    (204, "*", ("let line = order(p);", "let mut line = order(p);")),
    (204, "lib", ("has_room(0, inner.len(), NONE);\n", ""), ("(0..NONE).zip(&inner)", "(0..).zip(&inner)")),
    (205, "*", ("{ Cells::new(size) }", "{ Cells::new(size + 1) }")),
    (206, "lib", ("store.parts.clear();\n", "")),
)
LIMITED_WRONG = (
    (86, "*", "sin * 2.0", "{ let sin = 1.0; sin * 2.0 }", "curved (limited)"),
    (86, "lib", "let sin = sin(x);", "let sin = sin(sin(x));", "curved (limited)"),
    (86, "lib", "let sin = sin(x);", "let sin = |x: Real| x; let sin = sin(x);", "curved (limited)"),
    (86, "limited", "crate::fmath::sin(x)", "crate::fmath::cos(x)", "curved (limited)"),
    (200, "lib", "(v % (1 << 32)) as u32", "(v % (1 << 31)) as u32", "order (limited)"),
    (200, "lib", "(v % (1 << 32)) as u32", "(v % (1 << 32)) as u16", "order (limited)"),
    (200, "lib", "(v % (1 << 32)) as u32", "(v / (1 << 32)) as u32", "order (limited)"),
    (200, "lib", "(v % (1 << 32)) as u32", "(v + 1 % (1 << 32)) as u32", "order (limited)"),
    (200, "limited", "v as u32", "(v >> 1) as u32", "order (limited)"),
    (201, "lib", "(0..u64::MAX)", "(1..u64::MAX)", "order (limited)"),
    (201, "lib", "(0..u64::MAX)", "(0..WIDE)", "order (limited)"),
    (201, "lib", "(0..u64::MAX)", "(0..u32::MAX)", "order (limited)"),
    (201, "limited", "(0..).zip(keys(p))", "(1..).zip(keys(p))", "order (limited)"),
    (201, "*", ".zip(keys(p))", ".zip(p)", "order (limited)"),
    (201, "*", ".zip(keys(p))", ".zip(keys(p).iter())", "order (limited)"),
    (201, "*", "|(i, k): (u64, u32)|", "|(i, k)|", "order (limited)"),
    (201, "*", "|(i, k): (u64, u32)|", "|(i, k): (u8, u32)|", "order (limited)"),
    (201, "*", "let mut keyed: Vec<u64>", "let keys = turn; let mut keyed: Vec<u64>", "order (limited)"),
    (202, "start", ".zip(y.iter_mut())", ".zip(y.iter())", "mixed (limited)"),
    (202, "start", ".zip(y.iter_mut())", ".zip(x.iter_mut())", "mixed (limited)"),
    (202, "limited", ".zip(&mut y)", ".zip(&y)", "mixed (limited)"),
    (202, "*", "let mut y = vec![0_u32; p.len()];", "let mut y = far(p);", "mixed (limited)"),
    (202, "*", "let mut y = vec![0_u32; p.len()];", "let mut y = vec![0_u32; p.len()]; let mut y = far(p);", "mixed (limited)"),
    (202, "*", "let mut y = vec![0_u32; p.len()];", "{ let mut y = vec![0_u32; p.len()]; }", "mixed (limited)"),
    (202, "limited", "const WIDE: u64 = 7;", "const WIDE: u64 = 7; struct Vec;", "mixed (limited)"),
    (202, "lib", ".zip(other.marks.iter_mut())", ".zip(other.marks.iter())", "Pair::swap (limited)"),
    (202, "lib", ".zip(other.marks.iter_mut())", ".zip(&other.marks)", "Pair::swap (limited)"),
    (202, "lib", ".zip(other.marks.iter_mut())", ".zip(other.ends.iter_mut())", "Pair::swap (limited)"),
    (202, "lib", ".zip(other.marks.iter_mut())", ".zip(self.marks.iter_mut())", "Pair::swap (limited)"),
    (202, "lib", ".zip(other.marks.iter_mut())", ".zip(other.marks.iter_mut().rev())", "Pair::swap (limited)"),
    (202, "lib", "self.marks.iter_mut().zip(other.marks.iter_mut())", "other.marks.iter_mut().zip(self.marks.iter_mut())", "Pair::swap (limited)"),
    (202, "limited", ".zip(&mut other.marks)", ".zip(&other.marks)", "Pair::swap (limited)"),
    (202, "limited", ".zip(&mut other.marks)", ".zip(&mut other.ends)", "Pair::swap (limited)"),
    (202, "lib", ".zip(other.ends.iter_mut())", ".zip(&mut other.ends)", "Pair::swap (limited)"),
    (202, "*", "marks: Vec<u32>", "marks: [u32; 2]", "Pair::swap (limited)"),
    (202, "*", "marks: Vec<u32>", "marks: &'static mut [u32]", "Pair::swap (limited)"),
    (202, "*", "marks: Vec<u32>", "marks: Option<Vec<u32>>", "Pair::swap (limited)"),
    (202, "*", "marks: Vec<u32>", "marks: Row", "Pair::swap (limited)"),
    (202, "*", "other: &mut Self", "other: &mut Store", "Pair::swap (limited)"),
    (202, "*", "other: &mut Self", "other: Self", "Pair::swap (limited)"),
    (202, "*", "other: &mut Self", "other: &mut Option<Self>", "Pair::swap (limited)"),
    (202, "*", "for (a, b) in self.marks", "let other = far(&[]); for (a, b) in self.marks", "Pair::swap (limited)"),
    (202, "*", "for (a, b) in self.marks", "for other in 0..2 {} for (a, b) in self.marks", "Pair::swap (limited)"),
    (202, "*", "for (a, b) in self.marks", "let _ = |other: u32| other; for (a, b) in self.marks", "Pair::swap (limited)"),
    (202, "*", "for (a, b) in self.marks", "if let Some(other) = first(&[]) {} for (a, b) in self.marks", "Pair::swap (limited)"),
    (202, "*", "other.marks", "other.marks.inner", "Pair::swap (limited)"),
    (202, "*", "other.marks", "other.marks[0]", "Pair::swap (limited)"),
    (202, "*", "other.marks", "other.marks()", "Pair::swap (limited)"),
    (202, "*", "other.marks", "(*other).marks", "Pair::swap (limited)"),
    (202, "limited", "const WIDE: u64 = 7;", "const WIDE: u64 = 7; struct Vec;", "Pair::swap (limited)"),
    (202, "limited", "const WIDE: u64 = 7;", "const WIDE: u64 = 7; trait Own { fn iter_mut(&mut self) -> u32; }", "Pair::swap (limited)"),
    (202, "limited", "const WIDE: u64 = 7;", "const WIDE: u64 = 7; trait Own { fn into_iter(self) -> u32; }", "Pair::swap (limited)"),
    (203, "*", "*y = *x ^ turn;", "*y = *x ^ turn(a);", "mixed (limited)"),
    (203, "*", "let turn = if *x == 1 { a } else { 0 };", "{ let turn = if *x == 1 { a } else { 0 }; }", "mixed (limited)"),
    (203, "*", "let turn = if *x == 1 { a } else { 0 };", "let turn = if *x == 1 { a } else { turn };", "mixed (limited)"),
    (203, "*", "let turn = if *x == 1 { a } else { 0 };", "let turn = if *x == 1 { a } else { 0 }; let turn = 3;", "mixed (limited)"),
    (204, "lib", "    has_room(0, line.len(), NONE);\n", "", "ranks (limited)"),
    (204, "lib", "has_room(0, line.len(), NONE);", "has_room(0, rank.len(), NONE);", "ranks (limited)"),
    (204, "lib", "has_room(0, line.len(), NONE);", "has_room(1, line.len(), NONE);", "ranks (limited)"),
    (204, "lib", "has_room(0, line.len(), NONE);", "has_room(0, line.len(), WIDE);", "ranks (limited)"),
    (204, "lib", "has_room(0, line.len(), NONE);", "debug_assert!(line.len() < NONE as usize);", "ranks (limited)"),
    (204, "lib", "has_room(0, line.len(), NONE);", "has_room(0, line.len(), NONE); rank.clear();", "ranks (limited)"),
    (204, "lib", "(0..NONE).zip(&line)", "(1..NONE).zip(&line)", "ranks (limited)"),
    (204, "lib", "(0..NONE).zip(&line)", "(0..=NONE).zip(&line)", "ranks (limited)"),
    (204, "lib", "(0..NONE).zip(&line)", "(0..7).zip(&line)", "ranks (limited)"),
    (204, "lib", "(0..NONE).zip(&line)", "(0..NONE).zip(&rank)", "ranks (limited)"),
    (204, "limited", "(0..).zip(&line)", "(1..).zip(&line)", "ranks (limited)"),
    (204, "limited", "(0..).zip(&line)", "(0..9).zip(&line)", "ranks (limited)"),
    (204, "lib", "{ _first + _count < _most }", "{ _first + _count ≤ _most }", "ranks (limited)"),
    (204, "lib", "{ _first + _count < _most }", "{ _count < _most }", "placed (limited)"),
    (204, "lib", "requires { _first + _count < _most }", "ensures { _first + _count < _most }", "ranks (limited)"),
    (204, "lib", "#[total]\nfn has_room(", "fn has_room(", "ranks (limited)"),
    (204, "lib", "_first: u32, _count: usize, _most: u32", "_first: u32, _most: usize, _count: u32", "ranks (limited)"),
    (204, "lib", "const NONE: u32 = u32::MAX;", "const NONE: u32 = 7;", "NONE"),
    (204, "*", "const NONE: u32 = u32::MAX;", "const NONE: u16 = u16::MAX;", "ranks (limited)"),
    (204, "*", "*slot = r;", "*slot = i;", "ranks (limited)"),
    (204, "*", "let mut rank = vec![0_u32; p.len()];", "let mut rank = vec![0; p.len()];", "ranks (limited)"),
    (204, "*", "let line = order(p);", "let line = Some(order(p));", "ranks (limited)"),
    (204, "*", "let line = order(p);", "let line = order(p).iter();", "ranks (limited)"),
    (204, "*", "let line = order(p);", "let line = order(p); let line = turn;", "ranks (limited)"),
    (204, "*", "|(t, &i): (u32, &bool)|", "|(t, &i)|", "Grid::marked (limited)"),
    (204, "*", "|(t, &i): (u32, &bool)|", "|(t, &i): (u8, &bool)|", "Grid::marked (limited)"),
    (204, "*", "self.cells.marks(most)?", "self.cells.marks(most).unwrap()", "Grid::marked (limited)"),
    (204, "*", "-> Result<Vec<bool>, usize>", "-> Result<Cells, usize>", "Grid::marked (limited)"),
    (204, "*", "pub struct Grid { cells: Cells }", "pub struct Grid { cells: Store }", "Grid::marked (limited)"),
    (204, "lib", "has_room(n, p.len(), NONE);", "has_room(0, p.len(), NONE);", "placed (limited)"),
    (204, "lib", "(n..NONE)", "(0..NONE)", "placed (limited)"),
    (204, "limited", "(n..)", "(0..)", "placed (limited)"),
    (204, "*", "placed(n: u32,", "placed(n: impl Step,", "placed (limited)"),
    (204, "*", "let mut s = 0.0;", "let mut s = 0.0; let NONE = 7;", "placed (limited)"),
    (205, "start", "Self { size }", "Self { size: 1 }", "Cells::new (limited)"),
    (205, "limited", "{ Cells::new(size) }", "{ Grid::new(size) }", "cells (limited)"),
    (205, "start", "{Cells, far, keys}", "{Grid as Cells, far, keys}", "cells (limited): `Cells::new` is"),
    (205, "start", "use crate::{Cells, far, keys};", "use crate::{far, keys}; pub struct Cells { size: usize }", "start"),
    (206, "lib", "store.parts.clear();", "store.count = 0;", "moved (limited)"),
    (206, "lib", "store.parts.clear();", "store.parts.clear(); store.parts.clear();", "moved (limited)"),
    (206, "lib", "store.parts.clear();\n        store.count += all.len();", "store.count += all.len(); store.parts.clear();", "moved (limited)"),
    (206, "lib", "store.parts.clear();", "all.clear();", "moved (limited)"),
    (206, "*", "store.parts.drain(..)", "store.parts.drain(1..)", "moved (limited)"),
    (206, "*", "store.parts.drain(..)", "store.parts.iter()", "moved (limited)"),
    (206, "*", "pub struct Store { parts: Vec<", "pub struct Store { parts: List<", "moved (limited)"),
    (206, "*", "let mut store = Store {", "let store = &mut Store {", "moved (limited)"),
)
# The same for the rules 156 to 162, and for `use super::m;` of rule 55.
TAKING_PAIRS = """
pub(super) fn either(x: f64, k: u64, last: impl FnOnce() -> f64) -> f64 { if k > 4 { x } else { last() } }
pub(super) fn first(x: f64, of: impl Fn(f64, bool) -> f64) -> f64 { of(x, true) }
pub(super) fn part(x: f64, k: u64) -> f64 { if k == 0 { x } else { x + x } }
pub(super) fn asks(k: u64, up: bool) -> bool { up && k > 2 }
"""
TAKING_NEAR = """
pub(super) fn least(x: f64, k: u64) -> f64 { if k > 1 { x } else { f64::from_bits(k) } }
pub(super) fn count(x: f64, k: u64) -> u64 { x.to_bits() ^ k }
"""
TAKING_RUST = """
use super::near;
use super::pairs;
pub fn over(x: f64, k: u64) -> f64 { pairs::either(x, k, || near::least(x, k)) }
pub fn both(x: f64, k: u64) -> f64 {
    pairs::first(x, |r, up| {
        let s = pairs::part(r, k);
        if up { s } else { r }
    })
}
pub fn some(k: u64) -> bool { [true, false].into_iter().any(|up| pairs::asks(k, up)) }
pub fn kept_one(x: f64, k: u64) -> f64 { let y = near::least(x, k); if y > LEAN { y } else { x } }
pub const LEAN: f64 = 16.0 * f64::EPSILON;
pub struct Cells { at: Vec<f64> }
impl Cells {
    fn made(n: usize, mut f: impl FnMut(usize) -> f64) -> Cells {
        let mut r = Cells { at: vec![0.0; n] };
        for (i, x) in r.at.iter_mut().enumerate().take(n + 1) { *x = f(i); }
        r
    }
    pub fn doubled(&self, n: usize) -> Cells { Self::made(n, |i| { let y = self.at[i]; y + y }) }
    pub fn add(&mut self, b: &Cells, n: usize) {
        for (i, (x, &y)) in self.at.iter_mut().zip(&b.at).enumerate().take(n) { if i > 2 { *x = *x + y; } }
    }
}
pub struct Rod { pub ends: [u64; 2], pub length: f64 }
pub fn nearest(ends: &[u64], past: &[u64], k: u64) -> Option<u64> {
    let apart = |a: u64, b: u64| a.abs_diff(b);
    let (a, b) = ends.iter().flat_map(|&a| past.iter().map(move |&b| (a, b))).min_by(|x, y| apart(x.0, x.1).cmp(&apart(y.0, y.1)))?;
    if a > k { Some(b) } else { None }
}
pub fn beside(a: u64, b: u64) -> bool { a.abs_diff(b) < 3 }
pub fn crowd(rods: &[Rod], e: u64) -> usize {
    let long = |p: &&Rod| p.length > 2.0;
    let there = |e: u64| {
        let ends = rods.iter().filter(long).flat_map(|p| p.ends);
        ends.filter(|&q| beside(e, q)).count()
    };
    there(e)
}
"""
TAKING_RATTLE = """use core::num::MaybeNan;
use core::cmp::Ordering;
type Real = MaybeNan<f64>;
mod near;
mod kept;
use kept::{kept, zipped};
#[total]
fn either<F: FnOnce() -> Real + Drop>(x: Real, k: u64, last: F) -> Real requires { F-FnOnce.pre last tt } { if k > 4 { x } else { last() } }
#[total]
fn first<F: Fn(Real, bool) -> Real + Drop>(x: Real, of: F) -> Real { of(x, true) }
#[total]
fn part(x: Real, k: u64) -> Real { if k == 0 { x } else { x + x } }
#[total]
fn asks(k: u64, up: bool) -> bool { up && k > 2 }
#[total]
pub fn over(x: Real, k: u64) -> Real {
    either(x, k, || -> Real
        requires { specs.Small 4 k.now }
        ensures { specs.Least x.now k.now result }
    {
        Real::new(near::least(f64::from_bits(x.to_bits()), k))
    })
}
#[total]
pub fn both(x: Real, k: u64) -> Real {
    first(x, |r: Real, up: bool| -> Real
        ensures { specs.Part r k.now up result }
    {
        let s = part(r, k);
        if up { s } else { r }
    })
}
#[total]
pub fn some(k: u64) -> bool { [true, false].into_iter().any(|up: bool| -> bool ensures { specs.Asks k.now up result } { asks(k, up) }) }
#[total]
pub fn kept_one(x: Real, k: u64) -> Real { let y = Real::new(near::least(f64::from_bits(x.to_bits()), k)); if y > LEAN { y } else { x } }
pub const LEAN: Real = MaybeNan::new(16.0 * f64::EPSILON);
pub struct Cells { at: Vec<Real> }
impl Cells {
    #[total]
    fn made<F: FnMut(usize) -> Real + Drop>(n: usize, mut f: F) -> Cells {
        let mut r = Cells { at: vec![0.0; n] };
        for (i, x) in kept(r.at.iter_mut(), n + 1) { *x = f(i); }
        r
    }
    #[total]
    pub fn doubled(&self, n: usize) -> Cells {
        Self::made(n, |i: usize| -> Real requires { i < 9 } ensures { specs.Double i result } { let y = self.at[i]; y + y })
    }
    #[total]
    pub fn add(&mut self, b: &Cells, n: usize) {
        for (i, (x, &y)) in kept(zipped(self.at.iter_mut(), &b.at), n) { if i > 2 { *x = *x + y; } }
    }
}
pub struct Rod { pub ends: [u64; 2], pub length: Real }
#[total]
pub fn nearest(ends: &[u64], past: &[u64], k: u64) -> Option<u64> {
    let apart = |a: u64, b: u64| a.abs_diff(b);
    let mut least: Option<(u64, u64)> = None;
    for &a in ends {
        for &b in past {
            let y = (a, b);
            least = match least { Some(x) if apart(x.0, x.1).cmp(&apart(y.0, y.1)) != Ordering::Greater => Some(x), _ => Some(y), };
        }
    }
    let (a, b) = least?;
    if a > k { Some(b) } else { None }
}
#[total]
pub fn beside(a: u64, b: u64) -> bool { a.abs_diff(b) < 3 }
#[total]
pub fn crowd(rods: &[Rod], e: u64) -> usize {
    let long = |p: &&Rod| p.length > 2.0;
    let there = |e: u64| {
        let mut count: usize = 0;
        for p in rods.iter().filter(long) { for q in p.ends { if beside(e, q) { count = count.saturating_add(1); } } }
        count
    };
    there(e)
}
"""
TAKING_KEPT = "\n".join(f"pub {x}" if x.startswith("struct") else f"#[total] pub {x}" if x.startswith("fn") else x.replace(" fn next", " #[total] fn next") for x in KEPT.values())
TAKING = Unit(
    name="taking",
    generic=True,
    rust={n: f"{FMATH}/{n}.rs" for n in ("taking", "pairs", "near")},
    rattle={"lib": "proofs/taking/src/lib.rt", **{f"rt_{n}": f"proofs/taking/src/{n}.rt" for n in ("near", "kept")}},
    functions={
        **{("lib", n): "taking" for n in ("over", "both", "some", "kept_one", "Cells::made", "Cells::doubled", "Cells::add", "nearest", "beside", "crowd")},
        **{("lib", n): "pairs" for n in ("either", "first", "part", "asks")},
        **{("rt_near", n): "near" for n in ("least", "count")},
    },
    imports={"taking": {"near": "super", "pairs": "super"}},
    structs={("lib", "Cells"): "taking", ("lib", "Rod"): "taking"},
    consts={("lib", "LEAN"): "taking"},
    fixed={("rt_kept", n): KEPT[n] for n in ("kept", "zipped")},
    rattle_only={("rt_kept", n): x for n, x in KEPT.items() if n not in ("kept", "zipped")},
    heads={"lib": "use core::num::MaybeNan; use core::cmp::Ordering; type Real = MaybeNan<f64>; mod near; mod kept; use kept::{kept, zipped}; impl Cells {}", "rt_near": "", "rt_kept": ""},
    closures={
        ("lib", "over"): ("either(|| -> Real",),
        ("lib", "both"): ("first(|r: Real, up: bool| -> Real",),
        ("lib", "some"): ("any(|up: bool| -> bool",),
        ("lib", "Cells::doubled"): ("made(|i: usize| -> Real",),
    },
    text={"taking": TAKING_RUST, "pairs": TAKING_PAIRS, "near": TAKING_NEAR, "lib": TAKING_RATTLE, "rt_kept": TAKING_KEPT, "rt_near": TAKING_NEAR.replace("pub(super)", "#[total] pub(super)")},
)
TAKING_FINE = (
    (55, "taking", ("use super::pairs;", "use super::pairs; fn part(x: f64, k: u64) -> f64 { x }")),
    (156, "taking", ("|| near::least(x, k))", "|| { near::least(x, k) })")),
    (156, "lib", ("requires { specs.Small 4 k.now }", "")),
    (156, "pairs", ("last: impl FnOnce() -> f64) -> f64 { if", "last: impl FnOnce() -> f64,) -> f64 { if")),
    (157, "*", ("[true, false]", "[false, true, true]")),
    (159, "*", ("16.0 * f64::EPSILON", "3.0 * f64::EPSILON")),
    (160, "*", ("n + 1)", "n)")),
    (161, "*", ("apart(x.0, x.1).cmp(&apart(y.0, y.1))", "apart(y.0, x.1).cmp(&apart(x.0, y.1))")),
    (162, "*", ("[u64; 2]", "[u64; 8]")),
)
TAKING_WRONG = (
    (55, "taking", "use super::pairs;", "use crate::pairs;", "`imports`"),
    (55, "taking", "pub fn both(x: f64, k: u64) -> f64 {\n    pairs::first(x, |r, up| {\n        let s = pairs::", "fn part(x: f64, k: u64) -> f64 { x }\npub fn both(x: f64, k: u64) -> f64 {\n    pairs::first(x, |r, up| {\n        let s = ", "`part` is"),
    (55, "taking", "pairs::part(r, k)", "near::part(r, k)", "the bodies"),
    (55, "taking", "pairs::part(r, k)", "other::part(r, k)", "the bodies"),
    (55, "taking", "|| near::least(x, k))", "|| near::pairs::least(x, k))", "the bodies"),
    (55, "taking", "|r, up| {", "|part, up| {", "the body binds"),
    (55, "lib", "mod near;", "mod near; mod pairs;", "the bodies"),
    (156, "lib", "|| -> Real\n        requires", "|| -> f64\n        requires", "`closures`"),
    (156, "lib", "|r: Real, up: bool|", "|up: Real, r: bool|", "`closures`"),
    (156, "lib", "|r: Real, up: bool|", "|r: f64, up: bool|", "`closures`"),
    (156, "lib", "if up { s } else { r }", "if up { r } else { s }", "the bodies"),
    (156, "lib", "if up { s } else { r }\n    })", "if up { s } else { r }\n    }, 1)", "is not understood"),
    (156, "taking", "|r, up| {", "|up, r| {", "the bodies"),
    (156, "taking", "|r, up| {", "|&r, up| {", "the bodies"),
    (156, "taking", "|r, up| {", "|r: f32, up| {", "the bodies"),
    (156, "taking", "|r, up| {", "move |r, up| {", "the bodies"),
    (156, "lib", "FnOnce() -> Real + Drop", "FnOnce() -> f64 + Drop", "does not give these types"),
    (156, "lib", "Fn(Real, bool) -> Real + Drop", "Fn(bool, Real) -> Real + Drop", "does not give these types"),
    (156, "lib", "first<F: Fn(Real, bool) -> Real + Drop>(x: Real, of: F)", "first<F: Fn(Real, bool) -> Real + Drop>(of: F, x: Real)", "does not give these types"),
    (156, "lib", "    first(x, |r", "    let first = x; first(x, |r", "no unit compares `first`"),
    (156, "lib", "    first(x, |r", "    second(x, |r", "`closures`"),
    (156, "lib", "Self::made(n, |i: usize|", "Cells::made(n, |i: usize|", "`closures`"),
    (156, "lib", "Self::made(n, |i: usize|", "Self::add(n, |i: usize|", "`closures`"),
    (156, "lib", "|i: usize| -> Real", "|i: u64| -> Real", "`closures`"),
    (156, "lib", "FnMut(usize) -> Real + Drop", "FnMut(u64) -> Real + Drop", "does not give these types"),
    (156, "taking", "Self::made(n, |i| {", "Self::made(n + 1, |i| {", "the bodies"),
    (156, "taking", "Self::made(n, |i| {", "Self::made(n, |&i| {", "the bodies"),
    (157, "*", "[true, false]", "[true, k > 9]", "no type in"),
    (157, "*", "[true, false]", "v[true, false]", "no type in"),
    (157, "*", "[true, false].into_iter()", "[true, false].into_iter().rev()", "no type in"),
    (157, "lib", "|up: bool| -> bool", "|up: u64| -> bool", "no type in"),
    (157, "lib", "|up: bool| -> bool", "|up: bool| -> u64", "must give `bool`"),
    (157, "taking", "[true, false]", "[false, true]", "the bodies"),
    (158, "lib", "let y = Real::new(near::least(f64::from_bits(x.to_bits()), k));", "let y = Real::new(-near::least(f64::from_bits(x.to_bits()), k));", "the bodies"),
    (158, "lib", "let y = Real::new(near::least(f64::from_bits(x.to_bits()), k));", "let y = Real::new(near::least(f64::from_bits(x.to_bits()), k) + 1.0);", "the bodies"),
    (158, "lib", "let y = Real::new(near::least(f64::from_bits(x.to_bits()), k));", "let y = Real::from(near::least(f64::from_bits(x.to_bits()), k));", "the bodies"),
    (158, "lib", "let y = Real::new(near::least(f64::from_bits(x.to_bits()), k));", "let y = Real::new(near::count(f64::from_bits(x.to_bits()), k));", "the bodies"),
    (158, "taking", "let y = near::least(x, k);", "let y = near::least(x, k).abs();", "the bodies"),
    (158, "lib", "type Real = MaybeNan<f64>;", "type Real = MaybeNan<f32>;", "the bodies"),
    (159, "taking", "16.0 * f64::EPSILON", "8.0 * f64::EPSILON", "the constants"),
    (159, "taking", "16.0 * f64::EPSILON", "16.0 + f64::EPSILON", "the constants"),
    (159, "*", "16.0 * f64::EPSILON", "f64::NAN * f64::EPSILON", "the constants"),
    (159, "*", "16.0 * f64::EPSILON", "16.0 * f64::MAX", "the constants"),
    (159, "*", "16.0 * f64::EPSILON", "-16.0 * f64::EPSILON", "the constants"),
    (160, "lib", "in kept(r.at", "in keep(r.at", "the bodies"),
    (160, "lib", "in kept(r.at.iter_mut(), n + 1)", "in kept(r.at.iter_mut(), n + 1).rev()", "the bodies"),
    (160, "lib", "in kept(r.at.iter_mut(), n + 1)", "in other::kept(r.at.iter_mut(), n + 1)", "the bodies"),
    (160, "lib", "in kept(r.at.iter_mut(), n + 1)", "in kept(r.at.iter_mut(), n)", "the bodies"),
    (160, "lib", "in kept(r.at.iter_mut(), n + 1)", "in kept(kept(r.at.iter_mut(), n + 1), n + 1)", "the bodies"),
    (160, "lib", "in kept(r.at.iter_mut(), n + 1)", "in kept(&r.at.iter_mut(), n + 1)", "the bodies"),
    (160, "lib", "in kept(r.at.iter_mut(), n + 1)", "in zipped(r.at.iter_mut(), n + 1)", "the bodies"),
    (160, "lib", "zipped(self.at.iter_mut(), &b.at)", "zipped(&b.at, self.at.iter_mut())", "the bodies"),
    (160, "lib", "let mut r = Cells {", "let kept = 1; let mut r = Cells {", "the bodies"),
    (160, "lib", "use kept::{kept, zipped};", "use kept::{zipped as kept, kept as zipped};", "the"),
    (160, "lib", "use kept::{kept, zipped};", "use near::{kept, zipped};", "the"),
    (160, "taking", ".enumerate().take(n + 1)", ".take(n + 1).enumerate()", "the bodies"),
    (160, "taking", ".enumerate().take(n + 1)", ".enumerate().skip(n + 1)", "the bodies"),
    (160, "taking", ".enumerate().take(n + 1)", ".enumerate()", "the bodies"),
    (160, "taking", "pub struct Cells { at: Vec<f64> }", "pub struct Cells { at: Vec<f64> } impl Iterator for Cells { type Item = f64; fn next(&mut self) -> Option<f64> { None } }", "the bodies"),
    (160, "rt_kept", "if self.left == 0", "if self.left == 1", "the text must be"),
    (160, "rt_kept", "count: 0, left }", "count: 1, left }", "the text must be"),
    (160, "rt_kept", "Some((left, right))", "Some((right, left))", "the text must be"),
    (161, "taking", "min_by(|x, y| apart(x.0, x.1)", "min_by(|y, x| apart(x.0, x.1)", "the bodies"),
    (161, "taking", ".min_by(", ".max_by(", "the bodies"),
    (161, "taking", "ends.iter().flat_map(|&a| past.iter()", "past.iter().flat_map(|&a| ends.iter()", "the bodies"),
    (161, "taking", "move |&b| (a, b)", "move |&b| (b, a)", "the bodies"),
    (161, "*", "apart(x.0, x.1).cmp(&apart(y.0, y.1))", "apart(x.0, a).cmp(&apart(y.0, y.1))", "the bodies"),
    (161, "lib", "!= Ordering::Greater", "== Ordering::Less", "the bodies"),
    (161, "lib", "!= Ordering::Greater => Some(x), _ => Some(y)", "!= Ordering::Greater => Some(y), _ => Some(x)", "the bodies"),
    (161, "lib", "Option<(u64, u64)> = None", "Option<(u64, u64)> = Some((k, k))", "the bodies"),
    (161, "lib", "Option<(u64, u64)> = None", "Option<(u64, u32)> = None", "the bodies"),
    (161, "lib", "for &a in ends", "for &a in &ends[1..]", "the bodies"),
    (161, "lib", "let y = (a, b);", "let y = (b, a);", "the bodies"),
    (161, "lib", "for &a in ends {\n        for &b in past {", "for &b in past {\n        for &a in ends {", "the bodies"),
    (161, "lib", "if a > k { Some(b) }", "if least.is_none() { Some(b) }", "the bodies"),
    (161, "lib", "use core::cmp::Ordering;", "use near::Ordering;", "the"),
    (162, "*", "[u64; 2]", "[u64; 9]", "the bodies"),
    (162, "taking", ".flat_map(|p| p.ends)", ".flat_map(|p| p.ends).skip(1)", "the bodies"),
    (162, "taking", "ends.filter(|&q| beside(e, q))", "ends.filter(|&q| beside(q, e))", "the bodies"),
    (162, "taking", "ends.filter(|&q| beside(e, q)).count()", "ends.filter(|&q| beside(e, q)).count() + 1", "the bodies"),
    (162, "lib", "let mut count: usize = 0;", "let mut count: usize = 1;", "the bodies"),
    (162, "lib", "count.saturating_add(1)", "count.saturating_add(2)", "the bodies"),
    (162, "lib", "count.saturating_add(1)", "count.wrapping_add(1)", "the bodies"),
    (162, "lib", "if beside(e, q) { count", "if !beside(e, q) { count", "the bodies"),
    (162, "lib", "rods.iter().filter(long) {", "rods.iter() {", "the bodies"),
    (162, "lib", "count = count.saturating_add(1); }", "count = count.saturating_add(1); break; }", "the bodies"),
)


# The same for the rule 230.
GATHERED_RUST = """
pub struct Row { pub places: Vec<usize>, pub first: usize }
pub struct Held { all: Vec<f64> }
impl Held {
    fn add(&mut self, x: f64) -> usize { self.all.push(x); self.all.len() }
    pub fn row(&mut self, of: &[f64], first: usize) -> Row { Row { places: of.iter().map(|&x| self.add(x)).collect(), first } }
}
"""
GATHERED_RATTLE = """
pub struct Row { pub places: Vec<usize>, pub first: usize }
pub struct Held { all: Vec<Real> }
impl Held {
    #[total]
    fn add(&mut self, x: Real) -> usize { self.all.push(x); self.all.len() }
    #[total]
    pub fn row(&mut self, of: &[Real], first: usize) -> Row { Row { places: { let mut out = Vec::new(); for &x in of.iter() { out.push(self.add(x)); } out }, first } }
}
"""
_GATHERED_USES = "use core::num::MaybeNan;\nuse std::vec::Vec;\ntype Real = MaybeNan<f64>;"
GATHERED = Unit(
    name="gathered",
    generic=True,
    rust={"gathered": "crates/scx-algo/src/gathered.rs"},
    rattle={"lib": "proofs/gathered/src/lib.rt"},
    functions={("lib", n): "gathered" for n in ("Held::add", "Held::row")},
    structs={("lib", "Row"): "gathered", ("lib", "Held"): "gathered"},
    imports={},
    fixed={},
    heads={"lib": _GATHERED_USES + " impl Held {}"},
    text={"gathered": GATHERED_RUST, "lib": _GATHERED_USES + GATHERED_RATTLE},
)
GATHERED_FINE = (
    (230, "gathered", ("|&x| self.add(x)", "|&x| { self.add(x) }")),
    (230, "*", ("self.add(x)", "self.all.len()")),
    (230, "gathered", ("|&x| self.add(x)", "|x| self.add(*x)")),
    (230, "lib", ("let mut out", "let mut taken"), ("out.push", "taken.push"), ("out }", "taken }")),
    (230, "gathered", ("of.iter().map(|&x| self.add(x)).collect()", "{ let mut out = Vec::new(); for &x in of.iter() { out.push(self.add(x)); } out }")),
)
GATHERED_WRONG = (
    (230, "gathered", "of.iter().map(", "of.iter().rev().map(", "Held::row (gathered)"),
    (230, "gathered", "of.iter().map(", "of.iter().skip(1).map(", "Held::row (gathered)"),
    (230, "gathered", "of.iter().map(", "self.all.iter().map(", "Held::row (gathered)"),
    (230, "gathered", "self.add(x)", "self.add(-x)", "Held::row (gathered)"),
    (230, "gathered", "pub places: Vec<usize>", "pub places: Box<[usize]>", "Row"),
    (230, "*", "pub places: Vec<usize>", "pub places: Box<[usize]>", "Held::row (gathered)"),
    (230, "gathered", "pub struct Row", "pub struct Vec; pub struct Row", "Held::row (gathered)"),
    (230, "gathered", "impl Held {", "pub trait Own { fn map(self); } impl Held {", "Held::row (gathered)"),
    (230, "gathered", "|&x| self.add(x)", "|&x| self.add(first)", "Held::row (gathered)"),
    (230, "lib", "for &x in of.iter()", "for &x in of.iter().rev()", "Held::row (gathered)"),
    (230, "lib", "for &x in of.iter()", "for x in of.iter()", "Held::row (gathered)"),
    (230, "lib", "out.push(self.add(x));", "out.insert(0, self.add(x));", "Held::row (gathered)"),
    (230, "lib", "out.push(self.add(x));", "out.push(self.add(x)); out.push(self.add(x));", "Held::row (gathered)"),
    (230, "lib", "out.push(self.add(x));", "self.add(x);", "Held::row (gathered)"),
    (230, "lib", "out.push(self.add(x));", "out.push(self.add(x)); break;", "Held::row (gathered)"),
    (230, "lib", "out.push(self.add(x));", "if first == 0 { return Row { places: out, first }; } out.push(self.add(x));", "Held::row (gathered)"),
    (230, "lib", " out }, first", " Vec::new() }, first", "Held::row (gathered)"),
    (230, "lib", "let mut out = Vec::new();", "let mut out = Vec::new(); self.add(first);", "Held::row (gathered)"),
    (230, "*", "self.add(x)", "self.add(out)", "Held::row (gathered)"),
    (230, "*", "self.add(x)", "x.to_bits() as usize", "Held::row (gathered)"),
)


# The same for the rule 213.
NESTED_RUST = """
pub struct Spot { pub x: f64, pub y: f64 }
pub fn units(spots: &[Spot], others: &[Spot], low: f64) -> bool {
    let parts = |s: &Spot| [s.x, s.y];
    let turned = |s: &Spot| [s.y, s.x];
    if low > 0.0 {
        let one = |x: f64| x == low || x.abs() == 1.0;
        return spots.iter().flat_map(parts).all(one);
    }
    others.iter().map(turned).count() > 1
}
"""
NESTED_RATTLE = """use core::num::MaybeNan;
type Real = MaybeNan<f64>;
pub struct Spot { pub x: Real, pub y: Real }
#[total]
pub fn units(spots: &[Spot], others: &[Spot], low: Real) -> bool {
    let parts = |s: &Spot| [s.x, s.y];
    let turned = |s: &Spot| [s.y, s.x];
    if low > 0.0 {
        let one = |x: Real| x == low || x.abs() == 1.0;
        return spots.iter().all(|s| parts(s).into_iter().all(one));
    }
    others.iter().map(turned).count() > 1
}
"""
NESTED = Unit(
    name="nested",
    generic=True,
    rust={"nested": "crates/scx-num/src/nested.rs"},
    rattle={"lib": "proofs/nested/src/lib.rt"},
    functions={("lib", "units"): "nested"},
    structs={("lib", "Spot"): "nested"},
    imports={"nested": {}},
    fixed={},
    heads={"lib": "use core::num::MaybeNan; type Real = MaybeNan<f64>;"},
    text={"nested": NESTED_RUST, "lib": NESTED_RATTLE},
)
NESTED_FINE = (
    (213, "lib", ("|s| parts(s)", "|p| parts(p)")),
    (213, "lib", ("|s| parts(s).into_iter().all(one)", "|s| { parts(s).into_iter().all(one) }")),
    (213, "*", ("[s.x, s.y]", "[s.x, s.y, s.x]")),
    (213, "*", ("x == low ||", "x != low &&")),
    (213, "**", ("parts", "entries")),
)
NESTED_WRONG = (
    (213, "lib", "parts(s).into_iter()", "turned(s).into_iter()", "the bodies"),
    (213, "nested", ".flat_map(parts)", ".flat_map(turned)", "the bodies"),
    (213, "lib", "parts(s).into_iter()", "parts(s).into_iter().rev()", "the bodies"),
    (213, "lib", "parts(s).into_iter()", "parts(s).into_iter().skip(1)", "the bodies"),
    (213, "lib", "spots.iter().all(", "spots.iter().rev().all(", "the bodies"),
    (213, "lib", "spots.iter().all(", "others.iter().all(", "the bodies"),
    (213, "lib", "spots.iter().all(", "spots.iter().any(", "the bodies"),
    (213, "lib", ".into_iter().all(one)", ".into_iter().any(one)", "the bodies"),
    (213, "nested", ".all(one)", ".any(one)", "the bodies"),
    (213, "nested", ".all(one)", ".all(f64::is_finite)", "the bodies"),
    (213, "lib", ".all(|s| parts(s).into_iter().all(one))", ".all(|s| !parts(s).into_iter().all(one))", "the bodies"),
    (213, "lib", "[s.x, s.y]", "[s.x, s.x]", "the bodies"),
    (213, "nested", "x.abs() == 1.0", "x.abs() == 2.0", "the bodies"),
    (213, "*", "[s.x, s.y]", "[s.x, s.y + 0.0]", "the bodies"),  # An item that is not a name or a field.
    (213, "*", "x == low ||", "{ x == low } ||", "the bodies"),
    (213, "*", "if low > 0.0 {", "let one = low; if low > 0.0 {", "the bodies"),  # Two bindings.
    (213, "*", "let one = |", "let one = move |", "the bodies"),  # A copy of `t` could have its own captured value.
    (213, "*", "let one = |", "let mut one = |", "the bodies"),
    (213, "*", "x.abs() == 1.0", "(|| x.abs() == 1.0)()", "the bodies"),
    (213, "nested", "pub struct Spot", "pub trait Own { fn flat_map(self); } pub struct Spot", "the bodies"),
    (213, "nested", "pub struct Spot", "pub struct Vec; pub struct Spot", "units (nested)"),
)


# The same for the rule 216, and for a parameter that has the name of a module.
RESTED_RUST = """
use crate::tol;
pub struct Grid<const D: usize> { pub low: usize }
impl<const D: usize> Grid<D> {
    pub fn places(&self, tol: usize) -> usize { (0..=D).flat_map(|i| (0..=D - i).map(move |j| (i, j))).filter(|p| p.0 < tol).count() }
    pub fn part(self, tol: usize, low: usize) -> bool { self.low * low < tol * tol }
    pub fn under(&self, low: usize) -> usize { tol::least(low) }
}
"""
RESTED_RATTLE = """
mod tol;
pub struct Grid<const D: usize> { pub low: usize }
impl<const D: usize> Grid<D> {
    #[total]
    pub fn places(&self, tol: usize) -> usize { (0..=D).flat_map(|i| { (0..=D.saturating_sub(i)).map(move |j| (i, j)) }).filter(|p| p.0 < tol).count() }
    #[total]
    pub fn part(self, tol: usize, low: usize) -> bool { self.low * low < tol * tol }
    #[total]
    pub fn under(&self, low: usize) -> usize { tol::least(low) }
}
"""
_LEAST = "pub fn least(x: usize) -> usize { x }"
RESTED = Unit(
    name="rested",
    generic=True,
    rust={"rested": "crates/scx-num/src/rested.rs", "tol": "crates/scx-num/src/tol.rs"},
    rattle={"lib": "proofs/rested/src/lib.rt", "rt_tol": "proofs/rested/src/tol.rt"},
    functions={**{("lib", f"Grid::{n}"): "rested" for n in ("places", "part", "under")}, ("rt_tol", "least"): "tol"},
    structs={("lib", "Grid"): "rested"},
    imports={"rested": {"tol": "crate"}},
    fixed={},
    heads={"lib": "mod tol; impl<const D: usize> Grid<D> {}", "rt_tol": ""},
    text={"rested": RESTED_RUST, "tol": _LEAST, "lib": RESTED_RATTLE, "rt_tol": f"#[total] {_LEAST}"},
)
RESTED_FINE = (
    (216, "*", ("(i, j)", "(j, j)")),
    (216, "*", ("move |j| (i, j)", "move |j| (j, i)")),
    (216, "*", ("(i, j))", "(i, j)).rev()")),
    (0, "*", ("low < tol * tol", "low < tol + tol")),
    (0, "*", ("p.0 < tol", "p.0 != tol")),
    (0, "*", ("low < tol * tol", "low < tol::least(tol)")),
)
RESTED_WRONG = (
    (216, "lib", "D.saturating_sub(i)", "D.saturating_sub(1)", "the bodies"),
    (216, "lib", "D.saturating_sub(i)", "i.saturating_sub(D)", "the bodies"),
    (216, "lib", "D.saturating_sub(i)", "D.wrapping_sub(i)", "the bodies"),
    (216, "lib", "D.saturating_sub(i)", "D.saturating_add(i)", "the bodies"),
    (216, "lib", "(0..=D.saturating_sub(i))", "(0..D.saturating_sub(i))", "the bodies"),
    (216, "lib", "(0..=D.saturating_sub(i))", "(1..=D.saturating_sub(i))", "the bodies"),
    (216, "lib", "(0..=D).flat_map(", "(0..D).flat_map(", "the bodies"),
    (216, "lib", "(0..=D).flat_map(", "(0..=D + 1).flat_map(", "the bodies"),  # Then `D - i` is not the same for i = D + 1.
    (216, "*", "(0..=D).flat_map(", "(0..=D + 1).flat_map(", "the bodies"),
    (216, "*", "(0..=D).flat_map(", "(0..=self.low).flat_map(", "the bodies"),
    (216, "rested", "(0..=D - i)", "(0..=D - i - i)", "the bodies"),
    (216, "rested", "(0..=D - i)", "(0..=i - D)", "the bodies"),
    (216, "rested", "(0..=D - i)", "(0..=D)", "the bodies"),
    (216, "lib", "{ (0..=D.saturating_sub(i))", "{ let i = tol; (0..=D.saturating_sub(i))", "the bodies"),
    (216, "lib", "move |j| (i, j)) }", "move |j| (i, j)); (0..=D).map(move |j| (i, j)) }", "the bodies"),
    (216, "lib", "move |j| (i, j)", "move |j| (j, i)", "the bodies"),
    (216, "rested", "pub struct Grid", "pub trait Own { fn flat_map(self); } pub struct Grid", "the bodies"),
    (216, "lib", "pub struct Grid", "pub trait Own { fn saturating_sub(self); } pub struct Grid", "the bodies"),
    (0, "lib", "low < tol * tol", "low < tol * low", "the bodies"),
    (0, "lib", "low < tol * tol", "tol < low * low", "the bodies"),
    (0, "rested", "part(self, tol: usize, low: usize)", "part(self, low: usize, tol: usize)", "the"),
    (0, "*", "low < tol * tol", "low < tol::most(tol)", "Grid::part (rested)"),  # With `::`, it is the module, and no unit compares `most`.
    (0, "rested", "part(self, tol: usize, low: usize)", "part(self, tols: usize, low: usize)", "the"),
)


IN_PAIRS_RUST = """
pub fn placed(mut v: Vec<[f64; 2]>) -> Vec<[f64; 2]> { v.sort_by(|a, b| a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1]))); v.dedup(); v }
"""
IN_PAIRS_RATTLE = """
trait AnyOrder: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }
impl AnyOrder for Real { #[total] fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }
trait Order: Copy { fn total_cmp(&self, other: &Self) -> Ordering; }
impl Order for Real { #[total] fn total_cmp(&self, other: &Real) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }
#[total]
fn sort_pairs(xs: &mut [[Real; 2]]) ensures { specs.HasSamePairs xs } {
    if xs.iter().any(|p| p[0].is_nan() || p[1].is_nan()) {
        xs.sort_by(|a, b| AnyOrder::total_cmp(&a[0], &b[0]).then(AnyOrder::total_cmp(&a[1], &b[1])));
    } else {
        xs.sort_by(|a, b| Order::total_cmp(&a[0], &b[0]).then(Order::total_cmp(&a[1], &b[1])));
    }
}
#[total]
pub fn placed(mut v: Vec<[Real; 2]>) -> Vec<[Real; 2]> { sort_pairs(&mut v); v.dedup(); v }
"""
_PAIRS = "{ if xs.iter().any(|p| { p[0].is_nan() || p[1].is_nan() }) { xs.sort_by(|a, b| { X }); } else { xs.sort_by(|a, b| { Y }); } }"
_BY = "NAME::total_cmp(&a[0], &b[0]).then(NAME::total_cmp(&a[1], &b[1]))"
IN_PAIRS = dataclasses.replace(
    ROOTS,
    name="in_pairs",
    rust={"in_pairs": "crates/scx-num/src/in_pairs.rs"},
    rattle={"lib": "proofs/in_pairs/src/lib.rt"},
    functions={("lib", "placed"): "in_pairs"},
    fixed={("lib", "sort_pairs"): "fn sort_pairs(xs: &mut [[Real; 2]]) " + _PAIRS.replace("X", _BY.replace("NAME", "AnyOrder")).replace("Y", _BY.replace("NAME", "Order"))},
    traits={},
    impls={},
    text={"in_pairs": IN_PAIRS_RUST, "lib": ROOTS.text["lib"].replace(ROOTS_RATTLE, IN_PAIRS_RATTLE)},
)
_CALL = "sort_pairs(&mut v); v.dedup()"
IN_PAIRS_FINE = (
    (231, "*", ("v.dedup(); v }", "v.dedup(); v.dedup(); v }")),
    (231, "in_pairs", ("|a, b| a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1]))", "|a, b| { a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1])) }")),
)
IN_PAIRS_WRONG = (
    (231, "in_pairs", "a[0].total_cmp(&b[0])", "b[0].total_cmp(&a[0])", "the bodies"),
    (231, "in_pairs", "a[0].total_cmp(&b[0])", "a[1].total_cmp(&b[1])", "the bodies"),
    (231, "in_pairs", ".then(a[1].total_cmp(&b[1]))", "", "the bodies"),
    (231, "in_pairs", "a[0].total_cmp(&b[0])", "a[0].partial_cmp(&b[0])", "the bodies"),
    (231, "in_pairs", "v.sort_by(", "v.sort_unstable_by(", "the bodies"),
    (231, "in_pairs", "v.sort_by(", "v[1..].sort_by(", "the bodies"),
    (231, "lib", _CALL, "sort_pairs(&mut v[1..]); v.dedup()", "the bodies"),
    (231, "lib", _CALL, "v.dedup(); sort_pairs(&mut v)", "the bodies"),
    (231, "lib", _CALL, "v.dedup()", "the bodies"),
    (231, "lib", _CALL, "crate::sort_pairs(&mut v); v.dedup()", "the bodies"),
    (231, "lib", _CALL, "let sort_pairs = other; sort_pairs(&mut v); v.dedup()", "the bodies"),
    (231, "lib", "p[1].is_nan()", "p[0].is_nan()", "sort_pairs"),
    (231, "lib", "(AnyOrder::total_cmp(&a[1], &b[1]))", "(AnyOrder::total_cmp(&b[1], &a[1]))", "sort_pairs"),
)


# The same for the rules 210 to 212.
SUMMED_RUST = """
use core::ops::Add;
#[derive(Clone, Copy)]
pub struct Far { m: f64, e: i32, n: i64 }
impl Far {
    fn new(m: f64, e: i32, n: i64) -> Self {
        use crate::fmath::dd::{exponent, scale};
        let k = exponent(m);
        Self { m: scale(m, -k), e: e + k, n }
    }
    fn less(self, o: Self) -> i32 {
        use crate::fmath::dd::scale;
        let at = |x: Self| scale(x.m, (x.e - o.e).max(-200));
        if at(self) < at(o) { self.e - o.e } else { 0 }
    }
    fn wraps(self, o: Self) -> i32 { self.e.wrapping_add(o.e) }
    fn plain(self, o: Self) -> i32 { self.e + o.e }
    fn long(self, o: Self) -> i64 { self.n + o.n }
    fn twice(self, o: Self) -> i64 { self.n.wrapping_add(o.n).wrapping_sub(1) }
    fn before(self, o: Self) -> i64 { if self.e < o.e { self.n - o.n } else { 0 } }
}
type Cube = (i64, i64, i64);
fn cube(n: i64) -> Option<Cube> { if n < 9 { Some((n, n, 0)) } else { None } }
fn after(n: i64) -> i64 { if n < 9 { n + 1 } else { 0 } }
pub fn around(rows: Option<i64>, n: i64, seen: Cube) -> bool {
    let cubes = rows.zip(cube(n));
    cubes.into_iter().flat_map(|(w, (x, y, z))| {
        (0..w).map(move |k| (x + k / 9 - 1, y + k / 3 % 3 - 1, z + k % 3 - 1))
    }).any(|c| c == seen)
}
impl Add for Far { type Output = Self; fn add(self, o: Self) -> Self { Self::new(crate::fmath::dd::scale(self.m, 1) + o.m, self.e + o.e, 0) } }
pub struct Spot { pub x: f64, pub y: f64 }
pub fn furthest(spots: &[Spot], other: f64) -> f64 {
    let most = spots.iter().flat_map(|s| [s.x, s.y]).fold(0.0, |m: f64, c| m.max(c.abs()));
    most + other
}
pub fn rows(all: &[[f64; 2]]) -> f64 { all.iter().fold(0.0, |m: f64, r| m.max(r[0])) }
"""
SUMMED_RATTLE = """use core::num::MaybeNan;
use core::ops::Add;
type Real = MaybeNan<f64>;
#[derive(Clone, Copy)]
pub struct Far { m: Real, e: i32, n: i64 }
impl Far {
    #[total]
    fn new(m: Real, e: i32, n: i64) -> Self {
        use fmath_dd::{exponent, scale};
        let k = exponent(m);
        Self { m: scale(m, -k), e: e.wrapping_add(k), n }
    }
    #[total]
    fn less(self, o: Self) -> i32 {
        use fmath_dd::scale;
        let at = |x: Self| scale(x.m, x.e.wrapping_sub(o.e).max(-200));
        if at(self) < at(o) { self.e.wrapping_sub(o.e) } else { 0 }
    }
    #[total]
    fn wraps(self, o: Self) -> i32 { self.e.wrapping_add(o.e) }
    #[total]
    fn plain(self, o: Self) -> i32 { self.e + o.e }
    #[total]
    fn long(self, o: Self) -> i64 { self.n + o.n }
    #[total]
    fn twice(self, o: Self) -> i64 { self.n.wrapping_add(o.n).wrapping_sub(1) }
    #[total]
    fn before(self, o: Self) -> i64 { if self.e < o.e { self.n.wrapping_sub(o.n) } else { 0 } }
}
type Cube = (i64, i64, i64);
#[total]
fn cube(n: i64) -> Option<Cube> { if n < 9 { Some((n, n, 0)) } else { None } }
#[total]
fn after(n: i64) -> i64 { if n < 9 { n.wrapping_add(1) } else { 0 } }
#[total]
pub fn around(rows: Option<i64>, n: i64, seen: Cube) -> bool {
    let cubes = rows.zip(cube(n));
    cubes.into_iter().flat_map(|(w, (x, y, z))| {
        (0..w).map(move |k| (x.wrapping_add(k / 9).wrapping_sub(1), y.wrapping_add(k / 3 % 3).wrapping_sub(1), z.wrapping_add(k % 3).wrapping_sub(1)))
    }).any(|c| c == seen)
}
impl Add for Far {
    type Output = Self;
    #[total]
    fn add(self, o: Self) -> Self { use fmath_dd::scale; Self::new(scale(self.m, 1) + o.m, self.e.wrapping_add(o.e), 0) }
}
pub struct Spot { pub x: Real, pub y: Real }
#[total]
pub fn furthest(spots: &[Spot], other: Real) -> Real {
    let most = spots.iter().fold(0.0, |b: Real, s| -> Real
        ensures { specs.Larger b s result }
    { [s.x, s.y].into_iter().fold(b, |m: Real, c| m.max(c.abs())) });
    most + other
}
#[total]
pub fn rows(all: &[[Real; 2]]) -> Real { all.iter().fold(0.0, |m: Real, r| m.max(r[0])) }
"""
SUMMED_LAW = """-- pub said : in a comment
pub in_range : (a b : Far) → Small a → Small b → T (fits32 (a.e +ℤ b.e))
in_range a b A B = omega only (A, B)
"""
SUMMED_WHY = "`Far` is private, and its exponents are small"
AROUND = ("x + k / 9 - 1", "y + k / 3 % 3 - 1", "z + k % 3 - 1")
SUMMED = Unit(
    name="summed",
    generic=True,
    rust={"summed": "crates/scx-num/src/summed.rs"},
    rattle={"lib": "proofs/summed/src/lib.rt"},
    functions={("lib", n): "summed" for n in ("Far::new", "Far::less", "Far::wraps", "Far::plain", "Far::long", "Far::twice", "Far::before", "<Far as Add>::add", "cube", "after", "around", "furthest", "rows")},
    structs={("lib", n): "summed" for n in ("Far", "Spot")},
    types={("lib", "Cube"): "summed"},
    impls={("lib", "<Far as Add>"): ("summed", ())},
    imports={"summed": {"Add": "core::ops"}},
    fixed={},
    heads={"lib": "use core::num::MaybeNan; use core::ops::Add; type Real = MaybeNan<f64>; impl Far {}"},
    closures={("lib", "furthest"): ("fold(|b: Real, s| -> Real",)},
    no_overflow={
        ("lib", "Far::new"): ("specs/Room.antt", "in_range", ("e + k",), SUMMED_WHY),
        ("lib", "Far::less"): ("specs/Room.antt", "in_range", ("x.e - o.e", "self.e - o.e"), SUMMED_WHY),
        ("lib", "<Far as Add>::add"): ("specs/Room.antt", "in_range", ("self.e + o.e",), SUMMED_WHY),
        ("lib", "Far::before"): ("specs/Room.antt", "in_range", ("self.n - o.n",), SUMMED_WHY, "i64"),
        ("lib", "after"): ("specs/Room.antt", "in_range", ("n + 1",), SUMMED_WHY, "i64"),
        ("lib", "around"): ("specs/Room.antt", "in_range", AROUND, "`cube` gives only small numbers, and `rows` too", "i64"),
    },
    laws={"proofs/summed/specs/Room.antt": SUMMED_LAW},
    text={"summed": SUMMED_RUST, "lib": SUMMED_RATTLE},
)
SUMMED_FINE = (
    (210, "summed", ("use crate::fmath::dd::{exponent, scale};", ""), ("exponent(m);", "crate::fmath::dd::exponent(m);"), ("m: scale(m, -k)", "m: crate::fmath::dd::scale(m, -k)")),
    (210, "lib", ("use fmath_dd::{exponent, scale};", "use fmath_dd::exponent; use fmath_dd::{scale};")),
    (210, "lib", ("use fmath_dd::{exponent, scale};", "use fmath_dd::{scale, exponent,};")),
    (210, "lib", ("{ use fmath_dd::scale; Self::new(scale(self.m, 1)", "{ Self::new(fmath_dd::scale(self.m, 1)")),
    (211, "*", ("{ self.e.wrapping_add(o.e) }", "{ self.e.wrapping_sub(o.e) }")),
    (211, "*", ("|x: Self|", "|x: Far|")),
    (211, "*", ("fn less(self, o: Self)", "fn less(self, o: Far)")),
    (211, "lib", ("flat_map(|(w, (x, y, z))| {", "flat_map(|pair| { let (w, (x, y, z)) = pair;")),  # Rule 84.
    (211, "*", ("let cubes = rows.zip(cube(n));", "let cubes = rows.filter(|r| *r > 0).zip(cube(n));")),
    (211, "*", ("let cubes = rows.zip(cube(n));", "let from = [1, 2]; let cubes = from.into_iter().zip(cube(n));")),  # `zip` of an iterator.
    (212, "*", ("m.max(c.abs())", "m + c * c")),
    (212, "**", ("[s.x, s.y]", "[s.y, s.x, s.y]")),
    (212, "lib", ("|m: Real, c| m.max(c.abs())", "|m: Real, c| { m.max(c.abs()) }")),
    (212, "**", ("0.0", "1.0")),
    (212, "lib", ("spots.iter().fold(0.0,", "spots.iter().fold(NONE,"), ("pub struct Spot {", "const NONE: Real = 0.0; pub struct Spot {")),
)
SUMMED_WRONG = (
    (210, "lib", "use fmath_dd::{exponent, scale};", "use fmath_big::{exponent, scale};", "has an import that no rule covers"),
    (210, "lib", "use fmath_dd::{exponent, scale};", "use fmath_dd::{scale as exponent, exponent as scale};", "has an import that no rule covers"),
    (210, "lib", "use fmath_dd::{exponent, scale};", "use fmath_dd::exponent; use fmath_dd::pow2 as scale;", "has an import that no rule covers"),
    (210, "lib", "use fmath_dd::{exponent, scale};", "use fmath_dd::*;", "has an import that no rule covers"),
    (210, "lib", "use fmath_dd::{exponent, scale};", "use fmath_dd::{exponent, pow2};", "`scale` is"),
    (210, "lib", "use fmath_dd::{exponent, scale};", "", "and nothing in Rattle"),
    (210, "lib", "let k = exponent(m);", "let scale = 1; let k = exponent(m);", "gives another meaning to a name of its import"),
    (210, "*", "let k = exponent(m);", "let scale = 1; let k = exponent(m);", "gives another meaning to a name of its import"),
    (210, "lib", "{ use fmath_dd::scale; Self::new(scale(self.m, 1)", "{ let scale = 1; Self::new(fmath_dd::scale(self.m, 1)", "the body binds the last name of a path"),
    (210, "lib", "m: scale(m, -k)", "m: exponent(m, -k)", "the bodies"),
    (210, "summed", "use crate::fmath::dd::{exponent, scale};", "use crate::fmath::big::{exponent, scale};", "no unit compares the two"),
    (211, "lib", "{ self.e.wrapping_add(o.e) }", "{ self.e + o.e }", "Far::wraps (summed): the bodies"),  # Rust wraps, and Rattle does not.
    (211, "summed", "{ self.e.wrapping_add(o.e) }", "{ self.e + o.e }", "Far::wraps (summed): the bodies"),  # No entry names this function.
    (211, "lib", "{ self.e + o.e }", "{ self.e.wrapping_add(o.e) }", "Far::plain (summed): the bodies"),
    (211, "summed", "e: e + k", "e: e.wrapping_add(k)", "and the texts have no such sum"),
    (211, "lib", "e: e.wrapping_add(k)", "e: e + k", "and the texts have no such sum"),
    (211, "lib", "e: e.wrapping_add(k)", "e: e.wrapping_sub(k)", "and the texts have no such sum"),
    (211, "lib", "e: e.wrapping_add(k)", "e: k.wrapping_add(e)", "and the texts have no such sum"),
    (211, "lib", "e: e.wrapping_add(k)", "e: e.wrapping_add(-k)", "and the texts have no such sum"),
    (211, "lib", "e: e.wrapping_add(k)", "e: e.saturating_add(k)", "and the texts have no such sum"),
    (211, "summed", "e: e + k", "e: e - k", "and the texts have no such sum"),
    (211, "summed", "e: e + k", "e: 2 * e + k", "the bodies"),
    (211, "lib", "e: e.wrapping_add(k)", "e: 2 * e.wrapping_add(k)", "and the texts have no such sum"),
    (211, "summed", "(x.e - o.e).max(-200)", "x.e - o.e.max(-200)", "and the texts have self.e - o.e"),
    (211, "lib", "x.e.wrapping_sub(o.e)", "o.e.wrapping_sub(x.e)", "and the texts have self.e - o.e"),
    (211, "summed", "{ self.e - o.e } else { 0 }", "{ self.e - o.e } else { self.e - o.e }", "the bodies"),
    (211, "*", "let k = exponent(m);", "let e = m.to_bits(); let k = exponent(m);", "and the texts have no such sum"),  # `e` has another meaning.
    (211, "*", "e: i32, n: i64) -> Self", "e: i64, n: i64) -> Self", "and the texts have no such sum"),
    (211, "*", "e: i32, n: i64 }", "e: i64, n: i64 }", "and the texts have no such sum"),
    (211, "*", "e: i32, n: i64 }", "e: i32, n: i32 }", "gives the sums self.n - o.n, and the texts have no such sum"),
    (211, "*", "fn after(n: i64)", "fn after(n: i32)", "gives the sums n + 1, and the texts have no such sum"),
    (211, "*", "fn after(n: i64)", "fn after(n: u32)", "gives the sums n + 1, and the texts have no such sum"),
    (211, "lib", "{ self.n.wrapping_add(o.n).wrapping_sub(1) }", "{ self.n + o.n - 1 }", "Far::twice (summed): the bodies"),  # Rust wraps, and Rattle does not.
    (211, "summed", "{ self.n.wrapping_add(o.n).wrapping_sub(1) }", "{ self.n + o.n - 1 }", "Far::twice (summed): the bodies"),  # No entry names this function.
    (211, "summed", "x + k / 9 - 1", "x.wrapping_add(k / 9).wrapping_sub(1)", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "lib", "x.wrapping_add(k / 9).wrapping_sub(1)", "x + k / 9 - 1", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "summed", "x + k / 9 - 1", "x - 1 + k / 9", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),  # Another partial sum.
    (211, "summed", "x + k / 9 - 1", "k / 9 + x - 1", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "summed", "x + k / 9 - 1", "x + (k / 9 - 1)", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "summed", "x + k / 9 - 1", "(x + k / 9) - 1", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "summed", "x + k / 9 - 1", "2 * x + k / 9 - 1", "the bodies"),
    (211, "summed", "x + k / 9 - 1", "x + k / 9 - 1 - 1", "the bodies"),
    (211, "lib", "x.wrapping_add(k / 9).wrapping_sub(1)", "x.wrapping_sub(1).wrapping_add(k / 9)", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "lib", "x.wrapping_add(k / 9).wrapping_sub(1)", "(k / 9).wrapping_add(x).wrapping_sub(1)", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "lib", "x.wrapping_add(k / 9).wrapping_sub(1)", "x.wrapping_add((k / 9).wrapping_sub(1))", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "lib", "x.wrapping_add(k / 9).wrapping_sub(1)", "x.wrapping_add(k / 9)", "and the texts have x + k / 9, y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "lib", "x.wrapping_add(k / 9).wrapping_sub(1)", "y.wrapping_add(k / 9).wrapping_sub(1)", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "*", "type Cube = (i64, i64, i64);", "type Cube = (i32, i64, i64);", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),  # `x` is an `i32`.
    (211, "*", "type Cube = (i64, i64, i64);", "type Cube = (i64, u32, i64);", "and the texts have x + k / 9 - 1, z + k % 3 - 1"),
    (211, "*", "type Cube = (i64, i64, i64);", "type Cube = (i64, i64, f64);", "and the texts have x + k / 9 - 1, y + k / 3 % 3 - 1"),
    (211, "*", "type Cube = (i64, i64, i64);", "type Cube = (i64, i64, i64, i64);", "k % 3 - 1, and the texts have no such sum"),
    (211, "summed", "type Cube = (i64, i64, i64);", "type Cube = (i32, i64, i64);", "k % 3 - 1, and the texts have no such sum"),
    (211, "lib", "type Cube = (i64, i64, i64);", "type Cube = (u32, i64, i64);", "k % 3 - 1, and the texts have no such sum"),
    (211, "*", "let cubes = rows.zip(cube(n));", "let cubes = rows.zip(Some((n, n, 0)));", "k % 3 - 1, and the texts have no such sum"),  # The text does not show a `Cube`.
    (211, "*", "let cubes = rows.zip(cube(n));", "let cubes = rows.zip(cube(n)).filter(|r| r.0 > 0);", "k % 3 - 1, and the texts have no such sum"),
    (211, "*", "let cubes = rows.zip(cube(n));", "let cube = |n: i64| Some((n, n, 0)); let cubes = rows.zip(cube(n));", "k % 3 - 1, and the texts have no such sum"),
    (211, "*", "let cubes = rows.zip(cube(n));", "let x = 1; let cubes = rows.zip(cube(n));", "and the texts have y + k / 3 % 3 - 1, z + k % 3 - 1"),
    (211, "*", "cubes.into_iter().flat_map(|(w, (x, y, z))|", "cubes.into_iter().flat_map(|(w, y, (x, z))|", "k % 3 - 1, and the texts have no such sum"),
    (211, "*", "cubes.into_iter().flat_map(", "cubes.into_iter().rev().flat_map(", "k % 3 - 1, and the texts have no such sum"),
    (211, "*", "-> Option<Cube> {", "-> Option<(i64, i64, i64)> {", "k % 3 - 1, and the texts have no such sum"),
    (211, "summed", "pub struct Spot", "pub trait Pairs { fn zip(self); } pub struct Spot", "k % 3 - 1, and the texts have no such sum"),
    (212, "lib", "[s.x, s.y].into_iter()", "[s.y, s.x].into_iter()", "the bodies"),
    (212, "lib", "[s.x, s.y].into_iter()", "[s.x].into_iter()", "the bodies"),
    (212, "lib", "[s.x, s.y].into_iter()", "[s.x, s.y].into_iter().rev()", "the bodies"),
    (212, "lib", "[s.x, s.y].into_iter()", "[s.x, b].into_iter()", "the bodies"),
    (212, "**", "s.y]", "s.y + 0.0]", "the bodies"),
    (212, "lib", "spots.iter().fold(0.0,", "spots.iter().fold(1.0,", "the bodies"),
    (212, "lib", "spots.iter().fold(", "spots.iter().rev().fold(", "furthest (summed)"),
    (212, "lib", "spots.iter().fold(", "spots.iter().skip(1).fold(", "furthest (summed)"),
    (212, "lib", ".fold(b, |m: Real, c|", ".fold(0.0, |m: Real, c|", "the bodies"),
    (212, "lib", "m.max(c.abs())", "m.min(c.abs())", "the bodies"),
    (212, "lib", "m.max(c.abs())", "m.max(c.abs()).max(b)", "the bodies"),
    (212, "*", "m.max(c.abs())", "m.max(c.abs()).max(b)", "the bodies"),  # In Rust, `b` is not the value of the step before.
    (212, "*", "m.max(c.abs())", "m.max(s.x)", "the bodies"),  # In Rust, `s` is not the item.
    (212, "*", "m.max(c.abs())", "{ if c > 9.0 { return 0.0; } m }", "the bodies"),
    (212, "summed", "|m: f64, c|", "|c: f64, m|", "the bodies"),
    (212, "summed", "|m: f64, c|", "|m: f32, c|", "furthest (summed)"),
    (212, "summed", ".flat_map(|s| [s.x, s.y])", ".map(|s| s.x)", "the bodies"),
    (212, "summed", "pub struct Spot", "pub fn flat_map() {} pub struct Spot", "the bodies"),
    (212, "summed", "pub struct Spot", "pub struct Vec; pub struct Spot", "furthest (summed)"),
)


# The same for the rule 215.
MET_RUST = """
#[derive(Clone)]
pub struct Shelf<const D: usize> {
    low: f64,
    places: Vec<[f64; D]>,
    ends: [f64; 2],
    count: Option<u64>,
}
impl<const D: usize> Shelf<D> {
    pub fn width(&self) -> f64 { self.ends[1] - self.low }
}
"""
MET_RATTLE = """use core::num::MaybeNan;
type Real = MaybeNan<f64>;
#[derive(Clone)]
pub struct Shelf<const D: usize> {
    low: Real,
    ends: [Real; 2],
}
impl<const D: usize> Shelf<D> {
    #[total]
    pub fn width(&self) -> Real { self.ends[1] - self.low }
}
"""
MET = Unit(
    name="met",
    generic=True,
    rust={"met": "crates/scx-num/src/met.rs"},
    rattle={"lib": "proofs/met/src/lib.rt"},
    functions={("lib", "Shelf::width"): "met"},
    structs={("lib", "Shelf"): "met"},
    imports={"met": {}},
    fixed={},
    heads={"lib": "use core::num::MaybeNan; type Real = MaybeNan<f64>; impl<const D: usize> Shelf<D> {}"},
    text={"met": MET_RUST, "lib": MET_RATTLE},
)
MET_FINE = (
    (215, "met", ("    places: Vec<[f64; D]>,\n", "")),
    (215, "met", ("count: Option<u64>", "count: Option<(u64, u64)>, more: [f64; D]")),
    (215, "lib", ("ends: [Real; 2],", "ends: [Real; 2], ghost sound: { Type 0 },")),
)
MET_WRONG = (
    (215, "lib", "    low: Real,\n    ends: [Real; 2],", "    ends: [Real; 2],\n    low: Real,", "the types are not the same"),
    (215, "lib", "low: Real", "low: u64", "the types are not the same"),
    (215, "met", "    low: f64,\n", "", "the types are not the same"),  # Rust has fewer.
    (215, "met", "low: f64", "pub low: f64", "the types are not the same"),
    (215, "met", "count: Option", "pub count: Option", "the types are not the same"),
    (215, "lib", "low: Real", "pub low: Real", "the types are not the same"),
    (215, "met", "count: Option", "#[cfg(test)] count: Option", "the types are not the same"),
    (215, "*", "#[derive(Clone)]", "#[derive(Clone, PartialEq)]", "the types are not the same"),
    (215, "lib", "impl<const D: usize> Shelf<D> {", "impl<const D: usize> PartialEq for Shelf<D> {} impl<const D: usize> Shelf<D> {", "the types are not the same"),
    (215, "lib", "pub fn width(&self) -> Real { self.ends[1] - self.low }", "pub fn width(&self) -> Real { let s = Self { low: 0.0, ends: self.ends }; self.ends[1] - s.low }", "the types are not the same"),
    (215, "lib", "pub fn width(&self) -> Real { self.ends[1] - self.low }", "pub fn width(&self) -> Real { let Shelf { low, ends } = self; ends[1] - low }", "the types are not the same"),
    (215, "lib", "pub fn width(&self) -> Real { self.ends[1] - self.low }", "pub fn width(&self) -> Real { let n = size_of::<Self>(); self.ends[1] - self.low }", "the types are not the same"),
    (215, "met", "self.ends[1] - self.low", "self.ends[1] - self.places[0][0]", "the bodies"),
)


def of_laws():  # rule 211
    """Whether the program accepts these entries of `no_overflow`, and the texts of the file with the law."""
    global LINKED, STRUCTS
    before = LINKED, STRUCTS
    LINKED, STRUCTS = LINKED | linked([SUMMED]), STRUCTS | {n for _, n in SUMMED.structs}
    at, file = ("lib", "Far::new"), "proofs/summed/specs/Room.antt"
    path, law, sums, why = SUMMED.no_overflow[at]
    ring, first, rest = ("lib", "around"), "x.wrapping_add(k / 9).wrapping_sub(1)", AROUND[1:]
    texts = (  # The place, the entry, the text of the file, the error, or an empty text, and then changes of the two texts of the example.
        (at, (path, law, sums, why), SUMMED_LAW, ""),
        (at, (path, law, sums, why), SUMMED_LAW.replace("pub in_range", "in_range"), ""),
        (at, (path, "in_rang", sums, why), SUMMED_LAW, "names the law `in_rang`"),
        (at, (path, "range", sums, why), SUMMED_LAW, "names the law `range`"),
        (at, (path, "said", sums, why), SUMMED_LAW, "names the law `said`"),  # Only a comment has it.
        (at, (path, law, sums, why), SUMMED_LAW.replace("in_range a b A B =", "other a b A B ="), "names the law `in_range`"),
        (at, (path, law, sums, why), SUMMED_LAW.replace("pub in_range", "{- pub in_range").replace(" (A, B)", " (A, B) -}"), "names the law `in_range`"),
        (at, ("specs/Rooms.antt", law, sums, why), SUMMED_LAW, "names the file `specs/Rooms.antt`"),
        (at, ("Room.antt", law, sums, why), SUMMED_LAW, "names the file `Room.antt`"),
        (at, ("../summed/specs/Room.antt", law, sums, why), SUMMED_LAW, "names the file `../summed"),
        (at, (path, law, sums, ""), SUMMED_LAW, "must give the sums, and the reason"),
        (at, (path, law, (), why), SUMMED_LAW, "must give the sums, and the reason"),
        (at, (path, law, ("e + k", "e + k"), why), SUMMED_LAW, "gives the sums e + k, e + k"),
        (at, (path, law, ("e - k",), why), SUMMED_LAW, "gives the sums e - k"),
        (("lib", "Far::plain"), (path, law, ("self.e + o.e",), why), SUMMED_LAW, "and the texts have no such sum"),  # The entry has no use.
        (("lib", "Far::gone"), (path, law, sums, why), SUMMED_LAW, "no unit compares it"),
        (at, (path, law, sums, why, "i32"), SUMMED_LAW, ""),
        (at, (path, law, sums, why, "i64"), SUMMED_LAW, "gives the sums e + k, and the texts have no such sum"),
        (ring, (path, law, AROUND, why, "i64"), SUMMED_LAW, ""),
        (ring, (path, law, AROUND, why), SUMMED_LAW, "and the texts have no such sum"),  # Without a type, the entry is for `i32`.
        (ring, (path, law, AROUND, why, "i32"), SUMMED_LAW, "and the texts have no such sum"),
        (ring, (path, law, AROUND, why, "u32"), SUMMED_LAW, "can have only one type"),
        (ring, (path, law, AROUND, why, "f64"), SUMMED_LAW, "can have only one type"),
        (ring, (path, law, AROUND, why, "i64", "i32"), SUMMED_LAW, "can have only one type"),
        (ring, (path, "no_overflow", AROUND, why, "i64"), SUMMED_LAW, "names the law `no_overflow`"),
        (ring, (path, law, rest, why, "i64"), SUMMED_LAW, "and the texts have x + k / 9 - 1, y"),  # The entry does not list each sum.
        (ring, (path, law, (*AROUND, "w + 1"), why, "i64"), SUMMED_LAW, "w + 1, and the texts have x + k / 9 - 1, y"),
        (ring, (path, law, ("x + k / 9", *rest), why, "i64"), SUMMED_LAW, "gives the sums x + k / 9, y"),  # Not the whole sum.
        (ring, (path, law, ("x - 1 + k / 9", *rest), why, "i64"), SUMMED_LAW, "gives the sums x - 1 + k / 9, y"),
        (ring, (path, law, ("x - 1 + k / 9", *rest), why, "i64"), SUMMED_LAW, "and the texts have y", ("summed", AROUND[0], "x - 1 + k / 9")),
        (ring, (path, law, AROUND, why, "i64"), SUMMED_LAW, "and the texts have x - 1 + k / 9, y", ("summed", AROUND[0], "x - 1 + k / 9"), ("lib", first, "x.wrapping_sub(1).wrapping_add(k / 9)")),
        (ring, (path, law, ("x + k - 9 - 1", *rest), why, "i64"), SUMMED_LAW, "and the texts have y", ("summed", AROUND[0], "x + k - 9 - 1"), ("lib", first, "x.wrapping_add(k - 9).wrapping_sub(1)")),
        (ring, (path, law, ("x + 9 / k - 1", *rest), why, "i64"), SUMMED_LAW, "and the texts have y", ("summed", AROUND[0], "x + 9 / k - 1"), ("lib", first, "x.wrapping_add(9 / k).wrapping_sub(1)")),
        (ring, (path, law, ("x + k / 0 - 1", *rest), why, "i64"), SUMMED_LAW, "and the texts have y", ("summed", AROUND[0], "x + k / 0 - 1"), ("lib", first, "x.wrapping_add(k / 0).wrapping_sub(1)")),
        (ring, (path, law, ("x + 3 - k % 2", *rest), why, "i64"), SUMMED_LAW, "", ("summed", AROUND[0], "x + 3 - k % 2"), ("lib", first, "x.wrapping_add(3).wrapping_sub(k % 2)")),
    )
    out, real = [], [*ALL]
    try:
        for place, entry, text, want, *pairs in texts:
            unit = dataclasses.replace(SUMMED, no_overflow={**SUMMED.no_overflow, place: entry}, laws={file: text})
            for changed, old, new in pairs:
                out.append(unit.text[changed].count(old) == 1)
                unit = unit.changed(changed, unit.text[changed].replace(old, new))
            ALL[:] = [*(dataclasses.replace(u, different={}) for u in real), unit]
            try:
                compare(unit)
                why_ = ""
            except Differs as e:
                why_ = str(e)
            out.append(want in why_ and bool(want) == bool(why_))
            if not out[-1]:
                print(f"  {place[1]}: {entry[:3]}: {why_ or 'NOT refused'}")
    finally:
        ALL[:] = real
        LINKED, STRUCTS = before
    return out


def in_pairs():  # rule 231
    """Whether `sort_pairs` can have this text in `fixed`, or an `impl` this text in `rattle_only`."""
    helper, impl = ("lib", "sort_pairs"), ("lib", "<f64 as Order>")
    f, ts = Generic(one(IN_PAIRS, "lib", "fn", "placed"), True), toks("{ sort_pairs(&mut v); }")
    rust = toks("v.sort_by(|a, b| { a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1])) });")
    changes = (
        (helper, "xs", "xs", True),
        (helper, "AnyOrder", "Order", True),  # The two branches can have the same trait.
        (helper, "AnyOrder", "Real", False),
        (helper, "Order::total_cmp(&a[0], &b[0]).then(Order", "Order::total_cmp(&b[0], &a[0]).then(Order", False),
        (helper, "&a[1], &b[1]", "&a[0], &b[0]", False),
        (helper, "} else {", "} if xs.len() > 1 {", False),
        (helper, "&mut [[Real; 2]]", "&mut [[Real; 3]]", False),
        (impl, "self.to_bits()", "other.to_bits()", False),
        (impl, "fn total_cmp", "fn partial_cmp", False),
    )
    out = []
    for at, old, new, fine in changes:
        changed = [{**x, at: x[at].replace(old, new)} if at in x else x for x in (IN_PAIRS.fixed, IN_PAIRS.rattle_only)]
        unit = dataclasses.replace(IN_PAIRS, fixed=changed[0], rattle_only=changed[1])
        out.append((sorted_pairs(unit, "lib", f, rust, ts, 1) is not None) == fine and (old == new or changed != [IN_PAIRS.fixed, IN_PAIRS.rattle_only]))
    return out + [sorted_pairs(IN_PAIRS, "lib", f, rust[:-3], ts, 1) is None]


COLLECTED = (  # A Rust text, and whether rule 147 reads it as a loop. The program writes each closure with a block before that.
    ("let v: Vec<u8> = w.iter().map(|x| { f(x) }).collect();", True),
    ("let v: Vec<u8> = w.iter().map(|x| { x.a != n }).collect();", True),
    ("let v: Vec<u8> = w.iter().map(|x| { n += 1; g(n); n }).collect();", True),
    ("let v: Vec<u8> = w.iter().map(|x| { n += 1; g(n) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { f(x)? }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { f(return x) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { f(break) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { f(continue) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { f(x).await }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { or_leave!(x) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { f(v) }).collect();", False),
    ("let v: Vec<u8> = v.iter().map(|x| { f(x) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|v| { f(v) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|&x| { f(x) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|(x, y)| { f(x) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x: &u8| { f(x) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { u.any(|y| { y == x }) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { if x { a } else { b } }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(move |x| { f(x) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { f(x) }).rev().collect();", False),
    ("let v: Vec<u8> = f(w)?.map(|x| { f(x) }).collect();", False),
    ("let v: Option<u8> = w.iter().map(|x| { f(x) }).collect();", False),
    ("let v = w.iter().map(|x| { f(x) }).collect();", False),
    ("let mut v: Vec<u8> = w.iter().map(|x| { f(x) }).collect();", False),
    ("let v: Vec<u8> = w.iter().map(|x| { f(x) }).collect(); v.capacity();", False),
)


def read_as_loops():  # rule 147
    """Whether `collected` reads the texts of `COLLECTED` as a loop, or not."""
    return [(collected(toks(x), 0) is not None) == fine for x, fine in COLLECTED]


NUMBERED = """fn spans(p: Spot, face: [Spot; 3]) -> f64 {
    let size = |of: fn(&Spot) -> f64| of(&p) + of(&face[0]);
    let far = |of: fn(Spot) -> f64| { let a = of(p); a - of(face[1]) };
    let far = { let a = far(|s| s.x); a + far(|s| s.y) + size(|v| v.x) * size(|v| v.y) };
    far + size(|v| v.z)
}"""
NUMBERED_IN = "{ let size = |part: usize| { }; let far = |part: usize| { }; }"  # The names of the numbers: the rule reads nothing more of the Rattle text.
NUMBER_CASES = (  # A change of the Rust text, and how many of its two closures rule 198 leaves as they are.
    ("", "", 0),
    ("size(|v| v.z)", "size(|v| v.near().z)", 0),
    ("size(|v| v.z)", "size(|v| m::near(v))", 0),
    ("size(|v| v.z)", "size(|v| near(v))", 1),
    ("size(|v| v.z)", "size(|v| part)", 2),  # The function has the name of the number.
    ("size(|v| v.z)", "size(|v| p.z)", 1),
    ("size(|v| v.z)", "size(|v| of::near(v))", 1),
    ("size(|v| v.z)", "size(|v| a::near(v))", 1),
    ("size(|v| v.z)", "size(|v| far::near(v))", 1),
    ("size(|v| v.z)", "size(|v| { v.z })", 1),
    ("size(|v| v.z)", "size(|w| w.z)", 1),
    ("size(|v| v.z)", "size(near)", 1),
    ("size(|v| v.z)", "size(|v| v.z) + far(|s| s.x)", 0),  # Another variable: the text keeps this call, and the texts are not the same.
    ("far(|s| s.y)", "far(|s| h(s))", 1),
    ("{ let a = of(p); a", "{ let h = near; let a = of(p); a", 0),
    ("{ let a = of(p); a", "{ let of = of; let a = of(p); a", 1),
    ("{ let a = of(p); a", "{ let a = of(p); let b = of; a", 1),
    ("{ let a = of(p); a", "{ let a = |of| of; a", 1),
    ("let far = {", "let far = far; let far = {", 1),
    ("let far = {", "let b = far; let far = {", 1),
    ("let far = {", "let far: f64 = {", 1),
    ("let far = {", "{ let far = 1.0; } let far = {", 1),
    ("let far = {", "if let far = p { } let far = {", 1),
    ("let far = {", "let far = 2.0 * {", 0),
    ("let far = { let a = far(|s| s.x);", "let far = { let a = far(|s| s.x); let far = a;", 1),
    ("let far = |", "let b = far; let far = |", 1),
    ("let size = |", "let far = 1.0; let size = |", 1),
    ("fn spans(p: Spot,", "fn spans(p: Spot, far: f64,", 1),
    ("fn spans(p: Spot,", "fn spans(p: Spot, part: f64,", 2),
    ("fn(Spot)", "fn(&mut Spot)", 1),
    ("fn(Spot)", "fn(&&Spot)", 1),
    ("fn(Spot)", "fn(Vec<Spot>)", 1),
    ("fn(Spot)", "fn(Spot, Spot)", 1),
    ("fn(Spot) -> f64|", "fn(Spot) -> f64| -> f64", 1),
)
NUMBERS_OF_ITEM = "{ use a::m; let size = |of: fn(&Spot) -> f64| of(&p); size(|v| m::near(v)) + size(|v| m::far(v)) }"  # `m` can be another module in the block of `size`.


def read_as_numbers():  # rule 198
    """Whether `with_number` reads as many closures of the texts of `NUMBER_CASES` as it must."""
    theirs = toks(NUMBERED_IN)
    left = [(NUMBERED.count(a), sum(starts(ts, k, ": fn(") for k in range(len(ts)))) for a, b, _ in NUMBER_CASES for ts in [with_number(toks(NUMBERED.replace(a, b, 1)), theirs)]]
    own = [with_number(toks(x), theirs) == toks(x) for x in (NUMBERS_OF_ITEM, "fn f() -> f64 " + NUMBERS_OF_ITEM)]
    return [(a == "" or n == 1) and k == want for (a, _, want), (n, k) in zip(NUMBER_CASES, left)] + own


STANDING_RUST = """
/// The first rows.
static ROWS: [[f64; 3]; 2] = [[1.0, 2.0, 0.0], [3.0, 4.0, 5.0]];
pub fn entry(n: usize, k: usize) -> f64 { match ROWS.get(n) { Some(row) => row.get(k).copied().unwrap_or(0.0), None => 0.0 } }
pub fn first() -> &'static [f64] { &ROWS[0] }
"""
STANDING_RATTLE = """
const ROWS: [[Real; 3]; 2] = [[1.0, 2.0, 0.0], [3.0, 4.0, 5.0]];
#[total]
pub fn entry(n: usize, k: usize) -> Real { match ROWS.get(n) { Some(row) => row.get(k).copied().unwrap_or(0.0), None => 0.0 } }
#[total]
pub fn first() -> &'static [Real] { &ROWS[0] }
"""
STANDING = Unit(
    name="kept",
    generic=True,
    rust={"kept": "crates/scx-num/src/kept.rs"},
    rattle={"lib": "proofs/kept/src/lib.rt"},
    functions={("lib", "entry"): "kept", ("lib", "first"): "kept"},
    consts={("lib", "ROWS"): "kept"},
    imports={"kept": {}},
    fixed={},
    heads={"lib": "use core::num::MaybeNan; type Real = MaybeNan<f64>;"},
    complete=("kept",),
    text={"kept": STANDING_RUST, "lib": "use core::num::MaybeNan;\ntype Real = MaybeNan<f64>;\n" + STANDING_RATTLE},
)
_STATIC, _FIRST = "static ROWS: [[f64; 3]; 2]", "{ &ROWS[0] }"
STANDING_FINE = (
    (235, "kept", ("static ROWS", "const ROWS")),
    (235, "*", ("[3.0, 4.0, 5.0]", "[3.0, 4.0, 6.0]")),
    (235, "*", ("&ROWS[0]", "&ROWS[1]")),
)
STANDING_WRONG = (
    (235, "kept", _STATIC, "static mut ROWS: [[f64; 3]; 2]", "an item that no rule covers"),
    (235, "kept", _STATIC, "pub static ROWS: [[f64; 3]; 2]", "an item that no rule covers"),  # Another file could use the address.
    (235, "kept", _STATIC, "pub(crate) static ROWS: [[f64; 3]; 2]", "an item that no rule covers"),
    (235, "kept", _STATIC, "#[no_mangle] static ROWS: [[f64; 3]; 2]", "an item that no rule covers"),
    (235, "kept", _STATIC, '#[link_section = "a"] static ROWS: [[f64; 3]; 2]', "an item that no rule covers"),
    (235, "kept", _STATIC, "static ROWS: Cell<[[f64; 3]; 2]>", "an item that no rule covers"),
    (235, "kept", _STATIC, "static ROWS: [AtomicU64; 2]", "an item that no rule covers"),
    (235, "kept", _STATIC, "static ROWS: OnceLock<[[f64; 3]; 2]>", "an item that no rule covers"),
    (235, "kept", _STATIC, "static ROWS: &[[f64; 3]; 2]", "an item that no rule covers"),
    (235, "kept", _STATIC, "static ROWS: [[f32; 3]; 2]", "an item that no rule covers"),
    (235, "kept", _FIRST, "{ if core::ptr::eq(&ROWS[0], &ROWS[1]) { &ROWS[1] } else { &ROWS[0] } }", "an item that no rule covers"),
    (235, "kept", _FIRST, "{ let _ = core::ptr::addr_of!(ROWS); &ROWS[0] }", "an item that no rule covers"),
    (235, "kept", _FIRST, "{ let _ = &ROWS[0] as *const [f64; 3]; &ROWS[0] }", "an item that no rule covers"),
    (235, "kept", _FIRST, "{ let _ = ROWS.as_ptr(); &ROWS[0] }", "an item that no rule covers"),
    (235, "*", "{ &ROWS[0] }", "{ let rows = &ROWS; &rows[0] }", "an item that no rule covers"),  # `rows` could go to a test of its address.
    (235, "kept", "[3.0, 4.0, 5.0]", "[3.0, 4.0, 6.0]", "the constants are not"),
    (235, "lib", "[3.0, 4.0, 5.0]", "[3.0, 4.0, 6.0]", "the constants are not"),
    (235, "kept", "&ROWS[0]", "&ROWS[1]", "the bodies"),
    (235, "lib", "const ROWS", "static ROWS", "an item that no rule covers"),
    (235, "kept", "static ROWS", "static MORE: f64 = 0.0; static ROWS", "an item that no rule covers: static MORE"),  # A second item in one text.
    (235, "lib", "const ROWS", "const MORE: Real = 0.0; const ROWS", "MORE"),
)


CAPITAL_RUST = """
const K2: f64 = 2.0;
pub struct D1<T> { pub v: T, pub d: T }
pub fn twice(a: D1<f64>) -> D1<f64> { D1 { v: a.v * K2, d: a.d * K2 } }
"""
CAPITAL_RATTLE = """
const K2: Real = 2.0;
pub struct D1<T> { pub v: T, pub d: T }
#[total]
pub fn twice(a: D1<Real>) -> D1<Real> { D1 { v: a.v * K2, d: a.d * K2 } }
"""
CAPITAL = Unit(
    name="capital",
    generic=True,
    rust={"dual": "crates/scx-num/src/dual.rs"},
    rattle={"lib": "proofs/capital/src/lib.rt"},
    functions={("lib", "twice"): "dual"},
    consts={("lib", "K2"): "dual"},
    structs={("lib", "D1"): "dual"},
    imports={"dual": {}},
    fixed={},
    heads={"lib": "use core::num::MaybeNan; type Real = MaybeNan<f64>;"},
    complete=("dual",),
    text={"dual": CAPITAL_RUST, "lib": "use core::num::MaybeNan;\ntype Real = MaybeNan<f64>;\n" + CAPITAL_RATTLE},
)
CAPITAL_FINE = (
    (236, "dual", ("a.v * K2", "a.v * 2.0")),  # `K2` is a constant, and its value is compared.
    (236, "*", ("{ D1 { v: a.v * K2, d: a.d * K2 } }", "{ let b = D1 { v: a.v, d: a.d }; D1 { v: b.v * K2, d: b.d * K2 } }")),
)
CAPITAL_WRONG = (
    (236, "dual", "a.v * K2", "a.v * 3.0", "twice (dual): the bodies"),
    (236, "lib", "const K2: Real = 2.0", "const K2: Real = 3.0", "K2"),
    (236, "dual", "{ D1 { v", "{ D2 { v", "D2"),  # No `struct` and no constant has this name.
    (236, "dual", "pub struct D1", "pub struct D2<T> { pub v: T, pub d: T } pub struct D1", "struct D2"),
    (236, "dual", "{ D1 { v: a.v * K2, d: a.d * K2 } }", "{ D1 { v: a.v * K2, d: a.d * D1 } }", "twice (dual): the bodies"),
    (236, "dual", "const K2", "const D1: f64 = 1.0; const K2", "D1"),  # The name can be the constant or the `struct`.
    (236, "lib", "const K2", "const D1: Real = 1.0; const K2", "D1"),
)
TAKEN_RUST = """
pub fn merge<T: Copy>(out: &mut Vec<(usize, T)>, more: Vec<(usize, T)>, mut compared: impl FnMut()) {
    let room = Vec::with_capacity(more.len());
    let mut had = std::mem::replace(out, room).into_iter().peekable();
    let mut next = |on: &dyn Fn(usize) -> bool| {
        compared();
        had.next_if(|&(span, _)| on(span))
    };
    for (span, u) in more {
        while let Some(before) = next(&|on| on < span) { out.push(before); }
        while let Some((_, x)) = next(&|on| on == span) { out.push((span, x)); }
        out.push((span, u));
    }
    out.extend(had);
}
"""
TAKEN_RATTLE = """
#[total]
pub fn merge<T: Copy>(out: &mut Vec<(usize, T)>, more: Vec<(usize, T)>, mut compared: impl FnMut() + Unconditional + Drop) {
    let room = Vec::with_capacity(more.len());
    let mut had = std::mem::replace(out, room).into_iter().peekable();
    for (span, u) in more {
        while let Some(before) = next(&mut had, &mut compared, |on| on < span) { out.push(before); }
        while let Some((_, x)) = next(&mut had, &mut compared, |on| on == span) { out.push((span, x)); }
        out.push((span, u));
    }
    out.extend(had);
}
#[total]
fn next<T: Copy, C: FnMut() + Unconditional + Drop, F: Fn(usize) -> bool + Unconditional + Drop>(
    had: &mut Peekable<IntoIter<(usize, T)>>, compared: &mut C, on: F,
) -> Option<(usize, T)> {
    compared();
    had.next_if(|&(span, _)| on(span))
}
"""
TAKEN_HEAD = "fn next<T: Copy, C: FnMut(), F: Fn(usize) -> bool>(had: &mut Peekable<IntoIter<(usize, T)>>, compared: &mut C, on: F) -> Option<(usize, T)>"
TAKEN = Unit(
    name="taken",
    generic=True,
    rust={"over": "crates/scx-nurbs-surface/src/over.rs"},
    rattle={"lib": "proofs/taken/src/lib.rt"},
    functions={("lib", "merge"): "over", ("lib", "next"): "over"},
    lifted={("over", "merge", "next"): TAKEN_HEAD},
    imports={"over": {}},
    fixed={},
    heads={"lib": "use std::iter::Peekable; use std::marker::Unconditional; use std::vec::IntoIter;"},
    text={"over": TAKEN_RUST, "lib": "use std::iter::Peekable;\nuse std::marker::Unconditional;\nuse std::vec::IntoIter;\n" + TAKEN_RATTLE},
)
TAKEN_FINE = (
    (237, "*", ("on < span", "on <= span")),
    (237, "*", ("compared();", "compared(); compared();")),
    (237, "*", (".into_iter().peekable();", ".into_iter().peekable(); had.peek();")),  # A use before the closure.
    (237, "*", ("out.extend(had);", "had.peek(); out.extend(had);")),  # And after its last call.
)
TAKEN_WRONG = (
    (237, "lib", "on < span", "on <= span", "merge (over): the bodies"),
    (237, "lib", "compared();", "", "next (over): the bodies"),
    (237, "over", "compared();", "", "a first parameter is not a value that it reads"),
    (237, "over", "|&(span, _)| on(span)", "|&(span, _)| !on(span)", "next (over): the bodies"),
    (237, "lib", "next(&mut had, &mut compared, |on| on < span)", "next(&mut compared, &mut had, |on| on < span)", "merge (over): the bodies"),
    (237, "lib", "next(&mut had, &mut compared, |on| on < span)", "next(&mut more, &mut compared, |on| on < span)", "merge (over): the bodies"),
    (237, "over", "let mut next", "let next", "it is not `let mut`"),
    (237, "over", "had.next_if(|&(span, _)| on(span))", "had.next()", "next_if"),
    (237, "over", "had.next_if(|&(span, _)| on(span))", "had = more.into_iter().peekable(); had.next_if(|&(span, _)| on(span))", "next_if"),
    (237, "over", "compared();", "let c = &mut compared; compared();", "it does not only call `compared`"),
    (237, "over", "for (span, u) in more {", "for (span, u) in more { had.peek();", "uses a value that it changes"),
    (237, "over", "for (span, u) in more {", "had.peek(); for (span, u) in more {", "uses a value that it changes"),
    (237, "over", "out.push((span, u));", "compared(); out.push((span, u));", "uses a value that it changes"),
    (237, "over", "for (span, u) in more {", "let mut had = Vec::new().into_iter().peekable(); for (span, u) in more {", "`had` has more than one binding"),
    (237, "over", "for (span, u) in more {", "let compared = || (); for (span, u) in more {", "`compared` has more than one binding"),
    (237, "over", ".into_iter().peekable();", ".into_iter().skip(1).peekable();", "is not a list that it takes from the front"),
    (237, "over", "std::mem::replace(out, room)", "std::mem::replace(room, out)", "the type of `had`"),
    (237, "over", "std::mem::replace(out, room)", "std::mem::replace(out, 1)", "the list of `had` is not known"),
    (237, "over", "let mut had = std::mem::replace(out, room).into_iter().peekable();", "{ let mut had = std::mem::replace(out, room).into_iter().peekable(); }", "is not a list that it takes from the front"),
    (237, "over", "let room = Vec::with_capacity(more.len());", "let room = Vec::with_capacity(more.len()); let out = &mut vec![(1, 2)];", "the list of `had` is not known"),
    (237, "over", "out: &mut Vec<(usize, T)>", "out: &mut Vec<(u32, T)>", "the type of `had`"),
    (237, "over", "mut compared: impl FnMut()", "mut compared: impl FnMut() -> bool", "`compared` is not a list"),
    (237, "over", "for (span, u) in more {", "let far = more.next(); for (span, u) in more {", "it has a use that is not a call"),
    (237, "lib", "use std::vec::IntoIter;", "use core::array::IntoIter;", "`IntoIter` is nothing in Rust"),
    (237, "lib", "use std::iter::Peekable;", "use std::iter::Fuse as Peekable;", "Peekable"),
    (237, "over", "on: &dyn Fn(usize) -> bool", "on: &dyn Fn(u32) -> bool", "the type of `on`"),
)


def lent_heads():
    """The head of the closure in `units.py` is not one that rule 237 has: the answer for each text."""
    made = (
        ("compared: &mut C", "compared: &mut C, more: Vec<(usize, T)>", "compared();", "compared(); more.len();", "not each first parameter is a value that it changes"),
        (TAKEN_HEAD, TAKEN_HEAD.replace(" C: FnMut(),", "").replace("&mut C", "&mut impl Fn()"), "mut compared: impl FnMut()", "mut compared: impl Fn()", "it does not only call `compared`"),
        ("compared: &mut C", "compared: C", "", "", "the head has a first parameter that `outer` does not have with that type"),
        ("had: &mut Peekable<IntoIter<(usize, T)>>", "had: &mut IntoIter<(usize, T)>", "", "", "the type of `had` is not that of the items of `out`"),
        ("had: &mut Peekable<IntoIter<(usize, T)>>, compared: &mut C", "compared: &mut C", "", "", "it reads had"),
        (") -> Option<(usize, T)>", ") -> Option<(u32, T)>", "", "", "next (over)"),
    )
    good = []
    for head, other, old, new, why in made:
        assert TAKEN_HEAD.count(head) == 1 and (not old or TAKEN_RUST.count(old) == 1)
        try:
            compare(dataclasses.replace(TAKEN.changed("over", TAKEN_RUST.replace(old, new) if old else TAKEN_RUST), lifted={("over", "merge", "next"): TAKEN_HEAD.replace(head, other)}))
            good.append(False)
        except Differs as e:
            good.append(why in str(e))
    return good


# The changes that the self-test makes: it leaves out a change only if the change has no effect.
UNMOVED_RUST = """
const OP: &str = "unmoved";
const SMALL: f64 = 277.0 / 14336.0;
const LIMIT: f64 = 3.0;
pub(crate) struct Part { pub(crate) low: f64, pub(crate) high: f64 }
pub trait Rated { fn rated(&self) -> f64; }
pub fn highest(v: impl IntoIterator<Item = f64>) -> f64 { let mut n = 0.0; for x in v { n = x.max(n); } n }
pub fn owed(v: &[f64; 2]) -> f64 { let mut debt = [0.0; 2]; for (total, more) in debt.iter_mut().zip(v) { *total += more; } debt[0] * SMALL + LIMIT }
pub fn pairs(v: &[f64; 2]) -> usize { let mut out: Vec<[f64; 2]> = Vec::with_capacity(1); out.push([v[1], v[0]]); out.len() }
pub fn part(low: f64) -> Part { Part { low, high: low + 1.0, } }
"""
UNMOVED_RATTLE = """use core::num::MaybeNan; type Real = MaybeNan<f64>;
const OP: &'static str = "unmoved";
const C277: Real = 277.0;
const C14336: Real = 14336.0;
const SMALL: Real = C277 / C14336;
const LIMIT: Real = 3.0;
#[derive(Drop)]
pub(crate) struct Part { pub(crate) low: Real, pub(crate) high: Real }
pub trait Rated<level m> { ghost says: { Self → Type m }; fn rated(&self) -> Real; }
#[total]
pub fn highest(v: [Real; 2]) -> Real { let mut n: Real = 0.0; for x in v { n = x.max(n); } n }
#[total]
pub fn owed(v: &[Real; 2]) -> Real { let mut debt: [Real; 2] = [0.0; 2]; for (total, more) in debt.iter_mut().zip(v) { *total += *more; } debt[0] * SMALL + LIMIT }
#[total]
pub fn pairs(v: &[Real; 2]) -> usize { let mut out: Vec<[Real; 2]> = Vec::with_capacity(1); out.push([v[1], v[0]]); out.len() }
#[total]
pub fn part(low: Real) -> Part { Part { low, high: low + 1.0, } }
"""
UNMOVED = Unit(
    name="unmoved",
    imports={},
    fixed={},
    generic=True,
    rust={"unmoved": "crates/scx-algo/src/unmoved.rs"},
    rattle={"lib": "proofs/unmoved/src/lib.rt"},
    functions={("lib", n): "unmoved" for n in ("highest", "owed", "pairs", "part")},
    consts={("lib", "OP"): "unmoved"},
    structs={("lib", "Part"): "unmoved"},
    traits={("lib", "Rated"): ("unmoved", ("rated",), ())},
    heads={"lib": "use core::num::MaybeNan; type Real = MaybeNan<f64>;"},
    text={"unmoved": UNMOVED_RUST, "lib": UNMOVED_RATTLE},
)


def unmoved():
    """The self-test refuses each change that it makes, and it leaves out only the changes without an effect: the answer for each change."""
    global LINKED, CONSTS, STRUCTS
    before = LINKED, CONSTS, STRUCTS
    LINKED, CONSTS, STRUCTS = LINKED | linked([UNMOVED]), CONSTS | linked_consts([UNMOVED]), STRUCTS | {"Part"}
    ALL.append(UNMOVED)
    try:
        return of_changes()
    finally:
        ALL.remove(UNMOVED)
        LINKED, CONSTS, STRUCTS = before


def of_changes():
    used = compare(UNMOVED)
    every = list(changes(UNMOVED, used))
    good = [refused(UNMOVED, used, (0, x)) is None for x in every]
    lines = {f: x.split("\n") for f, x in UNMOVED.text.items()}

    def made(text, what):
        """Is `what` a change of the line that has `text`?"""
        return any(w.endswith(f": {what}") and text in lines[f][int(w.split(":")[1]) - 1] for f, w, *_ in every)

    out = [
        ("pub(crate) low: Real", "`crate` -> `other`"),
        ("pub(crate) low: f64", "`crate` -> ``"),
        ("&'static str", "`'static` -> ``"),
        ("trait Rated<level m>", "`m` -> `other`"),
        ("highest(v: [Real; 2])", "`2` -> `3`"),
        ("Part { low, high: low + 1.0, }", "`,` -> `;`"),
    ]
    still = [
        ("pub(crate) low: Real", "`low` -> `other`"),
        ("pub(crate) low: Real", "`Real` -> `other`"),
        ("&'static str", "`str` -> `other`"),
        ("trait Rated<level m>", "`rated` -> `other`"),
        ("highest(v: [Real; 2])", "`Real` -> `other`"),
        ("owed(v: &[Real; 2])", "`2` -> `3`"),
        ("*total += *more;", "`*` -> `/`"),
        ("*total += *more;", "`more` -> `other`"),
        ("Part { low, high: low + 1.0, }", "`,` -> ``"),
        ("LIMIT: Real", "`3.0` -> `3.0000000000000004`"),
        ("out: Vec<[Real; 2]>", "`2` -> `3`"),  # rule 109: the length of the items of an empty list.
    ]
    good += [not made(*x) for x in out] + [made(*x) for x in still]
    stars = [w for f, w, *_ in every if w.endswith(": `*` -> ``") and "*total += *more;" in lines[f][int(w.split(":")[1]) - 1]]
    commas = [w for f, w, *_ in every if w.endswith(": `,` -> ``") and "high: low + 1.0, }" in lines[f][int(w.split(":")[1]) - 1]]
    good += [len(stars) == 2, len(commas) == 2]  # Not the `*` of `*more`, and not the last comma of the two texts.

    def bits(old, new, name, unit=UNMOVED):
        assert unit.text["lib"].count(old) == 1
        return same_bits(unit, unit.changed("lib", unit.text["lib"].replace(old, new)), "lib", name)

    more = UNMOVED.changed("lib", UNMOVED_RATTLE.replace("* SMALL + LIMIT", "* SMALL + LIMIT * C14336"))
    good += [
        bits("= 14336.0", "= 14336.000000000002", "C14336"),  # The quotient has the same bits.
        not bits("= 277.0", "= 277.00000000000006", "C277"),  # It has not.
        not bits("= 14336.0", "= 28672.0", "C14336"),
        not bits("= 3.0", "= 3.0000000000000004", "LIMIT"),  # A function uses it.
        not bits("= 14336.0", "= 14336.000000000002", "C14336", more),
        differs(UNMOVED.changed("lib", UNMOVED_RATTLE.replace("= 277.0", "= 277.00000000000006")), "", ()),
        differs(UNMOVED.changed("lib", UNMOVED_RATTLE.replace("= 14336.0", "= 28672.0")), "", ()),
        not differs(UNMOVED.changed("lib", UNMOVED_RATTLE.replace("= 14336.0", "= 14336.000000000002")), "", ()),
    ]
    return good


SQUARED_RUST = """
use scx_num::binomial::binomials;
pub struct Grid { n: usize, c: Vec<f64> }
impl Grid {
    fn held(&self) -> Option<[f64; 4]> { if self.n != 4 { return None; } let b = binomials(3); let mut out = [0.0; 4]; for ((slot, &x), &y) in out.iter_mut().zip(self.c.iter()).zip(b) { *slot = x * y; } Some(out) }
    pub fn times(&self, other: &Self) -> Option<f64> { if let Some(a) = self.held() { let b = if core::ptr::eq(self, other) { Some(a) } else { other.held() }; if let Some(b) = b { return Some(a[0] * b[0]); } } None }
}
fn fewer(n: usize) -> usize { n / 2 }
"""
SQUARED_RATTLE = """
pub struct Grid { n: usize, c: Vec<Real> }
impl Grid {
    #[total]
    fn held(&self) -> Option<[Real; 4]> { if self.n != 4 { return None; } let b = binomials(3); let mut out = [0.0; 4]; for ((slot, &x), &y) in out.iter_mut().zip(self.c.iter()).zip(b) { *slot = x * y; } Some(out) }
    #[total]
    pub fn times(&self, other: &Self) -> Option<Real> { if let Some(a) = self.held() { let b = other.held(); if let Some(b) = b { return Some(a[0] * b[0]); } } None }
}
#[total]
fn fewer(n: usize) -> usize { n / 2 }
"""
_SQUARED_USES = "use core::num::MaybeNan; use binomial::binomials; type Real = MaybeNan<f64>;"
SQUARED = Unit(
    name="squared",
    generic=True,
    rust={"squared": "crates/scx-algo/src/squared.rs"},
    rattle={"lib": "proofs/squared/src/lib.rt"},
    functions={("lib", n): "squared" for n in ("Grid::held", "Grid::times", "fewer")},
    structs={("lib", "Grid"): "squared"},
    imports={},
    fixed={},
    heads={"lib": _SQUARED_USES + " impl Grid {}"},
    text={"squared": SQUARED_RUST, "lib": _SQUARED_USES + SQUARED_RATTLE},
)
SQUARED_FINE = ((144, "*", ("binomials(3)", "binomials(4)")),)
SQUARED_WRONG = (
    (144, "*", "binomials(3);", "binomials(self.n);", "Grid::times (squared): the bodies"),  # Not a literal.
    (144, "*", "binomials(3);", "binomials(3); let _ = fewer(3);", "Grid::times (squared): the bodies"),  # `ONLY_ITS_NUMBER` does not have it.
    (144, "squared", "use scx_num::binomial::binomials;", "fn binomials(n: usize) -> &'static [f64] { &[] }", "Grid::times (squared): the bodies"),
    (144, "squared", "use scx_num::binomial::binomials;", "use scx_num::other::binomials;", "Grid::times (squared): the bodies"),
    (144, "*", "let b = binomials(3);", "let binomials = |n: usize| [1.0; 4]; let b = binomials(3);", "Grid::times (squared): the bodies"),
    (144, "squared", "binomials(3)", "binomials(4)", "Grid::held (squared): the bodies"),
)


def by_no_unit():
    """Without the unit that compares `binomials`, the rule 144 does not permit its call: two texts, with and without the unit."""
    global LINKED, CONSTS, ENUMS, STRUCTS
    before, real, found = (LINKED, CONSTS, ENUMS, STRUCTS), [*ALL], []
    LINKED, STRUCTS = LINKED | linked([SQUARED]), STRUCTS | {"Grid"}  # `LINKED` stays, so that only the rule 144 can see the change.
    try:
        for some in (real, [u for u in real if u.name != "binomial"], [dataclasses.replace(u, different={("lib", "binomials"): ("binomial", "")}) if u.name == "binomial" else u for u in real]):
            ALL[:] = [*some, SQUARED]
            try:
                compare(SQUARED)
                found.append("")
            except Differs as e:
                found.append(str(e))
    finally:
        ALL[:] = real
        LINKED, CONSTS, ENUMS, STRUCTS = before
    return ["Grid::times (squared): the bodies" in x for x in found] == [False, True, True] and not found[0]


def examples():
    every = (
        ("22 to 34", EXAMPLE, FINE, WRONG),
        ("35 to 46", CLOSED, CLOSED_FINE, CLOSED_WRONG),
        ("47", SHAPES, SHAPES_FINE, SHAPES_WRONG),
        ("30 to 57", BODIES, BODIES_FINE, BODIES_WRONG),
        ("58 to 63", CRATES, CRATES_FINE, CRATES_WRONG),
        ("64 to 75", PATHS, PATHS_FINE, PATHS_WRONG),
        ("76 to 111", LATER, LATER_FINE, LATER_WRONG),
        ("112 to 115", NEXT, NEXT_FINE, NEXT_WRONG),
        ("116 to 118", MADE, MADE_FINE, MADE_WRONG),
        ("119, and of `different`", KNOWN, KNOWN_FINE, KNOWN_WRONG),
        ("126 and 127", SUMS, SUMS_FINE, SUMS_WRONG),
        ("128 and 130", ROOTS, ROOTS_FINE, ROOTS_WRONG),
        ("57, 81, and 131 to 135", SPELT, SPELT_FINE, SPELT_WRONG),
        ("136 and 137", SIZED, SIZED_FINE, SIZED_WRONG),
        ("64, and 138 to 143", PLACED, PLACED_FINE, PLACED_WRONG),
        ("144 to 149", SPARED, SPARED_FINE, SPARED_WRONG),
        ("150 to 155", LOANED, LOANED_FINE, LOANED_WRONG),
        ("156 to 162", TAKING, TAKING_FINE, TAKING_WRONG),
        ("163 to 166", RANGED, RANGED_FINE, RANGED_WRONG),
        ("167 to 177", STEPPED, STEPPED_FINE, STEPPED_WRONG),
        ("178 to 182", SEARCHED, SEARCHED_FINE, SEARCHED_WRONG),
        ("183 to 191", STARTED, STARTED_FINE, STARTED_WRONG),
        ("169, 192 to 198, and 207 to 209", JOINED, JOINED_FINE, JOINED_WRONG),
        ("86, and 200 to 206", LIMITED, LIMITED_FINE, LIMITED_WRONG),
        ("210 to 212", SUMMED, SUMMED_FINE, SUMMED_WRONG),
        ("213", NESTED, NESTED_FINE, NESTED_WRONG),
        ("215", MET, MET_FINE, MET_WRONG),
        ("216, and of a parameter with the name of a module", RESTED, RESTED_FINE, RESTED_WRONG),
        ("230", GATHERED, GATHERED_FINE, GATHERED_WRONG),
        ("231", IN_PAIRS, IN_PAIRS_FINE, IN_PAIRS_WRONG),
        ("235", STANDING, STANDING_FINE, STANDING_WRONG),
        ("236", CAPITAL, CAPITAL_FINE, CAPITAL_WRONG),
        ("237", TAKEN, TAKEN_FINE, TAKEN_WRONG),
        ("144, with a function of `ONLY_ITS_NUMBER`", SQUARED, SQUARED_FINE, SQUARED_WRONG),
    )
    methods_ = [no_method(PATHS, "Out", "all"), not no_method(PATHS, "Out", "clone"), not no_method(PATHS, "Two", "all")]
    methods_ += [PATHS_RATTLE.count(a) == 1 and not no_method(PATHS.changed("lib", PATHS_RATTLE.replace(a, b)), "Out", "all") for a, b in PATHS_METHODS]
    print(f"self-test of the rule 67: {len(methods_)} questions, {methods_.count(False)} errors")
    ours = []
    for text in ("{ x.weight() }", "{ Elem::weight(x) }", "{ x.size() }"):  # Only Rattle has `weight`, and `helpers` names it.
        try:
            methods(LATER, toks(text), "later", "tall")
            ours.append("")
        except Differs as e:
            ours.append(str(e))
    methods_ += [["`<Count as Elem>::weight`" in x for x in ours] == [True, True, False]]
    print(f"self-test of a call of a function of `helpers`: 3 texts, {methods_[-1:].count(False)} errors")
    methods_ += shown_calls()
    print(f"self-test of the calls that a text shows: 9 texts, {methods_[-9:].count(False)} errors")
    methods_ += not_called()
    print(f"self-test of `NOT_CALLED`: 4 texts, {methods_[-4:].count(False)} errors")
    methods_ += tests_cut()
    print(f"self-test of the parts of `#[cfg(test)]`: {len(UNTESTED)} texts, {methods_[-len(UNTESTED):].count(False)} errors")
    methods_ += sorts()
    print(f"self-test of the text of `sort_floats`: 9 texts, {methods_[-9:].count(False)} errors")
    methods_ += read_as_loops()
    print(f"self-test of the texts that rule 147 reads as a loop: {len(COLLECTED)} texts, {methods_[-len(COLLECTED):].count(False)} errors")
    methods_ += (numbers := read_as_numbers())
    print(f"self-test of the closures that rule 198 reads with a number: {len(numbers)} texts, {numbers.count(False)} errors")
    methods_ += in_pairs()
    print(f"self-test of the text of `sort_pairs`: 10 texts, {methods_[-10:].count(False)} errors")
    methods_ += (laws := of_laws())
    print(f"self-test of `no_overflow`: {len(laws)} questions, {laws.count(False)} errors")
    methods_ += of_units()
    print(f"self-test of the texts in `units.py` for the rules 184 to 189: 4 questions, {methods_[-4:].count(False)} errors")
    methods_ += (heads := lent_heads())
    print(f"self-test of the heads of rule 237: {len(heads)} texts, {heads.count(False)} errors")
    methods_ += (same := unmoved())
    print(f"self-test of the changes of the self-test: {len(same)} questions, {same.count(False)} errors")
    methods_ += only_known()
    print(f"self-test of `replaced/known.py`: 14 texts, {methods_[-14:].count(False)} errors")
    seen = modules_seen({f"crates/{p}.rs": x for p, x in SEEN.items()})
    methods_ += [sorted(q[7:-3] for q in seen[f"crates/{p}.rs"]) == sorted(want) for p, want in SEES.items()]
    print(f"self-test of the modules that a file sees: {len(SEES)} files, {methods_[-len(SEES):].count(False)} errors")
    methods_ += [is_read(text, generic) == fine for text, fine in UNNAMED for generic in (False, True)]
    print(f"self-test of the rule 199: {2 * len(UNNAMED)} texts, {methods_[-2 * len(UNNAMED):].count(False)} errors")
    methods_ += [by_no_unit()]
    print(f"self-test of a function that no unit compares: 3 sets of units, {methods_[-1:].count(False)} errors")
    methods_ += [is_ordered(cargo) == fine for cargo, fine in ORDERS]
    print(f"self-test of the order of the crates: {len(ORDERS)} texts, {methods_[-len(ORDERS):].count(False)} errors")
    return all([*(example(*x) for x in every), *methods_])


def example(rules, unit, fine, wrong):
    """The texts of `unit` agree, also after each change of `fine`, and not after one of `wrong`."""
    global LINKED, CONSTS, ENUMS, STRUCTS
    before = LINKED, CONSTS, ENUMS, STRUCTS
    CONSTS = CONSTS | linked_consts([unit])
    LINKED, ENUMS, STRUCTS = LINKED | linked([unit]), ENUMS | linked_enums([unit]), STRUCTS | {n for _, n in unit.structs}
    real = [*ALL]  # The texts of the other units are not there.
    ALL[:] = [*(dataclasses.replace(u, different={}) for u in real), unit]
    bad = []

    def result(rule, file, *pairs):
        made = unit
        every = [f for f in unit.text if file in ("*", "**") and pairs[0][0] in unit.text[f]]  # `*`: the same change in the two languages. `**`: at each place there.
        if file in ("*", "**") and len(every) != 2:
            bad.append(f"rule {rule}: `{pairs[0][0]}` is not in two texts of the example")
        for f in every or (file,):
            text = unit.text[f]
            for old, new in pairs:
                if text.count(old) != 1 and not (file == "**" and old in text):
                    bad.append(f"rule {rule}: `{old}` is in the example {text.count(old)} times")
                text = text.replace(old, new)
            made = made.changed(f, text)
        try:
            for f, names in made.macros.items():  # `load` does this with the files.
                made = made.changed(f, expanded(made.text[f], tuple(names), made.text.__getitem__))
            compare(made)
        except Differs as e:
            return str(e)
        return ""

    try:
        for rule, file, *pairs in ((0, "lib"), *fine):
            why = result(rule, file, *pairs)
            if why:
                bad.append(f"rule {rule}: refused, with {pairs}: {why}")
        for rule, file, old, new, reason in wrong:
            why = result(rule, file, (old, new))
            if reason not in why:
                bad.append(f"rule {rule}: `{old}` -> `{new}`: {'refused for another reason: ' + why if why else 'NOT refused'}")
    finally:
        ALL[:] = real
        LINKED, CONSTS, ENUMS, STRUCTS = before
    print(f"self-test of the rules {rules}: {1 + len(fine)} texts that must pass, {len(wrong)} that must not, {len(bad)} errors")
    for x in bad:
        print(f"  {x}")
    return not bad


def self_test(unit):
    unit = lifted(unit)
    used = compare(unit)
    alone = [n for n in sorted({name for *_, name, _ in changes(unit, used)}) if differs(unit, n, used)]
    if alone:  # Else the short check refuses each change of the item for a reason that is not the change.
        print(f"self-test of {unit.name}: the short check refuses the text without a change: {', '.join(alone)}")
        return False
    every = enumerate(changes(unit, used))
    with multiprocessing.Pool(min(8, len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1)) as pool:
        got = list(pool.imap(functools.partial(refused, unit, used), every, chunksize=50))
    count, kept = len(got), [what for what in got if what]
    print(f"self-test of {unit.name}: {count} changes, {count - len(kept)} refused")
    for k in kept:
        print(f"  NOT refused: {k}")
    return not kept


def main():
    ap = argparse.ArgumentParser(description="Compares functions of fmath with their proved copies in Rattle.")
    ap.add_argument("--self-test", nargs="*", metavar="UNIT", help="change each compared token and look for a refusal")
    ap.add_argument("--scx", type=pathlib.Path, default=ROOT, metavar="DIR", help="an SCX checkout")
    ap.add_argument("--part", choices=sorted(PARTS), help="compare only the functions that one SCX change brings")
    a = ap.parse_args()
    try:
        units = [u.load(a.scx) for u in (PARTS[a.part] if a.part else UNITS)]
    except OSError as e:
        print(f"compare: {e}", file=sys.stderr)
        return 2
    unknown = set(a.self_test or ()) - {u.name for u in units}
    if unknown:
        ap.error(f"no unit {', '.join(sorted(unknown))}")
    good, agreed = True, []
    try:
        modules_of({p for u in units for p in (*u.rust.values(), *u.plain.values())}, a.scx)
    except Differs as e:
        print(f"the modules of the Rust files:\n{e}")
        good = False
    try:
        count = links(ROOT / "proofs")
        print(f"links: the contracts of {count} copies of `two_prod_err` and `two_prod` agree.")
    except (Differs, OSError) as e:
        print(f"links: the contracts do not agree:\n{e}")
        good = False
    for u in units:
        try:
            used = compare(u)
        except Differs as e:
            print(f"{u.name}: the Rust and the Rattle text do not agree:\n{e}")
            good = False
            continue
        agreed.append(u.name)
        constants = len({n for f, n in used if f in u.rust}) + len(u.consts)
        apart = [f"{len(x)} more {n}" for n, x in (("functions", u.different), ("types, traits, `impl` blocks and constants", u.unlike)) if x]
        more = f" No rule accepts {' and '.join(apart)}: see `Not proved`." if apart else ""
        if u.no_overflow:
            more += f" In {len(u.no_overflow)} functions, they agree only if no sum overflows: see `Not proved`."
        print(f"{u.name}: the texts agree: {len(u.functions)} functions, {constants} constants, {len(u.tables)} tables.{more}")
    if not good and not (a.self_test and set(a.self_test) <= set(agreed)):  # A named unit that agrees can have its self-test.
        return 1
    print("Not proved:")
    for n in (n for u in units if u.name in agreed for n in (*u.not_proved, *gaps(u))):
        print(f"  - {n}")
    if not has_algo(a.scx) and any(p.startswith("crates/scx-algo/") for u in units for p in u.rust.values()):
        print(f"Not compared: `{ALGO}`, which is not in this repository. `--scx DIR` also reads that file.")
    if a.self_test is None:
        return 0
    return 0 if all([good, examples(), *(self_test(u) for u in units if not a.self_test or u.name in a.self_test)]) else 1


if __name__ == "__main__":
    sys.exit(main())
