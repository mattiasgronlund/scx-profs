#!/usr/bin/env python3
# Written for solidcorex. Apache-2.0.
"""Compares the functions that only the Rattle texts have with the functions of Rust that they stand for. See `README.md`.

    python3 proofs/replaced/check.py FOLDER

It writes a Rust program to the new folder FOLDER, and builds it there. FOLDER must not exist, or it must be empty.
"""
import argparse
import dataclasses
import os
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import compare as c  # noqa: E402
from replaced.known import EXPLAINED, REPLACED  # noqa: E402

PANICS = {"clamp": "!(y <= z)"}  # When the function of Rust panics, for the arguments `x`, `y` and `z`.
ELIMINATION = ("krawczyk", "elimination", ("eliminate4", "inverse4", "back4", "smax"))


class Wrong(Exception):
    pass


def rust(ts):
    """The text of Rust for tokens."""
    names = {"inf": "f64::INFINITY", "-inf": "f64::NEG_INFINITY", "nan": "f64::NAN"}
    text = " ".join(names.get(c.show([t]), c.show([t])) if t[0] == "f" else c.show([t]) for t in ts)
    return re.sub(r" ([-+*/%&|^]) = ", r" \1= ", text)  # `compare.py` has `-=` as two tokens.


def rattle_units():
    """All units with a `rattle_only`, with only the text of their Rattle files."""
    for unit in (*c.UNITS, *c.PARTS["algo"]):
        if unit.rattle_only:
            text = {f: (c.ROOT / p).read_text() for f, p in unit.rattle.items()}
            yield dataclasses.replace(unit, text=text)


def blocks():
    """For each place in a Rattle source that gives a function to `f64`: the place, and the tokens of the functions by their names."""
    out = {}
    for unit in rattle_units():
        for (file, name), text in unit.rattle_only.items():
            kind = c.only_kind(name, text)
            found = c.for_f64(unit, file, kind, name) if kind != "struct" else ()
            if found:
                out[f"{unit.rattle[file]}: {name}"] = {ts[1][1]: ts for ts in found}
    return out


def rows(found):
    """Each text one time, as `(name, functions, places)`. `functions` has the text and those of the same `impl` that it calls."""
    out = {}
    for place, functions in found.items():
        for name, ts in functions.items():
            used = {name: ts, **{n: x for n, x in functions.items() if n != name and c.word(n) in ts}}
            key = name, tuple(rust(c.with_f64(x)) for x in used.values())
            out.setdefault(key, (name, used, []))[2].append(place)
    return [*out.values()]


def program(every):
    """The two files for the rows."""
    texts, calls = ["use crate::MaybeNan;\nuse crate::Real;\nuse std::cmp::Ordering;\n"], []
    for n, (name, functions, _) in enumerate(every):
        heads = [rust(ts[: c.find(ts, (c.P["{"],), 0)]) for ts in functions.values()]
        texts.append(f"pub mod row{n} {{\n    #[allow(unused_imports)]\n    use super::*;\n    pub trait Here: Copy {{ {' '.join(h + ';' for h in heads)} }}")
        texts.append("    impl Here for Real {\n" + "".join(f"        {rust(ts)}\n" for ts in functions.values()) + "    }\n}\n")
        params = [t for p, t in c.Generic(c.Item("fn", name, functions[name], None), True).params]
        if not 1 <= len(params) <= 3:
            raise Wrong(f"`{name}` has {len(params)} parameters, and this program knows 1 to 3")
        given = ", ".join("&" * (t[0] == c.P["&"]) + x for x, t in zip("xyz", params))
        names = ", ".join(x if k < len(params) else "_" for k, x in enumerate("xyz"))
        ours, real = f"|[{names}]| <Real as Here>::{name}({given})", f"|[{names}]| f64::{name}({given})"
        if name in PANICS:
            calls.append(f"    {{\n        use crate::texts::row{n}::Here;\n        compare_or_panic({n}, numbers, |[_, y, z]| {PANICS[name]}, {ours}, {real});\n    }}")
        else:
            calls.append(f"    {{\n        use crate::texts::row{n}::Here;\n        compare({n}, numbers, {ours}, {real});\n    }}")
    head = "use crate::{Numbers, Real, compare, compare_or_panic};\n\n#[allow(clippy::neg_cmp_op_on_partial_ord)]\npub fn all(numbers: &Numbers) {\n"
    return "\n".join(texts), head + "\n".join(calls) + "\n}\n"


