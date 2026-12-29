# Written for solidcorex. Apache-2.0.
"""The functions for `f64` that only the Rattle texts have, because `core` of Rattle does not have them.

`check.py` compares each one with the function of `f64` in Rust that has the same name. `compare.py` refuses each other text.
After a change here, run `check.py`. The texts have `f64` for `Real` and `Self`, and the value in place of a constant.
"""

REPLACED = (
    "fn is_finite(self) -> bool { self.abs() < f64::INFINITY }",
    "fn is_infinite(self) -> bool { self.abs() == f64::INFINITY }",
    "fn is_normal(self) -> bool { self.abs() < f64::INFINITY && self.abs() >= 2.2250738585072014e-308 }",
    "fn next_up(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) }",
    "fn next_down(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_down()) }",
    "fn next_down(self) -> f64 { -(-self).next_up() }",
    "fn rem_euclid(self, other: f64) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).rem_euclid(f64::from_bits(other.to_bits()))) }",
    "fn signum(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).signum()) }",
    "fn clamp(self, min: f64, max: f64) -> f64 { if self < min { min } else if self > max { max } else { self } }",
    "fn total_cmp(&self, other: &f64) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) }",
)

# The differences that `check.py` must find: the function, and the case.
EXPLAINED = {
    ("clamp", "Rust panics"): "Rust panics when `min <= max` is false, and the text of Rattle gives a value. A person must read each call: `min` and `max`"
    " must be numbers in this order.",
    ("total_cmp", "a NaN with other bits"): "Rust uses the sign and the bits of a NaN. The type `MaybeNan` does not tell them: `to_bits` can give those of"
    " each NaN. With the bits of the argument itself, the two are the same. The contract is for all bits, so what Rust gives is one of the results of the proof.",
}
