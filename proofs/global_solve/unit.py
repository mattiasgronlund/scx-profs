# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `global_solve`."""
from units import Unit

UNIT = Unit(
    name="global_solve",
    generic=True,
    rust={"global_solve": "crates/scx-algo/src/global_solve.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/global_solve/src/lib.rt"},
    functions={
        ("lib", "<SolveError<E> as From<Unfinished<O, E>>>::from"): "global_solve",
            ("lib", "Operation::maximizes"): "global_solve",
            ("lib", "Operation::goal"): "global_solve",
            ("lib", "Operation::is_projected"): "global_solve",
            ("lib", "Operation::trims_to_best"): "global_solve",
            ("lib", "SolveOptions::new"): "global_solve",
            ("lib", "Accumulator::new"): "global_solve",
            ("lib", "Accumulator::with_solutions"): "global_solve",
            ("lib", "Accumulator::options"): "global_solve",
            ("lib", "Accumulator::best_sq"): "global_solve",
            ("lib", "Accumulator::solutions"): "global_solve",
            ("lib", "Accumulator::into_solutions"): "global_solve",
            ("lib", "Accumulator::push"): "global_solve",
            ("lib", "Accumulator::track_best"): "global_solve",
            ("lib", "Branch::trees"): "global_solve",
            ("lib", "Branch::ids"): "global_solve",
            ("lib", "Branch::nodes"): "global_solve",
            ("lib", "max2"): "global_solve",
            ("lib", "by_all_parameters"): "global_solve",
            ("lib", "record_nodes"): "global_solve",
            ("lib", "image_radius"): "global_solve",
            ("lib", "rounding_size"): "global_solve",
            ("lib", "pair_size"): "global_solve",
            ("lib", "enclosing_sphere"): "global_solve",
            ("lib", "nearest_may_beat"): "global_solve",
            ("lib", "farthest_may_beat"): "global_solve",
            ("lib", "projected_extreme"): "global_solve",
            ("lib", "directed"): "global_solve",
        ("lib", "goes_before"): "global_solve",
        ("lib", "combine"): "global_solve",
        ("lib", "Accumulator::trim_to_best"): "global_solve",
        ("lib", "Branch::new"): "global_solve",
        ("lib", "Branch::boxes"): "global_solve",
        ("lib", "projected_intersect"): "global_solve",
        ("lib", "Accumulator::join_ranges"): "global_solve",
        ("lib", "Accumulator::join_first"): "global_solve",
        ("lib", "is_crowded"): "global_solve",
        ("lib", "next_loose"): "global_solve",
        ("lib", "after_insert"): "global_solve",
        ("lib", "after_remove"): "global_solve",
        ("lib", "Accumulator::add_sorted"): "global_solve",
        ("lib", "Accumulator::add_sorted_by"): "global_solve",
        ("lib", "closest_t"): "global_solve",
        ("lib", "foot_parameter"): "global_solve",
        ("lib", "turned_intersect"): "global_solve",
        ("lib", "may_contain_two"): "global_solve",
        ("lib", "rayfire"): "global_solve",
        ("lib", "split_choice"): "global_solve",
        ("lib", "may_contain"): "global_solve",
        ("lib", "search"): "global_solve",
        ("lib", "solve"): "global_solve",
    },
    imports={
        "global_solve": {
            "fmt": "core",
            "geom": "crate",
            **{n: "crate::error" for n in ("SolveError", "SolveFailure")},
            "point_project_to_plane": "crate::geom::plane",
            **{
                n: "crate::solution"
                for n in ("End", "EndClass", "MAX_OBJECTS", "Pairing", "Prefer", "Solution", "SolutionKind", "SolutionObject", "SortKey", "identical")
            },
            **{n: "crate::split_tree" for n in ("Node", "NodeId", "SplitTree")},
            **{n: "scx_num::budget" for n in ("Budget", "Stop")},
            **{n: "scx_num::extent3d" for n in ("Extent3d", "SphereBound")},
            **{n: "scx_num::math" for n in ("EFF_ZERO", "EFF_ZERO_SQRT")},
            "is_zero": "scx_num::tol",
            **{n: "scx_num::vector3d" for n in ("Point3", "UnitVec3", "Vec3", "sqrt")},
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use budget::{ Budget, Stop }; use'
        " errors::solve::{ SolveError, SolveFailure }; use extents::{ Extent3d, SphereBound }; use"
        " geom::plane::point_project_to_plane; use ranges::{ FloatTests, is_zero }; use solution::{ End,"
        " EndClass, MAX_OBJECTS, Pairing, Prefer, Solution, SolutionKind, SolutionObject, SortKey, identical,"
        " }; use split_tree::{ Node, NodeId, SplitTree }; use vectors::{ Point3, UnitVec3, Vec3, sqrt }; type"
        " Real = MaybeNan<f64>; impl Operation {} impl SolveOptions {} impl<O: SolutionObject> Accumulator<O>"
        " {} impl<'a, T, const N: usize> Branch<'a, T, N> {}",
    },
    structs={("lib", n): "global_solve" for n in ("SolveOptions", "Accumulator", "Branch", "Split", "Unfinished")},
    enums={("lib", n): "global_solve" for n in ("Operation", "Goal", "Keep", "Join", "ChildOrder", "Next")},
    consts={
        ("lib", "OP"): "global_solve",
        ("lib", "EFF_ZERO"): "math",
        **{
            ("lib", n): "global_solve"
            for n in ("RADIUS_PAD", "DIRECTED_PAD", "LINE_PAD", "AXIS_PAD", "LEAST_SIZE", "LARGEST_SIZE", "LARGEST_VIEW")
        },
    },
    traits={
        ("lib", "BranchSolver"): (
            "global_solve",
            ("Error", "local_solve", "may_contain", "is_ready", "split_choice"),
            ("the body of may_contain", "the body of is_ready", "the body of split_choice"),
        )
    },
    impls={("lib", "<SolveError<E> as From<Unfinished<O, E>>>"): ("global_solve", ())},
    closures={
        ("lib", "goes_before"): ("by_value = |held_v: Real, new_v: Real| -> bool",),
        ("lib", "Accumulator::add_sorted_by"): ("position(|held: &Solution<O>| -> bool",),
        ("lib", "combine"): ("ranged = |mut s: Solution<O>| -> Solution<O>",),
    },
    left_out={
        "global_solve": (
            "<Unfinished<O, E> as fmt::Display>",
            "<Unfinished<O, E> as std::error::Error>",
        ),
        "math": (
            "<ArcRefusal as core::fmt::Display>",
            "<ArcRefusal as std::error::Error>",
            "<LinesOnCircleRefusal as core::fmt::Display>",
            "<LinesOnCircleRefusal as std::error::Error>",
        ),
    },
    different={
    },
    helpers={
        ("lib", "fn boxes_may_contain"): "it is the body that `BranchSolver::may_contain` has in Rust",
        ("lib", "fn all_leaves"): "it is the body that `BranchSolver::is_ready` has in Rust",
        ("lib", "fn split_largest"): "it is the body that `BranchSolver::split_choice` has in Rust",
    },
    complete=("global_solve",),
    not_proved=(
        "`global_solve`: what the hooks of the caller promise: `solve` and `search` take the promises of `BranchSolver` as true",
        "`may_contain` with `Rayfire` and a direction that is not a unit vector: with a shorter one, the test can refuse a box that"
        " holds the start of the ray. `proofs/Limits.antt` has an example, and Rust gives the same answer. The document of SCX asks"
        " for a unit vector",
        "`may_contain` with `SignedPivotMinimize` and an axis that is not a unit vector: with a longer one, the test can refuse two"
        " boxes with a common point. `proofs/Limits.antt` has an example, and Rust gives the same answer. The document of SCX asks"
        " for a unit vector",
        "`may_contain` with `DirectedMinimize`, `DirectedMaximize` and `SignedDirectedMinimize`, and a normal or a direction with a"
        " field above 2^124: there is no promise that a pair is kept. A counterexample is not known",
    ),
)
