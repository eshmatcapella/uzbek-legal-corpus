#!/usr/bin/env python
"""
Corpus-wide recall check for citation_extractor.py's core surface forms.

citation_extractor.py ships 22 self-tests, but those run on synthetic/curated
phrasings, not the actual corpus. This script builds an independent, much
simpler "naive" detector for the two most common surface forms (a bare digit
immediately before "-modda" or "-bob") and checks every "Fuqarolik kodeksi"
anchor occurrence in the full 54,173-row raw parquet: does the real extractor
account for every number the naive detector finds in the same citation clause?

The naive detector is deliberately dumber than the real one — no list/range
handling — so it undercounts on its own; the check is one-directional (every
naive hit must be explained by some extracted citation), not a full diff.
It reproduces the extractor's own exclusion rules via `cx.is_stop()`
(RE_STOP/RE_STOP_ABBR unconditionally, RE_STOP_QONUN_BARE gated by
RE_QONUN_SELF/RE_ACT_QUALIFIER/direct-attachment, RE_STOP_KODEKSNING gated by
RE_ACT_QUALIFIER and the row's own `doc_type`) so a naive hit inside another
act's own citation (e.g. "FPK 75-moddasi", or a `doc_type='code'` row's own
"mazkur Kodeksning N-moddasi" self-reference to a DIFFERENT code) is not
flagged as a miss. Before 2026-11-30 this only checked RE_STOP/RE_STOP_ABBR
by hand and never passed `doc_type` to `cx.extract()` either — see
`check_recall()`'s own docstring and DAILY_REVIEW.md 2026-11-30 for the
20-article/6-chapter false-miss baseline that staleness had been producing.
RE_STOP_QONUN_BARE's own gate (2026-12-14) needed a dedicated direct check
here rather than reusing the generic truncate-and-probe pattern the other
three regexes share — see `check_recall()`'s own inline comment for why.

Where corpus.duckdb already runs the same extractor over both `article_text`
and `cross_references` (see build_links.py), an earlier hypothesis was that
disagreement between the two fields' extracted citations on the same row
would itself be a recall signal (see DAILY_REVIEW.md, backlog "Data currency"
-> "Extractor recall/precision"). That turned out false: `cross_references`
is LexUZ's own editorial commentary pointing at topically related provisions
in OTHER laws, not a restatement of what `article_text` says, so the two
fields disagree ~99.5% of the time by design, not by extractor failure (see
the "cross-reference disagreement" section below, kept for the record).

2026-09-04 extended this to the anchor forms the first pass didn't cover
(see DAILY_REVIEW.md Active threads): the article/chapter checks below now
scan windows opened by ANY anchor kind (`Fuqarolik kodeksi`, the FK alias,
and "ushbu/shu/mazkur Kodeks" self-reference), using citation_extractor's
own anchor-finding so window boundaries match `extract()` exactly instead of
being recomputed against only the `Fuqarolik kodeksi` phrase (2026-11-23:
switched from the bare `_anchors()` to the public `scan_anchors()` wrapper,
which blanks naming parentheticals first the same way `extract()` itself
does internally -- `_anchors()` alone on raw text can still return a
spurious anchor the real extractor would never open a window from; see
`citation_extractor.py::scan_anchors()`'s own docstring and DAILY_REVIEW.md,
Cleanup, 2026-11-23, for the corpus-wide measurement showing this script's
own window/naive-hit counts shift accordingly with zero new misses). That also adds
a qism/band ATTACHMENT check: not "was the article found" (already measured
clean) but "when a qism/band clause follows a found article citation, does
the extractor actually attach it to `Citation.qism`". That check exposed a
real gap — the attachment logic only fired for the genitive "moddasining"
suffix, silently dropping the qism/band on the far more common bare
"moddasi ..." construction ("...moddasi uchinchi qismiga muvofiq"). Fixed in
citation_extractor.py (RE_QISM_BLOCK-gated attachment for non-"sining"
suffixes); see the Log entry for the measured before/after and the
false-positive risk (list continuations like "185-moddasi, 186-moddasi
toʻqqizinchi qismi") that the gate exists to reject.

Run: python measure_extractor_recall.py
"""
from __future__ import annotations

import re

import duckdb

import citation_extractor as cx

PARQUET = "articles/train-00000-of-00001.parquet"
FIELDS = ("article_text", "cross_references", "amendment_note")

