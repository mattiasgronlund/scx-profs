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
    rattle={"lib": "proofs/series/src/lib.rt"},
    functions={
        **{("lib", f"Trunc::{n}"): "series" for n in TRUNC},
        **{("lib", f"Ser::{n}"): "series" for n in SER},
        **{("lib", f"VSer::{n}"): "series" for n in VSER},
        **{("lib", f"<{of} as GnScalar>::{n}"): "series" for of in ("f64", "Ivl") for n in ("of", "is_positive", "sqrt")},
        **{("lib", f"<{of} as SeriesStorage<T>>::{n}"): "series" for of in STORES for n in ("filled", "rows", "rows_mut")},
        ("lib", "<InvSqrtSeries<T> as Default>::default"): "series",
    },
    imports={
        "series": {
            **{n: "core::ops" for n in ("Add", "Div", "Mul", "Sub")},
            **{n: "crate::error" for n in ("Limit", "NumError", "NumFailure", "Result")},
            "Ivl": "crate::interval",
            "Vec3": "crate::vector3d",
        }
    },
    fixed={},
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
    },
    unlike={
        **{
            ("lib", f"impl for <{of} as SeriesStorage<T>>"): ("series", "`T: core::fmt::Debug` is only in Rust")
            for of in STORES
        },
    },
    different={
        ("lib", "Ser::from_fn"): ("series", "`kept(items, n)` stands for `items.enumerate().take(n)`, and `zipped(a, b)` for `a.zip(b)`: the contracts of the two functions say what they give"),
        ("lib", "Ser::add_scaled"): ("series", "`kept(items, n)` stands for `items.enumerate().take(n)`, and `zipped(a, b)` for `a.zip(b)`: the contracts of the two functions say what they give"),
        ("lib", "Ser::add_scaled_from"): ("series", "`kept(items, n)` stands for `items.enumerate().take(n)`, and `zipped(a, b)` for `a.zip(b)`: the contracts of the two functions say what they give"),
        ("lib", "Ser::merge_computed"): ("series", "`kept(items, n)` stands for `items.enumerate().take(n)`, and `zipped(a, b)` for `a.zip(b)`: the contracts of the two functions say what they give"),
        ("lib", "Ser::mul"): ("series", "the closure has types and a contract"),
        ("lib", "Ser::mul_valued"): ("series", "the closure has types and a contract"),
        ("lib", "Ser::add"): ("series", "it is the same, and it calls `Ser::from_fn`"),
        ("lib", "Ser::sub"): ("series", "it is the same, and it calls `Ser::from_fn`"),
        ("lib", "Ser::masked"): ("series", "it is the same, and it calls `Ser::from_fn`"),
        ("lib", "Ser::scale"): ("series", "it is the same, and it calls `Ser::from_fn`"),
        ("lib", "Ser::inv_sqrt"): ("series", "it is the same, and it calls `Ser::add_scaled_from`"),
        ("lib", "InvSqrtSeries::update"): ("series", "it is the same, and it calls `Ser::add_scaled_from`"),
        ("lib", "VSer::times"): ("series", "it is the same, and it calls `Ser::mul`"),
        ("lib", "VSer::dot"): ("series", "it is the same, and it calls `Ser::mul`"),
        ("lib", "VSer::cross"): ("series", "it is the same, and it calls `Ser::mul`"),
        ("lib", "VSer::add"): ("series", "it is the same, and it calls `Ser::add`"),
        ("lib", "VSer::sub"): ("series", "it is the same, and it calls `Ser::sub`"),
    },
    helpers={
        ("lib", "const ONE"): "a name for `1.0`: only a function of `different` uses it",
        ("lib", "const MINUS_HALF"): "a name for `-0.5`: only a function of `different` uses it",
    },
    consts={
        ("lib", "TAYLOR"): "series",
        ("lib", "MAX_K"): "series",
        ("lib", "STORE_E"): "series",
    },
    complete=("series",),
)
