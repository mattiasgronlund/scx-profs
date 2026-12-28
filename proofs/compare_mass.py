#!/usr/bin/env python3
# Written for solidcorex. Apache-2.0.
"""Compares functions of `scx-mass`, and of the crates that it calls (Rust), with their proved copies (Rattle).

    compare_mass.py --scx DIR [--files] [--crate NAME ...] [--list] [--self-test]

`DIR` is an SCX checkout. Each crate with a file `pairs.py` is about one commit of SCX, which `pairs.py` names. The program reads
the Rust text of that commit with `git show`. With `--files` it reads the files of `DIR` as they are. `--list` prints each accepted
difference with its reason.

Exit status: 0 when each text agrees, 1 when a text differs or a function is not there, 2 when the program cannot read a file.

The comparison is of tokens: comments and layout have no effect. A function is compared from its name to its last brace, so `pub`,
`const` and the attributes before `fn` have no effect. But an attribute with `cfg` before a compared Rust function is an error. In the
Rust text, only one more thing has no effect: the last comma before a closing bracket, but not the one in the tuple `(a,)`.

Before the comparison, the Rattle text changes by these fixed rules (the numbers of the same rules in `compare.py` are in parentheses):

 1. A contract has no effect: `requires { .. }` and `ensures { .. }`, also with a name, and `prove! { .. };`. An attribute has no effect.
 2. The level of the logic has no effect: `level l`, `l >= 1`, `logic l`, and `T: X<l>` is `T: X`, all
    before the body of a function (25, 92).
 3. `Real` is `f64`. `Real::new(E)` and `MaybeNan::new(E)` are `E`, with parentheses if the text needs them (1).
 4. A constant of the type `Real` whose value is one literal or one path is that value (2). The value is from the Rattle file.

Each other difference is in `pairs.py`: the exact Rust tokens, the exact Rattle tokens and the reason. The program uses the
differences of a function in their order, each at one place. A difference that it cannot use is an error. After all differences, the
two texts must be the same tokens.

`pairs.py` can also compare a part of a Rust function with a Rattle function. The output then says how many of the Rust tokens the parts
have. A `Cut` is a long Rust text that the Rattle function does not have, or that has its own pair: `pairs.py` tells which. The program
compares all its tokens with a digest. A constant with a name in the two texts needs a pair too: without one, the name is an error.

Each function of the Rattle files must have a pair, or `own` in `pairs.py` must name it with the reason. The output has these reasons: no Rust
text is compared with such a function.

`--self-test` changes each token of each compared Rust text one time, and each compared token of the Rattle text. It counts the changes
that the comparison accepts. It also leaves out each accepted difference one time.

A type has a pair too: `struct S`, `enum S` or `type S`. The fields and the variants must have the same names, types and order, but for the
listed differences. `pub` has no effect in a type. A trait that only the Rattle type derives is an error, but for `Clone`, `Copy` and
`Drop`, which do not change a value.

What the program does not show:

- that two functions, types or traits with the same name in the two texts are the same thing;
- that a premise is true: what a trait of the Rattle text promises of the Rust code that it stands for;
- what only the Rust type derives, and the functions and the types that `own` names;
- the contracts. A review must read them.

How to add a crate `mass_new`:

 1. Write `mass_new/pairs.py` with `CRATE = Crate(..)`: the commit, the Rust files (paths from the root of SCX) and the Rattle files (paths from
    `mass_new`). `mass_slivers/pairs.py` is a short example.
 2. Write a `Pair` without differences for each function, constant (`Const`) and type. Put the traits and the models in `own`.
 3. Run `compare_mass.py --scx DIR --crate mass_new`. The output shows the first place where two texts differ, and each Rattle function and
    type without a pair. If the difference is correct, add a `Diff` with its reason. If not, correct the Rattle text and its proof.
 4. For a long Rust text that is not in the Rattle function, use a `Cut` with the digest "?": the error gives the digest. Read the text
    before you accept it.
 5. Run with `--self-test`. It must see each change. Then put the crate in the table of `MASS.md`.

The program finds each `*/pairs.py` beside it, so there is no list to change.
"""
import argparse
import hashlib
import pathlib
import re
import runpy
import subprocess
import sys
from dataclasses import dataclass, field

HERE = pathlib.Path(__file__).resolve().parent

