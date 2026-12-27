"""The unit of `proofs/transform` for `compare.py`."""
from units import Unit

METHODS = (
    "new", "matrix", "get_row", "with_row", "approx_eq", "natural_param_domain", "to_origin", "to_x_axis", "to_y_axis",
    "to_z_axis", "to_disp", "with_affine_column", "with_to_origin", "with_to_x_axis", "with_to_y_axis",
    "with_to_z_axis", "with_to_disp", "transform_vector", "then",
    "scaled", "mirrored", "evaluate_simple", "is_bounded_simple",
    "is_curve_in_param_domain_simple", "from_matrix", "inv_transform_point", "inv_transform_vector",
    "inv_evaluate_guess_point_simple", "inverted",
)

UNIT = Unit(
    name="transform",
    generic=True,
    rust={"transform": "crates/scx-num/src/transform.rs"},
    rattle={"lib": "proofs/transform/src/lib.rt"},
    functions={
        **{("lib", f"Transform::{n}"): "transform" for n in METHODS},
        ("lib", "<Transform as Default>::default"): "transform",
        ("lib", "<Transform as From<[[f64; 4]; 4]>>::from"): "transform",
        ("lib", "<[[f64; 4]; 4] as From<Transform>>::from"): "transform",
    },
    imports={
        "transform": {
            **{n: "crate::error" for n in ("Invalid", "Limit", "NumError", "Result")},
            **{n: "crate::small_matrix" for n in ("inverse_3x3", "inverse_4x4", "mult_4x4")},
            **{n: "crate::vector3d" for n in ("Point3", "Vec3")},
            "ParamDomain": "crate::domain",
            "is_zero": "crate::tol",
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use errors::{ Invalid, Limit, NumError, Result'
        " }; use ranges::{ ParamDomain, is_zero }; use small_matrix::{ inverse_3x3, inverse_4x4, mult_4x4 };"
        " use vectors::{ FloatTests, Point3, Vec3 }; type Real = MaybeNan<f64>; impl Transform {}",
    },
    structs={("lib", "Transform"): "transform"},
    impls={
        ("lib", "<Transform as Default>"): ("transform", ()),
        ("lib", "<Transform as From<[[f64; 4]; 4]>>"): ("transform", ()),
        ("lib", "<[[f64; 4]; 4] as From<Transform>>"): ("transform", ()),
    },
    partial=(("lib", "Transform::approx_eq"), ("lib", "Transform::mirrored")),
    consts={
        ("lib", "Transform::IDENTITY"): "transform",
    },
    complete=("transform",),
)
