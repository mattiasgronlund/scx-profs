# Functions that stand for functions of Rust

`core` of Rattle does not have each function of `f64`, for example `is_finite` and `next_up`. A Rattle file then has its
own function with that name. `compare.py` sees the same name in the two texts, and cannot see that the two functions do
the same. The program `check.py` compares their results.

    python3 proofs/replaced/check.py FOLDER

You need Python 3.9 and Rust 1.86 or later. FOLDER is a new folder for the Rust program. The program reads the functions
in the Rattle files that the units name in `rattle_only`. It exits with 1 if:

- a result is not the same as in Rust, and `EXPLAINED` in `known.py` does not have the function and the case;
- `EXPLAINED` has a case with no difference;
- a Rattle file has a text that is not in `REPLACED` in `known.py`, or `REPLACED` has a text that no Rattle file has.

`compare.py` refuses a unit with a function for `f64` whose text is not in `REPLACED` (rule 129). For a new function:

1. Add its text to `REPLACED`.
2. Run `check.py`.
3. If the results are not the same, change the function. Add a case to `EXPLAINED` only if no compared text can see the difference.

The program also compares `eliminate4` and `inverse4` of `proofs/krawczyk` with the text of Rust, because that proof has its own
`iter_mut`, `skip`, `zip` and `enumerate`.

This check is a test with special numbers and random bits. It is not a proof. It does not read the other items of `rattle_only`, for
example a `struct` in place of a closure. A person must read those.
