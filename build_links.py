#!/usr/bin/env python
"""
M2 — Build the realization graph: which acts realize which Civil Code norms.

Reads the raw parquet (never writes to it), runs citation_extractor over every
candidate row, resolves each citation onto a norm unit or structural node, and
writes link_edge into corpus.duckdb.

An edge always means "src references dst".  Whether that is *realization* is
derived, not asserted: hierarchy_rel compares the citing act's tier against the
Code's, so a Cabinet resolution citing Article 49 is 'below' (it realizes the
norm) while another code citing it is 'same'.
"""
from __future__ import annotations

import difflib
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import duckdb

import citation_extractor as cx

ROOT = Path(__file__).resolve().parent
PARQUET = ROOT / "articles" / "train-00000-of-00001.parquet"
DB_PATH = ROOT / "corpus.duckdb"

CC_DOCS = (cx.DOC_GENERAL, cx.DOC_SPECIAL)
CC_TIER = 2
UNCLASSIFIED_TIER = 9
BATCH = 5000

SOURCE_FIELDS = ("article_text", "cross_references", "amendment_note")

# What KIND of thing the citation was mined from.  This is the distinction that
# matters legally: only `normative` evidence is the act itself invoking the Code.
# `cross_references` is LexUZ's editorial apparatus — a professional's pointer
# ("LexUZ sharhiQarang: ...") interleaved with version history ("Oldingi tahrirga
# qarang."), which is good evidence that two provisions are related but is NOT
# the act speaking.  `amendment_note` is legislative history about the text.
EVIDENCE_KIND = {
    "article_text": "normative",
    "cross_references": "editorial",
    "amendment_note": "amendment",
}

# Confidence that the edge is a correctly extracted, correctly resolved citation.
# The act's own words outrank an editorial pointer: a curated link tells you the
# editor saw a connection, not that the act realizes the norm.
BASE_CONFIDENCE = {
    ("article_text", "article"): 0.90,
    ("article_text", "chapter"): 0.85,
    ("article_text", "section"): 0.85,
    ("article_text", "part"): 0.85,
    ("article_text", "act"): 0.40,
    ("cross_references", "article"): 0.80,
    ("cross_references", "chapter"): 0.75,
    ("cross_references", "section"): 0.75,
    ("cross_references", "part"): 0.75,
    ("cross_references", "act"): 0.40,
    ("amendment_note", "article"): 0.60,
    ("amendment_note", "chapter"): 0.55,
    ("amendment_note", "section"): 0.55,
    ("amendment_note", "part"): 0.55,
    ("amendment_note", "act"): 0.30,
}

# Roman numerals only ever go up to the Code's own 6 parts (I..VI) today;
# this covers that with headroom for a future restructuring, same subtractive
# algorithm as citation_extractor._roman() in reverse.
_ROMAN_DIGITS = ((50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))


def _int_to_roman(n: int) -> str:
    out = []
    for value, sym in _ROMAN_DIGITS:
        count, n = divmod(n, value)
        out.append(sym * count)
    return "".join(out)

# LexUZ's editorial furniture, stripped from displayed evidence so the reader
# sees the citation and not the site's chrome.  Kept out of `evidence` itself:
# that column stays byte-faithful to the source for provenance.
RE_APPARATUS = re.compile(
    r"(Oldingi tahrirga qarang\.?|LexUZ sharhi|Batafsil maʼlumot uchun|"
    r"Qarang:|Мазкур|\(Qarang:.*?\))",
    re.IGNORECASE,
)


def clean_evidence(text: str) -> str:
    return re.sub(r"\s{2,}", " ", RE_APPARATUS.sub(" ", text)).strip(" .;,")


def _sub_map(pattern: re.Pattern, repl: str, s: str) -> tuple[str, list[int]]:
    """pattern.sub(repl, s) (repl a plain literal, no backreferences), plus
    idx_map: idx_map[i] for i in 0..len(s) is where original index i lands in
    the new string. An index inside a matched span maps to the start of that
    match's own replacement -- the one convention every caller below needs,
    since the offsets we ever remap through this (a citation's own start/end)
    never fall inside an apparatus phrase or a whitespace run, only beside one.
    """
    idx_map = [0] * (len(s) + 1)
    out: list[str] = []
    pos = out_len = 0
    for m in pattern.finditer(s):
        ms, me = m.span()
        if ms < pos:
            continue  # defensive: overlapping match, shouldn't occur for our patterns
        seg = s[pos:ms]
        out.append(seg)
        for k in range(pos, ms):
            idx_map[k] = out_len + (k - pos)
        out_len += len(seg)
        out.append(repl)
        for k in range(ms, me):
            idx_map[k] = out_len
        out_len += len(repl)
        pos = me
    seg = s[pos:]
    out.append(seg)
    for k in range(pos, len(s)):
        idx_map[k] = out_len + (k - pos)
    out_len += len(seg)
    idx_map[len(s)] = out_len
    return "".join(out), idx_map


_RE_WS = re.compile(r"\s+")
_RE_WS2 = re.compile(r"\s{2,}")
_STRIP_CHARS = " .;,"


def locate_clean_span(text: str, start: int, end: int, pad: int = 90
                       ) -> tuple[str, str, int | None, int | None]:
    """Re-derive, from the raw field `text` and a citation's own [start, end)
    span within it, the same span's offsets inside `clean_evidence(_evidence(
    text, start, end))` -- i.e. into the exact string both apps display --
    by mirroring each of the two lossy transforms (pad-crop+whitespace-
    collapse, then apparatus-stripping) step for step and carrying the
    span's two endpoints through each one. Returns (evidence, evidence_clean,
    clean_start, clean_end); the last two are None if the span collapses to
    empty (e.g. it was entirely inside stripped apparatus text -- not expected
    for a real citation span, but degrade rather than guess).
    """
    crop_start = max(0, start - pad)
    crop = text[crop_start: end + pad]
    evidence0, map_b = _sub_map(_RE_WS, " ", crop)
    lstrip_amt = len(evidence0) - len(evidence0.lstrip())
    evidence = evidence0.strip()
    ev_len = len(evidence)

    def to_evidence(p: int) -> int:
        return max(0, min(ev_len, map_b[p] - lstrip_amt))

    s1, e1 = to_evidence(start - crop_start), to_evidence(end - crop_start)

    apparatus_stripped, map_d = _sub_map(RE_APPARATUS, " ", evidence)
    collapsed2, map_e = _sub_map(_RE_WS2, " ", apparatus_stripped)
    l2 = 0
    while l2 < len(collapsed2) and collapsed2[l2] in _STRIP_CHARS:
        l2 += 1
    r2 = len(collapsed2)
    while r2 > l2 and collapsed2[r2 - 1] in _STRIP_CHARS:
        r2 -= 1
    evidence_clean = collapsed2[l2:r2]
    clean_len = len(evidence_clean)

    def to_clean(p: int) -> int:
        return max(0, min(clean_len, map_e[map_d[p]] - l2))

    cs, ce = to_clean(s1), to_clean(e1)
    if cs is None or ce is None or cs >= ce:
        return evidence, evidence_clean, None, None
    return evidence, evidence_clean, cs, ce


def log(msg: str = "") -> None:
    print(msg, flush=True)


