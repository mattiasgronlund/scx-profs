"""The unit of `proofs/series` for `compare.py`."""
from units import Unit

SER = (
    "constant", "at", "set",

)
TRUNC = ("new", "computing", "skipping", "bit", "computes", "computed_mask", "degree", "s", "e")
VSER = ("constant", )
STORES = ("[[T; STORE_E + 1]; MAX_S + 1]", "Box<[[T; STORE_E + 1]]>")  # Each type that is a `SeriesStorage<T>`.

UNIT = Unit(
    name="series",
    generic=True,
    rust={"series": "crates/scx-num/src/series.rs"},
    rattle={"lib": "proofs/series/src/lib.rt", "rt_kept": "proofs/series/src/kept.rt"},
    functions={
        **{("lib", f"Trunc::{n}"): "series" for n in TRUNC},
        **{("lib", f"Ser::{n}"): "series" for n in SER},
        **{("lib", f"VSer::{n}"): "series" for n in VSER},
        **{("lib", f"<{of} as GnScalar>::{n}"): "series" for of in ("f64", "Ivl") for n in ("of", "is_positive", "sqrt")},
        **{("lib", f"<{of} as SeriesStorage<T>>::{n}"): "series" for of in STORES for n in ("filled", "rows", "rows_mut")},
        ("lib", "<InvSqrtSeries<T> as Default>::default"): "series",
    }
    | {("lib", n): "series" for n in ("Ser::from_fn", "Ser::add_scaled", "Ser::add_scaled_from", "Ser::merge_computed", "Ser::mul", "Ser::mul_valued", "Ser::add", "Ser::sub", "Ser::masked", "Ser::scale", "Ser::inv_sqrt", "InvSqrtSeries::update", "VSer::times", "VSer::dot", "VSer::cross", "VSer::add", "VSer::sub",)},
    imports={
        "series": {
            **{n: "core::ops" for n in ("Add", "Div", "Mul", "Sub")},
            **{n: "crate::error" for n in ("Limit", "NumError", "NumFailure", "Result")},
            "Ivl": "crate::interval",
            "Vec3": "crate::vector3d",
        }
    },
    fixed={
        ("rt_kept", "kept"): "fn kept<I>(iter: I, left: usize) -> Kept<I> { Kept { iter, count: 0, left } }",
        ("rt_kept", "zipped"): "fn zipped<A, B: IntoIterator>(left: A, right: B) -> Zipped<A, B::IntoIter> { Zipped { left, right: right.into_iter() } }",
    },
    rattle_only={
        ("rt_kept", "Kept"): "struct Kept<I> { iter: I, count: usize, left: usize }",
        ("rt_kept", "Zipped"): "struct Zipped<A, B> { left: A, right: B }",
        ("rt_kept", "<Kept<I> as Iterator>"): "impl<T, I: Iterator<Item = T> + Unconditional> Iterator for Kept<I> { type Item = (usize, T);"
        " fn next(&mut self) -> Option<(usize, T)> { if self.left == 0 { return None; } self.left -= 1; let item = self.iter.next()?;"
        " let index = self.count; self.count = index.wrapping_add(1); Some((index, item)) } }",
        ("rt_kept", "<Zipped<A, B> as Iterator>"): "impl<T: Drop + Unconditional, U, A: Iterator<Item = T> + Unconditional, B: Iterator<Item = U> + Unconditional>"
        " Iterator for Zipped<A, B> { type Item = (T, U);"
        " fn next(&mut self) -> Option<(T, U)> { let left = self.left.next()?; let right = self.right.next()?; Some((left, right)) } }",
        ("rt_kept", "<Kept<I> as Model>"): "impl<I> Model for Kept<I> { }",
        ("rt_kept", "<Zipped<A, B> as Model>"): "impl<A, B> Model for Zipped<A, B> { }",
        ("rt_kept", "<Kept<I> as Drop>"): "impl<I: Drop + Unconditional> Drop for Kept<I> { fn drop(&mut self); }",
        ("rt_kept", "<Zipped<A, B> as Drop>"): "impl<A: Drop + Unconditional, B: Drop + Unconditional> Drop for Zipped<A, B> { fn drop(&mut self); }",
    },
    closures={("lib", f"Ser::{n}"): ("from_fn(|i: usize, k: usize| -> T",) for n in ("mul", "mul_valued")},
    structs={("lib", n): "series" for n in ("Trunc", "Ser", "InvSqrtSeries", "VSer")},
    traits={
        ("lib", "GnScalar"): ("series", ("Storage", "JOINT_OFFSET", "of", "is_positive", "sqrt"), ("core::fmt::Debug",)),
        ("lib", "SeriesStorage"): ("series", ("filled", "rows", "rows_mut"), ("core::fmt::Debug",)),
    },
    impls={
        ("lib", "<f64 as GnScalar>"): ("series", ()),
        ("lib", "<Ivl as GnScalar>"): ("series", ()),
        ("lib", "<InvSqrtSeries<T> as Default>"): ("series", ()),
        ("lib", "<Ser<T> as Copy>"): ("series", ()),
        ("lib", "<VSer<T> as Copy>"): ("series", ()),
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast; use'
        " core::ops::{ Add, Div, Mul, Sub }; use errors::{ Limit, NumError, NumFailure, Result }; use"
        " interval::Ivl; use vectors::Vec3; mod kept; use kept::{ kept, zipped }; type Real = MaybeNan<f64>;"
        " impl Trunc {} impl<T: GnScalar> Ser<T> {} impl<T: GnScalar> InvSqrtSeries<T> {} impl<T: GnScalar>"
        " VSer<T> {}",
        "rt_kept": "use core::marker::Model;",
    },
    unlike={
        **{
            ("lib", f"impl for <{of} as SeriesStorage<T>>"): ("series", "`T: core::fmt::Debug` is only in Rust")
            for of in STORES
        },
    },
    consts={
        ("lib", "TAYLOR"): "series",
        ("lib", "MAX_K"): "series",
        ("lib", "STORE_E"): "series",
    },
    complete=("series",),
    not_proved=(
        "`InvSqrtSeries::update`: that calls by rising degree give the coefficients of `Ser::inv_sqrt` bit for bit is proved for `f64` only (`calls_on_doubles`)."
        " It is open on `Ivl`: there, `calls_enclose` says that both hold one real series with y * y * x = 1",
    ),
)
