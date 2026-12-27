# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `cert`."""
from units import Unit

_FUNCTIONS = {
    "cert": {
        "Reads": ("new", "keys"),
        "Proofs": ("proves", "defers", "samples"),
        "Basis": ("owed", "deferred", "decided", "owes", "proof", "lead", "debts", "join"),
        "Recorded": ("stated", "larger_covers", "beyond", "tells"),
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
        "<Infallible as MarkSampled>": ("sampled", "unmark"),
    },
    "owed": {
        "Owed": (
            "name",
            "pin_method",
            "record_code",
            "record_word",
            "from_record_code",
            "from_record_word",
            "pending",
            "site",
        ),
        "BoundSite": ("owed", "in_place"),
        "DecisionSite": ("owed",),
    },
}

UNIT = Unit(
    name="cert",
    generic=True,
    rust={
        "cert": "crates/scx-num/src/cert.rs",
        "debts": "crates/scx-num/src/cert/debts.rs",
        "fork": "crates/scx-num/src/cert/fork.rs",
        "owed": "crates/scx-num/src/cert/owed.rs",
    },
    rattle={
        "lib": "proofs/cert/src/lib.rt",
        "debts_rt": "proofs/cert/src/debts.rt",
        "fork_rt": "proofs/cert/src/fork.rt",
        "owed_rt": "proofs/cert/src/owed.rt",
    },
    functions={
        **{
            ("lib" if file == "cert" else file + "_rt", f"{owner}::{name}"): file
            for file, owners in _FUNCTIONS.items()
            for owner, names in owners.items()
            for name in names
        },
        ("lib", "Owed::from_name"): "cert",
        ("fork_rt", "run"): "fork",
        ("fork_rt", "lesser"): "fork",
    },
    imports={},
    fixed={},
    heads={},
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
        **{("owed_rt", n): "owed" for n in ("Owed", "BoundSite", "DecisionSite")},
    },
    partial=(
        *(("lib", f"Basis::{n}") for n in ("owed", "deferred", "decided", "owes", "lead", "join")),
        *(("lib", f"Recorded::{n}") for n in ("stated", "larger_covers", "beyond", "tells")),
        *(("fork_rt", n) for n in ("Stamp::join", "Proofs::accepts")),
        *(("debts_rt", n) for n in ("Debts::iter", "Debts::lead", "Debts::basis", "SeveralDebts::new")),
    ),
    not_proved=(
        "The `Display` and `Debug` impls, the tests, `owed_unique` and `unique` have no copy.",
        "The functions that use the iterator of `Debts::kinds` have no proof that they end.",
    ),
)
