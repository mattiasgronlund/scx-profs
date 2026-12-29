# Written for solidcorex. Apache-2.0.
"""What `compare.py` compares: one `Unit` for each proved crate of `proofs/`.

A crate for a module of `crates/scx-algo` or `crates/scx-num` has its unit in its own folder, in `unit.py`:
`from units import Unit`, and then `UNIT = Unit(..)`. `--part algo` compares all of them.
"""
import dataclasses
import functools
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FMATH = "crates/scx-num/src/fmath"
EFT = "crates/scx-num/src/eft.rs"
PASSES_ON = ("crates/scx-num/src/lib.rs", "crates/scx-num/src/error.rs", "crates/scx-num/src/math.rs", "crates/scx-algo/src/geom/line.rs", "crates/scx-algo/src/cdt.rs", "crates/scx-nurbs/src/lib.rs", "crates/scx-nurbs-surface/src/lib.rs")  # Files whose `pub use` the rule 56 follows.
# Functions of `different` that a Rust file does not call, though it has a call with the same name. The Rust text of these functions
# is not in this repository. A run with a checkout of SCX does not use this list: there the texts show it.
NOT_CALLED = {
    "crates/scx-algo/src/krawczyk.rs": ("<Bounded as Algebra>::scale", "Bounded::scale", "Chain::range", "Engine::sum", "Found::range", "Poly3::dot", "Poly3::scale", "Poly3::cross", "Ser::scale", "VSer::cross", "VSer::dot"),
    f"{FMATH}/accurate.rs": ("ObjsInVoxels::add",),
}
FMA_TEXT = "fn fma(a: f64, b: f64, c: f64) -> f64 { a.mul_add(b, c) }"
AT_TEXT = (
    "fn at<T: Copy + Default, const N: usize>(table: &[T; N], i: usize) -> T"
    " { table.get(i).copied().unwrap_or_default() }"
)


LOADED = {}  # The text of each Rust file that a unit has read.
TREE = {}  # `root` is the checkout with those files.
EXPANDS = {}  # `expanded` is the function of `compare.py` for the rule 116.


@functools.lru_cache
def reader(folder):
    """What gives the text of a file that `include!` names."""
    return lambda name: (folder / name).read_bytes().decode()


@dataclasses.dataclass(frozen=True)
class Unit:
    """A Rattle crate and the Rust files that it is a copy of. Each file has a short name here."""

    name: str
    rust: dict  # The path of each Rust file.
    rattle: dict  # The path of each Rattle file.
    functions: dict  # The compared functions: (Rattle file, name) and the Rust file.
    imports: dict  # Where a Rust file must take its names from: the file, then name and path.
    fixed: dict  # Helpers whose text is fixed: (file, name) and the text without contracts.
    heads: dict  # What a Rattle file has apart from functions and constants.
    not_proved: tuple = ()
    tables: tuple = ()
    table_files: tuple = ()  # The Rust file and the Rattle file of the tables.
    structs: dict = dataclasses.field(default_factory=dict)  # Like `functions`, for each `struct`.
    others: dict = dataclasses.field(default_factory=dict)  # The path of each Rattle file of another crate.
    taken: dict = dataclasses.field(default_factory=dict)  # A Rattle file and a constant: the file of `others` that has it.
    known: dict = dataclasses.field(default_factory=dict)  # More imports that a Rust file can have, like `imports`.
    without_fma: bool = False  # Whether `two_prod` and `two_prod_err` are their branches for wasm32.
    part: bool = False  # Whether the Rattle files have more than the functions here.
    # For a unit with traits and generic functions (the rules 22 to 63 of `compare.py`):
    generic: bool = False
    enums: dict = dataclasses.field(default_factory=dict)  # Like `structs`, for each `enum`.
    consts: dict = dataclasses.field(default_factory=dict)  # Like `functions`, for the constants of the rules 45 and 49.
    types: dict = dataclasses.field(default_factory=dict)  # Like `functions`, for each `type` of a file (rule 54).
    traits: dict = dataclasses.field(default_factory=dict)  # The Rust file, the functions, and what Rattle does not have.
    impls: dict = dataclasses.field(default_factory=dict)  # For `<S as T>`: the Rust file, and what Rattle does not have.
    rattle_only: dict = dataclasses.field(default_factory=dict)  # The text of each trait and `impl` that only Rattle has.
    left_out: dict = dataclasses.field(default_factory=dict)  # A Rust file and its traits and `impl`s without a copy.
    complete: tuple = ()  # The Rust files where `left_out` also names each function and type without a copy.
    closures: dict = dataclasses.field(default_factory=dict)  # Each closure whose result has a type in Rattle, for each function.
    plain: dict = dataclasses.field(default_factory=dict)  # The path of each Rust file of `defaults`.
    defaults: dict = dataclasses.field(default_factory=dict)  # Each `struct S<T = f64>`: its file and its compared functions.
    partial: tuple = ()  # The Rattle functions that are not `#[total]`: the proof does not say that they end.
    underived: dict = None  # If it is there: each type, with what Rust derives and Rattle does not (not `Debug`).
    vectors: str = ""  # The Rust file of `S::new` and `S::m`, for the function `S::new(x, y).m()` of rule 86.
    defaulted: dict = dataclasses.field(default_factory=dict)  # Like `structs`, for each `impl Default` of rule 58.
    different: dict = dataclasses.field(default_factory=dict)  # A function with another text: its Rust file, and the reason.
    trait_consts: dict = dataclasses.field(default_factory=dict)  # (Rattle file, `T::f`): the constant of the Rust trait `T` that the function `f` gives (rule 138).
    signatures: tuple = ()  # The functions of `different` whose signature, or the head of whose `impl`, is also another one.
    unlike: dict = dataclasses.field(default_factory=dict)  # Like `different`, for `struct S`, `enum E`, `trait T`, `impl for <S as T>` and `const N`.
    helpers: dict = dataclasses.field(default_factory=dict)  # `fn f` and so on that only the Rattle text of `different` uses: the reason.
    lifted: dict = dataclasses.field(default_factory=dict)  # (Rust file, function, closure): the head of the function that the closure becomes (rule 100).
    chosen: dict = dataclasses.field(default_factory=dict)  # (Rust file, function, its last parameter): the function by the size of an array that the parameter becomes (rule 185).
    twins: dict = dataclasses.field(default_factory=dict)  # (Rattle file, `S::g`): the compared function `S::f` with the same text and another contract (rule 196).
    macros: dict = dataclasses.field(default_factory=dict)  # A Rust file and the name of each `macro_rules!` that it has (rule 116).
    capacities: dict = dataclasses.field(default_factory=dict)  # (Rattle file, trait): the Rust file and the `struct` whose `const` parameter the trait limits (rule 136).
    # (Rattle file, function): a file of the crate with a law, the name of the law, the sums and differences of the Rust text, and why none of them overflows. It can have the type `i64` after that; without a type, the sums are of `i32` (rule 211).
    no_overflow: dict = dataclasses.field(default_factory=dict)
    laws: dict = dataclasses.field(default_factory=dict)  # The text of each file of `no_overflow` that is there.
    text: dict = dataclasses.field(default_factory=dict)

    def load(self, scx=ROOT):
        """With the texts of the files. The Rust files are those of the checkout `scx`."""
        paths = {k: ROOT / p for k, p in {**self.rattle, **self.others}.items()}
        paths |= {k: scx / p for k, p in {**self.rust, **self.plain}.items()}
        if self.generic:
            paths |= {f"={p}": scx / p for p in PASSES_ON if (scx / p).is_file()}
        text = {k: p.read_bytes().decode() for k, p in paths.items()}
        for k, names in self.macros.items():
            text[k] = EXPANDS["expanded"](text[k], tuple(names), reader((scx / self.rust[k]).parent))
        LOADED.update({p: text[k] for k, p in self.rust.items()})
        TREE["root"] = scx
        laws = {f"{self.crate(f)}/{x[0]}" for (f, _), x in self.no_overflow.items()}
        laws = {x: (ROOT / x).read_bytes().decode() for x in laws if (ROOT / x).is_file()}
        return dataclasses.replace(self, text=text, laws=laws)

    def crate(self, file):
        """The folder of the crate of a Rattle file."""
        return self.rattle[file].split("/src/")[0]

    def changed(self, file, text):
        return dataclasses.replace(self, text={**self.text, file: text})

    def without_lifted(self):
        return dataclasses.replace(self, lifted={}, chosen={})


EXP = Unit(
    name="exp",
    rust={
        "exp": f"{FMATH}/exp.rs",
        "hyper_fast": f"{FMATH}/hyper_fast.rs",
        "wave": f"{FMATH}/wave.rs",
        "tables": f"{FMATH}/tables.rs",
        "dd": f"{FMATH}/dd.rs",
        "mod": f"{FMATH}/mod.rs",
        "eft": EFT,
    },
    rattle={"lib": "proofs/fmath_exp/src/lib.rt", "rt_tables": "proofs/fmath_exp/src/tables.rt"},
    functions={
        ("lib", "fast_two_sum"): "eft",
        ("lib", "two_prod_err"): "eft",
        ("lib", "pow2"): "dd",
        ("lib", "fast_exp"): "exp",
        ("lib", "round_near"): "exp",
        ("lib", "exp"): "exp",
        ("lib", "exp_rare"): "exp",
        ("lib", "round_near_sub"): "exp",
        ("lib", "round_near_wide"): "exp",
        ("lib", "fast_exp_edge"): "exp",
        ("lib", "exp_edge"): "exp",
        ("lib", "by_ln2"): "exp",
        ("lib", "exp2"): "exp",
        ("lib", "exp2_rare"): "exp",
        ("lib", "exp2_edge"): "exp",
        ("lib", "halves"): "hyper_fast",
        ("lib", "joined"): "hyper_fast",
        ("lib", "quotient"): "wave",
        ("lib", "sinh"): "hyper_fast",
        ("lib", "cosh"): "hyper_fast",
        ("lib", "sinh_cosh"): "hyper_fast",
        ("lib", "tanh"): "hyper_fast",
        ("lib", "exp_m1"): "hyper_fast",
    },
    imports={
        "exp": {
            "fast_two_sum": "crate::eft",
            "two_prod_err": "crate::eft",
            "pow2": "super::dd",
            "at": "super::dd",
            "EXP2_I": "super::tables",
            "EXP2_J": "super::tables",
            "accurate": "super",
        },
        "hyper_fast": {
            "fast_two_sum": "crate::eft",
            "two_prod_err": "crate::eft",
            "pow2": "super::dd",
            "fast_exp": "super::exp",
            "quotient": "super::wave",
            "sinh_rare": "super::hyper",
            "cosh_rare": "super::hyper",
            "sinh_cosh_rare": "super::hyper",
            "tanh_rare": "super::hyper",
            "exp_m1_rare": "super::hyper",
        },
        "wave": {"fast_two_sum": "crate::eft", "two_prod_err": "crate::eft"},
    },
    fixed={
        ("dd", "at"): AT_TEXT,
        ("eft", "fma"): FMA_TEXT,
        ("mod", "exp"): "fn exp(x: f64) -> f64 { exp::exp(x) }",
        ("mod", "exp2"): "fn exp2(x: f64) -> f64 { exp::exp2(x) }",
        ("mod", "sinh"): "fn sinh(x: f64) -> f64 { hyper_fast::sinh(x) }",
        ("mod", "cosh"): "fn cosh(x: f64) -> f64 { hyper_fast::cosh(x) }",
        ("mod", "sinh_cosh"): "fn sinh_cosh(x: f64) -> (f64, f64) { hyper_fast::sinh_cosh(x) }",
        ("mod", "tanh"): "fn tanh(x: f64) -> f64 { hyper_fast::tanh(x) }",
        ("mod", "exp_m1"): "fn exp_m1(x: f64) -> f64 { hyper_fast::exp_m1(x) }",
        ("lib", "row"): "fn row(high: u64, low: u64) -> (Real, Real)"
        " { ( MaybeNan::new(f64::from_bits(high)), MaybeNan::new(f64::from_bits(low)), ) }",
    },
    heads={
        "lib": "mod tables; use core::num::MaybeNan; use fmath_exp_last as accurate;"
        " use fmath_exp_rare::{cosh_rare, exp_m1_rare, sinh_cosh_rare, sinh_rare, tanh_rare};"
        " use tables::{EXP2_I, EXP2_J}; type Real = MaybeNan<f64>;",
        "rt_tables": "",
    },
    tables=("EXP2_I", "EXP2_J"),
    table_files=("tables", "rt_tables"),
)

# `exp` alone, for the SCX change that brings only its fast path and its edges. The rest of `exp.rs` is not compared.
EXP_PART = dataclasses.replace(
    EXP,
    name="exp_part",
    rust={k: EXP.rust[k] for k in ("exp", "tables", "dd", "mod", "eft")},
    functions={
        (f, n): r
        for (f, n), r in EXP.functions.items()
        if r in ("eft", "dd") or (r == "exp" and n not in ("by_ln2", "exp2", "exp2_rare", "exp2_edge"))
    },
    imports={"exp": EXP.imports["exp"]},
    fixed={k: t for k, t in EXP.fixed.items() if k[0] != "mod" or k[1] == "exp"},
    known={
        "exp": {
            "two_prod": "crate::eft",
            "two_sum": "crate::eft",
            "round_int": "super::dd",
            "round_scaled_or": "super::dd",
            "INV_LN2_128": "super::tables",
            "LN2": "super::tables",
            "LN2_128_HI": "super::tables",
            "LN2_128_LO": "super::tables",
        }
    },
    not_proved=("`accurate::exp` of this version, the last phase: `fmath_exp_last` proves a later text of it",),
    part=True,
)

