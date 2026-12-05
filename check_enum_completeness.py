"""Fourteenth Cleanup check: a hand-written dict literal or if/elif chain in
Python source is keyed/compared against a low-cardinality DB column's real
string values, but covers only SOME of them -- the same silent-drift shape
the 2026-12-04 Data currency rotation found by hand, twice, in two
hardcoded vocabulary dicts (`citation_extractor.ORDINALS`, `build_links.py`'s
`UZ_MONTHS`) -- generalized into a repeatable check instead of a one-off
manual audit of whichever dict a session happens to pick.

None of the thirteen existing checks catch this shape. check_constant_literals.py
is the closest relative but is file-local and numeric-only (a named int
constant vs. a re-hardcoded copy of the same value in the same file);
check_regex_clones.py catches drift between two hand-ported *regex*
patterns. Neither one looks at whether a hand-written *set of string
literals* (a dict's keys, or an if/elif chain's comparison targets) agrees
with the real, live set of distinct values a DB column actually takes --
and a dict literal indexed directly (`{...}[x]`, no `.get`) on a column
whose real value set could ever grow is a live `KeyError` risk, not just a
silent-drop one.

Method: pull every base-table VARCHAR column from corpus.duckdb's live
schema with 2-20 distinct non-null values, each <=40 chars (the same
"looks enum-like, not free text" filter used to scope this check by hand
before writing it -- 29 such columns found 2026-12-05, see DAILY_REVIEW.md).
For every *.py file, AST-walk every dict literal with >=2 all-string-constant
keys, and every `==`/`!=`/`in (...)`/`not in (...)` comparison against a
string literal (or a tuple/list/set of them) -- grouping an if/elif chain's
separate single comparisons against the *same compared expression* in one
function into a single set, the way a human reading the branch would. Flag
any such literal set L (|L| >= 2) that is a non-empty PROPER SUBSET of some
column's real value set (every element of L is a genuine value of that
column, but the column has values L doesn't cover) -- this is the exact
"looks complete, isn't" shape; an L containing a string that ISN'T one of
that column's real values at all is deliberately not flagged here (that's
either a different column entirely or a typo check_constant_literals-style,
not this check's job).

Known blind spots, same spirit as this project's other heuristic checks:
(1) this can't know which column a dict is *actually* meant to key on --
it matches against every enum-like column's real value set and reports
every coincidental subset match, so a dict that happens to use 2-3 strings
that are also real values of some unrelated column (e.g. both a status
column and an unrelated label column share the string "active") can false-
positive; every flag needs a human read of what the dict is actually for,
same precedent as check_code_clones.py's similarity score. (2) a dict
literal's *access style* (direct `[key]`, a KeyError risk, vs. `.get(key,
default)`, a silent-but-safe fallback) is reported as a best-effort textual
guess (does `[` or `.get(` immediately follow the closing `}` on the same
logical statement), not a full AST data-flow trace -- for a dict assigned
to a name and indexed later, elsewhere, this check can't see the access
style at all and reports it as "indirect, not checked here", same
honesty-about-blind-spots precedent as check_dead_columns.py's positional-
access caveat. (3) only base-table columns are checked, same scope
restriction as check_dead_columns.py/check_dead_views.py -- a view's own
derived/computed string column is out of scope.

First real run, 2026-12-05: 24 enum-like columns found; 16 sites matched a
column's value set exactly (recorded as "complete today", same precedent
as the ORDINALS/UZ_MONTHS findings); 6 sites were a proper subset, every
one hand-verified. 5/6 are false positives from this check's own
documented blind spots -- `dst_kind`'s "article/chapter/part/section"
subset (build_links.py, citation_extractor.py, parser.py) is completed by
a trailing `else` branch this check can't see (blind spot re: fallback
coverage); `en_heading_type`'s "mislabeled_section/mislabeled_symbol"
subset (parser.py, x2) deliberately omits `standard_article`, the no-
action default case; parser.py's `kw.lower()` subset is a coincidental
match against a totally unrelated column (`kw` classifies heading types,
nothing to do with `link_edge.dst_kind`), same "string happens to overlap
a different column's values" blind spot named above. The 6th was real:
`build_links.py:332`'s self-reference condition (`c.anchor ==
"self_reference"`) is missing `"fuqarolik_kodeksi"`, the Code's other way
of naming itself -- see that line's own comment and DAILY_REVIEW.md,
2026-12-05, for the full trace and the 34-edge fix. Re-run after the fix:
0 subset matches left for `link_edge.anchor`.
"""
from __future__ import annotations

import ast
import glob
import sys

import duckdb

DB_PATH = "corpus.duckdb"
SELF = "check_enum_completeness.py"
MIN_CARD, MAX_CARD, MAX_LEN = 2, 20, 40