RE_NAIVE_MODDA = re.compile(r"(\d{1,5})\s*[-–—]\s*modda", re.IGNORECASE)
RE_NAIVE_BOB = re.compile(r"(\d{1,3})\s*[-–—]\s*bob", re.IGNORECASE)
# A list continuation ("23, 27 va ") immediately before a naive match: the
# real extractor's RE_CLAUSE consumes a whole "OK 23, 27 va 28-moddalari"
# list as ONE clause, so its own RE_SHORT_OTHER_CODE check (against the
# clause's start, i.e. right after "OK") sees the abbreviation directly --
# but the naive regex above only ever matches the single bare number
# attached to "-modda" (here, just "28"), with the earlier list items and
# their separators sitting between "OK" and this match. Stripped off before
# the RE_SHORT_OTHER_CODE lookback in _other_code_before() below, so a
# list's abbreviation is still found no matter how many items precede the
# naive match.
RE_LIST_CONTINUATION = re.compile(r"(?:\d+\s*(?:,|va|hamda|[-–—]+)\s*)*$")


def _other_code_before(scoped: str, start: int) -> bool:
    pre = scoped[max(0, start - 40):start]
    m = RE_LIST_CONTINUATION.search(pre)
    if m:
        pre = pre[:m.start()]
    return bool(cx.RE_SHORT_OTHER_CODE.search(pre))


def load_rows(con):
    raw = f"read_parquet('{PARQUET}', file_row_number=true)"
    rows = con.execute(f"""
        SELECT file_row_number, doc_id, doc_type, article_text, cross_references, amendment_note
        FROM {raw}
        WHERE regexp_matches(lower(coalesce(article_text,'') || ' ' || coalesce(cross_references,'')
                                   || ' ' || coalesce(amendment_note,'')), 'kodeks|\\bfk\\b')
    """).fetchall()
    # Widened 2026-12-20, same lockstep as build_links.py's own alias_docs
    # comment (dash-based "(keyingi matnlarda -- FK)" self-definition idiom).
    alias_docs = {r[0] for r in con.execute(f"""
        SELECT DISTINCT doc_id FROM {raw}
        WHERE regexp_matches(coalesce(article_text, ''), 'bundan buyon matnda FK deb|[-\u2013\u2014]\\s*FK\\)')
    """).fetchall()}
    return rows, alias_docs


