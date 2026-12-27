# Written for solidcorex. Apache-2.0.
"""Expand the table `cert/owed.rs` as the macros of `cert.rs` do.

    python3 proofs/cert/owed_table.py --scx CHECKOUT           write the files
    python3 proofs/cert/owed_table.py --scx CHECKOUT --check   compare them with the table

The files are `src/owed.rt` (the enums and their maps), `specs/Table.antt` (the table as functions) and
`proofs/Table.antt` (the laws that need one case for each kind).
"""
import argparse
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
TABLE = "crates/scx-num/src/cert/owed.rs"
LINE = re.compile(
    r'    (?P<name>[A-Z]\w*) = (?P<code>\d+), "(?P<word>[^"\\]*)", "(?P<pin>[^"\\]*)",'
    r" (?P<cls>pending|decision|bound)(?:\((?P<how>in_place|rerun)\))?;"
)


def read(path):
    """The rows of the table. A line that is no row, no comment and no frame is an error."""
    rows, inside = [], False
    for line in path.read_text().splitlines():
        if line.startswith("//") or not line.strip():
            continue
        if line == "owed_kinds! {" and not inside:
            inside = True
        elif line == "}" and inside:
            inside = False
        else:
            row = inside and LINE.fullmatch(line)
            if not row or (row["cls"] == "bound") != bool(row["how"]):
                sys.exit(f"owed_table.py: no rule reads this line: {line}")
            rows.append(row.groupdict() | {"code": int(row["code"])})
    return rows


def matched(rows, value, on="self", indent=8):
    pad = " " * indent
    arms = "".join(f"{pad}    Self::{r['name']} => {value(r)},\n" for r in rows)
    return f"{pad}match {on} {{\n{arms}{pad}}}\n"


def enum(name, rows):
    body = "".join(f"    {r['name']},\n" for r in rows)
    return f"#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]\n#[total]\npub enum {name} {{\n{body}}}\n\n"


def every(rows):
    return f"    pub const ALL: [Self; {len(rows)}] = [\n" + "".join(f"        Self::{r['name']},\n" for r in rows) + "    ];\n"


def fn(head, clauses, body):
    ends = "".join(f"        ensures {{ {c} }}\n" for c in clauses)
    return f"\n    #[total]\n    pub const fn {head}\n{ends}    {{\n{body}    }}\n"


def site(r):
    return {
        "pending": "None",
        "bound": f"Some(Site::Bound(BoundSite::{r['name']}))",
        "decision": f"Some(Site::Decision(DecisionSite::{r['name']}))",
    }[r["cls"]]


def bit(b):
    return "true" if b else "false"