# The same with `exp2`, for the SCX change that comes after that of `exp`.
EXP2_PART = dataclasses.replace(
    EXP_PART,
    name="exp2_part",
    functions={(f, n): r for (f, n), r in EXP.functions.items() if r in ("eft", "dd", "exp")},
    fixed={k: t for k, t in EXP.fixed.items() if k[0] != "mod" or k[1] in ("exp", "exp2")},
    known={
        "exp": {
            "two_prod": "crate::eft",
            "two_sum": "crate::eft",
            "round_int": "super::dd",
            "INV_LN2_128": "super::tables",
            "LN2_128_HI": "super::tables",
            "LN2_128_LO": "super::tables",
        }
    },
    not_proved=(
        "`accurate::exp` and `accurate::exp2` of this version, the last phases: `fmath_exp_last` proves a later"
        " text of them",
    ),
)

# `sinh`, `cosh`, `sinh_cosh`, `tanh` and `exp_m1`, for the SCX change that brings only their fast paths, on top of
# those of `exp` and `tan`.
HYPER_PART = dataclasses.replace(
    EXP_PART,
    name="hyper_part",
    rust=EXP.rust,
    functions={**EXP_PART.functions, **{k: r for k, r in EXP.functions.items() if r in ("hyper_fast", "wave")}},
    imports=EXP.imports,
    fixed={k: t for k, t in EXP.fixed.items() if k != ("mod", "exp2")},
    not_proved=(
        *EXP_PART.not_proved,
        "`sinh_rare`, `cosh_rare`, `sinh_cosh_rare`, `tanh_rare` and `exp_m1_rare` of this version, which are the"
        " earlier functions: `fmath_exp_rare` proves a later text of them",
        "`accurate::sinh`, `accurate::cosh`, `accurate::tanh` and `accurate::exp_m1` of this version, the last phase:"
        " `fmath_exp_last` proves a later text of them",
    ),
)

# The second phase of the hyperbolic functions, with their rare paths, and the parts of the second phase of `powf`.
EXP_RARE = Unit(
    name="exp_rare",
    rust={
        "exp": f"{FMATH}/exp.rs",
        "hyper": f"{FMATH}/hyper.rs",
        "tables": f"{FMATH}/tables.rs",
        "dd": f"{FMATH}/dd.rs",
        "eft": EFT,
    },
    rattle={
        "lib": "proofs/fmath_exp_rare/src/lib.rt",
        "rt_tables": "proofs/fmath_exp_rare/src/tables.rt",
    },
    functions={
        ("lib", "exp_reduced"): "exp",
        ("lib", "exp_core"): "exp",
        ("lib", "exp_dd"): "hyper",
        ("lib", "half_exp"): "hyper",
        ("lib", "half_sum"): "hyper",
        ("lib", "cosh_rare"): "hyper",
        ("lib", "cosh_dd"): "hyper",
        ("lib", "sinh_series"): "hyper",
        ("lib", "half_difference"): "hyper",
        ("lib", "sinh_low"): "hyper",
        ("lib", "signed"): "hyper",
        ("lib", "sinh_rare"): "hyper",
        ("lib", "sinh_dd"): "hyper",
        ("lib", "sinh_cosh_rare"): "hyper",
        ("lib", "sinh_cosh_dd"): "hyper",
        ("lib", "cosh_tail"): "hyper",
        ("lib", "cosh_series"): "hyper",
        ("lib", "tanh_low"): "hyper",
        ("lib", "tanh_high"): "hyper",
        ("lib", "tanh_rare"): "hyper",
        ("lib", "tanh_dd"): "hyper",
        ("lib", "exp_m1_low"): "hyper",
        ("lib", "exp_m1_high"): "hyper",
        ("lib", "exp_m1_rare"): "hyper",
        ("lib", "exp_m1_dd"): "hyper",
    },
    imports={
        "exp": {
            "fast_two_sum": "crate::eft",
            "two_prod": "crate::eft",
            "two_prod_err": "crate::eft",
            "two_sum": "crate::eft",
            "pow2": "super::dd",
            "at": "super::dd",
            "EXP2_J": "super::tables",
            "INV_LN2_128": "super::tables",
            "LN2_128_HI": "super::tables",
            "LN2_128_LO": "super::tables",
        },
        "hyper": {
            "exp_core": "super::exp",
            "EXP_ERR": "super::exp",
            "self": "super::dd",
            "accurate": "super",
            "round_ball": "super::dd",
            "fast_two_sum": "crate::eft",
            "two_prod": "crate::eft",
            "round_if": "super::dd",
            "round_scaled_if": "super::dd",
        },
    },
    fixed={
        ("dd", "at"): AT_TEXT,
        ("lib", "row"): "fn row(high: u64, low: u64) -> (Real, Real)"
        " { ( MaybeNan::new(f64::from_bits(high)), MaybeNan::new(f64::from_bits(low)), ) }",
    },
    heads={
        "lib": "mod tables; use core::num::MaybeNan;"
        " use fmath_dd::{add, div, fast_two_sum, mul, pow2, recip, round_ball, round_if, round_scaled_if, two_prod,"
        " two_sum};"
        " use fmath_exp_last as accurate; use tables::EXP2_J; type Real = MaybeNan<f64>;",
        "rt_tables": "",
    },
    tables=("EXP2_J",),
    table_files=("tables", "rt_tables"),
)

ROOTS = Unit(
    name="root",
    rust={
        "root": f"{FMATH}/root.rs",
        "exact_root": f"{FMATH}/exact_root.rs",
        "mod": f"{FMATH}/mod.rs",
        "eft": EFT,
    },
    rattle={
        "lib": "proofs/fmath_root/src/lib.rt",
        "rt_exact_root": "proofs/fmath_root/src/exact_root.rt",
    },
    functions={
        ("lib", "fast_two_sum"): "eft",
        ("lib", "two_prod_err"): "eft",
        ("lib", "cube_start"): "root",
        ("lib", "cube_root"): "root",
        ("lib", "cbrt"): "root",
        ("lib", "cbrt_rare"): "root",
        ("lib", "diagonal"): "root",
        ("lib", "hypot"): "root",
        ("lib", "hypot_rare"): "root",
        ("rt_exact_root", "diagonal"): "exact_root",
        ("rt_exact_root", "cube"): "exact_root",
        ("rt_exact_root", "exceeds_cube"): "exact_root",
        ("rt_exact_root", "high_cube"): "exact_root",
        ("rt_exact_root", "rounds_above"): "exact_root",
        ("rt_exact_root", "digits_and_twos"): "exact_root",
        ("rt_exact_root", "exceeds_square"): "exact_root",
        ("rt_exact_root", "product"): "exact_root",
        ("rt_exact_root", "halved"): "exact_root",
    },
    imports={
        "root": {
            "fast_two_sum": "crate::eft",
            "two_prod_err": "crate::eft",
            "exact_root": "super",
            "accurate": "super",  # Only `unit2` uses this one and the next two. `fmath_unit` proves `unit2`.
            "dd": "super",
            "two_prod": "crate::eft",
        },
        "exact_root": {},
    },
    fixed={
        ("eft", "fma"): FMA_TEXT,
        ("mod", "cbrt"): "fn cbrt(x: f64) -> f64 { root::cbrt(x) }",
        ("mod", "hypot"): "fn hypot(x: f64, y: f64) -> f64 { root::hypot(x, y) }",
    },
    heads={
        "lib": "mod exact_root; use core::num::MaybeNan; type Real = MaybeNan<f64>;",
        "rt_exact_root": "",
    },
)

# `hypot` alone, for the SCX change that brings only its fast path. There, `cbrt` and `hypot_rare` keep their older text.
HYPOT_PART = dataclasses.replace(
    ROOTS,
    name="hypot_part",
    rust={k: ROOTS.rust[k] for k in ("root", "mod", "eft")},
    rattle={"lib": ROOTS.rattle["lib"]},
    functions={
        (f, n): r
        for (f, n), r in ROOTS.functions.items()
        if f == "lib" and n in ("fast_two_sum", "two_prod_err", "diagonal", "hypot")
    },
    imports={"root": {k: p for k, p in ROOTS.imports["root"].items() if k != "exact_root"}},
    fixed={k: t for k, t in ROOTS.fixed.items() if k != ("mod", "cbrt")},
    heads={"lib": ROOTS.heads["lib"]},
    known={"root": {"CBRT2": "super::tables", "CBRT4": "super::tables"}},
    not_proved=(
        "`hypot_rare` of this version, with `accurate::hypot_exact`: `fmath_root` proves another text of it",
        "`cbrt` of this version: `fmath_root` proves a later text of it",
    ),
    part=True,
)

# `cbrt` and `hypot`, for the SCX change that brings the fast path of `cbrt`. There, both `_rare` functions keep their
# older text.
CBRT_PART = dataclasses.replace(
    HYPOT_PART,
    name="cbrt_part",
    functions={
        (f, n): r
        for (f, n), r in ROOTS.functions.items()
        if f == "lib" and n not in ("cbrt_rare", "hypot_rare")
    },
    fixed=ROOTS.fixed,
    not_proved=(
        "`cbrt_rare` of this version, with `accurate::cbrt_exact`: `fmath_root` proves another text of it",
        "`hypot_rare` of this version, with `accurate::hypot_exact`: `fmath_root` proves another text of it",
    ),
)

LOG = Unit(
    name="log",
    rust={
        "log": f"{FMATH}/log.rs",
        "hyper_inverse": f"{FMATH}/hyper_inverse.rs",
        "wave": f"{FMATH}/wave.rs",
        "ln_table": f"{FMATH}/ln_table.rs",
        "tables": f"{FMATH}/tables.rs",
        "dd": f"{FMATH}/dd.rs",
        "mod": f"{FMATH}/mod.rs",
        "eft": EFT,
    },
    rattle={"lib": "proofs/fmath_log/src/lib.rt", "rt_tables": "proofs/fmath_log/src/tables.rt"},
    functions={
        ("lib", "fast_two_sum"): "eft",
        ("lib", "fast_ln"): "log",
        ("lib", "ln"): "log",
        ("lib", "two_prod_err"): "eft",
        ("lib", "times"): "log",
        ("lib", "log2"): "log",
        ("lib", "log10"): "log",
        ("lib", "two_sum"): "eft",
        ("lib", "two_sum_error"): "eft",
        ("lib", "ln_1p"): "log",
        ("lib", "quotient"): "wave",
        ("lib", "fast_log"): "log",
        ("lib", "log"): "log",
        ("lib", "of_root"): "hyper_inverse",
        ("lib", "asinh"): "hyper_inverse",
        ("lib", "acosh"): "hyper_inverse",
        ("lib", "atanh"): "hyper_inverse",
    },
    imports={
        "log": {
            "fast_two_sum": "crate::eft",
            "two_prod_err": "crate::eft",
            "two_sum": "crate::eft",
            "at": "super::dd",
            "quotient": "super::wave",
            "LN_PARTS": "super::ln_table",
            "LN2_HI42": "super::tables",
            "LN2_LO42": "super::tables",
        },
        "wave": {"fast_two_sum": "crate::eft", "two_prod_err": "crate::eft"},
        "hyper_inverse": {
            "fast_two_sum": "crate::eft",
            "two_prod_err": "crate::eft",
            "two_sum": "crate::eft",
            "fast_ln": "super::log",
            "asinh_rare": "super::hyper",
            "acosh_rare": "super::hyper",
            "atanh_rare": "super::hyper",
        },
    },
    fixed={
        ("dd", "at"): AT_TEXT,
        ("eft", "fma"): FMA_TEXT,
        ("mod", "asinh"): "fn asinh(x: f64) -> f64 { hyper_inverse::asinh(x) }",
        ("mod", "acosh"): "fn acosh(x: f64) -> f64 { hyper_inverse::acosh(x) }",
        ("mod", "atanh"): "fn atanh(x: f64) -> f64 { hyper_inverse::atanh(x) }",
        ("mod", "ln"): "fn ln(x: f64) -> f64 { log::ln(x) }",
        ("mod", "log2"): "fn log2(x: f64) -> f64 { log::log2(x) }",
        ("mod", "log10"): "fn log10(x: f64) -> f64 { log::log10(x) }",
        ("mod", "log"): "fn log(x: f64, base: f64) -> f64 { log::log(x, base) }",
        ("mod", "ln_1p"): "fn ln_1p(x: f64) -> f64 { log::ln_1p(x) }",
        ("lib", "row"): "fn row(number: u64, high: u64, low: u64) -> (Real, Real, Real)"
        " { ( MaybeNan::new(f64::from_bits(number)), MaybeNan::new(f64::from_bits(high)),"
        " MaybeNan::new(f64::from_bits(low)), ) }",
    },
    heads={
        "lib": "mod tables; use core::num::MaybeNan;"
        " use fmath_log_rare::{acosh_rare, asinh_rare, atanh_rare, ln_1p_rare, ln_rare, log10_rare, log2_rare, log_rare};"
        " use tables::LN_PARTS; type Real = MaybeNan<f64>;",
        "rt_tables": "",
    },
    tables=("LN_PARTS",),
    table_files=("ln_table", "rt_tables"),
)

# `ln`, `log2` and `log10`, for the SCX change that brings only their fast path. The rest of `log.rs` is not compared.
LN_PART = dataclasses.replace(
    LOG,
    name="ln_part",
    rust={k: LOG.rust[k] for k in ("log", "ln_table", "tables", "dd", "mod", "eft")},
    functions={
        (f, n): LOG.functions[f, n]
        for f, n in LOG.functions
        if n in ("fast_two_sum", "two_prod_err", "fast_ln", "times", "ln", "log2", "log10")
    },
    imports={"log": {n: p for n, p in LOG.imports["log"].items() if n != "quotient"}},
    fixed={k: t for k, t in LOG.fixed.items() if k[0] != "mod" or k[1] in ("ln", "log2", "log10")},
    not_proved=(
        "`ln_rare`, `log2_rare` and `log10_rare` of this version, which are the earlier `ln`, `log2` and `log10`:"
        " `fmath_log_rare` proves a later text of them",
        "`accurate::ln`, `accurate::log2` and `accurate::log10` of this version, the last phase: `fmath_log_last`"
        " proves a later text of them",
    ),
    part=True,
)

