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
        # Two theorems, as calls: a new tree needs no condition on the caller.
        ("lib", "overlapping_of_new"): "pub fn overlapping_of_new<B: Bounds>(boxes: &[B], q: &B, tol: Real)"
        " -> Vec<usize> { BoxTree::new(boxes).overlapping(q, tol) }",
        ("lib", "visit_of_new"): "pub fn visit_of_new<B: Bounds, T: Drop, F: FnMut(usize, &B) -> ControlFlow<T> + Drop"
        " + Unconditional>( boxes: &[B], q: &B, tol: Real, space: &mut Overlaps, visit: F, ) -> ControlFlow<T>"
        " { BoxTree::new(boxes).visit(q, tol, space, visit) }",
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
    structs={("lib", n): "box_tree" for n in ("Node", "BoxTree", "Links", "Item", "Build", "Overlaps")},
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
        "`Build::zero_tie`, `widest`, `centre`, `Item::new`, `has_negative_zero`: which value they give",
    ),
    left_out={
        "box_tree": (
            "struct Groups",
            "fn Links::of",
            "fn BoxTree::refit",
            "fn BoxTree::visit_pruned",
            "fn BoxTree::pairs",
            "fn BoxTree::self_pairs",
            "fn BoxTree::self_pairs_until",
            "fn BoxTree::groups",
            "fn BoxTree::first",
            "fn BoxTree::joined",
            "fn met",
            "fn join_if_met",
            "fn push_self_pair",
        )
    },
    complete=("box_tree",),
)
