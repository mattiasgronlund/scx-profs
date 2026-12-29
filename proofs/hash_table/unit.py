# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `hash_table`."""
from units import Unit

UNIT = Unit(
    name="hash_table",
    generic=True,
    rust={"hash_table": "crates/scx-algo/src/hash_table.rs"},
    rattle={"lib": "proofs/hash_table/src/lib.rt"},
    functions={("lib", name): "hash_table" for name in ("voxel_along", "wide_growth", "make_room", "grown_capacity", "gap_histogram_index")}
    | {
        ("lib", f"{owner}::{name}"): "hash_table"
        for owner, names in {
            "BucketItem": ("is_removed",),
            "HashTable": (
                "new",
                "init_size",
                "inc_max_item_count",
                "buckets",
                "bucket_items",
                "capacity",
                "first_used_bucket",
                "bucket_count",
                "used_bucket_count",
                "total_bucket_item_count",
                "used_bucket_item_count",
                "removed_bucket_item_count",
                "add",
                "rec",
                "remove",
            ),
            "<ObjsInVoxels<T> as Default>": ("default",),
            "ObjsInVoxels": (
                "new",
                "voxel_count",
                "set_size",
                "inc_max_item_count",
                "point_items",
                "len",
                "is_empty",
                "hash_table",
                "counts",
                "bbox",
                "removed_point_item_count",
                "point_capacity",
                "map_indices_to_voxel_index",
                "map_voxel_index_to_indices",
                "map_point_to_voxel",
                "map_voxel_index_to_bbox",
                "find_point_items",
                "reached",
                "reserve",
                "place",
                "remove",
                "find_coincident_pairs",
            ),
        }.items()
        for name in names
    },
    imports={
        "hash_table": {
            "Invalid": "scx_num::error",
            "Limit": "scx_num::error",
            "MAX_ALLOC_BYTES": "scx_num::limits",
            "try_filled": "scx_num::limits",
            "Extent3d": "scx_num::extent3d",
            "FixedState": "scx_base::hash",
            "HashSet": "std::collections",
            "RangeInclusive": "core::ops",
            "Point3": "scx_num::math",
            "NumError": "scx_num",
            "Result": "scx_num",
        }
    },
    # `f64::next_up` and `f64::next_down` for `Real`, which has none of the two.
    fixed={},
    rattle_only={
        ("lib", "Steps"): "trait Steps: Copy { fn next_up(self) -> Self; fn next_down(self) -> Self; }",
        ("lib", "<f64 as Steps>"): "impl Steps for f64"
        " { fn next_up(self) -> Self { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) }"
        " fn next_down(self) -> Self { MaybeNan::new(f64::from_bits(self.to_bits()).next_down()) } }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use core::num::casts::FloatCast; use core::ops::RangeInclusive;'
        " use errors::limits::{MAX_ALLOC_BYTES, try_filled}; use errors::{Invalid, Limit, NumError, Result}; use extents::Extent3d;"
        " use hash::FixedState; use ranges::FloatTests; use std::collections::HashSet; use vectors::Point3;"
        " type Real = MaybeNan<f64>; impl BucketItem {} impl HashTable {} impl<T: Copy + PartialEq> ObjsInVoxels<T> {}"
    },
    structs={("lib", n): "hash_table" for n in ("BucketItem", "HashTable", "PointItem", "Placed", "VoxelHit", "FindPairsOptions", "CoincidentPairs", "ObjsInVoxels")},
    impls={("lib", "<ObjsInVoxels<T> as Default>"): ("hash_table", ())},
    closures={("lib", "ObjsInVoxels::map_voxel_index_to_bbox"): ("end = |lo: Real, hi: Real, i: usize, n: usize| -> Real",)},
    consts={("lib", n): "hash_table" for n in ("MAX_ITEMS_PER_ADD", "CORNER_VOXELS", "GAP_HISTOGRAM_BUCKETS")},
    different={
        ("lib", "ObjsInVoxels::add"): ("hash_table", "it is the same, and it calls `ObjsInVoxels::add_within`"),
        ("lib", "ObjsInVoxels::add_within"): ("hash_table", "the product of the three widths of the block is written out for `.iter().map(..).product()`, and three loops with a counter `n` stand for `held.iter_mut().zip(block)`: the contracts of `product` and `flat_map` do not say enough for the proof"),
    },
    complete=("hash_table",),
)