# `asinh`, `acosh` and `atanh`, for the SCX change that brings only their fast paths, on top of that of `ln`.
AHYPER_PART = dataclasses.replace(
    LN_PART,
    name="ahyper_part",
    rust={k: LOG.rust[k] for k in ("log", "hyper_inverse", "ln_table", "tables", "dd", "mod", "eft")},
    functions={
        **LN_PART.functions,
        **{(f, n): r for (f, n), r in LOG.functions.items() if n in ("two_sum", "two_sum_error") or r == "hyper_inverse"},
    },
    imports={**LN_PART.imports, "hyper_inverse": LOG.imports["hyper_inverse"]},
    fixed={k: t for k, t in LOG.fixed.items() if k[0] != "mod" or k[1] not in ("log", "ln_1p")},
    not_proved=(
        *LN_PART.not_proved,
        "`asinh_rare`, `acosh_rare` and `atanh_rare` of this version, which are the earlier `asinh`, `acosh` and"
        " `atanh`: `fmath_log_rare` proves a later text of them",
        "`accurate::asinh`, `accurate::acosh` and `accurate::atanh` of this version, the last phase: `fmath_log_last`"
        " proves a later text of them",
    ),
)

# The same with `ln_1p` and `log`, for the SCX change that comes after those of `ln` and of `tan`.
LOG1P_PART = dataclasses.replace(
    LN_PART,
    name="log1p_part",
    rust={k: LOG.rust[k] for k in ("log", "wave", "ln_table", "tables", "dd", "mod", "eft")},
    functions={(f, n): r for (f, n), r in LOG.functions.items() if r != "hyper_inverse"},
    imports={k: LOG.imports[k] for k in ("log", "wave")},
    fixed={k: t for k, t in LOG.fixed.items() if k[0] != "mod" or k[1] in ("ln", "log2", "log10", "log", "ln_1p")},
    not_proved=(
        "`ln_rare`, `log2_rare`, `log10_rare`, `ln_1p_rare` and `log_rare` of this version, which are the earlier"
        " functions without the fast paths: `fmath_log_rare` proves a later text of them",
        "`accurate::ln`, `accurate::log2`, `accurate::log10`, `accurate::ln_1p` and `accurate::log` of this version,"
        " the last phase: `fmath_log_last` proves a later text of them",
    ),
)

ANGLE = Unit(
    name="angle",
    rust={
        "angle": f"{FMATH}/angle.rs",
        "atan_table": f"{FMATH}/atan_table.rs",
        "dd": f"{FMATH}/dd.rs",
        "mod": f"{FMATH}/mod.rs",
        "eft": EFT,
    },
    rattle={"lib": "proofs/fmath_angle/src/lib.rt", "rt_tables": "proofs/fmath_angle/src/tables.rt"},
    functions={
        ("lib", "fast_two_sum"): "eft",
        ("lib", "two_prod_err"): "eft",
        ("lib", "turned"): "angle",
        ("lib", "ratio"): "angle",
        ("lib", "beyond"): "angle",
        ("lib", "atan"): "angle",
        ("lib", "atan2"): "angle",
        ("lib", "placed"): "angle",
        ("lib", "other_leg"): "angle",
        ("lib", "flat"): "angle",
        ("lib", "steep"): "angle",
        ("lib", "asin"): "angle",
        ("lib", "obtuse_or_acute"): "angle",
        ("lib", "before_quarter"): "angle",
        ("lib", "acos"): "angle",
    },
    imports={
        "angle": {
            "fast_two_sum": "crate::eft",
            "two_prod_err": "crate::eft",
            "at": "super::dd",
            "ATAN_PARTS": "super::atan_table",
            "atan_rare": "super::inverse",
            "atan2_rare": "super::inverse",
            "asin_rare": "super::inverse",
            "acos_rare": "super::inverse",
        }
    },
    fixed={
        ("dd", "at"): AT_TEXT,
        ("eft", "fma"): FMA_TEXT,
        ("mod", "atan"): "fn atan(x: f64) -> f64 { angle::atan(x) }",
        ("mod", "atan2"): "fn atan2(y: f64, x: f64) -> f64 { angle::atan2(y, x) }",
        ("mod", "asin"): "fn asin(x: f64) -> f64 { angle::asin(x) }",
        ("mod", "acos"): "fn acos(x: f64) -> f64 { angle::acos(x) }",
        ("lib", "row"): "fn row(ah: u64, al: u64, gh: u64, gl: u64) -> (Real, Real, Real, Real)"
        " { ( MaybeNan::new(f64::from_bits(ah)), MaybeNan::new(f64::from_bits(al)),"
        " MaybeNan::new(f64::from_bits(gh)), MaybeNan::new(f64::from_bits(gl)), ) }",
    },
    heads={
        "lib": "mod tables; use core::num::MaybeNan;"
        " use fmath_angle_rare::{acos_rare, asin_rare, atan2_rare, atan_rare};"
        " use tables::ATAN_PARTS; type Real = MaybeNan<f64>;",
        "rt_tables": "",
    },
    tables=("ATAN_PARTS",),
    table_files=("atan_table", "rt_tables"),
)

# `atan` and `atan2` alone, for the SCX change that brings only their fast paths. `asin` and `acos` have older texts there.
ATAN_PART = dataclasses.replace(
    ANGLE,
    name="atan_part",
    functions={
        (f, n): r
        for (f, n), r in ANGLE.functions.items()
        if n in ("fast_two_sum", "two_prod_err", "turned", "placed", "ratio", "beyond", "atan", "atan2")
    },
    imports={"angle": {n: p for n, p in ANGLE.imports["angle"].items() if n not in ("asin_rare", "acos_rare")}},
    fixed={
        **{k: t for k, t in ANGLE.fixed.items() if k not in (("mod", "asin"), ("mod", "acos"))},
        # `atan2` has a local name `steep`. Rattle also has a function with that name, for `asin`, which Rust does not have here.
        ("lib", "steep"): "fn steep(a: Real) -> (Real, Real)"
        " { let v = ONE - a; let (s, m) = other_leg(v + v, v); let (q, rest) = ratio(s, a); (q, rest + q * m) }",
    },
    not_proved=(
        "`atan_rare` and `atan2_rare` of this version, with the last phases `accurate::atan` and `accurate::atan2`:"
        " `fmath_angle_rare` and `fmath_angle_last` prove later texts of them",
    ),
    part=True,
)

# All of `ANGLE`, for the SCX change that brings `asin` and `acos` after `atan` and `atan2`.
ASIN_PART = dataclasses.replace(
    ANGLE,
    name="asin_part",
    not_proved=(
        "`atan_rare`, `atan2_rare`, `asin_rare` and `acos_rare` of this version, with the last phases `accurate::atan`,"
        " `accurate::atan2`, `accurate::asin` and `accurate::acos`: `fmath_angle_rare` and `fmath_angle_last` prove later"
        " texts of them",
    ),
)

TRIG = Unit(
    name="trig",
    rust={
        "wave": f"{FMATH}/wave.rs",
        "wave_table": f"{FMATH}/wave_table.rs",
        "dd": f"{FMATH}/dd.rs",
        "mod": f"{FMATH}/mod.rs",
        "eft": EFT,
    },
    rattle={"lib": "proofs/fmath_trig/src/lib.rt", "rt_tables": "proofs/fmath_trig/src/tables.rt"},
    functions={
        ("lib", "fast_two_sum"): "eft",
        ("lib", "two_prod_err"): "eft",
        ("lib", "reduced"): "wave",
        ("lib", "degrees_reduced"): "wave",
        ("lib", "radians"): "wave",
        ("lib", "wave"): "wave",
        ("lib", "crest"): "wave",
        ("lib", "sine_bend"): "wave",
        ("lib", "cosine_drop"): "wave",
        ("lib", "sin"): "wave",
        ("lib", "cos"): "wave",
        ("lib", "sin_cos"): "wave",
        ("lib", "at_quarter"): "wave",
        ("lib", "fast_sind"): "wave",
        ("lib", "fast_cosd"): "wave",
        ("lib", "sind"): "wave",
        ("lib", "cosd"): "wave",
        ("lib", "sincosd"): "wave",
        ("lib", "quotient"): "wave",
        ("lib", "tan"): "wave",
    },
    imports={
        "wave": {
            "fast_two_sum": "crate::eft",
            "two_prod_err": "crate::eft",
            "at": "super::dd",
            "QUARTERS": "super::wave_table",
            "WAVE": "super::wave_table",
            "sind_rare": "super::degrees",
            "cosd_rare": "super::degrees",
            "sincosd_rare": "super::degrees",
            "sin_rare": "super::trig",
            "cos_rare": "super::trig",
            "sin_cos_rare": "super::trig",
            "tan_rare": "super::trig",
        }
    },
    fixed={
        ("dd", "at"): AT_TEXT,
        ("eft", "fma"): FMA_TEXT,
        ("mod", "sin"): "fn sin(x: f64) -> f64 { wave::sin(x) }",
        ("mod", "cos"): "fn cos(x: f64) -> f64 { wave::cos(x) }",
        ("mod", "sin_cos"): "fn sin_cos(x: f64) -> (f64, f64) { wave::sin_cos(x) }",
        ("mod", "tan"): "fn tan(x: f64) -> f64 { wave::tan(x) }",
        ("mod", "sind"): "fn sind(x: f64) -> f64 { wave::sind(x) }",
        ("mod", "cosd"): "fn cosd(x: f64) -> f64 { wave::cosd(x) }",
        ("mod", "sincosd"): "fn sincosd(x: f64) -> (f64, f64) { wave::sincosd(x) }",
        ("lib", "row"): "fn row(high: u64, low: u64) -> (Real, Real)"
        " { ( MaybeNan::new(f64::from_bits(high)), MaybeNan::new(f64::from_bits(low)), ) }",
    },
    heads={
        "lib": "mod tables; use core::num::MaybeNan;"
        " use fmath_degrees_rare::{cosd_rare, sincosd_rare, sind_rare};"
        " use fmath_trig_rare::{cos_rare, sin_cos_rare, sin_rare, tan_rare};"
        " use tables::{QUARTERS, WAVE}; type Real = MaybeNan<f64>;",
        "rt_tables": "",
    },
    tables=("WAVE", "QUARTERS"),
    table_files=("wave_table", "rt_tables"),
)

POWER = Unit(
    name="power",
    rust={"pow": f"{FMATH}/pow.rs", "mod": f"{FMATH}/mod.rs"},
    rattle={"lib": "proofs/fmath_power/src/lib.rt"},
    functions={("lib", "fast_power"): "pow", ("lib", "powf"): "pow"},
    imports={
        "pow": {
            "two_prod_err": "crate::eft",
            "pow2": "super::dd",
            "fast_exp": "super::exp",
            "fast_ln": "super::log",
        },
    },
    fixed={
        ("mod", "powf"): "fn powf(x: f64, y: f64) -> f64 { pow::powf(x, y) }",
    },
    heads={
        "lib": "use core::num::MaybeNan; use fmath_exp::{fast_exp, pow2, two_prod_err};"
        " use fmath_log::fast_ln; use fmath_power_rare::powf_rare; type Real = MaybeNan<f64>;",
    },
)

POWI = Unit(
    name="powi",
    rust={"whole_power": f"{FMATH}/whole_power.rs", "mod": f"{FMATH}/mod.rs", "eft": EFT},
    rattle={"lib": "proofs/fmath_powi/src/lib.rt"},
    functions={
        ("lib", "fast_two_sum"): "eft",
        ("lib", "two_prod_err"): "eft",
        ("lib", "power"): "whole_power",
        ("lib", "inverse"): "whole_power",
        ("lib", "powi"): "whole_power",
    },
    imports={
        "whole_power": {
            "fast_two_sum": "crate::eft",
            "two_prod_err": "crate::eft",
            "powi_rare": "super::pow",
        }
    },
    fixed={
        ("eft", "fma"): FMA_TEXT,
        ("mod", "powi"): "fn powi(x: f64, n: i32) -> f64 { whole_power::powi(x, n) }",
    },
    heads={"lib": "use core::num::MaybeNan; use fmath_power_rare::powi_rare; type Real = MaybeNan<f64>;"},
)

