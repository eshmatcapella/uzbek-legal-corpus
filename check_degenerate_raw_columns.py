"""Sixteenth Cleanup check: sweep every column of the raw parquet
(articles/train-00000-of-00001.parquet) for the "uniformly empty or
uniformly a single placeholder value, corpus-wide" shape -- a raw-data
degeneracy question none of the other fifteen checks ask.

Why this is a separate check from check_dead_columns.py, not a duplicate:
that check asks a CODE-level question (is a corpus.duckdb column ever
SELECTed/read by any .py file?) and is blind to a column that IS read by
name in a real view/query but whose real-world values carry zero
information anyway. `act.doc_number` is exactly this blind spot, found by
hand on 2026-12-13 (Data currency rotation, while looking for a
`repeal_clause` corroboration signal) and filed to this Backlog rather
than fixed as a one-off: `build_corpus_db.py` loads it from the raw
parquet (`any_value(doc_number)`), `build_links.py`'s `v_act_currency`
view SELECTs it by name (`a.doc_number`), and `test_transfer_e2e.py` names
it in a schema-shape assertion -- three genuine "read" hits, so
check_dead_columns.py correctly does NOT flag it -- but every one of
24,267 acts' `doc_number` is the empty string, confirmed against the raw
parquet directly, so the column that's read is still informationally dead.
This check asks the DATA-level question check_dead_columns.py structurally
cannot: given every column's real values corpus-wide, is there any
information in it at all?

Method: read the raw parquet directly with pyarrow (the same "first check
in this project to read the raw layer directly" precedent
check_okoz_sphere_coverage.py set on 2026-12-12), once, columns=all. For
every string-like scalar column, compute null/empty-string counts and the
count of distinct values among the populated (non-null, non-empty) rows.
For every `list<string>` column, compute the count of rows with an
empty/absent list and the count of distinct values among the flattened
non-null elements of the populated rows. A column is flagged:
  - "fully_dead"  zero populated rows/elements corpus-wide
  - "uniform"     populated, but exactly one distinct value corpus-wide
      (every real value identical -- the column still "fires" but adds no
      information beyond "this column exists")
Purely numeric identifier/count columns (doc_id, n_tokens) are excluded --
"distinct == 1" is not a meaningful question for a column that was never
meant to be categorical; this check is scoped to the string-like/list-of-
string columns where a hand-maintained or scraped vocabulary is the
expectation.

Findings as of 2026-12-15, all hand-verified against the raw parquet
before being recorded here (54,173 rows, 24,267 distinct acts):
  - `doc_number` -- FULLY DEAD, 0/54,173 populated. New finding (see above).
    Not fixed: there is no real act-serial-number source anywhere in this
    project to fill it from; the project owner's call if ever revisited,
    same "don't invent what you don't have" boundary as the OKOZ sphere
    20/21 gap and the `llc_norm` validation hard constraint.
  - `tsz_codes` -- UNIFORM, every one of 52,008 non-empty occurrences is
    the single literal `'1.'`. Already found and explained 2026-12-12
    (check_okoz_sphere_coverage.py's own `tsz_degenerate_check()`); this
    check re-derives the identical fact independently as a cross-check
    that the two checks agree, not a second place maintaining its own copy
    of the finding.
  - `status` -- UNIFORM, `'in-force'` on all 54,173 rows / 24,267 acts.
    Already extensively documented and worked around elsewhere in this
    codebase (`build_links.py`, `app_hierarchy.py`, `verify_transfer.py`
    all have their own comments on exactly this fact) -- `v_act_currency`/
    `derived_status` exists BECAUSE this raw column carries no real
    currency signal. Not a new finding; recorded here so this check's own
    output is a complete, self-explaining sweep rather than silently
    skipping a column its own rule would otherwise flag.
  - `language` -- UNIFORM, `'uz'` on all 54,173 rows. Not a defect: this
    corpus is a single-language (Uzbek) scrape by design: the separate
    English layer (`norm_unit.article_title_en`/`article_text_en`) is
    project-built from a different source document, not a value of this
    raw column. Recorded for completeness, not a gap.
  - `script` -- UNIFORM, `'latin'` on all 54,173 rows. Same reasoning as
    `language`: current-day Uzbek is written in Latin script by law; a
    real second value would only appear if the raw scrape ever mixed in
    Cyrillic-script source documents, which it does not today.
No other string-like or list<string> column in the raw schema is flagged;
every other one (`id`, `act_group_id`, `doc_title`, `doc_type`, `doc_date`,
`version_date`, `part`, `chapter`, `article_number`, `article_title`,
`article_text`, `amendment_note`, `cross_references`, `source_url`,
`quality_flag`, `okoz_codes`) carries real, non-degenerate variation.
"""
from __future__ import annotations

