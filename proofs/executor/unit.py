# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `executor`."""
from units import Unit

UNIT = Unit(
    name="executor",
    generic=True,
    rust={"executor": "crates/scx-algo/src/executor.rs"},
    rattle={
        "lib": "proofs/executor/src/lib.rt",
        "kept": "proofs/executor/src/kept.rt",
        "tickets": "proofs/executor/src/tickets.rt",
    },
    functions={
        ("lib", name): "executor"
        for name in ("<Serial as Executor>::scope", "Scoped::new", "Scoped::workers")
    },
    different={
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
        "lib": '#![never_panics] #![targets("x86_64-linux")] ghost { from native.List use get_elem? }; ghost { from'
        " std.List use map }; mod kept; mod tickets; use kept::{ Entry, Kept }; use tickets::{ Closed, Log,"
        " Logs, Ticket, Tickets }; use core::num::NonZeroUsize; use std::cell::{ HasKey, Seen }; use"
        " std::sync::KeyedMutex; impl Serial {} impl Scoped {} impl Scoped {} impl<'a, F: Fn<0>(usize,"
        " Ticket)> Lane<'a, F> {} impl Runner<'_> {} impl<'a, T: Drop, F: Fn<0>(usize) -> T> Slots<'a, T, F>"
        " {} impl<'a, T: Drop, F: Gives<T> + Drop> Slot<'a, T, F> {}",
        "kept": "use std::cell::{ HasKey, Seen }; use std::marker::Owns; impl<T: HasKey> Entry<T> {} impl<'a, T:"
        " HasKey> Kept<'a, Entry<T>> {}",
        "tickets": "use std::marker::Owns; use std::sync::atomic::{AtomicUsize, Ordering};"
        " impl Ticket {} impl Logs {} impl Tickets {} impl Tickets {} impl Closed {}",
    },
    structs={("lib", n): "executor" for n in ("Serial", "Scoped")},
    helpers={
        ("lib", "fn Serial::each"): "it is the loop of `Serial::scope` with a contract: `Scoped::run` and `Runner::scope` call it for `Serial.scope`",
        **{("lib", f"fn {n}"): "`scope` of `Scoped` calls it" for n in ("Scoped::run", "Scoped::share")},
        **{("lib", n): "`map` uses it in place of `OnceLock`" for n in ("trait Gives", "struct Slots", "struct Slot", "struct Held")},
        ("lib", "impl for <F as Gives<T>>"): "`map` uses it in place of `OnceLock`",
        ("lib", "impl for <Held<'a, T, F> as HasKey>"): "`map` uses it in place of `OnceLock`",
        ("tickets", "struct Tickets"): "`Scoped::share` uses it in place of `AtomicUsize`",
        ("tickets", "struct Ticket"): "`Scoped::share` uses it in place of `AtomicUsize`",
        **{("tickets", f"impl for <{n}>"): "an `unsafe impl`, which no proof checks" for n in ("Ticket as Owns", "Ticket as Send", "Tickets as Owns", "Tickets as Sync")},
        ("lib", "fn Scoped::start"): "`Scoped::share` calls it for the closure `work` and for the loop of `spawn`",
        ("lib", "fn Scoped::spawn"): "`Scoped::start` calls it for each `scope.spawn(work)`",
        ("lib", "trait Did"): "`Scoped::share` uses it for the work of one thread",
        ("lib", "impl for <F as Did>"): "`Scoped::share` uses it for the work of one thread",
        ("lib", "struct Lane"): "`Scoped::share` uses it for the work of one thread",
        ("lib", "impl for <Lane<'a, F> as HasKey>"): "`Scoped::share` uses it for the work of one thread",
        ("lib", "fn Lane::work"): "it stands for the closure `work` of `Scoped::scope`",
        ("lib", "enum Runner"): "`map_on` uses it for `Serial`, `Scoped` or a `&dyn Executor`",
        ("lib", "fn Runner::scope"): "`map_on` calls it for `executor.scope`",
        ("lib", "fn map_on"): "`map` calls it, and it stands for the body of `map`",
        ("lib", "fn flag"): "`Slot` uses it in place of `OnceLock`",
        ("lib", "type Flag"): "`Slot` uses it in place of `OnceLock`",
        ("lib", "fn Slots::get"): "`map` uses it in place of `OnceLock`",
        ("lib", "fn Slots::call"): "`map` uses it in place of `OnceLock`",
        ("kept", "struct Entry"): "`Scoped::share` uses it to give a thread its `Lane`",
        ("kept", "struct Kept"): "`Scoped::share` uses it to give a thread its `Lane`",
        ("kept", "impl for <Kept<'a, E> as Owns>"): "an `unsafe impl`, which no proof checks",
        ("kept", "impl for <Kept<'_, E> as Send>"): "an `unsafe impl`, which no proof checks",
        ("kept", "impl for <Kept<'a, E> as Drop>"): "an `unsafe impl`, which no proof checks",
        ("tickets", "struct Log"): "`Tickets` gives it, and it has the numbers that one thread took",
        ("tickets", "struct Logs"): "`Tickets::new` gives it, and it gives one `Log` to each thread",
        ("tickets", "struct Closed"): "`Tickets::close` gives it at the end of the threads",
        ("tickets", "impl for <Log as Owns>"): "an `unsafe impl`, which no proof checks",
        ("tickets", "impl for <Log as Send>"): "an `unsafe impl`, which no proof checks",
        ("tickets", "impl for <Logs as Owns>"): "an `unsafe impl`, which no proof checks",
        ("tickets", "impl for <Closed as Owns>"): "an `unsafe impl`, which no proof checks",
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
            "Scoped::start",
            "Scoped::spawn",
            "Lane::work",
            "Runner::scope",
            "map",
            "map_on",
            "Slots::call",
            "flag",
            "Slot::new",
            "Slot::set",
            "Slot::into_inner",
        )
    )
    + (("kept", "Entry::visit"), ("kept", "Kept::with")),
    not_proved=(
        "`Scoped::scope`: the function ends (`std::thread::scope` of the library does not promise an end)",
        "`Scoped::scope`: no item is called again if `n + min(workers, n) > 2^64` (this is false: the counter goes"
        " all the way round)",
        "`map`: for `n > 0`, the result is not `None` for `Serial` and `Scoped`. `map_on` promises it for both, and `map` promises it"
        " only for `n = 0`: it takes a `&dyn Executor`, whose `scope` takes a `&dyn Fn(usize)`. In a method of a trait, Rattle gives each"
        " `dyn Fn` the default `post`, which says nothing, and a clause there cannot name another one (`dyn-Fn.post` is not in scope)."
        " Thus no contract of `Executor::scope` can say that `f(i)` was called, and no implementation can prove it",
        "`map`: when it panics. The contract permits a panic for each input. The `scope` of an unknown executor can panic, and the proof"
        " does not exclude the two `unreachable!()` of `Slot`, which takes the place of `OnceLock`",
    ),
)
