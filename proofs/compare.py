#!/usr/bin/env python3
# Written for solidcorex. Apache-2.0.
"""Compares functions of `fmath` (Rust) with their proved copies (Rattle).

    compare.py [--scx DIR] [--self-test [UNIT ...]]

The Rust files are those of this repository, or with `--scx` those of the SCX checkout `DIR`.

Exit status: 0 when the texts agree, 1 when they do not, 2 when a
file is missing. The proofs are about the Rattle texts only, so each difference is an error unless
a rule below accepts it. The comparison is of tokens: comments, layout, `pub`, the attributes of
`PLAIN` and Rattle's contracts have no effect.

Accepted differences, each one with the same bits as its result:

 1. `Real` (`MaybeNan<f64>`) is `f64`. `Real::new(E)` is `E`, where `E` is a name, `f64::from_bits(..)` or
    `(..) as f64`. `MaybeNan::new(E)` is `E`, where `E` is `f64::from_bits(..)`, `f64::NAN` or the value of
    a constant. `f64::from_bits(E.to_bits())` is `E`, where `E` is a name or a call `f(..)` or `p::f(..)`,
    with its method calls, or one value of a constant pair. `return f64::from_bits((E).to_bits());` is `return E;`.
 2. A constant is its value, and an integer keeps its type: the names and the expressions of constants may
    differ. `f64::INFINITY` and `f64::NEG_INFINITY` are values. A constant of the type `(f64, f64)` is its two
    values. A name of one letter is a constant only if its own file has a constant with that name.
 3. Another constant that is a tuple or an array of literals has the same type and the same literals.
 4. A Rattle file can take a constant from the Rattle file of another crate. `units.py` names that file in `taken`.
 5. `(A..=B).contains(&x)` is `(A <= x && x <= B)`. `A` and `B` are one token each, and `A` can have a `-`.
 6. `(C).then(|| E)` is `if C { Some(E) } else { None }`.
 7. `(C).then_some(E)`, where `E` is a name, is `if C { Some(E) } else { None }`.
 8. `if A && B && let P = E && C { .. }`, with no `else`, is `if A && B { if let P = E { if C { .. } } }`.
 9. `let (p, q) = at(&T, i);` is `let [p, q] = T[i];` and, later, `let (p, q) = row(p, q);`. If the
    Rust table has `u64` entries, it is `let [p, q] = at(&T, i).map(f64::from_bits);`.
10. `at(&T, i)` is `T[i]`, where the entries of the table are single `u64`.
11. `fma(a, b, c)` is `a.mul_add(b, c)`.
12. `f64::from(E)` is `(E) as f64`, where `E` ends with `as u32`, or is a name `e` whose last `let` is
    `let (m, e): (f64, i32) = ..`.
13. A parameter may have another name.
14. `two_prod_err` is its branch for processors with an FMA. In a unit with `without_fma`, it is the other branch.
15. `two_prod` is its branch for processors with an FMA, which calls `two_prod_fma`: it has the body of that
    function. In a unit with `without_fma`, it is the other branch, and its calls stay.
16. A function of `impl T { .. }` has the name `T::name`, and `self` or `&self` is a parameter with that name.
17. A `struct` has the same fields. A `ghost` field of Rattle has no effect: only the proof reads it.
18. `fn g<F: Fn(A) -> R + Drop>(f: F)` is `fn g(f: impl Fn(A) -> R)`, where `F` is the type of exactly
    one parameter and has no other use. A contract of Rattle must have a name for the type.
19. `dd::f(..)` is `f(..)`, where the Rust file has `dd` from `use super::dd::{self, ..}` and no other `f`.
20. `at(&T, FloatCast::cast(i))` is `at(&T, i as usize)`, where `T` is a table and `i` is a name. The type of
    the second parameter of `at` is `usize`.
21. The one type parameter `<const P: bool>` is in the two texts or in none. No item has the name `P`.
22. `const fn` is `fn`: it only permits more calls.

The same name must also mean the same thing. Each function and each type that a compared function names
is an item of its file or an import, and some unit must compare the two items that the two texts name.
A function whose text `units.py` fixes in the Rattle file can stand for the Rust one.

These forms have no rule, because they can give a name or an operator another meaning: an item or an attribute
in a body, a trait or `impl T for S`, a macro in place of an item, an import of Rust that no unit has in
`imports`, a local name `at`, `fma`, `row` or `dd` that is called, a cast of rule 1 or 12 after a unary operator,
`return` or `?` in the closure of rule 6, and a carriage return inside a line.

Contracts are not compared, but for `two_prod_err` and `two_prod`: each copy has the contract that `fmath_links`
proves for `fmath_split`, the branch for wasm32.

`units.py` lists the files and the functions. A new function needs an entry there, and a rule here
only if its texts differ in a new way. Some helpers, such as `at`, `fma` and `row`, must have the
text that `units.py` gives, because the rules use it.
"""
import argparse
import functools
import multiprocessing
import os
import pathlib
import re
import struct
import sys

from units import FMATH, PARTS, ROOT, UNITS

FMA = 'any(target_feature = "fma", target_arch = "aarch64", target_arch = "x86_64")'
# Attributes with no effect on a result.
PLAIN = {"inline", "cold", "must_use", "expect", "allow", "total"}
PLAIN_CFG = (
    'cfg_attr(target_arch = "wasm32", inline)',
    'cfg_attr(target_feature = "avx2", inline(never))',
    f"cfg_attr({FMA}, allow(dead_code))",
)


class Differs(Exception):
    """The texts do not agree, or one has a form that no rule covers."""


# Tokens: ("id", name), ("i", integer), ("f", bits of an f64), ("s", string), ("p", other), and
# ("k", integer, type) for an integer with a suffix or a constant. A constant that is a list becomes ("c", text).

LEX = re.compile(
    r"""(?P<skip>\s+|//[^\n]*)
    |(?P<block>/\*)
    |(?P<raw>\b(?:br|cr|r|b|c)\#*")
    |(?P<s>"(?:[^"\\]|\\.)*")
    |(?P<life>'[A-Za-z_]\w*(?!')|'(?:[^'\\]|\\[^u]|\\u\{[0-9a-fA-F]+\})')
    |(?P<hex>0x[0-9a-fA-F_]+)
    |(?P<f>\d[\d_]*(?:\.\d[\d_]*(?:[eE][+-]?\d+)?|[eE][+-]?\d+))
    |(?P<i>\d[\d_]*)
    |(?P<id>[^\W\d]\w*)
    |(?P<p>\.\.=|->|=>|::|&&|\|\||==|!=|<=|>=|<<|>>|\.\.|.)""",
    re.X | re.S,
)
SUFFIX = {"f64", "u128", "u64", "i64", "u32", "i32", "usize"}


def bits(x):
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def real(b):
    return struct.unpack("<d", struct.pack("<Q", b))[0]


@functools.lru_cache(maxsize=64)
def lex(text):
    """The tokens of `text`, and the place of each one."""
    if re.search(r"\r(?!\n)", text):  # Rust does not end a comment there.
        raise Differs("a file has a carriage return inside a line")
    out, at, i = [], [], 0
    while i < len(text):
        m = LEX.match(text, i)
        kind, word, start = m.lastgroup, m[0], i
        i = m.end()
        if kind == "block":
            depth = 1
            while depth:
                n = re.compile(r"/\*|\*/").search(text, i)
                if not n:
                    raise Differs("a block comment has no end")
                depth += 1 if n[0] == "/*" else -1
                i = n.end()
            continue
        if kind == "skip":
            continue
        if kind == "raw":  # Its end is not the one of a usual string.
            raise Differs(f"a string starts with `{word}`, which has no rule")
        if kind in ("hex", "i", "f"):
            s = re.compile(r"[^\W\d]\w*").match(text, i)
            if s:
                if s[0] not in SUFFIX or kind == "f" and s[0] != "f64":
                    raise Differs(f"the number {word}{s[0]} is not known")
                i = s.end()
                kind = "f" if s[0] == "f64" else "k"
            digits = word.replace("_", "")
            if kind == "f":
                tok = ("f", bits(float(digits)))
            else:
                number = int(digits, 16 if digits.startswith("0x") else 10)
                tok = ("k", number, s[0]) if s else ("i", number)
        else:
            tok = ({"life": "p"}.get(kind, kind), word)
        out.append(tok)
        at.append((start, i))
    return tuple(out), tuple(at)


