// Written for solidcorex. Apache-2.0.
//! `cbrt` and `hypot`.

use super::dd;
use super::{accurate, exact_root};
use crate::eft::{fast_two_sum, two_prod, two_prod_err};

/// `2^-290` and `2^800`, the sizes that [`cube_root`] takes.
const LEAST: f64 = f64::from_bits(0x2dd0_0000_0000_0000);
const MOST: f64 = f64::from_bits(0x71f0_0000_0000_0000);
/// `2^900` and `2^-900`, which bring any other size in that range, and their roots.
const RAISE: f64 = f64::from_bits(0x7830_0000_0000_0000);
const LOWER: f64 = f64::from_bits(0x07b0_0000_0000_0000);
const ROOT_OF_RAISE: f64 = f64::from_bits(0x52b0_0000_0000_0000);
const ROOT_OF_LOWER: f64 = f64::from_bits(0x2d30_0000_0000_0000);
/// `3 2^-16`: where the start's cube is farther from `a`, relative, [`cbrt`] does not use it.
const GAP: f64 = f64::from_bits(0x3f08_0000_0000_0000);
/// `1 + 129 2^-18`, the margin of both rounding tests, for a relative error of `2^-65`.
const CLEAR: f64 = f64::from_bits(0x3ff0_0204_0000_0000);

/// A start for the cube root of `a`, within `2^-16.2` of it relative for a normal `a`. The
/// proof uses nothing about it: [`cube_root`] measures how good it is.
#[inline]
fn cube_start(a: f64) -> f64 {
    let bits = a.to_bits();
    let field = bits >> 52;
    // 2^(i/3), with 341 thirds of the exponent's bias taken off.
    let part = match field % 3 {
        0 => 0x2aa0_0000_0000_0000,
        1 => 0x2aa4_28a2_f98d_728b,
        _ => 0x2aa9_65fe_a53d_6e3d,
    };
    let scale = f64::from_bits(part + ((field / 3) << 52));
    let z = f64::from_bits((bits & 0x000f_ffff_ffff_ffff) | 0x3ff0_0000_0000_0000);
    // A fit to the cube root on [1, 2].
    let low = 0.509_248_133_549_24 + z * 0.711_742_386_602_599_6;
    let high = 0.083_079_035_479_642_42 - z * 0.010_102_212_336_340_12;
    (low + (z * z) * (z * high - 0.293_954_118_084_835_07)) * scale
}

/// The cube root of `a` in `[2^-290, 2^800]` as `(h, l)` with `h = fl(h + l)`, and `y^3 - a`,
/// rounded, for the start `y`. With `y^3 = a (1 + g)`, the root is `y (1 + g)^(-1/3)`, by four
/// terms of its series. Where `|g| <= 3 2^-16` ([`GAP`]), the relative error is at most `2^-65`:
/// the series leaves `2^-74`, and the roundings a few units of `2^-53 |g| / 3`.
#[inline]
fn cube_root(a: f64) -> (f64, f64, f64) {
    let y = cube_start(a);
    // The division does not wait for the start.
    let share = 1.0 / a;
    let y2 = y * y;
    let y3 = y2 * y;
    let rest = two_prod_err(y2, y, y3) + two_prod_err(y, y, y2) * y;
    let d = y3 - a;
    let g = (d + rest) * share;
    // -1/3 + 2/9 g - 14/81 g^2 + 35/243 g^3
    let first = g * 0.222_222_222_222_222_22 - 0.333_333_333_333_333_3;
    let second = 0.172_839_506_172_839_5 - g * 0.144_032_921_810_699_6;
    let series = first - (g * g) * second;
    let (h, l) = fast_two_sum(y, (y * g) * series);
    (h, l, d)
}

/// The cube root, correctly rounded: that of [`cube_root`] when its start is good and its
/// rounding test passes, else [`cbrt_rare`].
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn cbrt(x: f64) -> f64 {
    let a = x.abs();
    if LEAST <= a && a <= MOST {
        let (h, l, d) = cube_root(a);
        if d.abs() <= a * GAP && h + l * CLEAR == h {
            return h.copysign(x);
        }
    }
    cbrt_rare(x)
}

/// [`cbrt`] where its rounding test fails and outside its range: the exact search. No cube root
/// is a tie.
#[cold]
#[inline(never)]
fn cbrt_rare(x: f64) -> f64 {
    if x.is_nan() {
        return f64::NAN;
    }
    let a = x.abs();
    if a == 0.0 || a == f64::INFINITY {
        return x;
    }
    // As for `hypot_rare`, the guess is near, and the search is right from any guess.
    let (scale, back) = if a > MOST {
        (LOWER, ROOT_OF_RAISE)
    } else if a < LEAST {
        (RAISE, ROOT_OF_LOWER)
    } else {
        (1.0, 1.0)
    };
    let near = a * scale;
    let (h, l, d) = cube_root(near);
    if d.abs() <= near * GAP && h + l * CLEAR == h {
        return (h * back).copysign(x);
    }
    let guess = (h * back).to_bits();
    f64::from_bits(exact_root::cube(a.to_bits() * 2, guess)).copysign(x)
}

