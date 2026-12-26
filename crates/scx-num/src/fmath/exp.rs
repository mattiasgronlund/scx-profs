// Written for solidcorex. Apache-2.0.
//! `exp` and `exp2`, and the double-double exponential that `powf` and the hyperbolic
//! functions build on.
//!
//! `exp` and `exp2` share a fast path of their own ([`fast_exp`]); the rest share
//! [`exp_core`].
//!
//! Reduction there: `x = k ln(2)/128 + r` with `k` an integer and `|r| <= ln(2)/256`, so
//! `e^x = 2^(k/128) e^r`; the table holds `2^(j/128)` for `j = k mod 128` as a
//! double-double, and `e^r - 1` is a polynomial to `r^6` (truncation below `2^-71`).

use super::accurate;
use super::dd::{at, pow2};
use super::tables::{EXP2_I, EXP2_J, INV_LN2_128, LN2_128_HI, LN2_128_LO};
use crate::eft::{fast_two_sum, two_prod, two_prod_err, two_sum};

/// `e^(rh + rl) * 2^(k/128)` as `((hi, lo), m)`, meaning `(hi + lo) * 2^m`, for `n = k + 128 * 4096`,
/// `|rh| <= ln(2)/256` (a little over is harmless) and `|rl| <= 2^-60`. `hi` lies in `[0.99, 2.01]`.
fn exp_reduced(n: u64, rh: f64, rl: f64) -> ((f64, f64), i32) {
    // e^r - 1 = r + r^2/2 + r^3/6 + ... + r^6/720 (the next term is below 2^-71).
    let q = rh * rh * (0.5 + rh * (P3 + rh * (P4 + rh * (P5 + rh * P6))));
    let (ph, pl) = fast_two_sum(rh, rl + q + rh * rl);
    let (th, tl) = at(&EXP2_J, (n & 127) as usize);
    // 2^(j/128) (1 + p) = th + (tl + t p).
    let (a, ae) = two_prod(th, ph);
    let lo = tl + th * pl + tl * ph + ae;
    let (hi, e1) = fast_two_sum(th, a);
    (fast_two_sum(hi, e1 + lo), (n >> 7) as i32 - 4096)
}

/// `e^(xh + xl)` as `((hi, lo), m)`, meaning `(hi + lo) * 2^m`, for a double-double with
/// `|xh| < 1400` and `|xl| <= 2^-40`. Relative error below `2^-68` (the largest seen is `2^-69.2`).
pub(super) fn exp_core(xh: f64, xl: f64) -> ((f64, f64), i32) {
    let ks = xh * INV_LN2_128 + SHIFTER;
    let k = ks - SHIFTER;
    // ks is the integer SHIFTER + k, and its bits count from those of SHIFTER: n = k + 128 * 4096.
    let n = ks.to_bits() - FROM_128;
    // k * LN2_128_HI is exact (35 + 18 bits) and xh - k * LN2_128_HI is exact
    // (Sterbenz), so r = xh + xl - k ln(2)/128 to about 2^-78.
    let r1 = xh - k * LN2_128_HI;
    let (p, pe) = two_prod(k, LN2_128_LO);
    let (s, e) = two_sum(r1, -p);
    let (rh, rl) = fast_two_sum(s, e - pe + xl);
    exp_reduced(n, rh, rl)
}

