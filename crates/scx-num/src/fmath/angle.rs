// Written for solidcorex. Apache-2.0.
//! The fast paths of `atan`, `atan2`, `asin` and `acos`, proved in Rattle
//! (`proofs/fmath_angle`).

use super::atan_table::ATAN_PARTS;
use super::dd::at;
use super::inverse::{acos_rare, asin_rare, atan_rare, atan2_rare};
use crate::eft::{fast_two_sum, two_prod_err};

/// `1.5 2^46`: a double of at most 1 plus this is rounded to a multiple of 1/64, whose number is
/// in the low bits.
const SHIFT: f64 = 105_553_116_266_496.0;
const THIRD: f64 = f64::from_bits(0x3fd5_5555_5555_5555);
const FIFTH: f64 = f64::from_bits(0x3fc9_9999_9999_999a);
const SEVENTH: f64 = f64::from_bits(0x3fc2_4924_9249_2492);
const NINTH: f64 = f64::from_bits(0x3fbc_71c7_1c71_c71c);
/// `pi/2` and `pi` in two parts.
const QUARTER_HIGH: f64 = f64::from_bits(0x3ff9_21fb_5444_2d18);
const QUARTER_LOW: f64 = f64::from_bits(0x3c91_a626_3314_5c07);
const HALF_HIGH: f64 = f64::from_bits(0x4009_21fb_5444_2d18);
const HALF_LOW: f64 = f64::from_bits(0x3ca1_a626_3314_5c07);
/// `1 + 129 2^-14`: the factor of the low part in the rounding tests. It allows an error of
/// `127 2^-68` of the result, a little less than `2^-61`.
const CLEAR: f64 = f64::from_bits(0x3ff0_2040_0000_0000);

const ONE: f64 = 1.0;
/// `2^-27`: the smallest argument of the fast paths of `atan`, `asin` and `acos`.
const TINY: f64 = 7.450_580_596_923_828e-9;
/// The largest double below `sqrt(1/2)`.
const DIAGONAL: f64 = f64::from_bits(0x3fe6_a09e_667f_3bcc);

/// `high + low + sign atan(n/d)` as a pair, for `n <= d`: `high + low` is 0, `pi/2` or `pi`,
/// `sign` is 1 or -1, and it is 1 if `high` is 0.
///
/// With `t = n/d` and `c` the multiple of 1/64 nearest to it, `atan(t) = atan(c) + atan(u)` for
/// `u = (t - c)/(1 + t c)`. For `y = (t - c)/(1 + c^2)` and `s = c y` the divisor is
/// `(1 + c^2)(1 + s)`, so `u = y - y s/(1 + s)`, and `(1 - s)(1 + s^2)(1 + s^4)` is
/// `(1 - s^8)/(1 + s)`. So one division is enough.
#[inline]
fn turned(n: f64, d: f64, high: f64, low: f64, sign: f64) -> (f64, f64) {
    let (q, rest) = ratio(n, d);
    placed(q, rest, high, low, sign)
}

/// [`turned`] for the ratio `q + rest`.
#[inline]
fn placed(q: f64, rest: f64, high: f64, low: f64, sign: f64) -> (f64, f64) {
    let shifted = q + SHIFT;
    let c = shifted - SHIFT;
    let [ah, al, gh, gl] = at(&ATAN_PARTS, (shifted.to_bits() & 127) as usize).map(f64::from_bits);
    let off = q - c;
    let y = off * gh;
    let yl = two_prod_err(off, gh, y) + (off * gl + rest * gh);
    let (h, e) = fast_two_sum(high, sign * ah);
    let (h, f) = fast_two_sum(h, sign * y);
    let small = al + beyond(c, y, yl);
    fast_two_sum(h, (e + f) + (low + sign * small))
}

/// `n/d` as a double and the rest.
#[inline]
fn ratio(n: f64, d: f64) -> (f64, f64) {
    let inverse = 1.0 / d;
    let q = n * inverse;
    let p = q * d;
    (q, ((n - p) - two_prod_err(q, d, p)) * inverse)
}

/// `atan(u) - y` for `u = z/(1 + c z)` and `z = y + yl`.
#[inline]
fn beyond(c: f64, y: f64, yl: f64) -> f64 {
    let s = c * y;
    let s2 = s * s;
    let bend = (y * s) * ((1.0 - s) * ((1.0 + s2) * (1.0 + s2 * s2)));
    let u = y - bend;
    let v = u * u;
    let cube = (u * v) * ((THIRD - v * FIFTH) + (v * v) * (SEVENTH - v * NINTH));
    (yl * (1.0 - 2.0 * s) - bend) - cube
}

/// The arctangent, correctly rounded: [`turned`] when its rounding test passes, else
/// [`atan_rare`].
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn atan(x: f64) -> f64 {
    let a = x.abs();
    if 7.450_580_596_923_828e-9 <= a && a <= 1.152_921_504_606_847e18 {
        let (h, l) = if a <= 1.0 {
            turned(a, 1.0, 0.0, 0.0, 1.0)
        } else {
            turned(1.0, a, QUARTER_HIGH, QUARTER_LOW, -1.0)
        };
        if h + l * CLEAR == h {
            return h.copysign(x);
        }
    }
    atan_rare(x)
}

