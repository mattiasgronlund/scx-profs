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
        for name in ("Scoped::new", "Scoped::workers")
    },
    different={
        ("lib", "<Serial as Executor>::scope"): ("executor", "its loop is in `Serial::each`, which `Scoped::run` also calls"),
        ("lib", "<Scoped as Executor>::scope"): (
            "executor",
            "its text is in `Scoped::run` and `Scoped::share`, and `Tickets` takes the place of `AtomicUsize`",
        ),
        ("lib", "map"): ("executor", "`Slot` takes the place of `OnceLock`"),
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
        "lib": '#![targets("x86_64-linux")] ghost { from native.List use get_elem? }; mod tickets;'
        " use tickets::{Ticket, Tickets}; use core::num::NonZeroUsize; use std::cell::HasKey;"
        " use std::sync::KeyedMutex; impl Serial {} impl Scoped {} impl Scoped {}"
        " impl<'a, T: Drop, F: Fn<0>(usize) -> T> Slots<'a, T, F> {} impl<'a, T: Drop, F: Gives<T> + Drop> Slot<'a, T, F> {}",
        "tickets": "use std::marker::Owns; use std::sync::atomic::{AtomicUsize, Ordering};"
        " impl Ticket {} impl Tickets {}",
    },
    structs={("lib", n): "executor" for n in ("Serial", "Scoped")},
    helpers={
        **{("lib", f"fn {n}"): "`scope` of `Serial` and `Scoped` calls it" for n in ("Serial::each", "Scoped::run", "Scoped::share")},
        **{("lib", n): "`map` uses it in place of `OnceLock`" for n in ("trait Gives", "struct Slots", "struct Slot", "struct Held")},
        ("lib", "impl for <F as Gives<T>>"): "`map` uses it in place of `OnceLock`",
        ("lib", "impl for <Held<'a, T, F> as HasKey>"): "`map` uses it in place of `OnceLock`",
        ("tickets", "struct Tickets"): "`Scoped::share` uses it in place of `AtomicUsize`",
        ("tickets", "struct Ticket"): "`Scoped::share` uses it in place of `AtomicUsize`",
        **{("tickets", f"impl for <{n}>"): "an `unsafe impl`, which no proof checks" for n in ("Ticket as Owns", "Ticket as Send", "Tickets as Owns", "Tickets as Sync")},
    },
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
            "map",
            "Slots::call",
            "Slot::new",
            "Slot::set",
            "Slot::into_inner",
        )
    ),
    not_proved=(
        "`Scoped::scope`: each item is called at least one time",
        "`Scoped::scope`: the counter does not go all the way round, thus no item is called again",
        "`Scoped::scope`: all calls are complete at the return, and the function ends",
        "`map`: the result is not `None` for `Serial` and `Scoped`",
    ),
)
