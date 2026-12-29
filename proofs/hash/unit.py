# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `hash`."""
from units import Unit

UNIT = Unit(
    name="hash",
    generic=True,
    rust={"hash": "crates/scx-base/src/hash.rs"},
    # `maps.rt` has only examples of the contracts of `HashMap`, which are not in Rust.
    rattle={"lib": "proofs/hash/src/lib.rt"},
    functions={
        ("lib", name): "hash"
        for name in (
            "finalize",
            "mix",
            "<FixedHasher as Hasher>::finish",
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
        " use core::num::MaybeNan; mod maps; type Real = MaybeNan<f64>; impl Rng {}"
    },
    structs={("lib", n): "hash" for n in ("FixedHasher", "FixedState", "Rng")},
    impls={
        ("lib", "<FixedHasher as Hasher>"): ("hash", ()),
        ("lib", "<FixedState as BuildHasher>"): ("hash", ()),
    },
    consts={("lib", "Rng::DEFAULT_SEED"): "hash"},
    underived={("lib", "FixedHasher"): ("Default",)},
    defaulted={("lib", "FixedHasher"): "hash"},
    different={
        ("lib", "<FixedHasher as Hasher>::write"): (
            "hash",
            "the law of `Hasher` in Rattle says that `write` of the 4 or 8 bytes of a number gives the state of `write_u32` or `write_u64`."
            " Rust also absorbs the length there, so the results are not the same: Rattle leaves out the word of the length",
        )
    },
    complete=("hash",),
)
