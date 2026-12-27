# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `global_solve`."""
from units import Unit

UNIT = Unit(
    name="global_solve",
    generic=True,
    rust={"global_solve": "crates/scx-algo/src/global_solve.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/global_solve/src/lib.rt"},
    functions={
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
            ("lib", "max_projected_radius_sq"): "global_solve",
            ("lib", "nearest_may_beat"): "global_solve",
            ("lib", "farthest_may_beat"): "global_solve",
            ("lib", "projected_extreme"): "global_solve",
            ("lib", "directed"): "global_solve",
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
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use budget::{ Budget, Stop }; use'
        " errors::solve::{ SolveError, SolveFailure }; use extents::Extent3d; use"
        " geom::plane::point_project_to_plane; use ranges::{ FloatTests, is_zero }; use solution::{ End,"
        " EndClass, MAX_OBJECTS, Pairing, Prefer, Solution, SolutionKind, SolutionObject, SortKey, identical,"
        " }; use split_tree::{ Node, NodeId, SplitTree }; use vectors::{ Point3, UnitVec3, Vec3, sqrt }; type"
        " Real = MaybeNan<f64>; impl Operation {} impl SolveOptions {} impl<O: SolutionObject> Accumulator<O>"
        " {} impl<'a, T, const N: usize> Branch<'a, T, N> {}",
    },
    structs={("lib", n): "global_solve" for n in ("SolveOptions", "Accumulator", "Branch", "Split")},
    enums={("lib", n): "global_solve" for n in ("Operation", "Goal", "Keep", "Join", "ChildOrder", "Next")},
    consts={
        ("lib", "OP"): "global_solve",
        ("lib", "EFF_ZERO"): "math",
    },
    traits={
        ("lib", "BranchSolver"): (
            "global_solve",
            ("Error", "local_solve", "may_contain", "is_ready", "split_choice"),
            ("the body of may_contain", "the body of is_ready", "the body of split_choice"),
        )
    },
    unlike={
        ("lib", "struct Unfinished"): ("global_solve", "it has `Clone` and `PartialEq` only in Rust"),
        ("lib", "impl for <SolveError<E> as From<Unfinished<O, E>>>"): ("global_solve", "Rattle has the bound `O: Drop`"),
    },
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
    different={
        ("lib", "Accumulator::add_sorted"): ("global_solve", "the closures have types and contracts"),
        ("lib", "Accumulator::add_sorted_by"): ("global_solve", "the closures have types and contracts"),
        ("lib", "Accumulator::trim_to_best"): ("global_solve", "the closures have types and contracts"),
        ("lib", "Accumulator::join_ranges"): ("global_solve", "`while!` has a message, and Rust has `while`"),
        ("lib", "Branch::new"): ("global_solve", "`trees_left.next()` and `ids_left.next()` stand for the two `zip`"),
        ("lib", "Branch::boxes"): ("global_solve", "the closure of `map` has types and a contract"),
        ("lib", "solve"): ("global_solve", "the type parameter for the function has `?Sized` only in Rust"),
        ("lib", "search"): ("global_solve", "the type parameter `S` has `?Sized` only in Rust, and the closures `invalid`, `stopped`, and those of `any` and `map` have types and contracts"),
        ("lib", "closest_t"): ("global_solve", "`geom` is a module of an import in Rust and a crate in Rattle, and no rule covers `geom::line::line_closest_point`"),
        ("lib", "unit_or_z"): ("global_solve", "the closure of `map_or` has no type that a rule can read"),
        ("lib", "may_contain_two"): ("global_solve", "the closure of `any` has no type that a rule can read"),
        ("lib", "rayfire"): ("global_solve", "the closure of `and_then` has no type that a rule can read"),
        ("lib", "split_choice"): ("global_solve", "`match` stands for `and_then`, `map` and `is_some_and`; the functions `middle` and `diagonal_squared` stand for the functions of `Extent3d` and `Node`"),
        ("lib", "may_contain"): ("global_solve", "it is the same, and it calls `may_contain_two`"),
        ("lib", "projected_intersect"): ("global_solve", "it is the same, and it calls `unit_or_z`"),
        ("lib", "goes_before"): ("global_solve", "`x.kind()` is `Solution::kind`, but no rule shows that it is not `ArcRefusal::kind` of `math.rs`"),
        ("lib", "combine"): ("global_solve", "`x.kind()` is `Solution::kind`, but no rule shows that it is not `ArcRefusal::kind` of `math.rs`"),
    },
    signatures=(
        ("lib", "solve"),
        ("lib", "search"),
    ),
    helpers={
        ("lib", "fn boxes_may_contain"): "it is the body that `BranchSolver::may_contain` has in Rust",
        ("lib", "fn all_leaves"): "it is the body that `BranchSolver::is_ready` has in Rust",
        ("lib", "fn split_largest"): "it is the body that `BranchSolver::split_choice` has in Rust",
        ("lib", "fn diagonal_squared"): "it stands for `Node::diagonal_squared`, which is not public in the crate `split_tree`",
        ("lib", "fn middle"): "it stands for `Node::middle`, which is not public in the crate `split_tree`",
        ("lib", "fn <SolveError<E> as From<Unfinished<O, E>>>::from"): "the `impl` is in `unlike`",
        ("lib", "const TWO"): "a name for `2.0`: only a function of `different` uses it",
    },
    complete=("global_solve",),
    not_proved=(
        "`global_solve`: what the hooks of the caller promise: `solve` and `search` take the promises of `BranchSolver` as true",
    ),
)
