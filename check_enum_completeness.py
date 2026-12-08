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
same precedent as check_code_clones.py's similarity score. (2) only
base-table columns are checked, same scope restriction as
check_dead_columns.py/check_dead_views.py -- a view's own derived/computed
string column is out of scope.

For every dict-literal site (flagged or not), also reports its real
*access style* -- direct `[key]` indexing (a live KeyError the moment the
column's value set ever grows past what the dict covers) vs. `.get(key,
default)` (degrades instead of crashing). This started 2026-12-05 as a
"best-effort textual guess" but was never actually wired up (`dict_literal_
sets()`'s third tuple element was hardcoded `None` and never read) --
caught and replaced 2026-12-08 with a real trace, reusing
`ast_scope.py`'s existing scope/parent-pointer helpers: resolve the dict
literal's own immediate parent node first (`{...}[key]` or `{...}.get(...)`
used inline, no name involved), else, if it's the sole RHS of a `name =
{...}`/`name: T = {...}`, walk every `Load` of that name within its real
reach (the whole file for a module-level name; just the enclosing
function's subtree, closures included, for a local one) and classify every
use found. A name with at least one direct `[key]` use anywhere in reach is
"direct" even if it's *also* used safely elsewhere -- one unguarded path is
enough to crash. A name assigned but never found used in reach (passed to
another function, returned, etc.) is "indirect" -- a real, disclosed blind
spot, not a guess dressed up as one.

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

2026-12-08, once access style was wired up for real: of 13 dict-literal
sites corpus-wide, 10 are `.get()`-guarded (all five classification-display
dicts shared by both Streamlit apps -- `REL_LABEL`/`KIND_BADGE`/
`CHANGE_BADGE`/`ctype_desc` in app_hierarchy.py, `TIER_LABEL`/`KIND_BADGE`/
`CHANGE_BADGE` in app_llc.py -- plus `structure_parser.py`'s `counters`,
whose keys are the function's own literals, not column data), 3 are direct.
One of the 3 is a real, live landmine: `app_hierarchy.py:445`'s inline
`{...}[kind]` in `page_structure()` keys on `struct_node.kind` straight off
a bare `SELECT ... FROM struct_node` with no filter -- every *other*
classification dict in both apps uses `.get()` for exactly this reason, but
this one doesn't, so a 5th `struct_node.kind` value would crash the whole
"Structural tree" page instead of degrading. Fixed by giving it the same
`.get()` convention as its four siblings. The other 2 direct sites
(`build_gold_sample_novel.py`'s/`score_gold.py`'s `field_index`/
`FIELD_INDEX`, each `dict[field_name] -> int`) key on a fixed small set of
Python-side field names the same file defines and iterates itself, not on
live DB data -- real "direct" access by this check's own honest criteria,
but not a drift risk, since nothing outside that file's own control can
ever supply an unexpected key. See DAILY_REVIEW.md, 2026-12-08, for the
full trace.
"""
from __future__ import annotations

import ast
import glob
import sys

import duckdb

import ast_scope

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


def dict_literal_sets(tree: ast.AST) -> list[tuple[int, set[str], ast.Dict]]:
    """Every dict literal with >=2 all-string-constant keys: (lineno, keys,
    the `ast.Dict` node itself, so callers can trace its real access
    style -- see `access_style()`)."""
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
            out.append((node.lineno, set(keys), node))
    return out


def _is_subscript_of(parent: ast.AST | None, target: ast.AST) -> bool:
    return isinstance(parent, ast.Subscript) and parent.value is target


def _is_dot_get_of(parent: ast.AST | None, target: ast.AST) -> bool:
    return (isinstance(parent, ast.Attribute) and parent.attr == "get"
            and parent.value is target)


def access_style(dict_node: ast.Dict, parents: dict[int, ast.AST],
                  scope_of: dict[int, ast.AST], module: ast.AST) -> tuple[str, str | None]:
    """How this dict literal is really indexed: ("direct", name) if some
    `Load` of its bound name (or the literal itself) is ever subscripted
    with `[...]` and nothing guards it; ("safe", name) if every use found is
    `.get(...)`; ("indirect", name_or_None) if it's bound to a name but no
    use was found in reach, or it's used some other way entirely (passed to
    a function, returned, iterated, ...) -- a real, disclosed blind spot,
    not a guess. `name` is None when the dict is never bound to a plain
    `name = {...}` at all."""
    parent = parents.get(id(dict_node))
    if _is_subscript_of(parent, dict_node):
        return "direct", None
    if _is_dot_get_of(parent, dict_node):
        return "safe", None

    target_name = None
    if (isinstance(parent, ast.Assign) and len(parent.targets) == 1
            and isinstance(parent.targets[0], ast.Name) and parent.value is dict_node):
        target_name = parent.targets[0].id
    elif (isinstance(parent, ast.AnnAssign) and isinstance(parent.target, ast.Name)
            and parent.value is dict_node):
        target_name = parent.target.id
    if target_name is None:
        return "indirect", None

    scope = scope_of.get(id(dict_node), module)
    search_root = module if scope is module else scope
    found_direct = found_get = found_other = False
    for node in ast.walk(search_root):
        if isinstance(node, ast.Name) and node.id == target_name and isinstance(node.ctx, ast.Load):
            use_parent = parents.get(id(node))
            if _is_subscript_of(use_parent, node):
                found_direct = True
            elif _is_dot_get_of(use_parent, node):
                found_get = True
            else:
                found_other = True
    if found_direct:
        return "direct", target_name
    if found_get or found_other:
        return "safe" if found_get and not found_other else "indirect", target_name
    return "indirect", target_name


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
    access_tally = {"direct": 0, "safe": 0, "indirect": 0}
    for f in files:
        src = open(f, encoding="utf-8").read()
        try:
            tree = ast.parse(src, filename=f)
        except SyntaxError:
            continue
        parents = ast_scope.parent_map(tree)
        scope_of = ast_scope.build_scope_map(tree)
        sites: list[tuple[int, str, set[str], str | None]] = []
        for lineno, keys, node in dict_literal_sets(tree):
            style, bound = access_style(node, parents, scope_of, tree)
            tag = f"{style}" + (f" via `{bound}`" if bound else "")
            sites.append((lineno, "dict literal", keys, tag))
        for (expr, _fnid), lits in compare_literal_sets(tree).items():
            if len(lits) >= 2:
                # lineno isn't tracked per-group; report 0 (see each hit's
                # own printed literal set to locate it by content instead).
                sites.append((0, f"compare chain on {expr[:40]}", lits, None))

        for lineno, kind, lits, access in sites:
            if len(lits) < 2:
                continue
            for (t, c), realset in registry.items():
                if lits == realset:
                    complete.append((f, lineno, kind, t, c, access))
                    if access:
                        access_tally[access.split(" ", 1)[0]] += 1
                elif lits < realset:
                    flagged.append((f, lineno, kind, t, c, lits, realset - lits, access))
                    if access:
                        access_tally[access.split(" ", 1)[0]] += 1

    print(f"\n{len(complete)} site(s) exactly match a real column's full value set "
          f"(provably complete today):")
    for f, lineno, kind, t, c, access in complete:
        loc = f"{f}:{lineno}" if lineno else f
        tag = f"  [access: {access}]" if access else ""
        print(f"  {loc}  [{kind}]  <-> {t}.{c}{tag}")

    print(f"\n{len(flagged)} site(s) are a PROPER SUBSET of a real column's value set "
          f"-- missing values, needs human read:")
    for f, lineno, kind, t, c, lits, missing, access in flagged:
        loc = f"{f}:{lineno}" if lineno else f
        tag = f"  [access: {access}]" if access else ""
        print(f"  {loc}  [{kind}]  <-> {t}.{c}{tag}")
        print(f"      has:     {sorted(lits)}")
        print(f"      missing: {sorted(missing)}")

    if not flagged:
        print("\n(none -- every hand-enumerated literal set that matches an "
              "enum column's values either covers all of them or shares no "
              "coincidental overlap worth reporting)")

    n_dict = sum(access_tally.values())
    print(f"\n{n_dict} dict-literal site(s) tied to a real enum column: "
          f"{access_tally['direct']} direct-indexed (KeyError risk if the "
          f"column's value set ever grows), {access_tally['safe']} "
          f".get()-guarded, {access_tally['indirect']} indirect (bound but "
          f"not traceably used in this file -- a disclosed blind spot, not "
          f"a clean bill of health).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
