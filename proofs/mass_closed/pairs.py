# Written for solidcorex. Apache-2.0.
"""What `compare_mass.py` compares of `mass_closed`: `closed.rs`, and the turned frame of `flux.rs`, at a commit of SCX `main`."""
from compare_mass import Const, Crate, Diff, Pair

UNREAD = "no compared text reads this: Rattle refuses a field or a variant that is not there"
FIELDS = {
    "Sphere": ("frame", "radius", "sense"),
    "Cylinder": ("frame", "radius", "sense"),
    "Cone": ("frame", "radius", "sense", "slope"),
    "Torus": ("frame", "major", "minor", "sense"),
}

CRATE = Crate(
    commit="f97ba8891c",
    rust={
        "closed": "crates/scx-mass/src/closed.rs",
        "flux": "crates/scx-mass/src/flux.rs",
        "extent": "crates/scx-num/src/extent3d.rs",
        "frame": "crates/scx-num/src/frame.rs",
        "surface": "crates/scx-surface/src/surface.rs",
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
        *(Pair("closed", n, "lib", n) for n in ("Kind::rect_in", "Kind::prim", "Kind::along_u", "Kind::along_v", "Trigs::of")),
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
        # The types
        *(Pair("closed", n, "lib", n) for n in ("struct Kind", "enum VAxis", "enum Shape", "struct AlongU", "struct AlongV", "struct Trigs")),
        Pair("flux", "struct Flux", "flux", "struct Flux"),
        Pair("frame", "enum Sense", "surface", "enum Sense", (Diff("#[default]", "", "no compared text takes a default"),)),
        *(Pair(s.lower(), f"struct {s}", "surface", f"struct {s}") for s in ("Sphere", "Cylinder", "Torus")),
        Pair("cone", "struct Cone", "surface", "struct Cone", (Diff("half_angle: f64,", "", UNREAD),)),
        Pair(
            "surface",
            "enum Surface",
            "surface",
            "enum Surface",
            (
                Diff("Plane(Plane),", "", "`Other` stands for this: the compared text has one arm `_` for all of them"),
                Diff("Nurbs(Arc<NurbsSurface<3>>), Procedural(Arc<Procedural>)", "Other", "`Other` stands for these two and for the plane"),
            ),
        ),
    ),
    own={
        "FloatSteps for Real": "`next_up` and `next_down` of `f64`, by its bits",
        "FloatSteps": "the trait of these two",
    },
)
