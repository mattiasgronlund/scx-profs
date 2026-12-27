# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `global_solve`."""
from units import Unit

UNIT = Unit(
    name="global_solve",
    generic=True,
    rust={"global_solve": "crates/scx-algo/src/global_solve.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/global_solve/src/lib.rt"},
    functions={
        ("lib", f"{owner}{name}"): "global_solve"
        for owner, names in {
            "Operation::": "maximizes goal is_projected trims_to_best",
            "SolveOptions::": "new",
            "Accumulator::": "new with_solutions options best_sq solutions into_solutions push add_sorted add_sorted_by track_best join_ranges"
            " trim_to_best",
            "Branch::": "new trees ids nodes boxes",
            "": "max2 goes_before by_all_parameters combine record_nodes solve search closest_t unit_or_z max_projected_radius_sq may_contain"
            " nearest_may_beat farthest_may_beat may_contain_two projected_extreme projected_intersect directed rayfire split_choice",
        }.items()
        for name in names.split()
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
            "Extent3d": "scx_num::extent3d",
            **{n: "scx_num::math" for n in ("EFF_ZERO", "EFF_ZERO_SQRT")},
            "is_zero": "scx_num::tol",
            **{n: "scx_num::vector3d" for n in ("Point3", "UnitVec3", "Vec3", "sqrt")},
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use budget::{Budget, Stop};'
        " use errors::solve::{SolveError, SolveFailure}; use extents::Extent3d; use geom::plane::point_project_to_plane;"
        " use ranges::{FloatTests, is_zero};"
        " use solution::{End, EndClass, MAX_OBJECTS, Pairing, Prefer, Solution, SolutionKind, SolutionObject, SortKey, identical};"
        " use split_tree::{Node, NodeId, SplitTree}; use vectors::{Point3, UnitVec3, Vec3, sqrt}; type Real = MaybeNan<f64>;"
        " impl Operation {} impl SolveOptions {} impl<O: SolutionObject> Accumulator<O> {} impl<'a, T, const N: usize> Branch<'a, T, N> {}",
    },
    structs={("lib", n): "global_solve" for n in ("SolveOptions", "Accumulator", "Branch", "Split", "Unfinished")},
    enums={("lib", n): "global_solve" for n in ("Operation", "Goal", "Keep", "Join", "ChildOrder", "Next")},
    consts={("lib", "OP"): "global_solve"},
    traits={
        ("lib", "BranchSolver"): (
            "global_solve",
            ("Error", "local_solve", "may_contain", "is_ready", "split_choice"),
            (),
        )
    },
    impls={("lib", "<SolveError<E> as From<Unfinished<O, E>>>"): ("global_solve", ())},
    closures={
        ("lib", "goes_before"): ("by_value = |held_v: Real, new_v: Real| -> bool",),
        ("lib", "combine"): ("ranged = |mut s: Solution<O>| -> Solution<O>",),
        ("lib", "projected_intersect"): ("dirs = |c: Point3| -> [Vec3; 2]",),
        ("lib", "search"): (
            "invalid = |reason: &'static str| -> SolveError<S::Error>",
            "stopped = |failure: SolveFailure| -> SolveError<S::Error>",
        ),
    },
    left_out={
        "global_solve": (
            "<Unfinished<O, E> as fmt::Display>",
            "<Unfinished<O, E> as std::error::Error>",
        ),
        "math": (
            "<Affine as TryFrom<[[f64; 4]; 4]>>",
            "<ArcRefusal as core::fmt::Display>",
            "<ArcRefusal as std::error::Error>",
            "<LinesOnCircleRefusal as core::fmt::Display>",
            "<LinesOnCircleRefusal as std::error::Error>",
            "<[[f64; 4]; 4] as From<Affine>>",
        ),
    },
    complete=("global_solve",),
    not_proved=(
        "`global_solve`: what the hooks of the caller promise: `solve` and `search` take the promises of `BranchSolver` as true",
    ),
)