TOKEN = re.compile(
    r"""//[^\n]*|/\*.*?\*/
    |b?r(?P<h>\#*)".*?"(?P=h) | b?"(?:\\.|[^"\\])*"
    |b?'(?:\\(?:x[0-9a-fA-F]{2}|u\{[^}]*\}|.)|[^'\\\n])' | '[A-Za-z_]\w*
    |0[xb][0-9a-fA-F_]+\w* | \d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d[\d_]*)?\w*
    |[^\W\d]\w*
    |::|->|=>|==|!=|<=|>=|&&|\|\||\.\.=|\.\.|[-+*/%&|^]=
    |\S""",
    re.S | re.X,
)
OPEN, CLOSE = "([{", ")]}"


class Refused(Exception):
    """The texts do not agree, or a text is not as `pairs.py` says."""


@dataclass(frozen=True)
class Cut:
    """A long text of one Rust function, from the text `first`, which is there one time, to the next place of `last`. `digest` is of all its
    tokens: a change of one token is an error."""

    first: str
    last: str
    digest: str


@dataclass(frozen=True)
class Diff:
    """At one place, Rust has the tokens `rust` and Rattle has the tokens `rattle`. `rust` can be a `Cut`."""

    rust: object
    rattle: str
    why: str


@dataclass(frozen=True)
class Pair:
    """The function `name` of the Rust file `file` is `copy` of the Rattle file `at`. With `rust_part`, only a part of the Rust function is
    compared: from its first text, which must be in the function one time, to the next place of its last text. The Rattle function is always
    compared as a whole."""

    file: str
    name: str
    at: str
    copy: str
    diffs: tuple = ()
    rust_part: tuple = None


@dataclass(frozen=True)
class Const:
    """A constant that keeps its name in the texts. Its item is the same in the two files. Or `rust` is a text that the Rust file has one time,
    `rattle` is the item of the Rattle file, and `why` tells why the two values are the same."""

    name: str
    file: str
    at: str
    rust: str = None
    rattle: str = None
    why: str = None


@dataclass
class Crate:
    """What `pairs.py` says. `own` has the Rattle functions that no pair names, with the reason: `f`, `S::f`, or `S` for all functions of `S`.
    `different` has the known true differences: they stay an error, and the output has the reason."""

    commit: str
    rust: dict
    rattle: dict
    pairs: tuple
    consts: tuple = ()
    own: dict = field(default_factory=dict)
    different: dict = field(default_factory=dict)


# ---- Texts to tokens


def tokens(text):
    return [m[0] for m in TOKEN.finditer(text) if not m[0].startswith(("//", "/*"))]


def close(t, i):
    """The place of the bracket that closes the one at `i`."""
    depth = 0
    for j in range(i, len(t)):
        if t[j] in OPEN:
            depth += 1
        elif t[j] in CLOSE:
            depth -= 1
            if depth == 0:
                return j
    raise Refused(f"no end of the bracket after {' '.join(t[max(0, i - 6):i])}")


def after_angles(t, i):
    """The place after `<..>` that starts at `i`, or `i`."""
    if i >= len(t) or t[i] != "<":
        return i
    depth = 0
    while True:
        if t[i] == "<":
            depth += 1
        elif t[i] == ">":
            depth -= 1
            if depth == 0:
                return i + 1
        i = close(t, i) + 1 if t[i] in OPEN else i + 1


def after_contract(t, i):
    """The place after a clause of a contract that starts at `i`, or `i`."""
    if t[i] in ("requires", "ensures"):
        j = i + 1
        if j + 1 < len(t) and t[j] != "{" and t[j + 1] == "{":
            j += 1
        if j < len(t) and t[j] == "{":
            return close(t, j) + 1
    if t[i : i + 3] == ["prove", "!", "{"]:
        j = close(t, i + 2) + 1
        return j + 1 if t[j : j + 1] == [";"] else j
    return i


