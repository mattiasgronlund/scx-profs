// Written for solidcorex. Apache-2.0.
//! The fast paths of `sinh`, `cosh`, `sinh_cosh`, `tanh` and `exp_m1`, from the estimate of `exp`,
//! proved in Rattle (`proofs/fmath_exp`).

use super::dd::pow2;
use super::exp::fast_exp;
use super::hyper::{cosh_rare, exp_m1_rare, sinh_cosh_rare, sinh_rare, tanh_rare};
use super::wave::quotient;
use crate::eft::{fast_two_sum, two_prod_err};

const ZERO: f64 = 0.0;
const ONE: f64 = 1.0;
const TWO: f64 = 2.0;
/// `1 + 129 2^-14`: the factor of the low part in the rounding tests. It allows an error of
/// `127 2^-68` of the result.
const CLEAR: f64 = f64::from_bits(0x3ff0_2040_0000_0000);
/// `2^-27`: for an argument below it in size, the hyperbolic cosine rounds to 1, and the hyperbolic
/// sine and tangent round to the argument.
const TINY: f64 = 7.450_580_596_923_828e-9;
/// `2^-54`: for an argument below it in size, `e^x - 1` rounds to the argument.
const TINIEST: f64 = 5.551_115_123_125_783e-17;
/// Below `1/32` the differences lose too many digits.
const SMALLEST: f64 = 0.03125;
/// The largest argument of the exponential: above it, the slow paths are as fast.
const LARGEST: f64 = 40.0;
/// The powers of two in `e^x` stay between `2^-64` and `2^64` here, so the products with them are
/// exact.
const FEW: i32 = 64;

/// `e^a/2` and `e^-a/2`, each as a pair, for `e^a = (h + l) 2^e`.
#[inline]
fn halves(h: f64, l: f64, e: i32) -> (f64, f64, f64, f64) {
    let up = pow2(e - 1);
    let down = pow2(-1 - e);
    let q = ONE / h;
    let p = q * h;
    let m = q * (((ONE - p) - two_prod_err(q, h, p)) - q * l);
    (h * up, l * up, q * down, m * down)
}

/// `(a + b) + (c + d)` as a pair, for `|a| >= |c|`.
#[inline]
fn joined(a: f64, b: f64, c: f64, d: f64) -> (f64, f64) {
    let (s, t) = fast_two_sum(a, c);
    fast_two_sum(s, t + (b + d))
}

/// The hyperbolic sine, correctly rounded: `(e^a - e^-a)/2` when its rounding test passes, else
/// [`sinh_rare`].
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn sinh(x: f64) -> f64 {
    let a = x.abs();
    if a < TINY {
        return x;
    }
    if SMALLEST <= a
        && a <= LARGEST
        && let Some((h, l, e)) = fast_exp(a, ZERO)
        && e < FEW
    {
        let (ah, al, bh, bl) = halves(h, l, e);
        let (s, t) = joined(ah, al, -bh, -bl);
        if s + t * CLEAR == s {
            return s.copysign(x);
        }
    }
    sinh_rare(x)
}

/// The hyperbolic cosine, correctly rounded, as [`sinh`].
#[inline]
pub(super) fn cosh(x: f64) -> f64 {
    let a = x.abs();
    if a < TINY {
        return ONE;
    }
    if a <= LARGEST
        && let Some((h, l, e)) = fast_exp(a, ZERO)
        && e < FEW
    {
        let (ah, al, bh, bl) = halves(h, l, e);
        let (c, d) = joined(ah, al, bh, bl);
        if c + d * CLEAR == c {
            return c;
        }
    }
    cosh_rare(x)
}

/// The hyperbolic sine and cosine, each as [`sinh`].
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn sinh_cosh(x: f64) -> (f64, f64) {
    let a = x.abs();
    if a < TINY {
        return (x, ONE);
    }
    if SMALLEST <= a
        && a <= LARGEST
        && let Some((h, l, e)) = fast_exp(a, ZERO)
        && e < FEW
    {
        let (ah, al, bh, bl) = halves(h, l, e);
        let (s, t) = joined(ah, al, -bh, -bl);
        let (c, d) = joined(ah, al, bh, bl);
        if s + t * CLEAR == s && c + d * CLEAR == c {
            return (s.copysign(x), c);
        }
    }
    sinh_cosh_rare(x)
}

