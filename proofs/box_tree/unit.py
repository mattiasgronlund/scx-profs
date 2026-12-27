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
            "Overlaps::new",
            "Node::children",
            "BoxTree::len",
            "BoxTree::is_empty",
            "BoxTree::bounds",
            "Groups::root",
            "Groups::join",
            "Links::of",
            "BoxTree::first",
        )
    }
    | {
            ("lib", "<Extent1d as Bounds>::lo"): "box_tree",
            ("lib", "<Extent1d as Bounds>::hi"): "box_tree",
            ("lib", "<Extent1d as Bounds>::union"): "box_tree",
            ("lib", "<Extent1d as Bounds>::are_disjoint"): "box_tree",
            ("lib", "<Extent2d as Bounds>::lo"): "box_tree",
            ("lib", "<Extent2d as Bounds>::hi"): "box_tree",
            ("lib", "<Extent2d as Bounds>::union"): "box_tree",
            ("lib", "<Extent2d as Bounds>::are_disjoint"): "box_tree",
            ("lib", "<Extent3d as Bounds>::union"): "box_tree",
        }
    | {
        ("lib", n): "box_tree"
        for n in (
            "has_nan",
            "has_negative_zero",
            "Item::new",
            "Build::zero_tie",
            "Item::key",
            "widest",
            "Build::union_in_order",
            "Build::split",
            "union_of",
            "BoxTree::at",
            "BoxTree::items",
            "BoxTree::unplaced",
            "BoxTree::walk",
            "BoxTree::descend",
            "BoxTree::visit_pruned",
            "BoxTree::pairs",
            "BoxTree::joined",
            "push_self_pair",
            "BoxTree::refit",
            "partition",
            "Build::subtree",
            "BoxTree::new",
            "BoxTree::overlapping_in",
            "BoxTree::visit",
            "BoxTree::self_pairs_until",
            "BoxTree::self_pairs",
            "BoxTree::overlapping",
            "<Extent3d as Bounds>::lo",
            "<Extent3d as Bounds>::hi",
            "<Extent3d as Bounds>::are_disjoint",
            "centre",
            "met",
            "join_if_met",
            "BoxTree::groups",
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
        # `key as usize` (rule 140).
        ("lib", "low_half"): "fn low_half(key: u128) -> usize { (key % (1 << 64)) as usize }",
        # Two theorems, as calls: a new tree needs no condition on the caller.
        ("lib", "overlapping_of_new"): "fn overlapping_of_new<B: Bounds>(boxes: &[B], q: &B, tol: Real)"
        " -> Vec<usize> { BoxTree::new(boxes).overlapping(q, tol) }",
        ("lib", "visit_of_new"): "fn visit_of_new<B: Bounds, T>(boxes: &[B], q: &B, tol: Real,"
        " space: &mut Overlaps, visit: impl FnMut(usize, &B) -> ControlFlow<T>) -> ControlFlow<T>"
        " { BoxTree::new(boxes).visit(q, tol, space, visit) }",
        # `items.try_for_each(f)`: the contract in `core` does not say in which state `f` ends (rule 143).
        ("lib", "try_for_each"): "fn try_for_each<I: Iterator, T>"
        "(items: mut I, f: &mut impl FnMut(I::Item) -> ControlFlow<T>) -> ControlFlow<T> { while let Some(item) = items.next()"
        " { if let ControlFlow::Break(stop) = f(item) { return ControlFlow::Break(stop); } } ControlFlow::Continue(()) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::marker::Unconditional; use core::num::MaybeNan; use'
        " core::ops::ControlFlow; use extents::{ Extent2d, Extent3d }; use ranges::Extent1d; use vectors::{"
        " Axis, Axis2 }; ghost { from RattleIeee.Float use Float }; ghost { from RattleOwnership.References"
        " use RefValue }; ghost { from Rattle.core.types use ops - flow - ControlFlow as ops_flow_ControlFlow"
        " }; ghost { from Rattle.box_tree.types use BoxTree as box_tree_BoxTree }; type Real = MaybeNan<f64>;"
        " impl<B> Node<B> {} impl Groups {} impl Links {} impl Item {} impl<B: Bounds> Build<'_, B> {} impl"
        " Overlaps {} impl<B: Bounds> BoxTree<B> {}",
    },
    structs={("lib", n): "box_tree" for n in ("Node", "BoxTree", "Links", "Item", "Build", "Overlaps", "Groups")},
    # The closure of `walk` is a `struct` in Rattle, whose contract says what its end leaves in `found` (rule 143).
    rattle_only={
        ("lib", "<Finding<'f> as Drop>"): "impl<'f> Drop for Finding<'f> { fn drop(&mut self); }",
        ("lib", "<Finding<'f> as FnMut<(usize, T)>>"): "impl<'f, T: Copy> FnMut<(usize, T)> for Finding<'f>"
        " { type Output = ControlFlow<()>; fn call_mut(&mut self, x: (usize, T)) -> ControlFlow<()>"
        " { self.found.push(x.0); ControlFlow::Continue(()) } }",
    },
    consts={
        ("lib", "NONE"): "box_tree",
        ("lib", "LEAF"): "box_tree",
    },
    trait_consts={("lib", "Bounds::axes"): "AXES"},
    traits={("lib", "Bounds"): ("box_tree", ("Axis", "AXES", "lo", "hi", "union", "are_disjoint"), ())},
    impls={
        ("lib", "<Extent1d as Bounds>"): ("box_tree", ()),
        ("lib", "<Extent2d as Bounds>"): ("box_tree", ()),
        ("lib", "<Extent3d as Bounds>"): ("box_tree", ()),
    },
    helpers={
        ("lib", "const INFINITY"): "no code uses it",
        ("lib", "struct Finding"): "`BoxTree::walk` uses it in place of a closure (rule 143)",
    },
    partial=(
        ("lib", "union_of"),
    ),
    not_proved=(
        "`Item::new`: that the centre is 0 past the last axis. The library of Rattle does not have two laws for `zip`: `Zips` does not say that"
        " the left item that `Zip::next` drops keeps its value, and `Zip` has a model, so `dropped` says nothing about the slots that stay",
    ),
    complete=("box_tree",),
)