def main() -> int:
    run_id = datetime.now(timezone.utc).strftime("m2-%Y%m%dT%H%M%SZ")
    con = duckdb.connect(str(DB_PATH))

    con.execute("""
        CREATE OR REPLACE TABLE link_edge (
            edge_id            BIGINT PRIMARY KEY,
            run_id             VARCHAR,
            -- citing side
            src_row_id         BIGINT,
            src_doc_id         BIGINT,
            src_doc_type       VARCHAR,
            src_tier           INTEGER,
            src_article_number VARCHAR,
            -- cited side
            dst_kind           VARCHAR,   -- article | chapter | section | part | act
            dst_doc_id         BIGINT,
            dst_article_number VARCHAR,
            dst_norm_id        VARCHAR,
            dst_struct_node_id VARCHAR,
            dst_qism           VARCHAR,   -- article part/point as cited, for a finer grain later
            dst_ambiguous      BOOLEAN,
            dst_dangling       BOOLEAN,   -- cites an article the current corpus no longer has
            -- interpretation
            hierarchy_rel      VARCHAR,   -- below | same | above | self
            relation           VARCHAR,   -- realizes | cites | internal
            -- provenance
            anchor             VARCHAR,
            listing            VARCHAR,
            source_field       VARCHAR,
            evidence_kind      VARCHAR,   -- normative | editorial | amendment
            method             VARCHAR,
            confidence         DOUBLE,
            evidence           VARCHAR,   -- byte-faithful to the source
            evidence_clean     VARCHAR,   -- LexUZ apparatus stripped, for display
            ev_start           INTEGER,
            ev_end             INTEGER,
            ev_clean_start     INTEGER,   -- same span, offset into evidence_clean
            ev_clean_end       INTEGER,   -- (for exact-span highlighting in the UI)
            validated_by       VARCHAR,
            validated_at       TIMESTAMPTZ
        );
    """)

    # Acts that define the "FK" abbreviation; the alias is enabled only there.
    # Extractor rotation, 2026-12-20: this regex only matched the "bundan
    # buyon matnda FK deb yuritiladi" phrasing -- but 2 docs corpus-wide
    # (-1636320, -1480290) self-define FK with a different, dash-based idiom
    # that never uses "deb" at all: "Fuqarolik kodeksining (keyingi
    # matnlarda -- FK)" / "Fuqarolik kodeksi (keyingi oʻrinlarda -- FK)".
    # Found while auditing RE_STOP's suffixed case-insensitive words (the
    # day's original task): a remove-and-diff on "qonunning" surfaced two
    # (row,field) pairs whose "+N/-1" shape (many articles gained, one
    # stale bare `act` fallback lost) matched the signature of a genuine
    # recall fix, not a correctly-firing stop -- tracing it back led here,
    # not to qonunning itself. Measured corpus-wide: a broader net
    # (any dash immediately before "FK)", no "deb" required) finds these
    # same 2 docs and zero others -- no collision risk, verified by also
    # searching for ANY dash+"FK)" shape corpus-wide with no proximity
    # requirement to "Fuqarolik kodeks" at all (still exactly these 2 rows).
    # With the gap fixed, these 2 docs' own "FKning"/"FK" mentions become
    # real anchors instead of inert text inside one earlier anchor's window
    # that a later RE_STOP trigger (e.g. "qonunning", naming a different
    # law first) would wrongly swallow via the whole-window `break` -- see
    # DAILY_REVIEW.md 2026-12-20 for the full corpus-wide measurement
    # (doc -1636320: 1->21 citations in its one row; doc -1480290: 9->56).
    raw = f"read_parquet('{PARQUET.as_posix()}', file_row_number=true)"
    alias_docs = {r[0] for r in con.execute(f"""
        SELECT DISTINCT doc_id FROM {raw}
        WHERE regexp_matches(coalesce(article_text, ''), 'bundan buyon matnda FK deb|[-\u2013\u2014]\\s*FK\\)')
    """).fetchall()}
    log(f"FK abbreviation defined by {len(alias_docs)} act(s): {sorted(alias_docs)}")

    # Resolution tables.
    norm_by_number: dict[str, list[tuple[str, int | None]]] = {}
    for norm_id, number, sup in con.execute(
        "SELECT norm_id, article_number, superscript FROM norm_unit ORDER BY src_row"
    ).fetchall():
        norm_by_number.setdefault(number, []).append((norm_id, sup))
    struct_doc = dict(con.execute("SELECT node_id, doc_id FROM struct_node").fetchall())
    tier_of = dict(con.execute("SELECT doc_id, tier FROM act").fetchall())

    # Candidate rows: anything mentioning a code at all.  Cheap filter, no recall
    # loss — every anchor the extractor knows contains "kodeks" or "FK".
    total = con.execute(f"""
        SELECT count(*) FROM {raw}
        WHERE regexp_matches(lower(coalesce(article_text,'') || ' ' || coalesce(cross_references,'')
                                   || ' ' || coalesce(amendment_note,'')), 'kodeks|\\bfk\\b')
    """).fetchone()[0]
    log(f"scanning {total} candidate rows of 54,173\n")

    # A dedicated cursor: any query issued on `con` would invalidate a result set
    # still being streamed from it.
    cur = con.cursor().execute(f"""
        SELECT file_row_number, doc_id, doc_type, article_number,
               article_text, cross_references, amendment_note
        FROM {raw}
        WHERE regexp_matches(lower(coalesce(article_text,'') || ' ' || coalesce(cross_references,'')
                                   || ' ' || coalesce(amendment_note,'')), 'kodeks|\\bfk\\b')
        ORDER BY file_row_number
    """)

    edges: list[list] = []
    edge_id = 0
    scanned = 0

    while True:
        rows = cur.fetchmany(BATCH)
        if not rows:
            break
        for row_id, doc_id, doc_type, art_no, *texts in rows:
            scanned += 1
            src_tier = tier_of.get(doc_id, 9)
            is_code = doc_id in CC_DOCS
            for field, text in zip(SOURCE_FIELDS, texts):
                for c in cx.extract(text, allow_fk_alias=doc_id in alias_docs, is_the_code=is_code,
                                     doc_type=doc_type):
                    dst_norm = dst_struct = dst_doc = dst_art = None
                    ambiguous = dangling = False
                    stored_kind = c.target_kind

                    if c.target_kind == "article":
                        dst_doc, dst_art = c.doc_id, c.article
                        if dst_doc is None:
                            continue  # article number outside the Code
                        candidates = norm_by_number.get(c.article, [])
                        # A citation writes 26-super-1 and 261 identically; the plain
                        # base article is the ordinary reading, so prefer it and flag.
                        plain = [n for n, sup in candidates if sup is None]
                        if plain:
                            dst_norm = plain[0]
                            ambiguous = len(candidates) > 1
                        elif candidates:
                            dst_norm, ambiguous = candidates[0][0], True
                        elif dst_doc == cx.DOC_GENERAL:
                            # The citing act still points at an article that has since
                            # been repealed: a real finding, kept and flagged.
                            dangling = True
                    elif c.target_kind in ("chapter", "section"):
                        node = f"C{c.struct_number}" + (f".S{c.section_number}"
                                                        if c.target_kind == "section" else "")
                        if node in struct_doc:
                            dst_struct, dst_doc = node, struct_doc[node]
                        else:
                            # The named sub-paragraph doesn't exist as a struct node
                            # today (e.g. a stale cross-reference to a
                            # pre-restructuring numbering — "2-bob, 2-paragrafi"
                            # cited when chapter 2 currently has no sub-paragraphs
                            # at all). Fall back to the chapter itself rather than
                            # dropping the edge outright, same principle as the
                            # article-level dangling fallback above — the chapter
                            # is real even though the paragraph pin isn't.
                            # Measured 2026-09-10: exactly 1 occurrence corpus-wide
                            # (see DAILY_REVIEW.md).
                            chapter_node = f"C{c.struct_number}"
                            if chapter_node not in struct_doc:
                                continue
                            dst_struct, dst_doc = chapter_node, struct_doc[chapter_node]
                            stored_kind = "chapter"
                    elif c.target_kind == "part":
                        node = f"P{_int_to_roman(c.struct_number)}"
                        if node not in struct_doc:
                            continue  # a part number the corpus doesn't have
                        dst_struct, dst_doc = node, struct_doc[node]
                    else:  # act-level
                        dst_doc = None

                    # The Code is published as two acts (General and Special Part);
                    # a reference between them is still internal to the same code.
                    # A bare mention of the Code names itself two ways -- "ushbu/
                    # mazkur Kodeks" (anchor='self_reference') or its own proper
                    # name "Fuqarolik kodeksi" (anchor='fuqarolik_kodeksi', see
                    # citation_extractor.py's 2026-11-24 comment on its bare-
                    # mention branch) -- and when the CITING act is itself the
                    # Code, either phrasing is the same trivial self-loop, not a
                    # peer-code citation (found 2026-12-05 via check_enum_
                    # completeness.py: this condition only ever checked the first
                    # phrasing, so 34 corpus-wide edges -- 28 General Part, 6
                    # Second Part, all dst_doc=NULL bare mentions -- were
                    # classified rel='cites'/hrel='same', the label this
                    # project's own app_hierarchy.py shows as "cited by a peer
                    # code", which the Code quoting its own full name is not).
                    if doc_id in CC_DOCS and (
                        dst_doc in CC_DOCS
                        or c.anchor in ("self_reference", "fuqarolik_kodeksi")
                    ):
                        rel, hrel = "internal", "self"
                    elif src_tier == UNCLASSIFIED_TIER:
                        # Act type unknown (see act.tier_note): we cannot claim it sits
                        # below the Code, so it stays out of the realization graph.
                        rel, hrel = "cites", "unknown"
                    elif src_tier > CC_TIER:
                        rel, hrel = "realizes", "below"
                    elif src_tier == CC_TIER:
                        rel, hrel = "cites", "same"
                    else:
                        rel, hrel = "cites", "above"

                    conf = BASE_CONFIDENCE[(field, stored_kind)]
                    if c.anchor == "fk_alias":
                        conf *= 0.95
                    # Ambiguous/dangling means the specific NORM is uncertain
                    # (e.g. article 261 collides textually with 26-1's
                    # concatenated superscript form; a dangling article was
                    # repealed since the citing act wrote it) — it says
                    # nothing about whether the citing act's own words are
                    # trustworthy. A normative (article_text) citation stays
                    # above cross_references' un-downgraded 'article' ceiling
                    # (0.80) even when downgraded, so this can never invert
                    # "the act's own words outrank an editorial pointer"
                    # (BASE_CONFIDENCE's own stated design, checked by
                    # verify_transfer.py's AC7 evidence-hierarchy check).
                    # Measured 2026-09-15 (see DAILY_REVIEW.md): the range-list
                    # fix below was the first time an article_text citation
                    # ever expanded onto an ambiguous article number (261, via
                    # "ushbu Kodeksning 234-352-moddalari") — every prior
                    # ambiguous/dangling edge came from cross_references, so
                    # this asymmetry was never exercised before.
                    if ambiguous:
                        conf = min(conf, 0.85 if field == "article_text" else 0.60)
                    if dangling:
                        conf = min(conf, 0.88 if field == "article_text" else 0.70)

                    # The evidence/evidence_clean stored below are untouched --
                    # same two calls as always. The new clean-text span is
                    # computed independently via locate_clean_span() and only
                    # trusted if its own evidence_clean output matches the
                    # stored one byte-for-byte; a mismatch (unexpected, but
                    # cheap to guard) degrades to NULL rather than risking a
                    # wrong highlight. See DAILY_REVIEW.md 2026-11-14.
                    ev_clean = clean_evidence(c.evidence)
                    _, check_clean, cs, ce = locate_clean_span(text, c.start, c.end)
                    if check_clean != ev_clean:
                        cs = ce = None

                    edge_id += 1
                    edges.append([
                        edge_id, run_id, row_id, doc_id, doc_type, src_tier, art_no,
                        stored_kind, dst_doc, dst_art, dst_norm, dst_struct, c.qism, ambiguous, dangling,
                        hrel, rel, c.anchor, c.listing, field, EVIDENCE_KIND[field],
                        f"explicit_citation_uz/{c.anchor}", round(conf, 3),
                        c.evidence, ev_clean, c.start, c.end, cs, ce, None, None,
                    ])
        if scanned % 5000 < BATCH:
            log(f"  {scanned}/{total} rows -> {len(edges)} edges")

    n_clean_span = sum(1 for e in edges if e[27] is not None)
    log(f"  ev_clean_start/end resolved for {n_clean_span}/{len(edges)} edges")

    con.executemany(
        "INSERT INTO link_edge VALUES (" + ",".join("?" * 31) + ")", edges
    )
    con.commit()
    log(f"\nlink_edge: {len(edges)} edges written")

    log("\nby target kind / hierarchy relation:")
    for r in con.execute("""
        SELECT dst_kind, hierarchy_rel, count(*) n, count(DISTINCT src_doc_id) acts
        FROM link_edge GROUP BY 1, 2 ORDER BY n DESC
    """).fetchall():
        log(f"  {r[0]:<8} {r[1]:<6} edges={r[2]:<6} citing acts={r[3]}")

    log("\nrealization edges by evidence kind:")
    for r in con.execute("""
        SELECT evidence_kind, count(*) n, count(DISTINCT src_doc_id) acts
        FROM link_edge WHERE hierarchy_rel = 'below' GROUP BY 1 ORDER BY n DESC
    """).fetchall():
        log(f"  {r[0]:<10} edges={r[1]:<6} acts={r[2]}")

    # ------------------------------------------------------------ provisions
    # The citing provision itself.  Without this the UI can only show the ±90
    # character evidence window, which for an editorial citation is LexUZ's
    # apparatus rather than a legal norm — you see a pointer, never the rule.
    con.execute(f"""
        CREATE OR REPLACE TABLE src_provision AS
        SELECT
            p.file_row_number          AS row_id,
            p.doc_id,
            p.article_number,
            p.article_title,
            p.article_text,
            length(p.article_text)     AS text_len,
            p.chapter                  AS chapter_raw,
            -- rows with no article number hold the whole act in one blob; the
            -- article text is then not a single provision and must be excerpted.
            (p.article_number IS NULL OR trim(p.article_number) = '') AS is_whole_act_blob
        FROM {raw} p
        WHERE p.file_row_number IN (SELECT DISTINCT src_row_id FROM link_edge)
    """)
    con.commit()
    n_prov, n_blob = con.execute(
        "SELECT count(*), count(*) FILTER (WHERE is_whole_act_blob) FROM src_provision"
    ).fetchone()
    log(f"\nsrc_provision: {n_prov} citing provisions "
        f"({n_blob} are whole-act blobs with no article number)")

    # One row per (General Part article, realizing act): the pyramid's data source.
    con.execute(f"""
        CREATE OR REPLACE VIEW v_realization AS
        SELECT
            n.norm_id, n.article_number, n.article_base, n.superscript,
            n.article_title_uz, n.article_title_en, n.struct_node_id,
            e.src_doc_id, a.doc_title AS src_doc_title, e.src_doc_type, e.src_tier,
            a.doc_date AS src_doc_date, a.source_url AS src_url,
            -- LexUZ's own per-act scrape date, carried into `act` since the first
            -- build but never surfaced: `status` is 'in-force' for all 24,267 acts
            -- (see repeal_clause below), so this is the only signal the reader has
            -- for how old a realizing act's captured text actually is.
            a.version_date AS src_version_date,
            e.src_article_number, e.dst_qism,
            e.relation, e.hierarchy_rel, e.source_field, e.evidence_kind,
            e.confidence, e.evidence, e.evidence_clean,
            e.ev_clean_start, e.ev_clean_end,
            -- the realizing norm itself, so the reader sees a rule not a pointer
            v.article_number AS src_prov_number,
            v.article_title  AS src_prov_title,
            v.article_text   AS src_prov_text,
            v.is_whole_act_blob AS src_prov_is_blob,
            e.dst_ambiguous, e.validated_by, e.edge_id
        FROM norm_unit n
        JOIN link_edge e ON e.dst_norm_id = n.norm_id
        JOIN act a       ON a.doc_id = e.src_doc_id
        LEFT JOIN src_provision v ON v.row_id = e.src_row_id
        WHERE e.dst_doc_id = {cx.DOC_GENERAL}
    """)
    # Chapter/section-level citations, which attach to a structural node rather
    # than to one article. `evidence_kind` added 2026-12-23 (Data currency
    # rotation): the view's underlying link_edge rows always carried it, but
    # the view itself never exposed it, so app_hierarchy.py's struct-level
    # section had no way to show the same editorial-vs-normative split as
    # the article-level pyramid. See DAILY_REVIEW.md for the measurement.
    con.execute("""
        CREATE OR REPLACE VIEW v_realization_struct AS
        SELECT s.node_id, s.kind, s.label_en, s.art_from, s.art_to,
               e.src_doc_id, a.doc_title AS src_doc_title, e.src_doc_type, e.src_tier,
               e.relation, e.hierarchy_rel, e.confidence, e.evidence,
               e.evidence_kind, e.edge_id
        FROM struct_node s
        JOIN link_edge e ON e.dst_struct_node_id = s.node_id
        JOIN act a       ON a.doc_id = e.src_doc_id
    """)
    con.commit()

    # -------------------------------------------------------------- repeals
    # act.status is 'in-force' for all 24,267 acts, so the corpus cannot say what
    # is still law.  An act's own repeal clause can: "Quyidagilar oʻz kuchini
    # yoʻqotgan deb topilsin: 1) ... 2001-yil 6-dekabrda qabul qilingan
    # '...toʻgʻrisida'gi 310-II-sonli Qonuni".  We extract the clause and match
    # the repealed act by (date, document number), both of which it states.
    con.execute("""
        CREATE OR REPLACE TABLE repeal_clause (
            clause_id   INTEGER,
            src_doc_id  BIGINT,      -- the act doing the repealing
            src_row_id  BIGINT,
            item_no     INTEGER,     -- position in the enumerated repeal list
            cited_date  VARCHAR,     -- '2001-yil 6-dekabr'  (as written)
            cited_number VARCHAR,    -- '310-II'
            dst_doc_id  BIGINT,      -- resolved target, NULL if unresolved
            match_method VARCHAR,
            target_locator VARCHAR,  -- e.g. '9-moddasi': a single article of
                                     -- dst_doc_id is voided, NOT the whole act
                                     -- (NULL means the whole act loses force)
            evidence    VARCHAR
        );
    """)

    UZ_MONTHS = {"yanvar": 1, "fevral": 2, "mart": 3, "aprel": 4, "may": 5, "iyun": 6,
                 "iyul": 7, "avgust": 8, "sentabr": 9, "oktabr": 10, "noyabr": 11,
                 "dekabr": 12}
    re_clause = re.compile(r"kuchini\s+yo\wqotgan\s+deb\s+topilsin", re.IGNORECASE)
    # "2001-yil 6-dekabrda qabul qilingan “Masʼuliyati cheklangan jamiyatlar
    #  toʻgʻrisida”gi 310-II-sonli Qonuni" — the clause states the date, the
    # title in quotes and the document number.  doc_number is empty for every
    # act in this corpus, so (date + title) is the only usable key.
    re_item = re.compile(
        r"(?P<y>\d{4})-yil\s+(?P<d>\d{1,2})-(?P<mon>[a-zʻʼʻʼ]+)\w*\s+qabul\s+qilingan"
        r"[^“”\"]{0,120}?[“\"](?P<title>[^“”\"]{6,300})[”\"]"
        r"(?:\s*\w*\s*(?P<num>[\dA-ZIVX\-]{2,14})-sonli)?",
        re.IGNORECASE | re.DOTALL,
    )
    # Measured 2026-09-18 (see DAILY_REVIEW.md): a "kuchini yoʻqotgan deb
    # topilsin" list item doesn't always void the *whole* quoted act — 398/885
    # (45%) instead read "...gi NNN-sonli Qonunining (Axborotnomasi, YYYY,
    # № N, N-modda) M-moddasi ... kuchini yoʻqotgan deb topilsin", i.e. only
    # article M of that act loses force (the parenthetical is a bibliographic
    # gazette locator for the act itself, not a target — skipped explicitly so
    # it's never mistaken for the real qualifier). Every item without this
    # trailing qualifier genuinely repeals the whole act (verified against the
    # two real LLC-law whole-act repeals inside doc -8151376's own list).
    #
    # Measured 2026-10-20: that qualifier isn't always a modda/qism/band/bob/
    # paragraf either — 113/487 (23%) of the items this missed and fell back
    # to "whole act" actually name a unit in Roman numerals, e.g.
    # "...230-modda) XIV boʻlimi" (Part 14) or "...90-modda) XX moddasi"
    # (article 20, no hyphen) — only that one unit of the cited act loses
    # force, same grain-loss shape as the digit-unit case above, just a
    # different numeral system (112 are "boʻlim", the structural tier above
    # chapter; 1 is "modda" itself, confirmed by re-measuring after the
    # boʻlim-only fix below left exactly one dst_doc_id, -205727, still
    # showing superseded on a single remaining whole-act row that turned out
    # to be this same Roman-numeral gap, just on "modda"). citation_extractor.py
    # already built the boʻlim half of this (RE_ROMAN_PART, 2026-10-02) for
    # its own, independent CC-citation grammar; it was never ported to this
    # module's separate repeal-locator regex, and that module itself has no
    # Roman-numeral-modda pattern at all — so this generalizes one step
    # further than either precedent, which is why both units are folded into
    # one shared Roman-numeral branch here rather than two narrow ones. Real
    # downstream effect, not just a classification nicety: 14 acts
    # corpus-wide currently show `v_act_currency.derived_status =
    # 'superseded'` (fully dead) with NO remaining whole-act evidence once
    # this fix is applied — every one of their "whole-act" repeal_clause rows
    # was actually one of these misparsed Roman-numeral qualifiers. 3 of the
    # 14 are realizing acts in `link_edge`, and one (-42953) is an
    # `llc_implementing_act` row literally showing the LLC dossier's 🔴
    # whole-act badge today on genuinely-live evidence (an amendment to
    # article 53 of a still-partly-live 1998 omnibus act). Fixed by adding a
    # Roman-numeral-plus-any-unit alternative (same bare-space-instead-of-
    # hyphen and apostrophe-letter variants as the digit branch already
    # tolerates) alongside the existing digit-unit branch.
    # Measured 2026-11-19 (Data currency rotation): the qualifier can also be a
    # LIST of articles, not a single one — "...OʻRQ-683-sonli Qonunining
    # (Oʻzbekiston Respublikasi Oliy Majlisi ... Axborotnomasi, 2021-yil,
    # 4-songa ilova) 12 va 110-moddalari" voids articles 12 AND 110 of that
    # act, not the whole thing. The single-item digit branch above requires the
    # number to be glued directly to its own hyphen+unit, so on a list it can
    # only match the LAST member — and since the lazy `[\s\w\-]{0,80}?` prefix
    # can skip right over "12 va " (ordinary word characters) to reach "110-
    # moddalari" on its own, the match doesn't fail outright, it silently loses
    # every member but the last. Found via the standing cross-signal technique,
    # not a text grep: `v_act_currency` flagged -5388561 (OʻRQ-683 itself, the
    # single biggest `article_amendment.amending_doc_id` — 375/612 events,
    # including the General Part's own widely-cited 2021 restatements) as
    # `derived_status='superseded'`, which looked implausible for an act this
    # heavily relied on elsewhere; tracing its own `repeal_clause` rows back to
    # the raw text found 5 of its 35 "repealed" citations are really list
    # locators that fell through to NULL (= "whole act"), not single items.
    # Measured corpus-wide (full before/after diff over all 885 repeal-list
    # items before shipping): 31 items recover a list locator that was
    # previously NULL (misread as "whole act"), across 21 distinct dst_doc_id;
    # 1 more item (row 3399, doc -1920893, whose own title is literally "26 VA
    # 27-MODDALARIGA") had a non-NULL locator that was already silently
    # truncated to just "27-moddalariga" by the same lazy-prefix-skips-the-
    # list-head mechanism — corrected to the full list; zero other items
    # change. Of the 21 dst_doc_id, 19 have NO remaining whole-act repeal_clause
    # row at all once this is fixed, flipping `v_act_currency.derived_status`
    # 'superseded' -> 'no repeal found' (2 — -2159832, -1420858 — keep a
    # second, genuine whole-act repeal row and stay superseded, correctly).
    # Real downstream effect: 7 of the 19 are `llc_implementing_act` rows
    # (route='names_llc_law', tier 3, 1 hit each) that `app_llc.py::page_acts()`
    # currently hides by default (its "Hide superseded" toggle defaults on) —
    # they reappear in the LLC dossier's default view once this ships. Fixed
    # by widening the digit branch with an optional, capped (<=6 members)
    # list-prefix of bare "NUM," / "NUM va" items before the final NUM-unit —
    # same list grammar citation_extractor's own RE_CLAUSE already uses for
    # the Code's own citations, just not previously ported to this module's
    # separate repeal-locator regex (same gap class as the 2026-10-20
    # Roman-numeral fix, a different missing alternative in the same regex).
    #
    # "hamda" ("as well as") joins this prefix list too, not just comma/"va" —
    # found 2026-11-28 (Data currency rotation) while independently checking
    # whether this hand-ported copy of RE_CLAUSE's list grammar had kept up
    # with RE_CLAUSE's own later additions: "hamda" was added to RE_CLAUSE's
    # `nums` group 2026-09-15 (gold_id 140) but never ported here, the exact
    # same "two independent copies of one grammar, one patched, one not" gap
    # class as this regex's own 2026-10-20 Roman-numeral fix and its 2026-11-19
    # list-prefix fix above. Measured corpus-wide before fixing: 0 of 885
    # repeal-list items' `target_locator`/evidence actually use "hamda" to
    # join article/qism numbers today (every "hamda" near a repeal_clause row
    # sits inside the cited act's own TITLE text, e.g. "Masʼuliyati cheklangan
    # hamda qoʻshimcha masʼuliyatli jamiyatlar toʻgʻrisida", never between two
    # modda/qism numbers) — zero live impact, same precedent as the 2026-11-25
    # legacy-act-number fix. Fixed anyway rather than left as a known future
    # gap, since the fix is one alternative in an existing list and the
    # verify_transfer.py guard below would otherwise have nothing to check.
    re_target_locator = re.compile(
        r"^[\s\w\-]{0,80}?(?:\([^()]{0,300}\)\s*)?"
        r"((?:\d+[\d\-]*\s*(?:,\s*|\s+va\s+|\s+hamda\s+)\s*){0,6}"
        r"\d+[\d\-]*\s*-\s*(?:modda|qism|band|bob|paragraf)\w*"
        r"|[IVXL]{1,6}(?:\s*-\s*|\s+)(?:modda|qism|band|bob|paragraf|bo[ʻʼ']?lim)\w*)",
        re.IGNORECASE,
    )

    def norm_title(s: str) -> str:
        s = re.sub(r"[ʻʼ'`ʻʼ‘’]", "'", (s or "").lower())
        return re.sub(r"\s+", " ", s).strip(" .,;:\"'")

    by_date_title: dict[tuple[str, str], int] = {}
    by_date: dict[str, list[tuple[int, str]]] = {}
    for d_id, d_date, d_title in con.execute(
        "SELECT doc_id, doc_date, doc_title FROM act"
    ).fetchall():
        if d_date and d_title:
            iso_d = str(d_date)[:10]
            nt_d = norm_title(d_title)
            by_date_title[(iso_d, nt_d)] = d_id
            by_date.setdefault(iso_d, []).append((d_id, nt_d))

    # Used by the amending-act resolution's `date+sole-law-cc-mention` tier
    # below (see its docstring) — every amending act `re_amend_event` cites is
    # a `Qonun` by the citing grammar itself, so restricting that tier to
    # `doc_type='law'` candidates matches the ground truth structurally, not
    # an arbitrary filter.
    doc_type_by_id: dict[int, str] = dict(con.execute("SELECT doc_id, doc_type FROM act").fetchall())

    # The clause item's quoted title is only ever a *substring* of the resolved
    # act's own title when the item is really citing an amending act ("...gi
    # Qonuniga oʻzgartishlar va qoʻshimchalar kiritish toʻgʻrisida"): the quote
    # names the ORIGINAL law, the act being repealed is the amendment to it, and
    # both share the item's cited date (measured 2026-09-06 against the 175
    # items the exact (date,title) match left unresolved — see DAILY_REVIEW.md).
    # Tier 2 exploits that: unique substring match against every act on the same
    # date. Tier 3 catches spelling variants of the SAME title on the same date
    # (oʻzgartish/oʻzgartirish, tashkilotlarning/tashkilotlarining, ...) via
    # similarity ratio, only when there is a clear, unambiguous winner.
    def resolve_fallback(iso: str, nt: str) -> tuple[int | None, str]:
        candidates = by_date.get(iso, [])
        if not candidates:
            return None, "unresolved"
        substr = [(d_id, dt) for d_id, dt in candidates if nt in dt]
        if len(substr) == 1:
            return substr[0][0], "date+substring"
        if len(substr) > 1:
            return None, "unresolved"  # ambiguous: never observed, but stay silent rather than guess
        scored = sorted(
            ((difflib.SequenceMatcher(None, nt, dt).ratio(), d_id) for d_id, dt in candidates),
            reverse=True,
        )
        best_ratio, best_id = scored[0]
        second_ratio = scored[1][0] if len(scored) > 1 else 0.0
        if best_ratio >= 0.80 and (best_ratio - second_ratio) >= 0.15:
            return best_id, f"date+fuzzy:{best_ratio:.2f}"
        return None, "unresolved"

    # Measured 2026-09-09 (see DAILY_REVIEW.md): every one of the 45 items no
    # tier above resolves is a genuine corpus-coverage gap, not an extraction
    # bug — split cleanly into two causes. (1) The repealed document is a
    # Qaror/Farmon (a parliamentary/Cabinet resolution or presidential/Soviet
    # decree), not a Qonun (law): `act` carries essentially none of these —
    # corpus-wide, only 24/856 Qonuni citations vs 0/24 Qarori and 0/3 Farmon
    # resolve at the exact (date,title) tier, and a direct search for the most
    # common missing kind ("...amalga kiritish tartibi toʻgʻrisida" enactment
    # resolutions for the Labor/Urban-Planning/Housing/Civil-Procedure/
    # Economic-Procedure Codes) finds exactly one such act in the whole
    # corpus — the 1992 Constitution's own. (2) The rest are acts of
    # Qoraqalpogʻiston Respublikasi (Karakalpakstan) or pre-1991 Soviet-era
    # decrees that simply have no `act` row on their cited date at all
    # (verified directly: zero acts on 6 of 8 distinct Qoraqalpogʻiston dates
    # cited by row 16788 alone). Tag cause (1) explicitly, since it is a
    # cheap, unambiguous regex check on the word right after the quoted
    # title and turns an undifferentiated "unresolved" into "we know why,
    # verified" for 27 of 45 items — cause (2) has no comparably cheap
    # detector and stays generic "unresolved".
    re_repealed_kind = re.compile(r'^["”]\s*(?:g[ai]\s+)?(?:\S+\s+){0,4}?(Qonun|Qaror|Farmon)\w*', re.IGNORECASE)

    clauses: list[list] = []
    cur2 = con.cursor().execute(f"""
        SELECT file_row_number, doc_id, article_text FROM {raw}
        WHERE regexp_matches(lower(article_text), 'kuchini yo.?qotgan deb topilsin')
    """)
    cid = 0
    method_counts: dict[str, int] = {}
    for row_id, doc_id, text in cur2.fetchall():
        m0 = re_clause.search(text)
        if not m0:
            continue
        tail = text[m0.end(): m0.end() + 8000]
        for i, m in enumerate(re_item.finditer(tail), 1):
            mon = next((v for k, v in UZ_MONTHS.items()
                        if m.group("mon").lower().startswith(k[:4])), None)
            iso = f"{m.group('y')}-{mon:02d}-{int(m.group('d')):02d}" if mon else None
            nt = norm_title(m.group("title"))
            dst = by_date_title.get((iso, nt)) if iso else None
            method = "date+title" if dst else "unresolved"
            if dst is None and iso:
                dst, method = resolve_fallback(iso, nt)
            if dst is None:
                after = tail[m.end("title"): m.end("title") + 60]
                km = re_repealed_kind.match(after)
                if km and km.group(1).lower() in ("qaror", "farmon"):
                    method = "unresolved:non-statute"
            method_counts[method] = method_counts.get(method, 0) + 1
            after = tail[m.end(): m.end() + 400]
            lm = re_target_locator.match(after)
            locator = re.sub(r"\s+", " ", lm.group(1)).strip() if lm else None
            cid += 1
            clauses.append([cid, doc_id, row_id, i,
                            f"{m.group('y')}-yil {m.group('d')}-{m.group('mon')}",
                            (m.group("num") or "").strip().upper() or None,
                            dst, method, locator,
                            re.sub(r"\s+", " ",
                                   tail[max(0, m.start() - 40): m.end() + 40]).strip()])
    con.executemany("INSERT INTO repeal_clause VALUES (" + ",".join("?" * 10) + ")", clauses)
    con.commit()
    n_whole = sum(1 for c in clauses if c[8] is None)
    log(f"\nrepeal_clause scope: {n_whole}/{len(clauses)} void the whole cited "
        f"act; {len(clauses) - n_whole} name a specific article/part of it "
        "(kept, but excluded from v_act_currency's whole-act 'superseded' call)")
    resolved = sum(1 for c in clauses if c[6] is not None)
    log(f"\nrepeal_clause: {len(clauses)} repeal items from "
        f"{len({c[1] for c in clauses})} acts; {resolved} resolved to a corpus act")
    log(f"  by match_method: {method_counts}")

    # ----------------------------------------------------------- amendments
    # A whole-act repeal isn't the only way a law changes.  Far more common:
    # one act edits specific articles of another without repealing it.  LexUZ
    # already records this, per article, in `amendment_note` — e.g. "(8-modda
    # birinchi qismining oltinchi xatboshisi Oʻzbekiston Respublikasining
    # 2025-yil 30-dekabrdagi OʻRQ-1109-sonli Qonuni tahririda — ...)". This is
    # a BETTER source than trying to detect "...kiritilsin"-style clauses
    # inside amending acts' own free text the way repeal_clause does for
    # repeals: those clauses are noisy (any decree can contain "kiritilsin"
    # for an unrelated reason) and would need the same fragile numbered-list
    # parsing repeal_clause uses, just one more grammar. `amendment_note` is
    # already LexUZ's own structured annotation of the *effect*, one event
    # per parenthetical clause, so we parse that instead.
    #
    # Scoped to the Civil Code's own two docs (CC_DOCS) — that's what
    # norm_unit/struct_node can anchor an article to, and it's this corpus's
    # subject. Measured 2026-09-11: the same grammar parses 97.4% of clauses
    # (23307/23919) across ALL 12,166 rows with an amendment_note corpus-wide,
    # so this generalizes well beyond the Civil Code if a future session
    # wants to widen scope — not done here given the time budget and that
    # norm_id/struct_node resolution only exists for the Civil Code today.
    con.execute("""
        CREATE OR REPLACE TABLE article_amendment (
            event_id             INTEGER,
            doc_id               BIGINT,   -- Civil Code part carrying the note
            host_article_number  VARCHAR,  -- the row's own article_number
            target_article_number VARCHAR, -- article the clause is actually about;
                                            -- NULL for a chapter/paragraph-level clause
            norm_id              VARCHAR,  -- norm_unit.norm_id, General Part only
            locator              VARCHAR,  -- raw sub-unit text ("birinchi qismi", "6-bob", ...)
            change_type          VARCHAR,  -- restated|supplemented|removed|inserted|replaced|voided
            amend_date           VARCHAR,  -- ISO, the amending law's adoption date
            amend_act_number     VARCHAR,  -- 'OʻRQ-1109' or legacy '832-I'
            effective_date       VARCHAR,  -- ISO, nullable (delayed entry into force)
            amending_doc_id      BIGINT,   -- resolved act, NULL if unresolved
            match_method         VARCHAR,
            evidence             VARCHAR
        );
    """)

    re_amend_clause = re.compile(r"\((?:[^()]|\([^()]*\))*\)")
    re_amend_event = re.compile(
        r"(?P<locator>.*?)"
        r"O\wzbekiston\s+Respublikasi\w*\s+"
        r"(?P<y>\d{4})-yil\s+(?P<d>\d{1,2})-(?P<mon>[a-z]+)\w*\s+"
        r"(?:O\wRQ-(?P<num>\d+)-sonli|(?P<num2>\d+)[-–](?:(?P<roman>[IVX]+)-)?son(?:li)?)\s+"
        r"Qonun\w*\s+"
        r"(?P<verb>.*?)"
        r"(?:\s*—\s*(?P<src>.*?))?"
        r"\)$",
        re.IGNORECASE | re.DOTALL,
    )
    def target_articles(scope: str) -> list[str]:
        """Every article a clause's scope names, in order, list/range expanded.

        A bare `(\\d+)...modda` search only ever finds the number immediately
        adjacent to "modda" — for a list like "65 va 66-moddalar" that's just
        "66", silently dropping "65" (the one known case DAILY_REVIEW.md
        flagged 2026-09-11). Reuses citation_extractor's own list/range
        grammar (RE_CLAUSE + _expand, already exercised by 32+ self-tests
        elsewhere in the pipeline) instead of a second, narrower regex.
        Measured 2026-09-13: 10/594 amendment clauses corpus-wide are
        actually multi-member lists or ranges (28 target articles between
        them), all previously collapsed to just their last member.
        """
        m = cx.RE_CLAUSE.search(scope)
        if m is None or m.group("unit").lower() != "modda":
            return []
        nums, _listing = cx._expand(m.group("nums"))
        return nums
    re_any_date = re.compile(r"(\d{4})-yil\s+(\d{1,2})-([a-z]+)\w*", re.IGNORECASE)
    # `re_amend_event`'s own `locator` group only ever captures text BEFORE the
    # amending act's bibliographic citation ("<locator> Oʻzbekiston
    # Respublikasi... Qonuni tahririda/toʻldirilgan" — the restated/
    # supplemented grammar). A second, distinct source grammar puts the
    # locator AFTER the citation instead: "...Qonuniga asosan <locator>ning
    # oʻz kuchini yoʻqotish/chiqarilish sanasi — <date>" — used exclusively by
    # removed/voided events (confirmed corpus-wide 2026-11-13, see
    # DAILY_REVIEW.md: all 10 empty-locator events, every change_type, contain
    # "asosan" and are removed/voided). `locator` ends up silently empty for
    # this whole grammar today, even on the 3/10 that do name a real qism
    # ("459-moddaning toʻrtinchi qismining", "852-modda birinchi qismi
    # beshinchi xatboshisining", "1107-moddaning uchinchi qismining") — the
    # other 7/10 genuinely have no finer locator than the bare article
    # ("63-moddaning" alone), so those stay empty on purpose, same as today.
    re_asosan_locator = re.compile(
        r"asosan\s+(?P<loc>.+?)\s+(?:o\wz\s+kuchini\s+yo\wqot\w*|chiqaril\w*)\s+sanasi",
        re.IGNORECASE | re.DOTALL)
    re_verb_map = [
        (re.compile(r"tahririda", re.IGNORECASE), "restated"),
        (re.compile(r"to\wldirilgan", re.IGNORECASE), "supplemented"),
        (re.compile(r"to\wldirib", re.IGNORECASE), "supplemented"),
        (re.compile(r"chiqarib tashlangan", re.IGNORECASE), "removed"),
        (re.compile(r"chiqaril", re.IGNORECASE), "removed"),       # chiqarilgan, chiqarilish sanasi
        (re.compile(r"almashtirilgan", re.IGNORECASE), "replaced"),
        (re.compile(r"kiritilgan", re.IGNORECASE), "inserted"),
        (re.compile(r"kuchini yo\wqot", re.IGNORECASE), "voided"), # yoʻqotgan, yoʻqotish sanasi
        (re.compile(r"kuchga ega emas", re.IGNORECASE), "voided"),
    ]

    def classify_amend(verb: str) -> str:
        for pat, label in re_verb_map:
            if pat.search(verb):
                return label
        return "other"

    def amend_to_iso(y: str, d: str, mon: str) -> str | None:
        monl = mon.lower()
        m = next((v for k, v in UZ_MONTHS.items() if monl.startswith(k[:4])), None)
        return f"{y}-{m:02d}-{int(d):02d}" if m else None

    norm_by_article = {
        art: nid for nid, art in con.execute(
            f"SELECT norm_id, article_number FROM norm_unit WHERE doc_id = {cx.DOC_GENERAL}"
        ).fetchall()
    }
    # `norm_by_article` is lossy for the one already-known ambiguous key,
    # article_number "261" (verify_transfer.py's own `review_ambiguous_key`
    # finding): it's shared by Article 26¹'s norm_id (-111189-a261#1) and the
    # unrelated, independently-numbered Article 261's norm_id (-111189-a261#2),
    # and this dict comprehension silently keeps whichever row the query
    # happened to return last — found 2026-10-31 to be the wrong one (see
    # DAILY_REVIEW.md) for event_id 24, a clause whose own target_art equals
    # its host row's article_number (a self-referencing "N-modda ... kiritilgan"
    # note). For exactly that self-referencing shape, the ambiguity is fully
    # resolvable without any guessing: `host_article_number`/`target_art` name
    # the row the note is physically attached to, and that row's own norm_id is
    # already known unambiguously via `row_id == norm_unit.src_row` (confirmed:
    # file_row_number 46585 for event_id 24 is norm_unit's own src_row for
    # -111189-a261#1, not a261#2). `norm_by_article` remains the only option
    # when the target names a genuinely different article (the common case),
    # since that's the sole ambiguous key in the corpus today.
    norm_by_row = {
        row_id: nid for nid, row_id in con.execute(
            f"SELECT norm_id, src_row FROM norm_unit WHERE doc_id = {cx.DOC_GENERAL}"
        ).fetchall()
    }
    re_civil_title = re.compile(r"fuqarolik kodeks", re.IGNORECASE)

    # `date+civil-code-title` only fires when the amending act's own TITLE
    # names the Civil Code — but most amending acts are omnibus bills
    # ("ayrim qonun hujjatlariga ... kiritish toʻgʻrisida") that amend a dozen
    # unrelated laws at once and never say "Fuqarolik kodeksi" in their
    # title, capping that tier at 33/594 (5.6%, see DAILY_REVIEW.md
    # 2026-09-11). But an omnibus act's own BODY is itself structured the
    # same way `article_amendment`'s source (`amendment_note`) describes it:
    # one top-level "<N>-modda." per law being amended, each opening with
    # that law's full bibliographic citation before listing the changes. So
    # the target CC article number should appear, inside the ONE block that
    # also names the Civil Code, in that same candidate act's own text — a
    # second, independent signal that doesn't need the title match at all.
    # Measured 2026-09-24 (see DAILY_REVIEW.md): naively searching the whole
    # act body for "<article>-modda" is NOT safe on its own — an omnibus
    # act's own sequential numbering ("1-modda", "2-modda", ...) trivially
    # contains small numbers unrelated to which CC article it discusses.
    # Splitting on the act's own "<N>-modda." markers and requiring the CC
    # mention and the target article to fall in the SAME block fixes that:
    # tested against all 569 currently-unresolved clauses with a known
    # amend_date, 413 resolve to exactly one candidate, zero are ambiguous
    # (multiple candidates surviving the same-block check) — pushing overall
    # amending-act resolution from 33/594 to 446/594 (75.1%).
    #
    # Sourced from `src_provision` originally — but that table only holds rows
    # that themselves produced a link_edge (see its own comment above: "citing
    # provisions"), not every raw row belonging to a doc_id. A long omnibus act
    # is scraped as several same-id "-full" pagination chunks (e.g. doc
    # -6809366 is 9 separate raw rows under corpus_id "-6809366-full",
    # 425-16061 chars each); only whichever chunk(s) happened to contain an
    # extractable citation landed in src_provision, silently starving
    # cc_clause_candidates of the other chunks' text. Measured 2026-09-27: of
    # 158 residual `unresolved` clauses, 67 turned out to cite a target
    # article that sits in a pagination chunk src_provision had dropped — e.g.
    # doc -6809366's "2) quyidagi mazmundagi 261-modda bilan toʻldirilsin"
    # (inserting Article 26-1) lives in a different chunk than the one row that
    # made it into src_provision. Reading every raw row for the doc_id
    # directly (ordered by file_row_number, i.e. document/page order) instead
    # of going through src_provision fixes this without changing the matching
    # logic at all — see DAILY_REVIEW.md for the full measurement.
    #
    # DO NOT fold `article_title` into this (e.g. by reaching for the HF
    # dataset's own `documents/` config, whose `full_text` field IS
    # title+body — see Cleanup rotation, 2026-12-18). Measured: doing so
    # would silently regress 44 currently-correct `date+cc-clause-match`
    # rows (5 distinct acts, this doc -6809366 among them) from fully
    # corroborated to `unresolved` — folding titles in makes cc_blocks()
    # split some omnibus acts into finer blocks, which separates an item's
    # own modda reference from a neighboring item's explicit "Fuqarolik
    # kodeksi" mention that today's coarser, title-excluded block still lets
    # it borrow. Guarded permanently in verify_transfer.py's AC7 section
    # (KNOWN_TITLE_FRAGILE_EVENTS) — see that check before changing this.
    text_by_doc: dict[int, str] = {
        d_id: text or "" for d_id, text in con.execute(f"""
            SELECT cr.doc_id, string_agg(p.article_text, ' ' ORDER BY p.file_row_number)
            FROM corpus_row cr JOIN {raw} p ON p.file_row_number = cr.row_id
            GROUP BY cr.doc_id
        """).fetchall()
    }
    re_own_modda_marker = re.compile(r"(?<![-\d])(\d{1,3})\s*-\s*modda\.\s")
    blocks_by_doc: dict[int, list[str]] = {}

    def cc_blocks(doc_id: int) -> list[str]:
        if doc_id not in blocks_by_doc:
            text = text_by_doc.get(doc_id, "")
            marks = list(re_own_modda_marker.finditer(text))
            if not marks:
                blocks_by_doc[doc_id] = [text]
            else:
                blocks_by_doc[doc_id] = [
                    text[m.start(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
                    for i, m in enumerate(marks)
                ]
        return blocks_by_doc[doc_id]

    def cc_clause_candidates(iso: str, article: str) -> list[int]:
        out = []
        for d_id, _nt in by_date.get(iso, []):
            for block in cc_blocks(d_id):
                if re_civil_title.search(block) and re.search(
                        rf"\b{re.escape(article)}\s*-\s*modda", block):
                    out.append(d_id)
                    break
        return out

    # `date+cc-clause-match`'s same-block requirement still leaves 91/612
    # unresolved (see DAILY_REVIEW.md 2026-09-27's residual). Root-caused
    # 2026-09-30 by reading the raw parquet directly for the biggest cluster
    # (36 of the 91, all one omnibus act — OʻRQ-1025, 2025-02-07): the act's
    # own text_by_doc is missing its first ~17 numbered items entirely — LexUZ's
    # per-provision scrape only captured item 18 onward, so neither the
    # Civil-Code-amending block's own header (which would name "Fuqarolik
    # kodeksi") nor the target articles it touches (39, 40, 42, 43, 46, 48, 55,
    # 58, ...) exist ANYWHERE in this act's raw text — a genuine source-scrape
    # gap, not a matching-heuristic one. No smarter same-block check can find
    # text that was never scraped. But the act IS still identifiable: every
    # amending act `re_amend_event` extracts is, by the citing grammar itself
    # ("...son(?:li)? Qonun\w*..."), always a `doc_type='law'` act — and on
    # this act's date, it is the ONLY `law`-type candidate, and the only one
    # whose (however incomplete) captured text mentions "Fuqarolik kodeks"
    # anywhere at all (the other 5 same-date acts are an unrelated decree, a
    # ceremonial resolution, a monitoring methodology, and two repeals — none
    # mention the Code). Measured corpus-wide before shipping: applied to all
    # 62 (date, resolved-doc) pairs already resolved by the two tiers above,
    # it agrees on 53, is silent (ambiguous or no CC-mentioning law) on 8, and
    # disagrees on exactly 1 (2022-03-29, where the true amending act is
    # itself titled "...Fuqarolik kodeksiga...") — LexUZ's own source
    # doc_type tags that one 'code', not 'law' (doc_type is copied straight
    # from the raw parquet, not derived from the title by this project — see
    # build_corpus_db.py's `act` INSERT), so this tier's `doc_type='law'`
    # filter excludes it. Already caught by `date+civil-code-title` before
    # this tier would ever run, so not a real collision in the pipeline — but
    # worth remembering that doc_type='code' isn't reliably "this act IS a
    # code" in the source data. Verified each of the 4 dates this
    # newly resolves by hand against the raw text: -55080 (2002-12-13) contains
    # exact "587-moddasining"/"589-moddasining"/"595-moddasi"/
    # "597-moddasining" matches for all 4 of that date's target articles;
    # -2388207 (2014-05-14, OʻRQ-372) contains "65 va 66-moddalar chiqarib
    # tashlansin" verbatim — the exact voiding of Articles 65/66 that
    # verify_transfer.py's own reconciliation has listed as an unexplained
    # md_only gap since the project's first sessions; -6643526 (2023-10-23,
    # OʻRQ-871) is a land-legislation omnibus act plausibly touching the
    # 173-1..173-7 superscript range it's cited for; -7367697 (2025-02-07,
    # OʻRQ-1025) is corroborated independently by three of its own raw rows
    # being full quoted insertions of new Civil Code articles 181, 358-1 and
    # 962-1 — all real corpus superscript articles this exact reform created.
    def sole_law_cc_mention(iso: str) -> int | None:
        law_cands = [d_id for d_id, _nt in by_date.get(iso, [])
                     if doc_type_by_id.get(d_id) == "law"]
        mentioning = [d_id for d_id in law_cands if re_civil_title.search(text_by_doc.get(d_id, ""))]
        return mentioning[0] if len(mentioning) == 1 else None

    amend_rows: list[list] = []
    aid = 0
    n_clauses = 0
    amend_method_counts: dict[str, int] = {}
    amend_type_counts: dict[str, int] = {}
    for doc_id in CC_DOCS:
        cur3 = con.cursor().execute(f"""
            SELECT file_row_number, article_number, amendment_note FROM {raw}
            WHERE doc_id = {doc_id} AND amendment_note IS NOT NULL AND amendment_note != ''
        """)
        for row_id, host_art, note in cur3.fetchall():
            for c in re_amend_clause.findall(note):
                m = re_amend_event.match(c)
                if not m:
                    continue
                amend_date = amend_to_iso(m.group("y"), m.group("d"), m.group("mon"))
                num = m.group("num")
                act_number = (f"OʻRQ-{num}" if num else
                              (m.group("num2") or "") +
                              (f"-{m.group('roman')}" if m.group("roman") else "") + "-son")
                n_clauses += 1
                scope = (m.group("locator") or "") + " " + (m.group("verb") or "")
                target_arts = target_articles(scope) or [None]
                eff_date = None
                for y2, d2, mo2 in re_any_date.findall(c):
                    iso2 = amend_to_iso(y2, d2, mo2)
                    if iso2 and iso2 != amend_date:
                        eff_date = iso2
                        break
                ctype = classify_amend(m.group("verb") or "")
                amend_type_counts[ctype] = amend_type_counts.get(ctype, 0) + 1
                locator_text = (m.group("locator") or "").strip(" (")
                if not locator_text:
                    am = re_asosan_locator.search(c)
                    if am and not re.fullmatch(r"\d+\s*-\s*modda(?:ning)?",
                                                am.group("loc").strip(), re.IGNORECASE):
                        locator_text = am.group("loc").strip()
                amending_doc_id, method = None, "unresolved"
                if amend_date:
                    civil_cands = [d_id for d_id, nt_d in by_date.get(amend_date, [])
                                   if re_civil_title.search(nt_d)]
                    if len(civil_cands) == 1:
                        amending_doc_id, method = civil_cands[0], "date+civil-code-title"
                    else:
                        probe_art = target_arts[0] if target_arts[0] is not None else host_art
                        if probe_art:
                            block_cands = cc_clause_candidates(amend_date, probe_art)
                            if len(block_cands) == 1:
                                amending_doc_id, method = block_cands[0], "date+cc-clause-match"
                        if amending_doc_id is None:
                            sole = sole_law_cc_mention(amend_date)
                            if sole is not None:
                                amending_doc_id, method = sole, "date+sole-law-cc-mention"
                amend_method_counts[method] = amend_method_counts.get(method, 0) + 1
                # Only fall back to the host article's norm_id when the clause
                # names no target of its own (a chapter/paragraph-level note);
                # when it names a *different*, now-gone article (the voided-
                # neighbor case — see DAILY_REVIEW.md), that article genuinely
                # has no norm_unit row, so norm_id must stay NULL, not borrow
                # the host's. A multi-member list/range names a real target
                # per member, same as a single one — each gets its own row,
                # one per target article, sharing the rest of the event.
                for target_art in target_arts:
                    lookup_art = target_art if target_art is not None else host_art
                    if doc_id != cx.DOC_GENERAL:
                        norm_id = None
                    elif lookup_art == host_art:
                        # Self-referencing clause (target names the row it's
                        # attached to): resolve via the row's own identity
                        # instead of the possibly-ambiguous article_number
                        # text, so the "261" collision can't misattribute it.
                        norm_id = norm_by_row.get(row_id)
                    else:
                        norm_id = norm_by_article.get(lookup_art)
                    aid += 1
                    amend_rows.append([
                        aid, doc_id, host_art, target_art, norm_id,
                        locator_text,
                        ctype, amend_date, act_number, eff_date,
                        amending_doc_id, method, c,
                    ])
    con.executemany(
        "INSERT INTO article_amendment VALUES (" + ",".join("?" * 13) + ")", amend_rows)
    con.commit()
    log(f"\narticle_amendment: {n_clauses} amendment clauses -> {len(amend_rows)} rows "
        f"(a list/range clause expands to one row per target article) from "
        f"{len({(r[1], r[2]) for r in amend_rows})} host rows "
        f"(see v_article_currency for the distinct-target-article count)")
    log(f"  by change_type: {amend_type_counts}")
    log(f"  by match_method: {amend_method_counts}")

    # `change_type IN ('removed', 'voided')` on its own isn't the provision's
    # CURRENT state, just one historical event — LexUZ sometimes records a
    # qism as "chiqarilgan" (excluded) and, same clause's own net effect, as
    # "tahririda" (restated/given new wording) via a SEPARATE footnote at the
    # exact same locator, either the same day (a drafting-level "exclude old
    # text, state new text" replace) or years later (voided, then eventually
    # filled back in). Either way, if a LATER-or-equal event at that exact
    # (doc_id, article, locator) triple is NOT removed/voided, the provision
    # has real text today and is not actually missing. Found 2026-11-10 (Data
    # currency rotation, see DAILY_REVIEW.md): exhaustively checked all 21
    # non-empty-locator removed/voided events corpus-wide (the other 10 of 31
    # total removed/voided events carry an empty, chapter/paragraph-level
    # locator and can't be resolved this way, so they stay conservatively
    # flagged) — exactly 2 are stale this way: Article 210 qism 2 (voided
    # 2020-01-14, restated 2021-04-21) and Article 212 qism 4 (removed AND
    # restated on the SAME day, 2019-03-04 — a same-day replace). This view
    # is the shared source of truth for "is this locator's removed/voided
    # status still current", reused below by both `has_removed_or_voided_part`
    # and `void_qism` so the two don't drift (see DAILY_REVIEW.md).
    con.execute("""
        CREATE OR REPLACE VIEW v_locator_amendment_status AS
        SELECT *,
               CASE WHEN locator = '' THEN change_type
                    ELSE last_value(change_type) OVER (
                        PARTITION BY doc_id,
                                     coalesce(target_article_number, host_article_number),
                                     locator
                        ORDER BY amend_date, event_id
                        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)
               END AS locator_latest_change_type
        FROM article_amendment
    """)
    con.commit()

    con.execute("""
        CREATE OR REPLACE VIEW v_article_currency AS
        SELECT doc_id,
               coalesce(target_article_number, host_article_number) AS article_number,
               max(norm_id)                                AS norm_id,
               count(*)                                     AS n_amendments,
               max(amend_date)                               AS last_amend_date,
               arg_max(change_type, amend_date)               AS last_change_type,
               bool_or(change_type IN ('removed', 'voided')
                       AND locator_latest_change_type IN ('removed', 'voided'))
                                                              AS has_removed_or_voided_part
        FROM v_locator_amendment_status
        GROUP BY doc_id, coalesce(target_article_number, host_article_number)
    """)
    con.commit()
    n_resolved = con.execute("""
        SELECT count(*) FROM v_locator_amendment_status
        WHERE change_type IN ('removed', 'voided')
          AND locator_latest_change_type NOT IN ('removed', 'voided')
    """).fetchone()[0]
    log(f"\nv_locator_amendment_status: {n_resolved} removed/voided event(s) are "
        "stale (a later-or-same-day event at the exact same locator gave the "
        "provision new text) — excluded from has_removed_or_voided_part")

    # An act is superseded if a later act repealed it, whole, by date+number.
    # `target_locator IS NULL` excludes the 45% of repeal-list items that
    # name only one article of the act (see the repeal_clause build above) —
    # those don't make the act itself dead. Even restricted to whole-act
    # items, 96 dst_doc_ids are still declared repealed more than once (a
    # handful of old Soviet-era acts get redundantly re-repealed by later
    # cleanup laws) — QUALIFY keeps exactly one row per act, so this view
    # stays one-row-per-doc_id for every downstream JOIN ON doc_id, in this
    # app and in app_llc.py.
    con.execute("""
        CREATE OR REPLACE VIEW v_act_currency AS
        WITH whole_repeal AS (
            SELECT dst_doc_id, src_doc_id, evidence
            FROM repeal_clause
            WHERE dst_doc_id IS NOT NULL AND target_locator IS NULL
            QUALIFY row_number() OVER (PARTITION BY dst_doc_id ORDER BY cited_date) = 1
        )
        SELECT a.doc_id, a.doc_title, a.doc_date, a.doc_number, a.tier, a.status AS corpus_status,
               r.src_doc_id AS repealed_by, ra.doc_title AS repealed_by_title,
               ra.doc_date  AS repealed_on, r.evidence AS repeal_evidence,
               CASE WHEN r.src_doc_id IS NOT NULL THEN 'superseded' ELSE 'no repeal found' END
                   AS derived_status
        FROM act a
        LEFT JOIN whole_repeal r ON r.dst_doc_id = a.doc_id
        LEFT JOIN act ra         ON ra.doc_id = r.src_doc_id
    """)
    con.commit()

    # A finer-grained currency signal than v_act_currency's whole-act
    # supersession: `repeal_clause.target_locator IS NOT NULL` rows record an
    # act that is itself still current law but has had one or more individual
    # articles voided by a *later* cleanup act (the same "kuchini yoʻqotgan
    # deb topilsin" list, just naming one article instead of the whole act —
    # see the target_locator build above). Not surfaced anywhere until now
    # (flagged 2026-09-18 in DAILY_REVIEW.md); one row per dst_doc_id so it
    # joins the same way v_act_currency does.
    con.execute("""
        CREATE OR REPLACE VIEW v_act_partial_repeal AS
        SELECT r.dst_doc_id AS doc_id,
               count(*)                                AS n_voided,
               string_agg(DISTINCT r.target_locator, ', ' ORDER BY r.target_locator)
                                                         AS locators,
               max(sa.doc_date)                         AS last_voided_on,
               arg_max(sa.doc_title, sa.doc_date)        AS last_voided_by_title,
               arg_max(r.src_doc_id, sa.doc_date)        AS last_voided_by_doc_id
        FROM repeal_clause r
        JOIN act sa ON sa.doc_id = r.src_doc_id
        WHERE r.target_locator IS NOT NULL AND r.dst_doc_id IS NOT NULL
        GROUP BY r.dst_doc_id
    """)
    con.commit()
    n_partial_acts = con.execute(
        "SELECT count(*) FROM v_act_partial_repeal").fetchone()[0]
    log(f"\nv_act_partial_repeal: {n_partial_acts} acts have at least one "
        "individually-voided article/band (still current law overall)")

    # A sharper currency signal than v_article_currency.has_removed_or_voided_part
    # (a whole-article boolean): does another act's citation point at the EXACT
    # qism that article_amendment records as removed/voided, not just at the
    # article generally? Found 2026-10-28 (Data currency rotation, see
    # DAILY_REVIEW.md): of article_amendment's removed/voided rows, 9 name a
    # single qism by ordinal ("212-moddaning toʻrtinchi qismi") rather than a
    # whole article or a multi-article list — those 9 are the only ones precise
    # enough to compare against link_edge.dst_qism, which is also ordinal-typed.
    # Reuses citation_extractor's own ordinal grammar/canon (cx.ORDINALS,
    # cx._ordinal_index) on both sides so "oltinchi qism" and "6-qism" compare
    # equal, instead of re-deriving the Uzbek ordinal list a second time.
    # `qismi$` is the "tahririda" grammar's nominative form ("48-moddaning
    # uchinchi qismi"); the "asosan ... sanasi" grammar (see re_asosan_locator
    # above) produces the genitive "qismining" instead ("459-moddaning
    # toʻrtinchi qismining") — same locator, different sentence case, so
    # accepted as an alternate ending rather than normalized at storage time.
    re_qism_locator = re.compile(
        r"^(?P<art>\d+)-moddaning\s+(?P<ord>" + "|".join(cx.ORDINALS) + r")\s+qismi(?:ning)?$",
        re.IGNORECASE)
    re_qism_unit = re.compile(r"^(\d+)\s*-?\s*(?:qism|band)$|^(.+?)\s+(?:qism|band)$",
                               re.IGNORECASE)

    def qism_ordinal(raw: str | None) -> int | None:
        """1-based part number from either a digit form ("5-qism") or an
        ordinal-word form ("beshinchi qism"/"5 band"), or None if neither."""
        if not raw:
            return None
        m = re_qism_unit.match(raw.strip().rstrip("."))
        if not m:
            return None
        if m.group(1):
            return int(m.group(1))
        idx = cx._ordinal_index(m.group(2))
        return idx + 1 if idx is not None else None

    void_qism = {}  # (doc_id, article_number, qism_ordinal) -> amend event_id
    for event_id, doc_id, locator in con.execute("""
        SELECT event_id, doc_id, locator FROM v_locator_amendment_status
        WHERE change_type IN ('removed', 'voided') AND locator <> ''
          AND locator_latest_change_type IN ('removed', 'voided')
    """).fetchall():
        m = re_qism_locator.match(locator.strip())
        if m:
            void_qism[(doc_id, m.group("art"), cx._ordinal_index(m.group("ord")) + 1)] = event_id

    con.execute("""
        CREATE OR REPLACE TABLE qism_void_citation (
            edge_id         BIGINT,
            amend_event_id  INTEGER
        );
    """)
    void_doc_ids = sorted({k[0] for k in void_qism})
    hits = []
    for edge_id, doc_id, art, qism in con.execute("""
        SELECT edge_id, dst_doc_id, dst_article_number, dst_qism FROM link_edge
        WHERE dst_doc_id = ANY(?) AND dst_qism IS NOT NULL AND dst_article_number IS NOT NULL
    """, [void_doc_ids]).fetchall():
        event_id = void_qism.get((doc_id, art, qism_ordinal(qism)))
        if event_id is not None:
            hits.append((edge_id, event_id))
    if hits:
        con.executemany("INSERT INTO qism_void_citation VALUES (?, ?)", hits)
    con.commit()

    con.execute("""
        CREATE OR REPLACE VIEW v_qism_void_citation AS
        SELECT e.edge_id, e.src_doc_id, e.dst_doc_id, e.dst_article_number,
               e.dst_qism, e.evidence_kind, e.confidence, e.evidence_clean,
               am.locator AS voided_locator, am.change_type AS voided_change_type,
               am.amend_date AS voided_on, am.amending_doc_id,
               va.doc_title AS voided_by_title
        FROM qism_void_citation q
        JOIN link_edge e ON e.edge_id = q.edge_id
        JOIN article_amendment am ON am.event_id = q.amend_event_id
        LEFT JOIN act va ON va.doc_id = am.amending_doc_id
    """)
    con.commit()
    n_normative = con.execute(
        "SELECT count(*) FROM v_qism_void_citation WHERE evidence_kind = 'normative'"
    ).fetchone()[0]
    log(f"\nv_qism_void_citation: {len(void_qism)} qism-specific removed/voided "
        f"locators parsed; {len(hits)} link_edge citation(s) target that exact "
        f"qism ({n_normative} of them normative, i.e. the citing act's own text, "
        "not editorial apparatus) — see DAILY_REVIEW.md 2026-10-28 for the full trace.")

    # A new currency signal built from a source this project had never mined:
    # the English markdown's OWN per-article amendment footnote, e.g. "(Article
    # 1 was amended in accordance with the Law of the Republic of Uzbekistan
    # dated ... No. ZRU-476)". Found 2026-10-31 (Data currency rotation, see
    # DAILY_REVIEW.md): `norm_unit.en_align_status` only certifies STRUCTURAL
    # alignment (the English article's number/title matches the Uzbek one) —
    # it says nothing about whether the English article's own TEXT reflects the
    # most recent substantive amendment. The English markdown carries its own
    # independent "as of" footnote per article, naming the Law(s) that last
    # changed it, with an act number (ZRU-NNN) that is the *same* decree number
    # as the Uzbek-mined article_amendment.amend_act_number (OʻRQ-NNN) — just a
    # different language's abbreviation for the identical, globally monotonic
    # sequence number, confirmed 1:1 consistent against amend_date corpus-wide
    # (66 distinct act numbers, zero amend_date conflicts). That shared ID lets
    # the two independently-populated sources be compared directly, without
    # ever having to parse or disambiguate the footnote's own date text (which
    # mixes "Month DD, YYYY" and bare numeric dates inconsistently, sometimes
    # even DD.MM vs MM.DD within the same footnote's comma-separated list —
    # another latent gap, not pursued, since the act-number join sidesteps it
    # entirely).
    #
    # One real wrinkle reused rather than re-solved: article_number "261" is
    # already-known ambiguous (verify_transfer.py's own
    # `review_ambiguous_key` finding) — it is shared by Article 26¹'s norm_id
    # and the unrelated, independently-numbered Article 261's norm_id. Joining
    # by that bare text would silently conflate the two articles' amendment
    # histories, so this signal always prefers `article_amendment.norm_id`
    # (populated for 288/612 rows) and only falls back to the
    # article_number text match for norm_units whose article_number is NOT
    # shared by a second norm_id — i.e. every case except that one pair.
    footnote_re = re.compile(
        r"in\s+accordance\s+with\s+the\s+Laws?\s+of\s+the\s+Republic\s+of\s+"
        r"Uzbekistan\s+dated(?P<body>.*?)\)_",
        re.IGNORECASE | re.DOTALL)
    actnum_re = re.compile(r"Z\s*R\s*U\s*-\s*(\d+)", re.IGNORECASE)

    footnote_hits = []  # (norm_id, act_number)
    for norm_id, text in con.execute("""
        SELECT norm_id, article_text_en FROM norm_unit
        WHERE article_text_en IS NOT NULL
    """).fetchall():
        nums = set()
        for fm in footnote_re.finditer(text):
            nums.update(int(n) for n in actnum_re.findall(fm.group("body")))
        for n in nums:
            footnote_hits.append((norm_id, n))

    con.execute("""
        CREATE OR REPLACE TABLE en_amendment_footnote (
            norm_id     VARCHAR,
            act_number  INTEGER
        );
    """)
    con.executemany(
        "INSERT INTO en_amendment_footnote VALUES (?, ?)", footnote_hits)
    con.commit()

    ambiguous_article_numbers = {
        row[0] for row in con.execute("""
            SELECT article_number FROM norm_unit
            WHERE article_text_en IS NOT NULL
            GROUP BY article_number HAVING count(DISTINCT norm_id) > 1
        """).fetchall()
    }
    # change_type is tracked per (key, act_num) too, not just the act-number
    # set itself: unlike amend_date (one value per act number corpus-wide,
    # confirmed 2026-10-31), change_type is NOT constant per act number — the
    # same omnibus law can e.g. restate one article while removing a qism of
    # another in the same event (36 (norm_id, act_num) pairs corpus-wide carry
    # >1 row; 5 of those also carry >1 distinct change_type). Scoping by
    # norm_id/article_number here, the same way the act-number sets
    # themselves already are, avoids a global act-number-only join silently
    # picking up another article's change_type for this one (the join
    # `v_en_amendment_staleness` previously used for `uz_latest_amend_date`
    # is safe to leave act-number-only — that value genuinely doesn't vary by
    # target article — but the same shape of join would be wrong here).
    # `amend_act_number` carries two historically-sequential formats (see its
    # own generation above): modern "OʻRQ-<N>" (587/612 rows) and the legacy
    # pre-2013 "<N>-I-son"/"<N>-II-son" session-numbered form (25/612 rows,
    # dates 1997-2004 only — Uzbekistan retired that scheme before OʻRQ
    # numbering began). Found 2026-11-25 (Data currency rotation): anchoring
    # the digit-extraction regex to the END of the string (`(\d+)$`) matches
    # "OʻRQ-1109" fine but NEVER matches a legacy value, since those end in
    # the literal word "son", not a digit — all 25 legacy-numbered events
    # were silently dropped from `uz_by_norm_id`/`uz_by_article_number`
    # entirely (`if not m: continue`), with no error. Live impact today is
    # exactly zero: measured corpus-wide, the 17 distinct (norm_id or
    # article_number) keys any legacy event touches at all either (a) also
    # carry a later OʻRQ event (5 General-Part norm_ids — a38/a40/a46/a75/
    # a77 — where the legacy date is always earlier, so it was never the
    # `max()` anyway), or (b) belong to the Second Part (doc_id -180552),
    # which this signal already scopes to General-Part-only by construction
    # (`norm_id` stays NULL there) — re-running the full `en_amendment_
    # staleness` build with the fix below byte-for-byte reproduces all 39
    # existing rows, zero changed, zero added, zero removed (see
    # DAILY_REVIEW.md). Fixed anyway rather than left latent, same
    # precedent as the 2026-11-16/2026-11-22 guards: the END-anchor was
    # never load-bearing (every format's digit run is the FIRST one in the
    # string, whether "OʻRQ-1109" or "832-I-son"), so matching the first
    # digit run unconditionally is strictly more correct and costs nothing
    # today while closing the gap for good.
    uz_by_norm_id: dict[str, set[int]] = {}
    uz_by_article_number: dict[str, set[int]] = {}
    uz_types_by_norm_id: dict[str, dict[int, set[str]]] = {}
    uz_types_by_article_number: dict[str, dict[int, set[str]]] = {}
    for norm_id, art_num, amend_act_number, change_type in con.execute("""
        SELECT norm_id, target_article_number, amend_act_number, change_type
        FROM article_amendment WHERE amend_act_number IS NOT NULL
    """).fetchall():
        m = re.search(r"(\d+)", amend_act_number)
        if not m:
            continue
        n = int(m.group(1))
        if norm_id is not None:
            uz_by_norm_id.setdefault(norm_id, set()).add(n)
            uz_types_by_norm_id.setdefault(norm_id, {}).setdefault(n, set()).add(change_type)
        elif art_num is not None and art_num not in ambiguous_article_numbers:
            uz_by_article_number.setdefault(art_num, set()).add(n)
            uz_types_by_article_number.setdefault(art_num, {}).setdefault(n, set()).add(change_type)

    staleness_rows = []  # (norm_id, en_latest_act_number, uz_latest_act_number, uz_latest_change_type)
    en_by_norm_id: dict[str, set[int]] = {}
    for norm_id, n in footnote_hits:
        en_by_norm_id.setdefault(norm_id, set()).add(n)

    article_number_by_norm_id = dict(con.execute(
        "SELECT norm_id, article_number FROM norm_unit "
        "WHERE article_text_en IS NOT NULL").fetchall())

    for norm_id, en_nums in en_by_norm_id.items():
        uz_nums = set(uz_by_norm_id.get(norm_id, set()))
        art_num = article_number_by_norm_id.get(norm_id)
        if art_num is not None:
            uz_nums |= uz_by_article_number.get(art_num, set())
        if not uz_nums:
            continue
        latest = max(uz_nums)
        types: set[str] = set()
        types |= uz_types_by_norm_id.get(norm_id, {}).get(latest, set())
        if art_num is not None:
            types |= uz_types_by_article_number.get(art_num, {}).get(latest, set())
        staleness_rows.append(
            (norm_id, max(en_nums), latest, ",".join(sorted(types)) or None))

    con.execute("""
        CREATE OR REPLACE TABLE en_amendment_staleness (
            norm_id               VARCHAR,
            en_latest_act_number  INTEGER,
            uz_latest_act_number  INTEGER,
            uz_latest_change_type VARCHAR
        );
    """)
    con.executemany(
        "INSERT INTO en_amendment_staleness VALUES (?, ?, ?, ?)", staleness_rows)
    con.commit()

    con.execute("""
        CREATE OR REPLACE VIEW v_en_amendment_staleness AS
        SELECT s.norm_id, n.article_number, n.article_title_en,
               s.en_latest_act_number, s.uz_latest_act_number,
               (s.en_latest_act_number < s.uz_latest_act_number) AS en_text_stale,
               ea.amend_date AS uz_latest_amend_date,
               s.uz_latest_change_type,
               date_diff('day', CAST(ea.amend_date AS DATE), current_date())
                   AS days_since_uz_amend
        FROM en_amendment_staleness s
        JOIN norm_unit n ON n.norm_id = s.norm_id
        LEFT JOIN (
            SELECT DISTINCT amend_act_number, amend_date FROM article_amendment
        ) ea ON regexp_extract(ea.amend_act_number, '(\\d+)') =
                CAST(s.uz_latest_act_number AS VARCHAR)
    """)
    con.commit()
    n_stale = con.execute(
        "SELECT count(*) FROM v_en_amendment_staleness WHERE en_text_stale"
    ).fetchone()[0]
    n_stale_restated = con.execute("""
        SELECT count(*) FROM v_en_amendment_staleness
        WHERE en_text_stale AND uz_latest_change_type = 'restated'
    """).fetchone()[0]
    log(f"\nv_en_amendment_staleness: {len(staleness_rows)} General Part articles "
        f"carry a dated EN amendment footnote AND a resolvable UZ-mined amendment "
        f"act number; {n_stale} of them have an EN footnote older than the "
        "latest UZ-mined amendment — the displayed English article text may not "
        f"reflect current law ({n_stale_restated}/{n_stale} of those were missed "
        "because the article was fully *restated*, not just supplemented). "
        "See DAILY_REVIEW.md 2026-10-31 and 2026-11-06 for the full trace.")

    log("\nGeneral Part coverage:")
    cov = con.execute(f"""
        SELECT count(DISTINCT dst_norm_id) FROM link_edge
        WHERE dst_doc_id = {cx.DOC_GENERAL} AND dst_norm_id IS NOT NULL
    """).fetchone()[0]
    below = con.execute(f"""
        SELECT count(DISTINCT dst_norm_id) FROM link_edge
        WHERE dst_doc_id = {cx.DOC_GENERAL} AND hierarchy_rel = 'below'
    """).fetchone()[0]
    log(f"  {cov}/386 articles have at least one incoming edge")
    log(f"  {below}/386 have at least one edge from a LOWER act (realization)")
    con.close()
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