BIG = Unit(
    name="big",
    rust={"big": f"{FMATH}/big.rs"},
    rattle={"lib": "proofs/fmath_big/src/lib.rt"},
    functions={
        ("lib", "low_word"): "big",
        ("lib", "mul_add"): "big",
        ("lib", "add_row"): "big",
        ("lib", "quotient_and_rest"): "big",
        ("lib", "divide"): "big",
        ("lib", "shifted"): "big",
        ("lib", "add_to"): "big",
        ("lib", "take_from"): "big",
        ("lib", "is_less"): "big",
        ("lib", "ends"): "big",
        ("lib", "Big::zero"): "big",
        ("lib", "Big::from_parts"): "big",
        ("lib", "Big::from_f64"): "big",
        ("lib", "Big::from_u64"): "big",
        ("lib", "Big::from_i64"): "big",
        ("lib", "Big::constant"): "big",
        ("lib", "Big::is_zero"): "big",
        ("lib", "Big::is_neg"): "big",
        ("lib", "Big::exponent"): "big",
        ("lib", "Big::neg"): "big",
        ("lib", "Big::with_sign"): "big",
        ("lib", "Big::mul_pow2"): "big",
        ("lib", "Big::is_smaller"): "big",
        ("lib", "Big::cmp_mag"): "big",
        ("lib", "Big::add"): "big",
        ("lib", "Big::sub"): "big",
        ("lib", "Big::mul"): "big",
        ("lib", "Big::mul_small"): "big",
        ("lib", "Big::div_small"): "big",
        ("lib", "Big::lead"): "big",
        ("lib", "Big::recip"): "big",
        ("lib", "Big::div"): "big",
        ("lib", "Big::sqrt"): "big",
        ("lib", "Big::to_f64"): "big",
        ("lib", "Big::size_bits"): "big",
        ("lib", "round_ball"): "big",
        ("lib", "round_ball_abs"): "big",
    },
    structs={("lib", "Big"): "big"},
    imports={"big": {"Ordering": "core::cmp"}},
    fixed={
        ("big", "limb"): "fn limb(s: &[u64], i: usize) -> u64 { s.get(i).copied().unwrap_or(0) }",
        ("lib", "limb"): "fn limb(s: &[u64], i: usize) -> u64 { if i < s.len() { s[i] } else { 0 } }",
        ("big", "put"): "fn put(s: &mut [u64], i: usize, w: u64) { if let Some(x) = s.get_mut(i) { *x = w; } }",
        ("lib", "put"): "fn put(s: &mut [u64], i: usize, w: u64) { if i < s.len() { s[i] = w; } }",
    },
    heads={"lib": "use core::cmp::Ordering; impl Big { }"},
)

DD = Unit(
    name="dd",
    rust={"dd": f"{FMATH}/dd.rs", "eft": EFT},
    rattle={"lib": "proofs/fmath_dd/src/lib.rt"},
    functions={
        ("lib", "two_sum"): "eft",
        ("lib", "two_sum_error"): "eft",
        ("lib", "fast_two_sum"): "eft",
        ("lib", "two_prod"): "eft",
        ("lib", "round_int"): "dd",
        ("lib", "pow2"): "dd",
        ("lib", "field"): "dd",
        ("lib", "scale_normal"): "dd",
        ("lib", "exponent"): "dd",
        ("lib", "exponent_low"): "dd",
        ("lib", "mantissa"): "dd",
        ("lib", "scale"): "dd",
        ("lib", "scale_far"): "dd",
        ("lib", "scale_parts"): "dd",
        ("lib", "round_scaled"): "dd",
        ("lib", "add"): "dd",
        ("lib", "mul"): "dd",
        ("lib", "div"): "dd",
        ("lib", "recip"): "dd",
        ("lib", "sqrt"): "dd",
        ("lib", "rounds_to_hi"): "dd",
        ("lib", "round_ball"): "dd",
        ("lib", "round_ball_far"): "dd",
        ("lib", "round_if"): "dd",
        ("lib", "round_ball_scaled"): "dd",
        ("lib", "round_scaled_if"): "dd",
    },
    imports={"dd": {"fast_two_sum": "crate::eft", "two_prod": "crate::eft", "two_sum": "crate::eft"}},
    # `fmath_unit` proves `round_or` with the call of the closure.
    fixed={
        ("dd", "round_or"): "fn round_or(hi: f64, lo: f64, r: f64, accurate: impl FnOnce() -> f64) -> f64"
        " { match round_if(hi, lo, r) { Some(v) => v, None => accurate(), } }",
    },
    heads={"lib": "use core::num::MaybeNan; type Real = MaybeNan<f64>;"},
)

# The two products without an FMA, which wasm32 uses.
SPLIT = Unit(
    name="split",
    rust={"eft": EFT},
    rattle={"lib": "proofs/fmath_split/src/lib.rt"},
    functions={
        ("lib", "split_is_exact"): "eft",
        ("lib", "split"): "eft",
        ("lib", "two_prod_split"): "eft",
        ("lib", "two_prod_fma"): "eft",
        ("lib", "two_prod"): "eft",
        ("lib", "two_prod_err"): "eft",
    },
    imports={"eft": {}},
    fixed={("eft", "fma"): FMA_TEXT},
    heads={"lib": "use core::num::MaybeNan; type Real = MaybeNan<f64>;"},
    without_fma=True,
)

BASE = Unit(
    name="base",
    rust={
        "big": f"{FMATH}/big.rs",
        "accurate": f"{FMATH}/accurate.rs",
        "dd": f"{FMATH}/dd.rs",
        "tables": f"{FMATH}/tables.rs",
    },
    rattle={"lib": "proofs/fmath_base/src/lib.rt", "rt_dd": "proofs/fmath_base/src/dd.rt"},
    functions={
        ("lib", "ziv"): "big",
        ("lib", "ziv_on"): "big",
        ("lib", "ziv_abs"): "big",
        ("lib", "climb"): "big",
        ("lib", "undecided"): "big",
        ("lib", "one"): "accurate",
        ("lib", "negligible"): "accurate",
        ("lib", "ln2_times"): "accurate",
        ("lib", "exp_parts"): "accurate",
        ("rt_dd", "round_int"): "dd",
    },
    imports={
        "accurate": {
            "Big": "super::big",
            "dd": "super",
            "INV_LN2": "super::tables",
            "LN2_BIG": "super::tables",
            "ziv_abs": "super::big",
        },
    },
    fixed={},
    heads={"lib": "mod dd; use fmath_big::{round_ball, round_ball_abs, Big};", "rt_dd": ""},
)

EXP_LAST = Unit(
    name="exp_last",
    rust={"accurate": f"{FMATH}/accurate.rs", "tables": f"{FMATH}/tables.rs"},
    rattle={"lib": "proofs/fmath_exp_last/src/lib.rt"},
    functions={
        ("lib", "expm1"): "accurate",
        ("lib", "exp_big"): "accurate",
        ("lib", "exp"): "accurate",
        ("lib", "exp_at"): "accurate",
        ("lib", "exp2"): "accurate",
        ("lib", "exp2_at"): "accurate",
        ("lib", "sinh"): "accurate",
        ("lib", "sinh_at"): "accurate",
        ("lib", "cosh"): "accurate",
        ("lib", "cosh_at"): "accurate",
        ("lib", "tanh"): "accurate",
        ("lib", "tanh_at"): "accurate",
        ("lib", "exp_m1"): "accurate",
        ("lib", "exp_m1_at"): "accurate",
    },
    imports={"accurate": {"Big": "super::big", "ziv": "super::big", "dd": "super", "LN2_BIG": "super::tables"}},
    fixed={},
    heads={"lib": "use fmath_base::{dd, exp_parts, one, ziv}; use fmath_big::Big;"},
)

# `sin`, `cos` and `sin_cos` alone, for the SCX change that brings only their fast paths.
TRIG_PART = dataclasses.replace(
    TRIG,
    name="trig_part",
    functions={
        ("lib", n): r
        for (_, n), r in TRIG.functions.items()
        if r == "eft" or n in ("reduced", "wave", "crest", "sine_bend", "cosine_drop", "sin", "cos", "sin_cos")
    },
    imports={
        "wave": {
            n: p
            for n, p in TRIG.imports["wave"].items()
            if n in ("fast_two_sum", "two_prod_err", "at", "WAVE", "sin_rare", "cos_rare", "sin_cos_rare")
        }
    },
    fixed={k: t for k, t in TRIG.fixed.items() if k[0] != "mod" or k[1] in ("sin", "cos", "sin_cos")},
    tables=("WAVE",),
    not_proved=(
        "`sin_rare`, `cos_rare` and `sin_cos_rare` of this version, with both double-double phases:"
        " `fmath_trig_rare` proves a later text of them",
        "`accurate::sin_quadrant` of this version, the last phase: `fmath_trig_last` proves a later text of it",
    ),
    part=True,
)

# `sin`, `cos`, `sin_cos` and `tan`, for the SCX change that brings the fast path of `tan` after those of `TRIG_PART`.
TAN_PART = dataclasses.replace(
    TRIG_PART,
    name="tan_part",
    functions={
        (f, n): r for (f, n), r in TRIG.functions.items() if ("lib", n) in TRIG_PART.functions or n in ("quotient", "tan")
    },
    imports={
        "wave": {
            n: p for n, p in TRIG.imports["wave"].items() if n in TRIG_PART.imports["wave"] or n == "tan_rare"
        }
    },
    fixed={k: t for k, t in TRIG.fixed.items() if k in TRIG_PART.fixed or k == ("mod", "tan")},
    not_proved=(
        "`sin_rare`, `cos_rare`, `sin_cos_rare` and `tan_rare` of this version, with both double-double phases:"
        " `fmath_trig_rare` proves a later text of them",
        "`accurate::sin_quadrant` and `accurate::tan` of this version, the last phases: `fmath_trig_last` proves a"
        " later text of them",
    ),
)

# `sind`, `cosd` and `sincosd`, for the SCX change that brings their fast paths after those of `sin`, `cos` and
# `sin_cos`. It covers these three too: they use the same functions.
DEGREES_PART = dataclasses.replace(
    TRIG,
    name="degrees_part",
    functions={(f, n): r for (f, n), r in TRIG.functions.items() if n not in ("quotient", "tan")},
    imports={"wave": {n: p for n, p in TRIG.imports["wave"].items() if n != "tan_rare"}},
    fixed={k: t for k, t in TRIG.fixed.items() if k != ("mod", "tan")},
    not_proved=(
        *TRIG_PART.not_proved,
        "`sind_rare`, `cosd_rare` and `sincosd_rare` of this version, with both double-double phases:"
        " `fmath_degrees_rare` proves a later text of them",
        "`accurate::sin_quadrant_deg` of this version, the last phase: `fmath_trig_last` proves a later text of it",
    ),
    part=True,
)

TRIG_RARE = Unit(
    name="trig_rare",
    rust={"trig": f"{FMATH}/trig.rs", "tables": f"{FMATH}/tables.rs", "dd": f"{FMATH}/dd.rs", "eft": EFT},
    rattle={"lib": "proofs/fmath_trig_rare/src/lib.rt", "rt_tables": "proofs/fmath_trig_rare/src/tables.rt"},
    functions={
        ("lib", "reduce"): "trig",
        ("lib", "cody_waite"): "trig",
        ("lib", "payne_hanek"): "trig",
        ("lib", "turns"): "trig",
        ("lib", "window"): "trig",
        ("lib", "low_word"): "trig",
        ("lib", "fraction"): "trig",
        ("lib", "placed"): "trig",
        ("lib", "small_sine"): "trig",
        ("lib", "small_cosine"): "trig",
        ("lib", "precise"): "trig",
        ("lib", "Precise::new"): "trig",
        ("lib", "Precise::sin"): "trig",
        ("lib", "Precise::cos"): "trig",
        ("lib", "neg"): "trig",
        ("lib", "turned"): "trig",
        ("lib", "quadrant"): "trig",
        ("lib", "round_quadrant"): "trig",
        ("lib", "slow"): "trig",
        ("lib", "sin_rare"): "trig",
        ("lib", "sin_if"): "trig",
        ("lib", "cos_rare"): "trig",
        ("lib", "cos_if"): "trig",
        ("lib", "fast_parts"): "trig",
        ("lib", "fast_sin"): "trig",
        ("lib", "fast_cos"): "trig",
        ("lib", "sin_cos_rare"): "trig",
        ("lib", "sin_cos_if"): "trig",
        ("lib", "ratio"): "trig",
        ("lib", "tan_rare"): "trig",
        ("lib", "tan_if"): "trig",
        ("lib", "tan_slow"): "trig",
    },
    structs={("lib", "Precise"): "trig"},
    imports={
        "trig": {
            "accurate": "super",
            "self": "super::dd",
            "ROUND_SHIFT": "super::dd",
            "at": "super::dd",
            "INV_PIO2": "super::tables",
            "PIO2": "super::tables",
            "PIO2_1": "super::tables",
            "PIO2_2": "super::tables",
            "PIO2_3": "super::tables",
            "PIO2_4": "super::tables",
            "SINCOS_TAB": "super::tables",
            "TWO_OVER_PI": "super::tables",
            "fast_two_sum": "crate::eft",
            "two_prod": "crate::eft",
            "two_sum": "crate::eft",
        }
    },
    fixed={
        ("dd", "at"): AT_TEXT,
        ("lib", "row"): "fn row(sh: u64, sl: u64, ch: u64, cl: u64) -> (Real, Real, Real, Real)"
        " { ( MaybeNan::new(f64::from_bits(sh)), MaybeNan::new(f64::from_bits(sl)),"
        " MaybeNan::new(f64::from_bits(ch)), MaybeNan::new(f64::from_bits(cl)), ) }",
    },
    heads={
        "lib": "mod tables; use core::num::MaybeNan;"
        " use fmath_dd::{add, div, fast_two_sum, mul, round_ball, rounds_to_hi, two_prod, two_sum};"
        " use fmath_trig_last as accurate; use tables::{SINCOS_TAB, TWO_OVER_PI};"
        " type Real = MaybeNan<f64>; impl Precise { }",
        "rt_tables": "",
    },
    tables=("SINCOS_TAB", "TWO_OVER_PI"),
    table_files=("tables", "rt_tables"),
)

