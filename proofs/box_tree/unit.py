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
        ("lib", "overlapping_of_new"): "fn overlapping_of_new<B: Bounds>(boxes: &[B], q: &B, tol: Real)"
        " -> Vec<usize> { BoxTree::new(boxes).overlapping(q, tol) }",
        ("lib", "visit_of_new"): "fn visit_of_new<B: Bounds, T>(boxes: &[B], q: &B, tol: Real,"
        " space: &mut Overlaps, visit: impl FnMut(usize, &B) -> ControlFlow<T>) -> ControlFlow<T>"
        " { BoxTree::new(boxes).visit(q, tol, space, visit) }",
        # `items.try_for_each(f)`: the contract in `core` does not say in which state `f` ends.
        ("lib", "try_for_each"): "fn try_for_each<I: Iterator, T, F: FnMut(I::Item) -> ControlFlow<T> >"
        "(items: mut I, f: &mut F) -> ControlFlow<T> { while let Some(item) = items.next()"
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
    # The closure of `walk` is a `struct` in Rattle, whose contract says what its end leaves in `found`.
    rattle_only={
        ("lib", "<Finding<'f> as Drop>"): "impl<'f> Drop for Finding<'f> { fn drop(&mut self); }",
        ("lib", "<Finding<'f> as FnMut<(usize, T)>>"): "impl<'f, T: Copy> FnMut<(usize, T)> for Finding<'f>"
        " { type Output = ControlFlow<()>; fn call_mut(&mut self, x: (usize, T)) -> ControlFlow<()>"
        " { self.found.push(x.0); ControlFlow::Continue(()) } }",
    },
    different={
        ("lib", "has_nan"): ("box_tree", "`B::axes()` stands for the constant `B::AXES`, because a constant of a trait cannot have a contract"),
        ("lib", "has_negative_zero"): ("box_tree", "`B::axes()` stands for the constant `B::AXES`, because a constant of a trait cannot have a contract"),
        ("lib", "Item::new"): ("box_tree", "`B::axes()` stands for the constant `B::AXES`, because a constant of a trait cannot have a contract"),
        ("lib", "Build::zero_tie"): ("box_tree", "`B::axes()` stands for the constant `B::AXES`, because a constant of a trait cannot have a contract"),
        ("lib", "Item::key"): ("box_tree", "`cast_signed` and `cast_unsigned` stand for `as i64` and `as u64`, which do the same to the bits"),
        ("lib", "widest"): ("box_tree", "`Real::new(*hi - lo)` stands for `hi - lo`: the differences are of the type `f64` there"),
        ("lib", "Build::union_in_order"): ("box_tree", "`low_half(key)`, which is `(key % 2^64) as usize`, stands for `key as usize`"),
        ("lib", "Build::split"): ("box_tree", "`low_half(key)`, which is `(key % 2^64) as usize`, stands for `key as usize`, and `B::axes()` for `B::AXES`"),
        ("lib", "union_of"): ("box_tree", "its closure or iterator has `Drop` or `Unconditional` in a place that no rule covers"),
        ("lib", "BoxTree::at"): ("box_tree", "its closure or iterator has `Drop` or `Unconditional` in a place that no rule covers"),
        ("lib", "BoxTree::items"): ("box_tree", "its closure or iterator has `Drop` or `Unconditional` in a place that no rule covers"),
        ("lib", "BoxTree::unplaced"): ("box_tree", "its closure or iterator has `Drop` or `Unconditional` in a place that no rule covers"),
        ("lib", "BoxTree::walk"): ("box_tree", "the `struct` `Finding` stands for the closure that puts `i` in `found`"),
        ("lib", "BoxTree::descend"): ("box_tree", "the function `try_for_each` of this file stands for the one of `Iterator`"),
        ("lib", "BoxTree::visit_pruned"): ("box_tree", "a `for` loop with `?` stands for `try_for_each`"),
        ("lib", "BoxTree::pairs"): ("box_tree", "two `for` loops stand for `for_each`"),
        ("lib", "BoxTree::joined"): ("box_tree", "a `for` loop with `one` stands for `all`"),
        ("lib", "push_self_pair"): ("box_tree", "the closure has the type parameter `F` in place of `impl FnMut`"),
        ("lib", "BoxTree::refit"): ("box_tree", "`B::axes()` stands for the constant `B::AXES`, because a constant of a trait cannot have a contract"),
        ("lib", "partition"): ("box_tree", "it is the same, and it calls `Item::key`"),
        ("lib", "Build::subtree"): ("box_tree", "it is the same, and it calls `union_of`"),
        ("lib", "BoxTree::new"): ("box_tree", "it is the same, and it calls `Item::new`"),
        ("lib", "BoxTree::overlapping_in"): ("box_tree", "it is the same, and it calls `BoxTree::walk`"),
        ("lib", "BoxTree::visit"): ("box_tree", "it is the same, and it calls `BoxTree::descend`"),
        ("lib", "BoxTree::self_pairs_until"): ("box_tree", "it is the same, and it calls `push_self_pair`"),
        ("lib", "BoxTree::self_pairs"): ("box_tree", "it is the same, and it calls `BoxTree::self_pairs_until`"),
        ("lib", "BoxTree::overlapping"): ("box_tree", "it is the same, and it calls `BoxTree::walk`"),
        ("lib", "<Extent3d as Bounds>::lo"): ("box_tree", "`min().x` stands for `x_min()`, and so on: `//extents` has no function for one side"),
        ("lib", "<Extent3d as Bounds>::hi"): ("box_tree", "`min().x` stands for `x_min()`, and so on: `//extents` has no function for one side"),
        ("lib", "<Extent3d as Bounds>::are_disjoint"): ("box_tree", "`min().x` stands for `x_min()`, and so on: `//extents` has no function for one side"),
        ("lib", "centre"): ("box_tree", "it is the same, and it calls `<Extent3d as Bounds>::lo`"),
        ("lib", "met"): ("box_tree", "it is the same, and it calls `<Extent3d as Bounds>::are_disjoint`"),
        ("lib", "join_if_met"): ("box_tree", "it is the same, and it calls `met`"),
        ("lib", "BoxTree::groups"): ("box_tree", "it is the same, and it calls `BoxTree::joined`"),
    },
    signatures=(
        ("lib", "union_of"),
        ("lib", "BoxTree::at"),
        ("lib", "BoxTree::items"),
        ("lib", "BoxTree::unplaced"),
        ("lib", "push_self_pair"),
    ),
    consts={
        ("lib", "NONE"): "box_tree",
        ("lib", "LEAF"): "box_tree",
    },
    traits={("lib", "Bounds"): ("box_tree", ("Axis", "axes", "lo", "hi", "union", "are_disjoint"), ("AXES",))},
    impls={
        ("lib", "<Extent1d as Bounds>"): ("box_tree", ("AXES",)),
        ("lib", "<Extent2d as Bounds>"): ("box_tree", ("AXES",)),
        ("lib", "<Extent3d as Bounds>"): ("box_tree", ("AXES",)),
    },
    helpers={
        ("lib", "signature Bounds::axes"): "it gives the constant `AXES` of Rust: a constant of a trait cannot have a contract",
        ("lib", "fn <Extent1d as Bounds>::axes"): "it gives the constant `AXES` of Rust: a constant of a trait cannot have a contract",
        ("lib", "fn <Extent2d as Bounds>::axes"): "it gives the constant `AXES` of Rust: a constant of a trait cannot have a contract",
        ("lib", "fn <Extent3d as Bounds>::axes"): "it gives the constant `AXES` of Rust: a constant of a trait cannot have a contract",
        ("lib", "const INFINITY"): "`widest` uses it for `f64::INFINITY`",
        ("lib", "const NEG_INFINITY"): "`widest` uses it for `f64::NEG_INFINITY`",
        ("lib", "struct Finding"): "`BoxTree::walk` uses it in place of a closure",
    },
    partial=(
        ("lib", "union_of"),
    ),
    not_proved=(
        "`Item::new`: that the centre is 0 past the last axis",
    ),
    complete=("box_tree",),
)
