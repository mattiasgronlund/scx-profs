# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `executor`."""
from units import Unit

UNIT = Unit(
    name="executor",
    generic=True,
    rust={"executor": "crates/scx-algo/src/executor.rs"},
    rattle={"lib": "proofs/executor/src/lib.rt"},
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
        "lib": '#![targets("x86_64-linux")] use core::num::NonZeroUsize; use std::cell::HasKey;'
        " use std::sync::KeyedMutex; use std::sync::atomic::{AtomicUsize, Ordering};"
        " impl Serial {} impl Scoped {} impl Scoped {}"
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
            "map",
            "Slots::call",
            "Slot::new",
            "Slot::set",
            "Slot::into_inner",
        )
    ),
    not_proved=(
        "`Scoped::scope`: each item is called, and only one time",
        "`Scoped::scope`: all calls are complete at the return, and the function ends",
        "`map`: the result is not `None` for `Serial` and `Scoped`",
    ),
)
