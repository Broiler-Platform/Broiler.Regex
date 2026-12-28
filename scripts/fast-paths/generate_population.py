#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Broiler Platform contributors
# SPDX-License-Identifier: Apache-2.0
"""The population of the fast-path differential (tests/FastPaths): patterns drawn from the grammar, each under ten flag
sets, with sixteen subjects each.

    python3 -I scripts/fast-paths/generate_population.py --out DIR [--reduced]

It writes DIR/P4.tsv.gz and DIR/manifest.json. Two runs write the same bytes. `--reduced` draws fewer patterns.

This was class P4 of bundle sjl-11-001's reference-arm population (docs/evidence/sjl-11-001/reference-arms.md), and its
bytes are unchanged. The other six classes fed the reference arms alone and went with them on 2026-12-27; they are in git
at 606751db, scripts/reference-arms/generate_population.py.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from population_format import encode, encode_segments, open_text, units_of  # noqa: E402
from splitmix64 import between, choice, splitmix64  # noqa: E402

RULE = "docs/evidence/sjl-11-001/reference-arms.md"
GENERATOR = "scripts/fast-paths/generate_population.py"
GENERATOR_VERSION = "sjl-11-001-population@1"
REPOSITORY = HERE.parents[1]

SEED_P4 = 0x534A4C31312D3031  # "SJL11-01", the rule's
P4_PATTERNS = 1 << 16
P4_FLAG_SETS = ("", "i", "m", "s", "u", "v", "iu", "iv", "y", "d")
P4_SUBJECTS = 16
P4_SUBJECT_MAX = 32
DEFAULT = "default"


class Writer:
    """One class's file: `id op pattern flags subject lastIndex policy`, tab-separated, in the generator's order."""

    def __init__(self, directory: Path, name: str) -> None:
        self.name = name
        self.path = directory / f"{name}.tsv.gz"
        self.handle = open_text(self.path, "wt")
        self.handle.write("# id\top\tpattern\tflags\tsubject\tlastIndex\tpolicy\n")
        self.accept = 0
        self.exec = 0

    def accept_case(self, case_id: str, pattern: str, flags: str, policy: str = DEFAULT, *, encoded: str | None = None) -> None:
        self.handle.write(f"{case_id}\taccept\t{encoded or encode(pattern)}\t{flags or '.'}\t-\t-\t{policy}\n")
        self.accept += 1

    def exec_case(self, case_id: str, pattern: str, flags: str, subject: str, last_index: int, policy: str = DEFAULT, *,
                  encoded_pattern: str | None = None, encoded_subject: str | None = None) -> None:
        self.handle.write(f"{case_id}\texec\t{encoded_pattern or encode(pattern)}\t{flags or '.'}\t"
                          f"{encoded_subject or encode(subject)}\t{last_index}\t{policy}\n")
        self.exec += 1

    def close(self) -> dict:
        self.handle.close()
        return {"file": self.path.name, "accept": self.accept, "exec": self.exec,
                "sha256": hashlib.sha256(self.path.read_bytes()).hexdigest()}


# --------------------------------------------------------------------------------------------------
# P1: the vectors.

def surrogate_join(text: str) -> str:
    """A string whose lone surrogates pair up where a lead stands before a trail, as the UTF-16 text would."""
    return text.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "surrogatepass")


class Draws:
    def __init__(self, seed: int) -> None:
        self.stream = splitmix64(seed)
        self.count = 0

    def next(self) -> int:
        self.count += 1
        return next(self.stream)

    def choice(self, n: int) -> int:
        return choice(self.next(), n)

    def pick(self, items):
        return items[self.choice(len(items))]

    def between(self, low: int, high: int) -> int:
        return between(self.next(), low, high)

    def weighted(self, table):
        """A choice by weight: one draw modulo the weights' sum, read against their running total."""
        total = sum(w for w, _ in table)
        at = self.choice(total)
        for weight, item in table:
            if at < weight:
                return item
            at -= weight
        raise AssertionError