from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent
PARQUET = ROOT / "articles" / "train-00000-of-00001.parquet"

# Columns already known-degenerate and explained in this module's own
# docstring above -- flagged by the same rule as a brand new finding would
# be, but not re-explained at the call site; kept as data, not skipped,
# so a column falling OUT of this set (a future corpus update adding a
# second status/language/script value) is exactly as visible as one
# falling in.
KNOWN = {
    "doc_number": "fully_dead -- no real act-serial-number source in this project (2026-12-15)",
    "tsz_codes": "uniform ('1.') -- placeholder scrape artifact (2026-12-12)",
    "status": "uniform ('in-force') -- v_act_currency/derived_status exists because of this",
    "language": "uniform ('uz') -- single-language corpus by design, not a gap",
    "script": "uniform ('latin') -- current-day Uzbek Latin script, not a gap",
}

# Not categorical by intent -- excluded from the degeneracy question.
NOT_CATEGORICAL = {"doc_id", "n_tokens"}


def scalar_degeneracy(table: pa.Table, name: str) -> tuple[int, int] | None:
    """(n_populated, n_distinct_among_populated) for a string-like column,
    or None if every value happens to be null (never true in this corpus
    today, handled anyway rather than assumed away)."""
    col = table.column(name)
    if col.null_count == len(col):
        return 0, 0
    non_null = col.drop_null()
    is_empty = pc.equal(non_null, "")
    populated = pc.filter(non_null, pc.invert(is_empty))
    n_populated = len(populated)
    n_distinct = pc.count_distinct(populated).as_py() if n_populated else 0
    return n_populated, n_distinct


def list_degeneracy(table: pa.Table, name: str) -> tuple[int, int]:
    """(n_populated_elements, n_distinct_among_populated) for a
    list<string> column, flattening across every row's own list."""
    col = table.column(name)
    flat = pc.list_flatten(col)
    non_null = flat.drop_null()
    is_empty = pc.equal(non_null, "")
    populated = pc.filter(non_null, pc.invert(is_empty))
    n_populated = len(populated)
    n_distinct = pc.count_distinct(populated).as_py() if n_populated else 0
    return n_populated, n_distinct


def classify(n_populated: int, n_distinct: int) -> str | None:
    if n_populated == 0:
        return "fully_dead"
    if n_distinct == 1:
        return "uniform"
    return None


def sweep(path: Path = PARQUET) -> dict[str, tuple[str, int, int]]:
    """column -> (verdict, n_populated, n_distinct) for every flagged
    string-like/list<string> column."""
    table = pq.read_table(path)
    flagged: dict[str, tuple[str, int, int]] = {}
    for field in table.schema:
        name = field.name
        if name in NOT_CATEGORICAL:
            continue
        type_str = str(field.type)
        if type_str.startswith("list"):
            n_pop, n_dist = list_degeneracy(table, name)
        elif "string" in type_str:
            result = scalar_degeneracy(table, name)
            if result is None:
                continue
            n_pop, n_dist = result
        else:
            continue
        verdict = classify(n_pop, n_dist)
        if verdict:
            flagged[name] = (verdict, n_pop, n_dist)
    return flagged


def main() -> int:
    flagged = sweep()
    print(f"swept the raw parquet's string-like/list<string> columns "
          f"(excluding {sorted(NOT_CATEGORICAL)}, not categorical by intent)")

    if not flagged:
        print("no degenerate column found")
        return 0

    print(f"\n{len(flagged)} degenerate column(s) found:")
    for name, (verdict, n_pop, n_dist) in sorted(flagged.items()):
        known_note = KNOWN.get(name)
        tag = "known, see module docstring" if known_note else "** NEW, not previously recorded **"
        print(f"  {name:20s} {verdict:12s} populated={n_pop:6d} distinct={n_dist:3d}   [{tag}]")
        if known_note:
            print(f"      {known_note}")

    unexplained = sorted(set(flagged) - set(KNOWN))
    if unexplained:
        print(f"\n{len(unexplained)} flagged column(s) not in this script's own KNOWN "
              f"registry -- needs a human read and either an explanation added to "
              f"KNOWN/the module docstring, or an actual fix: {unexplained}")
        return 1

    missing_known = sorted(set(KNOWN) - set(flagged))
    if missing_known:
        print(f"\n{len(missing_known)} column(s) in KNOWN no longer flagged -- a real "
              f"corpus update must have added genuine variation; the module docstring's "
              f"explanation is now stale and should be removed or re-verified: {missing_known}")
        return 1

    return 0


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
