# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `hash`."""
from units import Unit

UNIT = Unit(
    name="hash",
    generic=True,
    rust={"hash": "crates/scx-num/src/hash.rs"},
    rattle={"lib": "proofs/hash/src/lib.rt"},
    functions={
        ("lib", name): "hash"
        for name in (
            "finalize",
            "mix",
            "<FixedHasher as Hasher>::finish",
            "<FixedHasher as Hasher>::write",
            "<FixedHasher as Hasher>::write_u64",
            "<FixedHasher as Hasher>::write_usize",
            "<FixedHasher as Hasher>::write_u32",
            "<FixedState as BuildHasher>::build_hasher",
            "Rng::new",
            "Rng::next_u64",
            "Rng::next_f64",
            "Rng::next_signed_unit",
        )
    },
    imports={"hash": {"BuildHasher": "core::hash", "Hasher": "core::hash"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::hash::{BuildHasher, Hasher};'
        " use core::num::MaybeNan; pub mod maps; type Real = MaybeNan<f64>; impl Rng {}"
    },
    structs={("lib", n): "hash" for n in ("FixedHasher", "FixedState", "Rng")},
    impls={
        ("lib", "<FixedHasher as Hasher>"): ("hash", ()),
        ("lib", "<FixedState as BuildHasher>"): ("hash", ()),
    },
    rattle_only={
        ("lib", "<FixedHasher as Default>"): "impl Default for FixedHasher { fn default() -> Self { Self { state: 0 } } }",
    },
    complete=("hash",),
)
