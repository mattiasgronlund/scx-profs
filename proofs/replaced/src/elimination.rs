// Written for solidcorex. Apache-2.0.
//! `eliminate4` and `inverse4` with the `iter_mut`, `skip`, `zip` and `enumerate` of `proofs/krawczyk`, against those of Rust with the ones of `core`.
use crate::Bits;

const OP: &str = "elimination";
#[derive(Debug)]
pub enum NumFailure {
    Singular { measure: f64 },
}
#[derive(Debug)]
pub struct NumError(f64);
impl NumError {
    fn failed(_: &str, failure: NumFailure) -> Self {
        let NumFailure::Singular { measure } = failure;
        Self(measure)
    }
}

/// The text of Rust. `check.py` writes the two files.
mod rust {
    use super::{NumError, NumFailure, OP};
    include!("elimination_rust.in");
    pub fn eliminate<const W: usize>(a: &mut [[f64; W]; 4]) -> Result<(), NumError> {
        eliminate4(a)
    }
}
/// The text of Rattle.
mod ours {
    use super::{NumError, NumFailure, OP};
    include!("elimination_ours.in");
    pub fn eliminate<const W: usize>(a: &mut [[f64; W]; 4]) -> Result<(), NumError> {
        eliminate4(a)
    }
}

fn bits<const W: usize>(a: &[[f64; W]; 4]) -> Vec<u64> {
    a.iter().flatten().map(|x| x.bits()).collect()
}

/// The result of the two functions, and the matrix after them.
fn both<const W: usize>(a: [[f64; W]; 4]) -> [(Option<u64>, Vec<u64>); 2] {
    let (mut x, mut y) = (a, a);
    let (p, q) = (rust::eliminate(&mut x), ours::eliminate(&mut y));
    [(p.err().map(|e| e.0.bits()), bits(&x)), (q.err().map(|e| e.0.bits()), bits(&y))]
}

pub fn run(rounds: u64) {
    let mut state = 0x9e37_79b9_7f4a_7c15_u64;
    let mut draw = || {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        state
    };
    let special = [0.0, -0.0, 1.0, -1.0, f64::INFINITY, f64::NEG_INFINITY, f64::NAN, 5e-324, f64::MAX, 1e-14, 0.5];
    let (mut calls, mut different, mut solved) = (0_u64, 0_u64, 0_u64);
    for round in 0..rounds {
        // Numbers in [-1, 1), small integers, small integers and special numbers, and numbers with random bits.
        let mut number = || {
            let r = draw();
            match round % 4 {
                0 => (r >> 11) as f64 / (1_u64 << 52) as f64 - 1.0,
                2 if r % 8 == 0 => special[(r >> 8) as usize % special.len()],
                1 | 2 => (r >> 60) as f64 - 7.0,
                _ => f64::from_bits(r),
            }
        };
        let five = [[(); 5]; 4].map(|row| row.map(|()| number()));
        let eight = [[(); 8]; 4].map(|row| row.map(|()| number()));
        let four = [[(); 4]; 4].map(|row| row.map(|()| number()));
        for [x, y] in [both(five), both(eight)] {
            calls += 1;
            different += u64::from(x != y);
            solved += u64::from(x.0.is_none());
        }
        let [x, y] = [rust::inverse4(&four), ours::inverse4(&four)].map(|r| r.map(|m| bits(&m)).map_err(|e| e.0.bits()));
        calls += 1;
        different += u64::from(x != y);
        solved += u64::from(x.is_ok());
    }
    println!("elimination\tthe same bits\t{calls}\t{different}\t");
    assert!(rounds < 100 || solved > calls / 10, "only {solved} of {calls} matrices have a result");
}
