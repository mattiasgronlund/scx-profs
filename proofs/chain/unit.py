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
        ("lib", "tangent_chain_order"): "chain",
        ("lib", "stretch_count"): "chain",
        ("lib", "meet"): "chain",
        ("lib", "gap_probe"): "chain",
        ("lib", "joined"): "chain",
        ("lib", "total"): "chain",
        ("lib", "Fit::walked"): "chain",
        ("lib", "Fit::rounding"): "chain",
        ("lib", "Fit::as_close"): "chain",
        ("lib", "Fit::grow"): "chain",
        ("lib", "Fit::settle"): "chain",
        ("lib", "Chain::of"): "chain",
        ("lib", "Chain::links"): "chain",
        ("lib", "Chain::length"): "chain",
        ("lib", "Chain::ends"): "chain",
        ("lib", "Chain::shares"): "chain",
        ("lib", "Chain::point"): "chain",
        ("lib", "Chain::place"): "chain",
        ("lib", "shared"): "chain",
    },
    imports={
        "chain": {
            "VecDeque": "std::collections",
            "Point3": "scx_num::vector3d",
            "UnitVec3": "scx_num::vector3d",
            "Vec3": "scx_num::vector3d",
        }
    },
    closures={
        ("lib", "tangent_chain_order"): ("walk = |first: Step| -> Result<Vec<Step>, Branches>",),
        ("lib", "joined"): ("ends = |s: Step| -> Option<[Point3; 2]>",),
        ("lib", "shared"): ("share = |r: Real| -> Real",),
    },
    fixed={
        ("lib", "<f64 as TotalCmp>::total_cmp"): "fn total_cmp(&self, other: &Self) -> Ordering { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::num::MaybeNan; use core::num::casts::FloatCast; use std::collections::VecDeque; use vectors::{FloatTests, Point3, UnitVec3, Vec3}; type Real = MaybeNan<f64>; trait TotalCmp {} impl TotalCmp for Real {} impl Step {} impl Fit<\'_> {} impl Chain {}'
    },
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
    partial=(
        ("lib", "tangent_chain_order"),
    ),
    left_out={"chain": ("<Branches as core::fmt::Display>", "<Branches as core::error::Error>", "<NotOnePath as core::fmt::Display>", "<NotOnePath as core::error::Error>")},
    complete=("chain",),
)
