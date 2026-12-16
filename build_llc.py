#!/usr/bin/env python
"""
LLC slice — a single-institution dossier built on the General Part foundation.

Navigating all 386 General Part articles is too broad to be useful day to day.
This narrows to one institution, the limited liability company (masʼuliyati
cheklangan jamiyat, MCHJ), and assembles the three axes around it:

    foundation   Civil Code General Part articles the LLC rests on
    special law  the LLC Law's own articles, the tier below the Code
    realization  acts below the special law that implement it

The skeleton (stages) is DERIVED from the current LLC Law's own chapters, not
invented: the legislator already grouped the institution's lifecycle.  Only the
Civil Code foundation mapping is curated, because deciding which general norm a
company-law chapter rests on is a legal judgment, and it is recorded per stage
with a rationale so the owner can overrule it.

    python build_llc.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "corpus.duckdb"
PARQUET = ROOT / "articles" / "train-00000-of-00001.parquet"

# The institution.
LLC_LAW_CURRENT = -8151376        # 2026-04-21, 71 articles, 8 chapters
LLC_LAW_PRIOR = -22525            # 2001-12-06, repealed by art. 68 of the 2026 Law
CC_GENERAL = -111189

# Civil Code General Part articles the LLC rests on, per stage of the LLC Law's
# own chapter structure.  `None` in the article list means the stage has no
# distinct general-part anchor beyond the ones its parent stage already carries.
#   stage key -> {cc article number: why it is the foundation}
FOUNDATION: dict[int, dict[str, str]] = {
    1: {  # Umumiy qoidalar — general provisions / legal status
        "39": "defines what a legal entity is; the LLC is one",
        "40": "types of legal entities — places the LLC among commercial organisations",
        "41": "legal capacity, which the LLC exercises",
        "45": "bodies of a legal entity — the genus of the LLC's governance organs",
        "46": "name and location, specialised by LLC Law art. 5",
        "47": "representative offices and branches, specialised by LLC Law art. 6",
        "48": "liability of a legal entity, specialised by LLC Law art. 4",
        "58": "basic rules on business partnerships and companies — the LLC's family",
        "59": "rights and obligations of participants in a business company",
        "62": "THE anchor: 'Masʼuliyati cheklangan jamiyat' defines the LLC in the Code",
    },
    2: {  # Jamiyatni taʼsis etish — formation
        "42": "creation of legal entities",
        "43": "constituent documents, specialised by LLC Law arts. 12-14",
        "44": "state registration of legal entities",
    },
    3: {  # Ustav fondi — charter capital
        "62": "art. 62 fixes the charter-fund rule the LLC Law elaborates",
    },
    4: {  # Boshqaruv — governance
        "45": "bodies of a legal entity acquire their competence here",
    },
    5: {  # Manfaatdorlik / yirik bitimlar — interested-party and major transactions
        "101": "concept and form of transactions — the genus of a 'major transaction'",
        "102": "types of transactions",
        "113": "invalidity of transactions, the sanction behind the approval rules",
    },
    6: {},  # Nazorat — audit/control: no distinct General Part anchor
    7: {  # Affillangan shaxslar — affiliated persons
        "67": "subsidiary business company",
        "68": "dependent business company",
    },
    8: {  # Qayta tashkil etish va tugatish — reorganisation and liquidation
        "49": "reorganisation of a legal entity",
        "50": "legal succession on reorganisation",
        "51": "transfer deed and separation balance sheet",
        "52": "creditors' guarantees on reorganisation",
        "53": "liquidation of a legal entity",
        "54": "decision to liquidate",
        "55": "liquidation procedure",
        "56": "satisfaction of creditors' claims",
        "57": "insolvency of a legal entity",
    },
}

# Articles the Code once carried for company forms and no longer does. Checked
# 2026-10-25: every corpus-wide "dangling" match against this list is LexUZ's own
# editorial apparatus (evidence_kind='editorial'), not an act's normative text
# actually citing them -- see DAILY_REVIEW.md, Data currency, 2026-10-25.
REPEALED_COMPANY_ARTICLES = ["63", "65", "66", "70", "71", "72"]

# An act referring to the LLC Law by its title, rather than to the Code.
RE_LLC_LAW_REF = re.compile(
    r"mas.?uliyati\s+cheklangan(?:\s+hamda\s+qo.?shimcha\s+mas.?uliyatli)?"
    r"\s+jamiyat\w*\s+to.?g.?risida",
    re.IGNORECASE,
)


def log(msg: str = "") -> None:
    print(msg, flush=True)


def main() -> int:
    con = duckdb.connect(str(DB_PATH))
    raw = f"read_parquet('{PARQUET.as_posix()}', file_row_number=true)"

    # ------------------------------------------------------- stages (derived)
    # The LLC Law states its own chapters; parse "N-bob. Title" and take each
    # chapter's article span from the rows themselves.
    chapters = con.execute(f"""
        SELECT
            CAST(regexp_extract(chapter, '^(\\d+)-bob', 1) AS INTEGER) AS stage_no,
            regexp_replace(chapter, '^\\d+-bob\\.\\s*', '')            AS stage_label,
            min(CAST(article_number AS INTEGER))                       AS art_from,
            max(CAST(article_number AS INTEGER))                       AS art_to,
            count(*)                                                   AS n_articles
        FROM {raw}
        WHERE doc_id = {LLC_LAW_CURRENT} AND regexp_matches(chapter, '^\\d+-bob')
        GROUP BY 1, 2 ORDER BY 1
    """).fetchall()
    if not chapters:
        log("ERROR: could not derive chapters from the current LLC Law")
        return 1

    con.execute("""
        CREATE OR REPLACE TABLE llc_stage (
            stage_no    INTEGER PRIMARY KEY,
            stage_label VARCHAR,      -- as the law titles it (Uzbek)
            art_from    INTEGER,      -- LLC Law article span
            art_to      INTEGER,
            n_articles  INTEGER,
            n_foundation INTEGER      -- Civil Code articles it rests on
        );
    """)
    con.executemany(
        "INSERT INTO llc_stage VALUES (?, ?, ?, ?, ?, ?)",
        [(c[0], c[1], c[2], c[3], c[4], len(FOUNDATION.get(c[0], {}))) for c in chapters],
    )
    log(f"llc_stage: {len(chapters)} stages derived from the current LLC Law's chapters")

    # -------------------------------------------------------------- the norms
    # Two layers in one table: the Code's general norm and the special law's
    # article that specialises it.  `layer` keeps them distinguishable.
    con.execute("""
        CREATE OR REPLACE TABLE llc_norm (
            norm_key     VARCHAR PRIMARY KEY,
            stage_no     INTEGER,
            layer        VARCHAR,     -- foundation (Civil Code) | special (LLC Law)
            doc_id       BIGINT,
            article_number VARCHAR,
            article_title  VARCHAR,
            article_text   VARCHAR,
            article_title_en VARCHAR, -- Civil Code only
            cc_norm_id     VARCHAR,   -- link into norm_unit for foundation rows
            rationale      VARCHAR,   -- why this Code article founds this stage
            row_id         BIGINT
        );
    """)

    rows: list[list] = []
    # foundation layer — curated, joined to the verified norm_unit table
    seen: set[str] = set()
    for stage_no, arts in FOUNDATION.items():
        for art, why in arts.items():
            rec = con.execute("""
                SELECT norm_id, article_number, article_title_uz, article_text_uz,
                       article_title_en, src_row
                FROM norm_unit WHERE article_number = ? AND superscript IS NULL
            """, [art]).fetchone()
            if not rec:
                log(f"  WARN foundation article {art} not in the corpus (repealed?)")
                continue
            key = f"F{stage_no}-{art}"
            if key in seen:
                continue
            seen.add(key)
            rows.append([key, stage_no, "foundation", CC_GENERAL, rec[1], rec[2],
                         rec[3], rec[4], rec[0], why, rec[5]])

    # special layer — every article of the current LLC Law, placed in its chapter
    for r in con.execute(f"""
        SELECT file_row_number, article_number, article_title, article_text,
               CAST(regexp_extract(chapter, '^(\\d+)-bob', 1) AS INTEGER) AS stage_no
        FROM {raw}
        WHERE doc_id = {LLC_LAW_CURRENT} AND regexp_matches(chapter, '^\\d+-bob')
        ORDER BY file_row_number
    """).fetchall():
        rows.append([f"L{r[1]}", r[4], "special", LLC_LAW_CURRENT, r[1], r[2],
                     r[3], None, None, None, r[0]])

    con.executemany("INSERT INTO llc_norm VALUES (" + ",".join("?" * 11) + ")", rows)
    con.commit()
    n_found = sum(1 for r in rows if r[2] == "foundation")
    log(f"llc_norm: {n_found} foundation (Civil Code) + {len(rows)-n_found} special "
        f"(LLC Law) norms")

    # ------------------------------------------------- implementing acts below
    # Two independent routes to the same question — which acts implement the
    # LLC?  (a) they cite a Civil Code article the LLC rests on; (b) they name
    # the LLC Law itself.  Route (b) is new: link_edge only tracks the Code.
    con.execute("""
        CREATE OR REPLACE TABLE llc_implementing_act (
            doc_id      BIGINT,
            route       VARCHAR,     -- cites_cc_foundation | names_llc_law
            tier        INTEGER,
            doc_title   VARCHAR,
            doc_date    VARCHAR,
            n_hits      INTEGER,
            n_normative INTEGER,     -- of n_hits, how many are evidence_kind='normative'
                                      -- (found in the act's own article_text), not just
                                      -- LexUZ's editorial cross_references apparatus
            stages      VARCHAR,     -- stages touched, for cites_cc_foundation
            derived_status VARCHAR,
            evidence    VARCHAR
        );
    """)

    # count(DISTINCT e.edge_id), not count(*): two foundation articles (45, 62)
    # each anchor more than one stage, so the llc_norm join fans out to one row
    # per (edge, stage) pair for them -- a plain count(*) would double those
    # acts' hit counts. edge_id is still the unique count of citations found.
    #
    # n_normative split out 2026-12-16 (Data currency rotation): a citation
    # found via evidence_kind='normative' (the article's own article_text)
    # is real evidence the act substantively references the LLC foundation;
    # one found only via evidence_kind='editorial' (LexUZ's own added
    # cross_references column -- see build_links.py EVIDENCE_KIND map) is
    # apparatus metadata, not something the act's own operative text ever
    # said. n_hits alone conflates the two; see DAILY_REVIEW.md for the
    # measurement that motivated this (50/88 cites_cc_foundation acts are
    # 0-normative, editorial-apparatus-only).
    con.execute("""
        INSERT INTO llc_implementing_act
        SELECT e.src_doc_id, 'cites_cc_foundation', e.src_tier, a.doc_title, a.doc_date,
               count(DISTINCT e.edge_id) AS n_hits,
               count(DISTINCT e.edge_id) FILTER (WHERE e.evidence_kind = 'normative')
                                                   AS n_normative,
               string_agg(DISTINCT CAST(n.stage_no AS VARCHAR), ',') AS stages,
               c.derived_status,
               max(e.evidence_clean)
        FROM link_edge e
        JOIN act a ON a.doc_id = e.src_doc_id
        JOIN llc_norm n ON n.article_number = e.dst_article_number
                       AND n.layer = 'foundation'
        JOIN v_act_currency c ON c.doc_id = e.src_doc_id
        WHERE e.hierarchy_rel = 'below' AND e.dst_doc_id = ?
        GROUP BY 1, 2, 3, 4, 5, 9
    """, [CC_GENERAL])

    # route (b): scan for acts naming the LLC Law
    hits: dict[int, list] = {}
    cur = con.cursor().execute(f"""
        SELECT file_row_number, doc_id, article_text FROM {raw}
        WHERE doc_id NOT IN ({LLC_LAW_CURRENT}, {LLC_LAW_PRIOR})
          AND regexp_matches(lower(coalesce(article_text,'')),
                             'mas.?uliyati cheklangan')
    """)
    for row_id, doc_id, text in cur.fetchall():
        m = RE_LLC_LAW_REF.search(text or "")
        if not m:
            continue
        ev = re.sub(r"\s+", " ", text[max(0, m.start() - 110): m.end() + 110]).strip()
        rec = hits.setdefault(doc_id, [0, ev])
        rec[0] += 1
    if hits:
        meta = {r[0]: r for r in con.execute("""
            SELECT a.doc_id, a.tier, a.doc_title, a.doc_date, c.derived_status
            FROM act a JOIN v_act_currency c ON c.doc_id = a.doc_id
            WHERE a.doc_id IN (SELECT * FROM UNNEST(?))
        """, [list(hits)]).fetchall()}
        # route (b)'s own hits are already found by scanning article_text
        # directly (see the query above) -- never cross_references -- so
        # every hit here is normative by the same definition, n_normative = n_hits.
        con.executemany(
            "INSERT INTO llc_implementing_act "
            "VALUES (?, 'names_llc_law', ?, ?, ?, ?, ?, NULL, ?, ?)",
            [[d, meta[d][1], meta[d][2], meta[d][3], v[0], v[0], meta[d][4], v[1]]
             for d, v in hits.items() if d in meta],
        )
    con.commit()

    # ------------------------------------------------------------------ views
    # Realization restricted to the LLC's own foundation articles, carrying the
    # citing provision's text and whether that act is still law.
    con.execute(f"""
        CREATE OR REPLACE VIEW v_llc_realization AS
        SELECT DISTINCT
            n.stage_no, n.article_number AS cc_article, n.article_title AS cc_title,
            e.src_doc_id, a.doc_title AS src_doc_title, e.src_tier, a.doc_date,
            a.version_date AS src_version_date,
            a.source_url, e.evidence_kind, e.confidence, e.evidence_clean,
            e.ev_clean_start, e.ev_clean_end,
            p.article_number AS src_prov_number, p.article_title AS src_prov_title,
            p.article_text   AS src_prov_text, p.is_whole_act_blob,
            c.derived_status, c.repealed_by_title, e.edge_id
        FROM llc_norm n
        JOIN link_edge e ON e.dst_article_number = n.article_number
                        AND e.dst_doc_id = {CC_GENERAL} AND e.hierarchy_rel = 'below'
        JOIN act a           ON a.doc_id = e.src_doc_id
        LEFT JOIN src_provision p ON p.row_id = e.src_row_id
        JOIN v_act_currency c ON c.doc_id = e.src_doc_id
        WHERE n.layer = 'foundation'
    """)
    con.commit()

    # ----------------------------------------------------------------- report
    log("\nLLC skeleton (stage <- Civil Code foundation):")
    for s_no, label, a_from, a_to, n_art, n_f in con.execute(
            "SELECT * FROM llc_stage ORDER BY stage_no").fetchall():
        arts = ", ".join(sorted(FOUNDATION.get(s_no, {}), key=int)) or "—"
        log(f"  {s_no}. {label[:46]:<46} LLC arts {a_from}-{a_to} ({n_art})")
        log(f"     CC foundation: {arts}")

    log("\nimplementing acts found:")
    for route, tier, n in con.execute("""
        SELECT route, tier, count(DISTINCT doc_id) FROM llc_implementing_act
        GROUP BY 1, 2 ORDER BY 1, 2
    """).fetchall():
        log(f"  {route:<22} tier {tier}: {n} acts")
    sup = con.execute("""
        SELECT count(DISTINCT doc_id) FROM llc_implementing_act
        WHERE derived_status = 'superseded'
    """).fetchone()[0]
    log(f"  -> {sup} of them are provably superseded by a later act")
    n_ed_only, n_ed_only_sup = con.execute("""
        SELECT count(*), count(*) FILTER (WHERE derived_status = 'superseded')
        FROM llc_implementing_act
        WHERE route = 'cites_cc_foundation' AND n_normative = 0
    """).fetchone()
    log(f"  -> {n_ed_only} of the cites_cc_foundation acts are backed only by LexUZ's "
        f"editorial cross_references apparatus, not the act's own operative text "
        f"(n_normative = 0) -- {n_ed_only_sup} of those {sup} superseded ones among them")

    log("\nrepealed company-form articles still cited by an act's own normative text "
        "(editorial/LexUZ-apparatus matches excluded -- see REPEALED_COMPANY_ARTICLES):")
    hits = con.execute(f"""
        SELECT dst_article_number, count(*), count(DISTINCT src_doc_id)
        FROM link_edge
        WHERE dst_dangling AND evidence_kind = 'normative'
          AND dst_article_number IN ({','.join('?' * len(REPEALED_COMPANY_ARTICLES))})
        GROUP BY 1 ORDER BY CAST(dst_article_number AS INT)
    """, REPEALED_COMPANY_ARTICLES).fetchall()
    if hits:
        for art, n, acts in hits:
            log(f"  art {art}: {n} citations from {acts} acts")
    else:
        n_editorial = con.execute(f"""
            SELECT count(*) FROM link_edge
            WHERE dst_dangling AND evidence_kind <> 'normative'
              AND dst_article_number IN ({','.join('?' * len(REPEALED_COMPANY_ARTICLES))})
        """, REPEALED_COMPANY_ARTICLES).fetchone()[0]
        log(f"  none -- {n_editorial} raw dangling match(es) are LexUZ editorial "
            "apparatus, not real citations")
    con.close()
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
