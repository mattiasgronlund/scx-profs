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
        ("lib", "FlatOutline::shadow"): ("flat_face", "Rust derives `Hull2d::default`. In `proofs/extents` it gives `Hull2d::EMPTY`, and no unit compares the two"),
        ("lib", "FlatOutline::flush_target"): ("flat_face", "it is the same, and it calls `FlatOutline::shadow`"),
        ("lib", "flush_gap"): ("flat_face", "it is the same, and it calls `FlatOutline::shadow`"),
        ("lib", "FlatOutline::centre"): ("flat_face", "it is the same, and it calls `FlatOutline::flush_target`"),
        ("lib", "face_onto_plane"): ("flat_face", "it is the same, but no rule shows that `length_and_unit` is not the one of `Vec2`"),
    },
    helpers={
        ("lib", "const ONE"): "a name for `1.0`: only a function of `different` uses it",
    },
    complete=("flat_face",),
    not_proved=(
        "`FlatOutline::plane`: the distance of the first axis from the exact axis of `sketch_plane`. The promises say only that the"
        " axes are near unit and near square, and that the normal has the exact direction.",
        "The distance from the exact geometry for coordinates above 2^988, and for normals that are not unit vectors. For 1e308 and"
        " -1e308 the difference is infinite.",
    ),
)
