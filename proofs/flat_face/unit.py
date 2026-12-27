"""The text comparison of `crates/scx-algo/src/geom/flat_face.rs`."""

from units import Unit

FUNCTIONS = (
    "FlatOutline::plane", "FlatOutline::anchor", "FlatOutline::moved", "FlatOutline::shadow",
    "FlatOutline::flush_target", "FlatOutline::centre", "looks_the_same_way", "flush_gap",
)

UNIT = Unit(
    name="flat_face",
    generic=True,
    rust={
        "flat_face": "crates/scx-algo/src/geom/flat_face.rs",
        "extent2d": "crates/scx-num/src/extent2d.rs",
        "extent1d": "crates/scx-num/src/extent1d.rs",
    },
    rattle={"lib": "proofs/flat_face/src/lib.rt"},
    others={"rt_extents": "proofs/extents/src/lib.rt"},
    functions={("lib", n): "flat_face" for n in (*FUNCTIONS, "face_onto_plane")},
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
    complete=("flat_face",),
    not_proved=(
        "The distance from the exact geometry for coordinates above 2^988: for 1e308 and -1e308 the difference is infinite. Also the"
        " distance of the gap, the height test and the motion for a `UnitVec3` whose exact square is more than 2^-48 from 1."
        " `UnitVec3::checked` takes no such vector (`checked` in `proofs/Facing.antt`).",
        "The test of `flush_gap` for a `facing` that is not 0: the formula is proved, and not the exact angle. For a `facing` of 0 the exact"
        " angle is proved for each length from 1e-12 to about 1e154.",
    ),
)