// `exp`'s fast path is Fushimi's (https://github.com/mattiasgronlund/fushimi, commit
// 2a14f1be, `src/dyadic/exp.rs` and `src/dyadic/fast.rs`), by the same author: the functions
// and constants below keep its names, expressions and order of operations, because Rocq
// proofs there are about them. `fast_exp_near_correct` (`rocq/theories/FastExp.v`): where
// `fast_exp_near` returns a value for a finite `x`, it is `e^x` rounded to nearest, ties to
// even, with or without an FMA. `accurate::exp` takes the arguments that the rounding test
// leaves. It stops at 512 bits, so its time has a fixed limit; tests cover it, not a proof.
//
// One expression differs from Fushimi's: `fast_exp` counts its steps from `FROM`, not in the
// low 32 bits. With it, a copy of `fast_exp`, `round_near` and `exp` in Rattle is proved
// correctly rounded for every `x`, with an FMA and with Rattle's own search for the rest, and so
// is a copy of `exp2`, which gives `fast_exp` the argument `x ln(2)` in two parts. They are in
// `proofs/` at the root; `proofs/compare.py` refuses a change here that is not made there.
//
// The reduction and the split into two tables are those of CORE-MATH's `exp` (P. Zimmermann
// et al., `src/binary64/exp/exp.c`, MIT licence); no constant or table is copied from it.

/// `2^-54`: below it in magnitude, `e^x` rounds to 1.
const TINY_EXP: f64 = f64::EPSILON / 4.0;

/// The largest double below `ln(2^1024 - 2^970)` = 709.78271289338397..., from which `e^x`
/// rounds to infinity.
const MAX_ARG: f64 = f64::from_bits(0x4086_2e42_fefa_39ef);

/// `c = ln(2)/4096` cut to 31 bits, so that `k C1` is exact for `|k| < 2^22`.
const C1: f64 = f64::from_bits(0x3f26_2e42_fec0_0000);
/// `c - C1`, rounded.
const C2: f64 = f64::from_bits(0x3d3d_1cf7_9abc_9e3b);
/// `1/c`, rounded.
const INV: f64 = f64::from_bits(0x40b7_1547_652b_82fe);
/// `1/6` and `1/24`, rounded.
const P3: f64 = f64::from_bits(0x3fc5_5555_5555_5555);
const P4: f64 = f64::from_bits(0x3fa5_5555_5555_5555);
/// `1/120` and `1/720`, rounded.
const P5: f64 = 1.0 / 120.0;
const P6: f64 = 1.0 / 720.0;
/// `64 ln(2)` and `4 ln(2)`, high and low; each high part is a multiple of `2^-43`, so
/// adding it to an `x` that [`fast_exp_edge`] takes is exact.
const LN2_64_HIGH: f64 = f64::from_bits(0x4046_2e42_fefa_39f0);
const LN2_64_LOW: f64 = f64::from_bits(0xbcf9_50d8_7131_9ff0);
const LN2_4_HIGH: f64 = f64::from_bits(0x4006_2e42_fefa_3a00);
const LN2_4_LOW: f64 = f64::from_bits(0xbd00_ca86_c389_8d00);
/// `1.5 * 2^52`: adding it to `|t| < 2^51` rounds `t` to an integer, held in the low bits.
const SHIFTER: f64 = 6_755_399_441_055_744.0;
/// The bits of [`SHIFTER`], less `4096 * 1200`, so that the count of steps is never negative.
const FROM: u64 = SHIFTER.to_bits() - 4_915_200;
/// The same for the steps of [`exp_core`]: less `128 * 4096`.
const FROM_128: u64 = SHIFTER.to_bits() - 524_288;

/// `2^-53 - 2^-68` and `2^-54 - 2^-68`: half the gap from `h` to the next double, for a gap of
/// `2^-52` and of `2^-53`, less the error bound of [`fast_exp`].
const NEAR1: f64 = 32_767.0 / 295_147_905_179_352_825_856.0;
const NEAR0: f64 = 16_383.0 / 295_147_905_179_352_825_856.0;
/// `2^-53 - 2^-67` and `2^-53 + 2^-67`, the bounds of [`round_near_sub`].
const SUB_NEAR: f64 = 16_383.0 / 147_573_952_589_676_412_928.0;
const SUB_FAR: f64 = 16_385.0 / 147_573_952_589_676_412_928.0;