# The pattern characters P4 draws, each a code point; the astral ones and the lone surrogates are written raw.
LITERALS = ["a", "b", "c", "A", "B", "0", "1", " ", "-", "_", ",", "k", "K", "\u212a", "s", "S", "\u017f", "\u00df",
            "\u1e9e", "i", "I", "\u0130", "\u0131", "\u03c3", "\u03c2", "\u03a3", "\u00e9", "\u00b5", "\n", "\u2028",
            "\u00a0", "\U0001d400", "\U0001f600", "\U00010400", "\U00010428", "\ud83d", "\ude00"]
SYNTAX = "^$\\.*+?()[]{}|/"
CLASS_ESCAPES = ["\\d", "\\D", "\\w", "\\W", "\\s", "\\S"]
CHARACTER_ESCAPES = ["\\n", "\\t", "\\f", "\\v", "\\r", "\\cJ", "\\ca", "\\x41", "\\x6b", "\\u0041", "\\u212A",
                     "\\u{1F600}", "\\u{10400}", "\\uD83D\\uDE00", "\\uD83D", "\\0", "\\-", "\\/"]
ANNEX_B_ESCAPES = ["\\a", "\\c", "\\c1", "\\8", "\\12", "\\07", "\\k", "\\p", "\\_", "\\q"]
PROPERTIES = ["L", "Lu", "Ll", "N", "Nd", "Script=Greek", "sc=Latn", "Script_Extensions=Latin", "General_Category=Lu",
              "ASCII", "Any", "Assigned", "ID_Start", "Alphabetic", "White_Space", "Emoji", "Lowercase", "RGI_Emoji",
              "Basic_Emoji", "Emoji_Keycap_Sequence", "L&", "lu", "Greek", "Hex_Digit"]
NAMES = ["a", "b", "n1", "\u03c0", "$x", "_", "\U0001d400", "\\u0061", "\\u{62}"]
MODIFIERS = ["i", "m", "s", "-i", "-m", "-s", "i-m", "m-is", "ii", "i-i", ""]
MAX_DEPTH = 3
QUANTIFIERS = [(6, "*"), (6, "+"), (6, "?"), (3, "{2}"), (3, "{1,}"), (3, "{0,2}"), (2, "{2,1}"), (1, "{"), (1, "{1"),
               (1, "{,2}"), (1, "{4294967296}")]


