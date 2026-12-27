# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `sort`."""
from units import Unit

UNIT = Unit(
    name="sort",
    generic=True,
    rust={"sort": "crates/scx-algo/src/sort.rs"},
    rattle={"lib": "proofs/sort/src/lib.rt"},
    functions={
        ("lib", "Order::cmp"): "sort",
        ("lib", "sort"): "sort",
        ("lib", "sorted_indices"): "sort",
        ("lib", "insert_sorted"): "sort",
    },
    imports={"sort": {"Ordering": "core::cmp"}},
    fixed={},
    heads={"lib": '#![targets("x86_64-linux")] use std::cmp::Ordering; impl Order {}'},
    enums={("lib", "Order"): "sort"},
    closures={("lib", "sorted_indices"): ("sort_by(|a: &usize, b: &usize| -> Ordering",)},
    complete=("sort",),
)
