# Written for solidcorex. Apache-2.0.
"""The unit of `proofs/mass_strip` for `compare.py`: the functions of `enclose.rs` that the repair of issue 953 adds for the strips.

The name is not `unit.py`: `compare.py` does not accept the paths of `scx-mass`, and SCX does not have these functions before the repair
lands. `heads` is not complete: the Rattle file also has `is_finite` for `MaybeNan<f64>`, as `mass_sum` has.
"""
from units import Unit

UNIT = Unit(
    name="mass_strip",
    generic=True,
    rust={"enclose": "crates/scx-mass/src/enclose.rs"},
    rattle={"lib": "proofs/mass_strip/src/lib.rt"},
    functions={("lib", name): "enclose" for name in ("apart", "strays", "either_way", "grown", "end_gap", "slip")},
    imports={"enclose": {"Ivl": "scx_num::interval"}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use interval::Ivl; ghost { from Rattle.interval.types use Ivl };',
    },
    complete=(),
)
