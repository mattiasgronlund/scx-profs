# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `executor`."""
from units import Unit

UNIT = Unit(
    name="executor",
    generic=True,
    rust={"executor": "crates/scx-algo/src/executor.rs"},
    rattle={"lib": "proofs/executor/src/lib.rt", "tickets": "proofs/executor/src/tickets.rt"},
    functions={
        ("lib", name): "executor"
        for name in (
            "<Serial as Executor>::scope",
            "Scoped::new",
            "Scoped::workers",
            "<Scoped as Executor>::scope",
            "map",
        )
    },
    imports={
        "executor": {
            "NonZeroUsize": "core::num",
            "OnceLock": "std::sync",
            "AtomicUsize": "std::sync::atomic",
            "Ordering": "std::sync::atomic",
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] mod tickets;'
        " pub use tickets::{Ticket, Tickets}; use core::num::NonZeroUsize; use std::cell::HasKey;"
        " use std::sync::KeyedMutex; impl Serial {} impl Scoped {} impl Scoped {}",
        "tickets": "use std::marker::Owns; use std::sync::atomic::{AtomicUsize, Ordering};"
        " impl Ticket {} impl Tickets {}",
    },
    structs={("lib", n): "executor" for n in ("Serial", "Scoped")},
    traits={("lib", "Executor"): ("executor", ("scope",), ())},
    impls={
        ("lib", "<Serial as Executor>"): ("executor", ()),
        ("lib", "<Scoped as Executor>"): ("executor", ()),
    },
    complete=("executor",),
    partial=tuple(
        ("lib", name)
        for name in (
            "<Serial as Executor>::scope",
            "Serial::each",
            "<Scoped as Executor>::scope",
            "Scoped::run",
            "Scoped::share",
            "Runner::scope",
            "map",
            "map_on",
            "Slots::call",
            "flag",
            "Slot::new",
            "Slot::set",
            "Slot::into_inner",
        )
    ),
    not_proved=(
        "`Scoped::scope`: each item is called at least one time",
        "`Scoped::scope`: the counter does not go all the way round, thus no item is called again",
        "`Scoped::scope`: all calls are complete at the return, and the function ends",
        "`map`: the result is not `None` for `Serial` and `Scoped` (for `Serial`, `map_on` promises it, but `map` does not:"
        " it takes a `&dyn Executor`)",
    ),
)