def items(t):
    """The functions, the constants and the types of a file: path to a list of (first token, token after the last one, has `cfg`).
    The path of a type ends with `struct S`, `enum S` or `type S`. A type has a fourth part: the traits that it derives."""
    out = {}

    def walk(i, end, path, module=True):
        cfg, derives = False, set()
        while i < end:
            x = t[i]
            if x == "#":
                j = i + 2 if t[i + 1] == "!" else i + 1
                e = close(t, j)
                cfg |= "cfg" in t[j:e] and t[i + 1] != "!"
                if t[j + 1] == "derive":
                    derives |= {x for x in t[j + 3 : e - 1] if x != ","}
                i = e + 1
                continue
            if x == "ghost":
                while t[i] != "{":
                    i += 1
                i = close(t, i) + 1
                continue
            if x in ("mod", "trait") and re.match(r"\w+$", t[i + 1]):
                name, inner = t[i + 1], x == "mod"
                while t[i] not in ("{", ";"):
                    i += 1
                if t[i] == "{":
                    e = close(t, i)
                    if not cfg:
                        walk(i + 1, e, path + (name,), inner)
                    i = e
                cfg = False
            elif x == "impl":
                j = after_angles(t, i + 1)
                names, k = [[]], j
                while t[k] not in ("{", "where"):
                    if t[k] == "for":
                        names.append([])
                    elif t[k] == "<":
                        k = after_angles(t, k)
                        continue
                    elif re.match(r"[^\W\d]\w*$", t[k]):
                        names[-1].append(t[k])
                    k += 1
                while t[k] != "{":
                    k += 1
                e = close(t, k)
                name = " for ".join(n[-1] if n else "_" for n in names)
                if not cfg:
                    walk(k + 1, e, path + (name,), False)
                i, cfg = e, False
            elif x == "fn" and re.match(r"\w+$", t[i + 1]):
                k = i + 2
                while t[k] not in ("{", ";"):
                    n = after_contract(t, k)
                    if n != k:
                        k = n
                        continue
                    k = close(t, k) + 1 if t[k] in "([" else k + 1
                e = close(t, k) if t[k] == "{" else k
                out.setdefault("::".join(path + (t[i + 1],)), []).append((i, e + 1, cfg))
                i, cfg = e, False
            elif x in ("const", "static") and t[i - 1 : i] not in (["<"], [","]) and re.match(r"\w+$", t[i + 1]) and t[i + 2] == ":":
                e = i
                while t[e] != ";":
                    e = close(t, e) + 1 if t[e] in OPEN else e + 1
                out.setdefault("::".join(path + (t[i + 1],)), []).append((i, e + 1, cfg))
                i, cfg = e, False
            elif x in ("struct", "enum", "type") and module and re.match(r"\w+$", t[i + 1]):
                e = i
                while t[e] not in ("{", ";"):
                    e = close(t, e) + 1 if t[e] in OPEN else e + 1
                e = close(t, e) if t[e] == "{" else e
                out.setdefault("::".join(path + (f"{x} {t[i + 1]}",)), []).append((i, e + 1, cfg, derives))
                i, cfg, derives = e, False, set()
            elif x in OPEN:
                i, cfg = close(t, i), False
            elif x == ";":
                cfg, derives = False, set()
            i += 1

    walk(0, len(t), ())
    return out


class File:
    def __init__(self, name, text):
        self.name, self.tokens = name, tokens(text)
        self.items = items(self.tokens)

    def item(self, name):
        found = self.items.get(name, [])
        if len(found) != 1:
            raise Refused(f"`{name}` is {len(found)} times in {self.name}")
        first, end, cfg = found[0][:3]
        if cfg:
            raise Refused(f"`{name}` of {self.name} has an attribute with `cfg`")
        return self.tokens[first:end]

    def derives(self, name):
        return self.items[name][0][3]


def is_type(t):
    return bool(t) and t[0] in ("struct", "enum", "type")


def no_pub(t):
    """A type without `pub`, `pub(crate)` and `pub(super)`: they permit uses, and do not change a value. Other words in `pub(..)` are an error."""
    out, i = [], 0
    while i < len(t):
        if t[i] == "pub":
            if t[i + 1] == "(" and t[i + 2 : i + 4] not in (["crate", ")"], ["super", ")"]):
                raise Refused(f"DIFFERENT: `pub` with {' '.join(t[i + 1 : close(t, i + 1) + 1])}")
            i += 4 if t[i + 1] == "(" else 1
        else:
            out.append(t[i])
            i += 1
    return out


