# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_closed`: `closed.rs`, and the turned frame of `flux.rs`, at the commit of SCX #962."""
from compare_mass import Const, Crate, Diff, Pair

FIELDS = {
    "Sphere": ("frame", "radius", "sense"),
    "Cylinder": ("frame", "radius", "sense"),
    "Cone": ("frame", "radius", "sense", "slope"),
    "Torus": ("frame", "major", "minor", "sense"),
}

CRATE = Crate(
    commit="a643b46d0a",
    rust={
        "closed": "crates/scx-mass/src/closed.rs",
        "flux": "crates/scx-mass/src/flux.rs",
        "extent": "crates/scx-num/src/extent3d.rs",
        "frame": "crates/scx-num/src/frame.rs",
        **{k: f"crates/scx-surface/src/{k}.rs" for k in ("sphere", "cylinder", "cone", "torus")},
    },
    rattle={"lib": "src/lib.rt", "flux": "src/flux.rt", "surface": "src/surface.rt"},
    consts=(
        Const("TAN_PI_8", "closed", "lib"),
        Const(
            "PI",
            "closed",
            "lib",
            "use core::f64::consts::PI;",
            "const PI: Real = MaybeNan::new(f64::from_bits(0x4009_21fb_5444_2d18));",
            "the bits are those of `core::f64::consts::PI`",
        ),
    ),
    pairs=(
        *(Pair("closed", n, "lib", n) for n in ("rect", "rect_angles", "rect_on", "arc_angle", "i", "cross_last")),
        *(Pair("closed", f"Kind::{n}", "lib", f"Kind::{n}") for n in ("of", "on", "angle")),
        Pair(
            "closed",
            "Kind::rect",
            "lib",
            "Kind::rect",
            (
                Diff("", "-> Ivl {", "Rattle needs the type of the result and the braces for the contract of a closure"),
                Diff("", "}", "the end of that body"),
            ),
        ),
        *(Pair("closed", n, "lib", n) for n in ("Kind::rect_in", "Kind::prim", "Kind::g", "Trigs::of")),
        Pair(
            "flux",
            "Flux::turn",
            "flux",
            "Flux::turn",
            (
                Diff("<T>", "<T: Drop>", "Rattle drops a value only with this bound"),
                Diff("[x, y, z]: [T; 3]", "a: [T; 3]", "a pattern in the parameters is a name in Rattle"),
                Diff("", "let [x, y, z] = a;", "the first line of the body has the pattern"),
            ),
        ),
        Pair("flux", "Flux::coord", "flux", "Flux::coord"),
        Pair("flux", "axis_of", "flux", "axis_of", (Diff("b.size()", "size(b)", "`Extent3d::size` is a function of this file"),)),
        Pair(
            "extent",
            "Extent3d::size",
            "flux",
            "size",
            (
                Diff("&self", "b: &Extent3d", "a function in place of a method"),
                Diff(
                    "self.max.x - self.min.x, self.max.y - self.min.y, self.max.z - self.min.z",
                    "b.x_length(), b.y_length(), b.z_length()",
                    "the three lengths are these differences: `compare.py` compares the crate `extents`",
                ),
            ),
        ),
        Pair("frame", "Sense::sign", "surface", "Sense::sign"),
        *(Pair(s.lower(), f"{s}::{f}", "surface", f"{s}::{f}") for s, names in FIELDS.items() for f in names),
    ),
    own={
        "FloatSteps for Real": "`next_up` and `next_down` of `f64`, by its bits",
        "FloatSteps": "the trait of these two",
    },
)
