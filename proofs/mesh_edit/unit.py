"""The unit of `proofs/mesh_edit` for `compare.py`."""
from units import Unit

FUNCTIONS = (
    "deform", "reverses_winding", "placed_point", "snap_to_plane", "crossing", "mirror", "mirror_seam_limit",
    "plane_snap_limit",
)

UNIT = Unit(
    name="mesh_edit",
    generic=True,
    rust={"mesh_edit": "crates/scx-num/src/mesh_edit.rs"},
    rattle={"lib": "proofs/mesh_edit/src/lib.rt"},
    functions={("lib", n): "mesh_edit" for n in FUNCTIONS},
    imports={
        "mesh_edit": {"Affine": "crate::math", **{n: "crate::vector3d" for n in ("Point3", "Vec3")}},
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use affine::Affine;'
        " use vectors::{FloatTests, Point3, Vec3}; type Real = MaybeNan<f64>;",
    },
    closures={
        ("lib", "crossing"): (
            "half = |a: Real, b: Real| -> (Real, Real, Real)", "along = |a: Real, b: Real| -> Real",
        ),
        ("lib", "plane_snap_limit"): ("row = |v: Vec3| -> Option<Real>",),
    },
    complete=("mesh_edit",),
)