def toks(text):
    return list(lex(text)[0])


def show(ts):
    def one(t):
        return repr(real(t[1])) if t[0] == "f" else str(t[1])

    return " ".join(one(t) for t in ts)


P = {c: ("p", c) for c in ("(", ")", "[", "]", "{", "}", ",", ";", "=", "-", "&", "&&", ":", "::", "#", "->", ".")}
CLOSE = {P["("]: P[")"], P["["]: P["]"], P["{"]: P["}"]}


def word(name):
    return ("id", name)


def end(ts, i):
    """The place after the bracket group that starts at `i`."""
    stack = []
    for j in range(i, len(ts)):
        if ts[j] in CLOSE:
            stack.append(CLOSE[ts[j]])
        elif ts[j] in CLOSE.values():
            if not stack or stack.pop() != ts[j]:
                raise Differs("the brackets do not match")
            if not stack:
                return j + 1
        elif not stack:
            raise Differs(f"a bracket is missing before `{show(ts[j:j + 5])}`")
    raise Differs("a bracket has no end")


def find(ts, stop, i):
    """The first place from `i` of a token of `stop` outside all brackets."""
    while i < len(ts):
        if ts[i] in stop:
            return i
        i = end(ts, i) if ts[i] in CLOSE else i + 1
    raise Differs(f"no `{show(stop)}` found")


def split(ts, sep):
    """`ts` in parts at each `sep` outside all brackets."""
    parts, start, i = [], 0, 0
    while i < len(ts):
        if ts[i] == sep:
            parts.append(ts[start:i])
            start = i + 1
        i = end(ts, i) if ts[i] in CLOSE else i + 1
    return parts + [ts[start:]]


def starts(ts, i, text):
    want = toks(text)
    return ts[i : i + len(want)] == want


class Item:
    def __init__(self, kind, name, ts, span):
        self.kind, self.name, self.ts, self.span = kind, name, ts, span


CONTRACT = (word("requires"), word("ensures"))


def of_contract(ts, i):
    """Whether the brace at `i` opens a clause of a contract: `ensures {` or, with a name, `ensures near {`."""
    return ts[i] == P["{"] and (ts[i - 1] in CONTRACT or ts[i - 1][0] == "id" and ts[i - 2] == word("ensures"))


@functools.lru_cache(maxsize=64)
def items(text, rattle):
    """The items of a file, without attributes and `pub`. A test module is left out."""
    ts = list(lex(text)[0])
    return tuple(items_from(ts, 0, len(ts), rattle, ""))


def items_from(ts, i, stop, rattle, owner):
    """The items from `i` to `stop`. `owner` is the start of their names."""
    out = []
    while i < stop:
        attributes = []
        while ts[i] == P["#"]:
            inner = ts[i + 1] == ("p", "!")
            j = end(ts, i + 1 + inner)
            if not inner:
                attributes.append(ts[i + 2 : j - 1])
            i = j
            if i == stop:
                raise Differs("a file ends after an attribute")
        if ts[i] == word("pub"):
            i = end(ts, i + 1) if ts[i + 1] == P["("] else i + 1
        start = i
        if i + 1 >= stop:
            raise Differs("an item has no name")
        kind, name = ts[i][1], ts[i + 1][1]
        if kind == "const" and ts[i + 1] == word("fn"):
            kind, name, start = "fn", ts[i + 2][1], i + 1  # rule 22
        i = find(ts, (P[";"], P["{"]), i)
        if kind == "fn" and rattle:
            while of_contract(ts, i):
                i = find(ts, (P["{"],), end(ts, i))
        braces = ts[i] == P["{"]
        i = end(ts, i) if braces else i + 1
        if kind == "use" and braces and i < len(ts) and ts[i] == P[";"]:
            i += 1
        if i > stop:
            raise Differs(f"`{name}` does not end in its block")
        if toks("cfg(test)") in attributes:
            continue
        odd = [show(a) for a in attributes if a[0][1] not in PLAIN and a not in map(toks, PLAIN_CFG)]
        inner = []
        if kind == "impl" and ts[start + 2] == P["{"]:  # rule 16
            inner = items_from(ts, start + 3, i - 1, rattle, f"{name}::")
            out.append(Item(kind, name, [*ts[start : start + 3], P["}"]], (start, i)))
        else:
            out.append(Item(kind, f"{owner}{name}" if owner else name, ts[start:i], (start, i)))
        out[-1].odd, out[-1].total = odd, [word("total")] in attributes
        for x in inner:  # An attribute of the block is one of each function in it.
            x.odd = [*odd, *x.odd]
        out += inner
    return out


def one(unit, file, kind, name):
    """The only item `name` of a file."""
    rattle = file in unit.rattle or file in unit.others
    found = [x for x in items(unit.text[file], rattle) if (x.kind, x.name) == (kind, name)]
    if len(found) != 1:
        raise Differs(f"{len(found)} items `{kind} {name}`, and there must be one")
    if found[0].odd:
        raise Differs(f"`{name}` has an attribute that no rule covers: {'; '.join(found[0].odd)}")
    return found[0]


# Constants


def home(unit, file, name):
    """The file that has the constant `name` of `file`: this one, or the one of its import."""
    if (file, name) in unit.taken:  # rule 4
        return unit.taken[file, name]
    path = unit.imports.get(file, {}).get(name)
    return path.split("::")[-1] if path else file


def literals(name, kind, ts):  # rule 3
    """A tuple or an array of literals as one token, with its type."""
    allowed = [*toks("()[],::"), word("f64"), word("from_bits")]
    odd = [t for t in ts if t[0] != "i" and t not in allowed]
    if odd or ts[0] not in CLOSE or end(ts, 0) != len(ts):
        raise Differs(f"the constant {name} is not a list of literals: {show(odd or ts)}")
    ts = [t for i, t in enumerate(ts) if t != P[","] or ts[i + 1] not in CLOSE.values()]
    return ("c", f"{show(kind)} = {show(ts)}")


WHOLE = {k: (1 << n) - 1 for k, n in (("u64", 64), ("u32", 32), ("i64", 63), ("i32", 31), ("usize", 32))}


