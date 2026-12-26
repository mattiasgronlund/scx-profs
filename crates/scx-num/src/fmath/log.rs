// Written for solidcorex. Apache-2.0.
//! `ln`, `log2`, `log10`, `log` to any base and `ln(1 + x)`, and the double-double logarithms
//! `powf` and the inverse hyperbolic functions build on.
//!
//! Reduction: `x = 2^e m`, with `m` in `[1, 2)` folded to `m/2` above `1 + 53/128` so
//! that `m` lies in `[0.70, 1.42)`. The top 7 bits of the mantissa pick `c` near `1/m`
//! from a table, so `r = m c - 1` is exact (one two-product) with `|r| < 1/128`, and
//! `ln(x) = e ln(2) - ln(c) + log1p(r)`, the series to `r^11`. The two intervals next
//! to 1 use `c = 1`, so `ln` keeps its relative accuracy near 1.
//!
//! [`ln`] itself first tries [`fast_ln`], which has a table of its own with short `c`. Its
//! reduction and series follow the logarithm of Rattle
//! (<https://github.com/anthropics/rattle>, commit `3237c149`, Apache-2.0).

use super::accurate;
use super::dd::{self, at};
use super::ln_table::LN_PARTS;
use super::tables::{
    INV_LN2, INV_LN10, LN_FOLD, LN_TAB, LN2_HI42, LN2_LO42, LOG10_2_HI42, LOG10_2_LO42,
};
use super::wave::quotient;
use crate::eft::{fast_two_sum, two_prod, two_prod_err, two_sum};

/// `ln(x) = e ln(2) + lm` for a finite positive `x`, as `(e, lm)` with `lm` a
/// double-double and `|lm| <= 0.37`. Its error is below `9.4 2^-76`, that is `2^-72.7`. For
/// `c = 1` it is also below `2.3 2^-53 |r|^3 + 2^-76 |r|`, that is `2^-65.7 |r|` for
/// `|r| <= 2^-7`: the tail `r^3 (1/3 - ...)` is evaluated in doubles (the largest errors
/// seen: `2^-74.7` and `2^-66.95 |r|`). `proofs/fmath_log_rare` has the proof of these bounds.
fn split(x: f64) -> (f64, (f64, f64)) {
    let (x, bias) = if x < f64::MIN_POSITIVE {
        (x * TWO_54, LOW_BIAS)
    } else {
        (x, WHOLE_BIAS)
    };
    let bits = x.to_bits();
    // The bias is an `i32`: as a double or as an `i64`, it makes subnormal arguments slower.
    let e = (bits >> 52) as i32 - bias;
    let i = ((bits >> 45) & 127) as usize;
    let (c, nlc_hi, nlc_lo) = at(&LN_TAB, i);
    let m = f64::from_bits((bits & 0x000f_ffff_ffff_ffff) + 0x3ff0_0000_0000_0000);
    let (m, e): (f64, i32) = if i >= LN_FOLD {
        (m * 0.5, e + 1)
    } else {
        (m, e)
    };
    // r = m c - 1 exactly: m c lies within 1/128 of 1, so p - 1 is exact (Sterbenz).
    let (p, pe) = two_prod(m, c);
    let (rh, rl) = fast_two_sum(p - 1.0, pe);
    (f64::from(e), near_one((nlc_hi, nlc_lo), rh, rl))
}

/// `start + ln(1 + rh + rl)` for `|rh| < 2^-7`, with [`split`]'s error (its `c = 1` when
/// `start` is zero).
#[inline]
fn near_one(start: (f64, f64), rh: f64, rl: f64) -> (f64, f64) {
    // log1p(r) = r - r^2/2 + r^3 (1/3 - r/4 + ... + r^8/11), the polynomial by Estrin's
    // scheme (a shorter dependency chain than Horner's).
    let (s, se) = two_prod(rh, rh);
    let s_lo = se + 2.0 * rh * rl;
    let s2 = s * s;
    let p01 = THIRD - 0.25 * rh;
    let p23 = FIFTH - SIXTH * rh;
    let p45 = SEVENTH - 0.125 * rh;
    let p67 = NINTH - 0.1 * rh;
    let poly = (p01 + s * p23) + s2 * ((p45 + s * p67) + s2 * ELEVENTH);
    let tail = s * rh * poly;
    let (a, ae) = two_sum(start.0, rh);
    let (b, be) = two_sum(a, -0.5 * s);
    fast_two_sum(b, ae + be + start.1 + rl - 0.5 * s_lo + tail)
}

