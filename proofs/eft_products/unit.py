"""The unit of `proofs/eft_products` for `compare.py`."""
from units import EFT, Unit

UNIT = Unit(
    name="eft_products",
    generic=True,
    rust={"eft": EFT},
    rattle={"lib": "proofs/eft_products/src/lib.rt"},
    functions={("lib", n): "eft" for n in ("less_product", "exact_product")},
    imports={"eft": {}},
    fixed={},
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; fn next_up(self) -> Self; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64 { fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
        " fn next_up(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) } }",
    },
    heads={
        "lib": "use core::num::MaybeNan; use fmath_dd::two_sum; use fmath_split::two_prod; type Real = MaybeNan<f64>;",
    },
    consts={("lib", "SMALLEST_PRODUCT"): "eft"},
)
