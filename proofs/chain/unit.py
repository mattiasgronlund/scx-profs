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
        ("lib", "Fit::reached"): "chain",
        ("lib", "Fit::next_fit"): "chain",
        ("lib", "gap_probe"): "chain",
        ("lib", "Fit::grow"): "chain",
        ("lib", "Chain::of"): "chain",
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
        ("lib", "Grown"): "chain",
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
    rattle_only={
        # Rust has the inherent `f64::total_cmp`. The value here is the value of `f64::total_cmp` for the same bits.
        ("lib", "TotalCmp"): "trait TotalCmp { fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as TotalCmp>"): "impl TotalCmp for f64 { fn total_cmp(&self, other: &Self) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    consts={
        ("lib", "MAX_SHORT"): "chain",
        ("lib", "LEAST_SHARE"): "chain",
    },
    not_proved=(
        "`Chain::of`: which path is the closest one, for a reach whose square is not a finite number, for a reach below 0, and for 2^32 pieces or"
        " more. For the first the promise is false: with gaps of 1e200 the totals are infinite, and `Chain::of` gives the first path that it finds",
        "`Chain::of`: that it gives a chain for each order of the pieces where it gives one for one order, if the pieces are at the border of a rounded"
        " sum. `each_order` in `proofs/AnyOrder.antt` proves this for all other pieces: one path is clear (`IsClear`: the exact sum of each other way"
        " is above that of the path by more than 20 roundings for each piece and 2^-1000), and the exact sum of the lengths is below the largest double"
        " by its roundings. At the border, `Ambiguous` or `TooLong` for the other order needs the promise on `total` below. `same_answer` in"
        " `proofs/Listing.antt` says that two chains for two orders are the same path, but for the direction and for the start of a loop, for a reach"
        " of 2^-600 or more",
        "`total`: that it takes the least number first, thus that the sum is the same for each order of its terms. The contract gives the sum in some"
        " order, for the length of a chain and for the sum of the gaps. `sort_by` needs one order for all pairs, and `total_cmp` promises none for a NaN",
        "`Chain::point` at the place that `Chain::place` gives, for a chain of more than one straight piece. The clause `back` of `place` says for one"
        " piece that the point is the nearest one, but for 2^-41 of the size. For more pieces the promise is false: a place that is one rounding too"
        " large is on the other side of a gap. On the x axis, a piece from 0 to 3 and a piece from 3.5 to 187.5 give (3.5, 0, 0) for (3, 0, 0). A true"
        " limit must add the gaps at the joints, and must bound the way along each link by its length",
    ),
    complete=("chain",),
)