/// The angle of the point `(x, y)`, correctly rounded, as [`atan`].
#[inline]
pub(super) fn atan2(y: f64, x: f64) -> f64 {
    let (a, b) = (y.abs(), x.abs());
    let steep = a > b;
    let (n, d) = if steep { (b, a) } else { (a, b) };
    if 3.054_936_363_499_605e-151 <= n
        && d <= 3.273_390_607_896_142e150
        && d * 8.673_617_379_884_035e-19 <= n
    {
        let (high, low) = if steep {
            (QUARTER_HIGH, QUARTER_LOW)
        } else if x < 0.0 {
            (HALF_HIGH, HALF_LOW)
        } else {
            (0.0, 0.0)
        };
        let sign = if steep == (x < 0.0) { 1.0 } else { -1.0 };
        let (h, l) = turned(n, d, high, low, sign);
        if h + l * CLEAR == h {
            return h.copysign(y);
        }
    }
    atan2_rare(y, x)
}

/// `c = sqrt(u - z^2)` as `s` and `m`: it is near `s (1 + m)`, and `m` is near `(c^2 - s^2)/(2 s^2)`.
///
/// `1 - a^2` has two such forms: `u = 1`, `z = a`, and `u = 2 v`, `z = v` for `v = 1 - a`, which
/// is exact from 1/2.
#[inline]
fn other_leg(u: f64, z: f64) -> (f64, f64) {
    let p = z * z;
    let (h, e) = fast_two_sum(u, -p);
    let s = h.sqrt();
    let s2 = s * s;
    let errors = two_prod_err(z, z, p) + two_prod_err(s, s, s2);
    // The division starts last: earlier, it would hold up the one in `ratio`.
    (s, 0.5 * (((h - s2) + (e - errors)) / s2))
}

/// `a/c` for `c = sqrt(1 - a^2)`, as [`ratio`], for `a <= DIAGONAL`.
#[inline]
fn flat(a: f64) -> (f64, f64) {
    let (s, m) = other_leg(1.0, a);
    let (q, rest) = ratio(a, s);
    (q, rest - q * m)
}

/// `c/a` for `c = sqrt(1 - a^2)`, as [`ratio`], for `a` above `DIAGONAL`.
#[inline]
fn steep(a: f64) -> (f64, f64) {
    let v = 1.0 - a;
    let (s, m) = other_leg(v + v, v);
    let (q, rest) = ratio(s, a);
    (q, rest + q * m)
}

/// The arcsine, correctly rounded, as [`atan`].
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn asin(x: f64) -> f64 {
    let a = x.abs();
    if TINY <= a && a < 1.0 {
        let (h, l) = if a <= DIAGONAL {
            let (q, rest) = flat(a);
            placed(q, rest, 0.0, 0.0, 1.0)
        } else {
            let (q, rest) = steep(a);
            placed(q, rest, QUARTER_HIGH, QUARTER_LOW, -1.0)
        };
        if h + l * CLEAR == h {
            return h.copysign(x);
        }
    }
    asin_rare(x)
}

/// `acos(x)` as a pair, for `a = |x|` from `TINY` and below 1.
#[inline]
fn obtuse_or_acute(x: f64, a: f64) -> (f64, f64) {
    // Not by a branch: the signs of the arguments have no pattern, and a wrong guess costs 4 ns.
    let sign = ONE.copysign(x);
    if a <= DIAGONAL {
        let (q, rest) = flat(a);
        placed(q, rest, QUARTER_HIGH, QUARTER_LOW, -sign)
    } else {
        let (q, rest) = steep(a);
        let high = if x < 0.0 { HALF_HIGH } else { 0.0 };
        let low = if x < 0.0 { HALF_LOW } else { 0.0 };
        placed(q, rest, high, low, sign)
    }
}

/// `pi/2 - x` as a pair. For `|x| < TINY` it is within `2^-82` of `acos(x)`.
#[inline]
fn before_quarter(x: f64) -> (f64, f64) {
    let (h, e) = fast_two_sum(QUARTER_HIGH, -x);
    fast_two_sum(h, e + QUARTER_LOW)
}

/// The arccosine, correctly rounded, as [`atan`].
#[inline]
pub(super) fn acos(x: f64) -> f64 {
    let a = x.abs();
    if a < 1.0 {
        let (h, l) = if a < TINY {
            before_quarter(x)
        } else {
            obtuse_or_acute(x, a)
        };
        if h + l * CLEAR == h {
            return h;
        }
    }
    acos_rare(x)
}

#[cfg(test)]
mod tests {
    use super::super::dd::pow2;
    use super::super::fast_check::{count, hard_cases, log_uniform, ulps, uniform};
    use super::*;
    use crate::hash::Rng;