class Value:
    """The value of a constant expression, with Rust's precedence for `+ - * /` and unary `-`."""

    def __init__(self, unit, file, seen=()):
        self.unit, self.file, self.seen, self.type = unit, file, seen, None

    def constant(self, name):
        if name in self.seen:
            raise Differs(f"the constant {name} uses itself")
        file = home(self.unit, self.file, name)
        ts = one(self.unit, file, "const", name).ts
        eq = find(ts, (P["="],), 0)
        if ts[2] == P[":"] and ts[3] in CLOSE:
            return literals(name, ts[3:eq], ts[eq + 1 : -1])
        type_ = show(ts[3:eq])
        kind = "f" if type_ in ("f64", "Real") else "i" if type_ in WHOLE else None
        if ts[2] != P[":"] or not kind:
            raise Differs(f"the type of the constant {name} is not known: {show(ts[:eq])}")
        inner = Value(self.unit, file, (*self.seen, name))
        inner.ts, inner.i, inner.type = ts[eq + 1 : -1], 0, type_
        v = inner.sum()
        if inner.i != len(inner.ts) or v[0] != kind:
            raise Differs(f"the constant {name} is not understood: {show(ts)}")
        if kind == "i" and v[1] > WHOLE[type_]:
            raise Differs(f"the constant {name} is not a {type_}")
        return v if kind == "f" else ("k", v[1], type_)

    def pair(self, name):
        """The two values of a constant `(f64, f64)`, or None for a constant of another type."""
        file = home(self.unit, self.file, name)
        ts = one(self.unit, file, "const", name).ts
        eq = find(ts, (P["="],), 0)
        if show(ts[3:eq]) not in ("( f64 , f64 )", "( Real , Real )"):
            return None
        if ts[eq + 1] != P["("] or end(ts, eq + 1) != len(ts) - 1:
            raise Differs(f"the constant {name} is not a pair: {show(ts)}")
        parts = split(ts[eq + 2 : -2], P[","])
        if parts[-1] == []:
            parts.pop()
        found = []
        for part in parts:
            inner = Value(self.unit, file, (*self.seen, name))
            inner.ts, inner.i, inner.type = part, 0, "f64"
            v = inner.sum()
            if inner.i != len(part) or v[0] != "f":
                raise Differs(f"the constant {name} is not understood: {show(ts)}")
            found.append(v)
        if len(found) != 2:
            raise Differs(f"the constant {name} does not have two values")
        return found

    def take(self, text):
        if not starts(self.ts, self.i, text):
            return False
        self.i += len(toks(text))
        return True

    def need(self, text):
        if not self.take(text):
            raise Differs(f"a constant is not understood at `{show(self.ts[self.i:self.i + 6])}`")

    def apply(self, op, a, b):
        if a[0] != b[0] or op == "/" and (a[0] == "i" or real(b[1]) == 0):
            raise Differs(f"a constant has `{op}` of values that do not agree")
        x, y = (a[1], b[1]) if a[0] == "i" else (real(a[1]), real(b[1]))
        v = {"+": lambda: x + y, "-": lambda: x - y, "*": lambda: x * y, "/": lambda: x / y}[op]()
        if a[0] == "i":
            if not 0 <= v < 1 << 64:
                raise Differs("a constant is not a u64")
            return ("i", v)
        return ("f", bits(v))

    def chain(self, ops, part):
        v = part()
        while self.i < len(self.ts) and self.ts[self.i] in [("p", o) for o in ops]:
            op = self.ts[self.i][1]
            self.i += 1
            v = self.apply(op, v, part())
        return v

    def sum(self):
        return self.chain("+-", lambda: self.chain("*/", self.atom))

    def atom(self):
        if self.take("-"):
            v = self.atom()
            if v[0] != "f":
                raise Differs("a constant is a negative integer")
            return ("f", v[1] ^ 1 << 63)
        for call in ("f64::from_bits(", "MaybeNan::new(", "("):
            if self.take(call):
                v = self.sum()
                self.need(")")
                if call.startswith("f64"):
                    if v[0] != "i":
                        raise Differs("`from_bits` has an argument that is not an integer")
                    return ("f", v[1])
                return v
        if self.take("f64::INFINITY"):
            return ("f", INFINITY)
        if self.take("f64::EPSILON"):
            return ("f", bits(2.0**-52))
        if self.i == len(self.ts):
            raise Differs("a constant has no end")
        t = self.ts[self.i]
        self.i += 1
        if t[0] == "id":
            v = self.constant(t[1])
            if v[0] == "k":
                if v[2] != self.type:
                    raise Differs(f"a constant of the type {self.type} uses {t[1]} of the type {v[2]}")
                return ("i", v[1])
            if v[0] == "f" and self.take(".to_bits()"):
                if self.type != "u64":
                    raise Differs("`to_bits` gives a constant that is not a u64")
                return ("i", v[1])
            return v
        if t[0] == "k" and t[2] == self.type:
            return ("i", t[1])
        if t[0] in "if":
            return t
        raise Differs(f"a constant is not understood at `{show([t])}`")


INFINITY = 0x7FF0 << 48
LIMITS = {"INFINITY": INFINITY, "NEG_INFINITY": INFINITY | 1 << 63, "MIN_POSITIVE": 1 << 52, "MAX": INFINITY - 1}
KEYWORDS = {word(k) for k in ("return", "if", "else", "in", "match", "let")}


def one_letter(unit, file, name):
    """Whether `name` has one letter and is a constant of the file."""
    if not re.fullmatch(r"[A-Z]", name):
        return False
    return any((x.kind, x.name) == ("const", name) for x in items(unit.text[file], file in unit.rattle))


def values(unit, file, ts, used):
    """Rules 2 and 3: each constant as its value, and each negative number as one token."""
    out = []
    for i, t in enumerate(ts):
        path = P["::"] in (ts[i - 1] if i else None, ts[i + 1] if i + 1 < len(ts) else None)
        named = t[0] == "id" and (re.fullmatch(r"[A-Z][A-Z0-9_]+", t[1]) or one_letter(unit, file, t[1]))
        if named and not path and t[1] not in unit.tables:
            used.add((home(unit, file, t[1]), t[1]))
            pair = Value(unit, file).pair(t[1])
            if pair:
                out += [P["("], pair[0], P[","], pair[1], P[")"]]
                continue
            t = Value(unit, file).constant(t[1])
        if t[0] == "id" and t[1] in LIMITS and out[-2:] == toks("f64::"):
            del out[-2:]
            t = ("f", LIMITS[t[1]])
        if t[0] == "f" and out and out[-1] == P["-"] and ts[i + 1 : i + 2] != [P["."]]:  # `-x.abs()` is `-(x.abs())`.
            before = out[-2] if len(out) > 1 else P["("]
            operand = before[0] in "ifk" or before[0] == "id" and before not in KEYWORDS
            if not operand and before not in (P[")"], P["]"]):
                out.pop()
                t = ("f", t[1] ^ 1 << 63)
        out.append(t)
    return out


# Functions


def type_parameters(name, ts):  # rule 18
    """The closure types of a Rattle function, each with its bound, and the function without their list."""
    depth, j = 0, 2
    while True:
        if j == len(ts) or ts[j] in (P["{"], ("p", ">>")):
            raise Differs(f"the type parameters of `{name}` are not understood")
        depth += {("p", "<"): 1, ("p", ">"): -1}.get(ts[j], 0)
        j += 1
        if not depth:
            break
    out = {}
    for part in split(ts[3 : j - 1], P[","]):
        k = end(part, 3) if starts(part, 1, ": Fn(") else 0
        if not k or part[0][0] != "id" or part[k : k + 1] != [P["->"]] or part[-2:] != toks("+ Drop") or part[0] in out:
            raise Differs(f"a type parameter of `{name}` is not a closure: {show(part)}")
        bound = part[2:-2]
        if ("p", "+") in bound:
            raise Differs(f"a type parameter of `{name}` has more than one bound: {show(part)}")
        out[part[0]] = bound
    return out, [*ts[:2], *ts[j:]]


PHASE = toks("<const P: bool>")
ITEMS = {word(k) for k in ("const", "static", "use", "fn", "struct", "enum", "union", "impl", "trait", "type", "mod", "extern", "macro_rules")}
RULED = {word(k) for k in ("at", "fma", "row", "dd")}  # The rules use these names.


class Function:
    def __init__(self, item, rattle):
        ts = item.ts
        closures, self.phase = {}, ts[2 : 2 + len(PHASE)] == PHASE
        if self.phase:  # rule 21
            ts = [*ts[:2], *ts[2 + len(PHASE) :]]
        if rattle and ts[2] == ("p", "<"):
            closures, ts = type_parameters(item.name, ts)
        if ts[:1] != [word("fn")] or ts[2] != P["("]:
            raise Differs(f"the head of `{item.name}` is not known: {show(ts[:6])}")
        j = end(ts, 2)
        self.name, self.params = item.name, []
        for part in split(ts[3 : j - 1], P[","]):
            if part in (toks("self"), toks("&self")) and not self.params:  # rule 16
                self.params.append((word("self"), part))
            elif part:
                if len(part) < 3 or part[0][0] != "id" or part[1] != P[":"]:
                    raise Differs(f"a parameter of `{item.name}` is not known: {show(part)}")
                self.params.append((part[0], part[2:]))
        k = find(ts, (P["{"],), j)
        while rattle and of_contract(ts, k):
            k = find(ts, (P["{"],), end(ts, k))
        head = ts[j:k]
        for clause in ("requires", "ensures"):
            if word(clause) in head:
                head = head[: head.index(word(clause))]
        if end(ts, k) != len(ts):
            raise Differs(f"text after the body of `{item.name}`")
        self.result, self.body = head, ts[k + 1 : -1]
        inner = [t for t in self.body if t in ITEMS]
        if inner:  # It can hide a constant or a function of the file.
            raise Differs(f"the body of `{item.name}` has an item: {show(inner[:1])}")
        for names in [[p for p, _ in self.params], *bindings(self.body)]:
            bound = [t for t in names if t in RULED and any(a == t and b in (P["("], P["::"]) for a, b in zip(self.body, self.body[1:]))]
            if bound:
                raise Differs(f"`{item.name}` gives another meaning to `{show(bound[:1])}`")
        for name, bound in closures.items():
            uses = [i for i, (_, t) in enumerate(self.params) if t == [name]]
            every = [*sum((t for _, t in self.params), []), *self.result, *self.body, *sum(closures.values(), [])]
            if len(uses) != 1 or every.count(name) != 1 or name in [p for p, _ in self.params]:
                raise Differs(f"`{name[1]}` of `{item.name}` must be the type of one parameter and no more")
            self.params[uses[0]] = (self.params[uses[0]][0], [word("impl"), *bound])


