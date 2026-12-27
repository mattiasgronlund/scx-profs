# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `box_tree`."""
from units import Unit

UNIT = Unit(
    name="box_tree",
    generic=True,
    rust={"box_tree": "crates/scx-algo/src/box_tree.rs"},
    rattle={"lib": "proofs/box_tree/src/lib.rt"},
    functions={
        ("lib", n): "box_tree"
        for n in (
            "Node::children",
            "has_nan",
            "has_negative_zero",
            "union_of",
            "centre",
            "Item::new",
            "Item::key",
            "widest",
            "partition",
            "Build::subtree",
            "Build::zero_tie",
            "Build::union_in_order",
            "Build::split",
            "Overlaps::new",
            "BoxTree::new",
            "BoxTree::len",
            "BoxTree::is_empty",
            "BoxTree::bounds",
            "BoxTree::at",
            "BoxTree::items",
            "BoxTree::unplaced",
            "BoxTree::overlapping",
            "BoxTree::overlapping_in",
            "BoxTree::walk",
            "BoxTree::visit",
            "BoxTree::descend",
            "Groups::root",
            "Groups::join",
            "Links::of",
            "BoxTree::refit",
            "BoxTree::visit_pruned",
            "BoxTree::pairs",
            "BoxTree::self_pairs",
            "BoxTree::self_pairs_until",
            "BoxTree::first",
            "BoxTree::joined",
            "met",
            "join_if_met",
            "push_self_pair",
        )
    },
    imports={
        "box_tree": {
            "ControlFlow": "core::ops",
            "Axis": "scx_num::vector3d",
            "Axis2": "scx_num::vector2d",
            "Extent1d": "scx_num::extent1d",
            "Extent2d": "scx_num::extent2d",
            "Extent3d": "scx_num::extent3d",
        }
    },
    fixed={
        # `key as usize`.
        ("lib", "low_half"): "fn low_half(key: u128) -> usize { (key % (1 << 64)) as usize }",
        # `items.try_for_each(f)`: the contract in `core` does not say in which state `f` ends.
        ("lib", "try_for_each"): "fn try_for_each<I: Iterator + Drop, T: Drop, F: FnMut(I::Item) -> ControlFlow<T>"
        " + Unconditional>( mut items: I, f: &mut F, ) -> ControlFlow<T> { while let Some(item) = items.next()"
        " { if let ControlFlow::Break(stop) = f(item) { return ControlFlow::Break(stop); } } ControlFlow::Continue(()) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::marker::Unconditional; use core::num::MaybeNan;'
        " use core::ops::ControlFlow; use extents::{Extent2d, Extent3d}; use ranges::Extent1d;"
        " use vectors::{Axis, Axis2}; type Real = MaybeNan<f64>;",
    },
    structs={("lib", n): "box_tree" for n in ("Node", "BoxTree", "Links", "Item", "Build", "Overlaps", "Groups")},
    traits={("lib", "Bounds"): ("box_tree", ("Axis", "axes", "lo", "hi", "union", "are_disjoint"), ("const AXES",))},
    impls={
        ("lib", "<Extent1d as Bounds>"): ("box_tree", ("const AXES",)),
        ("lib", "<Extent2d as Bounds>"): ("box_tree", ("const AXES",)),
        ("lib", "<Extent3d as Bounds>"): ("box_tree", ("const AXES",)),
    },
    # The closure of `walk` is a `struct` in Rattle, whose contract says what its end leaves in `found`.
    rattle_only={
        ("lib", "<Finding<'f> as Drop<m>>"): "impl<'f, level m> Drop<m> for Finding<'f> { fn drop(&mut self); }",
        ("lib", "<Finding<'f> as FnMut<m, (usize, T)>>"): "impl<'f, level m, T: Copy> FnMut<m, (usize, T)> for Finding<'f>"
        " { type Output = ControlFlow<()>; fn call_mut(&mut self, x: (usize, T)) -> ControlFlow<()>"
        " { self.found.push(x.0); ControlFlow::Continue(()) } }",
    },
    not_proved=(
        "`BoxTree::groups`: the state before its first loop and the step of its last loop are open, so its promise is open",
        "`BoxTree::new`: that it gives a tree (the goal `returns-clause-tree` is open, so the queries are proved only"
        " for a tree that has the invariant)",
        "`Build::subtree`, `Build::split`, `Build::union_in_order`: which box and which order they give (proved: they end,"
        " do not panic, and keep the places of each old node)",
        "`Build::zero_tie`, `widest`, `centre`, `Item::new`, `has_negative_zero`: which value they give",
    ),
    left_out={
        "box_tree": (
            "fn BoxTree::groups",
        )
    },
    complete=("box_tree",),
)