TRIG_LAST = Unit(
    name="trig_last",
    rust={"accurate": f"{FMATH}/accurate.rs", "big": f"{FMATH}/big.rs", "tables": f"{FMATH}/tables.rs"},
    rattle={"lib": "proofs/fmath_trig_last/src/lib.rt"},
    functions={
        ("lib", "two_over_pi_word"): "accurate",
        ("lib", "two_over_pi_chunk"): "accurate",
        ("lib", "times_two_over_pi"): "accurate",
        ("lib", "complement"): "accurate",
        ("lib", "reduce"): "accurate",
        ("lib", "sin_series"): "accurate",
        ("lib", "cos_series"): "accurate",
        ("lib", "sin_from"): "accurate",
        ("lib", "sin_big"): "accurate",
        ("lib", "sin_quadrant"): "accurate",
        ("lib", "sin_quadrant_terms"): "accurate",
        ("lib", "sin_deg_big"): "accurate",
        ("lib", "sin_quadrant_deg"): "accurate",
        ("lib", "tan_big"): "accurate",
        ("lib", "tan"): "accurate",
    },
    imports={
        "accurate": {
            "Big": "super::big",
            "ziv": "super::big",
            "PIO2_BIG": "super::tables",
            "TWO_OVER_PI_BITS": "super::tables",
        },
    },
    fixed={
        ("accurate", "limb"): "fn limb(s: &[u64], i: usize) -> u64 { s.get(i).copied().unwrap_or(0) }",
        ("lib", "limb"): "fn limb(s: &[u64], i: usize) -> u64 { if i < s.len() { s[i] } else { 0 } }",
        ("accurate", "put"): "fn put(s: &mut [u64], i: usize, w: u64) { if let Some(x) = s.get_mut(i) { *x = w; } }",
        ("lib", "put"): "fn put(s: &mut [u64], i: usize, w: u64) { if i < s.len() { s[i] = w; } }",
    },
    heads={"lib": "use fmath_base::{negligible, one, ziv}; use fmath_big::Big;"},
)

LOG_RARE = Unit(
    name="log_rare",
    rust={
        "log": f"{FMATH}/log.rs",
        "hyper": f"{FMATH}/hyper.rs",
        "tables": f"{FMATH}/tables.rs",
        "dd": f"{FMATH}/dd.rs",
    },
    rattle={"lib": "proofs/fmath_log_rare/src/lib.rt", "rt_tables": "proofs/fmath_log_rare/src/tables.rt"},
    functions={
        ("lib", "near_one"): "log",
        ("lib", "split"): "log",
        ("lib", "special"): "log",
        ("lib", "ln_dd"): "log",
        ("lib", "ln_join"): "log",
        ("lib", "round_log"): "log",
        ("lib", "is_clear"): "log",
        ("lib", "radius"): "log",
        ("lib", "ln_radius"): "log",
        ("lib", "ln_rare"): "log",
        ("lib", "log2_rare"): "log",
        ("lib", "log10_rare"): "log",
        ("lib", "ln_1p_dd"): "log",
        ("lib", "ln_twice_dd"): "log",
        ("lib", "ln_1p_rare"): "log",
        ("lib", "ln_1p_phase"): "log",
        ("lib", "log_rare"): "log",
        ("lib", "log_phase"): "log",
        ("lib", "ordinary"): "log",
        ("lib", "like_ln"): "log",
        ("lib", "far"): "hyper",
        ("lib", "asinh_rare"): "hyper",
        ("lib", "asinh_phase"): "hyper",
        ("lib", "acosh_rare"): "hyper",
        ("lib", "acosh_phase"): "hyper",
        ("lib", "atanh_rare"): "hyper",
        ("lib", "atanh_phase"): "hyper",
    },
    imports={
        "log": {
            "accurate": "super",
            "self": "super::dd",
            "at": "super::dd",
            "fast_two_sum": "crate::eft",
            "two_prod": "crate::eft",
            "two_sum": "crate::eft",
            "INV_LN2": "super::tables",
            "INV_LN10": "super::tables",
            "LN_FOLD": "super::tables",
            "LN_TAB": "super::tables",
            "LN2_HI42": "super::tables",
            "LN2_LO42": "super::tables",
            "LOG10_2_HI42": "super::tables",
            "LOG10_2_LO42": "super::tables",
        },
        "hyper": {
            "accurate": "super",
            "self": "super::dd",
            "round_if": "super::dd",
            "LN_1P_ERR": "super::log",
            "ln_1p_dd": "super::log",
            "ln_twice_dd": "super::log",
            "fast_two_sum": "crate::eft",
            "two_prod": "crate::eft",
            "two_sum": "crate::eft",
        },
    },
    fixed={
        ("dd", "at"): AT_TEXT,
        ("lib", "row"): "fn row(number: u64, high: u64, low: u64) -> (Real, Real, Real)"
        " { ( MaybeNan::new(f64::from_bits(number)), MaybeNan::new(f64::from_bits(high)),"
        " MaybeNan::new(f64::from_bits(low)), ) }",
    },
    heads={
        "lib": "mod tables; use core::num::MaybeNan;"
        " use fmath_dd::{add, div, fast_two_sum, mul, round_ball, round_if, rounds_to_hi,"
        " sqrt, two_prod, two_sum};"
        " use fmath_log_last as accurate; use tables::LN_TAB; type Real = MaybeNan<f64>;",
        "rt_tables": "",
    },
    tables=("LN_TAB",),
    table_files=("tables", "rt_tables"),
)

LOG_LAST = Unit(
    name="log_last",
    rust={"accurate": f"{FMATH}/accurate.rs", "tables": f"{FMATH}/tables.rs"},
    rattle={"lib": "proofs/fmath_log_last/src/lib.rt"},
    functions={
        ("lib", "ln_parts"): "accurate",
        ("lib", "twice_atanh"): "accurate",
        ("lib", "ln_big"): "accurate",
        ("lib", "ln"): "accurate",
        ("lib", "ln1p_big"): "accurate",
        ("lib", "ln_of"): "accurate",
        ("lib", "ln_1p"): "accurate",
        ("lib", "ln_1p_big"): "accurate",
        ("lib", "log"): "accurate",
        ("lib", "log_big"): "accurate",
        ("lib", "asinh"): "accurate",
        ("lib", "asinh_big"): "accurate",
        ("lib", "acosh"): "accurate",
        ("lib", "acosh_big"): "accurate",
        ("lib", "atanh"): "accurate",
        ("lib", "atanh_big"): "accurate",
        ("lib", "log2"): "accurate",
        ("lib", "log2_big"): "accurate",
        ("lib", "log10"): "accurate",
        ("lib", "log10_big"): "accurate",
    },
    imports={
        "accurate": {
            "Big": "super::big",
            "ziv": "super::big",
            "dd": "super",
            "LN2_BIG": "super::tables",
            "LN10_BIG": "super::tables",
        },
    },
    fixed={},
    heads={
        "lib": "use core::num::MaybeNan; use fmath_base::{ln2_times, negligible, one, ziv, LN2_BIG};"
        " use fmath_big::Big; use fmath_dd as dd; type Real = MaybeNan<f64>;",
    },
    others={"rt_base": "proofs/fmath_base/src/lib.rt"},
    taken={("lib", "LN2_BIG"): "rt_base"},
)

ANGLE_LAST = Unit(
    name="angle_last",
    rust={
        "accurate": f"{FMATH}/accurate.rs",
        "tables": f"{FMATH}/tables.rs",
    },
    rattle={"lib": "proofs/fmath_angle_last/src/lib.rt"},
    functions={
        ("lib", "atan_big"): "accurate",
        ("lib", "atan_flat"): "accurate",
        ("lib", "halved_slope"): "accurate",
        ("lib", "atan_series"): "accurate",
        ("lib", "atan"): "accurate",
        ("lib", "atan_at"): "accurate",
        ("lib", "asin"): "accurate",
        ("lib", "asin_at"): "accurate",
        ("lib", "acos"): "accurate",
        ("lib", "acos_at"): "accurate",
        ("lib", "atan2"): "accurate",
        ("lib", "atan2_at"): "accurate",
    },
    imports={
        "accurate": {
            "Big": "super::big",
            "ziv": "super::big",
            "PIO2_BIG": "super::tables",
        },
    },
    fixed={},
    heads={"lib": "use fmath_base::{negligible, one, ziv}; use fmath_big::Big;"},
)

# The Stirling part of the double-double phase of `ln_gamma`.
GAMMA = Unit(
    name="gamma",
    rust={"gamma": f"{FMATH}/gamma.rs", "tables": f"{FMATH}/tables.rs"},
    rattle={"lib": "proofs/fmath_gamma/src/lib.rt"},
    functions={
        ("lib", "stirling_large"): "gamma",
        ("lib", "stirling_phase"): "gamma",
        ("lib", "stirling_sum"): "gamma",
    },
    imports={
        "gamma": {
            "accurate": "super",
            "self": "super::dd",
            "round_if": "super::dd",
            "round_scaled_if": "super::dd",
            "LN_1P_ERR": "super::log",
            "ln_1p_dd": "super::log",
            "ln_dd": "super::log",
            "ln_radius": "super::log",
            "HALF_LN_2PI_LESS_HALF": "super::tables",
            "LN_GAMMA_2": "super::tables",
            "LN_GAMMA_2_TAIL": "super::tables",
            "two_sum": "crate::eft",
        },
    },
    fixed={},
    heads={"lib": "use core::num::MaybeNan; use fmath_dd::{add, mul, pow2, recip, round_if, round_scaled_if, two_sum}; use fmath_log_rare::ln_dd; type Real = MaybeNan<f64>;"},
)

GAMMA_LAST = Unit(
    name="gamma_last",
    rust={"accurate": f"{FMATH}/accurate.rs", "tables": f"{FMATH}/tables.rs", "big": f"{FMATH}/big.rs"},
    rattle={"lib": "proofs/fmath_gamma_last/src/lib.rt"},
    functions={
        ("lib", "ln_gamma"): "accurate",
        ("lib", "ln_gamma_big"): "accurate",
        ("lib", "ln_gamma_positive"): "accurate",
        ("lib", "raised"): "accurate",
        ("lib", "stirling_series"): "accurate",
        ("lib", "stirling_term"): "accurate",
        ("lib", "tangent_numbers"): "accurate",
        ("lib", "tangent_pass"): "accurate",
    },
    imports={
        "accurate": {
            "Big": "super::big",
            "LADDER": "super::big",
            "ziv_abs": "super::big",
            "PIO2_BIG": "super::tables",
        },
    },
    fixed={},
    heads={
        "lib": "use fmath_base::{negligible, one, ziv_abs, LADDER}; use fmath_big::Big; use fmath_log_last::ln_of;"
        " use fmath_trig_last::{cos_series, sin_series};",
    },
    others={"rt_base": "proofs/fmath_base/src/lib.rt"},
    taken={("lib", "LADDER"): "rt_base"},
)

POWER_LAST = Unit(
    name="power_last",
    rust={"accurate": f"{FMATH}/accurate.rs", "big": f"{FMATH}/big.rs"},
    rattle={"lib": "proofs/fmath_power_last/src/lib.rt"},
    functions={
        ("lib", "pow_big"): "accurate",
        ("lib", "odd_split"): "accurate",
        ("lib", "exact_sqrt"): "accurate",
        ("lib", "exact_root"): "accurate",
        ("lib", "small_power"): "accurate",
        ("lib", "exact_parts"): "accurate",
        ("lib", "exact_pow"): "accurate",
        ("lib", "pow"): "accurate",
        ("lib", "powi"): "accurate",
        ("lib", "powi_big"): "accurate",
    },
    imports={
        "accurate": {
            "Big": "super::big",
            "LADDER": "super::big",
            "ziv": "super::big",
            "ziv_on": "super::big",
            "dd": "super",
        },
    },
    fixed={},
    heads={
        "lib": "use fmath_base::{dd, one, ziv, ziv_on, LADDER}; use fmath_big::Big;"
        " use fmath_exp_last::exp_big; use fmath_log_last::ln_big;",
    },
    others={"rt_base": "proofs/fmath_base/src/lib.rt"},
    taken={("lib", "LADDER"): "rt_base"},
)

ERF_LAST = Unit(
    name="erf_last",
    rust={"accurate": f"{FMATH}/accurate.rs", "big": f"{FMATH}/big.rs", "tables": f"{FMATH}/tables.rs"},
    rattle={"lib": "proofs/fmath_erf_last/src/lib.rt"},
    functions={
        ("lib", "gauss"): "accurate",
        ("lib", "erf_series"): "accurate",
        ("lib", "erfc_tail"): "accurate",
        ("lib", "erfc_big"): "accurate",
        ("lib", "erfc"): "accurate",
    },
    imports={
        "accurate": {
            "Big": "super::big",
            "LADDER": "super::big",
            "ziv_on": "super::big",
            "PIO2_BIG": "super::tables",
        },
    },
    fixed={},
    heads={
        "lib": "use fmath_base::{exp_parts, negligible, one, ziv_on, LADDER}; use fmath_big::Big;",
    },
    others={"rt_base": "proofs/fmath_base/src/lib.rt"},
    taken={("lib", "LADDER"): "rt_base"},
)

ERF = Unit(
    name="erf",
    rust={
        "erf": f"{FMATH}/erf.rs",
        "tables": f"{FMATH}/tables.rs",
        "dd": f"{FMATH}/dd.rs",
    },
    rattle={
        "lib": "proofs/fmath_erf/src/lib.rt",
        "rt_tables": "proofs/fmath_erf/src/tables.rt",
    },
    functions={
        ("lib", "erfc"): "erf",
        ("lib", "erfc_phases"): "erf",
        ("lib", "erf_ratio"): "erf",
        ("lib", "scaled"): "erf",
    },
    imports={
        "erf": {
            "accurate": "super",
            "self": "super::dd",
            "round_if": "super::dd",
            "round_scaled_if": "super::dd",
            "exp_core": "super::exp",
            "ERF": "super::tables",
            "ERF_TAIL": "super::tables",
            "ERFCX": "super::tables",
            "two_prod": "crate::eft",
        },
    },
    fixed={},
    heads={
        "lib": "mod tables; use core::num::MaybeNan;"
        " use fmath_dd::{add, mul, pow2, round_if, round_scaled_if, two_prod}; use fmath_erf_last as accurate;"
        " use fmath_exp_rare::exp_core; use tables::{ERF, ERF_TAIL, ERFCX}; type Real = MaybeNan<f64>;",
        "rt_tables": "type ErfcxRow = ([(f64, f64); 6], [f64; 17]);",
    },
    taken={("lib", "ERF"): "rt_tables", ("lib", "ERF_TAIL"): "rt_tables", ("lib", "ERFCX"): "rt_tables"},
)

