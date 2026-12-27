# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `placement_chain`."""
from units import Unit

CHAIN = "crates/scx-algo/src/geom/placement_chain.rs"

METHODS = {
    "ChainError": ("kind", "name"),
    "Turned": ("about", "nearest", "apply", "undo"),
    "Measure": ("question", "is_kink"),
    "Sight": ("read", "through"),
    "Seen": ("effect_of_turn",),
    "Ready": ("new", "step"),
    "Chain": (
        "new", "links", "inputs", "placements", "effects", "cost", "check_count", "points", "check_ranges",
    ),
}

UNIT = Unit(
    name="placement_chain",
    generic=True,
    rust={"chain": CHAIN, "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/placement_chain/src/lib.rt"},
    functions={
        **{
            ("lib", n): "chain"
            for n in ("both", "enclosed", "direction", "unit_or_any", "length", "triple", "angle", "checked_gap")
        },
        **{("lib", f"{owner}::{name}"): "chain" for owner, names in METHODS.items() for name in names},
    },
    imports={
        "chain": {
            "fmt": "core",
            **{n: "scx_num::budget" for n in ("Budget", "Stop")},
            "ErrorKind": "scx_num::error",
            **{n: "scx_num::interval" for n in ("Ivl", "cmax", "cmin", "round_up")},
            **{n: "scx_num::math" for n in ("Affine", "PI", "Point3", "Vec3")},
            "Trig": "scx_num::trig",
            "Line": "super::datum",
        },
    },
    others={"rt_vectors": "proofs/vectors/src/lib.rt"},
    taken={("lib", "PI"): "rt_vectors"},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use affine::Affine;'
        " use chain_search::{Extreme, Range, Reached, Reading, numbered}; use datum::Line; use errors::ErrorKind;"
        " use interval::{Ivl, cmax, cmin, round_up}; use trig::Trig;"
        " use vectors::{FloatTests, PI, Point3, UnitVec3, Vec3}; type Real = MaybeNan<f64>;",
    },
    structs={("lib", n): "chain" for n in ("Effects", "Chain", "Turned", "Step", "Question", "Seen", "Base")},
    enums={("lib", n): "chain" for n in ("Link", "Measure", "ChainError", "Ready", "Moved", "Sight")},
    consts={("lib", "UNIT"): "chain"},
    underived={
        ("lib", "Link"): ("PartialEq",),
        ("lib", "Effects"): ("PartialEq",),
        ("lib", "Chain"): ("PartialEq",),
    },
    rattle_only={
        ("lib", "FloatSteps"): "trait FloatSteps: Copy { fn next_up(self) -> Self; fn signum(self) -> Self; }",
        ("lib", "<f64 as FloatSteps>"): "impl FloatSteps for f64"
        " { fn next_up(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) }"
        " fn signum(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).signum()) } }",
    },
    different={
        ("lib", "Chain::read"): (
            "chain",
            "Rust makes `steps` with `.map(..).collect()`, and the closure writes to `end`. In Rattle, `collect` does"
            " not say what is in `end` after it. Rattle has a `for` loop with the same body",
        ),
    },
    left_out={
        "chain": (
            "<ChainError as fmt::Display>",
            "<ChainError as core::error::Error>",
            "fn Chain::range",
            "fn Chain::verdict",
            "fn Extreme::gap",
            "fn Range::proved",
        ),
    },
    complete=("chain",),
    not_proved=(
        "`Turned::nearest`: no promise that the columns hold the turn of a fixed placement with other numbers than 0, 1 and -1 (`TurnHeld`)",
    ),
)
