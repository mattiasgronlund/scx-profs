// Written for solidcorex. Apache-2.0.
//! The fast path of `powi`: repeated squaring in double-double, from the top bit of the exponent.

use super::pow::powi_rare;
use crate::eft::{fast_two_sum, two_prod_err};

const ONE: f64 = 1.0;
/// The largest `|n|` of the fast path.
const LARGEST: u32 = 4096;
/// `2^-900` and `2^900`, the powers `x^|n|` that the fast path takes. Every step of `power` moves
/// away from 1, so the steps before a power in this range are in it too, and their products have an
/// exact error.
const LEAST: f64 = f64::from_bits(0x07b0_0000_0000_0000);
const MOST: f64 = f64::from_bits(0x7830_0000_0000_0000);
/// `1 + 129 2^-18`, the margin of the rounding test.
const CLEAR: f64 = f64::from_bits(0x3ff0_0204_0000_0000);

/// `x^count` as an unevaluated sum, for a `count` of at least 1.
#[expect(
    clippy::manual_ilog2,
    reason = "`ilog2` can panic, and the copy that is proved has this form"
)]
#[inline]
fn power(x: f64, count: u32) -> (f64, f64) {
    let (mut h, mut l) = (x, 0.0);
    let mut place = 31 - count.leading_zeros();
    while place > 0 {
        place -= 1;
        let s = h * h;
        l = two_prod_err(h, h, s) + (h + h) * l;
        h = s;
        if (count >> place) & 1 == 1 {
            let p = h * x;
            l = two_prod_err(h, x, p) + l * x;
            h = p;
        }
    }
    (h, l)
}

/// `1 / (h + l)` as an unevaluated sum.
#[inline]
fn inverse(h: f64, l: f64) -> (f64, f64) {
    let q = ONE / h;
    let p = q * h;
    let rest = ((ONE - p) - two_prod_err(q, h, p)) - q * l;
    (q, rest * q)
}

/// `x^n`.
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn powi(x: f64, n: i32) -> f64 {
    if n == 0 {
        return ONE;
    }
    if x.is_nan() {
        return f64::NAN;
    }
    if n == 1 {
        return x;
    }
    if n == 2 {
        return x * x;
    }
    if n == -1 {
        return ONE / x;
    }
    let count = n.unsigned_abs();
    let a = x.abs();
    if count <= LARGEST && LEAST <= a && a <= MOST {
        let (h, l) = power(x, count);
        let size = h.abs();
        if LEAST <= size && size <= MOST {
            let (h, l) = if n < 0 { inverse(h, l) } else { (h, l) };
            let (h, l) = fast_two_sum(h, l);
            if h + l * CLEAR == h {
                return h;
            }
        }
    }
    powi_rare(x, n)
}

#[cfg(test)]
mod tests {
    use super::super::accurate;
    use super::super::fast_check::{count, log_uniform, ulps, uniform};
    use super::*;
    use crate::hash::Rng;

    fn same(x: f64, n: i32) {
        let got = powi(x, n);
        // `powi_rare` takes no NaN and no exponent 0.
        let want = match (n, x.is_nan()) {
            (0, _) => 1.0,
            (_, true) => f64::NAN,
            _ => powi_rare(x, n),
        };
        assert_eq!(got.to_bits(), want.to_bits(), "powi({x:e}, {n})");
    }

    /// The function against the multi-precision path alone, which has no sign.
    fn true_power(x: f64, n: i32) {
        let got = powi(x, n);
        if got.is_normal() && n != 0 {
            let want = accurate::powi(x, n);
            assert_eq!(got.abs().to_bits(), want.to_bits(), "powi({x:e}, {n})");
        }
    }

    /// The function against the path that it had alone before, bit for bit.
    fn run(calls: u64) {
        let mut r = Rng::new(0x2196_0b21);
        for i in 0..calls {
            let small = uniform(&mut r, -20.0, 21.0).floor() as i32;
            let any = uniform(&mut r, -4200.0, 4201.0).floor() as i32;
            // A power of about 2^900 or 2^-900, the ends of the range
            let edge = uniform(&mut r, 890.0, 910.0) / f64::from(any.unsigned_abs().max(1));
            let wide = log_uniform(&mut r, -1074.0, 1024.0);
            let near = log_uniform(&mut r, -3.0, 3.0);
            let one = 1.0 + log_uniform(&mut r, -53.0, -3.0);
            for (x, n) in [
                (wide, small),
                (near, small),
                (near, any),
                (one, any),
                (super::super::exp2(edge), any),
            ] {
                same(x, n);
                if i % 16 == 0 {
                    true_power(x, n);
                }
            }
            // A base of few bits has exact powers and ties.
            let bits = uniform(&mut r, 2.0, 28.0);
            let few =
                (super::super::exp2(bits).floor() + 1.0) * if i & 1 == 0 { 1.0 } else { -0.125 };
            let n = (54.0 / bits).round() as i32;
            for n in [n - 1, n, n + 1, -n] {
                same(few, n);
                true_power(few, n);
            }
        }
    }

    #[test]
    fn fast_path_changes_no_bit() {
        run(count(20_000));
    }

    #[test]
    #[ignore = "minutes; for release builds"]
    fn fast_path_changes_no_bit_long() {
        run(count(20_000_000));
    }

    #[test]
    fn every_place_of_the_exponent_and_each_special_base() {
        let bases = [
            0.0,
            f64::from_bits(1),
            f64::MIN_POSITIVE,
            LEAST,
            0.5,
            1.0,
            1781.0,
            MOST,
            f64::MAX,
            f64::INFINITY,
        ];
        let exponents = (-70..=70)
            .chain((6..31).flat_map(|k| [1 << k, (1 << k) - 1, (1 << k) + 1]))
            .flat_map(|n: i32| [n, -n])
            .chain([i32::MAX, i32::MIN]);
        for n in exponents {
            same(f64::NAN, n);
            for x in bases {
                for x in if x.is_normal() { -2..=2 } else { 0..=0 }.map(|k| ulps(x, k)) {
                    same(x, n);
                    same(-x, n);
                }
            }
        }
    }
}