DEGREES_RARE = Unit(
    name="degrees_rare",
    rust={"degrees": f"{FMATH}/degrees.rs", "trig": f"{FMATH}/trig.rs", "dd": f"{FMATH}/dd.rs", "eft": EFT},
    rattle={"lib": "proofs/fmath_degrees_rare/src/lib.rt"},
    functions={
        ("lib", "reduce"): "degrees",
        ("lib", "reduce_near"): "degrees",
        ("lib", "reduce_far"): "degrees",
        ("lib", "radians"): "degrees",
        ("lib", "quadrant"): "degrees",
        ("lib", "at_quarter"): "degrees",
        ("lib", "turned"): "degrees",
        ("lib", "kernels"): "degrees",
        ("lib", "slow"): "degrees",
        ("lib", "tiny_sin"): "degrees",
        ("lib", "sind_rare"): "degrees",
        ("lib", "cosd_rare"): "degrees",
        ("lib", "sincosd_rare"): "degrees",
    },
    imports={
        "degrees": {
            "sin_quadrant_deg": "super::accurate",
            "self": "super::dd",
            "ROUND_SHIFT": "super::dd",
            "FAST_TEST": "super::trig",
            "PRECISE_ERR": "super::trig",
            "Precise": "super::trig",
            "fast_cos": "super::trig",
            "fast_sin": "super::trig",
            "neg": "super::trig",
            "fast_two_sum": "crate::eft",
            "two_prod": "crate::eft",
        },
    },
    fixed={},
    heads={
        "lib": "use core::num::MaybeNan;"
        " use fmath_dd::{fast_two_sum, round_ball, round_scaled_if, rounds_to_hi, two_prod};"
        " use fmath_trig_last::sin_quadrant_deg; use fmath_trig_rare::{fast_cos, fast_sin, neg, Precise};"
        " type Real = MaybeNan<f64>;",
    },
)

ANGLE_RARE = Unit(
    name="angle_rare",
    rust={
        "inverse": f"{FMATH}/inverse.rs",
        "tables": f"{FMATH}/tables.rs",
        "dd": f"{FMATH}/dd.rs",
    },
    rattle={
        "lib": "proofs/fmath_angle_rare/src/lib.rt",
        "rt_tables": "proofs/fmath_angle_rare/src/tables.rt",
    },
    functions={
        ("lib", "atan_dd"): "inverse",
        ("lib", "atan_ratio"): "inverse",
        ("lib", "finish_any"): "inverse",
        ("lib", "finish_precise"): "inverse",
        ("lib", "finish"): "inverse",
        ("lib", "sub"): "inverse",
        ("lib", "atan_pos"): "inverse",
        ("lib", "atan_fast"): "inverse",
        ("lib", "atan_slow"): "inverse",
        ("lib", "atan_rare"): "inverse",
        ("lib", "atan_phases"): "inverse",
        ("lib", "atan2_rare"): "inverse",
        ("lib", "atan2_phases"): "inverse",
        ("lib", "small_ratio"): "inverse",
        ("lib", "atan2_fast"): "inverse",
        ("lib", "atan2_slow"): "inverse",
        ("lib", "atan2_finite"): "inverse",
        ("lib", "cos_of_sin"): "inverse",
        ("lib", "asin_pos"): "inverse",
        ("lib", "asin_fast"): "inverse",
        ("lib", "asin_slow"): "inverse",
        ("lib", "asin_rare"): "inverse",
        ("lib", "asin_phases"): "inverse",
        ("lib", "acos_rare"): "inverse",
        ("lib", "acos_phases"): "inverse",
        ("lib", "acos_dd"): "inverse",
    },
    imports={
        "inverse": {
            "accurate": "super",
            "self": "super::dd",
            "at": "super::dd",
            "round_int": "super::dd",
            "fast_two_sum": "crate::eft",
            "two_prod": "crate::eft",
            "two_sum": "crate::eft",
            "ATAN_TAB": "super::tables",
            "PI": "super::tables",
            "PI3O4": "super::tables",
            "PIO2": "super::tables",
            "PIO4": "super::tables",
        }
    },
    fixed={
        ("dd", "at"): AT_TEXT,
        ("lib", "row"): "fn row(high: u64, low: u64) -> (Real, Real)"
        " { (MaybeNan::new(f64::from_bits(high)), MaybeNan::new(f64::from_bits(low))) }",
        ("lib", "at"): "fn at(table: &[[u64; 2]; 65], i: usize) -> (Real, Real)"
        " { if i < 65 { let [high, low] = table[i]; row(high, low) } else { (ZERO, ZERO) } }",
    },
    heads={
        "lib": "mod tables; use core::num::MaybeNan; use core::num::casts::FloatCast; use fmath_angle_last as accurate;"
        " use fmath_dd::{add, div, exponent, fast_two_sum, mul, round_if, round_int, scale, sqrt, two_prod, two_sum};"
        " use tables::ATAN_TAB;"
        " type Real = MaybeNan<f64>;",
        "rt_tables": "",
    },
    tables=("ATAN_TAB",),
    table_files=("tables", "rt_tables"),
)

POWER_RARE = Unit(
    name="power_rare",
    rust={"pow": f"{FMATH}/pow.rs", "dd": f"{FMATH}/dd.rs"},
    rattle={"lib": "proofs/fmath_power_rare/src/lib.rt"},
    functions={
        ("lib", "round_ball_scaled"): "dd",
        ("lib", "round_scaled_if"): "dd",
        ("lib", "powi_rare"): "pow",
        ("lib", "signed"): "pow",
        ("lib", "powi_phase"): "pow",
        ("lib", "raised"): "pow",
        ("lib", "in_band"): "pow",
        ("lib", "powi_err"): "pow",
        ("lib", "is_whole"): "pow",
        ("lib", "is_odd"): "pow",
        ("lib", "powf_rare"): "pow",
        ("lib", "special_power"): "pow",
        ("lib", "powf_phase"): "pow",
        ("lib", "pow_wide"): "pow",
    },
    imports={
        "pow": {
            "accurate": "super",
            "self": "super::dd",
            "pow2": "super::dd",
            "round_scaled_if": "super::dd",
            "exp_core": "super::exp",
            "ln_dd": "super::log",
            "fast_two_sum": "crate::eft",
            "two_prod": "crate::eft",
        },
        "dd": {
            "fast_two_sum": "crate::eft",
        },
    },
    fixed={},
    heads={
        "lib": "use core::num::MaybeNan; use fmath_dd::{exponent, fast_two_sum, mantissa, mul, pow2, recip,"
        " round_scaled, rounds_to_hi, scale_normal, two_prod}; use fmath_exp_rare::exp_core;"
        " use fmath_log_rare::ln_dd; use fmath_power_last as accurate; type Real = MaybeNan<f64>;",
    },
)

INTERVAL = Unit(
    name="interval",
    generic=True,
    rust={"interval": "crates/scx-num/src/interval.rs", "ring": "crates/scx-num/src/ring.rs",
          "trig": "crates/scx-num/src/trig.rs", "vector3d": "crates/scx-num/src/vector3d.rs"},
    rattle={"lib": "proofs/interval/src/lib.rt"},
    functions={
        ("lib", "sqrt"): "vector3d",
        ("lib", "cmin"): "interval",
        ("lib", "cmax"): "interval",
        ("lib", "round_down"): "interval",
        ("lib", "round_up"): "interval",
        ("lib", "widening"): "interval",
        ("lib", "direct_widening"): "interval",
        ("lib", "integer_of"): "interval",
        ("lib", "tie_of"): "interval",
        ("lib", "widening_scaled"): "interval",
        ("lib", "product"): "interval",
        ("lib", "product_subnormal"): "interval",
        ("lib", "<Ivl as From<f64>>::from"): "interval",
        ("lib", "Ivl::new"): "interval",
        ("lib", "Ivl::whole"): "interval",
        ("lib", "Ivl::checked"): "interval",
        ("lib", "Ivl::checked_slow"): "interval",
        ("lib", "Ivl::mag"): "interval",
        ("lib", "Ivl::is_positive"): "interval",
        ("lib", "Ivl::sqrt"): "interval",
        ("lib", "Ivl::square"): "interval",
        ("lib", "Ivl::mig"): "interval",
        ("lib", "Ivl::mid"): "interval",
        ("lib", "Ivl::hull"): "interval",
        ("lib", "Ivl::meet"): "interval",
        ("lib", "Ivl::narrowed"): "interval",
        ("lib", "Ivl::difference"): "interval",
        ("lib", "Ivl::pointwise_min"): "interval",
        ("lib", "Ivl::is_finite"): "interval",
        ("lib", "Ivl::outward_ulp"): "interval",
        ("lib", "Ivl::add_ulp"): "interval",
        ("lib", "Ivl::sub_ulp"): "interval",
        ("lib", "Ivl::mul_ulp"): "interval",
        ("lib", "Ivl::div_ulp"): "interval",
        ("lib", "Ivl::sqrt_ulp"): "interval",
        ("lib", "Ivl::times_point"): "interval",
        ("lib", "norm3_upper"): "interval",
        ("lib", "wide"): "ring",
        ("lib", "<Ivl as Div>::div"): "interval",
        ("lib", "<Ivl as Neg>::neg"): "trig",
        ("lib", "<Ivl as Add>::add"): "interval",
        ("lib", "<Ivl as Sub>::sub"): "interval",
        ("lib", "<Ivl as Mul>::mul"): "interval",
        ("lib", "Ivl::general_product"): "interval",
        ("lib", "Ivl::four_products"): "interval",
        ("lib", "Ivl::signed_product"): "interval",
        ("lib", "point_times"): "interval",
        ("lib", "<Ivl as Ring>::lift"): "ring",
        ("lib", "<Ivl as Ring>::range_ends"): "ring",
        ("lib", "<Ivl as Ring>::join_padded"): "ring",
        ("lib", "<Ivl as Ring>::div_pair"): "ring",
    },
    imports={
        "interval": {"Add": "core::ops", "Mul": "core::ops", "Sub": "core::ops", "two_prod": "crate::eft"},
        "ring": {"Add": "core::ops", "Mul": "core::ops", "Sub": "core::ops", "Ivl": "crate::interval"},
    },
    known={"interval": {"Div": "core::ops"}, "ring": {"Div": "core::ops"}},
    fixed={
        ("interval", "pow2"): "const fn pow2(n: i64) -> f64"
        " { #[allow(clippy::cast_sign_loss)] f64::from_bits(((1023 + n) as u64) << 52) }",
        ("lib", "pow2"): "const fn pow2(n: i64) -> Real { MaybeNan::new(f64::from_bits(((1023 + n) as u64) << 52)) }",
    },
    heads={
        "lib": '#![targets("x86_64-linux")] use core::num::MaybeNan; use core::num::casts::FloatCast;'
        " use core::ops::{Add, Div, Mul, Neg, Sub}; use fmath_dd::{two_prod, two_sum}; ghost { from RattleIeee.Float use Float };"
        " ghost { from reals.Dedekind use ℝ }; type Real = MaybeNan<f64>; impl Ivl {} impl Ivl {}",
    },
    structs={("lib", "Ivl"): "interval"},
    traits={
        ("lib", "Ring"): (
            "ring",
            ("lift", "range_ends", "join_padded", "div_pair"),
            ("the body of range_ends", "the body of join_padded"),
        ),
    },
    impls={
        ("lib", "<Ivl as From<f64>>"): ("interval", ()),
        ("lib", "<Ivl as Add>"): ("interval", ()),
        ("lib", "<Ivl as Sub>"): ("interval", ()),
        ("lib", "<Ivl as Mul>"): ("interval", ()),
        ("lib", "<Ivl as Div>"): ("interval", ()),
        ("lib", "<Ivl as Neg>"): ("trig", ()),
        ("lib", "<Ivl as Ring>"): ("ring", ()),
    },
    # `next_up` gives the result of Rust for each input that is not a NaN. Only `outward_ulp` calls it, with two finite ends.
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; fn next_up(self) -> Self;"
        " fn next_down(self) -> Self; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
        " fn next_up(self) -> f64 { MaybeNan::new(f64::from_bits(self.to_bits()).next_up()) }"
        " fn next_down(self) -> f64 { -(-self).next_up() } }",
    },
    not_proved=(
        "`interval` and `krawczyk` for a target that is not `x86_64-linux`",
    ),
)