def scan(ts, rule):
    """`ts` with `rule` at each place; it gives (new tokens, place after the old ones) or None."""
    out, i = [], 0
    while i < len(ts):
        hit = rule(ts, i)
        if hit:
            out += hit[0]
            i = hit[1]
        else:
            out.append(ts[i])
            i += 1
    return out


def has_prefix(ts, i):
    """Whether `-`, `!`, `*` or `&` with one operand is before `i`: it binds more tightly than `as`."""
    if ts_at(ts, i - 1) not in (P["-"], P["&"], ("p", "!"), ("p", "*")):
        return False
    before = ts_at(ts, i - 2)
    operand = before and (before[0] in "ifk" or before[0] == "id" and before not in KEYWORDS or before in (P[")"], P["]"]))
    return not operand


def contains(ts, i):  # rule 5
    if ts[i] != P["("]:
        return None
    j = end(ts, i)
    parts = split(ts[i + 1 : j - 1], ("p", "..="))
    if len(parts) != 2 or not starts(ts, j, ".contains(&") or ts[j + 5 : j + 6] != [P[")"]]:
        return None
    (a, b), x, le = parts, ts[j + 4], ("p", "<=")
    negative = len(a) == 2 and a[0] == P["-"] and a[1][0] == "i"
    if len(a) != 1 and not negative or len(b) != 1 or x[0] != "id":
        return None
    return [P["("], *a, le, x, P["&&"], x, le, *b, P[")"]], j + 6


def then(ts, i):  # rule 6
    if ts[i] != P["("] or i and ts[i - 1] not in (P[";"], P["{"], P["}"]):
        return None
    j = end(ts, i)
    if not starts(ts, j, ".then(||"):
        return None
    k = end(ts, j + 2)
    body = ts[j + 4 : k - 1]
    if word("return") in body or ("p", "?") in body:  # They leave the closure in Rust, and the function in Rattle.
        return None
    return toks("if") + ts[i + 1 : j - 1] + toks("{ Some(") + body + toks(") } else { None }"), k


def then_some(ts, i):  # rule 7
    if ts[i] != P["("] or i and ts[i - 1] not in (P[";"], P["{"], P["}"]):
        return None
    j = end(ts, i)
    if not starts(ts, j, ".then_some(") or ts[j + 3][0] != "id" or ts[j + 4 : j + 5] != [P[")"]]:
        return None
    return toks("if") + ts[i + 1 : j - 1] + toks("{ Some(") + [ts[j + 3]] + toks(") } else { None }"), j + 5


def chains(ts, i):  # rule 8
    if ts[i] != word("if"):
        return None
    j = find(ts, (P["{"],), i)
    parts = split(ts[i + 1 : j], P["&&"])
    lets = [p[:1] == [word("let")] for p in parts]
    if len(parts) == 1 or not any(lets):
        return None
    k = end(ts, j)
    if ("p", "||") in ts[i:j] or ts[k : k + 1] == [word("else")]:
        raise Differs(f"a chain of `if let` has a form that no rule covers: {show(ts[i:j])}")
    heads = []  # Each `let` alone, and the conditions between two of them together
    for p, own in zip(parts, lets):
        if heads and not own and heads[-1][:1] != [word("let")]:
            heads[-1] += [P["&&"], *p]
        else:
            heads.append([*p])
    head = []
    for p in heads:
        head += [word("if"), *p, P["{"]]
    return head + ts[j + 1 : k - 1] + [P["}"]] * len(heads), k


def index(unit, ts, i):  # rule 20
    if not starts(ts, i, "at(&") or i and ts[i - 1] in (P["::"], P["."]) or ts_at(ts, i + 3) not in map(word, unit.tables):
        return None
    if not starts(ts, i + 4, ", FloatCast::cast(") or ts[i + 9][0] != "id" or not starts(ts, i + 10, "))"):
        return None
    return [*ts[i : i + 5], ts[i + 9], *toks("as usize)")], i + 12


def fused(ts, i):  # rule 11
    if ts[i] != word("fma") or ts[i + 1 : i + 2] != [P["("]] or i and ts[i - 1] in (P["::"], P["."]):
        return None
    j = end(ts, i + 1)
    a = split(ts[i + 2 : j - 1], P[","])
    if len(a) != 3 or len(a[0]) != 1:
        return None
    return a[0] + toks(".mul_add(") + a[1] + [P[","]] + a[2] + [P[")"]], j


def from_int(ts, i):  # rule 12
    if not starts(ts, i, "f64::from(") or has_prefix(ts, i):
        return None
    j = end(ts, i + 3)
    same = ts[j - 3 : j - 1] == toks("as u32") or j == i + 6 and is_i32(ts[:i], ts[i + 4])
    return ([*ts[i + 3 : j], *toks("as f64")], j) if same else None


def is_i32(ts, name):
    """True if the last `let` with `name` in its pattern is `let (m, name): (f64, i32) = ..`."""
    for k in reversed([k for k, t in enumerate(ts) if t == word("let")]):
        head = ts[k : find(ts, (P["="],), k)]
        if name in head:
            return len(head) > 2 and head == [*toks("let ("), head[2], P[","], name, *toks("): (f64, i32)")]
    return False


def from_dd(unit, file, ts, i):  # rule 19
    if ts[i] != word("dd") or ts[i + 1 : i + 2] != [P["::"]] or ts[i + 3 : i + 4] != [P["("]]:
        return None
    if unit.imports.get(file, {}).get("self") != "super::dd" or i and ts[i - 1] in (P["::"], P["."]):
        return None
    name = ts[i + 2][1]
    if unit.imports[file].get(name, "super::dd") != "super::dd" or any(x.name == name for x in items(unit.text[file], False)):
        raise Differs(f"`{file}.rs` has a `{name}` that is not the one of `dd`")
    return [ts[i + 2]], i + 3


def branch(ts, without_fma):  # rule 14
    a = toks(f"#[cfg({FMA})]")
    b = toks(f"#[cfg(not({FMA}))]")
    if ts[: len(a)] != a:
        raise Differs("a product does not start with its branch for an FMA")
    j = end(ts, len(a))
    if ts[j : j + len(b)] != b or end(ts, j + len(b)) != len(ts):
        raise Differs("a product has a form that no rule covers")
    return ts[j + len(b) + 1 : -1] if without_fma else ts[len(a) + 1 : j - 1]


def with_call(unit, f):  # rule 15
    if branch(f.body, False) != toks(f"two_prod_fma({', '.join(p[1] for p, _ in f.params)})"):
        raise Differs("the branch of `two_prod` for an FMA has a form that no rule covers")
    inner = Function(one(unit, "eft", "fn", "two_prod_fma"), False)
    if (inner.params, inner.result) != (f.params, f.result):
        raise Differs("`two_prod_fma` does not have the parameters and the result of `two_prod`")
    return inner.body


def calls(ts, i):
    """The place after a name, or the last bracket of a call, and its method calls, without a last `.to_bits()`."""
    if ts[i][0] != "id" and ts[i] != P[")"]:
        return i
    i += 1
    while ts[i : i + 1] == [P["."]] and ts[i + 2 : i + 3] == [P["("]] and not starts(ts, i, ".to_bits("):
        i = end(ts, i + 2)
    return i


