# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `split_tree`."""
from units import Unit

UNIT = Unit(
    name="split_tree",
    generic=True,
    rust={"split_tree": "crates/scx-algo/src/split_tree.rs"},
    rattle={"lib": "proofs/split_tree/src/lib.rt"},
    functions={
        ("lib", f"{owner}::{name}"): "split_tree"
        for owner, names in {
            "NodeId": ("index",),
            "Node": ("new", "diagonal_squared", "middle", "bbox", "children", "is_leaf", "height", "item"),
            "<SplitTree<T> as Default>": ("default",),
            "SplitTree": ("new", "with_capacity", "push", "leaf", "split", "get", "root", "nodes", "len", "is_empty"),
        }.items()
        for name in names
    },
    imports={"split_tree": {"Extent3d": "scx_num::extent3d", "Point3": "scx_num::vector3d"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use std::marker::Model;'
        " use extents::Extent3d; use vectors::Point3; ghost { from std.List use map };"
        " type Real = MaybeNan<f64>; impl NodeId {} impl<T> Node<T> {} impl<T> SplitTree<T> {}"
    },
    structs={("lib", n): "split_tree" for n in ("NodeId", "Node", "SplitTree")},
    impls={("lib", "<SplitTree<T> as Default>"): ("split_tree", ())},
    rattle_only={("lib", "<SplitTree<T> as Model>"): "impl<T> Model for SplitTree<T> {}"},
    complete=("split_tree",),
)
