# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `hash_table`."""
from units import Unit

UNIT = Unit(
    name="hash_table",
    generic=True,
    rust={"hash_table": "crates/scx-algo/src/hash_table.rs"},
    rattle={"lib": "proofs/hash_table/src/lib.rt"},
    functions={("lib", name): "hash_table" for name in ("voxel_along", "add_unique", "grown_capacity", "gap_histogram_index")}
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
                "place",
                "add",
            ),
        }.items()
        for name in names
    },
    imports={
        "hash_table": {
            "Invalid": "scx_num::error",
            "Limit": "scx_num::error",
            "Extent3d": "scx_num::extent3d",
            "Point3": "scx_num::math",
            "NumError": "scx_num",
            "Result": "scx_num",
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use errors::{Invalid, Limit, NumError, Result}; use extents::Extent3d; use ranges::FloatTests; use vectors::Point3;"
        " type Real = MaybeNan<f64>; impl BucketItem {} impl HashTable {} impl<T: Copy + PartialEq> ObjsInVoxels<T> {}"
    },
    structs={("lib", n): "hash_table" for n in ("BucketItem", "HashTable", "PointItem", "Placed", "VoxelHit", "ObjsInVoxels")},
    impls={("lib", "<ObjsInVoxels<T> as Default>"): ("hash_table", ())},
    left_out={
        "hash_table": (
            "fn HashTable::remove",
            "struct FindPairsOptions",
            "struct CoincidentPairs",
            "fn ObjsInVoxels::remove",
            "fn ObjsInVoxels::find_coincident_pairs",
        )
    },
    closures={("lib", "ObjsInVoxels::map_voxel_index_to_bbox"): ("end = |lo: Real, hi: Real, i: usize, n: usize| -> Real",)},
    consts={("lib", n): "hash_table" for n in ("MAX_ITEMS_PER_ADD", "GAP_HISTOGRAM_BUCKETS")},
    complete=("hash_table",),
)