class PatternDraw:
    """One pattern from ECMA-262 22.2.1's grammar with Annex B, drawn from P4's stream (README.md, "P4"): a
    disjunction of up to three alternatives, each of up to four terms, nested to a depth of at most three; every
    production of the grammar's atoms, assertions, quantifiers and classes, with the v flag's class sets, and a share of
    Annex B's extensions and of near-misses the grammar refuses."""

    def __init__(self, draws: Draws) -> None:
        self.d = draws
        self.groups = 0

    def pattern(self) -> str:
        self.groups = 0
        return self.disjunction(0)

    def disjunction(self, depth: int) -> str:
        count = self.d.weighted([(8, 1), (2, 2), (1, 3)])
        return "|".join(self.alternative(depth) for _ in range(count))

    def alternative(self, depth: int) -> str:
        count = self.d.weighted([(1, 0), (5, 1), (4, 2), (2, 3), (1, 4)])
        return "".join(self.term(depth) for _ in range(count))

    def term(self, depth: int) -> str:
        kind = self.d.weighted([(10, "atom"), (2, "assertion"), (1, "lookaround")])
        if kind == "assertion":
            return self.d.pick(["^", "$", "\\b", "\\B"])
        if kind == "lookaround":
            if depth >= MAX_DEPTH:
                return self.d.pick(["^", "$"])
            head = self.d.pick(["(?=", "(?!", "(?<=", "(?<!"])
            body = head + self.disjunction(depth + 1) + ")"
            # Annex B quantifies a look-ahead; the main grammar refuses it, and refuses every quantified look-behind.
            return body + (self.quantifier() if self.d.choice(6) == 0 else "")
        atom = self.atom(depth)
        return atom + (self.quantifier() if self.d.choice(3) == 0 else "")

    def quantifier(self) -> str:
        q = self.d.weighted(QUANTIFIERS)
        return q + ("?" if self.d.choice(4) == 0 else "")

    def literal(self) -> str:
        ch = self.d.pick(LITERALS)
        return ch

    def atom(self, depth: int) -> str:
        kind = self.d.weighted([(14, "char"), (2, "dot"), (3, "class-escape"), (3, "char-escape"), (1, "annex-b"),
                                (1, "property"), (1, "backref"), (4, "class"), (4, "group"), (1, "syntax")])
        if kind == "char":
            return self.literal()
        if kind == "dot":
            return "."
        if kind == "class-escape":
            return self.d.pick(CLASS_ESCAPES)
        if kind == "char-escape":
            return self.d.pick(CHARACTER_ESCAPES)
        if kind == "annex-b":
            return self.d.pick(ANNEX_B_ESCAPES)
        if kind == "property":
            return self.d.pick(["\\p", "\\P"]) + "{" + self.d.pick(PROPERTIES) + "}"
        if kind == "backref":
            if self.d.choice(2) == 0:
                return "\\" + str(self.d.between(1, 3))
            return "\\k<" + self.d.pick(NAMES) + ">"
        if kind == "syntax":
            return self.d.pick(["]", "{", "}", "{1}", "\\", "(", ")", "[", "*"])
        if kind == "class":
            return self.character_class(depth)
        if depth >= MAX_DEPTH:
            return self.literal()
        head = self.d.weighted([(4, "("), (3, "(?:"), (3, "named"), (2, "modifiers")])
        if head == "named":
            self.groups += 1
            head = "(?<" + self.d.pick(NAMES) + ">"
        elif head == "modifiers":
            head = "(?" + self.d.pick(MODIFIERS) + ":"
        elif head == "(":
            self.groups += 1
        return head + self.disjunction(depth + 1) + ")"

    def class_atom(self) -> str:
        kind = self.d.weighted([(8, "char"), (3, "class-escape"), (2, "char-escape"), (1, "annex-b"), (1, "property"),
                                (1, "special")])
        if kind == "char":
            return self.literal()
        if kind == "class-escape":
            return self.d.pick(CLASS_ESCAPES)
        if kind == "char-escape":
            return self.d.pick(CHARACTER_ESCAPES + ["\\b", "\\B"])
        if kind == "annex-b":
            return self.d.pick(ANNEX_B_ESCAPES + ["\\c_", "\\c0"])
        if kind == "property":
            return self.d.pick(["\\p", "\\P"]) + "{" + self.d.pick(PROPERTIES) + "}"
        return self.d.pick(["-", "^", "[", "]", "(", ")", "{", "}", "/", "|", "&", "!!", "&&", "--", "\\q{ab|c}",
                            "\\q{}", "\\q{\U0001f600|x}"])

    def character_class(self, depth: int) -> str:
        negate = "^" if self.d.choice(4) == 0 else ""
        kind = self.d.weighted([(6, "ranges"), (2, "set-operation"), (1, "nested")])
        if kind == "ranges":
            parts = []
            for _ in range(self.d.between(0, 3)):
                atom = self.class_atom()
                if self.d.choice(3) == 0:
                    atom += "-" + self.class_atom()
                parts.append(atom)
            return "[" + negate + "".join(parts) + "]"
        if kind == "set-operation":
            op = self.d.pick(["--", "&&"])
            operands = [self.class_operand(depth) for _ in range(self.d.between(2, 3))]
            return "[" + negate + op.join(operands) + "]"
        inner = self.character_class(depth + 1) if depth < MAX_DEPTH else "[a]"
        return "[" + negate + inner + self.class_atom() + "]"

    def class_operand(self, depth: int) -> str:
        kind = self.d.weighted([(3, "char"), (2, "escape"), (2, "nested")])
        if kind == "char":
            return self.literal()
        if kind == "escape":
            return self.d.pick(CLASS_ESCAPES + ["\\p{L}", "\\p{RGI_Emoji}", "\\q{ab|c}"])
        return self.character_class(depth + 1) if depth < MAX_DEPTH else "[a]"