def no_last_comma(t):
    """Without the last comma before a closing bracket, but with the one of the tuple `(a,)`."""
    out, opened = [], []
    for i, x in enumerate(t):
        if x in OPEN:
            call = i > 0 and (re.match(r"\w", t[i - 1]) or t[i - 1] in (">", "!", ")", "]")) and t[i - 1] not in ("in", "return", "match", "if")
            opened.append([x == "(" and not call, 0])
        elif x in CLOSE and opened:
            opened.pop()
        elif x == ",":
            last = i + 1 < len(t) and t[i + 1] in CLOSE
            if last and not (opened and opened[-1][0] and opened[-1][1] == 0):
                continue
            if opened:
                opened[-1][1] += 1
        out.append(x)
    return out


# ---- The fixed rules for the Rattle text


def compared(t):
    """The places of the tokens of a Rattle text that are not a contract, an attribute or the level of the logic (rules 1 and 2)."""
    keep, i, head = [], 0, True
    while i < len(t):
        j = after_contract(t, i)
        if j != i:
            i = j
        elif not head:
            if t[i] == "#" and t[i + 1 : i + 2] == ["["]:
                i = close(t, i + 1) + 1
            else:
                keep.append(i)
                i += 1
        elif t[i] == "{":
            # The first brace that is not of a contract starts the body: the level is only before it.
            head = False
        elif t[i] == "#" and t[i + 1 : i + 2] == ["["]:
            i = close(t, i + 1) + 1
        elif t[i : i + 3] == ["<", "level", "l"]:
            if t[i + 3] == ">":
                i += 4
            else:
                keep.append(i)
                i += 4
        elif t[i : i + 3] == ["l", ">=", "1"] or t[i : i + 2] == ["logic", "l"]:
            i += 3 if t[i] == "l" else 2
            i += t[i : i + 1] == [","]
        elif t[i : i + 3] == ["<", "l", ">"]:
            i += 3
        elif t[i : i + 3] == ["<", "l", ","]:
            keep.append(i)
            i += 3
        else:
            keep.append(i)
            i += 1
    # `where` with no bound after it
    return [k for n, k in enumerate(keep) if not (t[k] == "where" and n + 1 < len(keep) and t[keep[n + 1]] in ("{", ";"))]


def plain(t, consts):
    """Rules 3 and 4."""
    out, i = [], 0
    while i < len(t):
        if t[i] in ("Real", "MaybeNan") and t[i + 1 : i + 4] == ["::", "new", "("]:
            e = close(t, i + 3)
            inner = plain(t[i + 4 : e], consts)
            if inner and inner[-1] == ",":
                inner.pop()
            before, after = out[-1:], t[e + 1 : e + 2]
            depth, loose, cast = 0, False, False
            for n, x in enumerate(inner):
                depth += (x in OPEN) - (x in CLOSE)
                if depth == 0 and (x in ("+", "-", "*", "/", "%", "|", "&", "if", "match") or x in ("<", ">", "==")):
                    loose = True
                cast |= depth == 0 and x == "as"
            edges = (not before or before[0] in ("(", "[", "{", ",", ";", "=")) and (not after or after[0] in (")", "]", "}", ",", ";"))
            wrap = (loose and not edges) or (cast and after and after[0] in (".", "<", "?", "as"))
            out += ["(", *inner, ")"] if wrap else inner
            i = e + 1
            continue
        if t[i] in consts and (not out or t[i - 1] not in ("::", ".")):
            out += consts[t[i]]
        else:
            out.append("f64" if t[i] == "Real" else t[i])
        i += 1
    return out


def values(files, named):
    """Rule 4: the constants of the type `Real` that are one literal or one path. `named` has the constants that keep their names."""
    out = {}
    for f in files:
        for spots in f.items.values():
            for first, end, *_ in spots:
                t = f.tokens[first:end]
                if t[0] != "const" or t[2:5] != [":", "Real", "="] or t[1] in named:
                    continue
                v = plain(t[5:-1], {})
                if len(v) == 1 or (len(v) % 2 == 1 and all(x == "::" for x in v[1::2]) and all(re.match(r"\w", x) for x in v[::2])):
                    if out.setdefault(t[1], v) != v:
                        raise Refused(f"the constant `{t[1]}` has two values in the Rattle files")
    return out


# ---- The comparison