/// `2^-90` and `2^300`, the longer sides that [`diagonal`] takes.
const SHORTEST: f64 = f64::from_bits(0x3a50_0000_0000_0000);
const LONGEST: f64 = f64::from_bits(0x52b0_0000_0000_0000);
/// `2^-60`: a shorter side of at most this part of the longer one changes nothing. [`hypot_rare`]
/// returns the longer side for it at once.
const SLIGHT: f64 = f64::from_bits(0x3c30_0000_0000_0000);
/// `2^-1000`: from here up, the root times [`DOWN`] is a normal number, and so exact.
const LOWEST: f64 = f64::from_bits(0x0170_0000_0000_0000);
/// `2^600` and `2^-600`: times one of them, any other side has a square clear of overflow and
/// of underflow.
const UP: f64 = f64::from_bits(0x6570_0000_0000_0000);
const DOWN: f64 = f64::from_bits(0x1a70_0000_0000_0000);

/// `sqrt(long^2 + short^2)` as `(h, l)` with `h = fl(h + l)`, within `2^-66` of it relative,
/// for `0 <= short <= long` and `long` in `[2^-400, 2^300]`, and up to `2^510` where `short` is
/// at least `2^-100`: [`hypot_rare`] scales to these sizes. Fushimi's `hypot_dd` without its
/// scaling, and with the last step of Rattle's `estimate::hypot` (`NOTICE`).
#[inline]
fn diagonal(long: f64, short: f64) -> (f64, f64) {
    let a = long * long;
    let b = short * short;
    let ae = two_prod_err(long, long, a);
    let be = two_prod_err(short, short, b);
    let (s, e) = fast_two_sum(a, b);
    let root = s.sqrt();
    // s - root^2 exactly: the remainder of a square root is a double.
    let p = root * root;
    let left = (s - p) - two_prod_err(root, root, p);
    let rest = left + (e + ae + be);
    // Newton's step; its division does not wait for the rest.
    fast_two_sum(root, rest * (0.5 / root))
}

/// `sqrt(x^2 + y^2)` without overflow or underflow on the way, correctly rounded: the
/// double-double root of [`diagonal`] when its rounding test passes, else [`hypot_rare`].
#[inline]
#[expect(
    clippy::manual_range_contains,
    reason = "the two comparisons stay as in the copy that is proved"
)]
pub(super) fn hypot(x: f64, y: f64) -> f64 {
    let (a, b) = (x.abs(), y.abs());
    let (long, short) = if a > b { (a, b) } else { (b, a) };
    // A NaN fails the range as `long`, and the test against `SLIGHT` as `short`.
    if SHORTEST <= long && long <= LONGEST {
        if short == 0.0 {
            return long;
        }
        if long * SLIGHT < short {
            let (h, l) = diagonal(long, short);
            if h + l * CLEAR == h {
                return h;
            }
        }
    }
    hypot_rare(a, b)
}

/// [`hypot`] of the sizes `a` and `b`, where its rounding test fails and outside its range: the
/// exact search, which also decides ties.
#[cold]
#[inline(never)]
fn hypot_rare(a: f64, b: f64) -> f64 {
    if a == f64::INFINITY || b == f64::INFINITY {
        return f64::INFINITY;
    }
    if a.is_nan() || b.is_nan() {
        return f64::NAN;
    }
    let (long, short) = if a > b { (a, b) } else { (b, a) };
    if short <= long * SLIGHT {
        return long;
    }
    // The guess is within a double or two. The search is right from any guess, but from a far
    // one it does not end in any useful time.
    let (up, down) = if long > LONGEST {
        (DOWN, UP)
    } else if long < SHORTEST {
        (UP, DOWN)
    } else {
        (1.0, 1.0)
    };
    let (h, l) = diagonal(long * up, short * up);
    if long >= LOWEST && h + l * CLEAR == h {
        return h * down;
    }
    let guess = (h * down).to_bits();
    f64::from_bits(exact_root::diagonal(
        long.to_bits() * 2,
        short.to_bits() * 2,
        guess,
    ))
}