/// `e^(zh + zl)` as `(h, l, e)`, with `e^z 2^-e` within `2^-68` of `h + l`, `h = fl(h + l)`,
/// `1/2 < h < 2` and `e` in `-1021..=1022`, for `zh` in `[-707, 709]` and `|zl| <= 2^-40`;
/// `None` for any other `zh`, NaN too.
///
/// `z = k ln(2)/4096 + r` with `k = 4096 e + 64 j + i` and `|r| < 2^-13`, so
/// `e^z = 2^e 2^(j/64) 2^(i/4096) e^r`.
#[inline]
pub(super) fn fast_exp(zh: f64, zl: f64) -> Option<(f64, f64, i32)> {
    if !(-707.0..=709.0).contains(&zh) {
        return None;
    }
    let ks = zh * INV + SHIFTER;
    let kf = ks - SHIFTER;
    // ks is the integer SHIFTER + k, and its bits count from those of SHIFTER: n = k + 4096 * 1200.
    let n = ks.to_bits() - FROM;
    let rh = zh - kf * C1; // exact
    let rl = zl - kf * C2;
    // e^r - 1 - r, by its Taylor polynomial of degree 4.
    let rr = rh + rl;
    let q = rr * rr * (0.5 + rr * (P3 + rr * P4));
    let (s, t) = fast_two_sum(1.0, rh);
    let pl = (t + rl) + q;
    let (a1h, a1l) = at(&EXP2_I, (n & 63) as usize);
    let (a2h, a2l) = at(&EXP2_J, (((n >> 6) & 63) << 1) as usize); // 2^(j/64)
    let th = a1h * a2h;
    let tl = two_prod_err(a1h, a2h, th) + (a1h * a2l + a1l * a2h);
    let ph = s * th;
    let low = two_prod_err(s, th, ph) + (s * tl + pl * th);
    let (h, l) = fast_two_sum(ph, low);
    Some((h, l, (n >> 12) as i32 - 1200))
}

/// [`fast_exp`] for the `zh` in `(-746, -707)` and `(709, 710)`, with `e` in `-1085..=1026`,
/// from `e^z = 2^-64 e^(z + 64 ln 2)` and `e^z = 2^4 e^(z - 4 ln 2)`.
fn fast_exp_edge(zh: f64, zl: f64) -> Option<(f64, f64, i32)> {
    if zh < 0.0 {
        let (h, l, e) = fast_exp(zh + LN2_64_HIGH, zl + LN2_64_LOW)?;
        Some((h, l, e - 64))
    } else {
        let (h, l, e) = fast_exp(zh - LN2_4_HIGH, zl - LN2_4_LOW)?;
        Some((h, l, e + 4))
    }
}

/// `y 2^e` rounded to nearest, for `y` within `2^-68` of `h + l`, `1/2 < h < 2` and `e` in
/// `-1021..=1023`; `None` where `l` does not decide it.
#[inline]
fn round_near(h: f64, l: f64, e: i32) -> Option<f64> {
    let above = if h >= 1.0 { NEAR1 } else { NEAR0 };
    let below = if h > 1.0 { NEAR1 } else { NEAR0 };
    (l < above && l > -below).then(|| h * pow2(e))
}

/// [`round_near`] for `e` in `-1085..=-1022`, where the result can be subnormal: rounds
/// `C + y` once, for `C = 2^(-1022 - e)`, whose doubles up to `2C` are as far apart as the
/// subnormals are in units of `2^e`. The bits of the result are those of the rounded sum
/// less those of `C`.
fn round_near_sub(h: f64, l: f64, e: i32) -> Option<f64> {
    let c = pow2(-1022 - e);
    let (s, t) = fast_two_sum(c, h);
    let u = t + l;
    let b = c * SUB_NEAR;
    let r = if s >= 2.0 * c {
        return None;
    } else if u < b && u > -b {
        s.to_bits()
    } else if u > c * SUB_FAR {
        s.to_bits() + 1
    } else if u < -(c * SUB_FAR) {
        s.to_bits() - 1
    } else {
        return None;
    };
    Some(f64::from_bits(r - c.to_bits()))
}

