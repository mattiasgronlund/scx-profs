"""The unit of `proofs/taylor` for `compare.py`: a first part of the module."""
from units import Unit

UNIT = Unit(
    name="taylor",
    generic=True,
    rust={"taylor": "crates/scx-num/src/taylor_model.rs"},
    rattle={"lib": "proofs/taylor/src/lib.rt"},
    functions={
        ("lib", "is_zero"): "taylor",
        ("lib", "power_range"): "taylor",
        ("lib", "add0"): "taylor",
        ("lib", "neg"): "taylor",
        ("lib", "sub0"): "taylor",
        ("lib", "mul0"): "taylor",
        ("lib", "TmN::constant"): "taylor",
        ("lib", "TmN::whole"): "taylor",
        ("lib", "TmN::scale"): "taylor",
        ("lib", "TmN::poly_range"): "taylor",
        ("lib", "TmN::range"): "taylor",
        ("lib", "TmN::points"): "taylor",
        ("lib", "TmN::middles"): "taylor",
        ("lib", "TmN::recip"): "taylor",
        ("lib", "<TmN as Add>::add"): "taylor",
        ("lib", "<TmN as Sub>::sub"): "taylor",
        ("lib", "<TmN as Mul>::mul"): "taylor",
        ("lib", "<TmN as Div>::div"): "taylor",
        ("lib", "<TmN as Ring>::lift"): "taylor",
    },
    imports={},
    fixed={},
    heads={},
    traits={},
    impls={
        ("lib", "<TmN as Add>"): ("taylor", ()),
        ("lib", "<TmN as Sub>"): ("taylor", ()),
        ("lib", "<TmN as Mul>"): ("taylor", ()),
        ("lib", "<TmN as Div>"): ("taylor", ()),
        ("lib", "<TmN as Ring>"): ("taylor", ()),
    },
    left_out={
        "taylor": (
            "TmN::from_poly", "TmN::from_points", "TmN::mid_poly", "TmN::with_rem",
            "TmN::add_ivl", "TmN::at", "TmN::sqrt_tm", "TmN::sin_cos_s", "TmN::acos_s",
        ),
    },
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    not_proved=(
        "`range_ends`, `join_padded` and `div_pair` of `TmN`: Rust takes them from the trait, and Rattle repeats them in the `impl`",
        "a model with `N = 0` loses its constant: the laws of `Ring for TmN` need `N` not 0",
        "a quotient whose reciprocal has a coefficient without a number, such as `1 / (1e-200 + 1e200 t^2)`: the law of `/` leaves it out",
    ),
)