/// The unit vector `(x, y) / sqrt(x^2 + y^2)`, each component correctly rounded (to nearest,
/// ties to even), for finite `x` and `y` not both zero; any magnitude (no overflow or
/// underflow on the way). PF1607, research 95 D1.
///
/// With `mx` the larger magnitude and `mn` the smaller:
/// - `mn <= 2^-60 mx` (also `mn = 0`): the ratio `t = mn / mx` is at most `2^-60`, so the
///   true components are `sign 1 / sqrt(1 + t^2)`, within `2^-121` below 1 (and 1 rounds
///   them: the half-gap below 1 is `2^-54`), and `sign t (1 - e)` with `0 <= e <= 2^-121`.
///   The second is `t` correctly rounded (one division) unless a midpoint lies in
///   `(t (1 - e), t]`: for a normal result none can (a quotient of two 53-bit significands
///   that is not a midpoint lies at least `2^-108` relative from one, and none is one, a
///   midpoint having 54 significant bits); for a subnormal one the gap from a midpoint to
///   any other such quotient is at least `2^-1128`, above `t e < 2^-1143`, so only `t`
///   equal to a midpoint matters, decided exactly ([`accurate::is_midpoint_ratio`]), and
///   rounds toward zero (the true value lies just below it).
/// - otherwise, scaled by `2^-exponent(mx)` (exact: both scaled values are normal), the
///   double-double root `(h, l)` of the sum of the exact squares (as [`hypot`]), and each
///   component `c / (h + l)` in double-double, rounded once when its test ([`UNIT_ERR`])
///   passes. When it fails (within about `2^-98` of a midpoint), the exact search
///   ([`accurate::unit_exact`]) compares `c^2` with `mid^2 (x^2 + y^2)` for the midpoints
///   either side, exactly: one deterministic answer, decided as part of the algorithm.
pub(crate) fn unit2(x: f64, y: f64) -> (f64, f64) {
    let (a, b) = (x.abs(), y.abs());
    let x_larger = a >= b;
    let (mx, mn) = if x_larger { (a, b) } else { (b, a) };
    let (big, small) = if mn <= mx * dd::pow2(-60) {
        let t = mn / mx;
        let small = if t < f64::MIN_POSITIVE && t > 0.0 && accurate::is_midpoint_ratio(mn, mx, t) {
            // t is a midpoint, rounded to even; the true value lies just below it.
            accurate::below_midpoint(mn, mx, t)
        } else {
            t
        };
        (1.0, small)
    } else {
        let k = -dd::exponent(mx);
        let (sx, sn) = (dd::scale(mx, k), dd::scale(mn, k));
        let sum = dd::add(two_prod(sx, sx), two_prod(sn, sn));
        let root = dd::sqrt(sum);
        let comp = |c: f64| {
            let (qh, ql) = dd::div((c, 0.0), root);
            dd::round_or(qh, ql, UNIT_ERR, || accurate::unit_exact(c, sx, sn, qh))
        };
        (comp(sx), comp(sn))
    };
    let (ux, uy) = if x_larger { (big, small) } else { (small, big) };
    (ux.copysign(x), uy.copysign(y))
}

/// The relative error of [`unit2`]'s double-double quotient, twice its bound of `2^-99`.
///
/// The root is within `2^-103`: the squares are exact, their sum (both positive) within
/// `2^-104`, and the root's Newton step from a correctly rounded `sqrt` within `2^-104` more
/// (its residual is exact to `2^-106` of the sum, the correction's division and the step's
/// truncation, below `2^-108`, add little). The division's correction step adds below `2^-104`
/// (its residual exact to `2^-106`, the root's low part and the final division).
const UNIT_ERR: f64 = 3.155_443_620_884_047_2e-30; // 2^-98

#[cfg(test)]
mod tests {
    use super::super::fast_check::{count, hard_cases, log_uniform, ulps};
    use super::*;
    use crate::hash::Rng;

    /// `cbrt` against the exact reference, bit for bit. Its start must be good on all of its
    /// range, or the exact search would take the common inputs.
    fn check(x: f64, rare: &mut u64) {
        let got = cbrt(x);
        if x.is_nan() || x == 0.0 || x.is_infinite() {
            assert_eq!(
                got.to_bits(),
                if x.is_nan() { f64::NAN } else { x }.to_bits()
            );
            return;
        }
        let a = x.abs();
        let want = accurate::cbrt_exact(a, got.abs()).copysign(x);
        assert_eq!(got.to_bits(), want.to_bits(), "cbrt({x:e})");
        if (LEAST..=MOST).contains(&a) {
            let (h, l, d) = cube_root(a);
            assert!(d.abs() <= a * GAP, "the start at {x:e} leaves {d:e}");
            *rare += u64::from(h + l * CLEAR != h);
        }
    }