def places(t, ends, what):
    """The places from the first text to the next place of the last text."""
    first, last = tokens(ends[0]), tokens(ends[1])
    at = [i for i in range(len(t)) if t[i : i + len(first)] == first]
    if len(at) != 1:
        raise Refused(f"the first text of the part is {len(at)} times in {what}: {ends[0]}")
    # The two texts can be the same or can overlap.
    for j in range(at[0], len(t)):
        if t[j : j + len(last)] == last and j + len(last) >= at[0] + len(first):
            return range(at[0], j + len(last))
    raise Refused(f"the last text of the part is not in {what}: {ends[1]}")


def part(t, ends, what):
    if ends is None:
        return t
    p = places(t, ends, what)
    return t[p.start : p.stop]


def same(a, b, diffs):
    """Whether the Rust tokens `a` are the Rattle tokens `b`, but for `diffs`, each one used at one place and in the order of the list."""
    i = j = n = free = 0
    while True:
        while i < len(a) and j < len(b) and a[i] == b[j]:
            i, j, free = i + 1, j + 1, free + 1
        if i == len(a) and j == len(b) and n == len(diffs):
            return
        if n < len(diffs):
            r, s = diffs[n]
            # The two texts of a difference can start with the same tokens.
            for k in range(min(free, max(len(r), len(s))) + 1):
                if a[i - k : i - k + len(r)] == r and b[j - k : j - k + len(s)] == s:
                    i, j, n, free = i - k + len(r), j - k + len(s), n + 1, 0
                    break
            else:
                k = None
            if k is not None:
                continue
        text = lambda t, at: " ".join(t[max(0, at - 8) : at]) + " >>> " + " ".join(t[at : at + 14])
        more = f"\n      the next listed difference is not used: {' '.join(diffs[n][0]) or '(nothing)'} | {' '.join(diffs[n][1]) or '(nothing)'}" if n < len(diffs) else ""
        raise Refused(f"DIFFERENT\n      Rust:   {text(a, i)}\n      Rattle: {text(b, j)}{more}")


CAPITALS = re.compile(r"[A-Z][A-Z0-9_]+$")


class Unit:
    def __init__(self, name, crate, read):
        self.name, self.crate = name, crate
        self.rust = {k: File(p, read(crate.commit, p)) for k, p in crate.rust.items()}
        self.rattle = {k: File(p, (HERE / name / p).read_text()) for k, p in crate.rattle.items()}
        self.named = {c.name.split("::")[-1] for c in crate.consts}
        self.values = values(self.own_files().values(), self.named)

    def own_files(self):
        """The Rattle files of this crate. A pair can also name a file `../other/src/lib.rt`."""
        return {k: f for k, f in self.rattle.items() if not f.name.startswith("..")}

    def right(self, t):
        return no_last_comma(plain([t[k] for k in compared(t)], self.values))

    def side(self, t):
        return no_last_comma(plain(tokens(t), self.values))

    def texts(self, p):
        a = part(self.rust[p.file].item(p.name), p.rust_part, f"`{p.name}` of {p.file}")
        return a, self.rattle[p.at].item(p.copy)

    def cut(self, p, c):
        """The tokens of a `Cut`."""
        t = part(self.rust[p.file].item(p.name), (c.first, c.last), f"`{p.name}` of {p.file}")
        digest = hashlib.sha256("\0".join(t).encode()).hexdigest()[:16]
        if digest != c.digest:
            raise Refused(f"DIFFERENT: the text from `{c.first}` to `{c.last}` is not the one that pairs.py accepts: its digest is {digest}")
        return t

    def diffs(self, p):
        return [(no_last_comma(self.cut(p, d.rust) if isinstance(d.rust, Cut) else tokens(d.rust)), self.side(d.rattle)) for d in p.diffs]

    def without_pair(self):
        """The Rattle functions that neither a pair nor `own` names, and the names of `own` with no such function."""
        named, used, out = {(p.at, p.copy) for p in self.crate.pairs}, set(), []
        for at, f in self.own_files().items():
            for name, spots in f.items.items():
                kind = f.tokens[spots[0][0]]
                if (at, name) in named or kind not in ("fn", "struct", "enum", "type") or name == "type Real":
                    continue
                steps = [x.split(" ")[-1] if kind != "fn" else x for x in name.split("::")]
                keys = [k for k in ("::".join(steps[:n]) for n in range(1, len(steps) + 1)) if k in self.crate.own]
                used.update(keys)
                if not keys:
                    out.append(f"the Rattle {'function' if kind == 'fn' else 'type'} `{name}` of {f.name} has no pair, and `own` does not name it")
        return out + [f"`own` names `{k}`, but there is no such function or type without a pair" for k in self.crate.own if k not in used]

    def check(self, p, a=None, b=None, diffs=None):
        """Compares one pair. `a` and `b` are the tokens of the two texts."""
        if a is None:
            a, b = self.texts(p)
        if is_type(a) and is_type(b):
            a, b = no_pub(a), no_pub(b)
            more = self.rattle[p.at].derives(p.copy) - self.rust[p.file].derives(p.name) - {"Clone", "Copy", "Drop"}
            if more:
                raise Refused(f"DIFFERENT: only the Rattle type derives {', '.join(sorted(more))}")
        a = no_last_comma(a)
        same(a, self.right(b), self.diffs(p) if diffs is None else diffs)
        own = {x for r, _ in (self.diffs(p) if diffs is None else diffs) for x in r}
        for i, x in enumerate(a):
            if CAPITALS.match(x) and (i == 0 or a[i - 1] != "::") and x not in self.named and x not in own:
                raise Refused(f"DIFFERENT: the constant `{x}` has no pair")

    def const(self, c):
        right = self.rattle[c.at].item(c.name)
        right = plain([right[k] for k in compared(right)], self.values)
        if c.rust is None:
            left = self.rust[c.file].item(c.name if c.name in self.rust[c.file].items else c.name.split("::")[-1])
        else:
            left, all_of = tokens(c.rust), self.rust[c.file].tokens
            if sum(all_of[i : i + len(left)] == left for i in range(len(all_of))) != 1:
                raise Refused(f"DIFFERENT: {self.rust[c.file].name} does not have this text one time: {c.rust}")
            left = self.side(c.rattle)
        if left != right:
            raise Refused(f"DIFFERENT\n      Rust:   {' '.join(left)}\n      Rattle: {' '.join(right)}")