def rattle(rows):
    bounds = [r for r in rows if r["cls"] == "bound"]
    decisions = [r for r in rows if r["cls"] == "decision"]
    out = "//! `Owed` and its sites. `owed_table.py` writes this file from `cert/owed.rs`: do not change it.\n\n"
    out += "use crate::fork::Site;\n\n"
    out += enum("Owed", rows) + "impl Owed {\n" + every(rows)
    out += fn("name(self) -> &'static str", ["result.now ≡ specs.name self"], matched(rows, lambda r: f'"{r["name"]}"'))
    out += fn("pin_method(self) -> &'static str", ["result.now ≡ specs.pin_method self"], matched(rows, lambda r: f'"{r["pin"]}"'))
    out += fn("record_code(self) -> u8", ["result ≡ specs.code self"], matched(rows, lambda r: r["code"]))
    out += fn("record_word(self) -> &'static str", ["result.now ≡ specs.word self"], matched(rows, lambda r: f'"{r["word"]}"'))
    arms = "".join(f"            {r['code']} => return Some(Self::{r['name']}),\n" for r in rows)
    out += fn("from_record_code(code: u8) -> Option<Self>", ["result ≡ specs.from_code code"],
              f"        match code {{\n{arms}            _ => return None,\n        }}\n")
    arms = "".join(f'            "{r["word"]}" => return Some(Self::{r["name"]}),\n' for r in rows)
    out += fn("from_record_word(word: &str) -> Option<Self>", ["result ≡ specs.from_word word.now"],
              f"        match word {{\n{arms}            _ => return None,\n        }}\n").replace("const fn from_record_word", "fn from_record_word")
    out += fn("pending(self) -> bool", ["result ≡ specs.pending self"], matched(rows, lambda r: bit(r["cls"] == "pending")))
    out += fn("site(self) -> Option<Site>", ["result ≡ specs.site self"], matched(rows, site))
    out += "}\n\n"
    out += enum("BoundSite", bounds) + "impl BoundSite {\n" + every(bounds)
    out += fn("owed(self) -> Owed", ["result ≡ specs.bound_owed self"], matched(bounds, lambda r: f"Owed::{r['name']}"))
    out += fn("in_place(self) -> bool", ["result ≡ specs.in_place self"], matched(bounds, lambda r: bit(r["how"] == "in_place")))
    out += "}\n\n"
    out += enum("DecisionSite", decisions) + "impl DecisionSite {\n" + every(decisions)
    out += fn("owed(self) -> Owed", ["result ≡ specs.decision_owed self"], matched(decisions, lambda r: f"Owed::{r['name']}"))
    out += "}\n"
    return out


def table(name, source, target, rows, value, rest=None):
    lines = "".join(f"{name} {source}.{r['name']} = {value(r)}\n" for r in rows)
    return f"abbrev pub {name} : {source} → {target}\n{lines}"


def text(word):
    return " ∷ ".join([*map(str, word.encode()), "[]"])


def listing(name, source, rows):
    items = "".join(f"    {source}.{r['name']} ∷\n" for r in rows)
    return f"abbrev pub {name} : List {source}\n{name} =\n{items}    []\n"


def specs(rows):
    bounds = [r for r in rows if r["cls"] == "bound"]
    decisions = [r for r in rows if r["cls"] == "decision"]
    sites = {
        "pending": lambda r: "None",
        "bound": lambda r: f"Some (fork-Site.Bound owed-BoundSite.{r['name']})",
        "decision": lambda r: f"Some (fork-Site.Decision owed-DecisionSite.{r['name']})",
    }
    out = """-- The table `cert/owed.rs` as functions. `owed_table.py` writes this file: do not change it.
from Prim.Native.Nat use ℕ
from Rattle.cert.types use fork-Site, owed-BoundSite, owed-DecisionSite, owed-Owed
from RattleGenerated.Prelude use None, Option, Some
from std.Bool use Bool, false, true
from std.List use List, [], ◌∷◌

"""
    parts = [
        table("code", "owed-Owed", "ℕ", rows, lambda r: r["code"]),
        "-- The place in `Owed::ALL`, which is also the number of the variant.\n"
        + table("place", "owed-Owed", "ℕ", rows, lambda r, n={r["name"]: i for i, r in enumerate(rows)}: n[r["name"]]),
        *(
            f"-- The bytes of the {what}.\n" + table(what, "owed-Owed", "List ℕ", rows, lambda r, key=key: text(r[key]))
            for what, key in [("name", "name"), ("pin_method", "pin"), ("word", "word")]
        ),
        *(
            table(f"{kind}_place", f"owed-{source}Site", "ℕ", some, lambda r, n={r["name"]: i for i, r in enumerate(some)}: n[r["name"]])
            for kind, source, some in [("bound", "Bound", bounds), ("decision", "Decision", decisions)]
        ),
        table("pending", "owed-Owed", "Bool", rows, lambda r: bit(r["cls"] == "pending")),
        table("site", "owed-Owed", "Option fork-Site", rows, lambda r: sites[r["cls"]](r)),
        table("bound_owed", "owed-BoundSite", "owed-Owed", bounds, lambda r: f"owed-Owed.{r['name']}"),
        table("in_place", "owed-BoundSite", "Bool", bounds, lambda r: bit(r["how"] == "in_place")),
        table("decision_owed", "owed-DecisionSite", "owed-Owed", decisions, lambda r: f"owed-Owed.{r['name']}"),
        listing("all", "owed-Owed", rows),
        listing("all_bounds", "owed-BoundSite", bounds),
        listing("all_decisions", "owed-DecisionSite", decisions),
    ]
    return out + "\n".join(parts)