# Case variants of the characters subjects are drawn from: fixed, so that the population does not read the running
# Python's Unicode data. ASCII letters are swapped; the others are their case and folding partners.
CASE_PARTNERS = {
    "k": "K\u212a", "K": "k\u212a", "\u212a": "kK", "s": "S\u017f", "S": "s\u017f", "\u017f": "sS",
    "\u00df": "\u1e9e", "\u1e9e": "\u00df", "i": "I\u0130\u0131", "I": "i\u0130\u0131", "\u0130": "iI", "\u0131": "iI",
    "\u03c3": "\u03a3\u03c2", "\u03c2": "\u03c3\u03a3", "\u03a3": "\u03c3\u03c2", "\u00e9": "\u00c9", "\u00c9": "\u00e9",
    "\u00b5": "\u03bc\u039c", "\u03bc": "\u00b5\u039c", "\u039c": "\u00b5\u03bc", "\U00010400": "\U00010428",
    "\U00010428": "\U00010400", "\u03a9": "\u03c9\u2126", "\u03c9": "\u03a9\u2126", "\u2126": "\u03a9\u03c9",
}
SUBJECT_ASTRAL = ["\U0001d400", "\U0001f600", "\U00010400", "\U00010428", "\U0001d306"]
SUBJECT_LONE = ["\ud83d", "\ude00", "\ud834", "\udf06"]


def case_variants(ch: str) -> str:
    if ch in CASE_PARTNERS:
        return CASE_PARTNERS[ch]
    if "a" <= ch <= "z" or "A" <= ch <= "Z":
        return ch.swapcase()
    return ""


def subject_alphabet(pattern: str) -> list[str]:
    """The pattern's own characters (its code points in order of first appearance, a lead and a trail surrogate in
    order being one), each one's case variants after it, then SUBJECT_ASTRAL and SUBJECT_LONE, each once."""
    out: dict[str, None] = {}
    for ch in pattern:
        out.setdefault(ch, None)
        for variant in case_variants(ch):
            out.setdefault(variant, None)
    for ch in SUBJECT_ASTRAL + SUBJECT_LONE:
        out.setdefault(ch, None)
    return list(out)


def p4(writer: Writer, patterns: int) -> dict:
    """README.md, "P4": for each of `patterns` patterns in turn, the pattern's draws, then its 16 subjects' draws
    (for each: its length, 0 to 32; each character a choice over the pattern's subject alphabet; its lastIndex, 0 to
    the length in code units); then for each flag set in order an acceptance case and the 16 exec cases."""
    d = Draws(SEED_P4)
    drawer = PatternDraw(d)
    lengths = [0] * (P4_SUBJECT_MAX + 1)
    for number in range(patterns):
        pattern = surrogate_join(drawer.pattern())
        alphabet = subject_alphabet(pattern)
        subjects = []
        for _ in range(P4_SUBJECTS):
            length = d.between(0, P4_SUBJECT_MAX)
            lengths[length] += 1
            text = surrogate_join("".join(d.pick(alphabet) for _ in range(length)))
            last = d.between(0, len(units_of(text)))
            subjects.append((text, last))
        encoded = encode(pattern)
        for flags in P4_FLAG_SETS:
            tag = flags or "none"
            writer.accept_case(f"P4-{number:05d}-{tag}", pattern, flags, encoded=encoded)
            for k, (subject, last) in enumerate(subjects):
                writer.exec_case(f"P4-{number:05d}-{tag}-{k:02d}", pattern, flags, subject, last, encoded_pattern=encoded)
    return {"seed": f"{SEED_P4:#x}", "patterns": patterns, "flag-sets": list(P4_FLAG_SETS), "subjects": P4_SUBJECTS,
            "draws": d.count, "subject-lengths": lengths}


# --------------------------------------------------------------------------------------------------
# P5, P6, P7: from Broiler.Unicode's reference and population.

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--reduced", action="store_true", help="fewer patterns, for the tests and a quick run")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writer = Writer(args.out, "P4")
    facts = p4(writer, 1 << 9 if args.reduced else P4_PATTERNS)
    manifest = {"rule": RULE, "generator": GENERATOR, "generator_version": GENERATOR_VERSION,
                "size": "reduced" if args.reduced else "full", "classes": {"P4": {**writer.close(), **facts}}}
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