def wrappers(ts, i):  # rule 1
    if any(starts(ts, i, f"{name}::new(f64::from_bits(") for name in ("MaybeNan", "Real")):
        j = end(ts, i + 3)
        if end(ts, i + 7) == j - 1:
            return ts[i + 4 : j - 1], j
    if starts(ts, i, "f64::from_bits("):
        j = i + 4
        if ts[j][0] == "id" and ts[j + 1 : j + 2] == [P["::"]] and ts[j + 3 : j + 4] == [P["("]]:
            j = calls(ts, end(ts, j + 3) - 1)
        elif ts[j] == P["("] and [t[0] for t in ts[j + 1 : j + 6]] == ["f", "p", "f", "p", "p"]:  # a constant pair
            k = end(ts, j)
            j = k + 2 if k == j + 5 and ts[j + 2] == P[","] and ts[k : k + 1] == [P["."]] and ts[k + 1] in (("i", 0), ("i", 1)) else j
        elif ts[j][0] == "id" and ts[j + 1 : j + 2] == [P["("]]:
            j = calls(ts, end(ts, j + 1) - 1)
        else:
            j = calls(ts, j)
        if starts(ts, j, ".to_bits())"):
            value = scan(ts[i + 4 : j], wrappers)
            return None if has_prefix(ts, i) and word("as") in value else (value, j + 5)
    if starts(ts, i, "return f64::from_bits(("):
        j = end(ts, i + 5)
        if starts(ts, j, ".to_bits());"):
            return [ts[i], *scan(ts[i + 6 : j - 1], wrappers)], j + 5
    if starts(ts, i, "Real::new((") and not has_prefix(ts, i) and starts(ts, end(ts, i + 4), "as f64)"):
        j = end(ts, i + 4)
        return [*scan(ts[i + 4 : j], wrappers), *toks("as f64")], j + 3
    if starts(ts, i, "Real::new(") and ts[i + 4][0] == "id" and ts[i + 5 : i + 6] == [P[")"]]:
        return [ts[i + 4]], i + 6
    if starts(ts, i, "MaybeNan::new("):
        j = end(ts, i + 3)
        value = ts[i + 4 : j - 1]
        if value == toks("f64::NAN") or len(value) == 1 and value[0][0] == "f":
            return value, j
    if ts[i] == word("Real") and ts[i + 1 : i + 2] != [P["::"]]:
        return [word("f64")], i + 1
    return None


def bindings(ts):
    """The parts of `ts` that can bind a name: after `let` and `for`, before `=>`, and between `|` and `|`."""
    bar = ("p", "|")
    for i, t in enumerate(ts):
        if t == word("let"):
            yield ts[i : find(ts, (P["="],), i)]
        elif t == word("for"):
            yield ts[i : find(ts, (word("in"),), i)]
        elif t == bar and bar in ts[i + 1 :] and ts_at(ts, i - 1) in (P["("], P[","], P["="]):
            yield ts[i : ts.index(bar, i + 1)]
        elif t == ("p", "=>"):
            j = i
            depth = 0
            while j and (depth or ts[j - 1] not in (P["{"], P[","])):
                j -= 1
                depth += (ts[j] in CLOSE.values()) - (ts[j] in CLOSE)
            yield ts[j:i]


def same_value(unit, f):  # rule 1, `let z = Real::new(x);`, in the first lines
    ts = f.body
    while ts[:1] == [word("let")] and starts(ts, 2, "= Real::new(") and starts(ts, 8, ");"):
        z, x, rest = ts[1], ts[7], ts[10:]
        if z[0] != "id" or x not in [p for p, _ in f.params]:
            raise Differs(f"`{show(ts[:10])}` is not understood")
        for names in bindings(rest):  # A second binding of either name can change its value.
            if {z, x} & set(names):
                raise Differs(f"`{f.name}` binds `{z[1]}` or `{x[1]}` again")
        near = [t for i, t in enumerate(rest) if ts_at(rest, i - 1) == P["."] or ts_at(rest, i + 1) in (P[":"], P["::"])]
        if z in near or z[1] in {n[1] for n in unit_fields(unit)}:
            raise Differs(f"`{z[1]}` of `{f.name}` is also the name of a field or a path")
        ts = [x if t == z else t for t in rest]
    return ts


def has_words(unit, name):
    """Whether the entries of the Rust table are lists of `u64`, not pairs of `f64`."""
    return word("u64") in one(unit, unit.table_files[0], "const", name).ts[:7]


def rows(unit, ts):  # rule 9
    out, waiting = [], []
    for line in split(ts, P[";"]):
        k = end(line, 1) if line[:2] == [word("let"), P["["]] else 0
        if k and starts(line, k, "=") and line[k + 1 : k + 2] and line[k + 1] in map(word, unit.tables):
            names = split(line[2 : k - 1], P[","])
            if len(names) not in (2, 3, 4) or any(len(n) != 1 for n in names) or end(line, k + 2) != len(line):
                raise Differs(f"a table entry is not understood: {show(line)}")
            waiting.append(line[2 : k - 1])
            entry = [*toks("at(&"), line[k + 1], P[","], *line[k + 3 : -1], P[")"]]
            if not has_words(unit, line[k + 1][1]):
                line = [*toks("let ("), *line[2 : k - 1], *toks(") ="), *entry]
            else:
                line = [*line[: k + 1], *entry, *toks(".map(f64::from_bits)")]
        elif waiting:
            names = waiting.pop(0)
            want = [*toks("let ("), *names, *toks(") = row("), *names, P[")"]]
            if line != want:
                raise Differs(f"`{show(want)}` is missing before `{show(line)}`")
            continue
        out.append(line)
    if waiting:
        raise Differs("a table entry has no `row`")
    joined = out[0]
    for line in out[1:]:
        joined = [*joined, P[";"], *line]
    return joined


def single(unit, ts, i):  # rule 10
    if ts[i] not in map(word, unit.tables) or ts[i + 1 : i + 2] != [P["["]]:
        return None
    if one(unit, unit.table_files[1], "const", ts[i][1]).ts[2:6] != toks(": &[u64"):
        return None
    j = end(ts, i + 1)
    return [*toks("at(&"), ts[i], P[","], *ts[i + 2 : j - 1], P[")"]], j


def ts_at(ts, i):
    return ts[i] if 0 <= i < len(ts) else None


def unit_fields(unit):
    """The names of all fields: `T { a }` names the field `a` and the variable `a`."""
    return {x[0] for (file, name) in unit.structs for x in fields(unit, file, name)}


def rust_function(unit, file, name, params, phase, used):
    f = Function(one(unit, file, "fn", name), False)
    if f.phase != phase:
        raise Differs("only one of the two texts has `<const P: bool>`")
    body = f.body
    if name == "two_prod_err" or name == "two_prod" and unit.without_fma:
        body = branch(body, unit.without_fma)
    elif name == "two_prod":
        body = with_call(unit, f)
    if P["#"] in body:
        raise Differs("a statement has an attribute, which no rule covers")
    body = values(unit, file, body, used)
    for rule in (contains, then, then_some, chains, fused, from_int, functools.partial(from_dd, unit, file)):
        body = scan(body, rule)
    if len(f.params) != len(params):
        raise Differs("the number of parameters is not the same")
    names = {}
    for (mine, _), theirs in zip(f.params, params):  # rule 13
        if mine != theirs:
            other = [t for i, t in enumerate(body) if ts_at(body, i - 1) == P["."] or ts_at(body, i + 1) in (P[":"], P["::"])]
            if theirs in body or theirs in [p for p, _ in f.params] or mine in other or mine in unit_fields(unit):
                raise Differs(f"the parameter `{mine[1]}` cannot become `{theirs[1]}`")
            names[mine] = theirs
    types = [values(unit, file, t, used) for _, t in f.params]
    return types, values(unit, file, f.result, used), [names.get(t, t) for t in body]