/// The special values every logarithm shares: `Some` for NaN, negative, zero or infinite
/// input.
fn special(x: f64) -> Option<f64> {
    if x.is_nan() || x < 0.0 {
        Some(f64::NAN)
    } else if x == 0.0 {
        Some(f64::NEG_INFINITY)
    } else if x == f64::INFINITY {
        Some(f64::INFINITY)
    } else {
        None
    }
}

/// `ln(x)` as a double-double `(h, l)` for a finite positive `x`. The error is below
/// `9.4 2^-76`, that is `2^-72.7`, and below `2.32 2^-67 |h|`, that is `2^-65.7 |h|`. For
/// `|h| <= 1/500` it is below `2.4 2^-53 |h|^3 + 2^-75 |h|` (proved in
/// `proofs/fmath_log_rare`).
pub(super) fn ln_dd(x: f64) -> (f64, f64) {
    let (e, lm) = split(x);
    ln_join(e, lm)
}

/// `e ln 2 + lm`.
#[inline]
fn ln_join(e: f64, lm: (f64, f64)) -> (f64, f64) {
    // e LN2_HI42 is exact (|e| < 2^11).
    let (s, se) = two_sum(e * LN2_HI42, lm.0);
    fast_two_sum(s, se + lm.1 + e * LN2_LO42)
}

/// The relative radius of [`radius`] near 1, and the double-double part of [`round_log`].
const NEAR: f64 = 1.9166167708542177e-20; // 2^-65.5
const REL: f64 = 3.1554436208840472e-30; // 2^-98

/// The rounded logarithm `h + l` (`e` from [`split`]), or `None` near a tie.
/// `proofs/fmath_log_rare` has the proof that a value is the nearest double.
///
/// For `e != 0`, `|h| >= 0.139` (log10 has the smallest), so the error is below
/// `29.4 2^-76 |h|`, that is `2^-71.1 |h|`, for each of the three functions. That is less than
/// 7/8 of [`FAR_LOG`]. For `e = 0`, the error is at most 8/9 of [`radius`]. There `|h| < 2^-9`
/// occurs only for `c = 1`, where the bound is relative. The tests need no more than that.
///
/// log2 passes `(s, se + l)` unnormalised, with `|se + l| <= 2^-51 |s|`. The two tests permit
/// such a pair.
#[inline]
fn round_log(h: f64, l: f64, e: f64, abs: f64) -> Option<f64> {
    if e != 0.0 {
        return dd::round_if(h, l, FAR_LOG);
    }
    dd::round_ball(h, l, radius(h, abs))
}

/// True if [`round_log`] gives `h` by its first test, for `e != 0`. The callers do this test
/// first, because a return without the `Option` is faster.
#[inline]
fn is_clear(h: f64, l: f64, e: f64) -> bool {
    e != 0.0 && dd::rounds_to_hi(h, l, 1.0 + FAR_LOG * TWO_54)
}

/// The relative error radius of [`round_log`] for `e != 0`.
const FAR_LOG: f64 = 5.036488037582692e-22; // 2^-70.75

/// The absolute error radius of [`round_log`] for `e = 0`, and for [`ln_dd`]'s logarithm `h`
/// whatever its `e` (then `|h| >= 0.3`, where `abs` holds): at least 9/8 of the bound.
#[inline]
fn radius(h: f64, abs: f64) -> f64 {
    let a = h.abs();
    if a < 0.001953125 {
        NEAR * a
    } else {
        abs + REL * a
    }
}

/// [`radius`] for [`ln_dd`]'s logarithm `h`, for a sum it is a part of.
pub(super) fn ln_radius(h: f64) -> f64 {
    radius(h, LN_ABS)
}

