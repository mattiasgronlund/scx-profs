"""The unit of `proofs/union_find` for `compare.py`."""
from units import Unit

UNIT = Unit(
    name="union_find",
    generic=True,
    rust={"union_find": "crates/scx-base/src/union_find.rs"},
    rattle={"lib": "proofs/union_find/src/lib.rt"},
    functions={("lib", n): "union_find" for n in ("root", "join")},
    imports={"union_find": {}},
    fixed={},
    heads={"lib": '#![targets("x86_64-linux")]'},
    complete=("union_find",),
)