def load(name):
    return runpy.run_path(str(HERE / name / "pairs.py"))["CRATE"]


def label(p):
    return p.name if p.name.split("::")[-1] == p.copy.split("::")[-1] else f"{p.name} (Rattle: {p.copy})"


def report(unit, show):
    """Prints a line for each pair. Gives the counts: pairs, equal, equal with differences, differences, different."""
    n = dict.fromkeys(("pairs", "equal", "listed", "diffs", "different"), 0)
    parts = {}
    print(f"== {unit.name}, SCX commit {unit.crate.commit}")
    for c in unit.crate.consts:
        try:
            unit.const(c)
            print(f"  equal      constant {c.name}{'' if c.why is None else ': ' + c.why}")
        except Refused as e:
            n["different"] += 1
            print(f"  {e}\n      in the constant {c.name}")
    for p in unit.crate.pairs:
        n["pairs"] += 1
        what = f"{p.file}.rs {label(p)}" + (", a part" if p.rust_part else "")
        try:
            a, b = unit.texts(p)
            if p.rust_part:
                parts.setdefault((p.file, p.name), set()).update(places(unit.rust[p.file].item(p.name), p.rust_part, p.name))
            unit.check(p, a, b)
        except Refused as e:
            n["different"] += 1
            print(f"  {what}: {e}")
            why = unit.crate.different.get((p.name, p.copy))
            if why:
                print(f"      known: {why}")
            continue
        if (p.name, p.copy) in unit.crate.different:
            n["different"] += 1
            print(f"  {what}: `different` in pairs.py names this pair, but the texts agree")
            continue
        n["listed" if p.diffs else "equal"] += 1
        n["diffs"] += len(p.diffs)
        cut = sum(len(unit.cut(p, d.rust)) for d in p.diffs if isinstance(d.rust, Cut))
        cut = f" ({cut} of its {len(a)} Rust tokens are in a `Cut`)" if cut else ""
        print(f"  equal      {what}" + (f", with {len(p.diffs)} listed difference{'s' * (len(p.diffs) != 1)}{cut}" if p.diffs else ""))
        for d in p.diffs if show else ():
            rust = f"{d.rust.first} .. {d.rust.last}" if isinstance(d.rust, Cut) else d.rust
            print(f"               `{' '.join(rust.split()) or '(nothing)'}` is `{' '.join(d.rattle.split()) or '(nothing)'}`: {d.why}")
    for text in unit.without_pair():
        n["different"] += 1
        print(f"  MISSING: {text}")
    for name, why in unit.crate.own.items():
        print(f"  not compared: {name}: {why}")
    full = {(p.file, p.name) for p in unit.crate.pairs if not p.rust_part}
    for (file, name), seen in parts.items():
        if (file, name) not in full:
            print(f"  not compared: the parts of {file}.rs {name} have {len(seen)} of its {len(unit.rust[file].item(name))} tokens")
    return n


