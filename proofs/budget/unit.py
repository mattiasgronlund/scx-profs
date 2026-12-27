# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `budget`."""
from units import Unit

UNIT = Unit(
    name="budget",
    generic=True,
    rust={"budget": "crates/scx-num/src/budget.rs"},
    rattle={"lib": "proofs/budget/src/lib.rt"},
    functions={
        ("lib", f"{owner}::{name}"): "budget"
        for owner, names in {
            "Budget": ("new", "unlimited", "limit", "used", "remaining", "charge", "record"),
            "Exhausted": ("kind", "name"),
            "Stop": ("new", "set", "is_set", "check"),
            "Stopped": ("kind", "name"),
        }.items()
        for name in names
    },
    imports={
        "budget": {
            "fmt": "core",
            "AtomicBool": "core::sync::atomic",
            "Ordering": "core::sync::atomic",
            "ErrorKind": "crate::error",
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::marker::Owns; use core::sync::atomic::{AtomicBool, Ordering};'
        " use errors::ErrorKind; impl Budget {} impl Exhausted {} impl Stop {} impl Stopped {}"
    },
    structs={("lib", n): "budget" for n in ("Budget", "Exhausted", "Stop", "Stopped")},
    defaulted={("lib", "Stop"): "budget"},
    helpers={("lib", "impl for <Stop as Owns>"): "an `unsafe impl`, which no proof checks, gives the meaning of the flag"},
    left_out={
        "budget": (
            "<Exhausted as fmt::Display>",
            "<Exhausted as std::error::Error>",
            "<Stopped as fmt::Display>",
            "<Stopped as std::error::Error>",
        )
    },
    complete=("budget",),
    not_proved=("`Stop`: `is_set` gives `true` after `set` (the order is `Relaxed`)",),
)