def rattle_function(unit, file, name, used):
    f = Function(one(unit, file, "fn", name), True)
    body = scan(rows(unit, same_value(unit, f)), functools.partial(single, unit))
    body = scan(scan(values(unit, file, body, used), wrappers), functools.partial(index, unit))
    types = [scan(values(unit, file, t, used), wrappers) for _, t in f.params]
    return f.phase, [p for p, _ in f.params], types, scan(values(unit, file, f.result, used), wrappers), body


def equal(what, rust, rattle):
    for i in range(max(len(rust), len(rattle))):
        if rust[i : i + 1] != rattle[i : i + 1]:
            at = max(i - 6, 0)
            raise Differs(
                f"{what}\n    Rust:   {show(rust[at:i + 8])}\n    Rattle: {show(rattle[at:i + 8])}"
            )


# Tables


def table(unit, file, name, rattle):
    """The entries: one, two, three or four bit patterns, or, in Rust, two, three or four `f64`."""
    ts = one(unit, file, "const", name).ts
    eq = find(ts, (P["="],), 0)
    amp = "&" if rattle else ""
    size = ts[eq - 2]
    forms = {f"[u64; {n}]": (n, "[" + ", ".join(["{}"] * n) + "]") for n in (2, 3, 4)}
    forms["u64"] = (1, "{}")
    if not rattle:
        for n in (2, 3, 4):
            forms[f"({', '.join(['f64'] * n)})"] = (n, "(" + ", ".join(["f64::from_bits({})"] * n) + ")")
    fits = [form for kind, form in forms.items() if ts[2:eq] == toks(f": {amp}[{kind}; {size[1]}]")]
    if size[0] != "i" or not fits:
        raise Differs(f"the type of {name} is not known: {show(ts[:eq])}")
    (count, text), amp = fits[0], toks(amp)
    head, ts = ts[eq + 1 : eq + 1 + len(amp)], ts[eq + 1 + len(amp) : -1]
    if head != amp or ts[:1] != [P["["]] or end(ts, 0) != len(ts):
        raise Differs(f"{name} is not a list")
    lines = split(ts[1:-1], P[","])
    if lines[-1] == []:
        lines.pop()
    out = []
    for line in lines:
        numbers = [t[1] for t in line if t[0] == "i"]
        if len(numbers) != count or line != toks(text.format(*numbers)):
            raise Differs(f"{name}, entry {len(out)}: not {count} bit patterns: {show(line)}")
        out.append(tuple(numbers))
    if len(out) != size[1]:
        raise Differs(f"{name} has {len(out)} entries and its type says {size[1]}")
    return out


# The meaning of the names


def module(path):
    """The name of the module that a file is, in Rust or in Rattle."""
    crate, rest = re.fullmatch(r"(?:crates/scx-num|proofs/(\w+))/src/(.*)\.r[st]", path).groups()
    parts = [x for x in rest.split("/") if x not in ("lib", "mod")]
    return "::".join([crate or "crate", *parts])


def linked():
    """The pairs of items that the units compare: the full name in Rust, and the one in Rattle."""
    out = set()
    for u in UNITS:
        pairs = [(f, r, n) for (r, n), f in (*u.functions.items(), *u.structs.items())]
        pairs += [(f, r, n) for f, n in u.fixed for r in u.rattle if f in u.rust and (r, n) in u.fixed]
        out |= {(f"{module(u.rust[f])}::{n}", f"{module(u.rattle[r])}::{n}") for f, r, n in pairs}
    return frozenset(out)


LINKED = linked()


def links(proofs):
    """`fmath_links` proves that `fmath_split`, the code for wasm32, has the contract of each copy of
    `two_prod_err` and `two_prod`. Its functions must have the same contracts as the copies."""
    bodies = {
        "two_prod_err": ("    a.mul_add(b, -p)\n", "fmath_split::two_prod_err(a, b, p)"),
        "two_prod": ("    let p = a * b;\n    let e = a.mul_add(b, -p);\n    (p, e)\n", "fmath_split::two_prod(a, b)"),
    }
    want = {}
    for path in sorted(proofs.glob("*/src/**/*.rt")):
        crate, text = path.relative_to(proofs).parts[0], path.read_text()
        if crate in ("fmath_split", "fmath_links"):
            continue
        for f in re.findall(r"\bfn\s+(two_prod_err|two_prod)\b", text):
            own, split = bodies[f]
            found, name = re.findall(rf"\bfn {f}(\(.*?\n){{\n(.*?)}}\n", text, re.S), crate.removeprefix("fmath_")
            if len(found) != 1 or found[0][1] != own or name in want:
                raise Differs(f"the copy of `{f}` in {crate} has a form that no rule covers")
            want[name] = f"{found[0][0].replace('specs.', f'specs.{name}.')}{{\n    {split}\n}}\n"
    text = (proofs / "fmath_links/src/lib.rt").read_text()
    got = dict(re.findall(r"^pub fn (\w+)(\(.*?^}\n)", text, re.M | re.S))
    names = (proofs / "fmath_links/specs/Lib.antt").read_text().splitlines()
    for name in sorted(want.keys() | got.keys()):
        if want.get(name) != got.get(name):
            raise Differs(f"`{name}` of fmath_links does not have the contract of the copy in fmath_{name}")
        if f"pub use Rattle.fmath_{name}.specs as {name}" not in names:
            raise Differs(f"`specs.{name}` of fmath_links is not the specs of fmath_{name}")
    return len(want)


@functools.lru_cache(maxsize=64)
def scope(text, path, rattle):
    """The items of a file and its imports: the name, and then the full name of what it is. Modules are apart."""
    here, found, modules = module(path), {}, {}

    def add(where, name, what):
        if name in where:
            raise Differs(f"`{path}` gives the name `{name}` two times")
        where[name] = what

    every = items(text, rattle)
    for x in every:
        if not isinstance(x.name, str):
            raise Differs(f"`{path}` has an item with no name: {show(x.ts[:6])}")
        if x.name == "!":
            raise Differs(f"`{path}` has a macro in place of an item: {show(x.ts[:6])}")
        if x.kind == "trait" or x.kind == "impl" and word("for") in x.ts:  # Its method can hide one with `&self`.
            raise Differs(f"`{path}` has a trait, which no rule covers: {show(x.ts[:6])}")
        if x.kind == "mod":
            add(modules, x.name, f"{here}::{x.name}")
        elif x.kind not in ("use", "impl") and "::" not in x.name:
            add(found, x.name, f"{here}::{x.name}")
    for x in every:
        if x.kind != "use":
            continue
        ts = x.ts[1:-1]
        if x.odd:
            raise Differs(f"`{path}` has an import with an attribute: {show(x.ts)}")
        if not ts:
            raise Differs(f"`{path}` has an empty import")
        if ts[-1] == P["}"]:
            j = find(ts, (P["{"],), 0)
            start, parts = ts[: j - 1], [n for n in split(ts[j + 1 : -1], P[","]) if n]
        else:
            j = next((k for k in range(len(ts) - 1, 0, -1) if ts[k] == P["::"]), -1)
            start, parts = ts[: max(j, 0)], [ts[j + 1 :]]
        names = [n[1] for n in start if n[0] == "id"]
        if names[:1] == ["super"]:
            names[:1] = here.split("::")[:-1]
        elif names[:1] and names[0] in modules:
            names[:1] = modules[names[0]].split("::")
        for n in parts:
            if len(n) == 3 and n[1] == word("as"):
                name, what = n[2][1], [*names, n[0][1]]
            elif n == [word("self")]:
                name, what = names[-1], names
            elif len(n) == 1 and n[0][0] == "id":
                name, what = n[0][1], [*names, n[0][1]]
            else:
                raise Differs(f"`{path}` has an import that is not understood: {show(x.ts)}")
            add(found, name, "::".join(what))
    return found, modules


BUILT_IN = {"Some", "None", "Option", "Self", "Fn", "core", "bool", *SUFFIX}