def self_test(unit):
    """Each change of one token, and each difference left out. Gives the changes of the Rust text and of the Rattle text, and those not seen."""
    changes, missed = [0, 0, 0], []

    def accepted(p, a, b, diffs):
        try:
            unit.check(p, a, b, diffs)
        except Refused:
            return False
        return True

    for p in unit.crate.pairs:
        try:
            a, b = unit.texts(p)
            diffs = unit.diffs(p)
            unit.check(p, a, b, diffs)
        except Refused:
            print(f"  self-test: {p.name} differs: no test of it")
            continue
        for i in range(len(a)):
            changes[0] += 1
            if accepted(p, a[:i] + ["CHANGED"] + a[i + 1 :], b, diffs):
                missed.append((p.name, "Rust", i, " ".join(a[max(0, i - 3) : i + 4])))
        for i in compared(b):
            changes[1] += 1
            if accepted(p, a, b[:i] + ["CHANGED"] + b[i + 1 :], diffs):
                missed.append((p.name, "Rattle", i, " ".join(b[max(0, i - 3) : i + 4])))
        for i in range(len(diffs)):
            changes[2] += 1
            if accepted(p, a, b, diffs[:i] + diffs[i + 1 :]):
                missed.append((p.name, "difference", i, str(p.diffs[i].rust)))
    return changes, missed


def main():
    ap = argparse.ArgumentParser(description="Compares functions of scx-mass with their proved copies in Rattle.")
    ap.add_argument("--scx", type=pathlib.Path, required=True, metavar="DIR", help="an SCX checkout")
    ap.add_argument("--files", action="store_true", help="read the files of DIR, not those of the commit that pairs.py names")
    ap.add_argument("--crate", action="append", metavar="NAME", help="compare only this crate")
    ap.add_argument("--list", action="store_true", help="print each accepted difference with its reason")
    ap.add_argument("--self-test", action="store_true", help="change each compared token and look for a refusal")
    args = ap.parse_args()
    cache = {}

    def read(commit, path):
        if args.files:
            return (args.scx / path).read_text()
        if (commit, path) not in cache:
            cache[commit, path] = subprocess.run(
                ["git", "-C", str(args.scx), "show", f"{commit}:{path}"], capture_output=True, text=True, check=True
            ).stdout
        return cache[commit, path]

    names = args.crate or sorted(p.parent.name for p in HERE.glob("*/pairs.py"))
    rows, tested, bad = [], [0, 0, 0], []
    for name in names:
        try:
            unit = Unit(name, load(name), read)
        except subprocess.CalledProcessError as e:
            print(f"compare_mass: {name}: {e.stderr.strip()}", file=sys.stderr)
            return 2
        except OSError as e:
            print(f"compare_mass: {name}: {e}", file=sys.stderr)
            return 2
        except Refused as e:
            print(f"compare_mass: {name}: {e}", file=sys.stderr)
            return 1
        rows.append((name, report(unit, args.list)))
        if args.self_test:
            changes, missed = self_test(unit)
            tested = [x + y for x, y in zip(tested, changes)]
            bad += [(name, *m) for m in missed]
    print(f"\n{'crate':14}{'pairs':>7}{'equal':>7}{'with differences':>18}{'differences':>13}{'different':>11}")
    for name, n in rows:
        print(f"{name:14}{n['pairs']:7}{n['equal']:7}{n['listed']:18}{n['diffs']:13}{n['different']:11}")
    if args.self_test:
        print(f"\nself-test: {tested[0]} changes of the Rust text, {tested[1]} of the Rattle text, {tested[2]} differences left out: {len(bad)} not seen")
        for m in bad:
            print("  not seen:", *m)
    return 1 if bad or any(n["different"] for _, n in rows) else 0


if __name__ == "__main__":
    sys.modules["compare_mass"] = sys.modules["__main__"]
    sys.exit(main())
