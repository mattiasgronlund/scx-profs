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
        ("lib", "<TmN as Add>::add"): "taylor",
        ("lib", "<TmN as Sub>::sub"): "taylor",
        ("lib", "<TmN as Mul>::mul"): "taylor",
    },
    imports={},
    fixed={},
    heads={},
    traits={},
    impls={
        ("lib", "<TmN as Add>"): ("taylor", ()),
        ("lib", "<TmN as Sub>"): ("taylor", ()),
        ("lib", "<TmN as Mul>"): ("taylor", ()),
    },
    left_out={
        "taylor": (
            "TmN::from_poly", "TmN::from_points", "TmN::mid_poly", "TmN::with_rem",
            "TmN::add_ivl", "TmN::at", "TmN::recip", "TmN::sqrt_tm", "TmN::sin_cos_s", "TmN::acos_s",
            "<TmN as Div>", "<TmN as Ring>",
        ),
    },
    rattle_only={},
    not_proved=(
        "`Div` of `TmN`, `recip` and `Ring for TmN`: not written yet",
    ),
)
