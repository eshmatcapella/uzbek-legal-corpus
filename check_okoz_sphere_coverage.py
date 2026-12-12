"""Fifteenth Cleanup check: does the owner-supplied OKOZ classifier markdown
(okoz/okoz_classifier.md) actually document every OKOZ sphere the raw corpus
itself uses, or only a subset -- the same "hand-maintained vocabulary looks
complete, isn't" shape check_enum_completeness.py already catches between
Python literals and corpus.duckdb's live schema, but one layer further
upstream: between the hand-supplied markdown SOURCE and the raw parquet's
own independent classification signal, neither of which that check can see
(it only pulls scalar VARCHAR columns off corpus.duckdb's base tables;
okoz_codes/tsz_codes are LIST<VARCHAR> columns in the raw parquet that never
even get loaded into corpus.duckdb except as norm_unit.okoz_codes_doc, a
General-Part-only diagnostic column already flagged dead by
check_dead_columns.py). This is "untried territory" the 2026-12-08 Cleanup
rotation's own "Next" pointer named but didn't scope: look at the markdown
source or the parquet's own okoz/structure columns for an analogous gap.

Method: parse okoz/okoz_classifier.md via okoz_parser.parse_okoz() to get
the documented sphere set (level-1 nodes, codes 'NN.00.00.00'). Separately,
read the raw parquet's okoz_codes column directly (it is never loaded into
corpus.duckdb for the 53,787 non-Civil-Code rows, so there is no DB table to
query this from) and extract the real sphere-code set actually in use
corpus-wide. The raw format is 'D.NN.00.00.00' (5 dot-segments: a leading
single-digit tag -- 100% of 54,173 rows' worth of codes carry '1' here, so
this check doesn't attempt to interpret it, just strips it) with the real
2-digit OKOZ sphere number in the second segment. Flag any sphere present in
the raw data but absent from the markdown (a true completeness gap in the
owner-supplied source, not a code bug -- nothing in this project's own
pipeline fabricates classifier content, so a missing sphere is recorded
here, not invented). Also flags the reverse (a documented sphere with zero
real corpus usage), purely informational.

Finding, 2026-12-12: the raw corpus's okoz_codes field uses sphere numbers
01-21 (21 distinct spheres, confirmed format-clean: every one of the real
21 distinct code values corpus-wide matches 'D.NN.00.00.00' exactly, 0
anomalies); okoz/okoz_classifier.md (and okoz_parser.py's own self-test,
which hardcodes "19 spheres") documents only 01-19. Spheres 20 and 21 are
completely undocumented -- 0 nodes, 0 labels, nothing an okoz_assignment
mapping could ever point at. Real-world scope: 2,232 documents corpus-wide
carry sphere 20 and/or 21 (a mix of resolutions/orders/laws spanning health,
environment, defence-adjacent topics -- a quick title sample shows nothing
civil-law-shaped). Zero live impact on this project's own OKOZ build
confirmed directly: both Civil Code docs (-111189 General Part, -180552
Special Part) carry only {01, 03, 11} and {03} respectively, nowhere near
20/21, and build_okoz.py's MAPPING only ever targets sphere 03 nodes. Not
fixed -- fixing it would mean fabricating two spheres' worth of real
official OKOZ classifier content this project has no source for, which is
the project owner's call, not this script's. Recorded as a permanent,
currently-zero-impact gap; this check will re-flag it (and anything new of
the same shape) every time this rotation re-runs it, rather than letting it
rediscover silently once and then drift unnoticed the way several
Python-literal-vs-schema gaps did before check_enum_completeness.py existed.

Side finding from the same probe, recorded for context only (not itself a
gap this check tracks going forward): tsz_codes, the sibling raw list
column, is NOT an independent classification signal at all -- every one of
its 52,008 non-empty occurrences corpus-wide is the single literal string
'1.', a placeholder/truncated scrape artifact carrying zero real
information. This explains, independently of check_dead_columns.py's own
schema-level finding, why nothing in this pipeline has ever built anything
on top of it: there is nothing there to build on.
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq

import okoz_parser

ROOT = Path(__file__).resolve().parent
PARQUET = ROOT / "articles" / "train-00000-of-00001.parquet"

RE_RAW_CODE = re.compile(r"^\d+\.(\d{2})\.\d{2}\.\d{2}\.\d{2}$")


def documented_spheres() -> set[str]:
    """2-digit sphere numbers the markdown classifier actually defines."""
    nodes = okoz_parser.parse_okoz()
    out = set()
    for n in nodes:
        if n.level == 1:
            out.add(n.code.split(".")[0])
    return out


def raw_sphere_usage(path: Path = PARQUET) -> tuple[Counter, int]:
    """sphere -> distinct-doc count, plus a count of format anomalies."""
    table = pq.read_table(path, columns=["doc_id", "okoz_codes"])
    doc_ids = table["doc_id"].to_pylist()
    code_lists = table["okoz_codes"].to_pylist()
    docs_by_sphere: dict[str, set[int]] = {}
    anomalies = 0
    for doc_id, codes in zip(doc_ids, code_lists):
        if not codes:
            continue
        for code in codes:
            m = RE_RAW_CODE.match(code)
            if not m:
                anomalies += 1
                continue
            docs_by_sphere.setdefault(m.group(1), set()).add(doc_id)
    counts = Counter({sphere: len(docs) for sphere, docs in docs_by_sphere.items()})
    return counts, anomalies


def tsz_degenerate_check(path: Path = PARQUET) -> tuple[int, set[str]]:
    table = pq.read_table(path, columns=["tsz_codes"])
    distinct: set[str] = set()
    n_nonempty = 0
    for codes in table["tsz_codes"].to_pylist():
        if codes:
            n_nonempty += 1
            distinct.update(codes)
    return n_nonempty, distinct


def main() -> int:
    documented = documented_spheres()
    raw_counts, anomalies = raw_sphere_usage()
    real = set(raw_counts)

    missing = sorted(real - documented)
    unused = sorted(documented - real)

    print(f"okoz_classifier.md documents {len(documented)} sphere(s); "
          f"raw corpus okoz_codes uses {len(real)} sphere(s) "
          f"({anomalies} format anomal{'y' if anomalies == 1 else 'ies'})")

    if missing:
        print(f"\n{len(missing)} sphere(s) used by the raw corpus but NOT in the markdown "
              f"classifier (needs the project owner's real OKOZ source to fix, not invented here):")
        for s in missing:
            print(f"  sphere {s}: {raw_counts[s]} distinct doc(s)")
    else:
        print("\nevery raw-corpus sphere is documented in the markdown classifier")

    if unused:
        print(f"\n{len(unused)} documented sphere(s) with zero real corpus usage (informational): "
              f"{', '.join(unused)}")

    n_tsz, tsz_values = tsz_degenerate_check()
    print(f"\ntsz_codes: {n_tsz} non-empty row(s), {len(tsz_values)} distinct value(s) "
          f"({'degenerate placeholder only' if tsz_values == {'1.'} else sorted(tsz_values)})")

    return 0


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