/// The bits of the first double of part 0 of [`LN_PARTS`], 0.708984375.
const FIRST: u64 = 0x3fe6_b000_0000_0000;
/// The bits of 1 less [`FIRST`].
const TO_FIRST: u64 = 0x0009_5000_0000_0000;
const BIAS: f64 = 1023.0;
/// `1.5 2^28`: a double near 1 plus this keeps its first 24 places.
const GRID: f64 = 402_653_184.0;
/// `1 + 129 2^-18`: the factor of the low part in the rounding test of [`ln`].
const CLEAR: f64 = f64::from_bits(0x3ff0_0204_0000_0000);
const THIRD: f64 = f64::from_bits(0x3fd5_5555_5555_5555);
const FIFTH: f64 = f64::from_bits(0x3fc9_9999_9999_999a);
const SIXTH: f64 = f64::from_bits(0x3fc5_5555_5555_5555);
const SEVENTH: f64 = f64::from_bits(0x3fc2_4924_9249_2492);
const NINTH: f64 = f64::from_bits(0x3fbc_71c7_1c71_c71c);
const ELEVENTH: f64 = f64::from_bits(0x3fb7_45d1_745d_1746);
/// `2^54`: a subnormal double times this is normal, and exact.
const TWO_54: f64 = 18_014_398_509_481_984.0;
/// [`BIAS`] as an integer.
const WHOLE_BIAS: i32 = 1023;
/// [`WHOLE_BIAS`] plus 54, for a subnormal double times [`TWO_54`].
const LOW_BIAS: i32 = 1077;

/// `ln(x)` as `(h, l)` from the bits of a normal `x` above 0, within `2^-65` of it relative
/// (proved in `proofs/fmath_log`).
///
/// `x = 2^k m` with `m` in `[0.708, 1.418)`, and `ln(x) = k ln(2) - ln(c) + ln(1 + r)` with
/// `r = m c - 1` and `|r| < 0.0053`. No step needs a fused multiply-add: `m` splits into 24
/// places and a rest, so both products with `c` are exact, and so is the half square of `a`.
#[inline]
pub(super) fn fast_ln(bits: u64) -> (f64, f64) {
    let shifted = bits.wrapping_add(TO_FIRST);
    let k = f64::from((shifted >> 52) as u32) - BIAS;
    let m = f64::from_bits((shifted & 0x000f_ffff_ffff_ffff) + FIRST);
    let [c, high, low] = at(&LN_PARTS, ((shifted >> 45) & 127) as usize).map(f64::from_bits);
    // r = a + b, each part exact.
    let mh = (m + GRID) - GRID;
    let a = mh * c - 1.0;
    let b = (m - mh) * c;
    let r = a + b;
    let whole = k * LN2_HI42 + high;
    let small = k * LN2_LO42 + low;
    // ln(1 + r) = r - r^2/2 + r^3 (1/3 - r/4 + ... + r^6/9)
    let s = r * r;
    let first = THIRD - r * 0.25;
    let second = FIFTH - r * SIXTH;
    let third = SEVENTH - r * 0.125;
    let series = first + s * (second + s * (third + s * NINTH));
    let (h, e) = fast_two_sum(whole, r);
    // r^2/2 = a^2/2 + b (a + r)/2, where the first part is exact.
    let half = (a * a) * 0.5;
    let (h, f) = fast_two_sum(h, -half);
    let rest = (b * (a + r)) * 0.5;
    fast_two_sum(h, (s * r) * series + ((small + e) + (f - rest)))
}

/// The natural logarithm, correctly rounded: that of [`fast_ln`] when its rounding test
/// passes, else [`ln_rare`].
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn ln(x: f64) -> f64 {
    if f64::MIN_POSITIVE <= x && x <= f64::MAX {
        let (h, l) = fast_ln(x.to_bits());
        if h + l * CLEAR == h {
            return h;
        }
    }
    ln_rare(x)
}

/// [`ln`] where its rounding test fails, and for the arguments that are not normal or not
/// above 0: the double-double phase, else the last phase.
#[cold]
#[inline(never)]
fn ln_rare(x: f64) -> f64 {
    if let Some(v) = special(x) {
        return v;
    }
    let (e, lm) = split(x);
    let (h, l) = ln_join(e, lm);
    if is_clear(h, l, e) {
        return h;
    }
    match round_log(h, l, e, LN_ABS) {
        Some(v) => v,
        None => accurate::ln(x),
    }
}

