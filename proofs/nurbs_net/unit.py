# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `nurbs_net`: `Net` of `scx-nurbs-surface`."""
from units import Unit

UNIT = Unit(
    name="nurbs_net",
    generic=True,
    rust={"net": "crates/scx-nurbs-surface/src/net.rs"},
    rattle={"lib": "proofs/nurbs_net/src/lib.rt"},
    functions={("lib", "Net::get"): "net"},
    structs={("lib", "Net"): "net"},
    imports={"net": {}},
    known={"net": {n: "crate" for n in ("NetCause", "NurbsSurfaceError", "Result")}},
    underived={("lib", "Net"): ("Eq", "Hash", "PartialEq")},
    left_out={},
    fixed={},
    heads={"lib": '#![targets("x86_64-linux")] impl<P> Net<P> {}'},
    not_proved=(
        "`Net::new`: it has no copy, because `NurbsSurfaceError` has variants with types of many files. The invariant of `Net` is what `new` checks",
        *(
            f"`Net::{n}`"
            for n in (
                "nrows", "ncols", "row", "row_mut", "rows", "column", "points", "into_points", "map", "find", "zip_map", "transposed", "block",
                "rows_reversed", "columns_reversed", "same_shape",
            )
        ),
    ),
)