/// [`round_near`] for any `e` that [`fast_exp_edge`] gives.
fn round_near_wide(h: f64, l: f64, e: i32) -> Option<f64> {
    if e > 1023 {
        None
    } else if e < -1022 || (e == -1022 && h <= 1.0) {
        round_near_sub(h, l, e)
    } else {
        round_near(h, l, e)
    }
}

/// `e^x`.
#[inline]
pub(super) fn exp(x: f64) -> f64 {
    if x.abs() < TINY_EXP {
        return 1.0;
    }
    // fast_exp_near
    if let Some((h, l, e)) = fast_exp(x, 0.0)
        && let Some(r) = round_near(h, l, e)
    {
        return r;
    }
    exp_rare(x)
}

/// [`exp`] where its rounding test fails (3 calls in 10^5) and outside `[-707, 709]`.
#[cold]
#[inline(never)]
fn exp_rare(x: f64) -> f64 {
    match exp_edge(x) {
        Some(r) => r,
        None => accurate::exp(x),
    }
}

/// `e^x` for the special values, where it is 0 or infinity, and outside `[-707, 709]` where the
/// rounding test passes; `None` for the arguments that [`accurate::exp`] takes.
#[inline]
fn exp_edge(x: f64) -> Option<f64> {
    if x.is_nan() {
        return Some(f64::NAN);
    }
    // Fushimi's rule starts at 710 and leaves the overflows below it to its slow phase.
    if x > MAX_ARG {
        return Some(f64::INFINITY);
    }
    if x <= -746.0 {
        return Some(0.0);
    }
    if !(-707.0..=709.0).contains(&x)
        && let Some((h, l, e)) = fast_exp_edge(x, 0.0)
    {
        return round_near_wide(h, l, e);
    }
    None
}

/// The error radius of [`exp_core`] and [`exp_reduced`] for the rounding test, relative
/// (`hi` is positive): `2^-67`, twice the bound.
pub(super) const EXP_ERR: f64 = 6.776263578034403e-21; // 2^-67

/// `ln(2)`, high and low.
const LN2_HIGH: f64 = f64::from_bits(0x3fe6_2e42_fefa_39ef);
const LN2_LOW: f64 = f64::from_bits(0x3c7a_bc9e_3b39_803f);
/// Between these, `x ln(2)` is in the range of [`fast_exp`].
const LEAST_EXP2: f64 = -1019.0;
const MOST_EXP2: f64 = 1022.0;

/// `x ln(2)` as a high and a low part, within `2^-95`, for `|x| <= 1100`.
#[inline]
fn by_ln2(x: f64) -> (f64, f64) {
    let high = x * LN2_HIGH;
    (high, two_prod_err(x, LN2_HIGH, high) + x * LN2_LOW)
}

/// `2^x`.
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn exp2(x: f64) -> f64 {
    if LEAST_EXP2 <= x && x <= MOST_EXP2 {
        let (zh, zl) = by_ln2(x);
        if let Some((h, l, e)) = fast_exp(zh, zl)
            && let Some(r) = round_near(h, l, e)
        {
            return r;
        }
    }
    exp2_rare(x)
}

/// [`exp2`] where its rounding test fails and outside `[-1019, 1022]`.
#[cold]
#[inline(never)]
fn exp2_rare(x: f64) -> f64 {
    match exp2_edge(x) {
        Some(r) => r,
        None => accurate::exp2(x),
    }
}