/// `2^-72.5` for ln, and that divided by `ln 2` and `ln 10` (rounded up) for log2 and log10.
/// Each is at least 9/8 of the bound of [`round_log`]'s argument for `e = 0`.
const LN_ABS: f64 = 1.4973568522298576e-22; // 2^-72.5
const LOG2_ABS: f64 = 2.2e-22; // 2^-71.94
const LOG10_ABS: f64 = 6.6e-23; // 2^-73.68

const INV_LN2_HIGH: f64 = f64::from_bits(0x3ff7_1547_652b_82fe);
const INV_LN2_LOW: f64 = f64::from_bits(0x3c77_77d0_ffda_0d24);
const INV_LN10_HIGH: f64 = f64::from_bits(0x3fdb_cb7b_1526_e50e);
const INV_LN10_LOW: f64 = f64::from_bits(0x3c69_5355_baaa_fad3);

/// The product of `h + l` and `high + low` as a pair, within `2^-98` of it relative for a
/// result of [`fast_ln`] and either of the two constants.
#[inline]
fn times(h: f64, l: f64, high: f64, low: f64) -> (f64, f64) {
    let p = h * high;
    let e = two_prod_err(h, high, p);
    fast_two_sum(p, e + (h * low + l * high))
}

/// The logarithm to base 2, correctly rounded: that of [`fast_ln`] over `ln(2)` when its
/// rounding test passes, else [`log2_rare`].
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn log2(x: f64) -> f64 {
    if f64::MIN_POSITIVE <= x && x <= f64::MAX {
        let (h, l) = fast_ln(x.to_bits());
        let (h, l) = times(h, l, INV_LN2_HIGH, INV_LN2_LOW);
        if h + l * CLEAR == h {
            return h;
        }
    }
    log2_rare(x)
}

/// The logarithm to base 10, as [`log2`].
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn log10(x: f64) -> f64 {
    if f64::MIN_POSITIVE <= x && x <= f64::MAX {
        let (h, l) = fast_ln(x.to_bits());
        let (h, l) = times(h, l, INV_LN10_HIGH, INV_LN10_LOW);
        if h + l * CLEAR == h {
            return h;
        }
    }
    log10_rare(x)
}

/// [`log2`] where its rounding test fails, and for the arguments that are not normal or not
/// above 0, as [`ln_rare`].
#[cold]
#[inline(never)]
fn log2_rare(x: f64) -> f64 {
    if let Some(v) = special(x) {
        return v;
    }
    let (e, lm) = split(x);
    let (h, l) = dd::mul(lm, INV_LN2);
    let (s, se) = two_sum(e, h);
    let l = se + l;
    if is_clear(s, l, e) {
        return s;
    }
    match round_log(s, l, e, LOG2_ABS) {
        Some(v) => v,
        None => accurate::log2(x),
    }
}

/// [`log10`] where its rounding test fails, and for the arguments that are not normal or not
/// above 0, as [`ln_rare`].
#[cold]
#[inline(never)]
fn log10_rare(x: f64) -> f64 {
    if let Some(v) = special(x) {
        return v;
    }
    let (e, lm) = split(x);
    let (h, l) = dd::mul(lm, INV_LN10);
    let (s, se) = two_sum(e * LOG10_2_HI42, h);
    let (s, se) = fast_two_sum(s, se + l + e * LOG10_2_LO42);
    if is_clear(s, se, e) {
        return s;
    }
    match round_log(s, se, e, LOG10_ABS) {
        Some(v) => v,
        None => accurate::log10(x),
    }
}

/// The radius for [`ln_1p_dd`] and for the inverse hyperbolic functions, whose relative error is
/// below `3.37 2^-67`. That is less than 7/8 of this radius, and the test needs no more.
pub(super) const LN_1P_ERR: f64 = 2.710505431213761e-20; // 2^-65