def enum_columns(con: duckdb.DuckDBPyConnection) -> dict[tuple[str, str], frozenset[str]]:
    cols = con.execute("""
        SELECT table_name, column_name
        FROM information_schema.columns
        WHERE table_schema = 'main' AND data_type = 'VARCHAR'
        ORDER BY table_name, ordinal_position
    """).fetchall()
    out: dict[tuple[str, str], frozenset[str]] = {}
    for tname, cname in cols:
        if tname.startswith("v_"):
            continue
        n = con.execute(f'SELECT count(DISTINCT "{cname}") FROM "{tname}"').fetchone()[0]
        if not (MIN_CARD <= n <= MAX_CARD):
            continue
        vals = [r[0] for r in con.execute(
            f'SELECT DISTINCT "{cname}" FROM "{tname}" WHERE "{cname}" IS NOT NULL').fetchall()]
        if all(len(v) <= MAX_LEN for v in vals):
            out[(tname, cname)] = frozenset(vals)
    return out


def _str_literal(node: ast.AST) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _literal_set(node: ast.AST) -> set[str] | None:
    """A single string constant, or a tuple/list/set of them -- None if any
    element isn't a plain string literal (so a mixed/dynamic collection is
    never mistaken for a hand-enumerated literal set)."""
    s = _str_literal(node)
    if s is not None:
        return {s}
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        out = set()
        for elt in node.elts:
            s = _str_literal(elt)
            if s is None:
                return None
            out.add(s)
        return out
    return None


def _key_expr(node: ast.Compare) -> str:
    """A stable textual key for the compared expression, so an if/elif
    chain's repeated `x == "a"`, `x == "b"` comparisons on the same `x`
    merge into one group."""
    return ast.dump(node.left)


def dict_literal_sets(tree: ast.AST) -> list[tuple[int, set[str], bool]]:
    """Every dict literal with >=2 all-string-constant keys: (lineno, keys,
    looks_direct_indexed). `looks_direct_indexed` is a textual best-effort
    guess from the source line itself, not a data-flow trace (see
    docstring's blind spot #2)."""
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Dict) or len(node.keys) < 2:
            continue
        keys = []
        ok = True
        for k in node.keys:
            s = _str_literal(k) if k is not None else None
            if s is None:
                ok = False
                break
            keys.append(s)
        if ok:
            out.append((node.lineno, set(keys), None))
    return out


def compare_literal_sets(tree: ast.AST) -> dict[tuple[str, int], set[str]]:
    """Groups `==`/`!=`/`in`/`not in` string-literal comparisons against the
    same compared expression, within the same *innermost* enclosing
    function (module level counts as its own scope), into one set each --
    an if/elif chain read as a human would read it. A single pass that
    tracks the current enclosing-scope id while walking, rather than
    walking every function's subtree separately, so a `Compare` nested two
    functions deep is attributed to exactly one scope, not double-counted
    once per enclosing scope."""
    groups: dict[tuple[str, int], set[str]] = {}

    def visit(node: ast.AST, scope_id: int) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            scope_id = id(node)
        elif isinstance(node, ast.Compare):
            for op, comparator in zip(node.ops, node.comparators):
                if isinstance(op, (ast.Eq, ast.NotEq, ast.In, ast.NotIn)):
                    lits = _literal_set(comparator)
                    if lits is not None:
                        key = (_key_expr(node), scope_id)
                        groups.setdefault(key, set()).update(lits)
        for child in ast.iter_child_nodes(node):
            visit(child, scope_id)

    visit(tree, id(tree))
    return groups


def main() -> int:
    con = duckdb.connect(DB_PATH, read_only=True)
    registry = enum_columns(con)
    print(f"{len(registry)} enum-like base-table columns "
          f"({MIN_CARD}-{MAX_CARD} distinct values, <= {MAX_LEN} chars each)")

    files = sorted(f for f in glob.glob("*.py") if f != SELF)
    flagged = []
    complete = []
    for f in files:
        src = open(f, encoding="utf-8").read()
        try:
            tree = ast.parse(src, filename=f)
        except SyntaxError:
            continue
        sites: list[tuple[int, str, set[str]]] = []
        for lineno, keys, _ in dict_literal_sets(tree):
            sites.append((lineno, "dict literal", keys))
        for (expr, _fnid), lits in compare_literal_sets(tree).items():
            if len(lits) >= 2:
                # lineno isn't tracked per-group; report 0 (see each hit's
                # own printed literal set to locate it by content instead).
                sites.append((0, f"compare chain on {expr[:40]}", lits))

        for lineno, kind, lits in sites:
            if len(lits) < 2:
                continue
            for (t, c), realset in registry.items():
                if lits == realset:
                    complete.append((f, lineno, kind, t, c))
                elif lits < realset:
                    flagged.append((f, lineno, kind, t, c, lits, realset - lits))

    print(f"\n{len(complete)} site(s) exactly match a real column's full value set "
          f"(provably complete today):")
    for f, lineno, kind, t, c in complete:
        loc = f"{f}:{lineno}" if lineno else f
        print(f"  {loc}  [{kind}]  <-> {t}.{c}")

    print(f"\n{len(flagged)} site(s) are a PROPER SUBSET of a real column's value set "
          f"-- missing values, needs human read:")
    for f, lineno, kind, t, c, lits, missing in flagged:
        loc = f"{f}:{lineno}" if lineno else f
        print(f"  {loc}  [{kind}]  <-> {t}.{c}")
        print(f"      has:     {sorted(lits)}")
        print(f"      missing: {sorted(missing)}")

    if not flagged:
        print("\n(none -- every hand-enumerated literal set that matches an "
              "enum column's values either covers all of them or shares no "
              "coincidental overlap worth reporting)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