def meaning(unit, file, ts, phase=False):
    """Each name in `ts` that is an item or an import: the name as the other text has it, and the full name."""
    rattle = file in unit.rattle
    path = (unit.rattle if rattle else unit.rust)[file]
    found, modules = scope(unit.text[file], path, rattle)
    hidden = BUILT_IN & {*found, *modules}
    if hidden:
        raise Differs(f"`{path}` gives another meaning to {', '.join(sorted(hidden))}")
    if phase and "P" in {*found, *modules}:  # rule 21
        raise Differs(f"`{path}` has an item with the name `P`")
    out = {}
    for i, t in enumerate(ts):
        if t[0] != "id":
            continue
        if ts_at(ts, i + 1) == ("p", "!") and t not in KEYWORDS:
            raise Differs(f"the macro `{t[1]}!` has no rule")
        if ts_at(ts, i - 1) in (P["."], P["::"]):
            continue
        names, j = [t[1]], i + 1
        while ts_at(ts, j) == P["::"] and ts_at(ts, j + 1) and ts[j + 1][0] == "id":
            names.append(ts[j + 1][1])
            j += 2
        if names[0] in ("crate", "super", "self") and len(names) > 1:
            raise Differs(f"the path `{'::'.join(names)}` has no rule")
        start = modules.get(names[0]) if len(names) > 1 else None
        start = start or found.get(names[0])
        if not start:
            continue
        own = names[0] == "dd" and unit.imports.get(file, {}).get("self") == "super::dd"  # rule 19
        key = "::".join(names[own:])
        what = "::".join([start, *names[1:]])
        if out.setdefault(key, what) != what:
            raise Differs(f"`{key}` is {out[key]} and also {what}")
    return out


def same_meaning(unit, file, name, used):
    """The names in a function mean the same in the two files."""
    rust_file = unit.functions[file, name]
    a, item = one(unit, rust_file, "fn", name).ts[2:], one(unit, file, "fn", name)
    if not item.total:
        raise Differs("the Rattle function is not `#[total]`, so its proof does not say that it ends")
    b = Function(item, True)
    a = meaning(unit, rust_file, a, b.phase)
    b = meaning(unit, file, [*sum((x for _, x in b.params), []), *b.result, *b.body], b.phase)
    values_ = {f"{module({**unit.rust, **unit.rattle, **unit.others}[f])}::{n}" for f, n in used}
    values_ |= {f"{module({**unit.rust, **unit.rattle}[f])}::{n}" for f in unit.table_files for n in unit.tables}
    here = module(unit.rattle[file])
    for n in sorted({*a, *b}):
        x, y = a.get(n), b.get(n)
        if x in values_ and (y in values_ or not y) or not x and y in values_:
            continue  # The comparison has their values.
        if (x, y) in LINKED or x == y and x.startswith("core::"):
            continue
        if y and (file, n) in unit.fixed and y == f"{here}::{n}":
            if not x or x.startswith(module(unit.rust[rust_file]) + "::") or n in unit.imports.get(rust_file, {}):
                continue  # `row`, or a function that stands for the Rust one.
        if not y and any(x == f"{module(unit.rust[f])}::{n}" for f, m in unit.fixed if m == n and f in unit.rust):
            continue  # `at` and `fma`.
        if not x and y.removesuffix("::new") in ("core::num::MaybeNan", f"{here}::Real"):
            continue
        if not x and (n, y) == ("FloatCast::cast", "core::num::casts::FloatCast::cast"):
            continue  # Rule 20 has the only form that is possible.
        if not y and name in ("two_prod", "two_prod_err"):
            continue  # Rules 14 and 15 have the only names that are possible.
        raise Differs(f"`{n}` is {x or 'nothing'} in Rust and {y or 'nothing'} in Rattle, and no unit compares the two")


def fixed_meaning(unit, file, name):
    """Each name in a Rust function whose text is fixed is one of the compared items, the fixed ones, or those of `imports`."""
    for n, what in meaning(unit, file, one(unit, file, "fn", name).ts[2:]).items():
        known = {x for x, _ in LINKED} | {f"{module(unit.rust[f])}::{m}" for f, m in unit.fixed if f in unit.rust}
        if what not in known and what not in {f"{module_path(unit, file, p)}::{m}" for m, p in unit.imports.get(file, {}).items()}:
            raise Differs(f"`{n}` is {what}, which no unit compares")


def module_path(unit, file, path):
    here = module(unit.rust[file]).split("::")
    parts = path.split("::")
    return "::".join([*here[:-1], *parts[1:]] if parts[0] == "super" else parts)


def modules_of(rust, scx=ROOT):
    """The modules of the Rust files are the files with their names."""
    wanted = {module(x) for x in rust}
    for path in ("crates/scx-num/src/lib.rs", f"{FMATH}/mod.rs"):
        here, found = module(path), []
        for x in items((scx / path).read_bytes().decode(), False):
            full = f"{here}::{x.name}"
            if full not in wanted:
                continue
            if x.kind == "mod":
                if set(x.odd) - {"rustfmt :: skip"} or x.ts[2:] != [P[";"]]:
                    raise Differs(f"`mod {x.name}` in `{path}` does not take the file with its name")
                found.append(full)
        missing = {w for w in wanted if w.rsplit("::", 1)[0] == here and w != here} - set(found)
        if missing or len(found) != len(set(found)):
            raise Differs(f"`{path}` must have one `mod` for each of {', '.join(sorted(missing or found))}")


# The comparison


def imports(unit, file):
    found, wanted = {}, unit.imports[file]
    for item in items(unit.text[file], False):
        if item.kind == "use":
            if item.odd:
                raise Differs(f"`{file}.rs` has an import with the attribute {'; '.join(item.odd)}")
            ts = item.ts[1:-1]
            if ts[-1] == P["}"]:
                j = find(ts, (P["{"],), 0)
                path, names = show(ts[: j - 1]), split(ts[j + 1 : -1], P[","])
            else:
                path, names = show(ts[:-2]), [ts[-1:]]
            for n in names:
                if len(n) != 1 or n[0][0] != "id":
                    if n:
                        raise Differs(f"`{file}.rs` has an import that no rule covers: {show(item.ts)}")
                    continue
                if n[0][1] in found:
                    raise Differs(f"`{file}.rs` imports `{n[0][1]}` two times")
                found[n[0][1]] = path.replace(" ", "")
        elif item.name in wanted or item.kind in ("macro_rules", "extern"):
            raise Differs(f"`{file}.rs` has an item that no rule covers: {item.kind} {item.name}")
    known = {(n, p) for u in UNITS for f, names in u.imports.items() if u.rust[f] == unit.rust[file] for n, p in names.items()}
    known |= set(unit.known.get(file, {}).items())
    for name, path in found.items():
        if (name, path) not in known:  # It can be a trait, whose methods can hide those with `&self`.
            raise Differs(f"`{file}.rs` takes `{name}` from {path}, which no unit has in `imports`")
    for name, path in wanted.items():
        if found.get(name) != path:
            raise Differs(f"`{file}.rs` takes `{name}` from {found.get(name)}, not from {path}")


def fields(unit, file, name):  # rule 17
    """The fields of a `struct`, without the `ghost` ones of Rattle."""
    found = [x for x in items(unit.text[file], file in unit.rattle) if (x.kind, x.name) == ("struct", name)]
    if len(found) != 1 or found[0].odd not in (["derive ( Clone , Copy )"], ["derive ( Clone , Copy , Debug )"]):
        raise Differs(f"`struct {name}` must be there one time, with `Clone` and `Copy` and no other attribute")
    ts = found[0].ts
    if ts[2:3] != [P["{"]]:
        raise Differs(f"`struct {name}` has no list of fields")
    parts = [x for x in split(ts[3:-1], P[","]) if x]
    if file not in unit.rattle:
        return parts
    return [scan(x, wrappers) for x in parts if x[0] != word("ghost")]