/// `2^x`, as [`exp_edge`].
#[inline]
fn exp2_edge(x: f64) -> Option<f64> {
    if x.is_nan() {
        return Some(f64::NAN);
    }
    if x >= 1024.0 {
        return Some(f64::INFINITY);
    }
    if x < -1076.0 {
        return Some(0.0);
    }
    if !(LEAST_EXP2..=MOST_EXP2).contains(&x) {
        let (zh, zl) = by_ln2(x);
        if let Some((h, l, e)) = fast_exp_edge(zh, zl) {
            return round_near_wide(h, l, e);
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::super::fast_check::{count, hard_cases, log_uniform, ulps, uniform};
    use super::*;
    use crate::hash::Rng;
    use scx_testkit::mp;

    /// Whether `exp(x)` takes its last phase, `accurate::exp`.
    fn is_left(x: f64) -> bool {
        let near = if (-707.0..=709.0).contains(&x) {
            fast_exp(x, 0.0).and_then(|(h, l, e)| round_near(h, l, e))
        } else {
            fast_exp_edge(x, 0.0).and_then(|(h, l, e)| round_near_wide(h, l, e))
        };
        x > -746.0 && x <= MAX_ARG && near.is_none()
    }

    /// `exp`, bit for bit, on random inputs over the whole domain and the two ends that
    /// [`fast_exp_edge`] takes, and on the hard cases if given. The reference is the
    /// multi-precision `accurate::exp`, and the test kit's `mp::exp` for the inputs that
    /// `accurate::exp` itself decides.
    fn run(n: u64) {
        let check = |x: f64| {
            let want = if is_left(x) {
                mp::exp(x).expect("a finite input")
            } else {
                accurate::exp(x)
            };
            assert_eq!(exp(x).to_bits(), want.to_bits(), "exp({x:e})");
        };
        let mut r = Rng::new(0x0e5b_f0c5);
        let mut left = 0;
        for _ in 0..n {
            let x = uniform(&mut r, -707.0, 709.0);
            check(x);
            left += u64::from(is_left(x));
        }
        println!("exp: {left} of {n} inputs left to the last phase");
        for _ in 0..n / 4 {
            check(uniform(&mut r, -746.0, -707.0));
            check(uniform(&mut r, 709.0, 710.0));
            check(log_uniform(&mut r, -60.0, 9.0));
        }
        for end in [
            -746.0,
            -745.133_219_101_941_1,
            -708.396_418_532_264_1,
            -707.0,
            709.0,
            MAX_ARG,
        ] {
            (-200..=200).for_each(|k| check(ulps(end, k)));
        }
        hard_cases("exp")
            .into_iter()
            .filter(|x| x.is_finite())
            .for_each(check);
    }

    /// `exp2` against the multi-precision `accurate::exp2`, bit for bit, over the whole domain,
    /// at the ends of the ranges and on the hard cases if given.
    fn run_exp2(n: u64) {
        let check = |x: f64| {
            let (got, want) = (exp2(x), accurate::exp2(x));
            assert_eq!(got.to_bits(), want.to_bits(), "exp2({x:e})");
        };
        let mut r = Rng::new(0x0e5b_f0c6);
        for _ in 0..n {
            check(uniform(&mut r, LEAST_EXP2, MOST_EXP2));
        }
        for _ in 0..n / 4 {
            check(uniform(&mut r, -1076.0, LEAST_EXP2));
            check(uniform(&mut r, MOST_EXP2, 1024.0));
            check(log_uniform(&mut r, -60.0, 9.0));
        }
        for end in [-1076.0, -1075.0, -1074.0, -1022.0, LEAST_EXP2, MOST_EXP2] {
            (-200..=200).for_each(|k| check(ulps(end, k)));
        }
        (-200..0).for_each(|k| check(ulps(1024.0, k)));
        hard_cases("exp2")
            .into_iter()
            .filter(|x| (-1076.0..1024.0).contains(x))
            .for_each(check);
        assert_eq!(exp2(1024.0), f64::INFINITY);
        assert_eq!(exp2(-1077.0).to_bits(), 0);
        assert!(exp2(f64::NAN).is_nan());
    }

    #[test]
    fn fast_path_changes_no_bit() {
        run(count(20_000));
        run_exp2(count(20_000));
    }

    #[test]
    #[ignore = "minutes; for release builds"]
    fn fast_path_changes_no_bit_long() {
        run(count(100_000_000));
    }
}