KRAWCZYK = Unit(
    name="krawczyk",
    generic=True,
    rust={
        "krawczyk": "crates/scx-algo/src/krawczyk.rs",
        "interval": "crates/scx-num/src/interval.rs",
        "ring": "crates/scx-num/src/ring.rs",
    },
    rattle={"lib": "proofs/krawczyk/src/lib.rt", "elimination": "proofs/krawczyk/src/elimination.rt"},
    functions={
        ("lib", "<Ivl as KNumber>::scaled"): "krawczyk",
        ("lib", "<Ivl as KNumber>::hull"): "krawczyk",
        ("lib", "<TmN<M> as KNumber>::scaled"): "krawczyk",
        ("lib", "<TmN<M> as KNumber>::hull"): "krawczyk",
        ("lib", "contraction"): "krawczyk",
        ("lib", "mag_or_nan"): "krawczyk",
        ("lib", "worst"): "krawczyk",
        ("lib", "start_minus_y"): "krawczyk",
        ("lib", "plus_c_times"): "krawczyk",
        ("lib", "k_operator"): "krawczyk",
        ("lib", "krawczyk"): "krawczyk",
        ("lib", "krawczyk_region"): "krawczyk",
        ("lib", "krawczyk_region_refined"): "krawczyk",
        ("lib", "first_radius"): "krawczyk",
        ("lib", "krawczyk_by_component"): "krawczyk",
        ("lib", "attempt"): "krawczyk",
        ("lib", "grown"): "krawczyk",
        ("lib", "inflate"): "krawczyk",
        ("lib", "column_scales"): "krawczyk",
        ("lib", "scaled_contraction"): "krawczyk",
        ("lib", "contraction_in"): "krawczyk",
        ("lib", "radii_in"): "krawczyk",
        ("lib", "inverse3"): "krawczyk",
        ("lib", "gauss_jordan"): "krawczyk",
        ("lib", "newton"): "krawczyk",
        ("lib", "newton_until"): "krawczyk",
        ("lib", "newton_in_systems"): "krawczyk",
        ("lib", "newton_back"): "krawczyk",
        ("lib", "smax"): "krawczyk",
        ("elimination", "eliminate4"): "krawczyk",
        ("lib", "back4"): "krawczyk",
        ("lib", "solve4"): "krawczyk",
        ("elimination", "inverse4"): "krawczyk",
        ("lib", "<[[f64; 0]; 0] as Invert>::inverse_of_columns"): "krawczyk",
        ("lib", "<[[f64; 1]; 1] as Invert>::inverse_of_columns"): "krawczyk",
        ("lib", "<[[f64; 2]; 2] as Invert>::inverse_of_columns"): "krawczyk",
        ("lib", "<[[f64; 3]; 3] as Invert>::inverse_of_columns"): "krawczyk",
        ("lib", "<[[f64; 4]; 4] as Invert>::inverse_of_columns"): "krawczyk",
        ("lib", "<[[f64; 6]; 6] as Invert>::inverse_of_columns"): "krawczyk",
    },
    imports={
        "krawczyk": {
            "Ivl": "scx_num::interval",
            "cmax": "scx_num::interval",
            "round_up": "scx_num::interval",
            "Ring": "scx_num::ring",
            "Vec3": "scx_num::vector3d",
            "NumError": "scx_num",
            "NumFailure": "scx_num",
        },
    },
    known={
        "krawczyk": {
            "TmN": "scx_num::taylor_model",
        }
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::marker::Unconditional;'
        " use core::num::MaybeNan; use errors::{NumError, NumFailure}; use interval::{Ivl, Ring, cmax, round_up};"
        " use taylor::TmN; use vectors::Vec3; ghost { from Rattle.krawczyk.types use Residual };"
        " ghost { from RattleFloats.Ieee use Float }; ghost { from reals.Dedekind use ℝ }; mod elimination; "
        " use elimination::{eliminate4, inverse4};"
        " type Real = MaybeNan<f64>;",
        "elimination": "use core::iter::{Enumerate, Zip}; use core::num::MaybeNan; use core::slice::{Iter, IterMut}; use errors::{NumError, NumFailure};"
        " use crate::{OP, back4, smax}; type Real = MaybeNan<f64>;",
    },
    structs={("lib", "ProvedRoot"): "krawczyk", ("lib", "Enclosure"): "krawczyk"},
    enums={("lib", "Attempt"): "krawczyk", ("lib", "Growth"): "krawczyk", ("lib", "Settle"): "krawczyk"},
    types={("lib", "Linearised"): "krawczyk"},
    consts={("lib", "OP"): "krawczyk"},
    traits={
        ("lib", "KNumber"): ("krawczyk", ("scaled", "hull"), ()),
        ("lib", "Invert"): ("krawczyk", ("inverse_of_columns",), ("Sized",)),
    },
    impls={
        ("lib", "<Ivl as KNumber>"): ("krawczyk", ()),
        ("lib", "<TmN<M> as KNumber>"): ("krawczyk", ()),
        ("lib", "<[[f64; 0]; 0] as Invert>"): ("krawczyk", ()),
        ("lib", "<[[f64; 1]; 1] as Invert>"): ("krawczyk", ()),
        ("lib", "<[[f64; 2]; 2] as Invert>"): ("krawczyk", ()),
        ("lib", "<[[f64; 3]; 3] as Invert>"): ("krawczyk", ()),
        ("lib", "<[[f64; 4]; 4] as Invert>"): ("krawczyk", ()),
        ("lib", "<[[f64; 6]; 6] as Invert>"): ("krawczyk", ()),
    },
    # `f64` has `is_finite` in Rust: the magnitude of a finite number is below infinity, and a NaN is not.
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; fn is_normal(self) -> bool;"
        " fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
        " fn is_normal(self) -> bool { self.abs() < f64::INFINITY && self.abs() >= 2.2250738585072014e-308 }"
        " fn total_cmp(&self, other: &f64) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
        # `eliminate4` and `inverse4` take the `iter_mut`, `skip`, `zip` and `enumerate` of these traits, and not those of
        # `core`: the contracts of `core::iter::Skip` and `core::iter::Zip` do not say that the items that they drop keep
        # their values. The effect is the same.
        ("elimination", "All"): "struct All<'a, T> { rest: &'a mut [T] }",
        ("elimination", "AllPairs"): "struct AllPairs<'a, 'b, T, U> { rest: &'a mut [T], others: &'b [U] }",
        ("elimination", "IterMutOf"): "trait IterMutOf<T> { fn iter_mut(&mut self) -> All<'_, T>; }",
        ("elimination", "<[T; N] as IterMutOf<T>>"): "impl<T, const N: usize> IterMutOf<T> for [T; N]"
        " { fn iter_mut(&mut self) -> All<'_, T> { All { rest: self } } }",
        ("elimination", "SkipOf"): "trait SkipOf<'a, T> { fn skip(self, n: usize) -> IterMut<'a, T>; }",
        ("elimination", "<All<'a, T> as SkipOf<'a, T>>"): "impl<'a, T> SkipOf<'a, T> for All<'a, T>"
        " { fn skip(self, n: usize) -> IterMut<'a, T> { let All { rest } = self;"
        " let n = if n < rest.len() { n } else { rest.len() }; let (_, rest) = rest.split_at_mut(n); rest.iter_mut() } }",
        ("elimination", "ZipOf"): "trait ZipOf<'a, T>"
        " { fn zip<'b, U>(self, others: &'b [U]) -> AllPairs<'a, 'b, T, U>; }",
        ("elimination", "<All<'a, T> as ZipOf<'a, T>>"): "impl<'a, T> ZipOf<'a, T> for All<'a, T>"
        " { fn zip<'b, U>(self, others: &'b [U]) -> AllPairs<'a, 'b, T, U>"
        " { let All { rest } = self; AllPairs { rest, others } } }",
        ("elimination", "SkipPairs"): "trait SkipPairs<'a, 'b, T, U>"
        " { fn skip(self, n: usize) -> Zip<IterMut<'a, T>, Iter<'b, U>>; }",
        ("elimination", "<AllPairs<'a, 'b, T, U> as SkipPairs<'a, 'b, T, U>>"): "impl<'a, 'b, T, U> SkipPairs<'a, 'b, T, U>"
        " for AllPairs<'a, 'b, T, U> { fn skip(self, n: usize) -> Zip<IterMut<'a, T>, Iter<'b, U>>"
        " { let AllPairs { rest, others } = self; let rest = All { rest };"
        " rest.skip(n).zip(others.get(n..).unwrap_or_default()) } }",
        ("elimination", "<AllPairs<'a, 'b, T, U> as IntoIterator>"): "impl<'a, 'b, T, U> IntoIterator for AllPairs<'a, 'b, T, U>"
        " { type Item = (&'a mut T, &'b U); type IntoIter = Zip<IterMut<'a, T>, Iter<'b, U>>;"
        " fn into_iter(self) -> Zip<IterMut<'a, T>, Iter<'b, U>> { let AllPairs { rest, others } = self;"
        " let n = if others.len() < rest.len() { others.len() } else { rest.len() };"
        " let (rest, _) = rest.split_at_mut(n); rest.iter_mut().zip(others) } }",
        ("elimination", "EnumerateOf"): "trait EnumerateOf<'a, 'b, T, U>"
        " { fn enumerate(self) -> Enumerate<Zip<IterMut<'a, T>, Iter<'b, U>>>; }",
        ("elimination", "<AllPairs<'a, 'b, T, U> as EnumerateOf<'a, 'b, T, U>>"): "impl<'a, 'b, T, U> EnumerateOf<'a, 'b, T, U>"
        " for AllPairs<'a, 'b, T, U> { fn enumerate(self) -> Enumerate<Zip<IterMut<'a, T>, Iter<'b, U>>>"
        " { self.into_iter().enumerate() } }",
    },
    not_proved=(
        "`radii_in` gives no limit for an entry of b where `b_mag` has a NaN: the NaN counts as an entry 0 of b (proved: the first"
        " promise, `nan_lost`), and no radius is a NaN (clause `numbers`), so the result does not show it. The documentation of Rust"
        " gives no promise for this case. The caller `feet_series` of `scx-surface` refuses such a case itself: this is read and tested,"
        " not proved",
        "`eliminate4` and `inverse4` with the `skip`, `zip` and `enumerate` of `core`: the proof has its own ones. The library does not"
        " say that an item that `Iterator::nth` (thus `Skip`) or the last `next` of `Zip` drops keeps its value, and `dropped` of `Skip`,"
        " `Zip` and `Enumerate` is `Unit`. The own functions have the same effect, and the comparison does not see that they are not those"
        " of `core`",
    ),
    complete=("krawczyk",),
)

PREDICATES = Unit(
    name="predicates",
    generic=True,
    rust={"predicates": "crates/scx-num/src/predicates.rs"},
    rattle={"lib": "proofs/predicates/src/lib.rt"},
    functions={
        ("lib", "product_floor"): "predicates",
        ("lib", "orient2d_whole"): "predicates",
        ("lib", "incircle_whole"): "predicates",
        ("lib", "orient3d_whole"): "predicates",
        ("lib", "scale_of"): "predicates",
        ("lib", "whole"): "predicates",
        ("lib", "split"): "predicates",
        ("lib", "mul"): "predicates",
    },
    imports={
        "predicates": {"Ordering": "core::cmp", "Point2": "crate::vector2d", "Point3": "crate::vector3d"},
    },
    known={"predicates": {"two_sum": "crate::eft", "X": "crate::expansion::Expansion", "Vec3": "crate::vector3d"}},
    fixed={},
    heads={
        "lib": "use core::cmp::Ordering; use core::num::MaybeNan; use core::num::casts::FloatCast;"
        " use vectors::{Point2, Point3}; type Real = MaybeNan<f64>;",
    },
    complete=("predicates",),
    closures={
        ("lib", "orient2d_whole"): ("at = |p: Point2| -> Option<(i64, i64)>",),
        ("lib", "incircle_whole"): (
            "at = |p: Point2| -> Option<(i64, i64)>",
            "row = |x: i64, y: i64, p: i64, q: i64, r: i64, s: i64| -> (i128, i128, i128)",
        ),
        ("lib", "orient3d_whole"): (
            "at = |p: Point3| -> Option<(i64, i64, i64)>",
            "row = |z: i64, p: i64, q: i64, r: i64, s: i64| -> (i128, i128)",
        ),
    },
)

EXPANSION = Unit(
    name="expansion",
    generic=True,
    rust={"expansion": "crates/scx-num/src/expansion.rs"},
    rattle={"lib": "proofs/expansion/src/lib.rt"},
    functions={
        ("lib", "term"): "expansion",
        ("lib", "Term::below"): "expansion",
        ("lib", "two_sum"): "expansion",
        ("lib", "two_prod"): "expansion",
        ("lib", "Expansion::of"): "expansion",
        ("lib", "Expansion::difference"): "expansion",
        ("lib", "Expansion::add"): "expansion",
        ("lib", "Expansion::combine"): "expansion",
        ("lib", "Expansion::neg"): "expansion",
        ("lib", "Expansion::sub"): "expansion",
        ("lib", "Expansion::pow2"): "expansion",
        ("lib", "Expansion::abs"): "expansion",
        ("lib", "Expansion::scale"): "expansion",
        ("lib", "Expansion::mul"): "expansion",
        ("lib", "Expansion::height"): "expansion",
        ("lib", "Expansion::sign"): "expansion",
        ("lib", "Expansion::quotient"): "expansion",
        ("lib", "Expansion::enclosure"): "expansion",
        ("lib", "Expansion::exact_double"): "expansion",
        ("lib", "Expansion::approx"): "expansion",
        ("lib", "vec3"): "expansion",
        ("lib", "point3"): "expansion",
        ("lib", "difference3"): "expansion",
        ("lib", "add3"): "expansion",
        ("lib", "sub3"): "expansion",
        ("lib", "scale3"): "expansion",
        ("lib", "dot3"): "expansion",
        ("lib", "cross3"): "expansion",
        ("lib", "Approx::new"): "expansion",
        ("lib", "Approx::mul"): "expansion",
        ("lib", "Approx::div"): "expansion",
        ("lib", "Approx::sqrt"): "expansion",
        ("lib", "Approx::round"): "expansion",
        ("lib", "Approx::together"): "expansion",
    },
    imports={
        "expansion": {
            "eft": "crate",
            "dd": "crate::fmath",
            "Ivl": "crate::interval",
            "Point3": "crate::vector3d",
            "Vec3": "crate::vector3d",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::iter; use core::num::MaybeNan; use fmath_dd as dd;'
        " use fmath_dd as eft; use interval::Ivl; use vectors::{Point3, Vec3}; type Real = MaybeNan<f64>; impl Term {} impl Expansion {} impl Approx {}",
    },
    structs={("lib", "Term"): "expansion", ("lib", "Expansion"): "expansion", ("lib", "Approx"): "expansion"},
    types={("lib", "ExactVec3"): "expansion"},
    consts={("lib", "Approx::ZERO"): "expansion"},
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy { fn is_finite(self) -> bool; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY } }",
    },
    # Their contracts permit a NaN in the terms.
    twins={
        ("lib", "Expansion::approx_any"): "Expansion::approx",
    },
    complete=("expansion",),
    not_proved=(
        "`expansion` and `exact_signs` for a target that is not `x86_64-linux`",
        "`height` for a point or a normal with a NaN or an infinity: it gives an interval, but there is no promise about that interval",
        "how wide the interval of `height` is where the normal is shorter than 2 ^ -50 or longer than 2 ^ 400,"
        " or where `(q - o) · n` is larger than 2 ^ 900",
    ),
)

