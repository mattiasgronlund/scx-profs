// Written for solidcorex. Apache-2.0.
//! The fast paths of `asinh`, `acosh` and `atanh`, from the estimate of `ln`, proved in Rattle
//! (`proofs/fmath_log`). The argument of the logarithm is a pair `s + e`, and its logarithm is
//! `ln(s) + e/s`: the next term is below `2^-100`.

use super::hyper::{acosh_rare, asinh_rare, atanh_rare};
use super::log::fast_ln;
use crate::eft::{fast_two_sum, two_prod_err, two_sum};

const ONE: f64 = 1.0;
const HALF: f64 = 0.5;
/// The least argument of [`asinh`], `2^-12`: below it, the logarithm loses too many digits.
const LEAST_SINH: f64 = 0.000244140625;
/// The least argument of [`acosh`], `1 + 2^-10`: nearer to 1, too much of `x^2 - 1` is lost.
const LEAST_COSH: f64 = 1.0009765625;
/// The least argument of [`atanh`], `2^-7`: below it, the series of the old path is as fast.
const LEAST_TANH: f64 = 0.0078125;
/// `2^400`: up to here, no square overflows.
const LARGEST: f64 = f64::from_bits(0x58f0_0000_0000_0000);
/// `1 + 129 2^-18`: the factor of the low part in the rounding tests, as for `ln`.
const CLEAR: f64 = f64::from_bits(0x3ff0_0204_0000_0000);

/// `ln(a + sqrt(t + rest))`, for a `rest` that is small beside `t`.
#[inline]
fn of_root(a: f64, t: f64, rest: f64) -> (f64, f64) {
    let r = t.sqrt();
    let q = r * r;
    let c = (((t - q) - two_prod_err(r, r, q)) + rest) * HALF / r;
    let (s, e) = two_sum(a, r);
    let (h, l) = fast_ln(s.to_bits());
    fast_two_sum(h, l + (e + c) / s)
}

/// `asinh(x)`, correctly rounded.
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn asinh(x: f64) -> f64 {
    let a = x.abs();
    if LEAST_SINH <= a && a <= LARGEST {
        let p = a * a;
        let (t, te) = two_sum(p, ONE);
        let (h, l) = of_root(a, t, te + two_prod_err(a, a, p));
        if h + l * CLEAR == h {
            return h.copysign(x);
        }
    }
    asinh_rare(x)
}

/// `acosh(x)`, correctly rounded.
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn acosh(x: f64) -> f64 {
    if LEAST_COSH <= x && x <= LARGEST {
        let p = x * x;
        let (t, te) = two_sum(p, -ONE);
        let (h, l) = of_root(x, t, te + two_prod_err(x, x, p));
        if h + l * CLEAR == h {
            return h;
        }
    }
    acosh_rare(x)
}

/// `atanh(x)`, correctly rounded: half of `ln((1 + a)/(1 - a))`, `a = |x|`.
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn atanh(x: f64) -> f64 {
    let a = x.abs();
    if LEAST_TANH <= a && a < ONE {
        let (p, pe) = two_sum(ONE, a);
        let (q, qe) = two_sum(ONE, -a);
        let r = p / q;
        let m = r * q;
        let rest = ((p - m) - two_prod_err(r, q, m)) + (pe - r * qe);
        let (h, l) = fast_ln(r.to_bits());
        let (h, l) = fast_two_sum(h * HALF, (l + rest / p) * HALF);
        if h + l * CLEAR == h {
            return h.copysign(x);
        }
    }
    atanh_rare(x)
}

#[cfg(test)]
mod tests {
    use super::super::fast_check::{count, hard_cases, log_uniform, ulps};
    use super::*;
    use crate::hash::Rng;

    /// The three functions against the paths that they had alone before, bit for bit.
    fn run(n: u64) {
        let same = |got: f64, want: f64, name: &str, x: f64| {
            assert_eq!(got.to_bits(), want.to_bits(), "{name}({x:e})");
        };
        let sinh = |x: f64| same(asinh(x), asinh_rare(x), "asinh", x);
        let cosh = |x: f64| same(acosh(x), acosh_rare(x), "acosh", x);
        let tanh = |x: f64| same(atanh(x), atanh_rare(x), "atanh", x);
        let mut r = Rng::new(0x2195_01e6);
        for _ in 0..n {
            sinh(log_uniform(&mut r, -30.0, 5.0));
            sinh(log_uniform(&mut r, -1022.0, 1022.0));
            cosh(1.0 + log_uniform(&mut r, -53.0, 5.0).abs());
            cosh(log_uniform(&mut r, 0.0, 1022.0).abs());
            tanh(log_uniform(&mut r, -30.0, 0.0));
            tanh(1.0 - log_uniform(&mut r, -53.0, 0.0).abs());
        }
        for x in [
            LEAST_SINH,
            LEAST_COSH,
            LEAST_TANH,
            LARGEST,
            1.0,
            f64::MAX,
            f64::MIN_POSITIVE,
        ] {
            for x in (-200..=200).map(|i| ulps(x, i)) {
                for f in [&sinh as &dyn Fn(f64), &cosh, &tanh] {
                    f(x);
                    f(-x);
                }
            }
        }
        for x in [0.0, -0.0, f64::INFINITY, f64::NEG_INFINITY, f64::NAN] {
            sinh(x);
            cosh(x);
            tanh(x);
        }
        hard_cases("asinh").into_iter().for_each(sinh);
        hard_cases("acosh").into_iter().for_each(cosh);
        hard_cases("atanh").into_iter().for_each(tanh);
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
