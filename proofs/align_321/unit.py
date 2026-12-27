"""The text comparison of `crates/scx-algo/src/geom/align_321.rs`."""

from units import Unit

FUNCTIONS = ("finite", "in_plane", "source_frame", "frame_motion", "Align321Error::kind")

UNIT = Unit(
    name="align_321",
    generic=True,
    rust={"align_321": "crates/scx-algo/src/geom/align_321.rs"},
    rattle={"lib": "proofs/align_321/src/lib.rt"},
    functions={("lib", n): "align_321" for n in FUNCTIONS}
    | {("lib", n): "align_321" for n in ("fit_primary", "align_321",)},
    enums={("lib", n): "align_321" for n in ("Primary", "Secondary", "Align321Error")},
    structs={("lib", n): "align_321" for n in ("PrimaryFit", "Aligned")},
    consts={("lib", "DEFAULT_TOL"): "align_321"},
    imports={
        "align_321": {
            "fmt": "core",
            "ErrorKind": "scx_num::error",
            "Frame": "scx_num::frame",
            **{n: "scx_num::math" for n in ("Affine", "Point3", "UnitVec3", "Vec3")},
            **{n: "crate::geom::fit" for n in ("PointSetType", "best_fit_plane")},
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use affine::{Affine, Frame}; use errors::ErrorKind; use fit::{PointSetType, best_fit_plane};"
        " use vectors::{FloatTests, Point3, UnitVec3, Vec3}; type Real = MaybeNan<f64>; impl Align321Error {}",
    },
    underived={("lib", n): ("PartialEq",) for n in ("Primary", "Secondary", "PrimaryFit", "Aligned")},
    left_out={"align_321": ("<Align321Error as fmt::Display>", "<Align321Error as std::error::Error>")},
    different={
    },
    complete=("align_321",),
    not_proved=(
        "The distance of the motion from the exact rigid motion for origins above 2^498, or for a target frame whose axes are not"
        " within 11 / 2^52 of unit and square (`specs/Distance.antt` has the limits for the other frames).",
        "The distance from exact arithmetic for a secondary way with a field above 2^599 or a length below 2^-900. Between these limits and"
        " those of `IsSteady` (2^499 and 2^-450), the caller must give the limit for the angle between this way and the normal.",
        "For fitted points, the distance of the normal from that of the exact least-squares plane: this is a subject of `fit`. The exact"
        " source frame here has the normal of the fitted plane.",
        "That `rms` is finite when the sum of the squares of the distances from the center is above 2^1024 - 2^1007, or when there are"
        " more than 2^32 points. No case is known where it is infinite.",
        "That the sum of the squares of the distances from the plane is not above `spread`, as a comment in `fit_primary` says. The comment"
        " says the same for the eigenvalues of the matrix of the fit, and there it is false by some roundings.",
        "The text of the errors (`Display`).",
    ),
)
