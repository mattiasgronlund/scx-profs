# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `endpoint_incidence`."""
from units import Unit

UNIT = Unit(
    name="endpoint_incidence",
    generic=True,
    rust={
        "endpoint_incidence": "crates/scx-algo/src/geom/endpoint_incidence.rs",
        "vector2d": "crates/scx-num/src/vector2d.rs",
    },
    vectors="vector2d",
    rattle={"lib": "proofs/endpoint_incidence/src/lib.rt"},
    functions={
        ("lib", "EndpointIncidence2::new"): "endpoint_incidence",
        ("lib", "EndpointIncidence2::cell"): "endpoint_incidence",
        ("lib", "EndpointIncidence2::degree_two"): "endpoint_incidence",
    },
    imports={"endpoint_incidence": {"HashMap": "std::collections", "fmath": "scx_num", "FixedState": "scx_base::hash", "Point2": "scx_num::vector2d"}},
    fixed={
        ("lib", "hypot"): "fn hypot(x: Real, y: Real) -> Real { Vec2::new(x, y).length() }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast; use hash::FixedState;'
        " use std::collections::HashMap; use vectors::{Point2, Vec2}; ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>; impl EndpointIncidence2 {}"
    },
    structs={("lib", "EndpointIncidence2"): "endpoint_incidence"},
    partial=(("lib", "EndpointIncidence2::new"),),
    complete=("endpoint_incidence",),
)