def check_recall(rows, alias_docs, naive_re, target_kinds, number_of) -> dict:
    """Scan windows opened by ANY anchor kind (Fuqarolik kodeksi, the FK alias,
    and the self-reference form), using citation_extractor's own
    `scan_anchors()` and the same next-anchor window limit `extract()` uses,
    so a naive hit is always checked against the citation(s) that could
    actually explain it.

    The scoping cutoff below calls `cx.is_stop()` -- the exact same
    three-part stop test (RE_STOP/RE_STOP_ABBR unconditionally, then
    RE_STOP_KODEKSNING gated by RE_ACT_QUALIFIER and `doc_type`) `extract()`
    itself applies internally -- rather than re-checking only RE_STOP/
    RE_STOP_ABBR by hand. Before 2026-11-30 this used the bare two-regex
    version and never passed `doc_type` to `cx.extract()` either, which
    together manufactured a steady, wrongly-nonzero "real misses" baseline
    (20 article-level + 6 chapter-level, unchanged since at least
    2026-11-23): every one was either (a) a `doc_type='code'` row where
    "mazkur/ushbu Kodeksning N" genuinely names a DIFFERENT code (the
    citing code's own self-reference, not the Civil Code) that the real,
    properly-`doc_type`-aware extractor already correctly excludes, or (b)
    a `doc_type` of `law`/`constitution` where the naive checker's own
    `extract()` call, lacking `doc_type`, fell back to the conservative
    `None` default and incorrectly flagged an already-correct recovery as
    missed. See DAILY_REVIEW.md 2026-11-30 for the full row-by-row trace."""
    windows = naive_total = extracted_total = 0
    misses = []
    by_anchor: dict[str, int] = {}
    for row_id, doc_id, doc_type, art_text, cross_ref, amend in rows:
        texts = {"article_text": art_text, "cross_references": cross_ref, "amendment_note": amend}
        is_code = doc_id in (cx.DOC_GENERAL, cx.DOC_SPECIAL)
        allow_alias = doc_id in alias_docs
        for field in FIELDS:
            text = texts[field]
            if not text:
                continue
            anchors = cx.scan_anchors(text, allow_fk_alias=allow_alias, is_the_code=is_code)
            if not anchors:
                continue
            citations = cx.extract(text, allow_fk_alias=allow_alias, is_the_code=is_code, doc_type=doc_type)
            for i, (a_start, a_end, kind) in enumerate(anchors):
                # Matches extract()'s own scan bound (no more flat +WINDOW
                # cap as of 2026-12-03 -- see citation_extractor.py's fix).
                limit = anchors[i + 1][0] if i + 1 < len(anchors) else len(text)
                window_text = text[a_end:limit]
                # Earliest position where `cx.is_stop()` -- the real stop
                # test, not a reimplementation of it -- already sees a stop
                # in the gap up to there. RE_STOP/RE_STOP_ABBR/RE_STOP_KODEKSNING
                # match starts are exactly the only positions where `is_stop`
                # can newly become true, so trying each regex's *first* match
                # (once it's fully included) finds the single earliest cutoff
                # without scanning every character position.
                candidates = []
                for regex in (cx.RE_STOP, cx.RE_STOP_ABBR, cx.RE_STOP_KODEKSNING):
                    m = regex.search(window_text)
                    if m and cx.is_stop(window_text[:m.end()], doc_type):
                        candidates.append(m.start())
                # RE_STOP_QONUN_BARE can't use the same truncate-at-m.end()
                # probe as the other three: its own gating (see that regex's
                # comment) depends on what comes AFTER the match too (is it
                # directly attached to the clause it names?), and
                # window_text[:m.end()] throws that away before is_stop() ever
                # sees it -- the exact same "scoped" staleness shape the
                # is_own_heading()/_other_code_before() mirrors just below
                # already guard against, just for a forward- instead of
                # backward-looking condition. Checked directly here instead,
                # mirroring RE_STOP_QONUN_BARE's own three conditions against
                # the real, untruncated text.
                for m in cx.RE_STOP_QONUN_BARE.finditer(window_text):
                    before = window_text[:m.start()]
                    after = window_text[m.end():].lstrip()
                    if (cx.RE_QONUN_SELF.search(before) or cx.RE_ACT_QUALIFIER.search(before)
                            or after[:1].isdigit()):
                        candidates.append(m.start())
                cutoff = min(candidates) if candidates else len(window_text)
                scoped = window_text[:cutoff]
                # Mirror extract()'s own 2026-12-03 is_own_heading() exclusion
                # (a bare "<N>-modda." immediately before a period is this
                # citing document's own next heading, not a citation, UNLESS
                # it's a tabular registry row's own serial number before it)
                # -- bob/paragraf never exercise this shape (measured 0
                # corpus-wide, see citation_extractor.py), so it's scoped to
                # the modda regex specifically. Without this, every one of
                # the 46 real headings the fix suppresses would report here
                # as a false "real miss" instead of 0, the same staleness
                # shape the 2026-11-30 fix above already found once.
                # Mirror extract()'s 2026-12-06 RE_SHORT_OTHER_CODE exclusion
                # (a different code's own 2-letter abbreviation -- MK, SK,
                # OK, GK -- directly in front of a clause claims just that
                # number, via a local skip, not a window-wide `is_stop()`
                # break) -- same precedent as the is_own_heading() mirror
                # just below. Without this, every one of the 15 citations
                # that fix correctly stops attributing to the Code would
                # report here as a false "real miss" instead of 0.
                if naive_re is RE_NAIVE_MODDA:
                    naive_nums = {int(m.group(1)) for m in naive_re.finditer(scoped)
                                  if not cx.is_own_heading(scoped, m.start(), m.end())
                                  and not _other_code_before(scoped, m.start())}
                else:
                    naive_nums = {int(m.group(1)) for m in naive_re.finditer(scoped)
                                  if not _other_code_before(scoped, m.start())}
                if not naive_nums:
                    continue
                windows += 1
                by_anchor[kind] = by_anchor.get(kind, 0) + 1
                naive_total += len(naive_nums)
                ex_nums = {number_of(c) for c in citations
                           if c.anchor == kind and a_end <= c.start < limit and c.target_kind in target_kinds}
                extracted_total += len(ex_nums)
                missing = naive_nums - ex_nums
                if missing:
                    misses.append((row_id, field, kind, sorted(missing), scoped[:200]))
    return {
        "windows": windows, "naive_total": naive_total,
        "extracted_total": extracted_total, "misses": misses, "windows_by_anchor": by_anchor,
    }


