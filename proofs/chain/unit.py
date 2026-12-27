"""What `compare.py` compares for the crate `chain`."""
from units import Unit

UNIT = Unit(
    name="chain",
    generic=True,
    rust={"chain": "crates/scx-algo/src/geom/chain.rs"},
    rattle={"lib": "proofs/chain/src/lib.rt"},
    functions={
        ("lib", "Step::along"): "chain",
        ("lib", "Step::against"): "chain",
        ("lib", "Step::walked"): "chain",
        ("lib", "meet"): "chain",
        ("lib", "joined"): "chain",
        ("lib", "total"): "chain",
        ("lib", "Fit::walked"): "chain",
        ("lib", "Fit::settle"): "chain",
        ("lib", "Chain::links"): "chain",
        ("lib", "Chain::length"): "chain",
        ("lib", "Chain::ends"): "chain",
        ("lib", "Chain::shares"): "chain",
        ("lib", "Chain::point"): "chain",
        ("lib", "Chain::place"): "chain",
        ("lib", "shared"): "chain",
        ("lib", "stretch_count"): "chain",
        ("lib", "tangent_chain_order"): "chain",
        ("lib", "Fit::rounding"): "chain",
        ("lib", "Fit::as_close"): "chain",
        ("lib", "Fit::grow"): "chain",
    },
    imports={
        "chain": {
            "VecDeque": "std::collections",
            "Point3": "scx_num::vector3d",
            "UnitVec3": "scx_num::vector3d",
            "Vec3": "scx_num::vector3d",
            "union_find": "scx_num",
        }
    },
    fixed={
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::marker::Unconditional; use core::cmp::Ordering; use'
        " core::num::MaybeNan; use core::num::casts::FloatCast; use std::collections::VecDeque; use union_find; use vectors::{"
        " FloatTests, Point3, UnitVec3, Vec3 }; type Real = MaybeNan<f64>; impl Step {} impl Fit<'_> {} impl"
        " Chain {}"},
    structs={
        ("lib", "CurveEnd"): "chain",
        ("lib", "CurveEnds"): "chain",
        ("lib", "Step"): "chain",
        ("lib", "Branches"): "chain",
        ("lib", "Piece"): "chain",
        ("lib", "Link"): "chain",
        ("lib", "Chain"): "chain",
        ("lib", "Best"): "chain",
        ("lib", "Fit"): "chain",
    },
    enums={
        ("lib", "NotOnePath"): "chain",
    },
    closures={
        ("lib", "joined"): ("ends = |s: Step| -> Option<[Point3; 2]>",),
        ("lib", "shared"): ("share = |r: Real| -> Real",),
        ("lib", "tangent_chain_order"): ("walk = |first: Step| -> Result<Vec<Step>, Branches>",),
    },
    left_out={"chain": ("<Branches as core::fmt::Display>", "<Branches as core::error::Error>", "<NotOnePath as core::fmt::Display>", "<NotOnePath as core::error::Error>")},
    different={
        ("lib", "gap_probe"): ("chain", "two loops with `least` stand for `min_by` over a `flat_map`. `Iterator::min_by` of Rattle ends only for a finite"
            " count of items, and `flat_map` takes its count from the ghost value `weighs` of the outer iterator. The `Map` of the library gives no `weighs`"),
        ("lib", "Chain::of"): ("chain", "two loops with `count` stand for `count` over a `filter` and a `flat_map`. The cause is the same as in `gap_probe`:"
            " the `IntoIterator` of an array by value does not promise its count in `sized.largest`. The loops add with `saturating_add`: Rattle does not"
            " know that two times the number of the pieces is less than 2^64"),
    },
    rattle_only={
        # Rust has the inherent `f64::total_cmp`. Only functions of `different` call it.
        ("lib", "TotalCmp"): "trait TotalCmp { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as TotalCmp>"): "impl TotalCmp for f64 { fn total_cmp(&self, other: &Self) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    consts={
        ("lib", "MAX_SHORT"): "chain",
        ("lib", "LEAST_SHARE"): "chain",
    },
    complete=("chain",),
)