def law(name, source, rows, statement, value=lambda r: "refl"):
    lines = "".join(f"{name} {source}.{r['name']} = {value(r)}\n" for r in rows)
    return f"pub {name} : (k : {source}) → {statement}\n{lines}"


def laws(rows):
    bounds = [r for r in rows if r["cls"] == "bound"]
    decisions = [r for r in rows if r["cls"] == "decision"]
    out = """-- The laws of the table, one case for each kind. `owed_table.py` writes this file: do not change it.
from RattleGenerated.Prelude use ThisTarget
mod Table ⦃this_target : ThisTarget⦄ where
from Rattle.cert.specs.Codes use first_named, first_with, from_code, from_word, nth_of
from Rattle.cert.specs.Forks use site_owed
from Rattle.cert.specs.Table use
    all, all_bounds, all_decisions, bound_owed, bound_place, code, decision_owed, decision_place, name, pending, place,
    site, word
from Rattle.cert.types use fork-Site, owed-BoundSite, owed-DecisionSite, owed-Owed
from RattleGenerated.Prelude use None, Some, ltb
from Prim.Native.Nat use suc, zero, ℕ
from native.List use length
from std.Bool use false, true
from std.List use List, map, [], ◌∷◌
from std.Path use refl, ◌≡◌

"""
    parts = [
        "-- Each kind is in `ALL`, at its place. So no kind is there twice.\n"
        + law("at_place", "owed-Owed", rows, "nth_of all (place k) ≡ Some k"),
        "-- A place is the number of a bit of the four words.\n"
        + law("place_below", "owed-Owed", rows, "ltb (place k) 256 ≡ true"),
        "-- The places count the kinds from zero, and four words of 64 bits hold them.\n"
        "abbrev pub count : (start many : ℕ) → List ℕ\n"
        "count start zero = []\n"
        "count start (suc many) = start ∷ count (suc start) many\n\n"
        "pub places : map place all ≡ count 0 (length all)\nplaces = refl\n\n"
        "pub few_kinds : ltb (length all) 257 ≡ true\nfew_kinds = refl\n",
        law("at_bound_place", "owed-BoundSite", bounds, "nth_of all_bounds (bound_place k) ≡ Some k"),
        law("at_decision_place", "owed-DecisionSite", decisions, "nth_of all_decisions (decision_place k) ≡ Some k"),
        "-- A code, a word and a name each give their kind back. So no two kinds share one.\n"
        + law("code_back", "owed-Owed", rows, "from_code (code k) ≡ Some k"),
        law("word_back", "owed-Owed", rows, "from_word (word k) ≡ Some k"),
        law("name_back", "owed-Owed", rows, "first_named name all (name k) ≡ Some k"),
        "-- The sites and `site` agree.\n"
        + law("bound_site", "owed-BoundSite", bounds, "site (bound_owed k) ≡ Some (fork-Site.Bound k)"),
        law("decision_site", "owed-DecisionSite", decisions, "site (decision_owed k) ≡ Some (fork-Site.Decision k)"),
        law("site_back", "owed-Owed", rows,
            "elim (site k) [ Some s ↦ (site_owed s ≡ k) × (pending k ≡ false) | None ↦ pending k ≡ true ]",
            lambda r: "refl" if r["cls"] == "pending" else "(refl, refl)"),
    ]
    return out + "\n".join(parts)