/// `ln(1 + th + tl)` as a double-double, for a double-double above -1 with `2^-54 <= |th|`
/// (and `tl = 0` below zero). Relative error below `3.35 2^-67`, that is `2^-65.2` (proved in
/// `proofs/fmath_log_rare`).
///
/// Below `2^-7`, [`split`]'s series on `t` itself. Above, `1 + t = s + d` exactly but for
/// `tl`, and `ln s + d/s`: `|d/s| <= 2^-52`, so its square is below `2^-104`, against a
/// logarithm of at least `2^-7.01`. There the error is mostly that of [`ln_dd`].
pub(super) fn ln_1p_dd(th: f64, tl: f64) -> (f64, f64) {
    if th.abs() < 0.0078125 {
        return near_one((0.0, 0.0), th, tl);
    }
    let (s, e) = two_sum(1.0, th);
    let (h, l) = ln_dd(s);
    fast_two_sum(h, l + (e + tl) / s)
}

/// `ln(2 a)` as a double-double for a finite positive `a` (`2 a` may overflow). Error as
/// [`ln_dd`]'s.
pub(super) fn ln_twice_dd(a: f64) -> (f64, f64) {
    let (e, lm) = split(a);
    ln_join(e + 1.0, lm)
}

const ONE: f64 = 1.0;
/// Below `2^-7`, the series of [`near_one`] is faster than [`fast_ln`].
const SERIES: f64 = 0.0078125;
/// `2^1000`: no step of [`two_sum`] overflows up to here.
const FAR: f64 = f64::from_bits(0x7e70_0000_0000_0000);

/// `ln(1 + x)`, correctly rounded: with `1 + x = s + e`, it is `ln(s) + e/s` when its rounding
/// test passes, else [`ln_1p_rare`]. The next term is below `2^-106`.
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn ln_1p(x: f64) -> f64 {
    let a = x.abs();
    if SERIES <= a && a <= FAR && -ONE < x {
        let (s, e) = two_sum(ONE, x);
        let (h, l) = fast_ln(s.to_bits());
        let (h, l) = fast_two_sum(h, l + e / s);
        if h + l * CLEAR == h {
            return h;
        }
    }
    ln_1p_rare(x)
}

/// [`ln_1p`] where its rounding test fails, and for the arguments that it does not take.
#[inline(never)]
fn ln_1p_rare(x: f64) -> f64 {
    match ln_1p_phase(x) {
        Some(v) => v,
        None => accurate::ln_1p(x),
    }
}

/// The double-double phase of [`ln_1p_rare`], with the special values: the rounded
/// `ln(1 + x)`, or `None` where its rounding test fails.
#[inline]
fn ln_1p_phase(x: f64) -> Option<f64> {
    // Below 2^-54, x - x^2/2 rounds to x.
    if x.abs() < 5.551115123125783e-17 {
        return Some(x);
    }
    if x.is_nan() || x < -1.0 {
        return Some(f64::NAN);
    }
    if x == -1.0 {
        return Some(f64::NEG_INFINITY);
    }
    if x == f64::INFINITY {
        return Some(x);
    }
    let (h, l) = ln_1p_dd(x, 0.0);
    dd::round_if(h, l, LN_1P_ERR)
}

/// `1 + 129 2^-17`: the factor of the low part in the rounding test of [`fast_log`]. It allows an
/// error of `2^-64` of the result.
const CLEAR_RATIO: f64 = f64::from_bits(0x3ff0_0408_0000_0000);

/// `ln(x) / ln(base)`, rounded once, for a normal `x` and a normal `base` above 0 that are not
/// 1, or `None` where the rounding test fails, 1 time in 1,000. Each logarithm is within `2^-66`
/// and the quotient within `2^-64.6`, relative.
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the comparisons stay as in the copy that is proved"
)]
fn fast_log(x: f64, base: f64) -> Option<f64> {
    if f64::MIN_POSITIVE <= x
        && x <= f64::MAX
        && x != ONE
        && f64::MIN_POSITIVE <= base
        && base <= f64::MAX
        && base != ONE
    {
        let (h, l) = fast_ln(x.to_bits());
        let (g, m) = fast_ln(base.to_bits());
        let (h, l) = quotient(h, l, g, m);
        if h + l * CLEAR_RATIO == h {
            return Some(h);
        }
    }
    None
}

/// The logarithm to any base, correctly rounded: [`fast_log`], else [`log_rare`].
#[inline]
pub(super) fn log(x: f64, base: f64) -> f64 {
    if let Some(r) = fast_log(x, base) {
        return r;
    }
    log_rare(x, base)
}

