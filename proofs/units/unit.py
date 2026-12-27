# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares for the crate `units`."""
from units import Unit

UNIT = Unit(
    name="units",
    generic=True,
    rust={"units": "crates/scx-num/src/units.rs"},
    rattle={"lib": "proofs/units/src/lib.rt"},
    functions={
        **{
            ("lib", f"{owner}::{name}"): "units"
            for owner, names in {
                "Length": ("from_mm", "mm", "max", "abs"),
                "Accuracy": ("new", "length", "sum"),
                "Resolution": ("new", "zone", "zone_accuracy", "xsect", "approx", "net_goal", "capture"),
                "ParamTol": ("new", "value"),
            }.items()
            for name in names
        },
        ("lib", "<Length as Add>::add"): "units",
        ("lib", "<Length as Sub>::sub"): "units",
        ("lib", "<Length as Mul<f64>>::mul"): "units",
        ("lib", "<Length as Div<f64>>::div"): "units",
        ("lib", "coincident"): "units",
    },
    imports={"units": {n: "core::ops" for n in ("Add", "Div", "Mul", "Sub")}},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use core::ops::{ Add, Div, Mul, Sub };'
        " ghost { from RattleIeee.Float use Float }; type Real = MaybeNan<f64>; impl Length {} impl Accuracy"
        " {} impl Resolution {} impl ParamTol {}",
    },
    structs={("lib", n): "units" for n in ("Length", "Accuracy", "Resolution", "ParamTol")},
    consts={
        ("lib", "Length::ZERO"): "units",
        ("lib", "Accuracy::ZERO"): "units",
    },
    impls={
        ("lib", "<Length as Add>"): ("units", ()),
        ("lib", "<Length as Sub>"): ("units", ()),
        ("lib", "<Length as Mul<f64>>"): ("units", ()),
        ("lib", "<Length as Div<f64>>"): ("units", ()),
        ("lib", "<Resolution as Default>"): ("units", ()),
    },
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool"
        " { self.abs() < f64::INFINITY } }",
    },
    unlike={
        ("lib", "const Resolution::DEFAULT"): ("units", "`ZONE_DEFAULT` is a constant of the same file, with the value of `crate::consts::ZONE_DEFAULT`"),
    },
    different={
        ("lib", "<Resolution as Default>::default"): ("units", "it is the same, and it names `Resolution::DEFAULT`"),
    },
    helpers={
        ("lib", "const ZONE_DEFAULT"): "it is `crate::consts::ZONE_DEFAULT`, and only `Resolution::DEFAULT` uses it",
    },
    complete=("units",),
)
