"""The text comparison of `crates/scx-algo/src/bernstein.rs`."""

from units import Unit

POLY = (
    "new", "new_wide", "new_within", "constant", "degrees", "coefficients", "rows", "min_coefficient",
    "max_coefficient", "max_abs_coefficient", "scale", "deriv_u", "deriv_v", "transpose_uv", "flip_v",
    "one_minus_v", "div_v1", "transpose", "split_v", "split_u", "restrict", "nonneg",


)  # fmt: skip
BOUNDED = (
    "exact", "is_finite", "transpose_uv", "flip_v",



)  # fmt: skip
ALGEBRA = (
    "mul", "add", "sub", "add_scaled", "constant", "deriv_u", "deriv_v", "scale", "transpose_uv", "flip_v", "div_v1",
)  # fmt: skip
POLY3 = (
    "new", "map", "flip_v", "transpose_uv",

)  # fmt: skip
BERNSTEIN3 = ("restrict", )
BOUNDED3 = ("unbounded", )
PLAIN = (
    "pascal_rows", "product_rounding",
    "invalid", "push_new", "bernstein_halves",
    "polygon_crossing", "nonneg", "halve_rows", "halve_columns",
    "accumulate_any",
)  # fmt: skip

UNIT = Unit(
    name="bernstein",
    generic=True,
    rust={
        "bernstein": "crates/scx-algo/src/bernstein.rs",
        "certified": "crates/scx-num/src/certified.rs",
    },
    rattle={"lib": "proofs/bernstein/src/lib.rt"},
    functions={
            ("lib", "<RootLimits as Default>::default"): "bernstein",
        ("lib", "gamma"): "certified",
        **{("lib", n): "bernstein" for n in PLAIN},
        **{("lib", f"Bernstein2::{n}"): "bernstein" for n in POLY},
        ("lib", "Half::range"): "bernstein",
        **{("lib", f"Bounded::{n}"): "bernstein" for n in BOUNDED},
        **{("lib", f"Poly3::{n}"): "bernstein" for n in POLY3},
        **{("lib", f"Bernstein3::{n}"): "bernstein" for n in BERNSTEIN3},
        **{("lib", f"Bounded3::{n}"): "bernstein" for n in BOUNDED3},
        **{
            ("lib", "<Bernstein2 as Algebra>::constant"): "bernstein",
            ("lib", "<Bernstein2 as Algebra>::deriv_u"): "bernstein",
            ("lib", "<Bernstein2 as Algebra>::deriv_v"): "bernstein",
            ("lib", "<Bernstein2 as Algebra>::scale"): "bernstein",
            ("lib", "<Bernstein2 as Algebra>::transpose_uv"): "bernstein",
            ("lib", "<Bernstein2 as Algebra>::flip_v"): "bernstein",
            ("lib", "<Bernstein2 as Algebra>::div_v1"): "bernstein",
            ("lib", "<Bounded as Algebra>::constant"): "bernstein",
            ("lib", "<Bounded as Algebra>::transpose_uv"): "bernstein",
            ("lib", "<Bounded as Algebra>::flip_v"): "bernstein",
        },
        ("lib", "bicubic_product"): "bernstein",
        ("lib", "Bernstein2::bicubic"): "bernstein",
    },
    structs={("lib", "Bernstein2"): "bernstein", ("lib", "Bounded"): "bernstein",
             ("lib", "RootLimits"): "bernstein", ("lib", "Roots"): "bernstein", ("lib", "Poly3"): "bernstein"},
    types={("lib", "Bernstein3"): "bernstein", ("lib", "Bounded3"): "bernstein"},
    enums={("lib", "Half"): "bernstein", ("lib", "Nonneg"): "bernstein"},
    traits={("lib", "Algebra"): ("bernstein", ALGEBRA, ("Sized",))},
    impls={
        **{("lib", f"<{t} as Algebra>"): ("bernstein", ()) for t in ("Bernstein2", "Bounded")},
        ("lib", "<RootLimits as Default>"): ("bernstein", ()),
    },
    closures={
        ("lib", "Bernstein2::mul_within"): ("scaled = |f: &Self| -> Vec<Real>",),
    },
    imports={},
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast; use'
        " std::borrow::Cow; use errors::{ Invalid, NumError, Result }; use vectors::Vec3; type Real ="
        " MaybeNan<f64>; impl Bernstein2 {} impl Bernstein2 {} impl<P> Poly3<P> {} impl<P: Algebra + Drop>"
        " Poly3<P> {} impl Bernstein3 {} impl Bounded3 {} impl Half {} impl Bounded {} impl RootLimits {}",
    },
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; fn next_up(self) -> Self;"
        " fn next_down(self) -> Self; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
        " fn next_up(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) }"
        " fn next_down(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_down()) } }",
    },
    part=True,
    different={
        ("lib", "pascal"): ("bernstein", "Rust makes the table one time in a `static` `OnceLock`. Rattle makes it in each call"),
        ("lib", "pascal_wide"): ("bernstein", "Rust makes the table one time in a `static` `OnceLock`. Rattle makes it in each call"),
        ("lib", "binomial"): ("bernstein", "it uses the constant `LOW`, a table of tables, which no rule compares"),
        ("lib", "eval_1d"): ("bernstein", "`|s| s.split_last_mut()` stands for `<[f64]>::split_last_mut` as the argument of `and_then`"),
        ("lib", "accumulate"): ("bernstein", "Rattle does not have `and_then(|s| <&mut [f64; N]>::try_from(s).ok())`: the loop after it uses the slice and not an array"),
        ("lib", "det3"): ("bernstein", "`let [x, y, z] = row;` in the body of `at` stands for the pattern in its head"),
        ("lib", "Bernstein2::mul_within"): ("bernstein", "`get_mut(i..i + other.c.len())` stands for `get_mut(i..)`, and Rattle does not have the case `core::ptr::eq(self, other)`, which only saves the second call of `bicubic`"),
        ("lib", "tabled"): ("bernstein", "it is the same, and it calls `pascal`"),
        ("lib", "binomials"): ("bernstein", "it is the same, and it calls `pascal`"),
        ("lib", "bisect"): ("bernstein", "it is the same, and it calls `eval_1d`"),
        ("lib", "simple_root"): ("bernstein", "it is the same, and it calls `eval_1d`"),
        ("lib", "value_and_slope"): ("bernstein", "it is the same, and it calls `pascal`"),
        ("lib", "det4_minors"): ("bernstein", "it is the same, and it calls `det3`"),
        ("lib", "Bernstein2::eval"): ("bernstein", "it is the same, and it calls `eval_1d`"),
        ("lib", "Bernstein2::mul"): ("bernstein", "it is the same, and it calls `Bernstein2::mul_within`"),
        ("lib", "Bernstein2::mul_wide"): ("bernstein", "it is the same, and it calls `Bernstein2::mul_within`"),
        ("lib", "Bernstein2::mul_coefficient"): ("bernstein", "it is the same, and it calls `binomial`"),
        ("lib", "Bernstein2::elevate_within"): ("bernstein", "it is the same, and it calls `Bernstein2::mul_within`"),
        ("lib", "Bernstein2::det3"): ("bernstein", "it is the same, and it calls `det3`"),
        ("lib", "Bounded::det3"): ("bernstein", "it is the same, and it calls `det3`"),
        ("lib", "roots_in"): ("bernstein", "it is the same, and it calls `simple_root`"),
        ("lib", "newton_root"): ("bernstein", "it is the same, and it calls `value_and_slope`"),
        ("lib", "det4_along"): ("bernstein", "it is the same, and it calls `Bernstein2::mul`"),
        ("lib", "Bernstein2::elevate"): ("bernstein", "it is the same, and it calls `Bernstein2::elevate_within`"),
        ("lib", "Bernstein2::elevate_wide"): ("bernstein", "it is the same, and it calls `Bernstein2::elevate_within`"),
        ("lib", "Bernstein2::det4_minors"): ("bernstein", "it is the same, and it calls `det4_minors`"),
        ("lib", "Bounded::mul"): ("bernstein", "it is the same, and it calls `Bernstein2::mul`"),
        ("lib", "Bounded::mul_wide"): ("bernstein", "it is the same, and it calls `Bernstein2::mul_wide`"),
        ("lib", "Bounded::det4_minors"): ("bernstein", "it is the same, and it calls `det4_minors`"),
        ("lib", "Poly3::dot"): ("bernstein", "it is the same, and it calls `Bernstein2::mul`"),
        ("lib", "Poly3::cross"): ("bernstein", "it is the same, and it calls `Bernstein2::mul`"),
        ("lib", "Poly3::mul_each"): ("bernstein", "it is the same, and it calls `Bernstein2::mul`"),
        ("lib", "Bernstein3::eval"): ("bernstein", "it is the same, and it calls `Bernstein2::eval`"),
        ("lib", "Bounded3::dot_wide"): ("bernstein", "it is the same, and it calls `Bernstein2::mul_wide`"),
        ("lib", "Bounded3::cross_wide"): ("bernstein", "it is the same, and it calls `Bernstein2::mul_wide`"),
        ("lib", "bernstein_roots"): ("bernstein", "it is the same, and it calls `roots_in`"),
        ("lib", "Bernstein2::raised"): ("bernstein", "it is the same, and it calls `Bernstein2::elevate_wide`"),
        ("lib", "Bernstein2::det4_along"): ("bernstein", "it is the same, and it calls `det4_along`"),
        ("lib", "Bounded::det4_along"): ("bernstein", "it is the same, and it calls `det4_along`"),
        ("lib", "<Bernstein2 as Algebra>::mul"): ("bernstein", "it is the same, and it calls `Bernstein2::mul`"),
        ("lib", "<Bounded as Algebra>::mul"): ("bernstein", "it is the same, and it calls `Bounded::mul`"),
        ("lib", "Bernstein2::add_scaled"): ("bernstein", "it is the same, and it calls `Bernstein2::raised`"),
        ("lib", "Bernstein2::add"): ("bernstein", "it is the same, and it calls `Bernstein2::add_scaled`"),
        ("lib", "Bernstein2::sub"): ("bernstein", "it is the same, and it calls `Bernstein2::add_scaled`"),
        ("lib", "Bounded::add_scaled"): ("bernstein", "it is the same, and it calls `Bernstein2::add_scaled`"),
        ("lib", "<Bernstein2 as Algebra>::add_scaled"): ("bernstein", "it is the same, and it calls `Bernstein2::add_scaled`"),
        ("lib", "Bounded::plus_scaled"): ("bernstein", "it is the same, and it calls `Bounded::add_scaled`"),
        ("lib", "Bounded::sub"): ("bernstein", "it is the same, and it calls `Bounded::add_scaled`"),
        ("lib", "Bounded::add"): ("bernstein", "it is the same, and it calls `Bounded::add_scaled`"),
        ("lib", "Poly3::sub"): ("bernstein", "it is the same, and it calls `Bernstein2::sub`"),
        ("lib", "Poly3::add"): ("bernstein", "it is the same, and it calls `Bernstein2::add`"),
        ("lib", "<Bernstein2 as Algebra>::add"): ("bernstein", "it is the same, and it calls `Bernstein2::add`"),
        ("lib", "<Bernstein2 as Algebra>::sub"): ("bernstein", "it is the same, and it calls `Bernstein2::sub`"),
        ("lib", "<Bounded as Algebra>::add_scaled"): ("bernstein", "it is the same, and it calls `Bounded::add_scaled`"),
        ("lib", "<Bounded as Algebra>::add"): ("bernstein", "it is the same, and it calls `Bounded::add`"),
        ("lib", "<Bounded as Algebra>::sub"): ("bernstein", "it is the same, and it calls `Bounded::sub`"),
        ("lib", "rounded_up"): ("bernstein", "the constant `MIN_POSITIVE` stands for `f64::MIN_POSITIVE`"),
        ("lib", "Bounded::mul_bounded"): ("bernstein", "it is the same, and it calls `rounded_up`"),
        ("lib", "Bounded::deriv_u"): ("bernstein", "it is the same, and it calls `rounded_up`"),
        ("lib", "Bounded::deriv_v"): ("bernstein", "it is the same, and it calls `rounded_up`"),
        ("lib", "Bounded::halving_error"): ("bernstein", "it is the same, and it calls `rounded_up`"),
        ("lib", "Bounded::div_v1"): ("bernstein", "it is the same, and it calls `rounded_up`"),
        ("lib", "Bounded::nonneg"): ("bernstein", "it is the same, and it calls `rounded_up`"),
        ("lib", "Bounded::scale"): ("bernstein", "it is the same, and it calls `rounded_up`"),
        ("lib", "Bounded::halves_u"): ("bernstein", "it is the same, and it calls `Bounded::halving_error`"),
        ("lib", "Bounded::quarter"): ("bernstein", "it is the same, and it calls `Bounded::halving_error`"),
        ("lib", "Poly3::div_v1"): ("bernstein", "it is the same, and it calls `Bounded::div_v1`"),
        ("lib", "<Bounded as Algebra>::deriv_u"): ("bernstein", "it is the same, and it calls `Bounded::deriv_u`"),
        ("lib", "<Bounded as Algebra>::deriv_v"): ("bernstein", "it is the same, and it calls `Bounded::deriv_v`"),
        ("lib", "<Bounded as Algebra>::div_v1"): ("bernstein", "it is the same, and it calls `Bounded::div_v1`"),
        ("lib", "<Bounded as Algebra>::scale"): ("bernstein", "it is the same, and it calls `Bounded::scale`"),
        ("lib", "Poly3::deriv_u"): ("bernstein", "it is the same, and it calls `<Bounded as Algebra>::deriv_u`"),
        ("lib", "Poly3::deriv_v"): ("bernstein", "it is the same, and it calls `<Bounded as Algebra>::deriv_v`"),
        ("lib", "Poly3::scale"): ("bernstein", "it is the same, and it calls `<Bounded as Algebra>::scale`"),
    },
    consts={
        ("lib", "OP"): "bernstein",
        ("lib", "RootLimits::DEFAULT"): "bernstein",
        ("lib", "NEWTON_STEPS"): "bernstein",
        ("lib", "CERTIFICATE_ULPS"): "bernstein",
        ("lib", "LOW"): "bernstein",
    },
    helpers={
        ("lib", "const MIN_POSITIVE"): "`rounded_up` uses it for `f64::MIN_POSITIVE`",
        ("lib", "const TWO"): "a name for `2.0`: only a function of `different` uses it",
        ("lib", "const NAN"): "a name for `f64::NAN`: only a function of `different` uses it",
    },
)