/// [`log`] where its rounding test fails, and for the arguments that [`fast_log`] does not take.
#[cold]
#[inline(never)]
fn log_rare(x: f64, base: f64) -> f64 {
    match log_phase(x, base) {
        Some(v) => v,
        None => accurate::log(x, base),
    }
}

/// The radius for the quotient, whose relative error is below `2^-64.7`: `2^-65.7` for each
/// logarithm.
const LOG_ERR: f64 = 5.421010862427522e-20; // 2^-64

/// The double-double phase of [`log_rare`], as [`ln_1p_phase`].
#[inline]
fn log_phase(x: f64, base: f64) -> Option<f64> {
    if ordinary(x) && ordinary(base) {
        let (h, l) = dd::div(ln_dd(x), ln_dd(base));
        return dd::round_if(h, l, LOG_ERR);
    }
    // A logarithm that is zero, infinite or NaN: IEEE 754's quotient.
    let q = like_ln(x) / like_ln(base);
    Some(if q.is_nan() { f64::NAN } else { q })
}

/// Whether `ln(v)` is finite and not zero.
#[inline]
fn ordinary(v: f64) -> bool {
    0.0 < v && v < f64::INFINITY && v != 1.0
}

/// `ln(v)` where [`ordinary`] is false, else a finite number with the sign of `ln(v)`. That
/// is enough for a quotient with a zero, an infinity or a NaN.
#[inline]
fn like_ln(v: f64) -> f64 {
    match special(v) {
        Some(l) => l,
        None => v - 1.0,
    }
}

#[cfg(test)]
mod tests {
    use super::super::fast_check::{count, hard_cases, log_uniform, ulps};
    use super::*;
    use crate::hash::Rng;

    /// `ln`, `log2` and `log10` against the paths that they had alone before, bit for bit.
    fn run(n: u64) {
        let same = |got: f64, want: f64, name: &str, x: f64| {
            assert_eq!(got.to_bits(), want.to_bits(), "{name}({x:e})");
        };
        let check = |x: f64| {
            same(ln(x), ln_rare(x), "ln", x);
            same(log2(x), log2_rare(x), "log2", x);
            same(log10(x), log10_rare(x), "log10", x);
        };
        let check_1p = |x: f64| same(ln_1p(x), ln_1p_rare(x), "ln_1p", x);
        let mut failed = 0;
        let mut r = Rng::new(0x2195_01e5);
        for i in 0..n {
            check_1p(log_uniform(&mut r, -10.0, 4.0));
            check_1p(log_uniform(&mut r, -60.0, 1022.0));
            check_1p(log_uniform(&mut r, -53.0, 0.0).abs() - 1.0);
            let most = if i % 2 == 0 { 1022.0 } else { 2.0 };
            let x = log_uniform(&mut r, -most, most).abs();
            check(x);
            let (h, l) = fast_ln(x.to_bits());
            failed += u64::from(h + l * CLEAR != h);
            // Here some logarithms lie near a tie, because `x - 1` has few bits.
            check(1.0 + log_uniform(&mut r, -53.0, -4.0));
        }
        println!("ln: the rounding test failed for {failed} of {n}");
        assert!(failed < n / 500 + 10);
        // The ends of each part of the table, in some binades, and the ends of the range.
        for part in 0..=128 {
            for binade in [0, 1, 2, 1022, 1023, 1024, 2045] {
                let first = (FIRST - (1022 << 52)) + (part << 45) + (binade << 52);
                (-3..=3).for_each(|i| check(ulps(f64::from_bits(first), i)));
            }
        }
        (0..=200).for_each(|i| check(ulps(f64::MAX, -i)));
        (-200..=200).for_each(|i| check(ulps(f64::MIN_POSITIVE, i)));
        (-200..=200).for_each(|i| check(ulps(1.0, i)));
        for name in ["log", "log2", "log10"] {
            hard_cases(name).into_iter().for_each(check);
        }
        // The ends of the range of the fast path of `ln_1p`, and what lies outside it.
        for x in [SERIES, -SERIES, FAR, -1.0, 1.0, f64::MAX, f64::MIN_POSITIVE] {
            (-200..=200).for_each(|i| check_1p(ulps(x, i)));
        }
        hard_cases("log1p").into_iter().for_each(check_1p);
        for x in [0.0, -0.0, f64::INFINITY, f64::NEG_INFINITY, f64::NAN] {
            check_1p(x);
        }
        // The exact results.
        for k in -1022..=1023 {
            assert_eq!(log2(dd::pow2(k)), f64::from(k));
        }
        let mut power = 1.0;
        for k in 0..=22 {
            assert_eq!(log10(power), f64::from(k));
            power *= 10.0;
        }
        assert_eq!((INV_LN2_HIGH, INV_LN2_LOW), INV_LN2);
        assert_eq!((INV_LN10_HIGH, INV_LN10_LOW), INV_LN10);
        for x in [0.0, -0.0, -1.0, f64::INFINITY, f64::NEG_INFINITY, f64::NAN] {
            check(x);
        }
        assert_eq!(ln(1.0).to_bits(), 0);
        assert_eq!(ln(0.0), f64::NEG_INFINITY);
        assert_eq!(ln(-1.0).to_bits(), f64::NAN.to_bits());
    }