    fn run(n: u64) {
        let mut rare = 0;
        let mut r = Rng::new(0x2195_CB27);
        for i in 0..n {
            let x = match i % 4 {
                // every finite double, subnormals included
                0 => loop {
                    let v = f64::from_bits(r.next_u64());
                    if v.is_finite() {
                        break v;
                    }
                },
                // the cubic's scales
                1 => log_uniform(&mut r, -60.0, 60.0),
                // near exact cubes, where the root sits on or next to a double
                2 => {
                    let k = (r.next_u64() % (1 << 17)) as f64 + 1.0;
                    let c = dd::scale(k * k * k, (r.next_u64() % 600) as i32 - 300);
                    ulps(c, (r.next_u64() % 9) as i64 - 4)
                }
                // near the ends of each binade of m and of 2^r
                _ => {
                    let e = (r.next_u64() % 2000) as i32 - 1000;
                    ulps(dd::pow2(e), (r.next_u64() % 64) as i64 - 32)
                }
            };
            check(x, &mut rare);
        }
        println!("cbrt: the rounding test failed for {rare} of {n}");
        assert!(rare < n / 200 + 10);
        for x in hard_cases("cbrt") {
            check(x, &mut rare);
        }
    }

    #[test]
    fn cbrt_rounds_correctly() {
        run(count(20_000));
    }

    /// `hypot` against the reference, bit for bit: random pairs over the exponent range
    /// (subnormals and the scaled paths included), Pythagorean pairs whose root is a
    /// double, and pairs `(3k, 4k)` whose root `5k` is a midpoint (a tie to even).
    #[test]
    fn hypot_rounds_correctly() {
        let mut r = Rng::new(0x2195_4790);
        let check = |a: f64, b: f64| {
            // (the reference leaves zeros and infinities to C99)
            let Some(want) = scx_testkit::mp::hypot(a, b) else {
                return;
            };
            assert_eq!(hypot(a, b).to_bits(), want.to_bits(), "hypot({a:e}, {b:e})");
        };
        for i in 0..count(20_000) {
            let a = log_uniform(&mut r, -1074.0, 1023.0);
            let b = match i % 3 {
                0 => log_uniform(&mut r, -1074.0, 1023.0),
                1 => ulps(a.abs(), (r.next_u64() % 1_000_000) as i64),
                _ => a * log_uniform(&mut r, -62.0, 0.0),
            };
            check(a, b);
        }
        for _ in 0..count(2_000) {
            // k odd with 5k in [2^53, 2^54): 3k and 4k are doubles, 5k a midpoint.
            let k = ((r.next_u64() % (1 << 50)) | 1) as f64 + 1_801_439_850_948_198.0;
            let e = (r.next_u64() % 1800) as i32 - 900;
            let (a, b) = (dd::scale(3.0 * k, e), dd::scale(4.0 * k, e));
            check(a, b);
            check(dd::scale(3.0, e), dd::scale(4.0, e));
        }
    }

    /// `unit2` against the exact reference, bit for bit, component by component: random
    /// pairs over the exponent range (subnormals, the scaled path and the `2^-60` branch),
    /// pairs one ulp apart, Pythagorean pairs (exact units), lengths past `f64::MAX`, and
    /// tiny ratios whose quotient is a subnormal midpoint (the exact check).
    #[test]
    fn unit2_rounds_correctly() {
        let mut r = Rng::new(0x1607_2d17);
        let check = |a: f64, b: f64| {
            let (ux, uy) = unit2(a, b);
            for (c, got) in [(a, ux), (b, uy)] {
                let want = scx_testkit::mp::unit_component(c, a, b).unwrap();
                assert_eq!(
                    got.to_bits(),
                    want.to_bits(),
                    "unit2({a:e}, {b:e}) at {c:e}"
                );
            }
        };
        for i in 0..count(20_000) {
            let a = log_uniform(&mut r, -1074.0, 1023.0);
            let b = match i % 4 {
                0 => log_uniform(&mut r, -1074.0, 1023.0),
                1 => ulps(a.abs(), (r.next_u64() % 1_000) as i64),
                2 => a * log_uniform(&mut r, -70.0, 0.0),
                _ => log_uniform(&mut r, -3.0, 3.0),
            };
            check(a, b);
        }
        for (a, b) in [
            (3.0, 4.0),
            (-5.0, 12.0),
            (f64::MAX, f64::MAX),
            (-f64::MAX, f64::MAX / 3.0),
            (1.0, f64::MIN_POSITIVE),
            (5e-324, 5e-324),
            (5e-324, 0.0),
            (0.0, -7.0),
            // 3 2^-1074 / 2 = 1.5 2^-1074: a subnormal midpoint; the unit lies just below.
            (2.0, 3.0 * 5e-324),
            (-2.0, -5.0 * 5e-324),
            (4.0, 6.0 * 5e-324),
        ] {
            check(a, b);
            check(b, a);
        }
    }

    /// The long run (release): `FMATH_FAST_N` inputs and the hard cases.
    #[test]
    #[ignore = "long: run in release with FMATH_FAST_N and FMATH_HARD_DIR"]
    fn cbrt_rounds_correctly_long() {
        run(count(100_000_000));
    }
}