def check_qism_band_attachment(rows, alias_docs) -> dict:
    """Recall for the qism/band ATTACHMENT (not the article number itself,
    already checked clean above): among single-article citations, whenever a
    qism/band clause immediately follows (RE_QISM matches the tail, and
    nothing in RE_QISM_BLOCK's sense suggests it belongs to a later citation
    in a list), does the extractor actually set Citation.qism? This is a
    live regression guard for the 2026-09-04 fix in citation_extractor.py:
    the attachment used to fire only for the genitive "moddasining" suffix,
    silently dropping the far more common bare "moddasi ..." construction."""
    checked = 0
    misses = []
    for row_id, doc_id, doc_type, art_text, cross_ref, amend in rows:
        texts = {"article_text": art_text, "cross_references": cross_ref, "amendment_note": amend}
        is_code = doc_id in (cx.DOC_GENERAL, cx.DOC_SPECIAL)
        allow_alias = doc_id in alias_docs
        for field in FIELDS:
            text = texts[field]
            if not text:
                continue
            citations = cx.extract(text, allow_fk_alias=allow_alias, is_the_code=is_code, doc_type=doc_type)
            for c in citations:
                if c.target_kind != "article" or c.listing != "single":
                    continue
                tail = text[c.end: c.end + 60]
                m = cx.RE_QISM.search(tail)
                if not m or cx.RE_QISM_BLOCK.search(tail[:m.start()]):
                    continue
                checked += 1
                if c.qism is None:
                    misses.append((row_id, field, c.article, tail[:70]))
    return {"checked": checked, "misses": misses}


def check_cross_reference_disagreement(con) -> dict:
    """Record of the falsified hypothesis: does cross_references name an article
    that article_text mining on the SAME row misses entirely? (It almost always
    does, because the two fields describe different things — see module docstring.)"""
    q = """
        WITH art AS (
            SELECT DISTINCT src_row_id, source_field, dst_article_number
            FROM link_edge
            WHERE dst_kind = 'article' AND dst_doc_id IN (-111189, -180552)
                  AND dst_article_number IS NOT NULL
        ),
        cr AS (SELECT src_row_id, dst_article_number FROM art WHERE source_field = 'cross_references'),
        txt AS (SELECT src_row_id, dst_article_number FROM art WHERE source_field = 'article_text')
        SELECT count(*), count(*) FILTER (WHERE txt.src_row_id IS NULL)
        FROM cr LEFT JOIN txt USING (src_row_id, dst_article_number)
    """
    total_cr, cr_only = con.execute(q).fetchone()
    return {"total_cross_ref_article_citations": total_cr, "with_no_article_text_match": cr_only}


def main() -> int:
    con = duckdb.connect("corpus.duckdb", read_only=True)
    rows, alias_docs = load_rows(con)
    print(f"candidate rows (mention 'kodeks' or standalone FK): {len(rows)}\n")

    print("=== article-level recall (naive 'N-modda' vs extractor), all anchor kinds ===")
    r1 = check_recall(rows, alias_docs, RE_NAIVE_MODDA, {"article"},
                       lambda c: int(c.article.split("-")[0]))
    print(f"  anchor windows with a naive hit: {r1['windows']}  (by anchor kind: {r1['windows_by_anchor']})")
    print(f"  naive numbers: {r1['naive_total']}  |  extractor numbers: {r1['extracted_total']}")
    print(f"  real misses: {len(r1['misses'])}")
    for miss in r1["misses"]:
        print(f"    {miss}")

    print("\n=== chapter/section-level recall (naive 'N-bob' vs extractor), all anchor kinds ===")
    r2 = check_recall(rows, alias_docs, RE_NAIVE_BOB, {"chapter", "section"},
                       lambda c: c.struct_number)
    print(f"  anchor windows with a naive hit: {r2['windows']}  (by anchor kind: {r2['windows_by_anchor']})")
    print(f"  naive numbers: {r2['naive_total']}  |  extractor numbers: {r2['extracted_total']}")
    print(f"  real misses: {len(r2['misses'])}")
    for miss in r2["misses"]:
        print(f"    {miss}")

    print("\n=== qism/band attachment recall (single-article citations) ===")
    r4 = check_qism_band_attachment(rows, alias_docs)
    print(f"  citations checked (unambiguous qism/band tail present): {r4['checked']}")
    print(f"  attachment misses: {len(r4['misses'])}")
    for miss in r4["misses"][:20]:
        print(f"    {miss}")

    print("\n=== cross-reference disagreement (falsified hypothesis, kept for the record) ===")
    r3 = check_cross_reference_disagreement(con)
    pct = r3["with_no_article_text_match"] / r3["total_cross_ref_article_citations"]
    print(f"  cross_references-sourced article citations: {r3['total_cross_ref_article_citations']}")
    print(f"  with no matching article_text citation on the same row: "
          f"{r3['with_no_article_text_match']} ({pct:.1%})")
    print("  -> not a recall signal: cross_references points at topically related")
    print("     provisions in OTHER acts, not a restatement of article_text.")

    con.close()
    total_misses = len(r1["misses"]) + len(r2["misses"]) + len(r4["misses"])
    return 0 if total_misses == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
