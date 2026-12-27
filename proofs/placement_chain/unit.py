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
        "new", "links", "inputs", "placements", "cost", "check_count", "points", "check_ranges",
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
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use affine::Affine; use'
        " chain_search::{ Extreme, Range, Reached, Reading, numbered }; use datum::Line; use"
        " errors::ErrorKind; use interval::{ Ivl, cmax, cmin, round_up }; use trig::Trig; use vectors::{"
        " FloatTests, PI, Point3, UnitVec3, Vec3 }; type Real = MaybeNan<f64>; impl ChainError {} impl Turned"
        " {} impl Measure {} impl Sight {} impl Seen {} impl Ready {} impl Chain {}",
    },
    structs={("lib", n): "chain" for n in ("Effects", "Chain", "Turned", "Step", "Question", "Seen", "Base")},
    enums={("lib", n): "chain" for n in ("Link", "Measure", "ChainError", "Ready", "Moved", "Sight")},
    consts={
        ("lib", "UNIT"): "chain",
        ("lib", "MAX_PARTS"): "chain",
    },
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
        ("lib", "Chain::effects"): ("chain", "it is the same, and it calls `Chain::read`"),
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
    helpers={
        ("lib", "const INFINITY"): "the functions of `different` use it for `f64::INFINITY`",
        ("lib", "fn extreme_gap"): "it is `Extreme::gap` of Rust: the type is in the crate `chain_search`, and a crate cannot add a function to a type of another one",
        ("lib", "fn range_proved"): "it is `Range::proved` of Rust: the type is in the crate `chain_search`, and a crate cannot add a function to a type of another one",
    },
    complete=("chain",),
    not_proved=(
        "`IsLinkOf`: that each placement has a rigid motion nearest to it; the promises are for each such motion",
    ),
)
