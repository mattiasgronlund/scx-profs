# Written for solidcorex. Apache-2.0.
"""The unit of `proofs/mass_strip` for `compare.py`: `apart` of `enclose.rs`, as the repair of issue 953 has it.

The name is not `unit.py`: `compare.py` does not accept the paths of `scx-mass`, and SCX does not have `apart` before the repair lands.
"""
from units import Unit

UNIT = Unit(
    name="mass_strip",
    generic=True,
    rust={"enclose": "crates/scx-mass/src/enclose.rs"},
    rattle={"lib": "proofs/mass_strip/src/lib.rt"},
    functions={("lib", "apart"): "enclose"},
    imports={"enclose": {"Ivl": "scx_num::interval"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use interval::Ivl; ghost { from Rattle.interval.types use Ivl };',
    },
    complete=(),
)