def compare(unit):
    """Raises [`Differs`] with all differences; else gives the constants that the functions use."""
    errors, used = [], set()

    def check(what, f):
        try:
            f()
        except Differs as e:
            errors.append(f"{what}: {e}")

    def fixed(file, name, text):
        item = one(unit, file, "fn", name)
        ts = item.ts
        if file in unit.rattle:
            f = Function(item, True)
            j = end(ts, 2)
            ts = ts[:j] + f.result + [P["{"], *f.body, P["}"]]
        equal("the text must be the one in `units.py`", ts, toks(text))
        if file in unit.rust:
            fixed_meaning(unit, file, name)

    def function(file, name):
        phase, params, types, result, body = rattle_function(unit, file, name, used)
        r_types, r_result, r_body = rust_function(unit, unit.functions[file, name], name, params, phase, used)
        equal("the types of the parameters are not the same", sum(r_types, []), sum(types, []))
        equal("the types of the results are not the same", r_result, result)
        equal("the bodies are not the same", r_body, body)
        same_meaning(unit, file, name, used)

    def struct_(file, name):
        rust, rattle = (
            values(unit, f, sum(([*x, P[","]] for x in fields(unit, f, name)), []), used) for f in (unit.structs[file, name], file)
        )
        equal("the fields are not the same", rust, rattle)

    def lists(name):
        rust, rattle = unit.table_files
        a, b = table(unit, rust, name, False), table(unit, rattle, name, True)
        if len(a) != len(b):
            raise Differs(f"{len(a)} entries in Rust and {len(b)} in Rattle")
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                raise Differs(f"entry {i}: Rust {', '.join(map(hex, x))}; Rattle {', '.join(map(hex, y))}")

    def whole(file):  # Nothing in a Rattle text may be without a check.
        known = {"fn": {n for f, n in (*unit.functions, *unit.fixed) if f == file}}
        known["const"] = {n for f, n in used if f == file}
        if file in unit.table_files:
            known["const"] |= set(unit.tables)
        known["struct"] = {n for f, n in unit.structs if f == file}
        head = []
        for x in items(unit.text[file], True):
            if x.kind in known:
                if x.name not in known[x.kind]:
                    raise Differs(f"`{x.kind} {x.name}` is not compared with anything")
            else:
                if x.odd:
                    raise Differs(f"`{x.kind} {x.name}` has an attribute that no rule covers: {'; '.join(x.odd)}")
                head += x.ts
        equal("the head of the file must be the one in `units.py`", head, toks(unit.heads[file]))

    for file in unit.imports:
        check(f"the imports of {file}", lambda: imports(unit, file))
    for (file, name), text in unit.fixed.items():
        check(f"{name} ({file})", lambda: fixed(file, name, text))
    for file, name in unit.functions:
        check(f"{name} ({unit.functions[file, name]})", lambda: function(file, name))
    for file, name in unit.structs:
        check(f"{name} ({unit.structs[file, name]})", lambda: struct_(file, name))
    for name in unit.tables:
        check(name, lambda: lists(name))
    if not errors and not unit.part:
        for file in unit.rattle:
            check(unit.rattle[file], lambda: whole(file))
    if errors:
        raise Differs("\n".join(errors))
    return used


# The self-test

SWAP = {"+": "-", "-": "+", "*": "/", "/": "*", "<": "<=", "<=": "<", ">": ">=", ">=": ">", "&&": "||", "&": "|", ">>": "<<", "<<": ">>", "..=": ".."}


def changes(unit, used):
    """Each compared token in turn: taken out, and put in another form."""
    places = [(f, "fn", n) for (_, n), f in unit.functions.items()]
    places += [(f, "fn", n) for f, n in (*unit.functions, *unit.fixed)]
    if ("lib", "two_prod") in unit.functions and not unit.without_fma:
        places.append(("eft", "fn", "two_prod_fma"))
    places += [(f, "const", n) for f, n in sorted(used)]
    places += [(f, "const", n) for f in unit.table_files for n in unit.tables]
    places += [(f, "struct", n) for (_, n), f in unit.structs.items()]
    places += [(f, "struct", n) for f, n in unit.structs]
    for file, kind, name in places:
        text = unit.text[file]
        ts, at = lex(text)
        item = next(x for x in items(text, file in unit.rattle or file in unit.others) if (x.kind, x.name) == (kind, name))
        lo, hi = item.span
        skip = set()
        i = lo
        other = "#[cfg(any" if unit.without_fma else "#[cfg(not"
        while i < hi:  # Contracts, and the branch that the unit does not take, are not compared.
            if file in unit.rattle and ts[i] in CONTRACT and (start := next((k for k in (i + 1, i + 2) if of_contract(ts, k)), 0)):
                j = end(list(ts), start)
                skip |= set(range(i, j))
                i = j
            elif file in unit.rattle and ts[i] == word("ghost") and ts[i + 3] == P["{"]:
                j = end(list(ts), i + 3)
                skip |= set(range(i + 1, j))
                i = j
            elif name in ("two_prod_err", "two_prod") and starts(list(ts[i:i + 5]), 0, other):
                j = end(list(ts), end(list(ts), i + 1))
                skip |= set(range(end(list(ts), i + 1) + 1, j - 1))
                i = j
            else:
                i += 1
        for i in range(lo, hi):
            last = {"const": (P["]"], P[")"]), "struct": (P["}"],)}.get(kind, ())
            last_comma = ts[i] == P[","] and ts[i + 1] in last  # It has no effect.
            if i in skip or last_comma:
                continue
            a, b = at[i]
            kind_, value = ts[i][:2]
            new = [""]
            if kind_ == "id":
                new.append("other")
            elif kind_ == "i":
                new.append(str(value + 1))
            elif kind_ == "k":
                new += [f"{value + 1}{ts[i][2]}", f"{value}{'i32' if ts[i][2] != 'i32' else 'u64'}"]
            elif kind_ == "f":
                new.append(repr(real(value + 1)))
            elif value in SWAP:
                new.append(SWAP[value])
            for n in new:
                line = text.count("\n", 0, a) + 1
                yield file, f"{file}:{line}: `{text[a:b]}` -> `{n}`", text[:a] + " " + n + " " + text[b:]


def refused(unit, change):
    file, what, text = change
    try:
        compare(unit.changed(file, text))
    except Differs:
        return None
    return what


def self_test(unit):
    every = changes(unit, compare(unit))
    with multiprocessing.Pool(min(8, len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1)) as pool:
        got = list(pool.imap(functools.partial(refused, unit), every, chunksize=50))
    count, kept = len(got), [what for what in got if what]
    print(f"self-test of {unit.name}: {count} changes, {count - len(kept)} refused")
    for k in kept:
        print(f"  NOT refused: {k}")
    return not kept


def main():
    ap = argparse.ArgumentParser(description="Compares functions of fmath with their proved copies in Rattle.")
    ap.add_argument("--self-test", nargs="*", metavar="UNIT", help="change each compared token and look for a refusal")
    ap.add_argument("--scx", type=pathlib.Path, default=ROOT, metavar="DIR", help="an SCX checkout")
    ap.add_argument("--part", choices=sorted(PARTS), help="compare only the functions that one SCX change brings")
    a = ap.parse_args()
    try:
        units = [u.load(a.scx) for u in (PARTS[a.part] if a.part else UNITS)]
    except OSError as e:
        print(f"compare: {e}", file=sys.stderr)
        return 2
    unknown = set(a.self_test or ()) - {u.name for u in units}
    if unknown:
        ap.error(f"no unit {', '.join(sorted(unknown))}")
    good = True
    try:
        modules_of({p for u in units for p in u.rust.values()}, a.scx)
    except Differs as e:
        print(f"the modules of the Rust files:\n{e}")
        good = False
    try:
        count = links(ROOT / "proofs")
        print(f"links: the contracts of {count} copies of `two_prod_err` and `two_prod` agree.")
    except (Differs, OSError) as e:
        print(f"links: the contracts do not agree:\n{e}")
        good = False
    for u in units:
        try:
            used = compare(u)
        except Differs as e:
            print(f"{u.name}: the Rust and the Rattle text do not agree:\n{e}")
            good = False
            continue
        constants = len({n for f, n in used if f in u.rust})
        print(f"{u.name}: the texts agree: {len(u.functions)} functions, {constants} constants, {len(u.tables)} tables.")
    if not good:
        return 1
    print("Not proved:")
    for n in (n for u in units for n in u.not_proved):
        print(f"  - {n}")
    if a.self_test is None:
        return 0
    return 0 if all([self_test(u) for u in units if not a.self_test or u.name in a.self_test]) else 1


if __name__ == "__main__":
    sys.exit(main())
