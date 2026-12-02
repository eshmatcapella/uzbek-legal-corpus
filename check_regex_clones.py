"""Regex-pattern clone-drift check.

`check_code_clones.py` AST-diffs whole FUNCTION bodies across files to catch
hand-copied logic that drifted apart. It deliberately skips same-file pairs
("not a cross-file drift risk") and, by construction, can't see drift inside
a single `re.compile(...)` pattern string -- a regex literal is one AST
expression, not a function, so two independently-hand-written regex
fragments that encode "the same list grammar" never show up as a function
clone no matter how similar their intent.

That is exactly the bug shape the last two Data currency rotations found by
hand, twice: `RE_CLAUSE`'s conjunction set (",", "va", "hamda") is
hand-ported into `repeal_clause.target_locator` (build_links.py) and into
`verify_transfer.py`'s `re_qism_single_`/`re_qism_list_` guard -- both fixed
after `RE_CLAUSE` itself picked up "hamda" as a third conjunction and the
copies didn't (2026-11-28, 2026-12-01; see DAILY_REVIEW.md). Each time, the
drift was found by manually grepping for "hamda" wherever a same-shaped
conjunction alternation might have been hand-ported -- real, but a technique
that only generalizes as far as the next engineer remembers to re-run it for
the next grammar.

This script automates the *discovery* step of that technique: find every
`re.compile(...)` pattern in the codebase (anywhere -- module level or local,
same file or not), render each to a comparable "shape string" (literal text
kept verbatim; any non-literal sub-expression, e.g. `"|".join(ORDINALS)`,
collapsed to a `<EXPR>` placeholder so two patterns that both interpolate
"the same kind of thing" still compare structurally), then diff every pair
-- INCLUDING same-file pairs, unlike check_code_clones.py, because the two
real drift incidents above, plus a same-file case found while building this
(RE_ROMAN_CHAPTER's and RE_QISM_MULTI's own conjunction sets vs RE_CLAUSE's,
all three in citation_extractor.py itself) show the risk is not limited to
cross-file copies. A SIMILAR-but-not-IDENTICAL pair over a non-trivial shared
length is the interesting signal: two fragments that are clearly encoding the
same grammar (same anchor words, same structure) but differ in one place --
either a deliberate, reasoned difference (fine) or exactly the kind of
forgotten-parallel-fix this project has now hit twice. Needs a human read to
tell those apart, same as every other Cleanup check here.

Run: python check_regex_clones.py [--min-ratio 0.5] [--min-len 20]
"""
from __future__ import annotations

import argparse
import ast
import difflib
import glob

EXCLUDE = {"check_regex_clones.py"}
PLACEHOLDER = "<EXPR>"


def render(node: ast.AST) -> str:
    """Render a regex-pattern expression to a comparable shape string.
    Literal text survives verbatim; anything not statically a literal
    (a call, a name, an attribute lookup, an f-string's {expr} slot, ...)
    becomes one opaque PLACEHOLDER token, so two patterns that both splice in
    "some externally-defined alternation" still line up structurally instead
    of just going fully opaque."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return render(node.left) + render(node.right)
    if isinstance(node, ast.JoinedStr):
        parts = []
        for v in node.values:
            if isinstance(v, ast.Constant):
                parts.append(str(v.value))
            else:
                parts.append(PLACEHOLDER)
        return "".join(parts)
    return PLACEHOLDER


def is_re_compile(node: ast.Call) -> bool:
    f = node.func
    return isinstance(f, ast.Attribute) and f.attr == "compile" and (
        isinstance(f.value, ast.Name) and f.value.id == "re"
    )


def collect_patterns(paths: list[str]) -> list[tuple[str, int, str, str]]:
    """Returns (path, lineno, assigned_name_or_'', shape_string) for every
    re.compile(...) call site found anywhere in the file (module level,
    inside a function, as a direct assignment target or not)."""
    out = []
    for path in paths:
        src = open(path, encoding="utf-8").read()
        tree = ast.parse(src, filename=path)
        # Map a Call's id() to the name it's assigned to, if any, found via
        # a parent-aware walk (ast.walk alone loses parent/assignment context).
        assign_name: dict[int, str] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and len(node.targets) == 1 \
               and isinstance(node.targets[0], ast.Name) \
               and isinstance(node.value, ast.Call):
                assign_name[id(node.value)] = node.targets[0].id
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and is_re_compile(node) and node.args:
                shape = render(node.args[0])
                name = assign_name.get(id(node), "")
                out.append((path, node.lineno, name, shape))
    return out


def find_pairs(patterns: list[tuple[str, int, str, str]], min_ratio: float, min_len: int):
    pairs = []
    for i in range(len(patterns)):
        for j in range(i + 1, len(patterns)):
            p1, p2 = patterns[i], patterns[j]
            shape1, shape2 = p1[3], p2[3]
            # Skip trivial/short patterns -- comparing two one-word regexes
            # ("qism|band" vs "modda|bob") produces coincidental overlap, the
            # exact SQL-block-level noise check_code_clones.py's own docstring
            # already rejected for a different artifact type.
            if min(len(shape1), len(shape2)) < min_len:
                continue
            ratio = difflib.SequenceMatcher(None, shape1, shape2).ratio()
            if ratio >= min_ratio:
                pairs.append((ratio, p1, p2))
    pairs.sort(key=lambda t: -t[0])
    return pairs


def label(p: tuple[str, int, str, str]) -> str:
    path, lineno, name, _ = p
    return f"{path}:{lineno}" + (f" ({name})" if name else "")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-ratio", type=float, default=0.5)
    ap.add_argument("--min-len", type=int, default=20)
    args = ap.parse_args()

    paths = [p for p in sorted(glob.glob("*.py")) if p not in EXCLUDE]
    patterns = collect_patterns(paths)
    pairs = find_pairs(patterns, args.min_ratio, args.min_len)

    print(f"{len(patterns)} re.compile() pattern(s) parsed across {len(paths)} files")
    print(f"{len(pairs)} pattern pairs (same-file included) with shape similarity "
          f">= {args.min_ratio} and min length >= {args.min_len}\n")
    for ratio, p1, p2 in pairs:
        tag = "IDENTICAL" if ratio > 0.999 else ("NEAR-DUP " if ratio >= 0.85 else "SIMILAR  ")
        same = "same-file" if p1[0] == p2[0] else "cross-file"
        print(f"[{tag} {ratio:.3f} {same:10s}] {label(p1)}  <->  {label(p2)}")
    if not pairs:
        print("(none)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
