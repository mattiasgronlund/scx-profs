"""The unit of `proofs/jet_surface` for `compare.py`: `crates/scx-num/src/jet/surface.rs` and `jet/curve.rs`."""
from units import Unit

UNIT = Unit(
    name="jet_surface",
    generic=True,
    rust={"surface": "crates/scx-num/src/jet/surface.rs", "curve": "crates/scx-num/src/jet/curve.rs"},
    rattle={"lib": "proofs/jet_surface/src/lib.rt"},
    functions={("lib", f"SurfaceJet::{n}"): "surface" for n in ("from_fn", "order", "point", "get", "get_mut", "map")},
    imports={
        "surface": {},
        "curve": {
            **{n: "crate::vector2d" for n in ("Point2", "Vec2")},
            **{n: "crate::vector3d" for n in ("Point3", "Vec3")},
        },
    },
    fixed={},
    heads={
        "lib": '#![never_panics] #![targets("x86_64-linux")] use core::num::MaybeNan; use vectors::{Point2, Point3, Vec2, Vec3};'
        " type Real = MaybeNan<f64>; impl<V: Copy, const D: usize> SurfaceJet<V, D> {}",
    },
    structs={("lib", "SurfaceJet"): "surface", ("lib", "CurveJet"): "curve", ("lib", "CurveJet2"): "curve"},
    traits={},
    impls={},
    left_out={"surface": ("fn SurfaceJet::iter",)},
    complete=("surface", "curve"),
    different={},
    helpers={
        ("lib", "fn SurfaceJet::iter"): "it has the text of `iter` in Rust, but `D.saturating_sub(i)` stands for `D - i`. `specs/Triangle.antt` has its laws",
    },
    not_proved=(
        "`SurfaceJet::iter`: its copy has `D.saturating_sub(i)` for `D - i`, because `flat_map` takes only a closure without a condition, and `D - i` has the condition `i <= D`, that the range gives."
        " `specs/Triangle.antt` proves that the two are the same number for each such `i`",
        "`SurfaceJet::iter`: that the walk ends. The contract is for each list of items that ends with `None`. The items that come before that are not described",
        "that `map` drops `f`: the contract of the closure does not say that",
    ),
)
