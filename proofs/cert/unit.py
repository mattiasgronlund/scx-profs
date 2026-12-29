# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `cert`."""
from units import Unit

_FUNCTIONS = {
    "cert": {
        "Reads": ("new", "keys"),
        "Proofs": ("proves", "defers", "samples"),
        "Basis": ("owed", "deferred", "decided", "owes", "proof", "lead", "debts", "join"),
        "Recorded": ("measured", "stated", "larger_covers", "beyond", "tells"),
    },
    "debts": {
        "Debts": ("of", "with", "less", "decided", "sampled", "deferred", "kinds", "is_empty", "iter", "lead", "basis"),
        "SeveralDebts": ("new", "debts"),
    },
    "fork": {
        "Site": ("owed", "basis"),
        "Licence": ("unproved", "site"),
        "Unproved": ("map",),
        "Mark": ("site", "note"),
        "Decision": ("certain", "is_sampled", "mark", "map", "zip", "settle_with"),
        "Estimate": ("certain", "is_sampled", "mark", "map", "into_parts", "settle_with"),
        "Stamp": ("certified", "is_deferred", "into_basis", "join"),
        "Proofs": (
            "takes_bound",
            "takes_decision",
            "accepts",
            "fork_decision",
            "fork_decision_when",
            "fork_decision_noting",
            "fork_bound",
            "fork_bound_when",
            "fork_bound_noting",
        ),
        "<core::convert::Infallible as MarkSampled>": ("sampled", "unmark"),
    },
}

# The macros of `cert.rs` make these functions from the table `cert/owed.rs`.
_OF_TABLE = (
    *(
        f"Owed::{n}"
        for n in ("name", "pin_method", "record_code", "record_word", "from_record_code", "from_record_word", "pending", "site")
    ),
    "BoundSite::owed",
    "BoundSite::in_place",
    "DecisionSite::owed",
)

UNIT = Unit(
    name="cert",
    generic=True,
    rust={
        "cert": "crates/scx-num/src/cert.rs",
        "debts": "crates/scx-num/src/cert/debts.rs",
        "fork": "crates/scx-num/src/cert/fork.rs",
    },
    rattle={
        "lib": "proofs/cert/src/lib.rt",
        "debts_rt": "proofs/cert/src/debts.rt",
        "fork_rt": "proofs/cert/src/fork.rt",
        "owed_rt": "proofs/cert/src/owed.rt",
        "unique_rt": "proofs/cert/src/unique.rt",
    },
    macros={"cert": ("owed_class", "owed_kinds", "owed_sites")},
    functions={
        **{
            ("lib" if file == "cert" else file + "_rt", f"{owner}::{name}"): file
            for file, owners in _FUNCTIONS.items()
            for owner, names in owners.items()
            for name in names
        },
        **{("owed_rt", n): "cert" for n in _OF_TABLE},
        ("lib", "Owed::from_name"): "cert",
        ("fork_rt", "run"): "fork",
        ("fork_rt", "lesser"): "fork",
    },
    imports={},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total(derives)] use units::{Accuracy, Length}; mod debts; mod fork; mod owed; mod unique;'
        " use debts::{Debts, SeveralDebts}; use fork::{Decision, Estimate, Licence, Mark, MarkSampled, NoteId, Site, Stamp, Unproved};"
        " use owed::{BoundSite, DecisionSite, Owed}; impl Reads {} impl Proofs {} impl Basis {} impl Owed {} impl Recorded {}",
        "debts_rt": "use crate::Basis; use crate::owed::Owed; impl Debts {} impl SeveralDebts {}",
        "fork_rt": "use core::marker::PhantomData; use crate::owed::{BoundSite, DecisionSite, Owed}; use crate::{Basis, Cert, Proofs};"
        " impl Site {} impl Licence<'_> {} impl<T> Unproved<T> {} impl Mark {} impl<T> Decision<T> {} impl<T> Estimate<T> {} impl Stamp {}"
        " impl Proofs {}",
        "owed_rt": "use crate::fork::Site; impl Owed {} impl BoundSite {} impl DecisionSite {}",
        "unique_rt": "",
    },
    structs={
        **{("lib", n): "cert" for n in ("Reads", "Cert", "Recorded")},
        **{("debts_rt", n): "debts" for n in ("Debts", "SeveralDebts")},
        **{
            ("fork_rt", n): "fork"
            for n in ("Licence", "Unproved", "NoteId", "Mark", "Decision", "Estimate", "Stamp")
        },
    },
    enums={
        **{("lib", n): "cert" for n in ("Claim", "EdgeEnd", "Method", "Basis", "Proofs")},
        ("fork_rt", "Site"): "fork",
        **{("owed_rt", n): "cert" for n in ("Owed", "BoundSite", "DecisionSite")},
    },
    consts={
        ("lib", "MAX_READS"): "cert",
        ("debts_rt", "_"): "debts",
        ("lib", "Reads::NONE"): "cert",
        ("lib", "Proofs::ALL"): "cert",
        **{("owed_rt", f"{n}::ALL"): "cert" for n in ("Owed", "BoundSite", "DecisionSite")},
    },
    traits={("fork_rt", "MarkSampled"): ("fork", ("sampled", "unmark"), ("Sized",))},
    impls={("fork_rt", "<core::convert::Infallible as MarkSampled>"): ("fork", ())},
    closures={
        **{("debts_rt", f"Debts::{n}"): ("kinds(|lo, hi| -> u64",) for n in ("decided", "sampled", "deferred")},
        ("debts_rt", "Debts::iter"): ("map(|owed| -> Basis",) * 3,
        ("debts_rt", "SeveralDebts::new"): ("map(|_| -> Self",),
    },
    left_out={
        "cert": ("<Owed as core::fmt::Display>", "mod owed_unique", "mod unique", "fn Recorded::certified"),
        "fork": ("<Licence<'_> as fmt::Debug>",),
    },
    # The two texts are the same, but `compare.py` does not read a module that is inside a Rust file.
    helpers={
        ("unique_rt", f"fn {n}"): f"it is `unique::{n}` of `cert.rs`, a module inside the file"
        for n in ("count_u8", "same", "count_str")
    },
    complete=("cert", "debts", "fork"),
    partial=(
        *(("lib", f"Basis::{n}") for n in ("owed", "deferred", "decided", "owes", "lead", "join")),
        *(("lib", f"Recorded::{n}") for n in ("stated", "larger_covers", "beyond", "tells")),
        *(("fork_rt", n) for n in ("Stamp::join", "Proofs::accepts")),
        *(("debts_rt", n) for n in ("Debts::iter", "Debts::lead", "Debts::basis", "SeveralDebts::new")),
    ),
    not_proved=(
        "The `Display` and `Debug` impls, the tests, `owed_unique` and the `const _` of `cert.rs` have no copy. The last two only"
        " let the compiler refuse a table with two equal record codes or words, with `count_u8` and `count_str`.",
        "The functions that use the iterator of `Debts::kinds` have no proof that they end.",
    ),
)
