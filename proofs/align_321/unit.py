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
        "That `rms` is finite when the float `spread` with the part for the roundings (`with_roundings`: 2^-46 + 3 (n + 2) / 2^52 of the"
        " spread for `n` points, and 2^-900) is above the largest float, or when there are more than 2^39 points. No case is known where it"
        " is infinite. The missing fact is a limit for the error of the Jacobi solver for sums near the largest float: `matrix` has one only"
        " for entries of at most 2^437.",
        "That the sum of the squares of the distances from the plane is not above `spread`, as a comment in `fit_primary` says, for each"
        " input. The clause `below_spread` promises it if the fit is good: coordinates of at most 2^200, at most 2^32 points, a solver that"
        " settles with safe rotations (`WhenSettled` and `SolverGentle` in `fit`), an error of the fit of at most half of the spread, and a"
        " spread of at least 2^-800. Without these conditions, the clause `numbers` has the limit with the part for the roundings, for at"
        " most 2^39 points. No case is known where the sum is above `spread`: in 19705288 random fits it was at most 0.3334 of it. The"
        " comment says the same for the eigenvalues of the matrix of the fit, and there it is false by some roundings.",
        "The text of the errors (`Display`).",
    ),
)
