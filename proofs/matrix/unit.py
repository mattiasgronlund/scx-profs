"""The text comparison of `crates/scx-num/src/matrix.rs`: the parts that `scx-algo` calls."""

from units import Unit

METHODS = (
    "new", "try_new", "offset", "slot", "get", "put", "at", "set_at", "add_to", "is_symmetric", "clear",
    "lu_decompose", "solve_with_lu", "rotate",

)  # fmt: skip

SHAPES = ("from_row_major", "num_rows", "num_columns", "as_slice", "row", "row_mut", "set_size")

UNIT = Unit(
    name="matrix",
    generic=True,
    rust={"matrix": "crates/scx-num/src/matrix.rs", "math": "crates/scx-num/src/math.rs"},
    rattle={"lib": "proofs/matrix/src/lib.rt", "shapes": "proofs/matrix/src/shapes.rt", "eigen": "proofs/matrix/src/eigen.rt",
            "transpose": "proofs/matrix/src/transpose.rt", "svd": "proofs/matrix/src/svd.rt"},
    functions={
        ("lib", "out_of_range"): "matrix",
        ("lib", "sort_eigen_system"): "matrix",
        **{("lib", f"Matrix::{n}"): "matrix" for n in METHODS},
        **{("shapes", f"Matrix::{n}"): "matrix" for n in SHAPES},
        ("transpose", "Matrix::transpose"): "matrix",
        **{("svd", n): "matrix" for n in ("pythag", "vget", "vset", )},
    },
    structs={
        **{("lib", n): "matrix" for n in ("Matrix", "LuDecomposition", "LinearSolution", "JacobiState")},
        ("eigen", "EigenSystem"): "matrix",
    },
    different={
        ("lib", "Matrix::solve_linear_system"): ("matrix", "Rattle has the body of the closure of `NumError::call(OP)` for that call"),
        ("lib", "Matrix::make_identity"): ("matrix", "a `while` with the index `at` stands for `iter_mut().step_by(step)`"),
        ("lib", "Matrix::jacobi"): ("matrix", "it is the same, and it calls `Matrix::make_identity`"),
        ("lib", "Matrix::compute_3x3_eigen_vectors"): ("matrix", "it is the same, and it calls `Matrix::jacobi`"),
        ("eigen", "Matrix::eigen_system_jacobi"): ("matrix", "it is the same, and it calls `Matrix::jacobi`"),
        ("svd", "Matrix::sv_decompose"): ("matrix", "the texts have `let (mut c, mut f, mut h, mut s);` with no value, and no rule covers a `let` of a pair with no value"),
    },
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
    taken={
        ("eigen", "JACOBI_MAX_SWEEPS"): "lib",
        **{("svd", n): "lib" for n in ("ZERO", "ONE", "TWO")},
    },
    heads={
        "shapes": "use core::num::MaybeNan; use errors::{ Invalid, NumError, Result }; use crate::Matrix; type Real ="
        " MaybeNan<f64>; impl Matrix {}",
        "eigen": "use core::num::MaybeNan; use errors::{ NumError, NumFailure, Result }; use crate::{"
        " JACOBI_MAX_SWEEPS, Matrix }; type Real = MaybeNan<f64>; impl Matrix {}",
        "transpose": "use errors::Result; use crate::Matrix; impl Matrix {}",
        "svd": "use core::num::MaybeNan; use errors::{ NumError, NumFailure, Result }; use vectors::sqrt; use"
        " crate::{ Matrix, ONE, TWO, ZERO, out_of_range }; type Real = MaybeNan<f64>; impl Matrix {}",
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast; use errors::{'
        " Invalid, Limit, NumError, NumFailure, Result }; use ranges::is_zero; use vectors::{ FloatTests,"
        " Vec3, sqrt }; mod eigen; mod shapes; mod svd; mod transpose; use eigen::EigenSystem; ghost { from"
        " Rattle.errors.types use Invalid, NumFailure }; type Real = MaybeNan<f64>; impl Matrix {}",
    },
    # `scx-algo` does not call the functions of `matrix.rs` that are here.
    left_out={
        "math": (
            "<ArcRefusal as core::fmt::Display>",
            "<ArcRefusal as std::error::Error>",
            "<LinesOnCircleRefusal as core::fmt::Display>",
            "<LinesOnCircleRefusal as std::error::Error>",
        ),
    },
    closures={("lib", "Matrix::compute_3x3_eigen_vectors"): ("col = |c: usize| -> Result<Vec3>",)},
    underived={
        ("lib", "Matrix"): ("PartialEq",),
        ("lib", "LuDecomposition"): ("Eq", "PartialEq"),
        ("lib", "LinearSolution"): ("PartialEq",),
        ("eigen", "EigenSystem"): ("PartialEq",),
    },
    consts={
        ("lib", "MAX_MATRIX_SIZE"): "matrix",
        ("lib", "JACOBI_MAX_SWEEPS"): "matrix",
        ("svd", "SVD_MAX_ITERATIONS"): "matrix",
    },
    helpers={
        ("lib", "const TWO"): "`Matrix::jacobi` uses it for `2.0`",
        ("lib", "const FIFTH"): "`Matrix::jacobi` uses it for `0.2`",
        ("lib", "const HUNDRED"): "`Matrix::jacobi` uses it for `100.0`",
    },
    complete=("matrix",),
    not_proved=(
        "The error bounds of the solvers: how near a solution or an eigenvector is to the exact one."
        " For the Jacobi solver and a matrix of 3 rows, `lemmas/JacobiResult.antt` has a bound (`Accurate3`)."
        " After the third sweep it has the hypothesis `Gentle`, which the contract does not give.",
    ),
)