def words(rows):
    """The answers for the 235 or so comparisons of `from_record_word`: it tries the words one after the other."""
    goal = "owed-impl-Owed-from_record_word-returns"
    test = ["eq", "eq-else-eq"] + [f"eq-else-eq-{i}" for i in range(2, len(rows))]
    out = """-- The answers for `from_record_word`. `owed_table.py` writes this file: do not change it.
from RattleGenerated.Prelude use ThisTarget
mod Words {𝓁} ⦃this_target : ThisTarget⦄ where
use Rattle.cert.crate.needs {𝓁} as needs
from Rattle.cert.crate.proofs.Codes {𝓁} use no_word, word_is
from Rattle.cert.crate.proofs.Table use word_back
from Rattle.cert.specs.Table use all, word
from Rattle.cert.types use owed-Owed
from std.Path use sym, ◌∙◌

"""
    for i, r in enumerate(rows):
        name = f"{goal}-then-eq" + (f"-{i + 1}" if i else "")
        out += (f"pub {name} : needs.{name}-goal\n{name} known =\n"
                f"    word_is (known.args.word.now) (word owed-Owed.{r['name']}) known.{test[i]}.ensures.value\n"
                f"      known.if-{test[i]}.is (word_back owed-Owed.{r['name']})\n\n")
    name = f"{goal}-else-eq"
    out += f"pub {name} : needs.{name}-goal\n{name} known =\n    sym (no_word (known.args.word.now) all (\n"
    for t in test:
        out += f"      (sym known.{t}.ensures.value ∙ known.if-{t}.is,\n"
    return out + "      tt" + ")" * (len(test) + 2) + "\n"


def numbers(rows):
    """What the checker knows of `owed as usize`: one way for each kind. The number is the place of the kind."""
    out = """-- The number of a kind. `owed_table.py` writes this file: do not change it.
from RattleGenerated.Prelude use ThisTarget
mod Numbers ⦃this_target : ThisTarget⦄ where
from Prim.Native.Nat use ℕ
from Rattle.cert.specs.Table use place
from Rattle.cert.types use owed-Owed
from std.Logic use inl, inr, ◌⊎◌
from std.Path use ap, sym, ◌∙◌, ◌≡◌

-- `k as usize` is `v`.
abbrev pub Numbered : (k : owed-Owed) (v : ℕ) → Type 0
Numbered k v =
"""
    last = len(rows) - 1
    for i, r in enumerate(rows):
        way = f"record {{ in-{r['name']} : record {{ is : k ≡ owed-Owed.{r['name']}; }}; value-is : v ≡ {i}; }}"
        out += f"    {way}" + (" ⊎ (\n" if i < last else ")" * last + "\n")
    out += "\npub number_is : (k : owed-Owed) (v : ℕ) → Numbered k v → v ≡ place k\nnumber_is k v way =\n"
    for i, r in enumerate(rows):
        this = f"x.value-is ∙ ap place (sym x.in-{r['name']}.is)"
        out += f"    elim way [ inl x ↦ {this} | inr way ↦\n" if i < last else f"    let x = way in {this}" + " ]" * last + "\n"
    return out


def files(rows):
    return {
        "src/owed.rt": rattle(rows),
        "specs/Table.antt": specs(rows),
        "proofs/Table.antt": laws(rows),
        "proofs/Words.antt": words(rows),
        "proofs/Numbers.antt": numbers(rows),
    }


def main():
    ask = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ask.add_argument("--scx", type=pathlib.Path, required=True)
    ask.add_argument("--check", action="store_true")
    args = ask.parse_args()
    wrong = []
    for name, text in files(read(args.scx / TABLE)).items():
        path = HERE / name
        if not args.check:
            path.write_text(text)
        elif not path.exists() or path.read_text() != text:
            wrong.append(name)
    if wrong:
        sys.exit("owed_table.py: not the text of the table: " + ", ".join(wrong))


if __name__ == "__main__":
    main()
