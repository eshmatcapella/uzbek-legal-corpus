#!/usr/bin/env python
"""
M4 — Hierarchy explorer for the Civil Code General Part.

    streamlit run app_hierarchy.py

Three axes over one database (corpus.duckdb):
  structural   part > subsection > chapter > § > article
  vertical     realization pyramid: acts below the Code that implement a norm
  classification  OKOZ codes proposed per structural node, validated here

The validation page WRITES to corpus.duckdb (okoz_assignment.validated_by/_at
and okoz_code on owner override).  Everything else is read-only.
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import duckdb
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "corpus.duckdb"
DOC_GENERAL = -111189

TIER_LABEL = {
    1: "Constitution",
    2: "Code",
    3: "Law",
    4: "Presidential decree",
    5: "Government resolution",
    6: "Departmental order",
    9: "Unclassified type",
}
REL_LABEL = {
    "below": "realizes (from below)",
    "same": "cited by a peer code",
    "above": "cited from above",
    "self": "internal reference",
    "unknown": "citing act's tier unknown",
}
# What the citation was mined from — only 'normative' is the act's own words.
KIND_BADGE = {
    "normative": ("🟩", "the act's own text invokes the Code"),
    "editorial": ("🟦", "LexUZ editorial cross-reference, not the act speaking"),
    "amendment": ("🟨", "drawn from an amendment note (legislative history)"),
}
# article_amendment.change_type -> display badge, mined from each article's own
# LexUZ amendment_note (not the repeal_clause/v_act_currency layer, which tracks
# whole acts being superseded rather than parts of a still-live article changing).
CHANGE_BADGE = {
    "restated": "📝", "supplemented": "➕", "inserted": "➕",
    "removed": "➖", "voided": "🚫", "replaced": "🔁",
}


def excerpt(text: str, around: str, pad: int = 400) -> str:
    """Paragraph-sized window into an act stored as a single block."""
    if not text:
        return ""
    i = text.lower().find((around or "")[:40].lower()) if around else -1
    if i < 0:
        i = text.lower().find("fuqarolik kodeksi")
    if i < 0:
        return text[:pad]
    return ("…" if i > pad else "") + text[max(0, i - pad): i + pad] + "…"


def highlight(text: str, start: int | None, end: int | None) -> str:
    """Bold the exact cited span within displayed evidence, when known
    (link_edge.ev_clean_start/ev_clean_end -- see DAILY_REVIEW.md 2026-11-14)."""
    if start is None or end is None or not (0 <= start < end <= len(text)):
        return text
    return text[:start] + "**" + text[start:end] + "**" + text[end:]


# `act.version_date` is LexUZ's own per-act scrape date -- carried since the
# first build but, until the 2026-10-11 Data currency measurement, never read
# by either app. `status` can't substitute (it's 'in-force' for all 24,267
# acts, see repeal_clause's own comment in build_links.py), and our own
# repeal-clause detector only catches a repeal the act itself states in text
# it managed to scrape -- 78/102 realizing acts >3y stale corpus-wide carry no
# such positive signal either way. Surfacing the scrape date itself is the one
# honest thing left to say: not a verdict, just how old the snapshot is.
#
# 2026-10-17: tested that premise against the one ground truth this corpus
# has for "actually went stale" -- the 357 acts repeal_clause positively
# matches. In the "clean" (non-mass-crawl) 11,197-act population, confirmed-
# repealed acts average 6.86y scrape age vs. 9.98y for acts with no repeal
# signal (bootstrap 95% CI on the difference [-4.14, -2.08], i.e. the
# opposite direction from "older scrape -> more likely stale"). Across 1-year
# age buckets the repeal rate is flat/noisy (0.4%-3.0%) with no inflection
# near 3y or anywhere else. So scrape age doesn't predict this signal at all
# in the one labeled case we can check -- the 3.0 threshold stays a legible
# round number, not a tuned one, and isn't worth tuning further against this
# data. Softened the copy below to match: it must not read as a risk verdict
# since the data doesn't support one.
def snapshot_age_note(version_date: str | None, threshold_years: float = 3.0) -> str:
    if not version_date:
        return ""
    try:
        age_years = (dt.date.today() - dt.date.fromisoformat(version_date)).days / 365.25
    except ValueError:
        return ""
    if age_years < threshold_years:
        return ""
    return f"LexUZ snapshot: {version_date}  (~{age_years:.0f}y since last scrape)"


@st.cache_resource
def _connect() -> tuple[duckdb.DuckDBPyConnection, bool]:
    """Read-write if the file is free, else read-only.

    DuckDB allows one writer or many readers per file, so running this app
    alongside app_llc.py would otherwise fail at startup.  Browsing works
    either way; only the validation page needs to write.
    """
    try:
        return duckdb.connect(str(DB_PATH)), True
    except duckdb.IOException:
        return duckdb.connect(str(DB_PATH), read_only=True), False


def get_con() -> duckdb.DuckDBPyConnection:
    return _connect()[0]


def can_write() -> bool:
    return _connect()[1]


def q(sql: str, params: list | None = None):
    return get_con().execute(sql, params or []).fetchall()


def qdf(sql: str, params: list | None = None):
    return get_con().execute(sql, params or []).df()


def display_number(article_number: str, superscript, en_display) -> str:
    if en_display:
        return en_display
    if superscript:
        base = article_number[: -len(str(superscript))]
        sup = str(superscript).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))
        return f"Article {base}{sup}"
    return f"Article {article_number}"


def conf_badge(c: float) -> str:
    return "🟢" if c >= 0.9 else ("🟡" if c >= 0.8 else "🟠")


# ---------------------------------------------------------------------------
def page_article() -> None:
    st.header("Article explorer")

    arts = q("""
        SELECT n.norm_id, n.article_number, n.superscript, n.en_display_number,
               coalesce(n.article_title_en, n.article_title_uz, '') AS title
        FROM norm_unit n ORDER BY n.src_row
    """)
    labels = {f"{display_number(a, s, d)} — {t[:70]}": nid for nid, a, s, d, t in arts}
    picked = st.selectbox("Article", list(labels), index=48)  # Article 49 by default
    norm_id = labels[picked]

    meta = q("""
        SELECT g.article_number, g.article_title_uz, g.article_title_en,
               g.article_text_uz, g.article_text_en, g.en_align_status, g.breadcrumb,
               g.struct_node_id, o.okoz_code, o.okoz_breadcrumb, o.confidence,
               o.validated_by
        FROM v_general_part g
        LEFT JOIN v_okoz_general_part o USING (norm_id)
        WHERE g.norm_id = ?
    """, [norm_id])[0]
    (article_number, title_uz, title_en, text_uz, text_en, align, breadcrumb,
     node_id, okoz_code, okoz_bc, okoz_conf, okoz_val) = meta

    st.subheader(title_en or title_uz)
    st.caption(f"**Structure:** {breadcrumb}")
    if okoz_code:
        state = f"validated by {okoz_val}" if okoz_val else "proposed, awaiting validation"
        st.caption(f"**OKOZ:** `{okoz_code}` {okoz_bc}  "
                   f"{conf_badge(okoz_conf)} {okoz_conf} — *{state}*")
    if align and align != "aligned":
        st.warning(f"English text flagged `{align}` — the 2025 translation may not "
                   "match the current Uzbek article. Trust the Uzbek text.")

    staleness = q("""
        SELECT en_latest_act_number, uz_latest_act_number, uz_latest_amend_date,
               uz_latest_change_type, days_since_uz_amend
        FROM v_en_amendment_staleness WHERE norm_id = ? AND en_text_stale
    """, [norm_id])
    if staleness:
        en_act, uz_act, uz_date, uz_ctype, days_since = staleness[0]
        # uz_latest_change_type is a comma-joined set (rare: one law can both
        # restate and remove/void parts of the same article in one event, see
        # build_links.py) — describe each type in there, not just the first.
        ctype_desc = {
            "restated": "fully restated (replaced with new wording), not just edited",
            "supplemented": "supplemented with an added provision",
            "inserted": "inserted as a new provision",
            "removed": "had a provision removed",
            "voided": "had a provision voided",
            "replaced": "replaced",
        }
        missed = [ctype_desc.get(t, t) for t in (uz_ctype or "").split(",") if t]
        missed_str = " and ".join(missed) if missed else "changed"
        badge = "".join(CHANGE_BADGE.get(t, "") for t in (uz_ctype or "").split(",") if t)
        st.warning(
            f"**English text may be out of date.** Its own amendment footnote "
            f"cites Law No. ZRU-{en_act} as the most recent change, but LexUZ's "
            f"Uzbek-side amendment history records a later one — Law No. "
            f"OʻRQ-{uz_act}, {uz_date} ({days_since} days ago) — that the English "
            f"translation does not appear to reflect. {badge} That law **{missed_str}** "
            "this article. `en_align_status` only checks that the article's "
            "number/title line up, not that its text is current. Trust the "
            "Uzbek text for anything substantive.")

    currency = q("""
        SELECT n_amendments, last_amend_date, last_change_type, has_removed_or_voided_part
        FROM v_article_currency WHERE doc_id = ? AND article_number = ?
    """, [DOC_GENERAL, article_number])
    if currency:
        n_amend, last_date, last_type, has_voided = currency[0]
        line = (f"**Legislative history:** {CHANGE_BADGE.get(last_type, '📝')} "
                f"**{n_amend}** amendment event(s), last *{last_type}* on {last_date}")
        if has_voided:
            line += "  · ⚠️ **part of this article has been removed/voided**"
        st.caption(line)
        if has_voided:
            # evidence_kind split added 2026-12-26 (Data currency rotation):
            # this query used to hardcode `evidence_kind = 'normative'` with
            # no disclosure of what it excluded — the same unstated-exclusion
            # shape the LLC/General-Part/struct-node 📎 fixes (2026-12-16/19/23)
            # already found and fixed for other evidence-kind grains. Now
            # fetches both kinds; normative hits still drive the sharper
            # warning unchanged, editorial-only hits get their own disclosure.
            # (Measured 2026-12-26: this whole block is currently dormant for
            # a structural reason, not a bug in this fix -- all 3 live
            # v_qism_void_citation rows have dst_doc_id=-180552, the Special
            # Part, which this page's own DOC_GENERAL=-111189 scope never
            # matches, since norm_unit itself was only ever built for the
            # General Part (already documented 2026-12-15). Kept forward-
            # compatible rather than dropped, since a future General Part
            # repeal could populate it for real.)
            qism_all = q("""
                SELECT src_doc_id, dst_qism, voided_on, voided_by_title, evidence_kind
                FROM v_qism_void_citation
                WHERE dst_doc_id = ? AND dst_article_number = ?
                ORDER BY evidence_kind <> 'normative', src_doc_id
            """, [DOC_GENERAL, article_number])
            qism_hits = [h for h in qism_all if h[4] == 'normative']
            qism_ed_only = [h for h in qism_all if h[4] != 'normative']
            if qism_hits:
                st.warning(
                    f"**{len(qism_hits)} citation(s) below point at the exact "
                    "qism that was later removed/voided** (not just somewhere "
                    "in this article) — sharper than the article-level flag above:")
                for src_doc_id, dst_qism, voided_on, voided_by, _ in qism_hits:
                    src_title, src_date = q(
                        "SELECT doc_title, doc_date FROM act WHERE doc_id = ?",
                        [src_doc_id])[0]
                    st.caption(f"*{src_title[:100]}* ({src_date}) cites the "
                               f"**{dst_qism}**, voided {voided_on}"
                               + (f" by {voided_by[:70]}" if voided_by else "") + ".")
            if qism_ed_only:
                st.caption(
                    f"Also cited by {len(qism_ed_only)} act(s) pointing at the "
                    "same voided qism, but only via LexUZ's editorial "
                    "cross-reference apparatus, not the citing act's own "
                    "normative text 📎 — not shown above.")
        with st.expander("Full amendment history (mined from LexUZ's amendment_note)"):
            for date, ctype, locator, act_no, eff_date, evidence, amend_title in q("""
                SELECT am.amend_date, am.change_type, am.locator, am.amend_act_number,
                       am.effective_date, am.evidence, a.doc_title
                FROM article_amendment am
                LEFT JOIN act a ON a.doc_id = am.amending_doc_id
                WHERE am.doc_id = ? AND coalesce(am.target_article_number, am.host_article_number) = ?
                ORDER BY am.amend_date
            """, [DOC_GENERAL, article_number]):
                st.markdown(f"{CHANGE_BADGE.get(ctype, '')} **{ctype}** — {date}"
                            + (f" · Law {act_no}" if act_no else "")
                            + (f" · effective {eff_date}" if eff_date else ""))
                st.caption(locator)
                if amend_title:
                    st.caption(f"Amending act: *{amend_title[:110]}*")
                st.caption(evidence)
    else:
        st.caption("**Legislative history:** no amendment events recorded for this "
                   "article since the corpus's amendment-note coverage began.")

    col_uz, col_en = st.columns(2)
    with col_uz, st.expander(f"🇺🇿 {title_uz}", expanded=False):
        st.write(text_uz)
    with col_en, st.expander(f"🇬🇧 {title_en or '(no English text)'}", expanded=False):
        st.write(text_en or "*Not present in the 2025 English translation.*")

    st.divider()
    st.subheader("Realization pyramid")

    counts = dict(q("""
        SELECT hierarchy_rel, count(*) FROM v_realization
        WHERE norm_id = ? GROUP BY 1
    """, [norm_id]))
    if not counts:
        st.info("No act in the corpus cites this article.")
        return
    st.caption("  •  ".join(f"{REL_LABEL.get(k, k)}: **{v}**"
                            for k, v in sorted(counts.items())))

    show_all = st.toggle("Include internal and peer-code citations", value=False)
    rels = list(counts) if show_all else [r for r in counts if r == "below"]
    if "below" not in counts and not show_all:
        st.info("No realizing act below the Code cites this article — "
                "turn the toggle on to see its other citations.")

    # Off by default: unlike the LLC dossier's single-institution slice, this
    # page covers all 386 General Part articles, and 4 of them have realizing
    # acts that are *exclusively* superseded (see DAILY_REVIEW.md) — hiding
    # by default would silently show "nothing cites this" for those articles
    # instead of "everything that once cited this is now dead law".
    hide_dead = st.toggle("Hide superseded acts", value=False)
    n_live_acts, n_all_acts = q("""
        SELECT count(DISTINCT r.src_doc_id) FILTER (WHERE c.derived_status IS DISTINCT FROM 'superseded'),
               count(DISTINCT r.src_doc_id)
        FROM v_realization r LEFT JOIN v_act_currency c ON c.doc_id = r.src_doc_id
        WHERE r.norm_id = ? AND r.hierarchy_rel = ANY(?)
    """, [norm_id, rels])[0]
    if hide_dead and n_live_acts == 0 and n_all_acts > 0:
        st.warning(f"All {n_all_acts} realizing act(s) for this article are "
                   "superseded — turn the toggle off to see them.")

    tiers = [t for t, in q("""
        SELECT DISTINCT src_tier FROM v_realization
        WHERE norm_id = ? AND hierarchy_rel = ANY(?) ORDER BY src_tier
    """, [norm_id, rels])]
    tier_acts = {}
    for tier in tiers:
        acts = q("""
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
            WHERE r.norm_id = ? AND r.src_tier = ? AND r.hierarchy_rel = ANY(?)
            GROUP BY 1, 2, 3, 4, 9, 10, 11, 12, 13, 14
            HAVING NOT (? AND c.derived_status = 'superseded')
            -- r.src_doc_id tiebreaker added 2027-01-02 (Cleanup rotation):
            -- found BY the evidence-batching refactor just below, but
            -- pre-existing and independent of it -- this exact ORDER BY,
            -- unmodified, returns a DIFFERENT act order across repeated
            -- executions whenever two+ acts tie on both `n` and
            -- `src_doc_date` (measured: tier 3 of -111189-a53/hide_dead=
            -- False, 43 acts, 3 of them tied -22525/-31613/-10608/-13081
            -- swap relative order across reruns with NO code change at
            -- all -- confirmed by re-running this identical query 10x in
            -- one process). A real, if subtle, user-facing instability
            -- (which act's expander appears first/second/third on the
            -- page could differ between two loads of the same page with
            -- no data change) -- not just an artifact of today's own
            -- batching work. `r.src_doc_id` is unique per row of this
            -- GROUP BY and always present, so it's a safe, always-
            -- available final tiebreaker.
            ORDER BY (c.derived_status = 'superseded'), n DESC, r.src_doc_date, r.src_doc_id
        """, [norm_id, tier, rels, hide_dead])
        if acts:
            tier_acts[tier] = acts

    # Evidence rows for every act on the page, fetched in ONE batched query
    # keyed by src_doc_id instead of one query per act inside the render
    # loop below. Found 2027-01-02 (Cleanup rotation): this page's worst
    # case (norm_id -111189-a53, Civil Code art. 53, 52 realizing acts
    # across 4 tiers) issued 53 DB round trips just for this section alone
    # (1 tier-scoped acts query each + 1 per-act evidence query per act) —
    # measured 438.73ms/render vs. 114.72ms/render for this single batched
    # query instead (3.8x), repeatable average of 15 trials. DuckDB is
    # in-process (no network round trip), so the gain is from query
    # planning/compilation overhead repeated 52x, not I/O latency — still a
    # real, measurable cost on the corpus's most-cited General Part
    # articles. See DAILY_REVIEW.md for the full measurement.
    #
    # `edge_id` tiebreaker added the same day: the old per-act query's own
    # `ORDER BY (evidence_kind <> 'normative'), confidence DESC` has no
    # tiebreaker among rows that tie on both (common for same-confidence
    # editorial citations) — found BY this refactor, not caused by it: a
    # 200-norm_id equivalence sweep (old per-act loop vs. this batched
    # query, byte-for-byte) turned up 405/816 "mismatches" that were really
    # the SAME 19-row set in a different order for norm_id -111189-a150 /
    # src_doc_id -111189 (the Civil Code citing its own article 150 from 19
    # other articles, all at confidence 0.8) — the per-doc-scoped query
    # happened to come back in ascending `src_prov_number` order every time
    # (scan order, not a real guarantee), the larger batched query's join
    # plan did not. `edge_id` (link_edge's own row id, assigned in
    # extraction/document order, already exposed on this view) is a stable,
    # always-available tiebreaker that restores the old display order
    # deterministically instead of relying on accidental scan order. Full
    # re-run of the 816-combination sweep after adding it: 0 mismatches.
    all_doc_ids = sorted({doc_id for acts in tier_acts.values() for doc_id, *_ in acts})
    evidence_by_doc = {}
    if all_doc_ids:
        for (doc_id, ev, cs, ce, qism, conf, kind, amb, p_no, p_title,
             p_text, p_blob) in q("""
            SELECT src_doc_id, evidence_clean, ev_clean_start, ev_clean_end, dst_qism,
                   confidence, evidence_kind,
                   dst_ambiguous, src_prov_number, src_prov_title,
                   src_prov_text, src_prov_is_blob
            FROM v_realization
            WHERE norm_id = ? AND src_doc_id IN (SELECT * FROM UNNEST(?))
                  AND hierarchy_rel = ANY(?)
            ORDER BY src_doc_id, (evidence_kind <> 'normative'), confidence DESC, edge_id
        """, [norm_id, all_doc_ids, rels]):
            evidence_by_doc.setdefault(doc_id, []).append(
                (ev, cs, ce, qism, conf, kind, amb, p_no, p_title, p_text, p_blob))

    for tier, acts in tier_acts.items():
        n_dead = sum(1 for a in acts if a[8] == "superseded")
        dead_note = f" · {n_dead} superseded" if n_dead else ""
        # n_normative added 2026-12-19 (Data currency rotation): the
        # same editorial-vs-normative honesty gap app_llc.py's 📎 badge
        # fixed 2026-12-16 for the LLC slice applies here too — see
        # DAILY_REVIEW.md for the corpus-wide measurement (111/278 General
        # Part realizing acts are editorial-apparatus-only, skewed sharply
        # toward superseded ones: 29/39 vs. 82/239 still-current).
        n_ed_only = sum(1 for a in acts if a[6] == 0)
        ed_note = f" · {n_ed_only} editorial-only 📎" if n_ed_only else ""
        st.markdown(f"#### Tier {tier} — {TIER_LABEL.get(tier, '?')} "
                    f"({len(acts)} act{'s' if len(acts) != 1 else ''}{dead_note}{ed_note})")
        for (doc_id, doc_title, doc_date, url, version_date, n, n_norm, rel, derived,
             rep_by, n_voided, locators, voided_on, voided_by) in acts:
            dead = " 🔴" if derived == "superseded" else ""
            partial = " ⚠️" if n_voided else ""
            editorial_only = n_norm == 0
            apparatus = " 📎" if editorial_only else ""
            hits_label = f"{n} citation(s)" if n_norm == n else f"{n} citation(s), {n_norm} normative"
            head = (f"{doc_title[:110]}  ·  {doc_date or 'no date'}  ·  "
                    f"{hits_label}{dead}{partial}{apparatus}")
            with st.expander(head):
                if derived == "superseded":
                    st.error(f"Superseded by: {rep_by or 'a later act'} — "
                             "not current law.")
                if editorial_only:
                    st.info("Every citation found here is from LexUZ's own editorial "
                            "cross_references apparatus, not this act's own article "
                            "text — weaker evidence that the act substantively "
                            "references this provision.")
                if n_voided:
                    st.warning(f"Still current law overall, but **{n_voided}** of its "
                               f"own provisions ({locators}) have been individually "
                               f"voided — most recently by "
                               f"{voided_by[:80] if voided_by else 'a later act'} "
                               f"on {voided_on}.")
                note = snapshot_age_note(version_date)
                if note:
                    st.caption(note)
                if url:
                    st.caption(f"[source]({url})  ·  {REL_LABEL.get(rel, rel)}")
                for (ev, cs, ce, qism, conf, kind, amb, p_no, p_title,
                     p_text, p_blob) in evidence_by_doc.get(doc_id, []):
                    flags = (f" · part: {qism}" if qism else "") + \
                            (" · ⚠ ambiguous superscript" if amb else "")
                    badge, why = KIND_BADGE.get(kind, ("", ""))
                    st.markdown(f"{badge} **{kind}** `{conf}`{flags}")
                    st.caption(why)
                    # The realizing provision itself, not just the citation window.
                    if p_text:
                        label = (f"Implementing provision — art. {p_no}"
                                 + (f". {p_title}" if p_title else "")
                                 if p_no and not p_blob
                                 else "Implementing provision (excerpt)")
                        with st.expander(label):
                            st.write(p_text if not p_blob else excerpt(p_text, ev))
                    st.caption(f"cited as: …{highlight(ev, cs, ce)}…")

    # citations that pin the chapter/section rather than the article
    chain = q("""
        WITH RECURSIVE up(node_id, parent_id) AS (
            SELECT node_id, parent_id FROM struct_node WHERE node_id = ?
            UNION ALL
            SELECT s.node_id, s.parent_id FROM struct_node s
            JOIN up ON s.node_id = up.parent_id
        ) SELECT node_id FROM up
    """, [node_id])
    node_ids = [r[0] for r in chain]
    # n_normative/n_ed_only added 2026-12-23 (Data currency rotation): the
    # same editorial-vs-normative honesty gap app_llc.py (2026-12-16) and
    # this page's own realization pyramid (2026-12-19) fixed applies at this
    # coarser chapter/section grain too — see DAILY_REVIEW.md for the
    # corpus-wide measurement (88.1% of acts citing a struct node are
    # editorial-only, 100% of superseded ones vs. 85.0% of still-current).
    struct_hits = q("""
        WITH per_act AS (
            SELECT kind, label_en, src_doc_id,
                   count(*) AS n_edges,
                   count(*) FILTER (WHERE evidence_kind = 'normative') AS n_norm
            FROM v_realization_struct
            WHERE node_id = ANY(?)
            GROUP BY 1, 2, 3
        )
        SELECT kind, label_en, count(DISTINCT src_doc_id) AS n_acts,
               sum(n_edges) AS n_edges, sum(n_norm) AS n_normative,
               count(*) FILTER (WHERE n_norm = 0) AS n_ed_only
        FROM per_act GROUP BY 1, 2
    """, [node_ids])
    if struct_hits:
        st.markdown("#### Citations to this article's chapter/section as a whole")
        for kind, label, n_acts, n_edges, n_normative, n_ed_only in struct_hits:
            ed_note = f" · {n_ed_only} editorial-only 📎" if n_ed_only else ""
            st.caption(f"{kind} *{label}*: {n_acts} act(s), {n_edges} citation(s), "
                       f"{n_normative} normative{ed_note}")
            if n_ed_only:
                st.info(f"{n_ed_only} of these {n_acts} act(s) cite this chapter/"
                        "section only via LexUZ's own editorial cross_references "
                        "apparatus, not their own article text — weaker evidence "
                        "that those acts substantively reference this provision.")


# ---------------------------------------------------------------------------
def page_structure() -> None:
    st.header("Structural tree")
    st.caption("The whole Code for orientation; only the General Part "
               "(Articles 1–385) carries data in this corpus build.")

    nodes = q("""
        SELECT node_id, kind, number, label_en, parent_id, depth,
               art_from, art_to, n_units
        FROM struct_node
    """)
    kids: dict[str | None, list] = {}
    for n in nodes:
        kids.setdefault(n[4], []).append(n)

    def sort_key(n):
        if n[6] is not None:
            return n[6]
        desc = [sort_key(c) for c in kids.get(n[0], [])]
        return min(desc) if desc else 10_000

    real_by_node = dict(q("""
        SELECT n.struct_node_id, count(DISTINCT e.src_doc_id)
        FROM link_edge e JOIN norm_unit n ON n.norm_id = e.dst_norm_id
        WHERE e.hierarchy_rel = 'below' GROUP BY 1
    """))
    okoz_by_node = {r[0]: (r[1], r[2]) for r in q(
        "SELECT struct_node_id, okoz_code, validated_by FROM okoz_assignment")}

    lines: list[str] = []

    def walk(parent, indent=0):
        for n in sorted(kids.get(parent, []), key=sort_key):
            nid, kind, num, label, _, _, lo, hi, units = n
            rng = f" (art. {lo}–{hi})" if lo else ""
            badge = ""
            if units:
                badge += f" · **{units}** articles"
                if nid in real_by_node:
                    badge += f" · {real_by_node[nid]} realizing acts"
            if nid in okoz_by_node:
                code, val = okoz_by_node[nid]
                badge += f" · `{code}`{'✅' if val else ' *(proposed)*'}"
            name = {"part": f"**Part {num}. {label}**",
                    "subsection": f"**Subsection {num}. {label}**",
                    "chapter": f"Chapter {num}. {label}",
                    "section": f"§ {num}. {label}"}.get(kind, f"{kind.title()} {num}. {label}")
            lines.append("&nbsp;" * indent * 4 + name + rng + badge)
            walk(nid, indent + 1)

    walk(None)
    st.markdown("<br>".join(lines), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
def page_okoz() -> None:
    st.header("OKOZ classifier")
    spheres = q("SELECT code, label_en FROM okoz_node WHERE level = 1 ORDER BY code")
    sphere = st.selectbox("Sphere", [f"{c}  {l}" for c, l in spheres],
                          index=2)  # 03 CIVIL LEGISLATION
    prefix = sphere[:2]

    assigned = {}
    for code, nid, lbl, lo, hi, val in q("""
        SELECT a.okoz_code, s.node_id, s.label_en,
               coalesce(s.art_from, (SELECT min(c.art_from) FROM struct_node c
                                     WHERE c.parent_id = s.node_id)) AS art_from,
               coalesce(s.art_to,   (SELECT max(c.art_to) FROM struct_node c
                                     WHERE c.parent_id = s.node_id)) AS art_to,
               a.validated_by
        FROM okoz_assignment a JOIN struct_node s ON s.node_id = a.struct_node_id
    """):
        assigned.setdefault(code, []).append((nid, lbl, lo, hi, val))

    rows = q("""
        SELECT code, level, label_en, see_also FROM okoz_node
        WHERE code LIKE ? ORDER BY ordinal
    """, [prefix + ".%"])
    lines = []
    for code, level, label, see_also in rows:
        pad = "&nbsp;" * (level - 1) * 5
        line = f"{pad}`{code}` {'**' + label + '**' if level <= 2 else label}"
        if see_also:
            line += f" <sub>see also {see_also}</sub>"
        for nid, lbl, lo, hi, val in assigned.get(code, []):
            mark = "✅" if val else "🟨 proposed"
            line += (f"<br>{pad}&nbsp;&nbsp;&nbsp;↳ {mark} CC {nid}: "
                     f"*{lbl}* (art. {lo}–{hi})")
        lines.append(line)
    st.markdown("<br>".join(lines), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
def page_validate() -> None:
    st.header("Validate OKOZ mappings")
    st.caption("Every mapping was proposed by title correspondence between the "
               "Code's chapters and the classifier. Approving stamps your name; "
               "re-mapping overrides the code and validates in one step. "
               "Decisions persist in corpus.duckdb.")

    validator = st.text_input("Validator name", value="Dilmurod")
    con = get_con()
    if not can_write():
        st.error("The database is open read-only because another process holds it "
                 "(the LLC dossier app, most likely). Decisions below are shown but "
                 "cannot be saved — stop the other app and reload this page.")

    pending, done = q("SELECT count(*) FILTER (WHERE validated_by IS NULL), "
                      "count(*) FILTER (WHERE validated_by IS NOT NULL) "
                      "FROM okoz_assignment")[0]
    c1, c2 = st.columns(2)
    c1.metric("Awaiting validation", pending)
    c2.metric("Validated", done)

    if pending and st.button(f"Approve all {pending} pending with confidence ≥ 0.90"):
        con.execute("""
            UPDATE okoz_assignment SET validated_by = ?, validated_at = now()
            WHERE validated_by IS NULL AND confidence >= 0.90
        """, [validator])
        con.commit()
        st.rerun()

    okoz_options = {f"{c}  {l}": c for c, l in q(
        "SELECT code, label_en FROM okoz_node WHERE code LIKE '03.%' ORDER BY code")}

    rows = q("""
        SELECT a.assignment_id, a.struct_node_id, s.label_en,
               coalesce(s.art_from, (SELECT min(c.art_from) FROM struct_node c
                                     WHERE c.parent_id = s.node_id)) AS art_from,
               coalesce(s.art_to,   (SELECT max(c.art_to) FROM struct_node c
                                     WHERE c.parent_id = s.node_id)) AS art_to,
               a.okoz_code, k.label_en, a.confidence, a.rationale,
               a.validated_by, a.method
        FROM okoz_assignment a
        JOIN struct_node s ON s.node_id = a.struct_node_id
        JOIN okoz_node k   ON k.code = a.okoz_code
        ORDER BY a.validated_by IS NOT NULL, a.confidence, art_from
    """)
    for (aid, nid, s_label, lo, hi, code, k_label, conf, why, val, method) in rows:
        head = (f"{'✅' if val else conf_badge(conf)} {nid} · {s_label} "
                f"(art. {lo}–{hi})  →  {code} {k_label}")
        with st.expander(head, expanded=False):
            st.markdown(f"confidence `{conf}` · method `{method}`")
            st.caption(why)
            if val:
                st.success(f"Validated by {val}.")
                if st.button("Withdraw validation", key=f"un{aid}"):
                    con.execute("UPDATE okoz_assignment SET validated_by = NULL, "
                                "validated_at = NULL WHERE assignment_id = ?", [aid])
                    con.commit()
                    st.rerun()
            else:
                bcol, rcol = st.columns([1, 3])
                if bcol.button("Approve", key=f"ap{aid}", type="primary"):
                    con.execute("UPDATE okoz_assignment SET validated_by = ?, "
                                "validated_at = now() WHERE assignment_id = ?",
                                [validator, aid])
                    con.commit()
                    st.rerun()
                with rcol:
                    alt = st.selectbox("Re-map to", list(okoz_options),
                                       index=list(okoz_options.values()).index(code),
                                       key=f"alt{aid}", label_visibility="collapsed")
                    if st.button("Re-map & validate", key=f"rm{aid}"):
                        con.execute("""
                            UPDATE okoz_assignment
                            SET okoz_code = ?, method = 'owner_override',
                                confidence = 1.0, validated_by = ?, validated_at = now()
                            WHERE assignment_id = ?
                        """, [okoz_options[alt], validator, aid])
                        con.commit()
                        st.rerun()


# ---------------------------------------------------------------------------
def page_health() -> None:
    st.header("Corpus health")
    m = st.columns(5)
    m[0].metric("Acts", f"{q('SELECT count(*) FROM act')[0][0]:,}")
    m[1].metric("General Part articles", q("SELECT count(*) FROM norm_unit")[0][0])
    m[2].metric("Citation edges", f"{q('SELECT count(*) FROM link_edge')[0][0]:,}")
    m[3].metric("OKOZ nodes", f"{q('SELECT count(*) FROM okoz_node')[0][0]:,}")
    m[4].metric("With English text",
                q("SELECT count(*) FROM norm_unit WHERE article_text_en IS NOT NULL")[0][0])

    st.subheader("Coverage")
    cov, below = q("""
        SELECT count(DISTINCT dst_norm_id),
               count(DISTINCT CASE WHEN hierarchy_rel = 'below' THEN dst_norm_id END)
        FROM link_edge WHERE dst_doc_id = ? AND dst_norm_id IS NOT NULL
    """, [DOC_GENERAL])[0]
    st.write(f"- **{cov}/386** articles cited by at least one act; "
             f"**{below}/386** have a realizing act below the Code")
    st.write("- most-realized articles:")
    st.dataframe(qdf("""
        SELECT n.article_number AS article,
               coalesce(n.article_title_en, n.article_title_uz) AS title,
               count(DISTINCT e.src_doc_id) AS realizing_acts
        FROM link_edge e JOIN norm_unit n ON n.norm_id = e.dst_norm_id
        WHERE e.hierarchy_rel = 'below'
        GROUP BY 1, 2
        -- Position-1 (article_number) tiebreaker added 2027-01-02
        -- (Cleanup rotation, same finding as page_realization/page_norm/
        -- page_currency): without it, articles tied on realizing_acts
        -- (e.g. 54 and 56 both at 23, 116 and 327 both at 19) swap
        -- relative order across reruns with no data change.
        -- article_number is already a GROUP BY key, so it's unique per
        -- row here and always present; the 10-article SET itself happens
        -- to be stable today (no tie sits across the position-10/11
        -- boundary), but the displayed ORDER within it was not.
        ORDER BY 3 DESC, 1 LIMIT 10
    """), hide_index=True)

    st.subheader("Findings that need a lawyer's eye")
    st.write("**Dangling references** — an act's own normative text citing a "
             "General Part article the 2026 corpus no longer contains (repealed):")
    dangling_normative = qdf("""
        SELECT e.dst_article_number AS cited_article,
               count(*) AS citations, count(DISTINCT e.src_doc_id) AS acts,
               min(a.doc_title) AS example_act
        FROM link_edge e JOIN act a ON a.doc_id = e.src_doc_id
        WHERE e.dst_dangling AND e.evidence_kind = 'normative'
        GROUP BY 1 ORDER BY 2 DESC
    """)
    n_editorial_dangling = q("""
        SELECT count(*) FROM link_edge WHERE dst_dangling AND evidence_kind <> 'normative'
    """)[0][0]
    if dangling_normative.empty:
        st.success("None today — every dangling match the extractor finds "
                    f"({n_editorial_dangling} of them) is LexUZ's own editorial "
                    "apparatus (🟦, see Evidence quality), not an act's text "
                    "actually citing a repealed provision.")
    else:
        st.dataframe(dangling_normative, hide_index=True)
        if n_editorial_dangling:
            st.caption(f"{n_editorial_dangling} further dangling match(es) are "
                       "LexUZ editorial apparatus, not shown here — see Evidence "
                       "quality.")
    st.write("**Version drift** — English (2025) vs Uzbek (2026):")
    st.dataframe(qdf("""
        SELECT en_display_number AS article, article_title_uz, article_title_en,
               en_align_status, en_align_note
        FROM norm_unit WHERE en_align_status <> 'aligned'
    """), hide_index=True)


# ---------------------------------------------------------------------------
st.set_page_config(page_title="Civil Code hierarchy", page_icon="⚖️", layout="wide")
st.sidebar.title("⚖️ Civil Code of Uzbekistan")
st.sidebar.caption("General Part · three-axis hierarchy explorer")
PAGES = {
    "Article explorer": page_article,
    "Structural tree": page_structure,
    "OKOZ classifier": page_okoz,
    "Validate OKOZ mappings": page_validate,
    "Corpus health": page_health,
}
PAGES[st.sidebar.radio("Page", list(PAGES))]()
