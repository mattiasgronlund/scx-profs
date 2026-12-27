"""The text comparison of `crates/scx-num/src/matrix.rs`: the parts that `scx-algo` calls."""

from units import Unit

METHODS = (
    "new", "try_new", "offset", "slot", "get", "put", "at", "set_at", "add_to", "is_symmetric", "clear",
    "lu_decompose", "solve_with_lu", "rotate",

)  # fmt: skip

UNIT = Unit(
    name="matrix",
    generic=True,
    rust={"matrix": "crates/scx-num/src/matrix.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/matrix/src/lib.rt"},
    functions={
        ("lib", "out_of_range"): "matrix",
        ("lib", "sort_eigen_system"): "matrix",
        **{("lib", f"Matrix::{n}"): "matrix" for n in METHODS},
    },
    different={
        ("lib", "Matrix::solve_linear_system"): ("matrix", "Rattle has the body of the closure of `NumError::call(OP)` for that call"),
        ("lib", "Matrix::make_identity"): ("matrix", "a `while` with the index `at` stands for `iter_mut().step_by(step)`"),
        ("lib", "Matrix::jacobi"): ("matrix", "it is the same, and it calls `Matrix::make_identity`"),
        ("lib", "Matrix::compute_3x3_eigen_vectors"): ("matrix", "it is the same, and it calls `Matrix::jacobi`"),
    },
    structs={("lib", n): "matrix" for n in ("Matrix", "LuDecomposition", "LinearSolution", "JacobiState")},
    imports={
        "matrix": {
            "NumFailure": "crate::error",
            "Invalid": "crate::error",
            "Limit": "crate::error",
            "NumError": "crate::error",
            "Result": "crate::error",
            "EFF_ZERO": "crate::math",
            "is_zero": "crate::tol",
            "Vec3": "crate::vector3d",
            "sqrt": "crate::vector3d",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast; use errors::{'
        " Invalid, Limit, NumError, NumFailure, Result }; use ranges::is_zero; use vectors::{ FloatTests,"
        " Vec3, sqrt }; ghost { from Rattle.errors.types use Invalid, NumFailure }; type Real = MaybeNan<f64>;"
        " impl Matrix {}",
    },
    # `scx-algo` does not call the functions of `matrix.rs` that are here.
    left_out={
        "math": (
            "<Affine as TryFrom<[[f64; 4]; 4]>>",
            "<ArcRefusal as core::fmt::Display>",
            "<ArcRefusal as std::error::Error>",
            "<LinesOnCircleRefusal as core::fmt::Display>",
            "<LinesOnCircleRefusal as std::error::Error>",
            "<[[f64; 4]; 4] as From<Affine>>",
        ),
        "matrix": (
            "struct EigenSystem",
            "fn pythag",
            "fn vget",
            "fn vset",
            *(
                f"fn Matrix::{n}"
                for n in (
                    "from_row_major",
                    "num_rows",
                    "num_columns",
                    "as_slice",
                    "row",
                    "row_mut",
                    "set_size",
                    "eigen_system_jacobi",
                    "transpose",
                    "sv_decompose",
                )
            ),
        ),
    },
    closures={("lib", "Matrix::compute_3x3_eigen_vectors"): ("col = |c: usize| -> Result<Vec3>",)},
    underived={
        ("lib", "Matrix"): ("PartialEq",),
        ("lib", "LuDecomposition"): ("Eq", "PartialEq"),
        ("lib", "LinearSolution"): ("PartialEq",),
    },
    consts={
        ("lib", "MAX_MATRIX_SIZE"): "matrix",
        ("lib", "JACOBI_MAX_SWEEPS"): "matrix",
    },
    helpers={
        ("lib", "const TWO"): "`Matrix::jacobi` uses it for `2.0`",
        ("lib", "const FIFTH"): "`Matrix::jacobi` uses it for `0.2`",
        ("lib", "const HUNDRED"): "`Matrix::jacobi` uses it for `100.0`",
    },
    complete=("matrix",),
    not_proved=("The error bounds of the solvers: how near a solution or an eigenvector is to the exact one.",),
)