EXACT_SIGNS = Unit(
    name="exact_signs",
    generic=True,
    rust={"predicates": "crates/scx-num/src/predicates.rs", "expansion": "crates/scx-num/src/expansion.rs"},
    rattle={"lib": "proofs/exact_signs/src/lib.rt"},
    functions={
        ("lib", "orient2d"): "predicates",
        ("lib", "orient2d_perturbed"): "predicates",
        ("lib", "orient2d_exact"): "predicates",
        ("lib", "incircle"): "predicates",
        ("lib", "incircle_exact"): "predicates",
        ("lib", "orient3d"): "predicates",
        ("lib", "orient3d_exact"): "predicates",
        ("lib", "dot_sign"): "predicates",
        ("lib", "angle_dot_sign"): "predicates",
        ("lib", "homogeneous_angle_dot_sign"): "predicates",
        ("lib", "cross_is_zero"): "predicates",
        ("lib", "sign"): "predicates",
    },
    imports={
        "predicates": {
            "Ordering": "core::cmp",
            "two_sum": "crate::eft",
            "X": "crate::expansion::Expansion",
            "Point2": "crate::vector2d",
            "Point3": "crate::vector3d",
            "Vec3": "crate::vector3d",
        },
    },
    fixed={},
    heads={
        "lib": '#![targets("x86_64-linux")] use core::cmp::Ordering; use core::num::MaybeNan;'
        " use expansion::Expansion as X; use fmath_dd::two_sum;"
        " use predicates::{incircle_whole, orient2d_whole, orient3d_whole, product_floor};"
        " use vectors::{Point2, Point3, Vec3}; type Real = MaybeNan<f64>;",
    },
    # `is_finite` is that of `KRAWCZYK`. `total_cmp` gives the result of Rust for each input that is not a NaN: the bits are
    # the same, and -0.0 is below 0.0. The bits of a NaN are not known in Rattle. Only `orient2d_perturbed` calls `total_cmp`,
    # after `a.y != b.y` or `a.x != b.x`, and its contract takes only finite inputs.
    rattle_only={
        ("lib", "FloatTests"): "trait FloatTests: Copy"
        " { fn is_finite(self) -> bool; fn total_cmp(&self, other: &Self) -> Ordering; }",
        ("lib", "<f64 as FloatTests>"): "impl FloatTests for f64"
        " { fn is_finite(self) -> bool { self.abs() < f64::INFINITY }"
        " fn total_cmp(&self, other: &f64) -> Ordering"
        " { f64::from_bits(self.to_bits()).total_cmp(&f64::from_bits(other.to_bits())) } }",
    },
    not_proved=("`orient2d_perturbed` when an input is a NaN: its contract does not permit one, and `total_cmp` can differ",),
    closures={
        ("lib", "orient2d_perturbed"): ("then_with(|| -> Ordering",),
        ("lib", "incircle"): ("paired = |w: Real, x: Real, y: Real, z: Real| -> bool",),
        ("lib", "incircle_exact"): (
            "diff = |p: Point2| -> (X, X)",
            "lift = |x: &X, y: &X| -> X",
            "cross = |px: &X, py: &X, qx: &X, qy: &X| -> X",
        ),
        ("lib", "orient3d_exact"): (
            "diff = |p: Point3| -> (X, X, X)",
            "cross = |px: &X, py: &X, qx: &X, qy: &X| -> X",
        ),
        ("lib", "dot_sign"): ("term = |q: Real, p: Real, w: Real| -> X",),
        ("lib", "angle_dot_sign"): ("term = |o: Real, p: Real, q: Real| -> X",),
        ("lib", "homogeneous_angle_dot_sign"): ("term = |o: Real, h: Real, q: Real| -> X",),
        ("lib", "cross_is_zero"): ("at = |s: &[Real; 3], k: usize| -> Real",),
    },
)

# The functions of `eft.rs` and `fmath/dd.rs` that `expansion.rs` calls and whose text is the one that `fmath_dd` proves, with
# those that they call. `fmath/dd.rs` of that version is older: `not_proved` has the functions with another text.
EXACT_DD = dataclasses.replace(
    DD,
    name="exact_dd",
    functions={
        (file, n): f
        for (file, n), f in DD.functions.items()
        if n in ("two_sum", "two_sum_error", "fast_two_sum", "two_prod", "pow2", "add", "mul", "div", "sqrt")
    },
    fixed={},
    not_proved=(
        "`exponent`, `scale` (with `scale_normal` and `mantissa`) and `round_scaled` of `fmath/dd.rs` of this version:"
        " `fmath_dd` proves a later text of them. In `expansion.rs`, `term`, `two_sum`, `Expansion::approx`, `Approx::new`,"
        " `Approx::sqrt`, `Approx::round` and `Approx::together` call them",
        "that the two texts of these functions give the same results. Tests found no difference: 150 million inputs of `scale`,"
        " and 7.7 billion of `round_scaled` with a `hi` that `Approx::new` can give. `exponent` is different only for a zero,"
        " which no caller in `expansion.rs` gives",
        *DD.not_proved[:1],
    ),
    part=True,
)

# The exact signs. They are not in `UNITS`, because this repository has no copy of their Rust files.
EXACT = (PREDICATES, EXPANSION, EXACT_SIGNS)

# The part of `ln_gamma` below 16: the series at 2, and the logarithms of the factors.
GAMMA_NEAR = Unit(
    name="gamma_near",
    rust={
        "gamma": f"{FMATH}/gamma.rs",
        "log": f"{FMATH}/log.rs",
        "tables": f"{FMATH}/tables.rs",
        "dd": f"{FMATH}/dd.rs",
    },
    rattle={
        "lib": "proofs/fmath_gamma_near/src/lib.rt",
        "rt_tables": "proofs/fmath_gamma_near/src/tables.rt",
    },
    functions={
        ("lib", "ln_gamma"): "gamma",
        ("lib", "stirling"): "gamma",
        ("lib", "series"): "gamma",
        ("lib", "with_term"): "gamma",
        ("lib", "near_2"): "gamma",
        ("lib", "below_16"): "gamma",
        ("lib", "lowered"): "gamma",
        ("lib", "joined"): "gamma",
        ("lib", "neg"): "gamma",
    },
    imports={
        "gamma": {
            "self": "super::dd",
            "at": "super::dd",
            "LN_1P_ERR": "super::log",
            "ln_1p_dd": "super::log",
            "ln_dd": "super::log",
            "ln_radius": "super::log",
            "LN_GAMMA_2": "super::tables",
            "LN_GAMMA_2_TAIL": "super::tables",
        },
    },
    known={
        "gamma": {
            "accurate": "super",
            "round_if": "super::dd",
            "round_scaled_if": "super::dd",
            "HALF_LN_2PI_LESS_HALF": "super::tables",
            "two_sum": "crate::eft",
        },
    },
    fixed={
        ("dd", "at"): AT_TEXT,
        ("lib", "row"): "fn row(high: u64, low: u64) -> (Real, Real)"
        " { (MaybeNan::new(f64::from_bits(high)), MaybeNan::new(f64::from_bits(low))) }",
    },
    heads={
        "lib": "mod tables; use core::num::MaybeNan; use fmath_dd::{add, mul, round_ball}; use fmath_gamma::stirling_phase; use fmath_gamma_last as accurate;"
        " use fmath_log_rare::{ln_1p_dd, ln_dd, ln_radius}; use tables::{LN_GAMMA_2, LN_GAMMA_2_TAIL};"
        " type Real = MaybeNan<f64>;",
        "rt_tables": "",
    },
    tables=("LN_GAMMA_2", "LN_GAMMA_2_TAIL"),
    table_files=("tables", "rt_tables"),
)

# The three doubles for each of the sine and the cosine.
TERMS = Unit(
    name="terms",
    rust={"mod": f"{FMATH}/mod.rs"},
    rattle={"lib": "proofs/fmath_terms/src/lib.rt"},
    functions={("lib", "sin_cos_terms"): "mod"},
    imports={"mod": {}},
    fixed={},
    heads={"lib": "use fmath_trig_last as accurate;"},
)

UNITS = (
    EXP,
    ROOTS,
    LOG,
    ANGLE,
    ANGLE_RARE,
    TRIG,
    POWER,
    POWI,
    BIG,
    DD,
    SPLIT,
    BASE,
    EXP_RARE,
    EXP_LAST,
    TRIG_RARE,
    TRIG_LAST,
    LOG_RARE,
    LOG_LAST,
    ANGLE_LAST,
    GAMMA,
    GAMMA_LAST,
    POWER_LAST,
    ERF_LAST,
    ERF,
    DEGREES_RARE,
    POWER_RARE,
    INTERVAL,
    KRAWCZYK,
    GAMMA_NEAR,
    TERMS,
)

# `powi`, for the SCX change that brings only its fast path. That change has all functions of `POWI`, but its slow path is older.
POWI_PART = dataclasses.replace(
    POWI,
    name="powi_part",
    not_proved=(
        "`powi_rare` of this version, the slow path of `powi`: `fmath_power_rare` proves a later text of it",
        "`accurate::powi` of this version, its last phase: `fmath_power_last` proves a later text of it",
    ),
)

# `powf`, for the SCX change that brings only its fast path. The units of `exp` and `ln` are with it in `PARTS`, because
# `fast_power` calls `fast_exp` and `fast_ln`.
POWF_PART = dataclasses.replace(
    POWER,
    name="powf_part",
    known={
        "pow": {
            "accurate": "super",
            "self": "super::dd",
            "round_scaled_or": "super::dd",
            "exp_core": "super::exp",
            "ln_dd": "super::log",
            "fast_two_sum": "crate::eft",
            "two_prod": "crate::eft",
        }
    },
    not_proved=(
        "`powf_rare` of this version, which is the earlier `powf`: `fmath_power_rare` proves a later text of it",
        "`accurate::pow` of this version, its last phase: `fmath_power_last` proves a later text of it",
    ),
)

# For SCX changes that bring only a part: `compare.py --part NAME` compares these units in place of `UNITS`.
# The rare paths of the logarithms alone, for the SCX change that does not bring `hyper.rs`.
LOG_RARE_PART = dataclasses.replace(
    LOG_RARE,
    name="log_rare_part",
    rust={k: f for k, f in LOG_RARE.rust.items() if k != "hyper"},
    functions={k: f for k, f in LOG_RARE.functions.items() if f != "hyper"},
    imports={"log": LOG_RARE.imports["log"]},
    part=True,
)

# The double-double exponential alone, which `erfc` calls.
EXP_CORE_PART = dataclasses.replace(
    EXP_RARE,
    name="exp_core_part",
    rust={k: f for k, f in EXP_RARE.rust.items() if k != "hyper"},
    functions={("lib", "exp_reduced"): "exp", ("lib", "exp_core"): "exp"},
    imports={"exp": EXP_RARE.imports["exp"]},
    part=True,
)

PARTS = {
    "exp": (EXP_PART,),
    "trig": (TRIG_PART,),
    "atan": (ATAN_PART,),
    "ln": (LN_PART,),
    "exp2": (EXP2_PART,),
    "hypot": (HYPOT_PART,),
    "powi": (POWI_PART,),
    "tan": (TAN_PART,),
    "degrees": (DEGREES_PART,),
    "asin": (ASIN_PART,),
    "cbrt": (CBRT_PART,),
    "ahyper": (AHYPER_PART,),
    "powf": (POWF_PART, EXP_PART, LN_PART),
    "hyper": (HYPER_PART,),
    "log1p": (LOG1P_PART,),
    "exact": (*EXACT, EXACT_DD, INTERVAL),
    # The SCX changes that bring the slow paths. These compare all of the functions, not only the fast paths.
    "slow-roots": (ROOTS,),
    "slow-last": (ROOTS, BIG, DD, BASE, EXP_LAST, TRIG_LAST, LOG_LAST, ANGLE_LAST, POWER_LAST),
    "slow-log": (LOG, LOG_RARE_PART, POWER, POWER_RARE, POWI),
    "slow-exp": (EXP, EXP_RARE, LOG_RARE),
    "slow-trig": (TRIG, TRIG_RARE, DEGREES_RARE),
    "slow-inverse": (ANGLE, ANGLE_RARE),
    # `ln_gamma` with all of its phases, and the double-double logarithms that it calls.
    "gamma": (GAMMA, GAMMA_LAST, GAMMA_NEAR, DD, LOG_RARE_PART),
    "erfc": (ERF, ERF_LAST, EXP_CORE_PART),
}


def crate_unit(path):
    """The `UNIT` of the file `unit.py` of a crate."""
    spec = importlib.util.spec_from_file_location(f"unit_{path.parent.name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.UNIT


# The files import this module, so this must be after all that they import.
PARTS["algo"] = (
    *EXACT,
    EXACT_DD,
    INTERVAL,
    KRAWCZYK,
    *(crate_unit(p) for p in sorted((ROOT / "proofs").glob("*/unit.py"))),
)

# This repository also has the Rust text of `round_or` and `unit2`.
UNITS = (*UNITS, *(u for u in PARTS["algo"] if u.name == "fmath_unit"))
