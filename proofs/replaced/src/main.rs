// Written for solidcorex. Apache-2.0.
//! Compares the functions that only the Rattle texts have with those of `f64` in Rust. `check.py` writes `texts.rs` and `rows.rs`.
//!
//! Each line of the output has a function, a case, the calls, the differences, and the bits of the first arguments that differ.
use std::cell::Cell;
use std::cmp::Ordering;
use std::hint::black_box;
use std::ops::Neg;
use std::panic::catch_unwind;

mod elimination;
mod rows;
mod texts;

/// `MaybeNan<f64>` of Rattle, with only the functions that it has there. A text that uses another one does not compile.
#[derive(Clone, Copy, Debug, PartialEq, PartialOrd)]
pub struct MaybeNan<T>(T);
pub type Real = MaybeNan<f64>;

/// The NaNs whose bits `to_bits` can give, by their place. `None` is for the bits of the argument.
const NANS: [Option<u64>; 5] = [
    None,
    Some(0x7ff8_0000_0000_0000),
    Some(0xfff8_0000_0000_0000),
    Some(0x7ff0_0000_0000_0001),
    Some(0xffff_ffff_ffff_ffff),
];
thread_local! {
    static NAN: Cell<usize> = const { Cell::new(0) };
    static QUIET: Cell<bool> = const { Cell::new(false) };
}

impl Real {
    pub const fn new(x: f64) -> Real {
        MaybeNan(x)
    }
    pub fn abs(self) -> Real {
        MaybeNan(self.0.abs())
    }
    /// The contract of Rattle says: the bits of a NaN are those of any NaN.
    pub fn to_bits(self) -> u64 {
        match NANS[NAN.get()] {
            Some(bits) if self.0.is_nan() => bits,
            _ => self.0.to_bits(),
        }
    }
}
impl Neg for Real {
    type Output = Real;
    fn neg(self) -> Real {
        MaybeNan(-self.0)
    }
}
impl PartialEq<f64> for Real {
    fn eq(&self, other: &f64) -> bool {
        self.0 == *other
    }
}
impl PartialOrd<f64> for Real {
    fn partial_cmp(&self, other: &f64) -> Option<Ordering> {
        self.0.partial_cmp(other)
    }
}

/// The result of a function. The type of the proofs does not tell the bits of a NaN, so all NaNs are the same here.
pub trait Bits {
    fn bits(self) -> u64;
}
impl Bits for f64 {
    fn bits(self) -> u64 {
        if self.is_nan() { u64::MAX } else { self.to_bits() }
    }
}
impl Bits for Real {
    fn bits(self) -> u64 {
        self.0.bits()
    }
}
impl Bits for bool {
    fn bits(self) -> u64 {
        self.into()
    }
}
impl Bits for Ordering {
    fn bits(self) -> u64 {
        self as i8 as u64
    }
}

pub struct Numbers {
    special: Vec<f64>,
    draws: u64,
}

impl Numbers {
    fn new(draws: u64) -> Self {
        let inf = black_box(f64::INFINITY);
        let mut special = vec![0.0, 5e-324, 1e-310, f64::MIN_POSITIVE, f64::MIN_POSITIVE.next_down(), f64::MIN_POSITIVE.next_up()];
        special.extend([1.0, 1.0_f64.next_up(), 1.0_f64.next_down(), 0.5, 1.5, 3.0, 1e300, f64::MAX, f64::MAX.next_down(), inf, inf - inf]);
        special.extend([f64::NAN, f64::from_bits(0x7ff0_0000_0000_0001), f64::from_bits(0x7ff8_0000_0000_0123)]);
        special.extend(special.clone().iter().map(|x| f64::from_bits(x.to_bits() ^ (1 << 63))));
        Self { special, draws }
    }

    /// Gives `f` all triples of the special numbers, and then triples of numbers with random bits, with a special number in some of them.
    fn each(&self, mut f: impl FnMut(bool, [f64; 3])) {
        for &x in &self.special {
            for &y in &self.special {
                for &z in &self.special {
                    f(true, [x, y, z]);
                }
            }
        }
        let mut state = 0x9e37_79b9_7f4a_7c15_u64;
        let mut draw = || {
            state ^= state << 13;
            state ^= state >> 7;
            state ^= state << 17;
            state
        };
        for _ in 0..self.draws {
            let which = draw() as usize;
            let mut xs = [(); 3].map(|()| f64::from_bits(draw()));
            if which % 4 == 0 {
                xs[which / 4 % 3] = self.special[which / 16 % self.special.len()];
            }
            f(false, xs);
        }
    }
}

#[derive(Default)]
struct Count {
    calls: u64,
    different: u64,
    first: Option<[f64; 3]>,
}

impl Count {
    fn see(&mut self, same: bool, xs: [f64; 3]) {
        self.calls += 1;
        if !same {
            self.different += 1;
            self.first.get_or_insert(xs);
        }
    }

    fn print(&self, row: usize, case: &str) {
        let first = self.first.map_or(String::new(), |xs| xs.map(|x| format!("{:016x}", x.to_bits())).join(" "));
        println!("{row}\t{case}\t{}\t{}\t{first}", self.calls, self.different);
    }
}

/// Compares `ours` with `rust` for one row of `texts.rs`.
pub fn compare<A: Bits, B: Bits>(row: usize, numbers: &Numbers, ours: impl Fn([Real; 3]) -> A, rust: impl Fn([f64; 3]) -> B) {
    let [mut same, mut other] = [(); 2].map(|()| Count::default());
    numbers.each(|_, xs| {
        let want = rust(black_box(xs)).bits();
        for nan in 0..NANS.len() {
            if nan == 0 || xs.iter().any(|x| x.is_nan()) {
                NAN.set(nan);
                let is_same = ours(xs.map(Real::new)).bits() == want;
                if nan == 0 { same.see(is_same, xs) } else { other.see(is_same, xs) }
            }
        }
    });
    NAN.set(0);
    same.print(row, "the same bits");
    other.print(row, "a NaN with other bits");
}

/// Like [`compare`], for a function of Rust that panics for some numbers.
pub fn compare_or_panic<A: Bits, B: Bits>(row: usize, numbers: &Numbers, panics: impl Fn([f64; 3]) -> bool, ours: impl Fn([Real; 3]) -> A, rust: impl Fn([f64; 3]) -> B + Copy + std::panic::RefUnwindSafe) {
    let [mut same, mut other] = [(); 2].map(|()| Count::default());
    numbers.each(|special, xs| {
        if special {
            QUIET.set(true);
            let want = catch_unwind(|| rust(black_box(xs)).bits()).ok();
            QUIET.set(false);
            assert_eq!(want.is_none(), panics(xs), "row {row}: `panics` of `check.py` is not the condition of Rust for {xs:?}");
        }
        if panics(xs) {
            other.see(false, xs);
        } else {
            same.see(ours(xs.map(Real::new)).bits() == rust(black_box(xs)).bits(), xs);
        }
    });
    same.print(row, "the same bits");
    other.print(row, "Rust panics");
}

fn main() {
    let draws = std::env::args().nth(1).map_or(20_000_000, |n| n.parse().expect("the number of draws"));
    let hook = std::panic::take_hook();
    std::panic::set_hook(Box::new(move |info| {
        if !QUIET.get() {
            hook(info);
        }
    }));
    rows::all(&Numbers::new(draws));
    elimination::run(draws / 20);
}
