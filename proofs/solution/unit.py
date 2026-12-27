# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `solution`."""
from units import Unit

UNIT = Unit(
    name="solution",
    generic=True,
    rust={"solution": "crates/scx-algo/src/solution.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/solution/src/lib.rt"},
    functions={
        ("lib", name): "solution"
        for name in (
            *(f"Contact::{n}" for n in ("merged", "absorbed")),
            *(f"SolutionEnd::{n}" for n in ("new", "param")),
            "EndClass::is_at_or_within",
            *(
                f"Solution::{n}"
                for n in (
                    "blank point range nodes with_objects with_nodes kind variables start start_mut end end_mut value objects tree_nodes"
                    " make_range set_ends same_objects classify_end object_for_parameter parameter_interval"
                    " object_tolerance parameters_match is_equal"
                ).split()
            ),
            "options",
            "max3",
            "are_sequential",
            "identical",
            "add_sorted",
        )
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
    complete=("solution",),
)
