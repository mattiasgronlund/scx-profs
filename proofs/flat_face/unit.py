"""The text comparison of `crates/scx-algo/src/geom/flat_face.rs`."""

from units import Unit

FUNCTIONS = (
    "FlatOutline::plane", "FlatOutline::anchor", "FlatOutline::moved",
    "looks_the_same_way",
)

UNIT = Unit(
    name="flat_face",
    generic=True,
    rust={"flat_face": "crates/scx-algo/src/geom/flat_face.rs"},
    rattle={"lib": "proofs/flat_face/src/lib.rt"},
    functions={("lib", n): "flat_face" for n in FUNCTIONS},
    enums={("lib", "FaceOntoPlane"): "flat_face"},
    structs={("lib", n): "flat_face" for n in ("Rim", "FlatOutline", "FlushTarget")},
    consts={("lib", "PARALLEL"): "flat_face"},
    imports={
        "flat_face": {
            "fmath": "scx_num",
            "Frame": "scx_num::frame",
            **{n: "scx_num::extent2d" for n in ("Extent2d", "Hull2d")},
            **{n: "scx_num::vector2d" for n in ("Point2", "Vec2")},
            **{n: "scx_num::vector3d" for n in ("Point3", "UnitVec3", "Vec3")},
            "sketch_plane": "super::datum",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] #![total] use core::num::MaybeNan; use affine::Frame; use datum::sketch_plane;'
        " use extents::{Extent2d, Hull2d}; use vectors::{FloatTests, Point2, Point3, UnitVec3, Vec2, Vec3};"
        " type Real = MaybeNan<f64>; impl FlatOutline {}",
    },
    underived={("lib", n): ("PartialEq",) for n in ("Rim", "FlatOutline", "FlushTarget", "FaceOntoPlane")},
    closures={
        ("lib", "FlatOutline::shadow"): ("seen = |p: Point3| -> Point2",),
        ("lib", "FlatOutline::moved"): ("rim = |r: &Rim| -> Rim",),
    },
    different={
        ("lib", "FlatOutline::shadow"): (
            "flat_face",
            "Rust derives `Hull2d::default`. In `proofs/extents` it gives `Hull2d::EMPTY`, and no unit compares the two. Also,"
            " Rust has one loop over `points.chain(rims)`. Rattle has the same loop over `points` and then over `rims`, because the library does"
            " not promise that a `chain` with a `flat_map` ends",
        ),
        ("lib", "FlatOutline::flush_target"): ("flat_face", "it is the same, and it calls `FlatOutline::shadow`"),
        ("lib", "flush_gap"): ("flat_face", "it is the same, and it calls `FlatOutline::shadow`"),
        ("lib", "FlatOutline::centre"): ("flat_face", "it is the same, and it calls `FlatOutline::flush_target`"),
        ("lib", "face_onto_plane"): ("flat_face", "it is the same, but no rule shows that `length_and_unit` is not the one of `Vec2`"),
    },
    helpers={
        ("lib", "const ONE"): "a name for `1.0`: only a function of `different` uses it",
        ("lib", "const COS_ROUNDING"): "`flush_gap` uses it. It has the value `MaybeNan::new(6.0 * f64::EPSILON)`",
    },
    complete=("flat_face",),
    not_proved=(
        "The distance from the exact geometry for coordinates above 2^988: for 1e308 and -1e308 the difference is infinite. Also the"
        " distance of the gap, the height test and the motion for normals that are not unit vectors: `flush_gap` makes the two normals unit"
        " only for its test, and it measures the height with the axis of the target as it is.",
        "The test of `flush_gap` for a `facing` that is not 0: the formula is proved, and not the exact angle. For a `facing` of 0 the exact"
        " angle is proved for each length from 1e-12 to about 1e154, which includes all that `UnitVec3::checked` takes.",
    ),
)