/// The hyperbolic tangent, correctly rounded: `(e^2a - 1)/(e^2a + 1)`, both parts times `2^-e`,
/// as [`sinh`].
#[inline]
pub(super) fn tanh(x: f64) -> f64 {
    let a = x.abs();
    if a < TINY {
        return x;
    }
    let b = TWO * a;
    if SMALLEST <= a
        && b <= LARGEST
        && let Some((h, l, e)) = fast_exp(b, ZERO)
    {
        let one = pow2(-e);
        let (n, nl) = joined(h, l, -one, ZERO);
        let (d, dl) = joined(h, l, one, ZERO);
        let (q, r) = quotient(n, nl, d, dl);
        if q + r * CLEAR == q {
            return q.copysign(x);
        }
    }
    tanh_rare(x)
}

/// `e^x - 1`, correctly rounded, as [`sinh`].
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn exp_m1(x: f64) -> f64 {
    let a = x.abs();
    if a < TINIEST {
        return x;
    }
    if SMALLEST <= a
        && a <= LARGEST
        && let Some((h, l, e)) = fast_exp(x, ZERO)
        && -FEW < e
        && e < FEW
    {
        let up = pow2(e);
        let (ah, al) = (h * up, l * up);
        let (s, t) = if x > ZERO {
            joined(ah, al, -ONE, ZERO)
        } else {
            joined(-ONE, ZERO, ah, al)
        };
        if s + t * CLEAR == s {
            return s;
        }
    }
    exp_m1_rare(x)
}

#[cfg(test)]
mod tests {
    use super::super::fast_check::{count, hard_cases, log_uniform, ulps, uniform};
    use super::*;
    use crate::hash::Rng;

    /// Each function against its slow path, bit for bit.
    fn run(n: u64) {
        let one = |x: f64| {
            for x in [x, -x] {
                assert_eq!(sinh(x).to_bits(), sinh_rare(x).to_bits(), "sinh({x:e})");
                assert_eq!(cosh(x).to_bits(), cosh_rare(x).to_bits(), "cosh({x:e})");
                assert_eq!(tanh(x).to_bits(), tanh_rare(x).to_bits(), "tanh({x:e})");
                let (a, b) = (exp_m1(x), exp_m1_rare(x));
                assert_eq!(a.to_bits(), b.to_bits(), "exp_m1({x:e})");
                let (s, c) = sinh_cosh(x);
                assert_eq!(s.to_bits(), sinh_rare(x).to_bits(), "sinh_cosh({x:e}).0");
                assert_eq!(c.to_bits(), cosh_rare(x).to_bits(), "sinh_cosh({x:e}).1");
            }
        };
        let mut r = Rng::new(0x0a7e_5124);
        for i in 0..n {
            one(match i % 4 {
                0 => uniform(&mut r, -1.0, 1.0),
                1 => uniform(&mut r, -50.0, 50.0),
                2 => uniform(&mut r, -750.0, 750.0),
                _ => log_uniform(&mut r, -30.0, 10.0),
            });
        }
        for x in [
            SMALLEST, 1.0, 20.0, 22.0, 36.0, LARGEST, 64.0, 354.5, 707.0, 709.0, 710.5,
        ] {
            for i in -200..=200 {
                one(ulps(x, i));
            }
        }
        for name in ["sinh", "cosh", "tanh", "expm1"] {
            for x in hard_cases(name) {
                one(x);
            }
        }
        for x in [
            0.0,
            5e-324,
            f64::MIN_POSITIVE,
            f64::MAX,
            f64::INFINITY,
            f64::NAN,
        ] {
            one(x);
        }
    }

    #[test]
    fn fast_path_changes_no_bit() {
        run(count(20_000));
    }

    #[test]
    #[ignore = "minutes; for release builds"]
    fn fast_path_changes_no_bit_long() {
        run(count(100_000_000));
    }
}