def elimination(scx):
    """The text of Rust, and the one of Rattle with its own `iter_mut`, `skip`, `zip` and `enumerate`."""
    name, own, functions = ELIMINATION
    unit = next(u for u in rattle_units() if u.name == name)
    file = unit.rust[name]
    theirs = {x.name: x.ts for x in c.items((scx / file).read_text(), False, True) if x.kind == "fn"}
    ours = ["use core::iter::{Enumerate, Zip};\nuse core::slice::{Iter, IterMut};"]
    for (at, n), text in unit.rattle_only.items():
        if at == own:
            kind = c.only_kind(n, text)
            ts = [*c.one(unit, at, kind, n).ts]
            if kind != "struct":
                parts = [c.Generic(x, True).plain() if x.kind in ("fn", "signature") else x.ts for x in c.members(unit, at, n)]
                ts += [c.P["{"], *sum(parts, []), c.P["}"]]
            ours.append(rust(c.with_f64(ts) if c.word("Real") in ts else ts))
    for f in functions:
        at = next(at for at, n in unit.functions if n == f)
        item = c.one(unit, at, "fn", f)
        ours.append(rust(c.with_f64(c.values(unit, at, c.Generic(item, True).plain(), set()))))
    texts = "\n".join(rust(theirs[f]) for f in functions), "\n".join(ours)
    return [x.replace("\nfn inverse4", "\npub fn inverse4") + "\n" for x in texts]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", type=pathlib.Path, help="a new folder for the Rust program")
    parser.add_argument("--scx", type=pathlib.Path, default=c.ROOT, help="the checkout with the Rust text of `krawczyk` (default: this repository)")
    parser.add_argument("--draws", type=int, default=20_000_000, help="how many groups of numbers with random bits (default: 20000000)")
    args = parser.parse_args()
    if args.folder.exists() and any(args.folder.iterdir()):
        raise Wrong(f"{args.folder} is not empty")

    every = rows(blocks())
    known = {rust(c.values(u, "lib", c.toks(t), set())): t for u in [next(rattle_units())] for t in REPLACED}
    found = {rust(c.with_f64(functions[name])): places for name, functions, places in every}
    wrong = [f"{p}: `known.py` does not have the text `{t}`" for t in found.keys() - known.keys() for p in found[t]]
    wrong += [f"no Rattle source has the text `{known[t]}` of `known.py`" for t in known.keys() - found.keys()]

    shutil.copytree(HERE / "src", args.folder / "src")
    shutil.copy(HERE / "Cargo.toml", args.folder)
    files = dict(zip(("texts.rs", "rows.rs", "elimination_rust.in", "elimination_ours.in"), (*program(every), *elimination(args.scx))))
    for name, text in files.items():
        (args.folder / "src" / name).write_text(text)
    env = {**os.environ, "CARGO_TARGET_DIR": str(args.folder.resolve() / "target")}
    run = subprocess.run(["cargo", "run", "--release", "--offline", "--quiet", "--", str(args.draws)], cwd=args.folder, env=env, stdout=subprocess.PIPE, text=True)
    if run.returncode:
        raise Wrong(f"the Rust program ends with {run.returncode}")

    seen, lines = set(), run.stdout.splitlines()
    if len(lines) != 2 * len(every) + 1:
        raise Wrong(f"the Rust program gives {len(lines)} lines, and not {2 * len(every) + 1}")
    for line in lines:
        row, case, calls, different, first = line.split("\t")
        name, places = ("eliminate4, inverse4", [f"proofs/{ELIMINATION[0]}"]) if row == "elimination" else every[int(row)][::2]
        why = EXPLAINED.get((name, case))
        print(f"{name}, {case}: {calls} calls, {different} differences{' (explained)' if why and int(different) else ''}; {len(places)} places, first {places[0]}")
        if int(different) and why:
            seen.add((name, case))
        elif int(different):
            wrong.append(f"{name}, {case}: {different} differences, first for {first}: {'; '.join(places)}")
    wrong += [f"`EXPLAINED` has {name}, {case}, and there is no such difference" for name, case in EXPLAINED.keys() - seen]
    if wrong:
        raise Wrong("\n".join(wrong))
    print(f"{len(every)} texts from {len({p for x in every for p in x[2]})} places: each difference has an explanation in `known.py`.")


if __name__ == "__main__":
    try:
        main()
    except (Wrong, c.Differs) as e:
        print(e, file=sys.stderr)
        sys.exit(1)