    /// `log` against the path that it had alone before, and that against `accurate::log`.
    fn run_base(n: u64) {
        let check = |x: f64, base: f64| {
            let (got, want) = (log(x, base), log_rare(x, base));
            assert_eq!(got.to_bits(), want.to_bits(), "log({x:e}, {base:e})");
        };
        let mut failed = 0;
        let mut r = Rng::new(0x2195_01e6);
        for i in 0..n {
            let most = if i % 2 == 0 { 1022.0 } else { 4.0 };
            let x = log_uniform(&mut r, -most, most).abs();
            let base = log_uniform(&mut r, -most, most).abs();
            let near_one = 1.0 + log_uniform(&mut r, -53.0, -4.0);
            let near_one_too = 1.0 + log_uniform(&mut r, -53.0, -4.0);
            check(x, base);
            check(near_one, base);
            check(x, near_one);
            check(near_one, near_one_too);
            for b in [2.0, 3.0, 10.0, 0.5] {
                check(x, b);
            }
            if x != 1.0 && base != 1.0 {
                failed += u64::from(fast_log(x, base).is_none());
                if i % 50 == 0 {
                    let want = accurate::log(x, base);
                    assert_eq!(
                        log(x, base).to_bits(),
                        want.to_bits(),
                        "log({x:e}, {base:e})"
                    );
                }
            }
        }
        println!("log: the rounding test failed for {failed} of {n}");
        assert!(failed < n / 500 + 10);
        // The exact results, and the doubles beside them.
        for root in [2.0, 3.0, 5.0, 10.0] {
            let power = |k: i32| (0..k).fold(1.0, |p, _| p * root);
            for (j, k) in (1..=8).flat_map(|j| (1..=15).map(move |k| (j, k))) {
                let (x, base) = (power(k), power(j));
                assert_eq!(
                    log(x, base),
                    f64::from(k) / f64::from(j),
                    "log({x}, {base})"
                );
                (-3..=3).for_each(|i| check(ulps(x, i), base));
                (-3..=3).for_each(|i| check(x, ulps(base, i)));
            }
        }
        assert_eq!(log(0.125, 4.0), -1.5);
        // The ends of the range of the fast path, and what lies outside it.
        let ends = [
            f64::MAX,
            f64::MIN_POSITIVE,
            1.0,
            2.0,
            f64::from_bits(1),
            0.0,
            -0.0,
            -1.0,
        ];
        let others = [f64::INFINITY, f64::NEG_INFINITY, f64::NAN, -f64::NAN];
        let all = || ends.into_iter().chain(others);
        for (x, base) in all().flat_map(|x| all().map(move |base| (x, base))) {
            check(x, base);
            for i in -3..=3 {
                if x.abs() > 0.0 {
                    check(ulps(x, i), base);
                }
                if base.abs() > 0.0 {
                    check(x, ulps(base, i));
                }
            }
        }
    }

    #[test]
    fn fast_path_changes_no_bit_of_log() {
        run_base(count(5_000));
    }

    #[test]
    #[ignore = "minutes; for release builds"]
    fn fast_path_changes_no_bit_of_log_long() {
        run_base(count(20_000_000));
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
