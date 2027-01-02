#!/usr/bin/env python
"""
M0 verification suite — English Civil Code General Part transfer.

Deliberately does NOT trust parsed_articles.json: the English text stored in
corpus.duckdb is re-extracted straight from the markdown using the line range
recorded with each row, so parser.py and this verifier fail independently.

Checks
  AC1  count reconciliation: markdown articles == landed + explicitly reported gaps
  AC2  zero distortion: byte-exact re-extraction for EVERY landed article
       (superset of the "at least 5 random articles" requirement), plus a
       character-count report on 5 randomly sampled articles
  AC3  Uzbek intactness: raw parquet untouched (sha256 + row/column count) and
       every Uzbek article body in the derived layer identical to the parquet

Exit code 0 = all checks pass, 1 = at least one failure.

Cold start (every fresh container — see DAILY_REVIEW.md, Cleanup, 2026-11-17):
  git lfs pull && python3 -m pip install -r requirements.txt
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
PARQUET = ROOT / "articles" / "train-00000-of-00001.parquet"
DOCUMENTS = ROOT / "documents" / "train-00000-of-00001.parquet"
PARSED = ROOT / "parsed_articles.json"
MARKDOWN = ROOT / "Civil code of Uzbekistan_general part" / "Civil_Code_Part1_Updated_2025.md"
DB_PATH = ROOT / "corpus.duckdb"

CC_GENERAL_PART = -111189
EXPECTED_PARQUET_ROWS = 54_173
EXPECTED_PARQUET_COLS = 23
SAMPLE_SIZE = 5

failures: list[str] = []
warnings: list[str] = []


def log(msg: str = "") -> None:
    print(msg, flush=True)


def check(ok: bool, label: str, detail: str = "") -> bool:
    log(f"  [{'PASS' if ok else 'FAIL'}] {label}{(' — ' + detail) if detail else ''}")
    if not ok:
        failures.append(label)
    return ok


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _check_parquet_pulled() -> None:
    """Fail fast, with an actionable message, if the raw parquet is still an
    unpulled git-lfs pointer stub — every session's cold-start hits this
    (`git-lfs` isn't preinstalled), and without this check the first symptom
    is a DuckDB 'no magic bytes found' error that doesn't name the real
    cause, from deep inside AC3 rather than before anything has run."""
    size = PARQUET.stat().st_size
    if size < 10_000:
        head = PARQUET.read_bytes()[:200]
        if head.startswith(b"version https://git-lfs"):
            raise SystemExit(
                f"{PARQUET} is a git-lfs pointer stub ({size} bytes), not the "
                "real parquet file. Run: git lfs install && git lfs pull"
            )


def _check_documents_pulled() -> None:
    """Same fail-fast shape as `_check_parquet_pulled()`, for the second
    HF-dataset config (`documents/`) — read directly by AC7's article_amendment
    corroboration checks (see DAILY_REVIEW.md, Cleanup, 2026-12-21) now that
    this is the first script to actually open that parquet, not just pull it."""
    size = DOCUMENTS.stat().st_size
    if size < 10_000:
        head = DOCUMENTS.read_bytes()[:200]
        if head.startswith(b"version https://git-lfs"):
            raise SystemExit(
                f"{DOCUMENTS} is a git-lfs pointer stub ({size} bytes), not the "
                "real parquet file. Run: git lfs install && git lfs pull"
            )


def main() -> int:
    _check_parquet_pulled()
    _check_documents_pulled()
    con = duckdb.connect(str(DB_PATH), read_only=True)
    run_id, parquet_sha_at_build, markdown_sha_at_build = con.execute(
        "SELECT run_id, parquet_sha256, markdown_sha256 FROM extraction_run ORDER BY started_at DESC LIMIT 1"
    ).fetchone()
    log(f"verifying run {run_id}\n")

    md_lines = MARKDOWN.read_text(encoding="utf-8").splitlines(keepends=True)
    parsed = json.loads(PARSED.read_text(encoding="utf-8"))
    md_total = len(parsed["articles"])

    # ------------------------------------------------------------------ AC1
    log("AC1  count reconciliation")
    landed = con.execute(
        "SELECT count(*) FROM norm_unit WHERE article_text_en IS NOT NULL"
    ).fetchone()[0]
    uz_rows = con.execute("SELECT count(*) FROM norm_unit").fetchone()[0]
    md_only = con.execute(
        "SELECT count(*) FROM en_transfer_report WHERE run_id = ? AND kind IN ('md_only','md_only_occurrence')",
        [run_id],
    ).fetchone()[0]
    db_only = con.execute(
        "SELECT count(*) FROM en_transfer_report WHERE run_id = ? AND kind IN ('db_only','db_only_occurrence')",
        [run_id],
    ).fetchone()[0]

    check(landed + md_only == md_total,
          "every markdown article is either landed or explicitly reported",
          f"{landed} landed + {md_only} reported unmatched = {landed + md_only} (markdown has {md_total})")
    check(landed + db_only == uz_rows,
          "every Uzbek article either carries English text or is explicitly reported",
          f"{landed} + {db_only} = {landed + db_only} (corpus has {uz_rows})")
    check(con.execute(
              "SELECT count(*) FROM norm_unit WHERE article_text_en IS NOT NULL AND trim(article_text_en) = ''"
          ).fetchone()[0] == 0,
          "no landed article has empty English text")
    check(len(set(con.execute("SELECT norm_id FROM norm_unit").fetchall())) == uz_rows,
          "norm_id is unique across norm units")
    check(con.execute(
              "SELECT count(*) FROM norm_unit WHERE article_text_en IS NOT NULL AND en_align_status IS NULL"
          ).fetchone()[0] == 0,
          "every landed article carries an alignment status")
    suspect = con.execute("""
        SELECT en_display_number, article_title_uz, article_title_en FROM norm_unit
        WHERE en_align_status <> 'aligned'
    """).fetchall()
    log(f"  [INFO] {len(suspect)} article(s) flagged as not safely aligned (text kept, excluded from 'aligned'):")
    for d, tu, te in suspect:
        log(f"         {d}: UZ {tu!r} vs EN {te!r}")

    # ------------------------------------------------------------------ AC2
    log("\nAC2  zero distortion / zero truncation")
    rows = con.execute("""
        SELECT norm_id, article_number, en_display_number, article_text_en, en_line_start, en_line_end
        FROM norm_unit WHERE article_text_en IS NOT NULL ORDER BY src_row
    """).fetchall()

    mismatched: list[str] = []
    nfc_only: list[str] = []
    for norm_id, art_no, display, text_en, l0, l1 in rows:
        # line_start is the heading line (1-based); the body is everything after
        # it through line_end inclusive.
        expected = "".join(md_lines[l0:l1]).strip()
        if text_en != expected:
            if unicodedata.normalize("NFC", text_en) == unicodedata.normalize("NFC", expected):
                nfc_only.append(norm_id)
            else:
                mismatched.append(
                    f"{norm_id} ({display}): db={len(text_en)} chars, markdown={len(expected)} chars"
                )

    check(not mismatched,
          f"all {len(rows)} landed articles are byte-identical to a fresh markdown re-extraction",
          "" if not mismatched else f"{len(mismatched)} mismatch(es): " + "; ".join(mismatched[:5]))
    if nfc_only:
        warnings.append(f"{len(nfc_only)} article(s) differ only by Unicode normalisation form")

    check(sha256_file(MARKDOWN) == markdown_sha_at_build,
          "markdown source unchanged since the transfer ran",
          f"sha256 {markdown_sha_at_build[:16]}...")

    # Truncation is what a character-count comparison actually catches, so report
    # it explicitly on a random sample as the acceptance criteria require.
    random.seed(0xC0DE)  # reproducible sample; the exhaustive check above is the real guarantee
    log(f"\n  random sample of {SAMPLE_SIZE} articles — character counts (db vs markdown):")
    if len(rows) < SAMPLE_SIZE:
        check(False, f"at least {SAMPLE_SIZE} landed articles available to sample",
              f"only {len(rows)} — the build did not complete; re-run build_corpus_db.py")
        rows = rows * 0 or []
    for norm_id, art_no, display, text_en, l0, l1 in random.sample(rows, min(SAMPLE_SIZE, len(rows))):
        expected = "".join(md_lines[l0:l1]).strip()
        flag = "ok" if len(text_en) == len(expected) else "MISMATCH"
        log(f"    {display:<22} lines {l0}-{l1:<5} db={len(text_en):>6}  md={len(expected):>6}  {flag}")
        if len(text_en) != len(expected):
            failures.append(f"sampled char-count mismatch on {norm_id}")

    shortest = con.execute("""
        SELECT en_display_number, length(article_text_en) FROM norm_unit
        WHERE article_text_en IS NOT NULL ORDER BY 2 LIMIT 3
    """).fetchall()
    log(f"  shortest landed articles (truncation smoke test): {shortest}")

    # ------------------------------------------------------------------ AC3
    log("\nAC3  Uzbek text intactness")
    check(sha256_file(PARQUET) == parquet_sha_at_build,
          "raw parquet byte-identical to its state before the transfer",
          f"sha256 {parquet_sha_at_build[:16]}...")

    raw = f"read_parquet('{PARQUET.as_posix()}', file_row_number=true)"
    n_rows = con.execute(f"SELECT count(*) FROM {raw}").fetchone()[0]
    n_cols = len(con.execute(f"DESCRIBE SELECT * FROM {raw}").fetchall()) - 1  # minus file_row_number
    check(n_rows == EXPECTED_PARQUET_ROWS, "parquet row count unchanged", f"{n_rows}")
    check(n_cols == EXPECTED_PARQUET_COLS,
          "parquet column count unchanged (no column appended to the raw layer)", f"{n_cols}")

    drift = con.execute(f"""
        WITH src AS (
            SELECT file_row_number AS src_row, article_number, article_title, article_text
            FROM {raw} WHERE doc_id = {CC_GENERAL_PART}
        )
        SELECT count(*) FROM src JOIN norm_unit n USING (src_row)
        WHERE src.article_text IS DISTINCT FROM n.article_text_uz
           OR src.article_title IS DISTINCT FROM n.article_title_uz
           OR src.article_number IS DISTINCT FROM n.article_number
    """).fetchone()[0]
    check(drift == 0,
          f"all {uz_rows} Uzbek article bodies/titles in the derived layer identical to the parquet",
          f"{drift} row(s) drifted" if drift else "")

    # ------------------------------------------------------------------ AC4
    log("\nAC4  structural tree (M1)")
    import structure_parser

    nodes = structure_parser.parse_structure()
    check(not structure_parser.validate(nodes),
          "structure source is contiguous, non-overlapping and gap-free",
          f"{len(nodes)} nodes, articles 1-{max(n.art_to for n in structure_parser.leaf_ranges(nodes))}")
    check(con.execute("SELECT count(*) FROM norm_unit WHERE struct_node_id IS NULL").fetchone()[0] == 0,
          f"all {uz_rows} norm units attached to a structural node")
    check(con.execute("""
              SELECT count(*) FROM norm_unit n JOIN struct_node s ON s.node_id = n.struct_node_id
              WHERE n.article_base NOT BETWEEN s.art_from AND s.art_to
          """).fetchone()[0] == 0,
          "every norm unit's base article falls inside its node's declared range")
    check(con.execute("SELECT coalesce(sum(n_units), 0) FROM struct_node").fetchone()[0] == uz_rows,
          "structural unit counts sum to the corpus row count")

    # The superscript set is known independently from the English markdown.
    md_superscripts = {a["db_article_number_key"] for a in parsed["articles"] if a["superscript"]}
    db_superscripts = {r[0] for r in con.execute(
        "SELECT article_number FROM norm_unit WHERE superscript IS NOT NULL").fetchall()}
    check(md_superscripts == db_superscripts,
          f"superscript articles identified from structure match the markdown's {len(md_superscripts)}",
          "" if md_superscripts == db_superscripts
          else f"structure-only {sorted(db_superscripts - md_superscripts)}, "
               f"markdown-only {sorted(md_superscripts - db_superscripts)}")
    check(con.execute("SELECT count(*) FROM v_general_part WHERE breadcrumb IS NULL").fetchone()[0] == 0,
          "every article resolves to a full structural breadcrumb")

    # ------------------------------------------------------------------ AC5
    log("\nAC5  realization graph (M2)")
    have_edges = con.execute(
        "SELECT count(*) FROM duckdb_tables() WHERE table_name = 'link_edge'"
    ).fetchone()[0]
    if not have_edges:
        log("  [SKIP] link_edge not built yet — run build_links.py")
    else:
        import citation_extractor as cx_

        check(cx_._selftest() == 0, "citation extractor self-tests pass")
        n_edges = con.execute("SELECT count(*) FROM link_edge").fetchone()[0]
        check(con.execute(
                  "SELECT count(*) FROM link_edge WHERE evidence IS NULL OR trim(evidence) = ''"
              ).fetchone()[0] == 0,
              f"all {n_edges} edges carry evidence text")
        check(con.execute(f"""
                  SELECT count(*) FROM link_edge
                  WHERE dst_kind = 'article' AND dst_doc_id = {CC_GENERAL_PART}
                    AND dst_norm_id IS NULL AND NOT dst_dangling
              """).fetchone()[0] == 0,
              "every General Part article edge either resolves or is flagged dangling")
        dangling = con.execute(
            "SELECT count(*), count(DISTINCT dst_article_number) FROM link_edge WHERE dst_dangling"
        ).fetchone()
        log(f"  [INFO] {dangling[0]} citation(s) point at {dangling[1]} repealed article(s) "
            f"— acts still referencing provisions the 2026 corpus no longer contains")
        check(con.execute("""
                  SELECT count(*) FROM link_edge e LEFT JOIN norm_unit n ON n.norm_id = e.dst_norm_id
                  WHERE e.dst_norm_id IS NOT NULL AND n.norm_id IS NULL
              """).fetchone()[0] == 0,
              "no edge points at a non-existent norm unit")
        check(con.execute("""
                  SELECT count(*) FROM link_edge e LEFT JOIN corpus_row r ON r.row_id = e.src_row_id
                  WHERE r.row_id IS NULL
              """).fetchone()[0] == 0,
              "every edge's citing row exists in the corpus index")
        check(con.execute(
                  "SELECT count(*) FROM link_edge WHERE hierarchy_rel = 'below' AND src_tier <= 2"
              ).fetchone()[0] == 0,
              "no edge claims realization from an act at or above the Code's tier")
        # The gazette-citation false positive class must stay eradicated: an
        # article number that is itself one of a gazette's own item locators
        # (e.g. "56-modda" inside "(...Axborotnomasi, 1997-yil, № 2, 56-modda)")
        # must never be mined as a Code article. A plain "does the evidence
        # TEXT mention a gazette record nearby" check is too blunt once
        # citation_extractor.py correctly recovers a REAL citation that
        # legitimately sits right after the Code's own bibliographic
        # parenthetical (2026-09-29 fix, see DAILY_REVIEW.md): that evidence
        # snippet's 90-char padding still mentions "Axborotnomasi"/"№" as
        # nearby context even though the matched digits themselves are
        # outside the parenthetical. So check precisely: strip every
        # *balanced* publication-record parenthetical out of the evidence
        # text first, then see if the cited article number + "modda" still
        # survives outside it -- if it does, the match was never inside the
        # parenthetical in the first place, and it's not a gazette citation.
        pub_paren_re = re.compile(
            r"\([^()]*(?:axborotnomasi|vedomosti|to[ʻ']?plam|№)[^()]*\)", re.IGNORECASE)
        candidates = con.execute(r"""
            SELECT dst_article_number, evidence FROM link_edge
            WHERE dst_kind = 'article'
              AND regexp_matches(lower(evidence), 'axborotnomasi, \d{4}-yil')
              AND regexp_matches(lower(evidence), '№')
        """).fetchall()
        gazette = 0
        for article, evidence in candidates:
            stripped = pub_paren_re.sub(" ", evidence)
            still_present = re.search(
                rf"\b{re.escape(article)}\s*-?\s*modda", stripped, re.IGNORECASE)
            if not still_present:
                gazette += 1
        check(gazette == 0, "no article edge mined from an act's publication record",
              f"{gazette} suspected gazette citation(s)" if gazette else "")

        cov, real = con.execute(f"""
            SELECT count(DISTINCT dst_norm_id),
                   count(DISTINCT CASE WHEN hierarchy_rel = 'below' THEN dst_norm_id END)
            FROM link_edge WHERE dst_doc_id = {CC_GENERAL_PART}
        """).fetchone()
        log(f"  [INFO] {cov}/{uz_rows} General Part articles cited; "
            f"{real} have realizing acts below the Code")

    # ------------------------------------------------------------------ AC6
    log("\nAC6  OKOZ classification axis (M3)")
    have_okoz = con.execute(
        "SELECT count(*) FROM duckdb_tables() WHERE table_name = 'okoz_node'"
    ).fetchone()[0]
    if not have_okoz:
        log("  [SKIP] okoz_node not built yet — run build_okoz.py")
    else:
        import okoz_parser

        ok_nodes = okoz_parser.parse_okoz()
        ok_errors, ok_warnings = okoz_parser.validate(ok_nodes)
        check(not ok_errors, "OKOZ source tree parses without errors",
              f"{len(ok_nodes)} nodes, {len(ok_warnings)} see-also warnings")
        db_okoz = con.execute("SELECT count(*) FROM okoz_node").fetchone()[0]
        check(db_okoz == len(ok_nodes),
              "okoz_node row count matches a fresh parse of the source", f"{db_okoz}")
        check(con.execute("""
                  SELECT count(*) FROM okoz_node c
                  LEFT JOIN okoz_node p ON p.code = c.parent_code
                  WHERE c.parent_code IS NOT NULL AND p.code IS NULL
              """).fetchone()[0] == 0,
              "every non-sphere OKOZ node's parent exists")
        check(con.execute("""
                  SELECT count(*) FROM okoz_assignment a
                  LEFT JOIN okoz_node k ON k.code = a.okoz_code
                  LEFT JOIN struct_node s ON s.node_id = a.struct_node_id
                  WHERE k.code IS NULL OR s.node_id IS NULL
              """).fetchone()[0] == 0,
              "every assignment resolves to a real OKOZ code and struct node")
        classified = con.execute(
            "SELECT count(DISTINCT norm_id) FROM v_okoz_general_part").fetchone()[0]
        check(classified == uz_rows,
              f"all {uz_rows} General Part articles inherit an OKOZ classification",
              f"{classified} classified")
        check(con.execute(
                  "SELECT count(*) FROM v_okoz_general_part WHERE okoz_breadcrumb IS NULL"
              ).fetchone()[0] == 0,
              "every classification resolves to a full OKOZ breadcrumb")
        check(con.execute("""
                  SELECT count(*) FROM okoz_assignment
                  WHERE okoz_code NOT LIKE '03.%'
              """).fetchone()[0] == 0,
              "all General Part mappings stay inside sphere 03 (Civil Legislation)")
        pending = con.execute(
            "SELECT count(*) FROM okoz_assignment WHERE validated_by IS NULL"
        ).fetchone()[0]
        log(f"  [INFO] {pending} proposed mapping(s) awaiting the owner's validation")

    # ------------------------------------------------------------------ AC7
    log("\nAC7  evidence provenance, currency and the LLC slice")
    have_llc = con.execute(
        "SELECT count(*) FROM duckdb_tables() WHERE table_name = 'llc_norm'"
    ).fetchone()[0]
    if not have_llc:
        log("  [SKIP] llc_norm not built yet — run build_llc.py")
    else:
        import citation_extractor as cx_

        check(con.execute("""
                  SELECT count(*) FROM link_edge
                  WHERE evidence_kind NOT IN ('normative','editorial','amendment')
              """).fetchone()[0] == 0,
              "every edge is labelled with a known evidence kind")
        check(con.execute("""
                  SELECT count(*) FROM link_edge
                  WHERE (source_field = 'article_text'      AND evidence_kind <> 'normative')
                     OR (source_field = 'cross_references'  AND evidence_kind <> 'editorial')
                     OR (source_field = 'amendment_note'    AND evidence_kind <> 'amendment')
              """).fetchone()[0] == 0,
              "evidence kind agrees with the field the citation came from")
        # The act's own words must never rank below an editorial pointer.
        check(con.execute("""
                  SELECT count(*) FROM link_edge a JOIN link_edge b
                    ON a.dst_kind = b.dst_kind
                  WHERE a.evidence_kind = 'normative' AND b.evidence_kind = 'editorial'
                    AND a.confidence < b.confidence
              """).fetchone()[0] == 0,
              "normative evidence always outranks editorial for the same target kind")
        check(con.execute("""
                  SELECT count(*) FROM link_edge
                  WHERE evidence_clean IS NULL
                     OR evidence_clean ILIKE '%Oldingi tahrirga qarang%'
                     OR evidence_clean ILIKE '%LexUZ sharhi%'
              """).fetchone()[0] == 0,
              "displayed evidence is free of LexUZ editorial apparatus")
        # ev_clean_start/ev_clean_end (2026-11-14) locate the cited span inside
        # evidence_clean for UI highlighting, re-derived from ev_start/ev_end
        # through both of evidence_clean's own lossy transforms. A bad span
        # would silently mis-highlight rather than crash, so this is the only
        # thing standing between a build-time regression and a quietly wrong
        # bold-face in both apps.
        bad_span, unresolved = con.execute("""
            SELECT count(*) FILTER (WHERE ev_clean_start IS NOT NULL AND NOT (
                       ev_clean_start >= 0 AND ev_clean_start < ev_clean_end
                       AND ev_clean_end <= length(evidence_clean))),
                   count(*) FILTER (WHERE ev_clean_start IS NULL)
            FROM link_edge
        """).fetchone()
        check(bad_span == 0,
              "every resolved citation-highlight span is a valid, non-empty "
              "range into evidence_clean",
              f"{bad_span} out-of-range span(s)" if bad_span else "")
        if unresolved:
            log(f"  [INFO] {unresolved} link_edge row(s) have no highlight span "
                "(evidence/evidence_clean cross-check didn't match; degrades to "
                "an un-highlighted caption rather than guessing)")
        prov_missing = con.execute("""
            SELECT count(*) FROM link_edge e
            LEFT JOIN src_provision p ON p.row_id = e.src_row_id
            WHERE p.row_id IS NULL
        """).fetchone()[0]
        check(prov_missing == 0,
              "every edge resolves to its citing provision's stored text",
              f"{prov_missing} without a provision" if prov_missing else "")
        check(con.execute("""
                  SELECT count(*) FROM src_provision
                  WHERE article_text IS NULL OR trim(article_text) = ''
              """).fetchone()[0] == 0,
              "no stored citing provision is empty")

        # currency
        check(con.execute("""
                  SELECT count(*) FROM repeal_clause r
                  LEFT JOIN act a ON a.doc_id = r.dst_doc_id
                  WHERE r.dst_doc_id IS NOT NULL AND a.doc_id IS NULL
              """).fetchone()[0] == 0,
              "every resolved repeal points at a real act")
        check(con.execute("""
                  SELECT count(*) FROM repeal_clause r
                  JOIN act s ON s.doc_id = r.src_doc_id
                  JOIN act d ON d.doc_id = r.dst_doc_id
                  WHERE d.doc_date > s.doc_date
              """).fetchone()[0] == 0,
              "no act repeals something enacted after it")

        # build_links.py's dominant repeal-resolution tier, `date+title`
        # (710/885 repeal_clause items), resolves a cited (date, quoted title)
        # pair through a dict built by `SELECT doc_id, doc_date, doc_title
        # FROM act` with no ORDER BY: `by_date_title[(iso, norm_title)] = d_id`
        # silently keeps whichever act the iteration visits last if two
        # DISTINCT acts ever share the exact same (date, normalized title) —
        # the same "last write wins" dict-overwrite shape as the already-fixed
        # 2026-11-03 norm_by_article/a261 bug and the already-guarded
        # 2026-11-16 conflated-norm_id risk, just one layer over in the
        # repeal-clause resolver instead of the amendment-note resolver or the
        # currency view. Found 2026-12-04 (Data currency rotation) by
        # reproducing `by_date_title`'s exact key directly against `act`: 74
        # (date, normalized-title) pairs ARE shared by 2+ distinct doc_ids
        # today, almost all generic same-day boilerplate ("xalqaro
        # shartnomani tasdiqlash toʻgʻrisida" / international-treaty
        # ratification notices, "idoraviy ... hujjatni davlat reyestridan
        # chiqarish toʻgʻrisida" / departmental-act deregistration notices,
        # each title reused by several distinct acts dated the same day).
        # Zero live impact today: re-derived every `date+title`-resolved
        # repeal_clause row's own (date, normalized title) key from its
        # resolved act and confirmed none of the 710 land on one of the 74
        # colliding keys (mutation-tested by forcing one row's dst_doc_id onto
        # a known colliding doc_id — correctly caught). Guards the latent
        # failure mode going forward — a future repeal clause citing one of
        # these generic-titled acts would otherwise resolve to a silently
        # arbitrary target act with no error — rather than leaving it only
        # documented.
        ambiguous_title_hits = con.execute(r"""
            WITH norm_act AS (
                SELECT doc_id, substr(doc_date, 1, 10) AS iso_date,
                       trim(regexp_replace(
                           lower(regexp_replace(doc_title, '[ʻʼʻʼ‘’`]', chr(39), 'g')),
                           '\s+', ' ', 'g'
                       ), ' .,;:"' || chr(39)) AS nt
                FROM act
                WHERE doc_date IS NOT NULL AND doc_title IS NOT NULL
            ),
            dup_keys AS (
                SELECT iso_date, nt FROM norm_act
                GROUP BY 1, 2 HAVING count(DISTINCT doc_id) > 1
            )
            SELECT count(*) FROM repeal_clause r
            JOIN norm_act na ON na.doc_id = r.dst_doc_id
            JOIN dup_keys dk ON dk.iso_date = na.iso_date AND dk.nt = na.nt
            WHERE r.match_method = 'date+title'
        """).fetchone()[0]
        check(ambiguous_title_hits == 0,
              "no date+title-resolved repeal_clause row lands on a (doc_date, "
              "title) key shared by 2+ distinct acts",
              f"{ambiguous_title_hits} ambiguous resolution(s)" if ambiguous_title_hits else "")

        # v_article_currency (build_links.py) and both apps' own currency
        # lookups GROUP BY / key on (doc_id, article_number) TEXT, not norm_id.
        # The corpus has exactly one article_number text shared by two distinct
        # norm_ids today ("261" -> a261#1/a261#2, see review_ambiguous_key
        # above); as long as article_amendment events for that text key resolve
        # to only one of the two, v_article_currency's GROUP BY and the apps'
        # (doc_id, article_number)-keyed `WHERE` clause are safe. If a future
        # amendment ever targets the OTHER norm_id under the same text key, this
        # join would silently merge both norm_ids' amendment histories into one
        # row and the apps would show one norm_id's currency badge on the
        # other's article page, with no error. Guards that latent failure mode
        # rather than just documenting it.
        conflated = con.execute("""
            SELECT count(*) FROM (
                SELECT doc_id,
                       coalesce(target_article_number, host_article_number) AS article_number
                FROM article_amendment
                GROUP BY 1, 2
                HAVING count(DISTINCT norm_id) > 1
            )
        """).fetchone()[0]
        check(conflated == 0,
              "v_article_currency never merges two distinct norm_ids under one "
              "(doc_id, article_number) key",
              f"{conflated} article_number key(s) would be conflated" if conflated else "")

        # v_locator_amendment_status's chronology override (build_links.py,
        # 2026-11-10: "does a LATER-or-same-day event at the exact same
        # locator TEXT give the provision new wording") partitions on an
        # exact string match. That is blind to a later event recorded as a
        # LIST of qisms ("55-moddaning birinchi, ikkinchi va uchinchi
        # qismlari") resolving an earlier SINGLE-qism void at one of those
        # same ordinals ("55-moddaning birinchi qismi") — the two locator
        # strings never match, so has_removed_or_voided_part/void_qism would
        # keep flagging the qism as void even after a later list-form
        # restatement plainly covers it. Found 2026-11-22 (Data currency
        # rotation) while re-examining the amending side for the same
        # list-locator gap class as the 2026-11-19 repeal_clause fix: 5
        # corpus-wide locators use the plural "qismlari" list form (article
        # 55 x2, 79, 785, 1065), none of them removed/voided themselves, so
        # void_qism's own single-qism regex has no live bug — but whether a
        # list-form event could silently fail to resolve an EARLIER
        # single-qism void was never checked. Independently reimplemented
        # (not import of build_links.py's own re_qism_locator/qism_ordinal,
        # same "naive detector" rationale as the self-test call above) a
        # qism-list parser reusing only citation_extractor's ordinal
        # vocabulary, and cross-checked every removed/voided single-qism
        # locator against every later-or-same-day list-qism locator on the
        # same (doc_id, article) corpus-wide: 0 overlaps today (the actual
        # qisms involved never collide with the actual void ordinals) — see
        # DAILY_REVIEW.md 2026-11-22 for the full trace. Guards the latent
        # failure mode rather than leaving it only documented here, same
        # precedent as the conflated-norm_id check just above.
        #
        # `re_qism_list_`'s own conjunction grammar ("," / "va") was ported
        # from `RE_CLAUSE`'s list grammar at the time this guard was written
        # (2026-11-22) but never picked up "hamda" as RE_CLAUSE's third
        # conjunction (added 2026-09-15; most recently re-confirmed missing
        # from `repeal_clause.target_locator` on 2026-11-28, same
        # two-copies-drift class, see DAILY_REVIEW.md). Found 2026-12-01
        # (Data currency rotation) following up that entry's own "worth
        # checking all three [qism-ordinal hand-ports] agree" pointer: this
        # is a THIRD hand-port of the same grammar, and it had the identical
        # gap. Measured corpus-wide before fixing: all 5 "qismlari" list-form
        # locators today use "va" only (0 use "hamda") — this check's own
        # "0 missed" result is unaffected by the fix. But the gap was live
        # regardless of today's data: a "hamda"-joined qism list would fail
        # `re_qism_list_.match()` outright (the whole locator, not just one
        # ordinal), silently dropping that row from `all_located`'s
        # candidate pool — this guard would then report "no later restatement
        # found" even when one existed in the text, the exact false-negative
        # shape a chronology-override guard must not have. Fixed by widening
        # both the match regex and the ordinal-split below to accept "hamda"
        # alongside ",/va", matching `RE_CLAUSE` exactly.
        re_qism_single_ = re.compile(
            r"^(?P<art>\d+)-moddaning\s+(?P<ord>" + "|".join(cx_.ORDINALS) +
            r")\s+qismi(?:ning)?$", re.IGNORECASE)
        re_qism_list_ = re.compile(
            r"^(?P<art>\d+)-moddaning\s+(?P<ords>(?:(?:" + "|".join(cx_.ORDINALS) +
            r")\s*(?:,|va|hamda)\s*)+(?:" + "|".join(cx_.ORDINALS) + r"))\s+qismlari(?:ning)?$",
            re.IGNORECASE)
        void_single = con.execute("""
            SELECT event_id, doc_id, coalesce(target_article_number, host_article_number),
                   amend_date, locator
            FROM article_amendment
            WHERE change_type IN ('removed', 'voided') AND locator <> ''
        """).fetchall()
        all_located = con.execute("""
            SELECT doc_id, coalesce(target_article_number, host_article_number),
                   amend_date, locator
            FROM article_amendment WHERE locator <> ''
        """).fetchall()
        missed_resolutions = []
        for event_id, doc_id, art, vdate, loc in void_single:
            m = re_qism_single_.match(loc.strip())
            if not m:
                continue
            qnum = cx_._ordinal_index(m.group("ord")) + 1
            for doc2, art2, vdate2, loc2 in all_located:
                if doc2 != doc_id or art2 != art or loc2.strip() == loc.strip() or vdate2 < vdate:
                    continue
                lm = re_qism_list_.match(loc2.strip())
                if not lm:
                    continue
                ords = re.split(r"\s*,\s*|\s+va\s+|\s+hamda\s+", lm.group("ords"))
                qnums = {cx_._ordinal_index(o) + 1 for o in ords if cx_._ordinal_index(o) is not None}
                if qnum in qnums:
                    missed_resolutions.append((event_id, doc_id, art, qnum, loc2))
        check(len(missed_resolutions) == 0,
              "no removed/voided single-qism locator is silently missed by a "
              "later list-form restatement of the same qism",
              f"{len(missed_resolutions)} missed: {missed_resolutions}" if missed_resolutions else "")

        # `void_qism` (build_links.py, feeding `qism_void_citation`/
        # `v_qism_void_citation`) is a dict keyed on (doc_id, article, qism
        # ordinal), built from `SELECT event_id, doc_id, locator FROM
        # v_locator_amendment_status WHERE ...` with no ORDER BY — the same
        # "last write wins" dict-overwrite shape as the already-guarded
        # 2026-12-04 `by_date_title` risk, just one table over: if two
        # DISTINCT amendment events ever land on the exact same (doc_id,
        # article, qism-ordinal) key (e.g. the same qism voided, then later
        # re-recorded as voided again by a different act, with neither
        # superseded by an intervening non-void restatement at that exact
        # locator text), the dict would silently keep only whichever event
        # the query's iteration order visits last, dropping the other
        # event's `v_qism_void_citation` provenance with no error. Found
        # 2026-12-07 (Data currency rotation), the direct next instance of
        # the 2026-12-04 entry's own "scan for any OTHER hand-built
        # dict[...] = value keyed on a non-unique text column" pointer.
        # Reuses `re_qism_single_` (already defined above for the
        # chronology-override check, identical to build_links.py's own
        # `re_qism_locator`) rather than a second copy. Measured corpus-wide
        # by reproducing `void_qism`'s exact key directly against
        # `v_locator_amendment_status`: 22 qualifying locator rows resolve
        # to 9 distinct keys today, 0 collisions — zero live impact — and a
        # mutation test (forcing a second event_id onto an existing key)
        # confirms this check isn't vacuous. Guards the latent failure mode
        # going forward rather than leaving it only documented, same
        # precedent as `by_date_title`.
        void_qism_keys: dict[tuple, list[int]] = {}
        for event_id, doc_id, locator in con.execute("""
            SELECT event_id, doc_id, locator FROM v_locator_amendment_status
            WHERE change_type IN ('removed', 'voided') AND locator <> ''
              AND locator_latest_change_type IN ('removed', 'voided')
        """).fetchall():
            m = re_qism_single_.match(locator.strip())
            if m:
                key = (doc_id, m.group("art"), cx_._ordinal_index(m.group("ord")) + 1)
                void_qism_keys.setdefault(key, []).append(event_id)
        void_qism_collisions = {k: v for k, v in void_qism_keys.items()
                                 if len(set(v)) > 1}
        check(len(void_qism_collisions) == 0,
              "no two distinct amendment events land on the same void_qism "
              "(doc_id, article, qism) key",
              f"{len(void_qism_collisions)} colliding key(s): {void_qism_collisions}"
              if void_qism_collisions else "")

        # `article_amendment.amend_act_number` carries two historically-
        # sequential formats: modern "OʻRQ-<N>" and the legacy pre-2013
        # "<N>-I-son"/"<N>-II-son" session-numbered form (25/612 rows,
        # 1997-2004). Found 2026-11-25 (Data currency rotation): build_links.py's
        # `v_en_amendment_staleness` used to extract this signal's act number
        # via a regex anchored to the END of the string (`(\d+)$`), which
        # matches "OʻRQ-1109" but never a legacy value (those end in the word
        # "son", not a digit) — all 25 legacy events were silently dropped
        # from the staleness comparison, with no error. Fixed in build_links.py
        # (unanchored first-digit-run extraction, correct for both formats);
        # re-measured corpus-wide before shipping, zero live rows changed (the
        # legacy-touched keys either already had a later OʻRQ event winning
        # the `max()`, or belong to the Second Part, already out of this
        # signal's scope — see DAILY_REVIEW.md). Guards the extraction itself
        # rather than leaving it only documented: every non-null
        # `amend_act_number` must yield a digit run, so any FUTURE act-number
        # format this regex can't parse fails loudly here instead of being
        # silently dropped from the staleness signal again.
        unparseable_act_numbers = con.execute("""
            SELECT amend_act_number FROM article_amendment
            WHERE amend_act_number IS NOT NULL
              AND regexp_extract(amend_act_number, '(\\d+)') = ''
        """).fetchall()
        check(len(unparseable_act_numbers) == 0,
              "every article_amendment.amend_act_number yields a parseable act number",
              f"{len(unparseable_act_numbers)} unparseable: {unparseable_act_numbers}"
              if unparseable_act_numbers else "")

        # build_links.py's `target_articles()` (the one-row-per-target-article
        # expansion for a list/range amendment clause, e.g. "65 va 66-moddalar")
        # reuses citation_extractor's own RE_CLAUSE/_expand grammar rather than a
        # second, narrower regex — see that function's own docstring. That
        # grammar keeps changing for the citation-extraction code path proper
        # (most recently: "hamda" as a third list conjunction, added 2026-09-15,
        # swept 2026-11-15; the dash-range/parenthetical-skip tolerances are
        # older). Found 2026-11-28 (Data currency rotation): nothing had ever
        # re-checked, after any of those changes, whether `target_articles()`'s
        # reuse was still reachable and still agreed with what's actually stored
        # — a silent regression there would under- or over-expand a multi-member
        # amendment clause into the wrong set of target_article_number rows with
        # no error. Independently re-derived every amendment clause's raw
        # locator+verb scope from `evidence` (the clause's own stored full text)
        # using the same re_amend_event grammar build_links.py uses, re-ran the
        # real `cx_.RE_CLAUSE`/`cx_._expand` on it, and compared the resulting
        # target-article set against what's actually stored, corpus-wide: of 594
        # amendment clauses, exactly 10 are multi-member lists/ranges, and all 10
        # match the stored rows exactly (same count confirmed via a standalone
        # scratchpad script, see DAILY_REVIEW.md) — zero drift, zero regression.
        # Guards the latent failure mode going forward rather than leaving it a
        # one-time diagnostic.
        re_amend_event_ = re.compile(
            r"(?P<locator>.*?)"
            r"O\wzbekiston\s+Respublikasi\w*\s+"
            r"\d{4}-yil\s+\d{1,2}-[a-z]+\w*\s+"
            r"(?:O\wRQ-\d+-sonli|\d+[-–](?:[IVX]+-)?son(?:li)?)\s+"
            r"Qonun\w*\s+"
            r"(?P<verb>.*?)"
            r"(?:\s*—\s*.*?)?"
            r"\)$", re.IGNORECASE | re.DOTALL)
        drifted = []
        for doc_id, host_art, ev, tgts in con.execute("""
            SELECT doc_id, host_article_number, evidence, list(target_article_number)
            FROM article_amendment GROUP BY doc_id, host_article_number, evidence
        """).fetchall():
            em = re_amend_event_.match(ev)
            if em is None:
                drifted.append((doc_id, host_art, ev, tgts, "re_amend_event didn't match"))
                continue
            scope = (em.group("locator") or "") + " " + (em.group("verb") or "")
            cm = cx_.RE_CLAUSE.search(scope)
            recomputed = (cx_._expand(cm.group("nums"))[0]
                          if cm is not None and cm.group("unit").lower() == "modda" else [])
            if set(recomputed) != set(t for t in tgts if t is not None):
                drifted.append((doc_id, host_art, ev, tgts, recomputed))
        check(len(drifted) == 0,
              "build_links.py's target_articles() reuse of RE_CLAUSE/_expand still "
              "agrees with what's stored, for every amendment clause",
              f"{len(drifted)} drifted: {drifted}" if drifted else "")

        # Exhaustive precision audit of article_amendment's two weaker
        # amending-act resolution tiers, `date+civil-code-title` (43 rows)
        # and `date+sole-law-cc-mention` (52 rows) — the only two tiers
        # `build_links.py` uses that never check whether the TARGET article
        # number actually appears anywhere in the resolved act's own text
        # (unlike `date+cc-clause-match`, which requires it in the same
        # block — exhaustively audited 2026-10-08, see DAILY_REVIEW.md).
        # Found 2026-12-10 (Data currency rotation) using `text_by_doc`
        # (build_links.py's own article_text-only reconstruction) as the
        # corroboration source: 80/95 (84.2%) corroborated, the other 15
        # attributed to two acts' own incomplete raw scrape — doc -7367697
        # (OʻRQ-1025, missing items 1-7) and doc -1107894 (only one
        # "<N>-modda." marker survives in its whole 30KB scrape).
        # UPGRADED 2026-12-21 (Cleanup rotation) to corroborate against
        # `documents/train-00000-of-00001.parquet`'s own `full_text` column
        # instead — a text source that shares ZERO code with anything
        # build_links.py computes (not `text_by_doc`, which the very next
        # check below proved, 2026-12-18, to be load-bearing/fragile for
        # title-exclusion reasons; `full_text` is title+body, built by a
        # wholly separate HF config). This is strictly more independent,
        # and it changed the real answer: one of the 15 previously
        # "scrape-gap" rows, event_id 164 (target article 181, doc
        # -7367697), is NOT actually missing from the raw data as the
        # 2026-12-10 note claimed — "181-modda." sits entirely inside that
        # row's `article_title` field (hand-confirmed: file_row_number 2393,
        # article_title literally starts "“181-modda. Operativ boshqarish
        # huquqining..."), which `text_by_doc`'s own article_text-only
        # reconstruction never sees but `full_text` does. So 2026-12-10's
        # blanket claim ("zero occurrences... anywhere in either doc's
        # scraped text") was checking article_text only and was wrong for
        # this one row — corrected in place here and in DAILY_REVIEW.md's
        # own 2026-12-10 entry, same append-only-correction precedent as the
        # `gold_id` 87 notes-field fix. **Now 81/95 (85.3%) corroborated,
        # 14 genuine scrape-gap rows remain** (re-confirmed: every one of
        # the 14 is still inside doc -7367697/-1107894 and still absent from
        # `full_text` too, not just `text_by_doc`). Not fixable from inside
        # this pipeline — there is no more text to find for the 14. Guards
        # the allowlist going forward: any FUTURE uncorroborated row outside
        # these two known-gap docs would mean a real new resolution bug.
        KNOWN_SCRAPE_GAP_DOCS = {-7367697, -1107894}
        weak_tier_rows = con.execute("""
            SELECT event_id, host_article_number, target_article_number, amending_doc_id
            FROM article_amendment
            WHERE match_method IN ('date+civil-code-title', 'date+sole-law-cc-mention')
        """).fetchall()
        weak_tier_docs = list({d for *_, d in weak_tier_rows})
        weak_tier_full_text = {
            d_id: text or "" for d_id, text in con.execute("""
                SELECT doc_id, full_text FROM read_parquet(?) WHERE doc_id = ANY(?)
            """, [DOCUMENTS.as_posix(), weak_tier_docs]).fetchall()
        }
        uncorroborated = []
        for event_id, host_art, target_art, amending_doc_id in weak_tier_rows:
            article = target_art if target_art is not None else host_art
            text = weak_tier_full_text.get(amending_doc_id, "")
            found = False
            for m in cx_.RE_CLAUSE.finditer(text):
                if m.group("unit").lower() == "modda" and article in cx_._expand(m.group("nums"))[0]:
                    found = True
                    break
            if not found and amending_doc_id not in KNOWN_SCRAPE_GAP_DOCS:
                uncorroborated.append((event_id, host_art, target_art, amending_doc_id))
        check(len(uncorroborated) == 0,
              "every date+civil-code-title/date+sole-law-cc-mention amendment "
              "resolution is either corroborated by its act's own documents/ "
              "full_text or a documented raw-scrape-gap doc",
              f"{len(uncorroborated)} unexplained: {uncorroborated}" if uncorroborated else "")

        # New 2026-12-21 (Cleanup rotation): the SAME independent-source
        # corroboration, applied for the first time to the DOMINANT tier,
        # `date+cc-clause-match` (478 rows). This tier's own build-time
        # check (`cc_blocks()`/`cc_clause_candidates()`) already requires
        # the target article number to sit in the same `text_by_doc`-built
        # block as a "Fuqarolik kodeksi" mention, so by construction it
        # should already self-corroborate against that source — the point
        # here is corroborating it against `documents/full_text` instead, a
        # source that shares no code with `cc_blocks()` at all, as a genuine
        # out-of-band check rather than a restatement of the build logic.
        # Measured: 478/478 (100%) corroborate against `full_text`, and
        # (checked side by side) 478/478 also corroborate against
        # `text_by_doc` — zero disagreement between the two sources for
        # this tier, unlike the weak tier above where `full_text` recovered
        # one row `text_by_doc` couldn't reach. A clean, fully-independent
        # confirmation of this tier's precision, not previously verified
        # this way — shipped as a permanent guard rather than a one-time
        # diagnostic, same precedent as every other zero/clean finding here.
        dominant_tier_rows = con.execute("""
            SELECT event_id, host_article_number, target_article_number, amending_doc_id
            FROM article_amendment
            WHERE match_method = 'date+cc-clause-match'
        """).fetchall()
        dominant_tier_docs = list({d for *_, d in dominant_tier_rows})
        dominant_tier_full_text = {
            d_id: text or "" for d_id, text in con.execute("""
                SELECT doc_id, full_text FROM read_parquet(?) WHERE doc_id = ANY(?)
            """, [DOCUMENTS.as_posix(), dominant_tier_docs]).fetchall()
        }
        dominant_uncorroborated = []
        for event_id, host_art, target_art, amending_doc_id in dominant_tier_rows:
            article = target_art if target_art is not None else host_art
            text = dominant_tier_full_text.get(amending_doc_id, "")
            found = False
            for m in cx_.RE_CLAUSE.finditer(text):
                if m.group("unit").lower() == "modda" and article in cx_._expand(m.group("nums"))[0]:
                    found = True
                    break
            if not found:
                dominant_uncorroborated.append((event_id, host_art, target_art, amending_doc_id))
        check(len(dominant_uncorroborated) == 0,
              "every date+cc-clause-match amendment resolution is independently "
              "corroborated by its act's own documents/ full_text (a source "
              "sharing no code with cc_blocks())",
              f"{len(dominant_uncorroborated)} unexplained: {dominant_uncorroborated}"
              if dominant_uncorroborated else "")

        # Is `text_by_doc`'s own exclusion of `article_title` (string_agg over
        # `article_text` only) actually load-bearing for `date+cc-clause-match`
        # (the dominant tier, 478 rows)? The 2026-10-08 audit above asked
        # whether cc_blocks()'s coarse-vs-fine split could pick the WRONG act
        # (no: host_article_number == target_article_number held for all 478
        # rows, so block-level article discrimination was never load-bearing
        # for precision) — it never asked the inverse question: is today's
        # coarse, title-EXCLUDED split load-bearing for RECALL, i.e. would a
        # title-INCLUSIVE reconstruction ever make a currently-correct
        # resolution disappear? Found 2026-12-18 (Cleanup rotation), prompted
        # by discovering this repo also carries the HF dataset's second
        # config, `documents/train-00000-of-00001.parquet` (one row per act,
        # 24,267 rows, `full_text` = article_title + "\n" + article_text per
        # article) — present in git/LFS and pulled by every session's own
        # `git lfs pull` step, but never read by any `.py` file here (a prior
        # Cleanup entry, 2026-12-08, claimed outright "there is no documents/
        # directory in this repo" — wrong; filed as a correction to Backlog).
        # Confirmed its `full_text` construction empirically: byte-identical
        # to this project's own article_text-only `text_by_doc` for all
        # 23,306 single-row acts (where title can't matter), genuinely
        # different for every one of the 961 multi-article acts (title
        # inclusion, not a bug in either source).
        # Re-derived cc_clause_candidates() for all 478 live
        # date+cc-clause-match rows twice — once exactly as `text_by_doc` is
        # built today (article_text only), once with article_title folded in
        # the way `documents`'s own full_text does. **44/478 (9.2%) rows,
        # across exactly 5 distinct amending acts, LOSE their candidate
        # entirely under the title-inclusive reconstruction.** Not because
        # today's resolution is wrong (unaffected; still covered by the
        # 2026-10-08 "host==target, every candidate case checked" audit
        # above) — folding titles in makes cc_blocks() split some omnibus
        # acts into MORE, NARROWER blocks (a "<N>-modda." heading that today
        # only survives in article_title, stripped from article_text before
        # `text_by_doc` ever sees it, now becomes a real block boundary),
        # separating an item's own modda reference from a neighboring item's
        # explicit "Fuqarolik kodeksi" mention that today's coarser block
        # still lets it borrow. Hand-verified directly: doc -6809366
        # (2024-02-21, event_id 24) — row 4601's own text ("261-modda.
        # Jismoniy shaxsning toʻlovga qobiliyatsizligi", Article 26-1) never
        # names the Civil Code itself; the explicit "Fuqarolik kodeksi"
        # mention two rows later (row 4599) is what today's single merged
        # block supplies. So title-exclusion in `text_by_doc` is not an
        # oversight — it is LOAD-BEARING for exactly these 44 rows today.
        # Guards against two futures a session could walk into without
        # reading this far: (1) reaching for `documents/`'s own full_text as
        # a seemingly-more-complete replacement for `text_by_doc`, or (2)
        # "fixing" `text_by_doc` to include `article_title` thinking it closes
        # a completeness gap — either would silently regress these 44 rows
        # from a fully-corroborated tier to `unresolved`, with no exception
        # and no visible error. Asserts the known set so a change in either
        # direction (fewer or more affected rows) gets a human's attention
        # instead of drifting unnoticed the way the `documents/` directory's
        # own existence just did for 10 days (2026-12-08 to today).
        re_civil_title_ = re.compile(r"fuqarolik kodeks", re.IGNORECASE)
        re_own_modda_marker_ = re.compile(r"(?<![-\d])(\d{1,3})\s*-\s*modda\.\s")
        by_date_ : dict[str, list[int]] = {}
        for d_id, d_date in con.execute("SELECT doc_id, doc_date FROM act").fetchall():
            if d_date:
                by_date_.setdefault(str(d_date)[:10], []).append(d_id)
        body_text_ = {
            d_id: text or "" for d_id, text in con.execute(f"""
                SELECT doc_id, string_agg(article_text, ' ' ORDER BY file_row_number)
                FROM {raw} GROUP BY doc_id
            """).fetchall()
        }
        titled_text_ = {
            d_id: text or "" for d_id, text in con.execute(f"""
                SELECT doc_id, string_agg(
                    CASE WHEN article_title IS NOT NULL AND article_title != ''
                         THEN article_title || chr(10) || article_text
                         ELSE article_text END,
                    ' ' ORDER BY file_row_number)
                FROM {raw} GROUP BY doc_id
            """).fetchall()
        }

        def cc_blocks_(doc_id: int, text_map: dict[int, str], cache: dict) -> list[str]:
            if doc_id not in cache:
                text = text_map.get(doc_id, "")
                marks = list(re_own_modda_marker_.finditer(text))
                if not marks:
                    cache[doc_id] = [text]
                else:
                    cache[doc_id] = [
                        text[m.start(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
                        for i, m in enumerate(marks)
                    ]
            return cache[doc_id]

        def cc_candidates_(iso: str, article: str, text_map: dict[int, str], cache: dict) -> set[int]:
            out = set()
            for d_id in by_date_.get(iso, []):
                for block in cc_blocks_(d_id, text_map, cache):
                    if re_civil_title_.search(block) and re.search(
                            rf"\b{re.escape(article)}\s*-\s*modda", block):
                        out.add(d_id)
                        break
            return out

        KNOWN_TITLE_FRAGILE_EVENTS = {
            24, 34, 35, 36, 37, 38, 44, 49, 50, 51, 70, 76, 78, 85, 90, 98, 122, 127, 137,
            140, 147, 167, 178, 181, 186, 187, 203, 220, 229, 253, 271, 358, 368, 467, 478,
            482, 483, 484, 490, 499, 512, 515, 587, 588,
        }
        body_cache_: dict = {}
        titled_cache_: dict = {}
        cc_rows_ = con.execute("""
            SELECT event_id, amend_date, host_article_number, target_article_number,
                   amending_doc_id
            FROM article_amendment WHERE match_method = 'date+cc-clause-match'
        """).fetchall()
        title_fragile = []
        for event_id, amend_date, host_art, target_art, amending_doc_id in cc_rows_:
            article = target_art if target_art else host_art
            if not amend_date or not article:
                continue
            body_cands = cc_candidates_(amend_date, article, body_text_, body_cache_)
            titled_cands = cc_candidates_(amend_date, article, titled_text_, titled_cache_)
            if body_cands == {amending_doc_id} and titled_cands != body_cands:
                title_fragile.append(event_id)
        title_fragile_set = set(title_fragile)
        check(title_fragile_set == KNOWN_TITLE_FRAGILE_EVENTS,
              "the exact, hand-verified set of date+cc-clause-match rows whose "
              "candidate would disappear under a title-inclusive text_by_doc "
              "is unchanged",
              "" if title_fragile_set == KNOWN_TITLE_FRAGILE_EVENTS else
              f"now {sorted(title_fragile_set)}, was {sorted(KNOWN_TITLE_FRAGILE_EVENTS)} "
              f"(+{sorted(title_fragile_set - KNOWN_TITLE_FRAGILE_EVENTS)} "
              f"-{sorted(KNOWN_TITLE_FRAGILE_EVENTS - title_fragile_set)})")
        log(f"  [INFO] {len(title_fragile_set)}/{len(cc_rows_)} date+cc-clause-match rows "
            f"depend on text_by_doc excluding article_title")

        # RE_SHORT_OTHER_CODE (added 2026-12-06) guards exactly four self-
        # defined 2-letter short code aliases that can precede a modda/bob
        # clause inside an FK/CC anchor window without RE_STOP catching them
        # — MK/SK/OK/GK, found by cataloguing every bare 1-2-letter+"K" token
        # in a real anchor window. That catalog was scoped to K-ending
        # tokens specifically. Generalizes the question (Extractor rotation,
        # 2026-12-09, following the 2026-12-06 entry's own "worth checking
        # whether any OTHER kind of per-document self-defined alias ... hides
        # a similar gap" pointer): catalog EVERY self-naming alias in the
        # corpus — any "(<TOKEN> deb yuritiladi)" parenthetical, not just
        # ones with a "bundan buyon matnda" lead-in (measured 4 more lead-in
        # spellings in real use: "bundan keyin(gi)", "bundan bo'yon", "bundan
        # buyonmatida" — a typo concatenation) — and check whether ANY
        # cataloged alias, not just MK/SK/OK/GK, sits directly in front of a
        # citation `extract()` currently attributes to the Civil Code.
        # Excludes "FK" itself (this project's own alias, legitimately
        # unblocked) and any bare "kodeks*" token (the Code's OWN "(...
        # Fuqarolik kodeksi deb yuritiladi)" self-naming clause, already
        # correctly handled by RE_ANCHOR_CC matching the real anchor text
        # earlier in the same clause). Measured corpus-wide against the real
        # pipeline (same candidate-row filter and per-field extract() calls
        # build_links.py uses): 10,348 candidate rows, 781 rows define at
        # least one qualifying short (<=15 char, single-token) self-naming
        # alias, 722 distinct alias tokens cataloged beyond MK/SK/OK/GK/FK —
        # 0 sit directly in front of an FK-attributed citation today. Guards
        # the latent failure mode going forward (a future corpus update could
        # introduce a new short alias in this exact shape) rather than
        # leaving today's negative result a one-time diagnostic.
        #
        # `check_regex_clones.py` now flags 3 new pairs because of the two
        # regexes just below: `re_alias_def_`<->`RE_NAMING_PAREN` (0.731) and
        # `pat`<->`RE_SHORT_OTHER_CODE`/`RE_STOP_ABBR` (0.733/0.714) —
        # expected, same precedent as the already-documented 0.689
        # RE_STOP_ABBR<->RE_SHORT_OTHER_CODE pair in citation_extractor.py:
        # `re_alias_def_` is a deliberate generalization of RE_NAMING_PAREN's
        # own "(... deb yuritiladi)" shape for a different purpose (cataloguing
        # the alias, not blanking it), and `pat` deliberately checks the same
        # "bare alias + genitive suffix" shape RE_SHORT_OTHER_CODE/RE_STOP_ABBR
        # already check, generalized to an arbitrary cataloged token instead of
        # a hardcoded alternation — not an accidental, independently-drifting
        # copy.
        re_alias_def_ = re.compile(
            r"\(([^()]{1,80}?)\s+deb\s+yuritiladi\b[^()]*\)", re.IGNORECASE)
        re_alias_token_ = re.compile(r"([A-Za-zʻʼ'-]{2,15})\s*$")
        known_short_codes_ = {"MK", "SK", "OK", "GK", "FK"}
        alias_fields_ = ("article_text", "cross_references", "amendment_note")
        alias_cc_docs_ = (cx_.DOC_GENERAL, cx_.DOC_SPECIAL)
        # Widened 2026-12-20, same lockstep as build_links.py's own alias_docs
        # comment (dash-based "(keyingi matnlarda -- FK)" self-definition idiom).
        alias_fk_docs_ = {r[0] for r in con.execute(f"""
            SELECT DISTINCT doc_id FROM {raw}
            WHERE regexp_matches(coalesce(article_text, ''), 'bundan buyon matnda FK deb|[-\u2013\u2014]\\s*FK\\)')
        """).fetchall()}

        # Extractor rotation, 2026-12-20: found while auditing RE_STOP's
        # suffixed case-insensitive words (the day's original task) -- a
        # remove-and-diff on "qonunning" surfaced two (row, field) pairs
        # whose "+N/-1" shape (many articles gained, one stale bare `act`
        # fallback lost) is the signature of a genuine recall fix, not a
        # correctly-firing stop. Traced to a real gap: alias_docs' own
        # regex only matched "bundan buyon matnda FK deb yuritiladi", never
        # the dash-based "Fuqarolik kodeksi (keyingi matnlarda -- FK)" /
        # "(keyingi o'rinlarda -- FK)" idiom two docs corpus-wide actually
        # use to self-define the same abbreviation. With allow_fk_alias
        # wrongly False for those two, every later "FKning N-moddasi"
        # mention sat as inert text inside one earlier anchor's own window,
        # so the first different-act name before it (e.g. "Qonunning
        # 47-moddasiga", a different law) swallowed everything after it via
        # RE_STOP's whole-window `break` -- 20 real Civil Code articles lost
        # in doc -1636320's one row, 47 in doc -1480290's. Fixed by widening
        # the regex (above) to also match any dash immediately before
        # "FK)" -- checked for collision risk corpus-wide with no proximity
        # requirement to "Fuqarolik kodeks" at all, still exactly these 2
        # docs and no others. `link_edge` 10197 -> 10264 (+67). See
        # DAILY_REVIEW.md 2026-12-20 for the full trace, and gold_id
        # 405/689's own notes (gold_citations.json) for how each one's
        # drifted `window` was reconciled.
        #
        # Guard the exact, hand-verified set the new alternative alone
        # catches (i.e. docs the OLD "... FK deb" pattern missed) -- a
        # future corpus update introducing a THIRD doc with this same dash
        # idiom, or losing one of these two, should get a human's
        # attention rather than drifting unnoticed the way this one did.
        KNOWN_DASH_FK_ALIAS_DOCS = frozenset({-1636320, -1480290})
        dash_fk_alias_docs_ = {r[0] for r in con.execute(f"""
            SELECT DISTINCT doc_id FROM {raw}
            WHERE regexp_matches(coalesce(article_text, ''), '[-\u2013\u2014]\\s*FK\\)')
              AND NOT regexp_matches(coalesce(article_text, ''), 'bundan buyon matnda FK deb')
        """).fetchall()}
        check(dash_fk_alias_docs_ == KNOWN_DASH_FK_ALIAS_DOCS,
              "the dash-based '(keyingi matnlarda -- FK)' self-definition idiom "
              "still catches exactly the hand-verified set of docs beyond the "
              "'... FK deb' pattern -- no new instance, none resolved",
              "" if dash_fk_alias_docs_ == KNOWN_DASH_FK_ALIAS_DOCS else
              f"now {sorted(dash_fk_alias_docs_)}, was {sorted(KNOWN_DASH_FK_ALIAS_DOCS)}")

        # Extractor rotation, 2026-12-22: cataloging every way a document
        # self-defines an alias FOR THE CIVIL CODE specifically (follow-up to
        # 2026-12-20's FK dash-idiom fix, above) found a second, independent
        # bug in the same family: one document (-6072951, row 8856) uses the
        # dash idiom to re-define "Fuqarolik kodeksi" as its OWN alias (not
        # an abbreviation -- just repeating the full name), the exact
        # spurious-anchor shape RE_NAMING_PAREN already fixes for the "deb
        # yuritiladi/ataladi" syntax (2026-11-18), just via dash syntax
        # instead. Fixed with a narrowly-scoped RE_NAMING_PAREN_CC_DASH (see
        # citation_extractor.py's own comment for why it stays scoped to the
        # Code's name rather than blanking the much more common generic
        # "(keyingi o'rinlarda -- X)" idiom used corpus-wide for ministries,
        # agencies and ordinary terms). extract()-output blank-and-diff
        # across all 10,348 FK/kodeks-mentioning candidate rows confirmed the
        # fix changes exactly one (row, field) pair -- removing one spurious
        # (act, article=None) edge, zero regressions elsewhere. `link_edge`
        # 10264 -> 10263 (-1). gold_id 402 (which had scored the spurious
        # anchor's own correct-by-luck output) removed; gold_id 576 (the real
        # anchor) updated in place to the articles (197, 206) it now
        # recovers directly -- see gold_citations.json's own notes on
        # gold_id 576.
        KNOWN_CC_DASH_SELF_REPEAT_DOCS = frozenset({-6072951})
        cc_dash_self_repeat_docs_ = {r[0] for r in con.execute(f"""
            SELECT DISTINCT doc_id FROM {raw}
            WHERE regexp_matches(coalesce(article_text, ''),
                  '[-\u2013\u2014]\\s*Fuqarolik\\s+kodeks[^)]*\\)')
        """).fetchall()}
        check(cc_dash_self_repeat_docs_ == KNOWN_CC_DASH_SELF_REPEAT_DOCS,
              "the CC's own dash-idiom self-repeat '(keyingi ... -- Fuqarolik "
              "kodeks...)' parenthetical still catches exactly the hand-"
              "verified single doc -- no new instance, none resolved",
              "" if cc_dash_self_repeat_docs_ == KNOWN_CC_DASH_SELF_REPEAT_DOCS else
              f"now {sorted(cc_dash_self_repeat_docs_)}, was "
              f"{sorted(KNOWN_CC_DASH_SELF_REPEAT_DOCS)}")

        # Extractor rotation, 2026-12-25: the 2026-12-22 entry's own fresh-
        # angle pointer asked whether RE_ANCHOR_SELF ("ushbu/shu/mazkur
        # Kodeks", the Civil Code's self-reference anchor, meaningful only
        # in the Code's own two documents) has the same naming-paren
        # spurious-anchor exposure just fixed twice above for RE_ANCHOR_CC
        # ("Fuqarolik kodeksi"): a "(... deb yuritiladi/ataladi ...)" or
        # dash-idiom "(keyingi ... -- X)" clause that re-states the anchor's
        # own name inside its own defining parenthetical, creating a second,
        # spurious anchor match right after the real one. A quick scoping
        # query (self-reference word within 80 chars of a closing paren,
        # anywhere in the Code's own 1197 rows) surfaced 40 candidates, but
        # every one hand-read is the self-reference anchor sitting INSIDE an
        # ordinary parenthetical cross-reference it is itself the anchor
        # for -- e.g. "(ushbu Kodeksning 83-moddasi)" -- not a naming/alias
        # clause at all; that proximity-to-a-paren proxy was never actually
        # checking for the real bug shape.
        #
        # Checked the real shape directly instead, two ways. (1) Of the
        # exactly 4 "deb yuritiladi"/dash-idiom naming-paren matches that
        # exist anywhere in the Code's own text at all (RE_NAMING_PAREN /
        # RE_NAMING_PAREN_CC_DASH, same two patterns `_blank_naming_parens()`
        # already scans for), 0 contain a self-reference word inside them.
        # (2) A second, syntax-independent sweep -- any "deb yuritiladi/
        # ataladi" or "keyingi matnda/matnlarda/o'rinlarda" idiom fragment
        # within 60 chars of a self-reference match at all, not required to
        # land inside a parenthesis or match either regex exactly -- also
        # found 0 occurrences corpus-wide. Both methods agree: the bug class
        # cannot occur for RE_ANCHOR_SELF, for a structural reason, not
        # merely a measured-today absence -- "ushbu/shu/mazkur Kodeks" is
        # itself already a short demonstrative self-reference ("this Code");
        # a document never defines a "hereinafter" alias FOR a demonstrative
        # pronoun phrase the way it does for a full proper name like
        # "Fuqarolik kodeksi". Not fixed (nothing to fix) -- guarded, so a
        # future corpus update introducing the Code's own self-reference
        # into a naming clause for the first time doesn't silently create an
        # unnoticed spurious self_reference anchor.
        cc_self_naming_hits_ = []
        for row_id, doc_id, art_no, *texts in con.execute(f"""
            SELECT file_row_number, doc_id, article_number,
                   article_text, cross_references, amendment_note
            FROM {raw}
            WHERE doc_id = ANY(?)
        """, [list(alias_cc_docs_)]).fetchall():
            for field, text in zip(alias_fields_, texts):
                if not text:
                    continue
                for pat in (cx_.RE_NAMING_PAREN, cx_.RE_NAMING_PAREN_CC_DASH):
                    for m in pat.finditer(text):
                        if cx_.RE_ANCHOR_SELF.search(m.group(0)):
                            cc_self_naming_hits_.append((row_id, doc_id, field, m.group(0)))
        check(len(cc_self_naming_hits_) == 0,
              "no naming-paren self-naming clause inside the Code's own "
              "text ever re-states its own self-reference ('ushbu/shu/"
              "mazkur Kodeks') -- RE_ANCHOR_SELF has no exposure to the "
              "same spurious-anchor bug class fixed for RE_ANCHOR_CC",
              f"{len(cc_self_naming_hits_)} flagged: {cc_self_naming_hits_}"
              if cc_self_naming_hits_ else "")

        # Same question, third anchor kind: does `RE_ANCHOR_FK` ("FK" as a
        # standalone token) have this exposure within the 28 documents that
        # themselves define "FK" as an alias (`alias_fk_docs_` above)? If one
        # of those documents' OWN alias-defining clause (either the "bundan
        # buyon matnda FK deb yuritiladi" idiom or the dash "(keyingi ... --
        # FK)" idiom) itself matched `RE_ANCHOR_FK`, a second, self-defining
        # document could create the same spurious-anchor shape already fixed
        # for RE_ANCHOR_CC. Checked directly: of all 69 `RE_ANCHOR_FK`
        # matches sitting inside ANY parenthetical at all across these 28
        # documents, every one is an ordinary bracketed citation the anchor
        # is itself meant to introduce (e.g. "(FKning 294-moddasi)") -- not a
        # naming/alias clause. 0 matches land inside a `RE_NAMING_PAREN`/
        # `RE_NAMING_PAREN_CC_DASH` span. Unlike RE_ANCHOR_SELF above, this
        # isn't only true by the structural "a demonstrative needs no alias"
        # argument -- it also holds for a syntactic reason specific to this
        # anchor: `RE_ANCHOR_FK` requires a digit or "boshqa" immediately
        # after "FK" (so its own clause scan can find a citation right
        # there), and neither alias idiom's continuation ("deb yuritiladi",
        # a closing paren) satisfies that lookahead -- so `RE_ANCHOR_FK`
        # structurally cannot match inside its own defining clause's text in
        # the first place. Guarded anyway, the same as the self_reference
        # check above, since a future corpus update could introduce a THIRD
        # alias idiom this reasoning doesn't cover.
        fk_self_naming_hits_ = []
        for row_id, doc_id, art_no, *texts in con.execute(f"""
            SELECT file_row_number, doc_id, article_number,
                   article_text, cross_references, amendment_note
            FROM {raw}
            WHERE doc_id = ANY(?)
        """, [list(alias_fk_docs_)]).fetchall():
            for field, text in zip(alias_fields_, texts):
                if not text:
                    continue
                for pat in (cx_.RE_NAMING_PAREN, cx_.RE_NAMING_PAREN_CC_DASH):
                    for m in pat.finditer(text):
                        if cx_.RE_ANCHOR_FK.search(m.group(0)):
                            fk_self_naming_hits_.append((row_id, doc_id, field, m.group(0)))
        check(len(fk_self_naming_hits_) == 0,
              "no naming-paren self-naming clause inside an FK-alias-"
              "defining document ever re-states 'FK' itself -- "
              "RE_ANCHOR_FK has no exposure to the same spurious-anchor "
              "bug class fixed for RE_ANCHOR_CC",
              f"{len(fk_self_naming_hits_)} flagged: {fk_self_naming_hits_}"
              if fk_self_naming_hits_ else "")

        # Extractor rotation, 2026-12-28: the 2026-12-25 entry's own fresh-
        # angle pointer asked a related but INVERTED question about naming-
        # paren exposure -- not a spurious ANCHOR appearing inside a "(...
        # deb yuritiladi)" clause (the bug class fixed for RE_ANCHOR_CC,
        # measured zero for RE_ANCHOR_SELF/RE_ANCHOR_FK just above), but a
        # missing STOP: `_blank_naming_parens()` necessarily blanks the
        # literal word "Qonun" whenever a document self-names itself
        # "Qonun" via "(bundan buyon matnda ... Qonun deb yuritiladi)" --
        # could that ever destroy a genuine RE_STOP_QONUN_BARE stop-signal
        # (the bare word itself, or an earlier RE_ACT_QUALIFIER
        # "toʻgʻrisida" in the same gap that condition (b) needs) that
        # `extract()` would otherwise have used to correctly stop scanning,
        # letting it wrongly keep attributing later clauses to the Civil
        # Code? This inverts the precedent `_blank_naming_parens()`'s own
        # docstring already documents (2026-11-18): leaving RE_STOP's bare
        # "kodeksi" unblanked inside the Code's OWN naming clause caused a
        # FALSE stop, not a missed one, which is why full blanking was
        # shipped in the first place -- this checks whether that same fix
        # has a cost in the opposite direction for "Qonun" specifically.
        #
        # Scoped first, cheaply: of 3,523 naming-paren spans across all
        # 10,348 candidate rows' three source fields, 51 contain a bare
        # "Qonun" match at all (the idiom's own alias token) -- real text
        # for a destroyed stop-signal to live in, not vacuously zero. None
        # of the 51 have "ushbu/mazkur/shu" directly before "Qonun" inside
        # the span itself (condition (a) never applies here), but several
        # do have an earlier RE_ACT_QUALIFIER inside the SAME span (e.g.
        # "... toʻgʻrisida"gi Qonun deb yuritiladi)"), which condition (b)
        # could need.
        #
        # Checked the real effect directly rather than reasoning about it:
        # monkey-patched `_blank_naming_parens()` to blank every naming-
        # paren span exactly as today EXCEPT it leaves any
        # RE_ACT_QUALIFIER/RE_STOP_QONUN_BARE match inside that span
        # untouched (verbatim), blanking only the rest -- isolating purely
        # the stop-signal question without reintroducing the already-
        # measured, already-intentional anchor-blanking effect. Ran
        # `extract()` with real `build_links.py` parameters
        # (`allow_fk_alias`, `is_the_code`, `doc_type`) across all 10,348
        # candidate rows / 19,553 (row, field) pairs, both ways, and diffed
        # the output directly (not a synthetic re-implementation -- the
        # same `extract()`-output-diff method the 2026-12-11 and 2026-12-03
        # entries already used for this exact reason). **0 of 19,553 pairs
        # differ.** Not because the 51 spans are unreachable -- several sit
        # in rows that also mention "kodeks"/"FK" elsewhere in the same
        # row -- but because in every case the window containing the
        # naming-paren either closes (a different anchor or end-of-text)
        # before any Civil-Code clause could be wrongly attributed past it,
        # or a later, un-blanked occurrence of the same signal (a direct-
        # attachment "Qonun N-moddasining", condition (c), needing no
        # qualifier or demonstrative at all) already stops the scan
        # correctly regardless of what the naming paren itself contained.
        # A genuine negative result, not a vacuous one -- guarded so a
        # future corpus update can't silently reopen it.
        qonun_naming_paren_diffs_ = []
        orig_blank_naming_parens_ = cx_._blank_naming_parens

        def _blank_keep_qonun_stop_(text: str) -> str:
            out_ = text
            for pat_ in (cx_.RE_NAMING_PAREN, cx_.RE_NAMING_PAREN_CC_DASH):
                for m_ in pat_.finditer(out_):
                    span_ = m_.group(0)
                    keep_ = [False] * len(span_)
                    for sub_ in (cx_.RE_ACT_QUALIFIER, cx_.RE_STOP_QONUN_BARE):
                        for sm_ in sub_.finditer(span_):
                            for i_ in range(sm_.start(), sm_.end()):
                                keep_[i_] = True
                    new_span_ = "".join(c_ if k_ else " " for c_, k_ in zip(span_, keep_))
                    out_ = out_[:m_.start()] + new_span_ + out_[m_.end():]
            return out_

        for row_id, doc_id, doc_type, *qonun_texts_ in con.execute(f"""
            SELECT file_row_number, doc_id, doc_type,
                   article_text, cross_references, amendment_note
            FROM {raw}
            WHERE regexp_matches(lower(coalesce(article_text,'') || ' ' || coalesce(cross_references,'')
                                       || ' ' || coalesce(amendment_note,'')), 'kodeks|\\bfk\\b')
        """).fetchall():
            is_code_qonun_ = doc_id in alias_cc_docs_
            for field, text in zip(alias_fields_, qonun_texts_):
                if not text:
                    continue
                before_ = cx_.extract(text, allow_fk_alias=doc_id in alias_fk_docs_,
                                       is_the_code=is_code_qonun_, doc_type=doc_type)
                cx_._blank_naming_parens = _blank_keep_qonun_stop_
                try:
                    after_ = cx_.extract(text, allow_fk_alias=doc_id in alias_fk_docs_,
                                          is_the_code=is_code_qonun_, doc_type=doc_type)
                finally:
                    cx_._blank_naming_parens = orig_blank_naming_parens_
                if before_ != after_:
                    qonun_naming_paren_diffs_.append((row_id, doc_id, field))
        check(len(qonun_naming_paren_diffs_) == 0,
              "a naming-paren span that blanks away the bare 'Qonun' word "
              "(or an earlier RE_ACT_QUALIFIER in the same span) never "
              "changes extract()'s real output -- RE_STOP_QONUN_BARE has "
              "no missed-stop exposure to _blank_naming_parens()'s own "
              "space-fill",
              f"{len(qonun_naming_paren_diffs_)} (row, field) pairs "
              f"differ: {qonun_naming_paren_diffs_}"
              if qonun_naming_paren_diffs_ else "")

        # Extractor rotation, 2026-12-31: the 70th check above tested the
        # missing-stop direction only for RE_STOP_QONUN_BARE/RE_STOP_KODEKSNING
        # (DAILY_REVIEW.md Active threads, 2026-12-28 entry's own "fresh angle
        # not yet tried" flag) -- the 2026-12-09 alias catalog below (722
        # distinct self-naming tokens beyond MK/SK/OK/GK/FK) also contains 22
        # tokens that are themselves matched by RE_STOP's or RE_STOP_ABBR's
        # UNCONDITIONAL branches (Nizom/Qonuni/Reglament/Yoʻriqnoma/
        # Konstitutsiya/qarori and 16 short-code forms like IPK/FPK/JPK/XPK/
        # MSK/TUK/DUK/DTK/BPK/JIK/HKK/MAK/TIEK/TMEK -- every other code this
        # corpus cites, naming itself the same "(... <token> deb yuritiladi)"
        # way the Civil Code does) -- has blanking THEIR naming-paren span ever
        # destroyed a genuine unconditional stop the same way it could in
        # principle for RE_STOP_QONUN_BARE?
        #
        # A first, unscoped attempt (not shipped -- see DAILY_REVIEW.md
        # 2026-12-31 for the full trace) got this wrong: leaving every
        # RE_STOP/RE_STOP_ABBR match inside ANY naming-paren span unblanked,
        # not just spans whose own alias token is one of the 22, reproduces
        # the Civil Code's OWN already-fixed self-naming bug instead (every
        # "(... Fuqarolik kodeksi deb yuritiladi)" clause's alias text itself
        # ends in "kodeksi", a RE_STOP word, regardless of excluding
        # "kodeks"-prefixed tokens from the alias CATALOG -- that exclusion
        # only keeps such tokens out of the count, it doesn't stop RE_STOP
        # from matching the literal word wherever it sits). 8 of 19,553
        # pairs differed, every one this exact already-known false-stop
        # shape, not a new missing-stop finding -- confirms unblanking is
        # wrong for THAT case, the reason full blanking was shipped in the
        # first place (2026-11-18), not evidence of a gap here.
        #
        # Rescoped per-span: only when a span's OWN captured alias token
        # (the same re_alias_def_/re_alias_token_ extraction the alias_flags
        # check below uses) is itself a stop-matching, non-excluded token
        # does that span's RE_STOP/RE_STOP_ABBR matches stay unblanked;
        # every other span (including the Code's own) blanks exactly as
        # today. Measured corpus-wide with real build_links.py parameters
        # (`allow_fk_alias`, `is_the_code`, `doc_type`) across all 10,348
        # candidate rows / 19,553 (row, field) pairs: 219 (row, field, token)
        # combinations actually reach a scoped span (not vacuous -- spread
        # across 16 of the 22 tokens, mostly the short-code forms naming the
        # criminal/civil-procedure/economic/administrative codes this corpus
        # cites alongside the Civil Code). **0 of 19,553 pairs differ.**
        stop_naming_paren_diffs_ = []
        known_short_codes_stop_ = {"MK", "SK", "OK", "GK", "FK"}

        def _is_stop_matching_non_excluded_(token_: str) -> bool:
            if token_.lower().startswith("kodeks") or token_ in known_short_codes_stop_:
                return False
            return bool(cx_.RE_STOP.fullmatch(token_) or cx_.RE_STOP_ABBR.fullmatch(token_))

        def _blank_keep_stop_scoped_(text: str) -> str:
            out_ = text
            for pat_ in (cx_.RE_NAMING_PAREN, cx_.RE_NAMING_PAREN_CC_DASH):
                for m_ in pat_.finditer(out_):
                    span_ = m_.group(0)
                    dm_ = re_alias_def_.search(span_)
                    scoped_ = False
                    if dm_:
                        tm_ = re_alias_token_.search(dm_.group(1).strip())
                        if tm_ and _is_stop_matching_non_excluded_(tm_.group(1)):
                            scoped_ = True
                    if not scoped_:
                        new_span_ = " " * len(span_)
                    else:
                        keep_ = [False] * len(span_)
                        for sub_ in (cx_.RE_STOP, cx_.RE_STOP_ABBR):
                            for sm_ in sub_.finditer(span_):
                                for i_ in range(sm_.start(), sm_.end()):
                                    keep_[i_] = True
                        new_span_ = "".join(c_ if k_ else " " for c_, k_ in zip(span_, keep_))
                    out_ = out_[:m_.start()] + new_span_ + out_[m_.end():]
            return out_

        for row_id, doc_id, doc_type, *stop_texts_ in con.execute(f"""
            SELECT file_row_number, doc_id, doc_type,
                   article_text, cross_references, amendment_note
            FROM {raw}
            WHERE regexp_matches(lower(coalesce(article_text,'') || ' ' || coalesce(cross_references,'')
                                       || ' ' || coalesce(amendment_note,'')), 'kodeks|\\bfk\\b')
        """).fetchall():
            is_code_stop_ = doc_id in alias_cc_docs_
            for field, text in zip(alias_fields_, stop_texts_):
                if not text:
                    continue
                before_ = cx_.extract(text, allow_fk_alias=doc_id in alias_fk_docs_,
                                       is_the_code=is_code_stop_, doc_type=doc_type)
                cx_._blank_naming_parens = _blank_keep_stop_scoped_
                try:
                    after_ = cx_.extract(text, allow_fk_alias=doc_id in alias_fk_docs_,
                                          is_the_code=is_code_stop_, doc_type=doc_type)
                finally:
                    cx_._blank_naming_parens = orig_blank_naming_parens_
                if before_ != after_:
                    stop_naming_paren_diffs_.append((row_id, doc_id, field))
        check(len(stop_naming_paren_diffs_) == 0,
              "a naming-paren span that blanks away one of the 22 OTHER "
              "self-naming alias tokens RE_STOP/RE_STOP_ABBR already treats "
              "as an unconditional stop (Nizom/Qonuni/Reglament/Yoʻriqnoma/"
              "Konstitutsiya/qarori, or a short-code form) never changes "
              "extract()'s real output -- the unconditional RE_STOP branches "
              "have no missed-stop exposure to _blank_naming_parens() either",
              f"{len(stop_naming_paren_diffs_)} (row, field) pairs "
              f"differ: {stop_naming_paren_diffs_}"
              if stop_naming_paren_diffs_ else "")

        alias_flags = []
        for row_id, doc_id, doc_type, *alias_texts in con.execute(f"""
            SELECT file_row_number, doc_id, doc_type, article_text, cross_references, amendment_note
            FROM {raw}
            WHERE regexp_matches(lower(coalesce(article_text,'') || ' ' || coalesce(cross_references,'')
                                       || ' ' || coalesce(amendment_note,'')), 'kodeks|\\bfk\\b')
        """).fetchall():
            is_code_ = doc_id in alias_cc_docs_
            for field, text in zip(alias_fields_, alias_texts):
                if not text:
                    continue
                aliases = set()
                for d in re_alias_def_.findall(text):
                    tm = re_alias_token_.search(d.strip())
                    if not tm:
                        continue
                    token = tm.group(1)
                    if token.lower().startswith("kodeks") or token in known_short_codes_:
                        continue
                    aliases.add(token)
                if not aliases:
                    continue
                for c in cx_.extract(text, allow_fk_alias=doc_id in alias_fk_docs_,
                                      is_the_code=is_code_, doc_type=doc_type):
                    pred = text[max(0, c.start - 20):c.start]
                    for alias in aliases:
                        pat = re.compile(r"\b" + re.escape(alias) + r"(?:ning|ga|da|dagi|ni|dan|si)?\s*$")
                        if pat.search(pred):
                            alias_flags.append((row_id, doc_id, field, alias, pred))
        check(len(alias_flags) == 0,
              "no self-naming alias besides MK/SK/OK/GK sits directly in front of "
              "a citation attributed to the Civil Code",
              f"{len(alias_flags)} flagged: {alias_flags}" if alias_flags else "")

        # `gold_id` 87 (Extractor rotation, 2026-12-03) found a false-stop:
        # RE_STOP's case-sensitive bare-"Qonun" heuristic (shipped 2026-09-05)
        # assumes a capitalized "Qonun" always names a specific act, but a
        # quote-opened sentence's own first word is capitalized purely by
        # sentence-initial position — row 38279's omnibus amending law quotes
        # the generic phrase "Qonun hujjatlarida belgilangan tartibda ..." four
        # times, once per enumerated list item, and the second copy's own
        # "Qonun" wrongly stops the scan, dropping the 2nd-4th items (articles
        # 497/504/565) once the 1st (386) is found. That note measured "9
        # anchor windows contain a capitalized 'Qonun' directly after an
        # opening quote mark" and flagged 4 more rows (6888, 11799, 27079,
        # 41274) as "plausible candidates... UNVERIFIED" on a necessary-but-
        # not-sufficient heuristic alone (a modda-shaped match sitting
        # somewhere after the trigger in the same window) — left for "a
        # dedicated hand check in a future Extractor rotation" rather than
        # guessed at. That hand check actually happened 2 days later
        # (2026-12-06, Extractor rotation — see DAILY_REVIEW.md Backlog,
        # "A quoted inserted sentence's own first word..."): re-measured the
        # true count at 6 anchor windows (not 9), hand-read all 5 non-87
        # windows against the raw text, 0/5 repeat the shape. That session
        # updated this file's own prose but never touched `gold_id` 87's own
        # `notes` field in gold_citations.json, which sat un-updated reading
        # "UNVERIFIED" for 5 more days — the same stale-bookkeeping class as
        # the 2026-11-15 "paragrifi" fix, just on a data file instead of a
        # markdown paragraph. Found and fixed today (2026-12-11), alongside
        # independently reconfirming the 2026-12-06 finding with a stronger,
        # extract()-output-level method rather than trusting the drifted
        # note or re-doing the same hand-read: rather than hand-tracing
        # `extract()`'s internal break logic a second time (the same hand-
        # port-drift risk `check_regex_clones.py` exists to catch, just for a
        # loop instead of a regex), measured it the same way every fix on
        # this list is measured — a real corpus-wide before/after diff of
        # `extract()`'s own output, blanking the trigger text itself (same
        # length-preserving space-fill `_blank_naming_parens`/
        # `RE_LEADING_PUB_PAREN` already use) rather than reimplementing the
        # scan loop. Of 38 (row, field) pairs corpus-wide containing a
        # quote-opened capitalized "Qonun" at all, blanking it changes
        # `extract()`'s output for exactly ONE: row 38279 (386 stays, 497/504/
        # 565 recovered) — the already-documented `gold_id` 87, exactly
        # matching 2026-12-06's own hand-read conclusion. All 4 "unverified
        # candidates" are confirmed non-issues: in every one, the real scan
        # already breaks on an earlier, unrelated, LEGITIMATE RE_STOP trigger
        # (an axborotnoma publication record, or a genuine different act's
        # own "Qonun"/"Qonunining") well before the scan ever reaches the
        # quoted-"Qonun" occurrence deep in the same window — the modda-
        # shaped match the 2026-12-03 heuristic saw after the trigger was
        # always going to be stopped first by something else regardless.
        # Zero new rows found; not fixed, same single-occurrence-scope
        # precedent as the other known_gap records on this list (`gold_id`
        # 370 "moddsi" typo, `gold_id` 863 "hamda" second-qism gap) — but
        # guarded here so a FUTURE corpus update introducing a second real
        # instance of this shape can't hide un-noticed the way the open
        # "UNVERIFIED" question itself sat unresolved for a week.
        re_quoted_qonun_ = re.compile(r'([“"])(\s*)Qonun\b')
        qonun_known_affected_ = {(38279, "article_text")}

        def _blank_quoted_qonun(text: str) -> str:
            return re_quoted_qonun_.sub(
                lambda m: m.group(1) + m.group(2) + " " * len("Qonun"), text)

        qonun_newly_affected = []
        for row_id, doc_id, doc_type, *qonun_texts in con.execute(f"""
            SELECT file_row_number, doc_id, doc_type, article_text, cross_references, amendment_note
            FROM {raw}
            WHERE regexp_matches(lower(coalesce(article_text,'') || ' ' || coalesce(cross_references,'')
                                       || ' ' || coalesce(amendment_note,'')), 'kodeks|\\bfk\\b')
        """).fetchall():
            is_code_ = doc_id in alias_cc_docs_
            for field, text in zip(alias_fields_, qonun_texts):
                if not text or not re_quoted_qonun_.search(text):
                    continue
                if (row_id, field) in qonun_known_affected_:
                    continue
                before = cx_.extract(text, allow_fk_alias=doc_id in alias_fk_docs_,
                                      is_the_code=is_code_, doc_type=doc_type)
                after = cx_.extract(_blank_quoted_qonun(text), allow_fk_alias=doc_id in alias_fk_docs_,
                                     is_the_code=is_code_, doc_type=doc_type)
                b = [(c.target_kind, c.article, c.struct_number, c.section_number, c.listing, c.qism)
                     for c in before]
                a = [(c.target_kind, c.article, c.struct_number, c.section_number, c.listing, c.qism)
                     for c in after]
                if b != a:
                    qonun_newly_affected.append((row_id, doc_id, field))
        check(len(qonun_newly_affected) == 0,
              "the quote-opened capitalized-'Qonun' false-stop (gold_id 87) has no "
              "corpus occurrence beyond the one already documented",
              f"{len(qonun_newly_affected)} new: {qonun_newly_affected}" if qonun_newly_affected else "")

        # Extractor rotation, 2026-12-17: `RE_STOP`'s case-insensitive group
        # has five BARE words with no genitive/possessive-suffix requirement
        # at all (nizom, konstitutsiya, buyrugʻi, buyrugi, reglament) --
        # unlike qonuni/qonuniga/qonunining/qonunning/kodeksi/kodeksining/
        # farmoni/farmonining/qarori/qarorining, which all require a
        # suffix, these five fire on the bare dictionary word, case-
        # insensitively, with no capitalization gate and no \b boundary --
        # exactly the kind of unconditional-generic-noun risk that turned
        # out to be real for bare "Qonun" (fixed 2026-12-14, see
        # RE_STOP_QONUN_BARE's own comment) and for "qonunning" (2026-09-15).
        # The 2026-12-14 entry's own "Next" pointer flagged this group as
        # never re-audited the same way, at today's much larger post-
        # WINDOW-cap-removal scan reach.
        #
        # Measured corpus-wide, same methodology as every RE_STOP fix on
        # this list: a variant regex with exactly one alternative removed,
        # diffing `extract()`'s real output old vs. new across all 10,348
        # candidate rows (not a synthetic re-implementation). Result:
        # nizom changes 4 (row, field) pairs, konstitutsiya changes 6,
        # buyrugʻi/buyrugi/reglament change 0 each -- a true, hand-verified
        # zero (all three DO occur inside real anchor windows corpus-wide;
        # they just never happen to sit before a pending RE_CLAUSE match in
        # the current corpus).
        #
        # Hand-read all 10 non-zero (row, field) pairs against the raw
        # text. Every one is the OPPOSITE of the bare-Qonun bug: removing
        # the word's stop power would be a REGRESSION, not a fix.
        # konstitutsiya (6/6): every citation that would newly appear is a
        # CONSTITUTION article number (53/55/39/73) that would get silently
        # relabeled as a Civil Code article of the same number -- e.g. row
        # 2329's "Konstitutsiyasining 55-moddasi" would wrongly become FK
        # art. 55. Unlike bare "qonun", "Konstitutsiya" is never the
        # ambiguous generic noun in this corpus -- it is always THE
        # Constitution, one specific, unambiguous act -- so the
        # unconditional stop is already exactly correct. nizom (4/4): row
        # 38838's "mazkur Nizomning 20-27-moddalariga" would wrongly
        # attribute a government resolution's own ATTACHED regulation's
        # articles 20-27 to the Civil Code; row 40429's "VI boʻlim" (that
        # same regulation's own Part VI) would wrongly become Civil Code
        # Part VI; rows 38185/38184 (LexUZ "qarang" cross-reference
        # commentary) would wrongly attribute an explicitly different,
        # separately-named regulation's own "II-/III-boʻlimi" to the Code.
        # Not the bare-Qonun shape either -- "nizom" never appears here as a
        # sentence-initial-capitalized generic noun with nothing
        # identifying after it; every trigger genuinely names a specific
        # regulation (either the citing document's own attached one, or an
        # explicitly different one), so `RE_STOP` correctly stops every
        # time.
        #
        # Decision: no fix -- falsified the hypothesis that this group
        # shares bare-Qonun's ambiguity. Guarded anyway, same precedent as
        # the self-naming-alias guard and the gold_id 87 guard just above:
        # a future corpus update could introduce a genuine instance of
        # either shape (a real generic-noun "nizom"/"konstitutsiya", or a
        # real citation hiding behind "reglament"/"buyrugʻi"/"buyrugi"),
        # and without this the next session would have to re-derive today's
        # whole measurement from scratch just to notice.
        genericnoun_known_ = {
            "nizom": frozenset({(38838, "article_text"), (40429, "article_text"),
                                 (38185, "cross_references"), (38184, "cross_references")}),
            "konstitutsiya": frozenset({(2329, "cross_references"), (7224, "article_text"),
                                         (39909, "article_text"), (1402, "cross_references"),
                                         (11208, "article_text"), (8856, "article_text")}),
            "buyrugʻi": frozenset(), "buyrugi": frozenset(), "reglament": frozenset(),
        }

        def genericnoun_key_(c):
            return (c.target_kind, c.article, c.struct_number, c.section_number,
                    c.listing, c.qism, c.start, c.end)

        genericnoun_rows_ = con.execute(f"""
            SELECT file_row_number, doc_id, doc_type, article_text, cross_references, amendment_note
            FROM {raw}
            WHERE regexp_matches(lower(coalesce(article_text,'') || ' ' || coalesce(cross_references,'')
                                       || ' ' || coalesce(amendment_note,'')), 'kodeks|\\bfk\\b')
        """).fetchall()
        genericnoun_baseline_ = {}
        for row_id, doc_id, doc_type, *gn_texts in genericnoun_rows_:
            is_code_ = doc_id in alias_cc_docs_
            for field, text in zip(alias_fields_, gn_texts):
                if not text:
                    continue
                cits = cx_.extract(text, allow_fk_alias=doc_id in alias_fk_docs_,
                                    is_the_code=is_code_, doc_type=doc_type)
                genericnoun_baseline_[(row_id, field)] = [genericnoun_key_(c) for c in cits]

        genericnoun_orig_re_ = cx_.RE_STOP
        genericnoun_orig_pattern_ = genericnoun_orig_re_.pattern
        genericnoun_unexpected_ = []
        for word, known_ in genericnoun_known_.items():
            variant_pattern_ = genericnoun_orig_pattern_.replace(word + "|", "", 1)
            if variant_pattern_ == genericnoun_orig_pattern_:
                genericnoun_unexpected_.append((word, "ALTERNATIVE NOT FOUND IN RE_STOP"))
                continue
            cx_.RE_STOP = re.compile(variant_pattern_)
            changed_ = set()
            try:
                for row_id, doc_id, doc_type, *gn_texts in genericnoun_rows_:
                    is_code_ = doc_id in alias_cc_docs_
                    for field, text in zip(alias_fields_, gn_texts):
                        if not text:
                            continue
                        cits = cx_.extract(text, allow_fk_alias=doc_id in alias_fk_docs_,
                                            is_the_code=is_code_, doc_type=doc_type)
                        after_ = [genericnoun_key_(c) for c in cits]
                        if after_ != genericnoun_baseline_.get((row_id, field), []):
                            changed_.add((row_id, field))
            finally:
                cx_.RE_STOP = genericnoun_orig_re_
            if changed_ != known_:
                genericnoun_unexpected_.append(
                    (word, sorted(changed_ - known_), sorted(known_ - changed_)))
        check(len(genericnoun_unexpected_) == 0,
              "RE_STOP's bare case-insensitive words (nizom/konstitutsiya/buyrug'i/"
              "buyrugi/reglament) affect exactly the hand-verified (row,field) set "
              "if their stop power were removed -- no new instance, none resolved",
              f"{genericnoun_unexpected_}" if genericnoun_unexpected_ else "")

        # Exhaustive precision audit of `repeal_clause`'s weakest resolution
        # tier, `date+fuzzy:*` (Data currency rotation, 2026-12-13) — the only
        # tier in this project with graded confidence at all. `build_links.py`'s
        # `resolve_fallback()` accepts a fuzzy title match only when
        # `best_ratio >= 0.80` AND the margin over the second-best same-date
        # candidate is `>= 0.15`; this had never been independently re-checked
        # since it shipped. Two corroboration signals considered and discarded
        # first (see DAILY_REVIEW.md for the full trace): `act.doc_number` is
        # 0/24,267 populated corpus-wide (a separate dead-column finding, not
        # pursued here — see Backlog, Cleanup), and `target_locator`'s own
        # Roman-numeral "boʻlim" references can't be corroborated against the
        # resolved act's own scraped text because these omnibus acts' raw
        # scrape never preserves structural heading lines at all — confirmed
        # by running the identical check against the dominant, already-trusted
        # `date+title` tier, which scored 0/15 "found" too, proving the method
        # itself invalid rather than exposing a fuzzy-tier gap. What DOES work:
        # independently re-deriving `resolve_fallback()`'s own computation
        # (re-extracting the exact quoted title via `re_item_`/`re_clause_`
        # from the citing row's raw text, scoring it against every same-date
        # `act` candidate) and checking whether the winner and margin still
        # agree with what's stored. Measured corpus-wide: **49/49 `date+fuzzy`
        # rows independently reconfirm the same winner**; every margin is
        # comfortably clear of the 0.15 shipping floor (min 0.215, max 0.991).
        # Hand-verified the two lowest raw ratios (0.87, 0.88) specifically,
        # since a low ratio alone could mean a coincidental match to a wrong
        # act rather than a real title variant: both are genuine spelling/
        # terminology drift on the SAME act (clause_id 557: "majburan"/
        # "majburiy" davolash + a drug-type list rewritten, "treat" with two
        # synonyms; clause_id 62: the Soviet-era "propiska" term later
        # legislatively renamed to "yashash joyi boʻyicha roʻyxatga olinishi"),
        # not a different act — and the runner-up candidate on each of those
        # two dates scores 0.448/0.276, an unmistakable gap. Zero genuine
        # misresolutions found. Guards the threshold and the winner going
        # forward rather than leaving this a one-time audit: a future corpus
        # update that narrows a real margin toward 0.15, or that changes which
        # act `resolve_fallback()` would pick, trips this before it ships.
        UZ_MONTHS_ = {"yanvar": 1, "fevral": 2, "mart": 3, "aprel": 4, "may": 5, "iyun": 6,
                      "iyul": 7, "avgust": 8, "sentabr": 9, "oktabr": 10, "noyabr": 11,
                      "dekabr": 12}
        re_clause_ = re.compile(r"kuchini\s+yo\wqotgan\s+deb\s+topilsin", re.IGNORECASE)
        re_item_ = re.compile(
            r"(?P<y>\d{4})-yil\s+(?P<d>\d{1,2})-(?P<mon>[a-zʻʼʻʼ]+)\w*\s+qabul\s+qilingan"
            r"[^“”\"]{0,120}?[“\"](?P<title>[^“”\"]{6,300})[”\"]"
            r"(?:\s*\w*\s*(?P<num>[\dA-ZIVX\-]{2,14})-sonli)?",
            re.IGNORECASE | re.DOTALL,
        )

        def norm_title_(s: str) -> str:
            s = re.sub(r"[ʻʼ'`ʻʼ‘’]", "'", (s or "").lower())
            return re.sub(r"\s+", " ", s).strip(" .,;:\"'")

        by_date_ = {}
        for d_id, d_date, d_title in con.execute("SELECT doc_id, doc_date, doc_title FROM act").fetchall():
            if d_date and d_title:
                by_date_.setdefault(str(d_date)[:10], []).append((d_id, norm_title_(d_title)))

        import difflib
        fuzzy_rows = con.execute("""
            SELECT clause_id, src_row_id, item_no, dst_doc_id, match_method
            FROM repeal_clause WHERE match_method LIKE 'date+fuzzy%'
        """).fetchall()
        fuzzy_src_text = {
            r_id: text or "" for r_id, text in con.execute(f"""
                SELECT file_row_number, article_text FROM {raw}
                WHERE file_row_number = ANY(?)
            """, [[r[1] for r in fuzzy_rows]]).fetchall()
        }
        fuzzy_drifted = []
        margins = []
        for clause_id, src_row_id, item_no, dst_doc_id, method in fuzzy_rows:
            text = fuzzy_src_text.get(src_row_id, "")
            m0 = re_clause_.search(text)
            tail = text[m0.end(): m0.end() + 8000] if m0 else ""
            items = list(re_item_.finditer(tail))
            if item_no - 1 >= len(items):
                fuzzy_drifted.append((clause_id, method, "item not re-found"))
                continue
            m = items[item_no - 1]
            mon = next((v for k, v in UZ_MONTHS_.items() if m.group("mon").lower().startswith(k[:4])), None)
            iso = f"{m.group('y')}-{mon:02d}-{int(m.group('d')):02d}" if mon else None
            nt = norm_title_(m.group("title"))
            candidates = by_date_.get(iso, [])
            scored = sorted(
                ((difflib.SequenceMatcher(None, nt, dt).ratio(), d_id) for d_id, dt in candidates),
                reverse=True)
            if not scored:
                fuzzy_drifted.append((clause_id, method, "no same-date candidate on re-derivation"))
                continue
            best_ratio, best_id = scored[0]
            second_ratio = scored[1][0] if len(scored) > 1 else 0.0
            margin = best_ratio - second_ratio
            margins.append(margin)
            if best_id != dst_doc_id or margin < 0.15:
                fuzzy_drifted.append((clause_id, method, best_id, dst_doc_id, round(margin, 3)))
        check(len(fuzzy_drifted) == 0,
              "every repeal_clause date+fuzzy resolution independently re-derives "
              "the same winner, with a safety margin >= 0.15 over the runner-up",
              f"{len(fuzzy_drifted)} drifted: {fuzzy_drifted}" if fuzzy_drifted else "")
        if margins:
            log(f"  [INFO] {len(margins)} date+fuzzy rows; margin over runner-up "
                f"min {min(margins):.3f}, max {max(margins):.3f}")

        # Cleanup rotation, 2026-12-24: picked up the 2026-12-21 entry's own
        # queued, not-yet-scoped lead -- design what "independently
        # corroborate a title-match" would mean for `repeal_clause`'s
        # DOMINANT tiers (`date+title` 710 rows, `date+substring` 81 rows),
        # which the `documents/full_text` technique above never reached
        # (that session only re-ran the already-invalidated `boʻlim`
        # Roman-numeral check against it, 0/15 "found", same as the
        # 2026-12-13 baseline). Scoped a fresh, direct analogue of the
        # `article_amendment` target-article-number audits (2026-12-10/
        # -18/-21): of `date+title`/`date+substring`'s 498 target_locator
        # rows (specific-article/qism/boʻlim repeals, not whole-act voids),
        # 409 name one or more "<N>-modda" article number(s) of the
        # resolved (`dst_doc_id`) act itself -- check whether that number
        # literally appears in `documents/full_text` for that same act.
        # **Measured: 269/409 (65.8%) "found", 140/409 (34.2%) "missing"
        # -- but hand-tracing concrete cases on BOTH sides shows this
        # signal is invalid in BOTH directions, for repeal_clause
        # specifically, unlike article_amendment:**
        # (1) "missing" is frequently the CORRECT, expected outcome of a
        # successfully-applied repeal, not a gap: doc -2456411 (a "various
        # qonun hujjatlariga oʻzgartish" omnibus act, article_count=25)
        # has repeal_clause rows voiding its own articles 19/21/22/25 --
        # all four are entirely absent from its current full_text, with
        # ZERO residual trace (confirmed directly: the text runs straight
        # from "18-modda. ..." to "20-modda. ...", no gap marker at all).
        # Unlike `article_amendment` (a modification, which leaves the
        # article present in a new form), a `repeal_clause` void REMOVES
        # the heading from LexUZ's own scrape entirely -- so checking for
        # post-repeal presence is backwards for this table.
        # (2) Some "missing" rows are instead the already-documented raw-
        # scrape-truncation class (-7367697/-1107894, 2026-09-30/-12-10),
        # now found a THIRD time, on this tier: doc -1421428 is recorded
        # `article_count=1` (480-byte full_text) yet its own closing clause
        # literally reads "...14-modda. Ushbu Qonun ... kuchga kiradi" --
        # proving real articles 2-13 exist and were simply never scraped,
        # exactly why target_locator numbers 2/3/6/10/11 "miss" for it.
        # (3) Some "missing" rows are neither of the above: doc -6446817
        # ("Davlat qarzi toʻgʻrisida", article_count=61) numbers its own
        # articles as bare "56. ..." with NO "modda" word anywhere in its
        # own full_text at all -- a genuine heading-FORMAT difference, not
        # a content gap, that no "-modda"-anchored search can ever detect.
        # (4) Conversely, "found" doesn't mean real corroboration either --
        # confirmed a false-positive mechanism symmetric to (3): doc
        # -2640977's full_text contains "...turadi. Oʻ.R.JK. 1945-moddasiga
        # koʻra..." -- an inline cross-reference to the CRIMINAL Code's
        # own article 1945 (impossible as this short act's own heading),
        # sitting right after a sentence-ending period the same way a real
        # heading would. A broader corpus-wide probe built to quantify this
        # (`max "<N>-modda." heading found` vs `article_count`, all 24,267
        # `documents/` rows) was tried and DISCARDED for the same reason --
        # of 672 raw mismatches, the single largest (doc -2640977 itself,
        # max-found 1945 vs article_count 1) is this exact false positive,
        # not a real finding; the technique cannot tell its own genuine
        # headings from embedded Vedomosti/cross-code citations without a
        # materially more sophisticated heading classifier than a regex
        # anchored on sentence-boundary punctuation alone, so no number
        # from that probe is trustworthy enough to report, let alone guard.
        # **Decision: no new `verify_transfer.py` check shipped** -- a
        # guard built on a signal proven wrong in both directions would be
        # worse than no guard (confident-looking noise), the same
        # conclusion the 2026-12-13 `boʻlim` finding already reached, now
        # independently reached for `modda` too, by a different and more
        # thoroughly root-caused route. This comment is the record, same
        # convention as that one, so a future session doesn't re-spend a
        # day re-discovering the same three-way confound. Not yet tried:
        # a heading classifier that requires the text *following* the
        # number to look like a real title (a capitalized phrase ending
        # before the next full stop, not a continuing lowercase sentence)
        # rather than trusting punctuation context alone -- a concrete,
        # unscoped angle for whoever picks this up next, should a cheap
        # win turn out to exist after all.

        # Cleanup rotation, 2026-12-27: built that exact classifier and
        # re-ran the 2026-12-24 measurement with it. The tight classifier
        # requires THREE conditions a heading must meet, not punctuation
        # context alone: (a) the bare word "modda" immediately followed by
        # a period -- NOT a case-suffixed form ("moddasi"/"moddaning"/
        # "moddasiga"/...) that marks a mid-sentence grammatical reference;
        # (b) not directly preceded by an opening quote mark (""/"«"/"'"),
        # which flags a QUOTED insertion into a DIFFERENT act's structure
        # (same shape as gold_id 87's "quoted inserted sentence" class) --
        # found live on docs -2456411/-1727648/-3832383, e.g. "...bilan
        # toʻldirilsin:\n\n"1811-modda. ..." inserts article 1811 into a
        # DIFFERENT code being amended, not this document's own structure;
        # (c) the next word after the period starts with a capital letter
        # (title-shaped continuation, not a continuing lowercase clause).
        # **Re-ran the SAME 408-row population** (409 minus one Roman-
        # numeral locator, "XX moddasi" clause_id 222, out of scope for a
        # digit-anchored regex, same precedent as the already-excluded
        # `boʻlim` Roman-numeral class): **loose "found" reproduces exactly,
        # 269/408 (65.9%); tight "found" collapses to 19/408 (4.7%)**.
        # Root-caused the 250-row drop by hand-tracing a sample of each:
        # the DOMINANT confound turned out to be neither of the two the
        # 2026-12-24 entry already knew about, but a THIRD one specific to
        # this corpus -- every Uzbek legal act's own text opens with a
        # publication-history preamble literally listing citations to the
        # GAZETTE's own numbering ("...Axborotnomasi, 1994-yil, № 5,
        # 113-modda; 1998-yil, № 5-6..."), which trivially contains
        # "<N>-modda" as a substring for dozens of small, common numbers --
        # the loose regex (`\b{n}\s*-\s*modda`, no suffix/continuation
        # check at all) counts every one of these as "found", regardless
        # of whether the act has anything to do with its own article N.
        # Hand-verified all 19 tight survivors directly against `full_text`
        # (not just trusted the regex): every one is a genuine own-heading
        # of an omnibus "ayrim qonun hujjatlariga oʻzgartish" amendment
        # act, each introducing a numbered item that amends some OTHER,
        # separately-named law (18 of 19 happen to cite the same two
        # well-known laws, which is why the surrounding text looks
        # repetitive -- confirmed each is a DIFFERENT `dst_doc_id`, not a
        # duplicate row). **This is a materially cleaner "found" signal --
        # but it does NOT resolve what "missing" means**: reasons (1)-(3)
        # from the 2026-12-24 comment above (repeal genuinely erasing the
        # heading; raw-scrape truncation; non-"modda" heading formats)
        # still apply unchanged to the other 389 rows, so this still
        # doesn't become a bound/gap check either way for them.
        # **Also closed the OTHER half of 2026-12-24's queued angle, as a
        # negative result**: tried the same tight classifier on the
        # corpus-wide `max heading found` vs `article_count` comparison it
        # was originally proposed for. It barely moves the needle (623/731
        # mismatch vs. the loose regex's 624/731) -- tightening the regex
        # fixes the embedded-cross-reference confound (confirmed separately
        # above) but NOT this comparison's dominant confound, which is
        # different: `article_count` itself does not mean "max own modda
        # number" for the same omnibus amendment-act class just verified
        # above (doc -2456411, article_count=25, genuinely has its own
        # items running 4..30 non-sequentially -- hand-confirmed, not a
        # scrape gap). A heading classifier, however tight, cannot fix a
        # mismatch in what the comparison's OTHER side means. **Decision:
        # no corpus-wide article_count check shipped** -- closing that
        # angle as a documented negative result, same precedent as the
        # 2026-12-13/-24 "didn't work, here's exactly why" entries. Only
        # the repeal_clause modda-presence refinement below ships as a
        # guard; it is a genuinely cleaner, hand-verified signal for a
        # specific, exact, now-locked-in 19-row set -- not a general-
        # purpose heading/article_count checker.
        RE_TIGHT_HEADING_ = re.compile(
            r'(?<![-\d"\u201c\u00ab\u2018])(\d{1,4})\s*-\s*modda\.\s*(\S)'
        )
        KNOWN_TIGHT_CORROBORATED_CLAUSES_ = {
            3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 345,
        }
        tight_rows_ = con.execute("""
            SELECT clause_id, dst_doc_id, target_locator FROM repeal_clause
            WHERE clause_id = ANY(?)
        """, [sorted(KNOWN_TIGHT_CORROBORATED_CLAUSES_)]).fetchall()
        tight_doc_ids_ = list({d for _, d, _ in tight_rows_})
        tight_text_by_doc_ = {
            d_id: text or "" for d_id, text in con.execute("""
                SELECT doc_id, full_text FROM read_parquet(?) WHERE doc_id = ANY(?)
            """, [DOCUMENTS.as_posix(), tight_doc_ids_]).fetchall()
        }
        tight_regressed_ = []
        for clause_id, dst_doc_id, tl in tight_rows_:
            nums = [int(x) for x in re.findall(r"\d+", tl)]
            text = tight_text_by_doc_.get(dst_doc_id, "")
            ok = all(
                any(int(m.group(1)) == n and m.group(2).isupper()
                    for m in RE_TIGHT_HEADING_.finditer(text))
                for n in nums
            )
            if not ok:
                tight_regressed_.append((clause_id, dst_doc_id, tl))
        check(len(tight_regressed_) == 0,
              "the 19 hand-verified repeal_clause modda-locator rows the tight "
              "heading classifier corroborates still corroborate",
              f"{len(tight_regressed_)} regressed: {tight_regressed_}" if tight_regressed_ else "")
        log("  [INFO] repeal_clause modda-locator presence, 408 rows: loose "
            "substring check finds 269 (65.9%, dominated by gazette-preamble "
            "and case-suffix noise); tight heading classifier finds only the "
            "19 (4.7%) hand-verified above -- a materially cleaner but much "
            "narrower signal, not a general presence check")

        # Picked up the 2026-12-27 entry's own queued, low-priority lead:
        # whether `repeal_clause.target_locator`'s "band" (item/clause,
        # not article) suffix has the same presence-corroboration angle as
        # the "modda" tier just above (Cleanup rotation, 2026-12-30). First
        # correction: that entry's own "8 rows" estimate was itself stale --
        # the real population is 14 rows (11 resolved to a dst_doc_id, 3
        # `unresolved:non-statute`), not 8; re-measured directly rather than
        # trusted. For the 11 resolved rows, re-derived each target act's own
        # raw text the same way `build_links.py::text_by_doc` does and
        # searched for the cited band number as a top-level numbered-list
        # item ("<N>) "). **4/11 "found" by this loose match -- but every one
        # of those 4 resolves to one of just two docs (-42953, -43183) whose
        # own numbered lists demonstrably RESTART at 1 repeatedly** (each
        # top-level amending item carries its own nested sub-list) --
        # confirmed directly by extracting every "<N>) " item number in
        # document order for -43183 (target_locator cites "23-bandi"): the
        # sequence is 3,1,2,1,2,3,4,5,6,7,8,9,10,1,2,3,1,2,... -- it never
        # once reaches past 10 before restarting, so a bare "23)" hit
        # elsewhere in the same text cannot be the cited band at all. Unlike
        # the modda tier (where tightening the heading punctuation fixed a
        # real but incidental gazette-preamble confound), this is invalid in
        # principle: no punctuation tightening repairs a presence check
        # against a counter that structurally restarts, so no classifier was
        # built. Of the 7/11 "not found", hand-verified at least one as a
        # genuine instance of the already-documented raw-scrape-truncation
        # class (-7367697/-1107894/-1421428): doc -57013 (target_locator
        # "2-bandi") scrapes item "1." followed immediately by item "3." --
        # item 2 is simply absent from the scrape, not repealed or
        # renumbered. **Decision: no new verify_transfer.py check shipped**
        # -- same precedent as the `boʻlim` Roman-numeral comment above and
        # the 2026-12-24 `article_count` finding: a documented negative
        # result, not a one-time diagnostic to silently lose. This closes
        # the "band" lead the 2026-12-27 entry queued (see DAILY_REVIEW.md,
        # Backlog > Cleanup, for the full per-row trace).
        log("  [INFO] repeal_clause band-locator presence, 14 rows (not the "
            "stale '8' previously on record): 4/11 resolved rows' loose "
            "presence match traces to a demonstrably-restarting numbered "
            "list, not a real corroboration; >=1/7 non-matches is a genuine "
            "scrape gap -- signal invalid in principle, no check shipped")

        sup = con.execute(
            "SELECT count(DISTINCT doc_id) FROM v_act_currency WHERE derived_status='superseded'"
        ).fetchone()[0]
        stale = con.execute("""
            SELECT count(*) FROM link_edge e JOIN v_act_currency c ON c.doc_id = e.src_doc_id
            WHERE c.derived_status = 'superseded' AND e.hierarchy_rel = 'below'
        """).fetchone()[0]
        log(f"  [INFO] {sup} acts provably superseded; {stale} realization edges come "
            f"from them (corpus status says 'in-force' for all 24,267 acts)")

        # LLC slice
        check(con.execute("SELECT count(*) FROM llc_stage").fetchone()[0] == 8,
              "LLC skeleton has the current law's 8 chapters")
        check(con.execute("""
                  SELECT count(*) FROM llc_norm n LEFT JOIN norm_unit u
                    ON u.norm_id = n.cc_norm_id
                  WHERE n.layer = 'foundation' AND u.norm_id IS NULL
              """).fetchone()[0] == 0,
              "every LLC foundation norm resolves to a verified Civil Code article")
        check(con.execute("""
                  SELECT count(*) FROM llc_norm
                  WHERE layer = 'foundation' AND (rationale IS NULL OR trim(rationale) = '')
              """).fetchone()[0] == 0,
              "every foundation mapping states why it founds its stage")
        gaps = con.execute("""
            SELECT count(*) FROM llc_stage s
            WHERE NOT EXISTS (SELECT 1 FROM llc_norm n
                              WHERE n.stage_no = s.stage_no AND n.layer = 'special')
        """).fetchone()[0]
        check(gaps == 0, "every LLC stage carries its special-law articles")
        check(con.execute("""
                  SELECT count(*) FROM llc_norm WHERE layer = 'special' AND doc_id <> -8151376
              """).fetchone()[0] == 0,
              "the LLC skeleton is built on the current law, not the repealed one")
        cur_status = con.execute(
            "SELECT derived_status FROM v_act_currency WHERE doc_id = -22525").fetchone()[0]
        check(cur_status == "superseded",
              "the 2001 LLC Law is detected as repealed by the 2026 Law")

        # n_normative added 2026-12-16 (Data currency rotation): of an
        # implementing act's n_hits, how many are evidence_kind='normative'
        # (found in the act's own article_text) rather than only
        # 'editorial' (LexUZ's own cross_references apparatus). Sanity
        # bounds so a future build_llc.py regression (e.g. a join fanning
        # out n_normative past n_hits, or back to NULL) fails loudly
        # instead of silently mis-rendering app_llc.py's 📎 badge.
        bad_bounds = con.execute("""
            SELECT count(*) FROM llc_implementing_act
            WHERE n_normative IS NULL OR n_normative < 0 OR n_normative > n_hits
        """).fetchone()[0]
        check(bad_bounds == 0,
              "every llc_implementing_act.n_normative is a real count between "
              "0 and n_hits inclusive")
        names_llc_law_mismatch = con.execute("""
            SELECT count(*) FROM llc_implementing_act
            WHERE route = 'names_llc_law' AND n_normative <> n_hits
        """).fetchone()[0]
        check(names_llc_law_mismatch == 0,
              "every names_llc_law implementing act is fully normative "
              "(route (b) only ever scans article_text, never cross_references)")
        n_ed_only = con.execute("""
            SELECT count(*) FROM llc_implementing_act
            WHERE route = 'cites_cc_foundation' AND n_normative = 0
        """).fetchone()[0]
        log(f"  [INFO] {n_ed_only} of the cites_cc_foundation implementing acts are "
            f"backed only by LexUZ's editorial cross_references apparatus")

        # New, 2027-01-01 (Data currency rotation): app_llc.py's own
        # DOC_GENERAL-equivalent sweep -- the unclaimed angle the 2026-12-29
        # app_hierarchy.py sweep flagged in Backlog ("nobody has swept
        # app_llc.py the same way"). app_llc.py's scope mechanism is the
        # llc_norm foundation mapping plus the same CC_GENERAL_PART doc_id.
        # Catalogued every CC_GENERAL_PART-touching signal in the file:
        # page_skeleton/page_norm's v_article_currency/article_amendment
        # lookups are both explicitly `WHERE doc_id = ?` scoped (27
        # foundation articles -- a real, non-dormant population, checked
        # directly below); v_llc_realization and llc_implementing_act's
        # cites_cc_foundation route are both scoped to CC_GENERAL_PART
        # inside the SQL itself (a WHERE clause / the view definition), so
        # neither can ever show an out-of-scope row by construction. Found
        # exactly one unscoped shape -- the same risk class as
        # app_hierarchy.py's already-guarded "Dangling references" block
        # (see the DOC_GENERAL-scope sweep check below): page_currency's
        # "Company-form articles the Code no longer has" panel, and
        # build_llc.py's own identical diagnostic, both query `link_edge
        # WHERE dst_dangling AND evidence_kind = 'normative' AND
        # dst_article_number IN REPEALED_COMPANY_ARTICLES` with NO
        # dst_doc_id filter at all -- any OTHER act with 63+ articles also
        # has its own "article 63", so a future dangling normative match on
        # one of these six numbers against a different act would be
        # silently presented here as a repealed Civil Code company-form
        # article. Measured directly against the live DB: all 6 such
        # matches today (2 each for arts 70/72, 1 each for 65/66, 0 for
        # 63/71) sit at CC_GENERAL_PART; 0 elsewhere -- correct only because
        # of what the data happens to contain, the same finding the 2026-
        # 12-29 sweep made for app_hierarchy.py's own unscoped query, one
        # app over. No code fix (the panel is accurate today); shipped as a
        # permanent guard instead of left unguarded like the app_hierarchy.py
        # case was before that sweep.
        art_llc_scoped = con.execute("""
            SELECT count(*) FROM article_amendment am
            WHERE am.doc_id = ?
              AND coalesce(am.target_article_number, am.host_article_number) IN (
                  SELECT DISTINCT article_number FROM llc_norm WHERE layer = 'foundation')
        """, [CC_GENERAL_PART]).fetchone()[0]
        check(art_llc_scoped > 0,
              "app_llc.py's article_amendment lookup, scoped to the LLC's "
              "own foundation articles (not just any CC_GENERAL_PART row), "
              "has a real, non-dormant population", f"{art_llc_scoped} rows")
        llc_realization_total = con.execute(
            "SELECT count(*) FROM v_llc_realization").fetchone()[0]
        check(llc_realization_total > 0,
              "v_llc_realization has a real, non-dormant population",
              f"{llc_realization_total} rows")
        # Same 6-article list as build_llc.py's own REPEALED_COMPANY_ARTICLES
        # (named identically so check_fstring_interp.py's existing
        # IRREDUCIBLE entry for that exact expression covers this call too,
        # rather than adding a near-duplicate entry for a renamed copy).
        REPEALED_COMPANY_ARTICLES = ["63", "65", "66", "70", "71", "72"]
        company_dangling_offscope = con.execute(f"""
            SELECT count(*) FROM link_edge
            WHERE dst_dangling AND evidence_kind = 'normative'
              AND dst_article_number IN ({','.join('?' * len(REPEALED_COMPANY_ARTICLES))})
              AND dst_doc_id <> ?
        """, REPEALED_COMPANY_ARTICLES + [CC_GENERAL_PART]).fetchone()[0]
        check(company_dangling_offscope == 0,
              "app_llc.py's unscoped 'Company-form articles' dangling query "
              "has no out-of-CC_GENERAL_PART match to silently mislabel as "
              "a repealed Civil Code article",
              f"{company_dangling_offscope} dangling edge(s) outside "
              "CC_GENERAL_PART among the 6 repealed-company-article numbers")
        log(f"  [INFO] app_llc.py CC_GENERAL_PART-scope sweep: "
            f"article_amendment {art_llc_scoped} LLC-foundation-scoped rows, "
            f"v_llc_realization {llc_realization_total} live rows, "
            "company-form dangling matches 0 out-of-scope (of 6 total) -- "
            "no dormant/misscoped signal found in app_llc.py")

        # General-Part-wide analogue added 2026-12-19 (Data currency rotation):
        # app_hierarchy.py's realization pyramid now computes the identical
        # per-act n_normative/n aggregate live from v_realization (not a
        # stored column -- there's no build_llc.py-style GROUP BY to regress),
        # so the guard re-derives that exact aggregate shape itself and bounds
        # it, mirroring the llc_implementing_act bound check above rather than
        # trusting the UI query never to fan out silently.
        gp_bad_bounds = con.execute("""
            WITH per_act AS (
                SELECT r.src_doc_id,
                       count(DISTINCT r.edge_id) AS n,
                       count(DISTINCT r.edge_id)
                           FILTER (WHERE r.evidence_kind = 'normative') AS n_normative
                FROM v_realization r WHERE r.hierarchy_rel = 'below'
                GROUP BY 1
            )
            SELECT count(*) FROM per_act
            WHERE n_normative IS NULL OR n_normative < 0 OR n_normative > n
        """).fetchone()[0]
        check(gp_bad_bounds == 0,
              "every General Part realizing act's live normative/total citation "
              "count (app_hierarchy.py's realization pyramid) is a real count "
              "between 0 and its total inclusive")
        # Measured this session: is the LLC slice's 81.3%-vs-51.4% editorial-
        # only skew toward superseded acts an LLC-slice-specific artifact, or
        # does it hold corpus-wide? It holds, more sharply: 111/278 (39.9%)
        # General Part realizing acts are editorial-only overall, but 29/39
        # (74.4%) among superseded ones vs. 82/239 (34.3%) among still-current
        # ones -- confirmed not noise via a 200,000-draw permutation test
        # (p < 0.00001 that 29+/39 editorial-only arises by chance under the
        # pooled rate). Kept as [INFO], not a frozen check, same precedent as
        # the LLC 50/88 figure above -- a future corpus update legitimately
        # changing these counts is not itself a bug.
        gp_sup, gp_sup_ed, gp_cur, gp_cur_ed = con.execute("""
            WITH per_act AS (
                SELECT r.src_doc_id, c.derived_status,
                       count(DISTINCT r.edge_id)
                           FILTER (WHERE r.evidence_kind = 'normative') AS n_normative
                FROM v_realization r
                LEFT JOIN v_act_currency c ON c.doc_id = r.src_doc_id
                WHERE r.hierarchy_rel = 'below'
                GROUP BY 1, 2
            )
            SELECT count(*) FILTER (WHERE derived_status = 'superseded'),
                   count(*) FILTER (WHERE derived_status = 'superseded' AND n_normative = 0),
                   count(*) FILTER (WHERE derived_status IS DISTINCT FROM 'superseded'),
                   count(*) FILTER (WHERE derived_status IS DISTINCT FROM 'superseded'
                                     AND n_normative = 0)
            FROM per_act
        """).fetchone()
        log(f"  [INFO] General Part realizing acts, editorial-only (n_normative=0) rate: "
            f"{gp_sup_ed}/{gp_sup} ({100*gp_sup_ed/gp_sup:.1f}%) superseded vs. "
            f"{gp_cur_ed}/{gp_cur} ({100*gp_cur_ed/gp_cur:.1f}%) still-current")

        # Struct-node (chapter/section-level) analogue added 2026-12-23 (Data
        # currency rotation): v_realization_struct's underlying link_edge rows
        # always carried evidence_kind, but the view never exposed it, so
        # app_hierarchy.py's "Citations to this article's chapter/section as a
        # whole" section had no editorial-vs-normative split at all -- a coarser
        # grain than v_realization (attaches to a struct_node, not a norm_id),
        # left out of the 2026-12-19 measurement above on purpose. Same two-part
        # precedent as that one: bound the live per-act aggregate the fixed
        # app_hierarchy.py query now computes, and log (not freeze) the skew.
        struct_bad_bounds = con.execute("""
            WITH per_act AS (
                SELECT src_doc_id, kind, label_en,
                       count(*) AS n,
                       count(*) FILTER (WHERE evidence_kind = 'normative') AS n_normative
                FROM v_realization_struct
                GROUP BY 1, 2, 3
            )
            SELECT count(*) FROM per_act
            WHERE n_normative IS NULL OR n_normative < 0 OR n_normative > n
        """).fetchone()[0]
        check(struct_bad_bounds == 0,
              "every chapter/section-level realizing act's live normative/total "
              "citation count (app_hierarchy.py's struct-level section) is a "
              "real count between 0 and its total inclusive")
        st_sup, st_sup_ed, st_cur, st_cur_ed = con.execute("""
            WITH per_act AS (
                SELECT e.src_doc_id, c.derived_status,
                       count(*) FILTER (WHERE e.evidence_kind = 'normative') AS n_normative
                FROM link_edge e
                LEFT JOIN v_act_currency c ON c.doc_id = e.src_doc_id
                WHERE e.dst_struct_node_id IS NOT NULL
                GROUP BY 1, 2
            )
            SELECT count(*) FILTER (WHERE derived_status = 'superseded'),
                   count(*) FILTER (WHERE derived_status = 'superseded' AND n_normative = 0),
                   count(*) FILTER (WHERE derived_status IS DISTINCT FROM 'superseded'),
                   count(*) FILTER (WHERE derived_status IS DISTINCT FROM 'superseded'
                                     AND n_normative = 0)
            FROM per_act
        """).fetchone()
        log(f"  [INFO] Struct-node (chapter/section) realizing acts, "
            f"editorial-only (n_normative=0) rate: "
            f"{st_sup_ed}/{st_sup} ({100*st_sup_ed/st_sup:.1f}%) superseded vs. "
            f"{st_cur_ed}/{st_cur} ({100*st_cur_ed/st_cur:.1f}%) still-current")

        # v_qism_void_citation analogue added 2026-12-26 (Data currency
        # rotation): the qism-specific removed/voided-locator signal
        # (build_links.py's console-only print since 2026-10-28) is the one
        # evidence-kind grain on this list that had never had either half of
        # the two-part treatment the other three grains (LLC 2026-12-16,
        # General Part 2026-12-19, struct-node above) got -- no bound check
        # here, and app_hierarchy.py's own qism-citation block (added
        # 2026-11-05, predating all three editorial-vs-normative findings)
        # silently hardcoded `WHERE evidence_kind = 'normative'` into its
        # query rather than disclosing what that filter excludes, the same
        # unstated-exclusion shape the other three grains were found with
        # before their own fixes. Population is tiny (3 edges corpus-wide:
        # 2 normative, 1 editorial, confirmed directly against the live
        # view), too small for a superseded-vs-current permutation test to
        # say anything -- so only the bound check and the raw [INFO] count
        # are shipped here, not a skew measurement.
        qvc_total, qvc_normative = con.execute("""
            SELECT count(*), count(*) FILTER (WHERE evidence_kind = 'normative')
            FROM v_qism_void_citation
        """).fetchone()
        check(qvc_normative is not None and 0 <= qvc_normative <= qvc_total,
              "v_qism_void_citation's live normative count is a real count "
              "between 0 and its total inclusive")
        log(f"  [INFO] v_qism_void_citation: {qvc_normative}/{qvc_total} "
            "qism-specific void citations are normative (the citing act's "
            "own text), not only LexUZ's editorial cross-reference apparatus")

        # Full app_hierarchy.py DOC_GENERAL-scope sweep, 2026-12-29 (Data
        # currency rotation): the 2026-12-26 entry's own queued lead --
        # "has anyone measured how many OTHER app_hierarchy.py features
        # silently assume DOC_GENERAL scope the way v_qism_void_citation
        # did." Swept every corpus-wide signal the file filters down to
        # DOC_GENERAL (directly, or by consuming it unfiltered and relying
        # on the real data happening to sit inside scope) and measured each
        # one's real in-scope population directly against the live DB
        # rather than reasoning about the SQL alone. Two shapes found, both
        # healthy today but neither previously guarded:
        # (1) article_amendment (page_article's "Legislative history"/"Full
        #     amendment history" blocks, both filtered `WHERE doc_id =
        #     DOC_GENERAL`): 297/612 rows (48.5%) are in-scope -- a real,
        #     substantial population, not dormant like qism_void_citation's
        #     0/3. v_realization (the realization pyramid) is filtered to
        #     DOC_GENERAL inside the VIEW definition itself (`WHERE
        #     e.dst_doc_id = -111189`), so it can never show out-of-scope
        #     rows by construction -- 6340 live rows, also not dormant.
        # (2) page_health's "Dangling references" block is the one query in
        #     this file with NO doc_id filter at all on a corpus-wide table
        #     (`link_edge WHERE dst_dangling`) -- the opposite risk
        #     direction from (1): if a future corpus update ever produced a
        #     dangling match against the Special Part (dst_doc_id=
        #     DOC_SPECIAL), this "General Part" page would silently start
        #     showing it with no disclosure that it isn't a General Part
        #     finding -- the same unstated-scope shape as the already-fixed
        #     bug, just misrendering the other way (showing out-of-scope
        #     data) instead of hiding in-scope data. Measured: all 24 live
        #     dangling edges (7 normative, 17 editorial) sit at
        #     DOC_GENERAL; 0 at DOC_SPECIAL. Correct today only because of
        #     what the data happens to contain, not because the query says
        #     so. No code fix needed for either shape -- both are genuinely
        #     healthy, not dormant/misscoped -- so this ships as a pure
        #     measurement + permanent guard, the same precedent as the
        #     2026-12-21/-24 modda/boʻlim negative results.
        amend_general = con.execute(
            "SELECT count(*) FROM article_amendment WHERE doc_id = ?",
            [cx_.DOC_GENERAL]).fetchone()[0]
        check(amend_general > 0,
              "article_amendment has a real, non-dormant General Part "
              "population", f"{amend_general} rows")
        v_realization_total = con.execute(
            "SELECT count(*) FROM v_realization").fetchone()[0]
        check(v_realization_total > 0,
              "v_realization has a real, non-dormant population",
              f"{v_realization_total} rows")
        dangling_offscope = con.execute("""
            SELECT count(*) FROM link_edge WHERE dst_dangling AND dst_doc_id <> ?
        """, [cx_.DOC_GENERAL]).fetchone()[0]
        check(dangling_offscope == 0,
              "page_health's unscoped 'Dangling references' query has no "
              "out-of-General-Part match to silently misrender as a "
              "General Part finding",
              f"{dangling_offscope} dangling edge(s) outside DOC_GENERAL")
        log(f"  [INFO] app_hierarchy.py DOC_GENERAL-scope sweep: "
            f"article_amendment {amend_general}/612 in-scope, "
            f"v_realization {v_realization_total} live rows, "
            "dangling edges 0 out-of-scope (of 24 total) -- "
            "v_qism_void_citation remains the only dormant signal found")

        # Found 2027-01-02 (Cleanup rotation), while batching
        # app_hierarchy.py's page_realization per-act evidence query into
        # one call: NEITHER that page's own tier-scoped acts query, nor its
        # per-act evidence query, nor app_llc.py's page_norm realization
        # query, had a tiebreaker that uniquely determines row order -- so
        # a group of rows tied on every stated ORDER BY key could render in
        # a DIFFERENT order across two loads of the exact same page with NO
        # data change at all (DuckDB makes no row-order guarantee among
        # ties, and this corpus has plenty: same confidence+evidence_kind
        # citations, same count+date acts). Measured empirically by
        # re-running each UNMODIFIED query several times in one process:
        # app_hierarchy.py's tier-3 acts for Civil Code art. 53 (43 acts,
        # several 3-way ties on count+date) reordered across reruns;
        # app_llc.py's page_norm realization rows reordered for 24/27 LLC
        # foundation articles (src_doc_id alone wasn't enough for 13/27 of
        # those -- several acts cite the same CC article via more than one
        # evidence row that also ties on doc_id). Fixed by adding a final
        # `edge_id` (unique per citation; `r.src_doc_id` for the acts-level
        # query, which has no edge_id in scope) tiebreaker to each of the
        # three ORDER BY clauses. Re-run here on the same worst cases found
        # above, asserting repeated executions now agree byte-for-byte --
        # this is what would have caught either bug before it shipped, and
        # what catches a regression if a future edit drops the tiebreaker.
        acts_tier3_runs = [tuple(con.execute("""
            SELECT r.src_doc_id, r.src_doc_title, r.src_doc_date, r.src_url,
                   max(r.src_version_date) AS version_date,
                   count(DISTINCT r.edge_id) AS n,
                   count(DISTINCT r.edge_id) FILTER (WHERE r.evidence_kind = 'normative')
                                                       AS n_normative,
                   max(r.hierarchy_rel) AS rel,
                   c.derived_status, c.repealed_by_title,
                   p.n_voided, p.locators, p.last_voided_on, p.last_voided_by_title
            FROM v_realization r
            LEFT JOIN v_act_currency c ON c.doc_id = r.src_doc_id
            LEFT JOIN v_act_partial_repeal p ON p.doc_id = r.src_doc_id
            WHERE r.norm_id = ? AND r.src_tier = 3
                  AND r.hierarchy_rel = ANY(?)
            GROUP BY 1, 2, 3, 4, 9, 10, 11, 12, 13, 14
            ORDER BY (c.derived_status = 'superseded'), n DESC, r.src_doc_date, r.src_doc_id
        """, [f"{cx_.DOC_GENERAL}-a53", ['above', 'below', 'same', 'self', 'unknown']]
                ).fetchall()) for _ in range(5)]
        check(len(set(acts_tier3_runs)) == 1,
              "app_hierarchy.py's page_realization acts query (CC art. 53, "
              "tier 3) returns the same act order on every run",
              f"{len(set(acts_tier3_runs))} distinct order(s) across 5 runs")

        # The batched evidence query itself -- what first surfaced this
        # whole finding. The Code's own 19 self-citations to art. 150, all
        # tied at confidence 0.8, came back in a DIFFERENT order from a
        # single-doc_id-scoped query (`src_doc_id = ?`) than from the
        # batched, multi-doc_id version of the exact same 19 rows (`IN
        # (SELECT * FROM UNNEST(?))`, the real shape app_hierarchy.py's
        # batched query runs) -- two differently-shaped but logically
        # equivalent queries, each internally self-consistent across
        # reruns on its own, disagreeing with EACH OTHER because DuckDB
        # picks a different (unspecified) tie order per query shape. A
        # same-query repeated-rerun check would NOT have caught this (both
        # shapes are individually stable) -- only comparing the two
        # shapes against each other does, so that's what this check does,
        # proven below by mutation test to actually fail without the fix.
        single_doc = con.execute("""
            SELECT evidence_clean, confidence, evidence_kind, src_prov_number
            FROM v_realization
            WHERE norm_id = ? AND src_doc_id = ? AND hierarchy_rel = ANY(?)
            ORDER BY (evidence_kind <> 'normative'), confidence DESC, edge_id
        """, [f"{cx_.DOC_GENERAL}-a150", cx_.DOC_GENERAL,
              ['above', 'below', 'same', 'self', 'unknown']]).fetchall()
        batched_doc = con.execute("""
            SELECT evidence_clean, confidence, evidence_kind, src_prov_number
            FROM v_realization
            WHERE norm_id = ? AND src_doc_id IN (SELECT * FROM UNNEST(?))
                  AND hierarchy_rel = ANY(?)
            ORDER BY (evidence_kind <> 'normative'), confidence DESC, edge_id
        """, [f"{cx_.DOC_GENERAL}-a150", [cx_.DOC_GENERAL],
              ['above', 'below', 'same', 'self', 'unknown']]).fetchall()
        check(single_doc == batched_doc,
              "app_hierarchy.py's page_realization evidence query (CC "
              "art. 150's 19 tied self-citations) returns the same row "
              "order whether scoped to one doc_id or batched across "
              "several",
              "" if single_doc == batched_doc
              else f"{len(single_doc)} vs {len(batched_doc)} rows, "
                   "same set but different order" if set(single_doc) == set(batched_doc)
                   else "different row sets")

        llc_norm_runs = [tuple(con.execute("""
            SELECT DISTINCT src_doc_id, src_tier, evidence_kind, confidence, edge_id
            FROM v_llc_realization WHERE cc_article = '49'
            ORDER BY (derived_status = 'superseded'), src_tier,
                     (evidence_kind <> 'normative'), confidence DESC, edge_id
        """).fetchall()) for _ in range(5)]
        check(len(set(llc_norm_runs)) == 1,
              "app_llc.py's page_norm realization query (LLC foundation "
              "art. 49) returns the same row order on every run",
              f"{len(set(llc_norm_runs))} distinct order(s) across 5 runs")

        # The same audit also found app_llc.py's page_currency "Superseded
        # acts still feeding the realization graph" table unstable -- and
        # more consequentially than the two above, since it has a `LIMIT
        # 15`: a tie on `count(*)` at the boundary means a DIFFERENT set of
        # 15 acts can appear across reruns, not just a different order.
        dead_acts_runs = [tuple(con.execute("""
            SELECT a.doc_title, a.doc_date, count(*) AS edges
            FROM link_edge e JOIN act a ON a.doc_id = e.src_doc_id
            JOIN v_act_currency c ON c.doc_id = e.src_doc_id
            WHERE c.derived_status = 'superseded' AND e.hierarchy_rel = 'below'
            GROUP BY 1, 2 ORDER BY 3 DESC, max(a.doc_id) LIMIT 15
        """).fetchall()) for _ in range(5)]
        check(len(set(dead_acts_runs)) == 1,
              "app_llc.py's page_currency 'superseded acts' table (LIMIT "
              "15) shows the same 15 acts, in the same order, on every run",
              f"{len(set(dead_acts_runs))} distinct result(s) across 5 runs")

        # Fourth and last instance found in today's sweep: app_hierarchy.py's
        # page_health "most-realized articles" table (also LIMIT-bounded).
        # The 10-article SET is stable today (no tie sits across the
        # position-10/11 boundary), but two pairs tied on realizing_acts
        # (articles 54/56 at 23, 116/327 at 19) swapped relative order
        # across reruns before the fix.
        top_articles_runs = [tuple(con.execute("""
            SELECT n.article_number,
                   count(DISTINCT e.src_doc_id) AS realizing_acts
            FROM link_edge e JOIN norm_unit n ON n.norm_id = e.dst_norm_id
            WHERE e.hierarchy_rel = 'below'
            GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 10
        """).fetchall()) for _ in range(5)]
        check(len(set(top_articles_runs)) == 1,
              "app_hierarchy.py's page_health 'most-realized articles' "
              "table (LIMIT 10) shows the same 10 articles, in the same "
              "order, on every run",
              f"{len(set(top_articles_runs))} distinct result(s) across 5 runs")

    # ---------------------------------------------------------------- report
    log("\nreconciliation detail (articles needing a human decision):")
    for kind, key, detail in con.execute("""
        SELECT kind, article_key, detail FROM en_transfer_report
        WHERE run_id = ? AND kind NOT IN ('review_superscript') ORDER BY kind, article_key
    """, [run_id]).fetchall():
        log(f"  {kind:<22} art {key:<6} {detail}")

    log("")
    for w in warnings:
        log(f"WARNING: {w}")
    if failures:
        log(f"\nVERIFICATION FAILED — {len(failures)} check(s):")
        for f in failures:
            log(f"  - {f}")
        return 1
    log("VERIFICATION PASSED — all checks green.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
