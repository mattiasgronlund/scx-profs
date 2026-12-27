# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `solution`."""
from units import Unit

UNIT = Unit(
    name="solution",
    generic=True,
    rust={"solution": "crates/scx-algo/src/solution.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/solution/src/lib.rt"},
    functions={
            ("lib", "Contact::merged"): "solution",
            ("lib", "Contact::absorbed"): "solution",
            ("lib", "SolutionEnd::new"): "solution",
            ("lib", "SolutionEnd::param"): "solution",
            ("lib", "EndClass::is_at_or_within"): "solution",
            ("lib", "Solution::blank"): "solution",
            ("lib", "Solution::point"): "solution",
            ("lib", "Solution::range"): "solution",
            ("lib", "Solution::nodes"): "solution",
            ("lib", "Solution::with_objects"): "solution",
            ("lib", "Solution::with_nodes"): "solution",
            ("lib", "Solution::kind"): "solution",
            ("lib", "Solution::variables"): "solution",
            ("lib", "Solution::start"): "solution",
            ("lib", "Solution::start_mut"): "solution",
            ("lib", "Solution::end"): "solution",
            ("lib", "Solution::end_mut"): "solution",
            ("lib", "Solution::value"): "solution",
            ("lib", "Solution::objects"): "solution",
            ("lib", "Solution::tree_nodes"): "solution",
            ("lib", "Solution::make_range"): "solution",
            ("lib", "Solution::set_ends"): "solution",
            ("lib", "Solution::same_objects"): "solution",
            ("lib", "Solution::classify_end"): "solution",
            ("lib", "Solution::object_for_parameter"): "solution",
            ("lib", "Solution::parameter_interval"): "solution",
            ("lib", "Solution::object_tolerance"): "solution",
            ("lib", "options"): "solution",
            ("lib", "max3"): "solution",
            ("lib", "are_sequential"): "solution",
        },
    imports={
        "solution": {
            "NodeId": "crate::split_tree",
            "Extent1d": "scx_num::extent1d",
            "EFF_ZERO": "scx_num::math",
            "EFF_ZERO_SQRT": "scx_num::math",
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use std::marker::Model;'
        " use ranges::Extent1d; use split_tree::NodeId; ghost { from RattleIeee.Float use Float };"
        " ghost { from Rattle.ranges.types use Extent1d as Interval }; type Real = MaybeNan<f64>;"
        " impl Contact {} impl SolutionEnd {} impl EndClass {} impl<O: Copy> Solution<O> {} impl<O: SolutionObject> Solution<O> {}"
    },
    structs={("lib", n): "solution" for n in ("ContactId", "SolutionEnd", "Solution")},
    enums={("lib", n): "solution" for n in ("SolutionKind", "SortKey", "Contact", "End", "EndClass", "Pairing", "Prefer")},
    consts={("lib", n): "solution" for n in ("MAX_OBJECTS", "MAX_PARAMS")},
    traits={("lib", "SolutionObject"): ("solution", ("parameter_count", "parameter_interval", "tolerance"), ())},
    defaulted={("lib", "SolutionEnd"): "solution"},
    closures={
        ("lib", "add_sorted"): (
            "by_value = |old_v: Real, new_v: Real| -> bool",
            "by_parameters = |old: &Solution<O>| -> bool",
        )
    },
    # A contract sees an id as its number.
    rattle_only={("lib", "<ContactId as Model>"): "impl Model for ContactId {}"},
    left_out={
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
        ("lib", "Solution::parameters_match"): ("solution", "the closure of `map_or` has a type and a contract"),
        ("lib", "add_sorted"): ("solution", "a counter `ii` stands for `enumerate`"),
        ("lib", "Solution::is_equal"): ("solution", "it is the same, and it calls `Solution::parameters_match`"),
        ("lib", "identical"): ("solution", "it is the same, and it calls `Solution::parameters_match`"),
    },
    helpers={
        ("lib", "const PART"): "a name for `0.0001`: only a function of `different` uses it",
        ("lib", "const HUNDRED"): "a name for `100.0`: only a function of `different` uses it",
    },
    complete=("solution",),
)
