# Written for solidcorex. Apache-2.0.
"""The unit of `proofs/mass_closed` for `compare.py`: `closed.rs`, and the turned frame of `flux.rs`.

The name is not `unit.py`: `compare.py` accepts all functions but it finds that `Surface` is `scx_surface::Surface` in Rust and
`mass_closed::surface::Surface` in Rattle. Give this file the name `unit.py` when a unit compares the two.

The Rust text is that of the repair of issue #953. Compare with a tree that has it: SCX main 3c5dafa1b9 has an older `closed.rs`.
"""
from units import Unit

METHODS = ("of", "on", "angle", "rect", "rect_in", "prim", "g")

UNIT = Unit(
    name="mass_closed",
    generic=True,
    rust={
        "closed": "crates/scx-mass/src/closed.rs",
        "flux": "crates/scx-mass/src/flux.rs",
    },
    rattle={"lib": "proofs/mass_closed/src/lib.rt", "rt_flux": "proofs/mass_closed/src/flux.rt"},
    functions={
        **{("lib", n): "closed" for n in ("rect", "rect_angles", "rect_on", "arc_angle", "i", "cross_last", "Trigs::of")},
        **{("lib", f"Kind::{n}"): "closed" for n in METHODS},
        ("rt_flux", "Flux::coord"): "flux",
        ("rt_flux", "Flux::turn"): "flux",
    },
    imports={
        "closed": {
            "PI": "core::f64::consts",
            "Frame": "scx_num::frame",
            "Ivl": "scx_num::interval",
            "Trig": "scx_num::trig",
            "Surface": "scx_surface",
            "Flux": "crate::flux",
        },
        "flux": {
            "Extent3d": "scx_num::extent3d",
            "Axis": "scx_num::vector3d",
            "Point3": "scx_num::vector3d",
            "reference": "crate::face",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] mod flux; mod surface; use core::num::MaybeNan; use affine::Frame; use interval::Ivl;'
        " use trig::Trig; use crate::flux::Flux; use crate::surface::Surface; ghost { from Rattle.interval.types use Ivl };"
        " ghost { use Rattle.interval.specs as interval_specs }; type Real = MaybeNan<f64>; impl Kind {} impl Trigs {}",
        "rt_flux": "use core::num::MaybeNan; use extents::Extent3d; use vectors::{Axis, FloatTests, Point3, Vec3}; type Real = MaybeNan<f64>;"
        " impl Flux {}",
    },
    structs={("lib", "Kind"): "closed", ("lib", "Trigs"): "closed", ("rt_flux", "Flux"): "flux"},
    enums={("lib", "VAxis"): "closed", ("lib", "Shape"): "closed"},
    consts={("lib", "TAN_PI_8"): "closed"},
    different={
        ("rt_flux", "axis_of"): ("flux", "`Extent3d::size` is the function `size`: `extents` does not have it"),
    },
    closures={
        ("lib", "Kind::rect"): ("theta = |v: Ivl| -> Ivl",),
    },
    helpers={
        ("rt_flux", "fn size"): "`Extent3d::size` for `axis_of`",
        ("rt_flux", "const HALF"): "`axis_of` uses it for `0.5`",
    },
    left_out={},
    complete=(),
    rattle_only={
        ("lib", "FloatSteps"): "trait FloatSteps: Copy { fn next_up(self) -> Self; fn next_down(self) -> Self; }",
        ("lib", "<f64 as FloatSteps>"): "impl FloatSteps for f64"
        " { fn next_up(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) }"
        " fn next_down(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_down()) } }",
    },
    not_proved=(),
)