    /// `asin` and `acos` against their slow paths, bit for bit.
    fn run_sines(n: u64) {
        let one = |x: f64| {
            for x in [x, -x] {
                let (got, want) = (asin(x), asin_rare(x));
                assert_eq!(got.to_bits(), want.to_bits(), "asin({x:e})");
                let (got, want) = (acos(x), acos_rare(x));
                assert_eq!(got.to_bits(), want.to_bits(), "acos({x:e})");
            }
        };
        let mut failed = 0;
        let mut r = Rng::new(0x2195_ac05);
        for i in 0..n {
            let x = match i % 4 {
                0 => uniform(&mut r, 0.0, 1.0),
                // Near 1, where acos(x) is about sqrt(2 (1 - x)).
                1 => 1.0 - log_uniform(&mut r, -54.0, 0.0).abs(),
                // Near the limit between the two forms.
                2 => ulps(DIAGONAL, (r.next_u64() % 4097) as i64 - 2048),
                _ => log_uniform(&mut r, -60.0, 0.0),
            };
            one(x);
            let a = x.abs();
            if (TINY..1.0).contains(&a) {
                let (h, l) = obtuse_or_acute(x, a);
                failed += u64::from(h + l * CLEAR != h);
            }
        }
        println!("acos: the rounding test failed for {failed} of {n}");
        assert!(failed < n / 50 + 10);
        for x in [1.0, DIAGONAL, TINY, 0.5, f64::MIN_POSITIVE] {
            for i in -200..=200 {
                one(ulps(x, i));
            }
        }
        for name in ["asin", "acos"] {
            for x in hard_cases(name) {
                one(x);
            }
        }
        for x in [0.0, 5e-324, 2.0, f64::MAX, f64::INFINITY, f64::NAN] {
            one(x);
        }
        assert_eq!(asin(-0.0).to_bits(), (-0.0_f64).to_bits());
        assert_eq!(acos(1.0).to_bits(), 0);
        assert_eq!(acos(-1.0).to_bits(), HALF_HIGH.to_bits());
    }

    #[test]
    fn sines_change_no_bit() {
        run_sines(count(20_000));
    }

    #[test]
    #[ignore = "minutes; for release builds"]
    fn sines_change_no_bit_long() {
        run_sines(count(100_000_000));
    }

    /// `atan` and `atan2` against the paths that they had alone before, bit for bit.
    fn run(n: u64) {
        let one = |x: f64| {
            assert_eq!(atan(x).to_bits(), atan_rare(x).to_bits(), "atan({x:e})");
        };
        // Each point with its mirror images.
        let two = |y: f64, x: f64| {
            for (y, x) in [(y, x), (-y, x), (y, -x), (-y, -x), (x, y), (x, -y)] {
                let (got, want) = (atan2(y, x), atan2_rare(y, x));
                assert_eq!(got.to_bits(), want.to_bits(), "atan2({y:e}, {x:e})");
            }
        };
        let mut failed = 0;
        let mut r = Rng::new(0x0a7a_4e20);
        for i in 0..n {
            let most = if i % 2 == 0 { 70.0 } else { 7.0 };
            let x = log_uniform(&mut r, -most, most);
            one(x);
            let a = x.abs();
            if a <= 1.0 {
                let (h, l) = turned(a, 1.0, 0.0, 0.0, 1.0);
                failed += u64::from(a >= 1e-8 && h + l * CLEAR != h);
            }
            let scale = log_uniform(&mut r, -400.0, 400.0);
            two(x * scale, scale);
        }
        println!("atan: the rounding test failed for {failed} of {n}");
        assert!(failed < n / 100 + 10);
        // Each entry of the table, the limits between two entries, and their inverses.
        for j in 0..=128 {
            for i in -3..=3_i64 {
                let t = ulps(f64::from(j) / 128.0, if j == 0 { i.abs() } else { i });
                one(t);
                one(1.0 / t);
                two(t, 1.0);
                two(3.0 * t, 3.0);
            }
        }
        // The limits of the fast paths.
        for x in [pow2(-27), pow2(60), f64::MAX, f64::MIN_POSITIVE] {
            (-200..=0).for_each(|i| one(ulps(x, i)));
        }
        for e in [-500, 0, 440, 500] {
            let d = pow2(e);
            for t in [1.0, pow2(-60), pow2(-61)] {
                (-5..=5).for_each(|i| two(ulps(d * t, i), d));
            }
        }
        for name in ["atan", "atan2"] {
            for x in hard_cases(name) {
                one(x);
                two(x, 1.0);
            }
        }
        let odd = [0.0, 1.0, 5e-324, f64::MAX, f64::INFINITY, f64::NAN];
        for y in odd {
            one(y);
            one(-y);
            for x in odd {
                two(y, x);
            }
        }
        assert_eq!(atan(-0.0).to_bits(), (-0.0_f64).to_bits());
        assert_eq!(atan2(0.0, -1.0).to_bits(), HALF_HIGH.to_bits());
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
