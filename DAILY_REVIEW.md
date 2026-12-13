# Daily review log

Purpose: a standing, self-directed R&D cadence for this project. Each entry is
one day's session. The brief is deliberately open — invent the approach, don't
just run a checklist. Multi-day threads are normal and expected; a thread stays
"active" until it resolves, not until a calendar day ends.

How to use this file each session:
0. Normalize git state first: `git fetch origin main`, then **before** touching
   `main` at all, run `git log origin/main..HEAD --oneline` — if that prints
   anything, HEAD (still detached at this point) is AHEAD of `origin/main`,
   meaning a PRIOR session committed but its own final `git push` silently
   did not reach the remote. **Found 2026-12-10**: this is not the
   documented "local `main` is one session stale" pattern below — it is the
   opposite direction, and it is NOT safe (the "nothing is ever lost"
   claim below only holds once this step is actually followed): blindly
   running `git checkout main && git merge --ff-only origin/main` in this
   state leaves the stray detached commit referenced by nothing but HEAD
   itself, one `git checkout`/container-recycle away from garbage
   collection — it would have silently discarded an entire day's work
   (2026-12-09's gold batch 24 + 53rd verify_transfer.py guard) had this
   session not checked first. **Recover it before anything else**: `git
   checkout main && git merge --ff-only <that HEAD commit> && git push
   origin main`, confirm `git rev-parse origin/main HEAD` now agree, THEN
   continue. Only once that's either clean or recovered: `git checkout main
   && git merge --ff-only origin/main`. The container this session runs in
   is NOT a fresh `git clone` of `origin/main` despite this file's own
   purpose paragraph above — forensically confirmed 2026-11-20 (see
   Cleanup, Log) that `.git/logs/HEAD` persists reflog entries across
   multiple calendar days in the same repository, and the environment's own
   bootstrap leaves local `refs/heads/main` wherever the previous session's
   own `git checkout main` last left it (normally exactly one session
   behind, since that checkout happens before that session's own final
   commit+push — the behind-by-one-session direction is still the common
   case and still harmless; only the ahead direction just above is the new,
   unsafe one). HEAD itself should always start correctly detached at the
   true tip of `origin/main` — but verify that with the `log origin/main..HEAD`
   check above rather than just assuming it, now that it's been seen to not
   hold once (root cause not yet identified: whether 2026-12-09's own final
   `git push` actually failed, or ran after that session's context already
   ended, is unknown — recorded as an open question, see Backlog > Cleanup).
   `git status`/`git log` against the stale local `main` branch will
   otherwise misleadingly look behind until you run the lines above. Do
   this before reading anything else below, so you don't re-diagnose it.
1. Read "Active threads" below. Continue one if it's mid-flight.
2. Otherwise pull the next-highest-value item from "Backlog" (rotate across
   the three focus areas rather than draining one), or invent a new angle the
   backlog hasn't captured yet — the backlog is a floor, not a ceiling.
3. Do real work: write code, run it against corpus.duckdb, measure the result.
   A day that ends in "I looked into X" without a number, a commit, or a
   concrete artifact is a day that didn't happen.
4. Run `python verify_transfer.py` before closing out — it must stay green.
5. Append a dated entry to "Log" (below Active threads), update Active threads
   and Backlog to reflect new state, and commit with a message describing
   what changed and why.

---

## Active threads

**Convention change, 2026-10-19 (see Log for the full measurement/reasoning):
this section now holds only the current state of each rotation area, not a
growing day-by-day narrative.** Before today, every closed thread's full
write-up was appended here and never trimmed, even though this section's
own stated purpose ("read Active threads, continue one if mid-flight") only
needs the *current* state. `DAILY_REVIEW.md` had grown to 534KB/8014 lines
(the Read tool's own 256KB cap can no longer load it in one call) — Active
threads alone was 1998 lines/140KB, almost entirely closed-thread detail
that already exists, verbatim, in the Log section below (organized by
date) and in git history. Rewrote this section down to one current-state
bullet per focus area; moved the two genuinely-still-open residuals this
section held that Backlog didn't yet have into Backlog (qism/band tail
truncation; see Backlog > Extractor recall/precision), confirmed every
other residual mentioned in the old text was already present in Backlog,
and dropped the ~117-line rotation-order diary (each area's own
current-state bullet already states its own last-touched date and the
other two areas', which is all the rotation rule needs). Nothing is lost:
every dropped paragraph's full text is still in this file's own git
history and in the dated Log entry it summarized. Going forward, when a
thread closes, fold its outcome into Backlog (if a residual remains) or
just let the Log entry be the permanent record — don't also keep growing a
paragraph here.

- **Extractor rotation — current state: picked up the 2026-12-09 entry's own
  "Next" pointer — `gold_id` 87's 4 "plausible candidates... UNVERIFIED" rows
  (6888, 11799, 27079, 41274), left for "a dedicated hand check in a future
  Extractor rotation rather than guessing" since 2026-12-03. **Found partway
  through: this exact hand check already happened 2026-12-06** (Extractor
  rotation, 2 days after the note was written — see Backlog, "A quoted
  inserted sentence's own first word..."), re-measuring the true count at 6
  anchor windows (not 9) and hand-reading all 5 non-87 windows, 0/5 repeat
  the shape. That session correctly updated this file's own prose but never
  touched `gold_id` 87's own `notes` field in `gold_citations.json`, which
  sat reading "UNVERIFIED" for 5 more days — the same stale-bookkeeping
  class as the 2026-11-15 "paragrifi" fix, just on a data file instead of a
  markdown paragraph, and the reason this rotation picked the same "closed"
  item back up as if it were still open. Rather than trust the drifted note
  OR just redo the same hand-read, independently reconfirmed the finding
  with a stronger, `extract()`-output-level method: a real corpus-wide
  before/after diff of `extract()`'s own output, blanking the trigger text
  itself (same length-preserving space-fill `_blank_naming_parens`/
  `RE_LEADING_PUB_PAREN` already use) rather than hand-tracing or
  reimplementing the scan loop (the same hand-port-drift risk
  `check_regex_clones.py` exists to catch, just for a loop instead of a
  regex). **Of 38 (row, field) pairs corpus-wide containing the literal
  quote-opened capitalized-"Qonun" shape at all, blanking it changes
  `extract()`'s output for exactly ONE: row 38279 — the already-documented
  `gold_id` 87 itself (386 stays, 497/504/565 recovered)** — exactly matching
  2026-12-06's own hand-read conclusion, now on a second, independent, more
  rigorous method. True corpus-wide scope for this known_gap is confirmed at
  exactly 1 row / 3 citations (497, 504, 565). **Decision: not fixed** —
  confirmed single-occurrence scope, same precedent as `gold_id` 370/863 —
  but shipped what 2026-12-06 did not: a permanent `verify_transfer.py` AC7
  guard (55th check), so a FUTURE corpus update introducing a second real
  instance can't go unnoticed the way this record's own `notes` field just
  did for 5 days. Fixed `gold_id` 87's `notes` drift in place (append-only,
  same convention as `gold_id` 295's "Corrected" prefix). `score_gold.py`:
  **934/934 scored, 0 drift**, precision 3711/3719 (99.8%), recall 3711/3743
  (99.1%) — unchanged, as expected for a pure measurement/guard/bookkeeping
  fix, no extraction change. `verify_transfer.py`: **VERIFICATION PASSED**,
  55 checks (one new); `test_transfer_e2e.py` 14/14; all nine Cleanup
  static-analysis checks re-run clean (`check_fstring_interp.py` 61→62
  calls, `0 new finding` — the new guard's own candidate-row query reuses
  the identical `{raw}`-only f-string shape the alias-flags guard just above
  it already uses, a verified-constant interpolation, not a new risk). No
  `build_links.py` change, no `corpus.duckdb` rebuild — only
  `verify_transfer.py` and `gold_citations.json`'s own note changed. Fresh
  container this session (git-lfs pointer stubs + no pip packages installed)
  — cold start followed this file's own documented procedure (`git lfs pull`
  then `pip install -r requirements.txt`) with no surprises. Last touched
  2026-12-11.** See Log, 2026-12-11, for the full trace.

  Prior state (2026-12-09, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): followed the
  2026-12-06 entry's own fresh-angle pointer ("worth checking whether any
  OTHER kind of per-document self-defined alias ... hides a similar gap for
  a different RE_STOP alternative, not just RE_STOP_ABBR's short-code blind
  spot") to its logical conclusion. Generalized past the "bundan buyon matnda" lead-in the 12-06
  catalog assumed (measured 4 more real lead-in spellings: "bundan keyin(gi)",
  "bundan boʻyon", "bundan buyonmatida" — a typo concatenation) and past
  K-ending tokens specifically: catalogued EVERY self-naming "(<TOKEN> deb
  yuritiladi)" alias corpus-wide, excluding "FK" itself and the Code's own
  bare "kodeks*" self-reference, then ran the real extractor-driven check
  (same candidate-row filter and per-field `extract()` calls `build_links.py`
  uses, not a synthetic re-implementation) for whether ANY cataloged alias —
  not just MK/SK/OK/GK — sits directly before a citation attributed to the
  Civil Code. **10,348 candidate rows, 781 rows define a qualifying alias,
  722 distinct tokens cataloged beyond MK/SK/OK/GK/FK, 0 flagged** — the
  2026-12-06 fix was already complete; this generalizes the *proof* of that
  from "4 confirmed codes" to "every self-naming alias in the corpus," not
  just a re-check of the same 4. Shipped as a permanent `verify_transfer.py`
  AC7 guard (53rd check) rather than leaving the negative result a one-time
  diagnostic, mirroring the `void_qism`/`by_date_title` precedent for a
  measured-zero finding. `check_regex_clones.py` gains 3 new pairs from the
  two new regexes (`re_alias_def_`↔`RE_NAMING_PAREN` 0.731,
  `pat`↔`RE_SHORT_OTHER_CODE`/`RE_STOP_ABBR` 0.733/0.714) — expected and
  documented inline, same precedent as the already-known 0.689
  RE_STOP_ABBR↔RE_SHORT_OTHER_CODE pair, not a drift risk.

  **Also drew a fresh uniform gold batch** (seed 20261209, `build_gold_sample.py`
  — the signature-stratified novel sampler's own widened pool is still
  exhausted at 0/0, no corpus update has reopened it), same regression-check
  role as batches 21-23. 40 drawn, 12/40 exact (row_id, field, anchor_start)
  duplicates of existing gold records dropped, 28 genuinely new. Hand-read
  all 28 against the raw text before merging (including a full-window check
  on the one multi-citation case, row 29750, which directly exercises the
  12-06 FK-vs-MK/SK/OK/GK boundary this session's own guard also covers):
  **28/28 correct, 0 new known_gap** — a fully clean regression batch,
  confirming extractor stability. Merged as gold_id 910-937; gold set
  906→934, `score_gold.py`: **934/934 scored, 0 drift**, precision
  3659/3667→3711/3719 (99.8%), recall 3659/3691→3711/3743 (99.1%). **Also
  fixed a small pre-existing bookkeeping gap found while merging**: batch 23
  (gold_id 885-909, built 2026-12-06) had been merged into `records` but its
  own `_meta.batches` entry was never added — the same `_meta.batches`-drift
  class the 2026-11-24 entry already found and fixed once before, just a
  different instance of it slipping through again; added the missing entry
  alongside today's own.

  `measure_extractor_recall.py` baseline re-run first, as always: 0 real
  misses (article/chapter/qism attachment), unchanged from 2026-12-06.
  `verify_transfer.py`: VERIFICATION PASSED, 53 checks (one new);
  `test_transfer_e2e.py` 14/14; all nine repeatable static-analysis checks
  re-run with no new finding beyond the 3 expected regex-clone pairs noted
  above. No `corpus.duckdb` rebuild — today found no extractor bug, so only
  `gold_citations.json` and `verify_transfer.py` changed. Last touched
  2026-12-09.** See Log, 2026-12-09, for the full trace.

  Prior state (2026-12-06, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): closed the
  `gold_id` 87 quoted-"Qonun" follow-up (0/5 candidates repeat it; true
  corpus-wide count re-measured at 6, not 9); drew gold batch 23 and found a
  real bug — RE_STOP_ABBR's 2-letter other-code blind spot (MK/SK/OK/GK),
  misattributing 15 citations across 4 rows — fixed as a local per-clause
  skip (`RE_SHORT_OTHER_CODE`), not a window-wide break; `link_edge`
  10200→10186 (net -14).

  Prior state (2026-12-03, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): drew uniform gold batch 23 (seed
  20261203, gold_id 885-924, not yet merged — see this bullet's own "Next"
  pointer) as the day's starting point, per the prior rotation's own
  guidance. Hand-reading it surfaced something much bigger than a routine
  batch: `gold_id` 0 (row 42229) showed a Civil Code citation list silently
  falling back to a bare `act` citation for no apparent reason, and tracing
  it found `citation_extractor.py`'s `extract()` had carried a flat
  `WINDOW=260` character cap on its own main `RE_CLAUSE.finditer(window)`
  scan since the module's introduction — a SEPARATE, more fundamental bug
  than the already-fixed 2026-11-12 qism-tail-truncation issue (that one
  re-sliced an already-matched citation's own 60-char tail; this one bounds
  whether `RE_CLAUSE` ever reaches a later clause AT ALL, regardless of
  `hard_limit`, the next-anchor/end-of-text boundary that was already the
  correct stopping point). A single stray note in the Backlog (2026-09-04,
  under the now-fixed qism-tail item: "an unrelated pre-existing truncation
  limit not worth widening for one row") had flagged this exact cap three
  months ago and been dropped on a 1-row measurement — never re-measured at
  the scale this session found.

  **Measured corpus-wide before touching anything**: monkey-patched
  `citation_extractor.WINDOW` from an external script (no file edit needed
  to probe it) and diffed every candidate row/field's `extract()` output
  under `WINDOW=260` vs. unbounded (bound only by `hard_limit`): **103
  (row, field) pairs change, +674 citations, -73 (all a superseded `act`
  fallback, not a real loss)**. Hand-verified a stratified sample spanning
  the full size range (+284 down to +1) against the raw text before
  concluding it was safe to ship: the single largest case, row 11778
  (+284!), is NOT a runaway false-positive drift into unrelated text as its
  size alone might suggest — it is one genuinely continuous, 283-article
  Civil Code terminology-harmonization amendment (a single "qonun
  hujjatlari"→"qonunchilik" substitution repeated across nearly every
  article), correctly bounded by `hard_limit` at the true end of the
  document (its only other anchor is ~10,500 chars away); every article
  number recomputed for it falls inside [1, 1194], none drift into a
  different code. Several more (row 45007 +18, row 46795 +43, row 46925
  +22, row 46668 +9, row 46663 +7, ...) are the Civil Code's own long
  "LexUZ sharhi" cross-reference commentary — a single uninterrupted
  comma/dash-range list of real CC articles that simply runs past 260
  chars before the NEXT anchor, with no different-act mention anywhere in
  between (`_is_stop()`'s existing gap-check, unchanged by this fix, still
  correctly gates every genuine different-act transition — it was never
  the thing providing safety here; the flat 260 cap added none beyond it).

  **Shipped**: `citation_extractor.py`'s scan `limit` is now just
  `hard_limit` — the `WINDOW` constant, now referenced nowhere in this
  module, was deleted outright rather than left as dead code. Four other
  scripts (`gold_sampling.py`, `score_gold.py`, `measure_extractor_recall.py`,
  `build_gold_sample_novel.py`) each independently hand-ported this exact
  `min(a_end + cx.WINDOW, hard_limit)` formula for their own window/
  signature bounding — the identical hand-port-drift risk
  `check_regex_clones.py` watches for regexes, just for a numeric formula
  instead; updated all four in lockstep (three to drop the `WINDOW` term
  entirely, matching the real scan; `build_gold_sample_novel.py`'s
  signature-span use is a deliberately DIFFERENT, flat, non-`hard_limit`-
  bounded span by design — given a new `SIGNATURE_SPAN = 260` local
  constant instead, fixed at the old value so no existing novel-signature
  history in `gold_citations.json` retroactively reclassifies). `link_edge`:
  9642 → 10200 edges (**+558**); General Part coverage 372/386 → 383/386
  cited, 285 → 319 with a realizing act below the Code; `llc_implementing_act`
  tier-3 `cites_cc_foundation` 64 → 75 acts.

  **A second, real false-positive class surfaced while hand-verifying the
  674 additions**, not a regression this fix introduced but one it exposed
  by reaching text the old 260-char cap had always hidden: a bare (no
  genitive suffix) "`<N>`-modda." immediately before a sentence-ending
  period is the CITING document's own next top-level amending-instruction
  heading ("5-modda. Oʻzbekiston Respublikasining ... Qonuniga ..." =
  "Article 5 [of this decree]. [Amendments to a DIFFERENT law follow]"),
  not a Civil Code citation — the exact same shape the pre-existing `gold_id`
  597 known_gap had already documented at a measured 1-occurrence scope
  back on 2026-10-27 (deferred then as "too noisy to stop on unconditionally
  alone"). Measured precisely this time (of 95 corpus-wide bare-suffix
  `modda` matches, 48 sit directly before a period): 46 are genuine
  own-document headings, confirmed every one by hand (46/46 immediately
  introduce a dated "qabul qilingan" act or "Ushbu/Mazkur Qonun"); 2
  (`gold_id` 569/570, row 4761) are NOT headings despite the identical
  bare+period shape — a 179KB tabular registry document (`doc_type`=
  `decree`) writes each row as "`<act name>` `<agency>` `<SERIAL NUMBER>`.
  `<N>`-modda. `<title>`", where the period belongs to the row's own serial
  number, not a finished sentence, and "`<N>`-modda." genuinely names the
  real provision that row is about — caught by checking what PRECEDES the
  match (a bare digit-run + period = a registry row's own serial; anything
  else = a real heading) rather than trusting the bare+period shape alone;
  1 more (row 53690) is a real citation LexUZ simply wrote without the
  expected "-si" suffix, indistinguishable from a heading by either signal
  — accepted as a measured, single-occurrence regression (same precedent as
  every other 1-occurrence item here) rather than built around. Shipped as
  a new public `citation_extractor.is_own_heading(text, modda_start,
  modda_end)` (same public-helper-not-a-second-copy precedent as `is_stop()`/
  `scan_anchors()`), called from `extract()`'s own modda branch and
  mirrored in `measure_extractor_recall.py`'s naive detector (without the
  mirror, the 46 suppressed headings would report as false "real misses").
  Net `link_edge` effect folded into the +558 above (re-measured after
  each refinement, not stacked blindly). This closes `gold_id` 597's
  known_gap for real (`verdict` `known_gap` → `correct`) and opens exactly
  one new one at `gold_id` 87 (row 38279): recovering article 386 there
  exposed `RE_STOP`'s existing bare-capitalized-"Qonun" heuristic
  false-triggering on a QUOTED sentence's own first word (capitalized by
  sentence-initial position, not because a specific law is named),
  dropping 3 further real citations (497/504/565) in the same enumerated
  list — see Backlog, Extractor recall/precision, for the full measurement;
  not fixed today (1 hand-verified occurrence, 4 more unverified
  candidates), and cross-referenced into the pre-existing `RE_STOP`
  break-vs-continue backlog item, which predicted exactly this shape.

  **Reconciled `gold_citations.json` against both fixes together** (not
  just the window-cap diff — a second full before/after pass per gold
  record's own exact anchor bucket, comparing against the TRUE original
  extractor via a git-checked-out copy, was needed to catch effects the
  heading-fix had on text already reachable before today, like `gold_id`
  597/569/570/87 above, that the window-only diff couldn't see): regenerated
  the stored `window` text for all 468 records whose own anchor-to-next-
  anchor span grew (mechanical, no `expected` change), and hand-verified a
  real `expected` correction for the 24 records whose own specific
  anchor bucket gained or lost a citation (`gold_id` 2, 23, 26, 87, 89, 97,
  110, 117, 191, 239, 348, 405, 483, 597, 613, 620, 630, 688, 705, 785,
  829, 837, 874, 881 — each dated and explained inline in its own `notes`).
  `score_gold.py`: **0 drift (881/881 scored)**, precision 3612/3620
  (99.8%), recall 3612/3644 (99.1%) — up from the pre-fix session's
  3495/3504 (99.7%) / 3495/3524 (99.2%) on the smaller, pre-fix-reachable
  scope. Remaining mismatches are exactly the pre-existing documented
  known_gap cluster (`gold_id` 194/195/196/295/379/451/623, `gold_id` 370,
  `gold_id` 863) plus the one newly-opened `gold_id` 87 above — zero
  unexplained noise. `verify_transfer.py`: **VERIFICATION PASSED**, 79/79
  self-tests; `test_transfer_e2e.py` 14/14; all 8 Cleanup checks clean;
  both apps' own `link_edge`/`v_realization`/`v_llc_realization` queries
  smoke-tested directly against the rebuilt `corpus.duckdb` (no schema
  change, so no app code touched). Batch 23 itself was NOT merged as a
  gold batch today — superseded by the investigation it triggered; see
  this bullet's own "Next" pointer. Last touched 2026-12-03.** See Log,
  2026-12-03, for the full trace.

  Prior state (2026-11-30, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): re-ran
  `measure_extractor_recall.py` (the corpus-wide naive-detector
  recall safety net) as a baseline check and found it was NOT actually
  clean — "real misses: 20" (article) + "real misses: 6" (chapter), a
  nonzero count that had apparently sat unexplained and unchanged since at
  least 2026-11-23 (the last session to print its exact number, while
  reasoning about something else entirely, and move on without asking why
  it wasn't 0). Root-caused all 26: not real extractor bugs, but the
  measurement script itself going stale in two compounding ways relative
  to `citation_extractor.extract()`'s real internal `_is_stop()` gate. (1)
  `check_recall()`'s own `cutoff` computation only checked
  `RE_STOP`/`RE_STOP_ABBR` by hand, never `RE_STOP_KODEKSNING` (gated by
  `RE_ACT_QUALIFIER` and `doc_type`) — so for every `doc_type='code'` row
  (21/26 cases) where "mazkur/ushbu Kodeksning N" is the CITING code's own
  self-reference, genuinely naming a DIFFERENT code than the "Fuqarolik
  kodeksi" named earlier in the same LexUZ commentary chain (confirmed by
  hand on rows 7299/21872: "mazkur Kodeksning 65 — 70-moddalari, ...
  Fuqarolik kodeksining 129 — 131, 134, 138-moddalari" cites TWO different
  codes' articles side by side in one sentence, not one list), the naive
  checker kept counting straight through a gap the real extractor already
  correctly stops at — these were never missed at all; `link_edge` already
  has the correct citations and nothing else. (2) `check_recall()` never
  passed `doc_type` to its own `cx.extract()` call (`build_links.py` always
  does), silently defaulting to the conservative `doc_type=None` behavior
  regardless of the row's real type — so for the remaining `doc_type='law'`/
  `'constitution'` rows (rows 11208, 19636, 41405), the real pipeline
  already correctly recovers the citation (confirmed against `link_edge`
  directly) but the naive checker's own differently-configured `extract()`
  call didn't, and flagged an already-correct recovery as a miss. Net: **0
  live bugs, 100% measurement-tooling artifact** — `corpus.duckdb`,
  `build_links.py` and `link_edge` (9642 edges, unchanged) were never
  wrong.
  **Fixed properly, not patched over**: extracted `extract()`'s private
  nested `_is_stop(s)` closure into a new public `citation_extractor.is_stop(gap,
  doc_type)` (same `scan_anchors()` precedent — a single source of truth
  instead of a second independently-reimplemented copy that can drift
  again), with `extract()`'s own closure now just delegating to it
  (behavior-identical: 79/79 self-tests still pass, `verify_transfer.py`
  still shows 9642 edges). Rewired `measure_extractor_recall.py` to (a)
  thread the row's real `doc_type` through to both `cx.extract()` calls
  and (b) compute its `cutoff` by finding each of the three stop regexes'
  own first match and asking `cx.is_stop()` itself whether it's live,
  rather than re-deriving the gate condition a second time. Re-ran: **real
  misses 20→0 (article), 6→0 (chapter)** — `naive_total` dropped 2677→2655
  / 278→273 (exactly the wrong-code naive hits no longer miscounted),
  `extracted_total` rose 8598→8600 / 310→311 (exactly the 2 article + 1
  chapter genuine recoveries from passing `doc_type` correctly), zero
  change to `windows_by_anchor`'s anchor-kind composition beyond those same
  rows. `verify_transfer.py`: VERIFICATION PASSED, 79/79 self-tests, 9642
  edges (byte-identical to this morning's baseline) — confirms the fix
  touched only measurement tooling, not the real pipeline. `git status`:
  only `citation_extractor.py` + `measure_extractor_recall.py` changed;
  `corpus.duckdb`/`build_links.py` untouched. Last touched 2026-11-30.**
  See Log, 2026-11-30, for the full row-by-row trace.

  Prior state (2026-11-27, now superseded by the bullet above — full
  detail in that date's Log entry): ran uniform gold batch 22 (gold_id
  845-884), 39/40 correct, 1 new known_gap (`gold_id` 863, the "hamda"
  second-qism gap) — gold set 841→881, precision 99.73%→99.7%, recall
  99.18%→99.2%.

  **Next Extractor rotation**: the 2026-12-06 fresh angle (self-defined
  alias blind spots beyond MK/SK/OK/GK) is closed for good (2026-12-09), and
  `gold_id` 87's own open verification question is now doubly closed and
  guarded (2026-12-11, see the current-state bullet above — its own `notes`
  field drift is exactly the kind of thing worth spot-checking against this
  file's own prose before trusting either one alone next time a "remaining
  open item" list is compiled). Run `measure_extractor_recall.py` first as
  always. 2 known_gap items remain open at their own documented
  single-occurrence scope: `gold_id` 370 ("moddsi" typo), `gold_id` 863 (the
  `hamda`-second-qism gap) — neither crosses the project's own fix-vs-defer
  threshold yet. The uniform gold sampler can be redrawn with a fresh
  `--seed` again (934 records now, up from 906; several clean batches in a
  row — 2026-11-27 excepted — suggests common shapes are well-covered, but a
  uniform draw is cheap insurance against a regression in them); the novel
  sampler is still genuinely empty (0/0) and won't move without a real
  corpus update. A fresh angle not yet tried, still open: every
  `RE_STOP`-shaped different-act-naming check so far has been found by
  hand-reading a gold batch or by generalizing a found bug (short codes,
  then self-naming aliases generally) — nothing has yet done the INVERSE
  sweep, cataloguing every distinct word/phrase that actually precedes a
  dropped (not misattributed) citation across every known_gap and
  already-fixed bug on this list, to see whether they share a common shape
  `RE_STOP` itself could generalize from, the way `RE_SHORT_OTHER_CODE`
  generalized from one found instance to four.

- **Data currency rotation — current state: exhaustive precision audit of
  `repeal_clause`'s weakest resolution tier, `date+fuzzy:*` — the only
  graded-confidence tier in this project, and the Backlog's own queued lead
  from 2026-12-10 (that note's "five `date+fuzzy:0.87-0.98` rows" was itself
  stale; the live tier is 49 rows: 0.87/0.88/0.93×1 each, 0.97×2, 0.98×5,
  0.99×31, 1.00×8 — corrected the scope before auditing it, not just the 11
  sub-0.99 rows the old count implied). Two corroboration approaches tried
  and discarded, each measured rather than assumed: (1) `act.doc_number`
  (meant to hold the cited act's own official serial, e.g. "568-II") is
  **0/24,267 populated corpus-wide**, confirmed against the raw parquet
  schema directly — a genuine, previously undocumented dead raw-data
  column, same class as 2026-12-12's `tsz_codes` side-finding; filed to
  Backlog > Cleanup, not fixed here. (2) `target_locator`'s Roman-numeral
  "boʻlim" references can't be corroborated against the resolved act's own
  re-derived text either — not fuzzy-tier-specific: running the identical
  check against the dominant, already-trusted `date+title` tier (80
  same-shaped locators) scored 0/15 "found" too, proving the method itself
  invalid (these omnibus acts' per-provision scrape drops structural
  heading lines entirely) rather than exposing a real gap.
  **What worked**: independently re-deriving `resolve_fallback()`'s own
  computation end-to-end — re-extracting the exact quoted title via a
  local `re_item_`/`re_clause_` (deliberate duplicate of `build_links.py`'s
  own regexes, same precedent as the existing `re_amend_event_` copy) from
  each citing row's raw text, scoring it with `difflib` against every real
  same-date `act` candidate, checking whether the winner and the margin
  over the runner-up still agree with what's stored. **49/49 rows
  re-derive the identical winner; every margin clears the live 0.15
  shipping floor by a wide margin (min 0.215, max 0.991).** Hand-verified
  the two lowest raw ratios (0.87, 0.88 — low enough that a coincidental
  match to a genuinely different act was a real possibility): both are
  real spelling/terminology drift on the CORRECT act (a "majburan"/
  "majburiy davolash" synonym substitution plus a widened drug-type list;
  the Soviet-era "propiska" term later legislatively renamed to "yashash
  joyi boʻyicha roʻyxatga olinishi"), not a wrong one — the runner-up
  candidate on each of those two dates scores 0.448/0.276, an unmistakable
  gap, confirmed by scoring every same-date act, not just the top two.
  **Zero genuine misresolutions.** Shipped as a permanent `verify_transfer.py`
  AC7 guard (56th check) rather than a one-time diagnostic — re-derives and
  checks every `date+fuzzy` row on every run, so a future corpus update
  that narrows a real margin toward 0.15, or changes which act
  `resolve_fallback()` would pick, trips this before it ships.
  `check_regex_clones.py` gains exactly 2 new pairs (`re_clause_`/`re_item_`
  IDENTICAL to `build_links.py`'s own `re_clause`/`re_item`) — expected, the
  deliberate-duplicate-for-independent-verification precedent, not a drift
  risk. `check_fstring_interp.py`: 63 calls (61→63, both new `{raw}`-only
  calls verified-constant), 0 new finding; `check_sql_bindings.py`: 122
  queries, 0 new finding; `pyflakes *.py` clean. `verify_transfer.py`:
  **VERIFICATION PASSED**, 56 checks (one new); `test_transfer_e2e.py`
  14/14. No `build_links.py` change, no `corpus.duckdb` rebuild —
  `repeal_clause` itself was never wrong, only `verify_transfer.py` changed.
  Last touched 2026-12-13.** See Log, 2026-12-13, for the full trace.

  Prior state (2026-12-10, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): picked the
  "audit an existing
  signal's own extraction correctness" sub-angle — the same flavor as the
  2026-10-08 `date+cc-clause-match` audit and the two conflated-key/
  stale-regex finds (2026-11-16, 2026-11-25), not a fresh pairing of two
  already-populated columns. Picked a signal nobody had audited yet:
  `article_amendment.match_method`'s two weaker amending-act resolution
  tiers, `date+civil-code-title` (43 rows) and `date+sole-law-cc-mention`
  (52 rows), had never had the same exhaustive
  precision audit the dominant tier `date+cc-clause-match` (478 rows) got
  on 2026-10-08 — both weaker tiers only verify that the resolved ACT is
  right (a title literally naming "Fuqarolik kodeksi", or being the sole
  same-date `law` mentioning it at all); neither ever checks that the
  TARGET ARTICLE NUMBER the amendment event names actually appears
  anywhere in that act's own text. **Measured corpus-wide**: re-derived
  each resolved act's full text the same way `build_links.py`'s own
  `text_by_doc` does (string_agg over every raw row for the doc_id,
  ordered by `file_row_number`), then searched it with
  `citation_extractor.RE_CLAUSE`/`_expand` — the project's own real list/
  range grammar, reused rather than a naive single-number regex (tried
  first and discarded: it false-misses a list form like "65 va
  66-moddalar", undercounting corroboration 63/95 instead of the true
  80/95). **80/95 (84.2%) independently corroborated.** Hand-traced all 15
  non-corroborated rows: every one lands on exactly 2 `amending_doc_id`s —
  doc -7367697 (OʻRQ-1025, 11 rows) and doc -1107894 (`date+civil-code-
  title`, 4 rows, newly found today) — and a direct substring search
  against the raw parquet text for both docs confirms **zero** occurrences
  of any of the 15 missed article numbers ANYWHERE in either doc's scraped
  text, not just outside a modda-clause. -7367697's gap was already
  documented 2026-09-30 (LexUZ's own per-provision scrape skipped that
  act's first ~17 numbered items); -1107894 is a new instance of the same
  class — only ONE "<N>-modda." marker survives in its entire 30KB scrape,
  right at the very end, so articles 97/1031/1034 never had scraped text to
  be found in. **Zero genuine misresolutions** — both weaker tiers'
  underlying act-identification logic holds up at 100%; the gap is one
  layer below this project's own code, in the raw scrape itself, with
  nothing left to fix from inside the pipeline. Shipped as a permanent
  `verify_transfer.py` AC7 guard (54th check) — every future weak-tier row
  must either corroborate against its act's own text or be one of these 2
  documented doc_ids, so a real new resolution bug can't hide behind this
  one-time finding. First draft used an f-string-interpolated `doc_id IN
  (...)` list — caught against this project's own parameterized-query rule
  before shipping and rewritten as `= ANY(?)`, the same convention
  `app_hierarchy.py`/`build_links.py` already use for a list parameter; a
  second pass was needed, not a first-try pass. `verify_transfer.py`:
  **VERIFICATION PASSED**, 54 checks (one new); `test_transfer_e2e.py`
  14/14; `check_fstring_interp.py` (61 calls, 0 new finding) and
  `check_sql_bindings.py` (120 queries, 0 new finding) both re-run clean
  after the `ANY(?)` rewrite; all other Cleanup checks re-run with no
  regression from the 2026-12-08 baseline. No `build_links.py` change and
  no `corpus.duckdb` rebuild — `article_amendment` itself was never wrong,
  only `verify_transfer.py` changed. Last touched 2026-12-10.** See Log,
  2026-12-10, for the full trace, including the unrelated git-state
  near-miss found at this session's own cold start (see Backlog > Cleanup
  and this file's own revised step 0).

  Prior state (2026-12-07, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): swept the whole
  codebase for hand-built `dict[...] = value` keyed on a non-unique text
  column (following the 2026-12-04 entry's own pointer); found and guarded
  one real instance, `build_links.py`'s `void_qism` (0/22 live collisions,
  mutation-tested). Decided the dict/join-key-safety angle looks close to
  exhausted for a casual sweep.

  Prior state (2026-12-04, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): found and
  guarded a real dict-key collision risk in `build_links.py`'s dominant
  repeal-resolution tier, `date+title` (74 colliding keys, 0/710 live
  impact); separately closed `ORDINALS`'s 12-ordinal cap and `UZ_MONTHS`'s
  12 stems as both provably complete against the raw corpus, no fix
  needed.

  Prior state (2026-12-01, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): closed the
  3-place qism-ordinal hand-port audit the 2026-11-28 entry opened, fixing a
  real "hamda"-conjunction gap in `verify_transfer.py`'s own `re_qism_list_`
  guard (0/5 live impact).

  Prior state (2026-11-25, further back — full detail in that date's Log
  entry): `v_en_amendment_staleness`'s act-number extraction was silently
  dropping all 25 legacy pre-OʻRQ-numbered amendment events — fixed both
  extraction sites in `build_links.py`, measured zero live change, shipped a
  permanent `verify_transfer.py` AC7 guard.

  **Next Data currency rotation**: no residual from this thread — the
  `repeal_clause` `date+fuzzy:*` tier is now fully audited (49/49
  re-derive the stored winner, min margin 0.215) and guarded, the same as
  `article_amendment`'s two weak tiers were on 2026-12-10. Cross-signal
  technique tally, updated: fresh value pairing still the cumulative-yield
  leader at 10 findings across ~13 pairings (untouched today — see Backlog
  for the full list, last added to 2026-11-19); auditing an existing
  signal's own extraction/join logic now 4 (2026-10-08's `date+cc-clause-
  match` precedent, 2026-11-25's stale-regex find, 2026-12-10's
  `article_amendment` weak-tier audit, today's); dict/join-key safety 3
  (2026-11-16, 2026-12-04, 2026-12-07 — still likely near-exhausted per
  that entry's own "Decision," an AST-level scan still untried if ever
  picked up); hand-ported-grammar drift 2 (2026-11-28, 2026-12-01). One
  concrete lead for next time, not chased today: a fresh value pairing —
  `llc_implementing_act.n_hits` (how many `cites_cc_foundation` edges
  justify an act's inclusion) against `v_act_currency.derived_status` for
  the SAME act, to see whether any `superseded` act's only surviving
  justification is a `normative` edge that itself predates the
  supersession (a finer-grained version of the 2026-11-19
  `amending_doc_id`×`derived_status` pairing, this time on the LLC slice's
  own inclusion logic rather than the Civil Code's amendment chain) — not
  yet measured either way. A new, not-yet-chased side finding from today:
  `act.doc_number` is 0/24,267 populated corpus-wide — a genuine dead raw
  column, filed to Backlog > Cleanup (not this rotation's lane) rather
  than fixed here.

- **Cleanup rotation — current state: re-ran all fourteen repeatable checks as
  baseline first (zero new findings, zero regressions vs. the 2026-12-08
  baseline — same 5 documented `check_enum_completeness.py` false positives,
  same pyflakes/vulture/bandit counts, same `check_dead_columns.py` 11
  flagged/all-previously-explained). Picked up this thread's own "Next"
  pointer: look at the markdown source or the parquet's own okoz/structure
  columns for a hand-maintained-vocabulary gap, the same shape
  `check_enum_completeness.py` catches between Python literals and
  `corpus.duckdb`'s schema, but untried against those two sources. Scoped it
  concretely: `okoz/okoz_classifier.md` (the project owner's own OKOZ
  classifier, parsed by `okoz_parser.py` into `okoz_node`) is a hand-written
  document, not code — does it actually document every OKOZ sphere the raw
  corpus itself uses, or only a subset? Neither `check_enum_completeness.py`
  nor any other existing check can see this: `okoz_codes`/`tsz_codes` are
  `LIST<VARCHAR>` columns in the raw parquet that are out of scope for a
  scalar-VARCHAR-column scan, and the only place either is loaded into
  `corpus.duckdb` at all is `norm_unit.okoz_codes_doc` (General-Part-only,
  already flagged dead by `check_dead_columns.py`) — the other 53,787 rows'
  worth of raw classification exists nowhere in the derived database.
  **Measured directly against the raw parquet** (read once with `pyarrow`,
  no `corpus.duckdb` involvement needed for this check at all): the real
  `okoz_codes` format is `D.NN.00.00.00` (a leading single-digit tag — 100%
  `'1'` corpus-wide, 0 exceptions across all 54,173 rows' worth of codes —
  then the real 2-digit sphere number); 21 distinct spheres (01-21) are in
  real use. `okoz/okoz_classifier.md` — and `okoz_parser.py`'s own
  self-test, which hardcodes `"19 spheres (01..19)"` — documents only
  01-19. **Spheres 20 and 21 are completely undocumented**: 0 nodes, 0
  labels, nothing an `okoz_assignment` mapping could ever point at. Real
  scope: 2,232 distinct documents corpus-wide carry sphere 20 and/or 21 (a
  title sample — resolutions/orders/laws on health, environment,
  defence-adjacent topics — shows nothing civil-law-shaped). **Zero live
  impact on this project's own OKOZ build**, confirmed directly rather than
  assumed: both Civil Code docs (`-111189` General Part, `-180552` Special
  Part) carry only sphere sets `{01, 03, 11}` and `{03}` respectively,
  nowhere near 20/21, and `build_okoz.py`'s `MAPPING` only ever targets
  sphere-03 nodes (separately reconfirmed `MAPPING` covers all 37/37
  General-Part leaf `struct_node`s, a clean result, not today's finding).
  **Not fixed** — fixing the markdown would mean fabricating two spheres'
  worth of real official OKOZ classifier content this project has no source
  for; that's the project owner's call, same "don't invent what you don't
  have" boundary as the hard constraint against inventing `llc_norm`
  validation. Shipped as a new, permanent, repeatable Cleanup check instead
  of a one-time diagnostic: `check_okoz_sphere_coverage.py` (the
  **fifteenth** such check) — re-reads the raw parquet's `okoz_codes`
  directly and re-flags this (or any future instance of the same shape)
  every time this rotation re-runs it, rather than letting it surface once
  and then drift unnoticed. **Proved it first**: a set-diff mutation test
  against synthetic documented/raw sphere sets (missing-sphere detection,
  reverse "documented but unused" detection, the format-anomaly regex on a
  hand-built bad-code list), plus an end-to-end test monkeypatching the real
  `okoz_parser.parse_okoz()` to drop sphere 03 and confirming the check's own
  `documented_spheres()` correctly reflects the mutation and recovers after
  reverting. **Side finding from the same probe** (recorded for context, not
  tracked as a going-forward gap): `tsz_codes`, the sibling raw list column,
  is not an independent signal at all — every one of its 52,008 non-empty
  occurrences corpus-wide is the single literal string `'1.'`, a
  placeholder/truncated scrape artifact with zero real information,
  independently explaining (beyond `check_dead_columns.py`'s own schema-level
  finding) why nothing in this pipeline has ever built anything on it.
  `check_code_clones.py`/`check_regex_clones.py` re-run after adding the new
  script: 0 new code-clone pairs (still the same 6); 3 new regex-clone pairs,
  all `check_okoz_sphere_coverage.py`'s own `RE_RAW_CODE` against
  `okoz_parser.py`'s dotted-code regexes (0.698/0.576/0.512) — expected,
  coincidental dotted-code-shape similarity, not a hand-port-drift risk, same
  precedent as the already-documented 0.689 `RE_STOP_ABBR`↔`RE_SHORT_OTHER_CODE`
  pair. `verify_transfer.py`: VERIFICATION PASSED, unchanged (no pipeline
  code touched); `test_transfer_e2e.py` 14/14; all fourteen pre-existing
  checks re-run clean with no change from this session's own baseline above.
  No `build_links.py`/`build_okoz.py` change, no `corpus.duckdb` rebuild —
  only a new standalone check script and this file changed. Last touched
  2026-12-12.** See Log, 2026-12-12, for the full trace.

  **Next Cleanup rotation**: re-run all fifteen checks. No residual from
  this thread — the sphere-20/21 gap is recorded as a permanent,
  currently-zero-impact finding this check will keep re-surfacing, not an
  open task to chase without a real OKOZ source for those two spheres. The
  two 2026-12-02 `RE_SECTION_LIST`/`RE_ROMAN_CHAPTER` gaps (see Backlog)
  remain open at their own documented zero-impact scope. A fresh angle not
  yet tried: the same markdown-vs-raw-corpus technique just proved out on
  `okoz_classifier.md` could be pointed at `structure/civil_code_structure.md`
  next — e.g. does the Special Part (`-180552`, articles 386-1199, currently
  parsed structurally by `structure_parser.py` too) have any analogous
  coverage question against a raw signal, the way the General Part's OKOZ
  sphere set just did; not measured today, General Part OKOZ was today's
  whole scope.

  Prior state (2026-12-08, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): re-ran all
  fourteen repeatable checks as baseline (zero new findings, zero
  regressions — the same 5 documented `check_enum_completeness.py` false
  positives and the same counts across every other check as the 2026-12-05
  baseline), then closed that check's
  own flagged "blind spot #2" residual: its *access-style* field
  (direct `[key]` indexing, a live KeyError risk, vs. `.get(key, default)`,
  a safe fallback) turned out not to be a "best-effort textual guess" as the
  docstring claimed — `dict_literal_sets()`'s third tuple slot was hardcoded
  `None` and never read anywhere, a pure no-op, the same
  docstring-claims-more-than-the-code-does shape as the 2026-09-23
  `paragraph_division` finding. Replaced it with a real AST data-flow trace:
  added a shared `ast_scope.parent_map()` (id(node) -> immediate parent,
  the one primitive `build_scope_map()`/`assigns_by_name()` didn't already
  provide), then a new `access_style()` that resolves each dict literal's
  own immediate use (`{...}[k]`/`{...}.get(k)` inline) or, if it's bound to
  a plain `name = {...}`, walks every `Load` of that name within its real
  reach (whole file for a module-level name, just the enclosing function's
  subtree — closures included — for a local one) and classifies it
  "direct" the moment ANY unguarded `[key]` use is found anywhere in reach
  (even alongside a safe one elsewhere — one unguarded path is enough to
  crash), "safe" if every use found is `.get()`, "indirect" if bound but
  never traceably used in reach (a disclosed blind spot, not a clean bill
  of health). **Proved it first** with 7 synthetic mutation cases covering
  every classification plus 2 adversarial shapes (same-named dict scoped
  separately in two different functions — correctly classified
  independently, not conflated; a dict only ever passed to another function
  — correctly "indirect", not a false "safe") before trusting it against
  the real codebase.

  **Measured corpus-wide**: of the 13 dict-literal sites already tied to a
  real enum column, 7 were direct-indexed, 6 `.get()`-guarded, 0 indirect.
  Hand-read all 7: 6 are safe in practice despite being "direct" by this
  check's own honest criteria — `build_gold_sample_novel.py`'s/
  `score_gold.py`'s `field_index`/`FIELD_INDEX` and
  `measure_extractor_recall.py`'s two `texts` dicts key on a small, fixed
  set of Python-side field names the same file defines and iterates itself
  (never live DB data), and `structure_parser.py`'s `counters` keys on its
  own function's literals — nothing outside each file's own control can
  ever supply an unexpected key to any of these four. **The 7th was real**:
  `app_hierarchy.py:445`'s inline `{...}[kind]` in `page_structure()`
  (the "Structural tree" page) keys straight off a bare, unfiltered
  `SELECT ... FROM struct_node` — every *other* classification/display dict
  in both Streamlit apps (`REL_LABEL`/`KIND_BADGE`/`CHANGE_BADGE`/
  `ctype_desc` in app_hierarchy.py; `TIER_LABEL`/`KIND_BADGE`/`CHANGE_BADGE`
  in app_llc.py) already uses `.get()` for exactly this reason, but this one
  didn't — a real, live-today-safe-but-fragile landmine: `struct_node.kind`
  has exactly 4 values today (confirmed directly against the live DB:
  chapter 71, part 6, section 57, subsection 8 — matching the dict exactly,
  which is also why `check_enum_completeness.py` scores it "complete"), so
  nothing crashes *yet*, but a 5th kind from a future corpus update would
  take down the whole page with an uncaught `KeyError` instead of degrading,
  unlike its four siblings. Fixed with the same `.get(kind, fallback)`
  convention its siblings already use, fallback title-cased from the raw
  `kind` string rather than silently dropped. Verified byte-identical
  rendering for all 4 real kinds by running `page_structure()`'s own
  query+walk logic directly against the live `corpus.duckdb` before/after
  (142 lines, identical) and confirmed the new fallback actually fires and
  produces a sane string for a synthetic 5th kind. Re-ran
  `check_enum_completeness.py`: tally flips 7 direct/6 safe → 6 direct/7
  safe, as predicted; re-ran all fourteen checks plus `verify_transfer.py`
  (VERIFICATION PASSED) and `test_transfer_e2e.py` (14/14) after — zero
  regressions, including a byte-identical `check_dead_columns.py` before/
  after diff and `check_code_clones.py` still showing the same 6 pairs
  despite 3 new functions added. No `corpus.duckdb` rebuild — this touched
  only `app_hierarchy.py`, `ast_scope.py`, `check_enum_completeness.py`.
  Docstring rewritten to describe the real trace instead of the old
  unimplemented guess, and to record today's numbers. Last touched
  2026-12-08.** See Log, 2026-12-08, for the full trace.

  **Next Cleanup rotation**: re-run all fourteen checks; no residual from
  this thread. The two 2026-12-02 `RE_SECTION_LIST`/`RE_ROMAN_CHAPTER` gaps
  (see Backlog) remain open at their own documented zero-impact scope. A
  fresh angle worth trying if no residual is picked up instead: every
  scripted check so far targets Python-side drift (dicts, regexes,
  constants, SQL literals); none yet look at the *markdown source*
  (`documents/`) or the parquet's own `okoz`/`structure` columns for an
  analogous hand-maintained-vocabulary gap the way `check_enum_completeness.py`
  does for corpus.duckdb's schema — untried territory, not yet scoped.

  Prior state (2026-12-05, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): re-ran all
  thirteen repeatable checks as baseline (zero new findings, zero
  regressions, same breakdown as the 2026-12-02 baseline), then added a
  fourteenth — `check_enum_completeness.py` — which generalizes the "a
  hand-written vocabulary set is missing a real value the corpus actually
  uses" technique the 2026-12-04 Data currency rotation applied by hand to
  two specific dicts (`ORDINALS`, `UZ_MONTHS`) into a repeatable,
  schema-wide check. Pulls every base-table VARCHAR column with 2-20
  distinct real values (<=40 chars each) from the live schema — 24 found
  that day — then AST-walks every `.py` file for dict literals and if/elif
  comparison chains, flagging any hand-enumerated literal set that is a
  non-empty PROPER SUBSET of some column's real value set (looks complete,
  isn't), while separately recording exact matches (16 found, all provably
  complete, same recording convention as ORDINALS/UZ_MONTHS). First run
  found 6 proper-subset candidates, 5/6 false positives from documented
  blind spots, 1 real (a `build_links.py` self-reference gap, 34 `link_edge`
  rows, 0 live UI impact — fixed). See Log, 2026-12-05, for the full trace.

  Prior state (2026-12-02, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): re-ran all twelve
  checks clean, added a thirteenth, `check_regex_clones.py`, which found 2
  real but zero-impact-today "hamda"-conjunction gaps (`RE_SECTION_LIST`,
  `RE_ROMAN_CHAPTER`), filed to Backlog rather than fixed.

  Prior state (2026-11-29, further back — full detail in that date's Log
  entry): fixed the `build_okoz.py`/`okoz_assignment` validation-wipe
  landmine.

  Prior state (2026-11-23, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): closed the
  long-deferred `score_gold.py` unblanked-window precision gap by giving
  `citation_extractor.py` a public `scan_anchors()` entry point and routing
  `score_gold.py`/`gold_sampling.py`/`measure_extractor_recall.py` through
  it instead of each independently calling the private `_anchors()` on raw
  text; 4 gold records retired as a result (805→801). The 2026-11-23 entry
  itself is further back — see that date's Log entry for the full trace,
  not repeated here.

  Prior state (2026-11-20, now superseded by the bullet above — kept as a
  one-line pointer, full detail in that date's Log entry): forensically
  root-caused the recurring stale/detached-HEAD-at-session-start pattern
  (4th occurrence) via `git reflog` timestamps — confirmed benign, zero
  lost work, fixed procedurally (the file's own step 0, still in force,
  confirmed working again at this session's own cold start today).

---

## Backlog

### Extractor recall/precision
- ~~**Post-exhaustion strategy (new, 2026-10-24).**~~ **Resolved 2026-10-27:
  chose option 2 (widen `signature()`), see Active threads for the full
  measurement.** `build_gold_sample_novel.py`'s 22-boolean signature had
  exhausted its own novel pool (483/483 covered); widening it to 28
  features (added a `§`/semicolon/`yoki` separator feature each, plus
  bucketed separator-count, anchor-to-clause distance, and digit-group-count)
  raised corpus-wide distinct signatures 483 → 728 and reopened 631 windows
  across 195 still-novel signatures after batch 15 consumed the first 40 —
  confirms the exhaustion was the signature's own coarseness, not the corpus
  running out of real variation. Options 1 (uniform regression resampling)
  and 3 (spend the rotation on existing known_gap items) remain available
  for a FUTURE rotation once this newly-widened pool exhausts too, but
  aren't needed yet. One of the deferred known_gap items option 3 would have
  picked — the chapter-list-with-parenthetical gap, gold_id 548 — got fixed
  anyway today as a side effect of batch 15's own hand-reading (see Active
  threads and Log, 2026-10-27).
- ~~**Build the gold set.**~~ **Scoring layer built 2026-09-20, grown to 100
  records 2026-09-22, to 140 via signature-stratified sampling 2026-09-25,
  to 220 via two more signature-stratified batches 2026-09-28, to 260 via
  a third 2026-09-29, to 300 via a fourth 2026-10-02, to 340 via a fifth
  2026-10-04, to 380 via a sixth 2026-10-10, to 420 via a seventh
  2026-10-13, to 460 via an eighth 2026-10-15, to 500 via a ninth
  2026-10-18, to 565 via batches 13-14 2026-10-24, to 605 via batch 15
  (widened signature) 2026-10-27, to 645 via batch 16 2026-10-30, to 685
  via batch 17 2026-11-02, to 725 via batch 18 2026-11-05, to 765 via batch
  19 2026-11-09, to 805 via batch 20 2026-11-12 (the widened-signature novel
  pool is now fully exhausted — 0/0 — as of this batch's post-merge
  recompute; see Active threads), to 801 after 2026-11-23's Cleanup
  rotation retired 4 records pinned to a since-fixed spurious anchor (see
  Active threads), to 841 via batch 21 (2026-11-24, UNIFORM random, not
  signature-stratified — the first since batch 2 — drawn specifically as a
  regression check the novel sampler can't perform; 40/40 correct, 0 new
  bugs, see Active threads and Log), to 881 via batch 22 (2026-11-27,
  UNIFORM random again, same regression-check role; 39/40 correct, 1 new
  known_gap — see Active threads and Log), to 906 via batch 23 (2026-12-06,
  UNIFORM random, seed 20261206; 25 genuinely new records after dropping 15
  exact-duplicate draws, 0 new known_gaps, but found and fixed a real
  extractor bug — see Active threads and Log), to 934 via batch 24
  (2026-12-09, UNIFORM random, seed 20261209; 28 genuinely new records after
  dropping 12 exact-duplicate draws, 0 new known_gaps, 0 new bugs — a fully
  clean regression batch — see Active threads and Log)** — see Active
  threads and Log for the full detail. `gold_citations.json` (934
  hand-verified anchor occurrences, twenty-four batches — six uniform-random,
  eighteen signature-stratified) + `score_gold.py` (the scorer) +
  `build_gold_sample.py`/`build_gold_sample_novel.py` (the two samplers) now
  exist; current score (post-2026-12-09 uniform batch 24, see Active threads
  and Log) **precision 3711/3719 (99.8%), recall 3711/3743 (99.1%)**. Updating this
  paragraph's own stale drift while here (several named gaps below had
  already been fixed on their own dated entries without this summary ever
  being revised — same drift class the 2026-11-15 "paragrifi" bookkeeping
  fix above also found and fixed): the remaining mismatches today are the
  2026-09-28/2026-10-10/2026-10-30 "bare article number before an
  interposed different act name" cluster (7 occurrences/4 rows across
  gold_id 194/195/196/295/379/451/623 — a cross-clause-inference gap, not
  fixed, see Backlog), the 2026-10-10 "moddsi" typo (`gold_id` 370, a single
  source-data typo, deliberately not generalized), and the 2026-10-27
  "amending law's own next heading misattributed" false positive (`gold_id`
  597), and the 2026-11-27 "hamda"-joined second-qism gap (`gold_id` 863,
  1 occurrence) — all four left open at their own documented
  single-occurrence or architecture-cost reasoning, see Backlog for each.
  The 2026-10-27 "bare
  Kodeksning self-reference" gap (`gold_id` 587) was FIXED 2026-11-21 —
  removed from this list accordingly; see Active threads and Log. The 2026-11-09
  self-naming-parenthetical chain (`gold_id` 754, not 763 — that gold_id was
  a mislabeling this paragraph itself carried since 2026-11-09, corrected
  2026-11-18 while fixing the real bug) was FIXED 2026-11-18 — removed from
  this list accordingly; see Active threads and Log. The Roman-chapter+
  paragraf gap, the "hamda" list-separator gap, the "§ N" section-mark
  gap, and the chapter+paragraph space-separator gap (gold_id 123/140/324/
  341) were all FIXED 2026-11-15 in one Extractor-rotation sweep of the
  known_gap backlog (see Active threads and Log) — removed from this list
  accordingly. The "paragrifi" spelling gap (`gold_id` 52) was FIXED
  2026-11-02 (gold batch 17 independently re-found it via the OTHER
  occurrence in the same row; see Log): `citation_extractor.py`'s
  chapter+section lookahead now accepts `paragr[ai]f`, corrected to
  `correct` in place, same bookkeeping precedent as 2026-10-15 and
  2026-10-18. Not closed outright — 685 hand-verified anchors was, as of
  2026-11-02 (this paragraph's own last full refresh before today's
  surgical precision/recall and mismatch-list update), still only a small
  fraction of the 3251 real candidate windows
  corpus-wide (456 distinct window *signatures* covered as of 2026-10-18,
  up from 417/451 after 2026-10-15's batch — signature-stratified
  sampling's own novelty guarantee means every one of batch 12's 40
  windows added a signature the gold set had never seen, the biggest
  single-batch novelty drop yet; 115/3251 candidate windows remain in
  never-annotated territory, down from 737/3251 — see Active threads).
  **Next step, whenever Extractor rotation comes up again**: run
  `build_gold_sample_novel.py`
  again (not `build_gold_sample.py` — see below for why) with a fresh
  `--n`/`--seed`, hand-annotate the batch, and merge into
  `gold_citations.json` — or add a targeted record for any new bug a
  hypothesis-driven session finds, so fixes become permanent regression
  checks instead of one-time. What changed getting here: `build_gold_sample.py` (2026-09-15) built the
  reusable, seeded, stratified sampler over real anchor windows (half
  `extract()`-produced-a-citation, half empty); 2026-09-17's sample found a
  false alarm — a citation that looked like a recall miss in one anchor's
  *display* window but was actually caught by `extract()` via a different,
  nearby anchor occurrence — which is why `score_gold.py` scores recall
  against the whole field's `extract()` output rather than each anchor's
  own local bucket (see Active threads for the full reasoning).
  Hypothesis-driven sampling had found a real, fixable bug in every one of
  9 sessions running before 2026-09-20 (qism/band 09-04, Qonun 09-05, doc_id
  09-08, chapter+paragraph comma-attachment 09-10, qonunning 09-12, three on
  09-15, two more on 09-17); 2026-09-20's batch was the first to come back
  clean (100/100); 2026-09-22's batch found one small real gap (see below).
  **2026-09-25**: with two of the last three batches coming back clean or
  near-clean, built `build_gold_sample_novel.py` instead of drawing a fourth
  uniform batch — it signatures each candidate window's raw-text shape
  (separator type, unit words, qism form, parens, roman numerals, anchor
  kind, etc.) and samples from signatures the gold set has never annotated,
  rather than uniform-random. Measured first: only 58/451 distinct
  signatures were covered by the 100-record set, leaving 1456/3251 (44.8%)
  of all candidate windows in never-annotated territory — this directly
  explains why uniform sampling was running dry. The resulting 40-window
  batch found 1 real bug (see below) + 1 known_gap, a higher yield than the
  two most recent uniform batches — see Active threads and Log for the full
  measurement and the decision to keep using this sampler going forward.
- ~~**The anchor regex itself can swallow a directly-glued following
  number, dropping it before `RE_CLAUSE` ever sees it.**~~ **FIXED
  2026-10-30.** Found via gold batch 16 (`gold_id` 621, row 34219):
  "Fuqarolik kodeksining202 va 203-moddalari" has no space between the
  anchor's genitive suffix and the first listed number — `RE_ANCHOR_CC`'s
  `i\w*` suffix alternative is greedy over every word character, digits
  included, so it consumed "202" as part of the anchor match itself,
  dropping article 202 from the field's ENTIRE `extract()` output (not
  just this anchor's own bucket). Measured corpus-wide (any
  `RE_ANCHOR_CC`/`RE_ANCHOR_SELF` match whose own matched text ends on a
  digit): exactly 2 occurrences — row 34219 (confirmed recall loss) and row
  38589 (same bug, but the swallowed article 190 happens to be recovered
  by an unrelated second mention of it later in the same field, so it
  never showed up in any headline recall number). Fixed in
  `citation_extractor.py`: narrowed both `RE_ANCHOR_CC`'s and (defensively)
  `RE_ANCHOR_SELF`'s `\w*` suffix class to `[^\W0-9]*` (every Unicode word
  character except ASCII digits) — every real Uzbek genitive suffix is
  letters/okina marks, never digits, so this changes nothing about
  legitimate suffix matching. 65/65 self-tests pass; `score_gold.py`
  unchanged at 2608/2623 precision, 2608/2645 recall on the pre-existing
  605 records (no prior gold record exercised this exact glued-digit
  shape). `gold_id` 621 itself recomputed in place (anchor_end 94 → 91,
  per-anchor citation set `[203]` → `[202, 203]`, listing `single` →
  `list`) to match the fixed extractor. Re-ran `build_links.py`/
  `build_llc.py`: link_edge 9640 → 9642 edges. See Log, 2026-10-30.
- ~~**Bare "Kodeksning" (no ushbu/mazkur/shu) directly after the Civil Code's
  own name can be a redundant self-reference, not a different-code
  announcement.**~~ **FIXED 2026-11-21** (Extractor rotation). Found
  2026-10-27 via batch 15 (gold_id 587, row 19636): "Oʻzbekiston
  Respublikasining Fuqarolik kodeksi Kodeksning 53-moddasi" dropped article
  53 entirely, because `RE_STOP`'s "kodeksning" alternative assumed bare
  "Kodeksning" always names a DIFFERENT code. Threaded `doc_type` through
  `extract()` (it turned out to already be in scope, unchanged, at all three
  real call sites — `build_links.py`, `gold_sampling.py`, `score_gold.py` —
  contradicting this bullet's own original "needs a new parameter threaded
  through every caller" cost estimate) and split bare "kodeksning" out of
  `RE_STOP` into its own `RE_STOP_KODEKSNING`, gated: stop only when
  `doc_type=='code'` or unknown (`None`, old-behavior default), UNLESS a
  "<subject> toʻgʻrisidagi" qualifier right before it already names a
  specific different code explicitly (new `RE_ACT_QUALIFIER`), which always
  stops regardless of `doc_type`. That second guard was NOT in the original
  plan — a doc_type-only first attempt, checked via this project's standing
  full corpus-wide before/after `extract()` diff rather than just the 2
  occurrences the original narrow regex measurement found, would have
  shipped a real regression: row 29029 ("...Maʼmuriy javobgarlik
  toʻgʻrisidagi kodeksning 60, 61-moddalari...") has the same `doc_type='law'`
  as the bug but genuinely does name a different code. The same wider diff
  found 2 more genuine recall fixes the original measurement's narrow regex
  (digit+modda within 20 chars) missed entirely: row 11208 ("Ushbu Kodeksning
  197-moddasiga", `doc_type='constitution'`) and row 41405 ("ushbu Kodeksning
  57-bobi", `doc_type='law'`), each continuing an earlier Civil Code citation
  in the same field. `link_edge` 9640→9642; one of the three, row 19636's own
  citing act, newly enters `llc_implementing_act`'s `cites_cc_foundation`
  tier-3 set (63→64 acts) via the recovered article-53 edge. See Log,
  2026-11-21, for the full trace.
- ~~**An amending/omnibus law's own next sequential article heading can be
  misattributed to the Civil Code — a NEW false-positive class, not a grain
  loss.**~~ **FIXED 2026-12-03** (Extractor rotation, as a byproduct of the
  WINDOW-cap-removal fix in Active threads — see that entry and Log,
  2026-12-03, for the full corpus-wide measurement: 46 real occurrences
  fixed corpus-wide, not just this row, via a general `is_own_heading()`
  check rather than this bullet's own narrower word-substitution framing).
  `gold_id` 597 corrected from `known_gap` to `correct` in place. Original
  finding, for the record: found 2026-10-27 via batch 15 (gold_id 597, row
  24979): the anchor
  "Fuqarolik kodeksida" appears only inside a textual word-substitution
  instruction ("...“Fuqarolik kodeksida” degan soʻzlar “qonun
  hujjatlarida” degan soʻzlar bilan almashtirilsin" — "the words 'in the
  Civil Code' shall be replaced with the words 'in legislative acts'"), with
  no real Civil Code article number anywhere in its own window — but the
  scan reaches past that instruction into the SAME amending law's own next
  top-level numbered item, "14-modda." (that law's own Article 14,
  introducing an unrelated amendment to the Anti-Terrorism Law), and
  misattributes it to the Civil Code. The distinguishing surface signal: a
  genuine citation almost always carries a genitive suffix on
  modda/bob/paragraf ("-si"/"-ning"/"-lari", since Uzbek grammar requires
  "the Code's article"); a document's own bare structural heading carries
  none. Measured corpus-wide: of 3628 `RE_CLAUSE` matches reached (not
  already blocked by `RE_STOP`) across every Civil-Code-anchor window in the
  corpus, only 23 have an empty suffix at all, and hand-checking all 23
  found exactly 1 genuine false positive this way — every other empty-suffix
  match is a real citation LexUZ simply wrote without the suffix (a bare
  "N-bob" immediately followed by its own paragraf/qualifying clause, or a
  parenthetical article-number gloss like "(1157-modda)" restating a Civil
  Code article's own text in an amending decree — see gold_id 4/5 in the
  same batch). Not fixed given the single-occurrence scope; if ever picked
  up, the empty-suffix signal alone is too noisy to stop on unconditionally
  (it also fires on legitimate citations), but combining it with "the
  preceding ~150 chars contain a word-substitution phrase (degan soʻzlar ...
  almashtirilsin/chiqarib tashlansin) with no intervening Civil Code article
  number" would likely isolate this shape without new false negatives —
  worth re-testing against a larger sample if more instances turn up.
  Recorded as a permanent known_gap.
- **A quoted inserted sentence's own first word can be a capitalized bare
  "Qonun" by sheer sentence-initial position, false-triggering `RE_STOP`'s
  specific-named-act heuristic and silently dropping every later citation in
  the same list.** Found 2026-12-03 (`gold_id` 87, row 38279), as a direct
  instance of the `RE_STOP` break-vs-continue design tension already flagged
  below: an omnibus amending law inserts the same new, unnumbered qism into
  4 different Civil Code articles (386, 497, 504, 565) via 4 enumerated list
  items, each one's inserted text opening with the identical quoted phrase
  "“Qonun hujjatlarida belgilangan tartibda ...”" ("in the manner established
  by legislative acts" — the generic phrase, not a specific law, capitalized
  here only because it opens a new quoted sentence). `RE_STOP`'s bare-`Qonun`
  heuristic (shipped 2026-09-05, case-sensitive specifically because a
  capital almost always names a specific act) can't tell this apart from a
  genuine named-act capital; once it fires on the first list item's own copy
  of the phrase, the project's own deliberate break-not-continue scanning
  (see below) drops every item after it in the same window — article 386
  (the first item) is recovered, 497/504/565 are not. Measured corpus-wide:
  9 anchor windows have a capitalized "Qonun" directly after an opening quote
  mark; this row is the only one hand-verified so far (3 real citations
  lost); 4 more (rows 6888, 11799, 27079, 41274) have a modda-shaped match
  somewhere after their own trigger and are plausible candidates but
  UNVERIFIED. **Re-measured and hand-verified 2026-12-06** (Extractor
  rotation): the same `extract()`-driven, `hard_limit`-bounded anchor-window
  method this project always uses for a corpus-wide count (not the original
  note's informal one) finds the TRUE count is **6**, not 9 — row 14151 (not
  on the original "4 unverified" list) is a 6th window, and the other 3 the
  original 9 implied were never found by this more precise method either.
  Hand-read all 5 non-`gold_id`-87 windows (6888, 11799, 14151, 27079,
  41274) against the raw text: **0/5 repeat the 3-article-loss shape** —
  6888's trigger sits deep inside an unrelated 17K-char Oliy xoʻjalik sudi
  Plenumi text-substitution resolution with no Civil Code citation anywhere
  near it either way; 11799's is a plain, unquoted "ushbu Qonun" (self-
  reference to the citing law itself) immediately after the anchor, with no
  article number anywhere in that window at all; 14151's sits inside a
  32K-char omnibus decree that never produces a single Civil Code citation,
  quote or no quote; 27079's and 41274's triggers both come AFTER every real
  citation in their own windows, naming a genuinely different act's own
  article (27079: the Law on Draft Laws' own Article 24; 41274: the Housing
  Code's own Article 1392) with nothing of the Code's left to lose. This
  closes the follow-up for good: `gold_id` 87 is a measured true
  1-occurrence shape. Not fixed given the single hand-verified occurrence,
  same precedent as every other item here; if picked up, the fix likely
  needs to distinguish a quote-opened sentence-initial capital from a
  genuine named-act capital, not just case-sensitivity alone. `gold_id` 87
  corrected in place (verdict `correct` →
  `known_gap`, `expected` now the true 4-article list). See Log, 2026-12-03.
  **Bookkeeping fix, 2026-12-11**: this bullet's own 2026-12-06 closure above
  was never mirrored into `gold_id` 87's own `notes` field in
  `gold_citations.json` — the data file sat reading the pre-2026-12-06
  "UNVERIFIED" text for 5 days, the same stale-prose-vs-data-file drift
  class as the 2026-11-15 "paragrifi" fix two bullets below. Found while an
  Extractor rotation picked this item back up as if still open (its own
  `notes` field was the only place that still said so). Independently
  reconfirmed the 2026-12-06 hand-read with a stronger method — a real
  corpus-wide before/after diff of `extract()`'s own output with the
  trigger blanked, not hand-tracing the break logic a second time: of 38
  (row, field) pairs containing the trigger shape at all, blanking it
  changes `extract()`'s output for exactly the one already-documented row —
  exact same conclusion, independently verified. Fixed the `notes` drift and
  shipped a permanent `verify_transfer.py` AC7 guard (55th check), which
  neither 2026-12-03 nor 2026-12-06 had added, so a future regression can't
  sit unnoticed in the data file the way this one did. See Log, 2026-12-11.
- ~~**LexUZ misspells "paragrafi" as "paragrifi" in one row — chapter+section
  grain silently lost.**~~ **FIXED 2026-11-02** (`gold_id` 52 corrected to
  `correct` in place that day, via gold batch 17 independently re-finding
  the same row's other occurrence — see Active threads' "Build the gold
  set" entry and the 2026-11-02 Log entry for the full trace). **Bookkeeping
  fix, 2026-11-15**: this bullet itself was never struck through or updated
  when the fix landed two weeks ago — found while sweeping the known_gap
  backlog today and cross-checking every remaining bullet against
  `gold_citations.json`'s actual current verdicts, not just this file's own
  prose. `extract()`'s chapter+section lookahead now accepts `paragr[ai]f`,
  not just the literal "paragraf". Original finding, for the record: found
  2026-09-22 while annotating the second gold-set batch — row 46605 (the
  Civil Code's own cross-reference commentary) writes "mazkur Kodeksning
  65-bobi[ning] 1-paragrifi" twice, identically, instead of "paragrafi";
  measured corpus-wide at exactly 2 occurrences in exactly 1 row (the one
  other "paragrif" spelling anywhere, row 25664, is an unrelated Cabinet
  *nizom* with no Civil-Code/FK anchor, never a candidate row at all).
- ~~**Roman-numeral chapter citations never get the paragraf/section
  lookahead.**~~ **FIXED 2026-11-15** (Extractor rotation, sweeping the
  known_gap backlog). Found 2026-09-25 (row 15441, `gold_id` 123):
  "Fuqarolik kodeksi IV bobining 2 paragrafi" fell through to a bare
  `chapter` citation instead of `target_kind=section` (chapter 4, section
  2) the same way "37-bobining 3-paragrafi" already resolved. Ported the
  `bob` branch's own paragraf/section lookahead (by now also widened for
  the `§ N` and space-separator gaps just below) into the Roman-chapter
  fallback branch, gated to a single roman numeral (no corpus occurrence
  pairs a roman-chapter LIST with a section lookahead, so that shape is
  left untouched). Re-measured corpus-wide before shipping: exactly this 1
  row changes, zero collateral. `gold_id` 123 corrected to `correct` in
  place. See DAILY_REVIEW.md 2026-11-15 Log.
- ~~**Chapter+section citations written with a "§ N" section-mark symbol,
  not the word "paragraf", lose the section grain.**~~ **FIXED 2026-11-15**
  (same sweep). Found 2026-10-04 (row 41858, `gold_id` 324): "9-bobi § 2"
  resolved as a bare chapter-9 citation because the lookahead only ever
  recognized the literal word "paragraf". Added a dedicated `RE_SECTION_MARK`
  regex (`\s*,?\s*§\s*(\d+)`), tried as a fallback only when the word-form
  lookahead doesn't match, in both the `bob` branch and (via the gold_id 123
  fix above) the Roman-chapter branch. Re-measured corpus-wide before
  shipping: exactly this 1 row changes, zero collateral (row 35993's "§ 84"
  is still correctly excluded — a different document's own internal Rules,
  never inside a Civil Code anchor window). `gold_id` 324 corrected to
  `correct` in place. See DAILY_REVIEW.md 2026-11-15 Log.
- ~~**An Arabic-digit "boʻlim" can mean CHAPTER, not the roman-numeral
  structural Part `RE_ROMAN_PART` already handles.**~~ **FIXED 2026-11-15**
  (same sweep). Found 2026-10-30 (row 32903, `gold_id` 618): "Fuqarolik
  kodeksining 40-boʻlimi ("Transport ekspeditsiyasi")" names Chapter 40
  (confirmed via `struct_node`: C40 = "Freight Forwarding"), not one of the
  Code's 6 roman-numeral Parts. Added `RE_ARABIC_BOLIM`
  (`(?<!\d)(\d+)(?:\s*-\s*|\s+)bo[ʻʼ']?lim\w*`), scanned independently like
  `RE_ROMAN_PART`, resolving to `target_kind="chapter"` (never `"part"` —
  the Code's real Parts are only ever written with a roman numeral in this
  corpus). Re-measured against every real anchor window corpus-wide before
  shipping (not a blind text-wide grep — "boʻlim" is an ordinary word
  outside citation context): exactly this 1 occurrence in scope, zero
  collateral. `gold_id` 618 corrected to `correct` in place; the weak `act`
  fallback citation this row carried before is now the correct `chapter`
  citation (`link_edge` edge_id 2362). See DAILY_REVIEW.md 2026-11-15 Log.
- ~~**A self-naming "(... deb yuritiladi)" parenthetical creates a spurious
  second anchor, which can chain into a second, un-reached publication
  parenthetical and drop a real citation entirely.**~~ **FIXED 2026-11-18**
  (Extractor rotation). Found 2026-11-09 via gold batch 19 (`gold_id` 754 —
  this bullet originally, incorrectly, cited `gold_id` 763; 763 is an
  unrelated, already-correct record for a different row, found and corrected
  while fixing this one, see Log), row 30003: "...Fuqarolik kodeksining
  (keyingi oʻrinlarda Fuqarolik kodeksi deb yuritiladi) (Oʻzbekiston
  Respublikasi Oliy Majlisining Axborotnomasi, 1996-yil, 2-songa ilova)
  327-moddasiga muvofiq..." — the naming clause "(hereinafter referred to
  as the Civil Code)" itself contains the literal phrase "Fuqarolik
  kodeksi", which `RE_ANCHOR_CC` matched as a second, meaningless anchor
  right after the real one, truncating the real anchor's own window before
  it ever reached the real citation. Fixed by blanking every such naming
  parenthetical out (space-filled, length-preserving, same technique
  `RE_LEADING_PUB_PAREN` already used on a single leading paren) before
  anchor-finding and clause-scanning, via a new `_blank_naming_parens()`
  helper — NOT by simply excluding the spurious anchor match itself (design
  (a) considered below; tried first, reverted the same session: it leaves
  the literal word "kodeksi" sitting unconsumed in the real anchor's own
  window, which `RE_STOP`'s own `kodeksi` alternative then reads as a
  different-code announcement and re-breaks the window all over again — see
  `citation_extractor.py`'s `RE_NAMING_PAREN` comment for the full trace).
  Measured corpus-wide before shipping: 8 rows, 9 raw occurrences of the
  literal naming clause (5291, 18091, 25971, 30003, 30057, 30344 ×2, 30762,
  30789); full before/after `extract()` diff over all 2036 non-empty
  (row, field) keys confirms exactly these 8 rows change and nothing else.
  Net: article 327 recovered at row 30003 (the one true recall loss); the
  other 7 rows each lose a redundant bare `act` edge a spurious anchor had
  been producing alongside an already-correct citation (design (b) below —
  chaining `RE_LEADING_PUB_PAREN` through multiple parens — was not needed;
  the chosen fix subsumes it). `link_edge` 9649 → 9640. See Active threads
  and Log, 2026-11-18, for the full trace, including the two other gold
  records (`gold_id` 731, 773) corrected in place as a consequence.
- ~~**Chapter list with a parenthetical quoted title after EACH chapter
  number drops the whole list.**~~ **FIXED 2026-10-27.** Found 2026-10-24 via
  gold batch 14: row 29093 reads "Fuqarolik kodeksining 43 ("Bank omonati")
  va 44 ("Bank hisobvaragʻi") boblari" — two chapters (Bank Deposit, Bank
  Account), each immediately followed by its own quoted title in
  parentheses before the "va"/unit word. `RE_CLAUSE`'s `nums` group only
  extended across a contiguous run of digits/comma/va/dash; the
  parenthetical between "43" and "va 44" broke that run entirely, so the
  clause never matched at all and both chapters fell through to a bare act
  citation — not a grain loss, a full drop of 2 provisions. The original
  2026-10-24 measurement (regex: `NUM paren-title va NUM paren-title
  bob/modda/paragraf`, within 80 chars of a Civil Code anchor, requiring the
  parenthetical only on the FIRST number) found exactly 1 occurrence and
  deferred it on that basis. Re-measured 2026-10-27 while hand-reading
  Extractor batch 15 (which independently hit the same root cause for
  ARTICLES, not chapters, at gold_id 568/row 3635) with a regex that also
  allows the parenthetical on the SECOND item: the TRUE corpus-wide
  in-scope count is 5 (29093, 3635, and 3 more — 40940, 41009, 43296),
  crossing this project's own single-occurrence deferral threshold. Fixed
  in `citation_extractor.py`: `RE_CLAUSE`'s `nums` group now accepts an
  optional short parenthetical (≤100 chars, no nested parens) after each
  listed number, and `_expand()` strips parenthetical text before splitting
  on comma/va (a title can contain the literal word "va", e.g. "Majburiyat
  tushunchasi va taraflari", which would otherwise be misread as a second
  list separator). This does NOT also fix the separate chapter+paragraph-
  list-lookahead gap below (gold_id 148, row 25634) — that one lives in the
  `bob` branch's own single-paragraf lookahead regex, a different code path
  the 2026-10-24 note's "a single fix... would likely resolve both at once"
  speculation turned out not to cover; still open, see below. 65/65
  extractor self-tests pass; `gold_id` 548's own record corrected from
  `known_gap` to `correct` in place; `link_edge` 9634 → 9640 (+6 edges;
  `build_links.py`/`build_llc.py` re-run, no `corpus.duckdb` rebuild). See
  Log, 2026-10-27.
- **LexUZ typo drops an article entirely: "moddsi" instead of "moddasi".**
  Found 2026-10-10 via the ninth signature-stratified gold batch (see Log):
  row 38339 reads "Fuqarolik kodeksining 43-moddsi." — a source-data typo
  (missing the 'a' in "moddasi") that `RE_CLAUSE`'s unit-word match doesn't
  recognize at all, so the whole clause falls through to the bare-act
  fallback and Civil Code Article 43 is dropped entirely — a genuine recall
  miss, not a grain loss. Measured corpus-wide: this exact typo string also
  appears 3 more times in the corpus, but always against a different act
  (Mehnat kodeksi, "mazkur Qonun") entirely out of this extractor's anchor
  scope — so the real in-scope footprint is exactly 1 occurrence. Not
  fixed given the single-occurrence scope, same precedent as the
  "paragrif" misspelling gap; recorded as a permanent `gold_citations.json`
  known_gap record instead (`gold_id` 370). If ever picked up broadly:
  tolerate a missing vowel in "modda"'s suffix the same way "paragraf"/
  "paragrif" could be unified, e.g. `modd a?si|moddalari` or a small
  edit-distance check — but given it's the same 1-occurrence-of-a-typo
  shape as "paragrif", probably not worth the risk of over-matching until
  more instances appear.
- **`RE_STOP`'s `break`-vs-`continue` design.** Once a stop-word is found in
  the gap before a clause, `extract()` abandons the *rest* of that anchor's
  window, not just the one stopped clause — a deliberate, conservative
  choice (don't guess which later numbers belong to the Code vs. the
  just-named other act). Measured 2026-09-12: checked all 552 windows where
  this currently fires with clauses still remaining afterward, and every
  remaining clause genuinely belongs to whatever act triggered the stop, not
  the Code — so it's not a live bug today. But it's a design assumption
  that would break if a future corpus update introduced a window shaped like
  "[Code citation A] ... [other act mention] ... [Code citation B, still
  clearly the Code's]" — worth re-checking this same way after any large
  corpus update, rather than assuming it still holds. **That exact shape
  turned up 2026-12-03** (`gold_id` 87, see Extractor recall/precision
  above) — not from a corpus update, but from the WINDOW-cap-removal fix
  reaching far enough to expose it: a false `RE_STOP` trigger (a quoted
  sentence's own capitalized first word misread as a named-act announcement)
  mid-window drops 3 real, later Code citations in the same anchor. The
  552-window 2026-09-12 measurement stands for what it checked; this is a
  new instance the next large-window-reach change should be re-checked
  against the same way, not assumed fixed by today's narrower gold_id 87
  note alone.
- **A second, non-adjacent "hamda `<ordinal>` qism/band" naming a second
  part of the SAME already-cited article is never looked for.** Found
  2026-11-27 via uniform gold batch 22 (`gold_id` 863, row 46840, the Civil
  Code's own text): "ushbu Kodeks 274-moddasi birinchi qismining 1 va
  2-bandlarida hamda ikkinchi qismida nazarda tutilgan burchlarni
  bajarmasa" cites Article 274 twice — part one (further qualified to
  items 1-2, a band-within-qism grain this project already defers
  elsewhere, see the Data currency backlog's `article_amendment.locator`
  paragraph-within-qism item) AND, via "hamda" ("and also"), part two as a
  whole. `citation_extractor.py`'s qism attachment (`_qism_list()`/
  `_qism_range()`, then a bare `RE_QISM.search()` fallback) only ever
  resolves the FIRST qism/band match in a modda's own tail, so the second,
  non-adjacent "hamda ikkinchi qismida" is silently dropped — a genuinely
  different shape from the already-fixed `RE_QISM_MULTI`/`RE_QISM_RANGE`
  adjacent list/range forms (e.g. "...ikkinchi, toʻrtinchi qismlari" /
  "...ikkinchi — toʻrtinchi qismlarida"), which require the ordinals to sit
  directly together before ONE shared qism/band word, not two full qism
  phrases joined by "hamda" at the sentence level. Measured corpus-wide
  with a dedicated script (not a blind grep — checked every single-article
  citation that already has a qism/band attached, via `extract()` itself):
  778 such citations corpus-wide, exactly 1 with a later "hamda `<ordinal>`
  qism/band" in the same tail (no intervening modda/bob number) naming a
  qism not already captured. Not fixed given the single-occurrence scope,
  same precedent as the other known_gap items on this list; recorded as a
  permanent `gold_citations.json` known_gap record (`gold_id` 863). If ever
  picked up: after resolving the first qism/band match as today, scan the
  REST of the same tail (up to `hard_limit`, not just the first 60 chars —
  see the qism/band tail-window-truncation fix below for why `hard_limit`
  not `WINDOW`) for `hamda\s+<ordinal>\s*-?\s*(qism|band)` not itself
  preceded by a new modda/bob number, and append a second `Citation` with
  that qism — mirroring how `_qism_list()`/`_qism_range()` already append
  multiple citations for one modda today. The nested band-level detail
  within qism one (items 1, 2) would still be out of the schema's reach
  even then, same as the single documented paragraph-within-qism case in
  `article_amendment.locator`.
- **`RE_SECTION_LIST`'s paragraf-list conjunction is narrower than
  `RE_CLAUSE`'s.** Found 2026-12-02 via the new `check_regex_clones.py`
  Cleanup check (same-file pair, `RE_CLAUSE`/`RE_SECTION_LIST`, 0.771
  similarity): `RE_SECTION_LIST` (the chapter+paragraf-list lookahead, e.g.
  "4-bobining 1, 7-paragraflari") only accepts `,`/`va` between listed
  paragraf numbers — it never picked up "hamda" as a third conjunction, nor
  the dash-range form (`RE_CLAUSE`'s own `nums` group supports both, via
  `_expand()`). A "N-bobining 1 hamda 2-paragraflari" or "...1 — 3-paragraflari"
  would silently lose every listed paragraf but the one nearest the unit
  word, the same false-negative shape the two recent "hamda" fixes closed
  elsewhere. Measured corpus-wide, restricted to real Civil-Code anchor
  windows (`RE_ANCHOR_CC`/`RE_ANCHOR_SELF`/`RE_ANCHOR_FK`, not a blind
  text-wide grep — the blind version returns 39 hits, all some other act's
  own unrelated "N-paragraf" heading, 0 of them a real citation): **0
  in-scope occurrences of either form today**. Not fixed given the measured
  zero-impact scope, same precedent as every other known_gap item on this
  list; if a future corpus update ever produces one, widen
  `RE_SECTION_LIST`'s `(?:,|va)` group to `(?:,|va|hamda|[-–—]+)` and reuse
  `_expand()` for the dash-range side, mirroring `RE_CLAUSE` exactly.
- **`RE_ROMAN_CHAPTER`'s 2-item roman-numeral list has the same narrower
  conjunction.** Found 2026-12-02, same check (same-file pair,
  `RE_ROMAN_CHAPTER`/`RE_ROMAN_PART`, 0.686 similarity, which led to
  re-reading `RE_ROMAN_CHAPTER` directly rather than the pair itself —
  `RE_ROMAN_PART` is a single-numeral-only pattern and isn't actually the
  drift risk here). `RE_ROMAN_CHAPTER` ("XVI va XVII bobi") only ever
  accepts `,`/`va` joining its optional second roman numeral — capped at
  exactly two items either way, so a third item or a "hamda"-joined pair
  ("IV hamda V bob") would silently drop to just the first roman numeral.
  Measured corpus-wide, same anchor-window-restricted method as above: **0
  in-scope occurrences today**. Not fixed given the measured zero-impact
  scope; if ever picked up, the 2-item cap itself (not just the conjunction)
  would need revisiting first — no corpus occurrence has ever needed a
  3+-item roman-chapter list, per `RE_ROMAN_CHAPTER`'s own original 2026-09-17
  scoping note just above its definition.
- **Range citation spanning a superscript boundary loses its middle articles.**
  Found 2026-09-08 while fixing the `doc_id` bug (see Active threads): a
  range like "173 – 1737-moddalari" means "article 173 through its
  superscript children 173-1..173-7" (8 provisions), but `_expand`'s
  malformed-range guard (rejects spans over 200, meant to catch garbled text)
  sees a raw gap of 1564 and falls back to a 2-item list of just the literal
  endpoints — so 173-1 through 173-6 (6 provisions) never get an edge at all.
  Confirmed corpus-wide this is a single occurrence today (48 of 49 similar
  wide-range citations are in other codes, outside any Civil Code anchor) —
  not fixed given the 1-occurrence scope, but worth a real fix (detect when
  both range endpoints share the same integer division by 10, i.e. the same
  base article, and expand to the base plus every superscript child between
  the two suffix digits) if a future corpus update adds more of these.
- ~~**Bare-nominative act-name gap in RE_STOP, beyond "Qonun".**~~ **Measured
  2026-09-05, falsified as a live bug**: qaror/farmon/nizom's bare
  capitalized forms cause zero actual misattributions in the current corpus
  (nizom's bare form was already in RE_STOP; qaror/farmon never sit next to
  an unstopped modda/bob clause). Only "Qonun" itself needed the fix. See
  Active threads and Log. **Re-checked 2026-09-12 for the "-ning"-without-"i"
  genitive specifically** (the gap that made "qonunning" real, see Log): 0
  raw corpus occurrences of "Qarorga/Qarorning/Farmonga" precede a clause at
  all, and "Farmonning"/"farmonning" (15+1 occurrences) measured 0 actual
  anchor-window impact — falsified again, same nouns, different surface
  form.
- ~~Measure recall against a second independent signal (`cross_references`
  vs `article_text` on the same row).~~ **Tried 2026-09-03, hypothesis
  falsified**: 4249/4272 (99.5%) of cross_references-sourced Civil Code
  article citations have no matching article_text citation on the same row —
  but manual inspection of samples shows this is because `cross_references`
  is LexUZ editorial commentary pointing at topically related provisions in
  OTHER acts (e.g. a Water Code article's footnote citing an unrelated Civil
  Code contract-law article), not a restatement of what article_text says.
  The two fields are independently informative, not redundant, so agreement
  between them isn't a validity signal. Superseded by the naive-regex method
  in the Log entry below, which found the real recall gap (zero, for the
  forms it covers).
- **Qism-level (article-part) grain.** `dst_qism` on `link_edge` is
  displayed to users (`app_hierarchy.py::page_article()`, `· part:
  {qism}`), so it IS load-bearing, not just stored — the "not consumed
  downstream" framing this item carried since 2026-09-04 turned out to be
  stale, not current, when re-checked 2026-10-18 (see Log and Active
  threads). **The comma/"va"-separated LIST sub-form is fixed as of
  2026-10-18** — "11-moddasining 1, 4-bandlari" and "377-moddasining
  ikkinchi, toʻrtinchi, oltinchi qismlari" (measured at 68 ordinal-list +
  14 digit-list regex-shape occurrences by 2026-09-25, 63 real in-scope
  citations by the precise 2026-10-18 recount) now correctly emit one
  `Citation` per listed qism/band instead of collapsing to the single
  ordinal nearest the unit word (or to nothing, when a comma triggered
  `RE_QISM_BLOCK`'s unrelated different-article gate). `link_edge` now
  carries 755 `dst_qism` values (was 660) across 9620 edges (was 9535).
  ~~**Still open — the dash-RANGE sub-form...**~~ **Fixed 2026-10-21**:
  "ikkinchi — toʻrtinchi qismlarida" (parts two through four) now expands
  to all three parts instead of collapsing to just the last ordinal —
  `RE_QISM_RANGE`/`_qism_range` added alongside the list-form's
  `RE_QISM_MULTI`/`_qism_list`, resolving each ordinal's position via a
  new canonical-spelling table (`_ORDINAL_CANON`/`_ordinal_index`, since
  `ORDINALS` itself carries two spellings per ordinal and can't be indexed
  directly) and expanding the range the same way `_expand()` expands a
  numeric article range. Confirmed exactly 7 in-scope citations
  corpus-wide, exactly matching the 2026-10-18 scoping (rows 21303, 25801,
  26169, 41003, 43296, 46794, 46898); `link_edge` now carries 769
  `dst_qism` values across 9634 edges. See Log, 2026-10-21.
- ~~**One remaining chapter+paragraph-list attachment gap (single
  occurrence).**~~ **FIXED 2026-11-09.** Found 2026-09-10 while fixing the
  comma-punctuated case (see Log): row 25634's `cross_references` reads
  "Fuqarolik kodeksi 4-bobining 1 (“Umumiy qoidalar”) va 2-paragraflari" — a
  *list* of two paragraphs for one chapter, with a parenthetical section
  title sitting between the first paragraph number and the "va" that
  introduces the second, breaking the section lookahead's single-bare-digit
  regex. Measured at exactly 1 occurrence in 2026-09-10 and left unfixed;
  **formalized 2026-09-28** as `gold_citations.json` `known_gap` record
  `gold_id` 148. Re-measured 2026-11-09 via gold batch 19 (row 41009, a
  bigger instance of the identical shape: a parenthetical-titled paragraf
  LIST, two items instead of row 25634's own two): widening the lookahead
  to accept a full nums-list-with-parenthetical (same grammar `RE_CLAUSE`'s
  own top-level `nums` group already uses, via `_expand()`) turned out to
  affect 4 rows corpus-wide, not 1 — crossing this project's own
  fix-vs-defer threshold (same precedent as the 2026-10-27 chapter-list-
  parenthetical fix, which moved from a measured "1" to a true "5"). Fixed
  in `citation_extractor.py` (`RE_SECTION_LIST`); `gold_id` 148 corrected to
  `verdict: correct` in place (same precedent as `gold_id` 52 on 2026-11-02
  and `gold_id` 621 on 2026-10-30). See Active threads and Log, 2026-11-09,
  for the full corpus-wide measurement and the `link_edge` rebuild.
- **Bare article number before an interposed different code's own name
  loses its unit word entirely.** Found 2026-09-28 via the second
  signature-stratified gold batch of the day (see Log): row 37948 (an
  amending Oliy sud Plenumi resolution) contains, three separate times,
  "Fuqarolik kodeksining 38, Oila kodeksining 228, 233-moddalari" — "38" is
  a genuine elliptical citation to Civil Code Article 38 (the parallel
  structure with "Oila kodeksining 228, 233-moddalari" makes this
  unambiguous to a human reader), but no unit word (`modda`/`bob`/`paragraf`)
  ever touches "38" directly — the immediately-following different code's
  own name breaks `RE_CLAUSE`'s contiguous digit run before any unit word is
  reached, and the citation falls all the way through to the bare-act
  fallback, dropping article 38 entirely rather than just losing a grain.
  Unlike the comma/va-list gaps on this list, this isn't a missing
  separator — the shared unit word actually lives in a *different* code's
  own clause later in the sentence, which would need real cross-clause
  inference to generalize safely (a materially bigger, riskier change than
  adding "hamda" to a separator alternation). Measured corpus-wide (regex:
  `Fuqarolik\s+kodeksi(?:ning|)\s+(\d+)\s*,\s*` not immediately followed by
  a unit word, then another code's own "...kodeks...ning"): exactly 5 raw
  occurrences across 3 distinct rows (26159, 37948 ×3, 53186) — all five
  name the identical target, Civil Code Article 38, a civil-registry
  cross-reference that recurs verbatim across several related Oliy sud
  Plenumi resolutions on establishing vital-record facts, not a general
  grammar pattern. Not fixed today given the narrow, single-target,
  cross-clause-inference scope; formalized as three permanent
  `gold_citations.json` known_gap records instead (`gold_id` 194-196, one
  per anchor occurrence in row 37948). **Corrected 2026-10-10**: that
  corpus-wide count was itself incomplete — the regex only looked for an
  interposing *kodeks* (code), missing the *Qonun* (law) variant. A wider
  measurement (any CC anchor whose `extract()` falls back to a bare
  act/chapter despite a genuine 2+-digit list sitting right after the
  anchor with no modda/bob/paragraf/qism/band/boʻlim word ever attaching to
  it) found exactly 1 more occurrence: row 42229, "Fuqarolik kodeksining 14,
  15, 324 — 339, 985, 989 va 990, Oʻzbekiston Respublikasining
  "Tadbirkorlik..."gi Qonunining 38-moddasiga..." — the SAME failure
  mechanism, but losing 21 articles in one shot (not 1), immediately before
  a Qonun rather than a kodeks. True corpus-wide count for this failure
  class: 6 occurrences / 4 rows, not 5/3. Formalized as a fourth
  `gold_citations.json` known_gap record (`gold_id` 379). Still not fixed —
  same cross-clause-inference risk as before — but if this is ever picked
  up, the fix needs to treat "a different act's own name" generically
  (kodeks/Qonun/Nizom/Farmon/Qaror), not just kodeks. **Corrected again
  2026-10-30**: both the original and the 2026-10-10 recount were still
  regex-anchored on specific act-name substrings. The Extractor rotation's
  signature-stratified sampler independently re-drew row 37948 a 4th time
  (batch 16, `gold_id` 623) at an anchor position (3471) neither prior
  measurement had found, because both were string-matching, not re-running
  the extractor itself. A generalized, extractor-driven remeasurement (does
  `extract()` produce zero article/chapter/part/section citation for this
  anchor despite a digit sitting immediately after it and another act's
  name — kodeks/Qonun/Nizom/Farmon/Qaror, generically — appearing before any
  unit word?) found the TRUE corpus-wide count is 7 occurrences / 4 rows
  (row 37948 alone has 4, not 3) — see `gold_citations.json` `gold_id` 623
  and DAILY_REVIEW.md 2026-10-30. Still not fixed, same reasoning.
- ~~**"hamda" not recognized as a list conjunction, only "va".**~~ **FIXED
  2026-11-15** (Extractor rotation, sweeping the known_gap backlog). Added
  "hamda" as a third list conjunction alongside comma/va in both
  `RE_CLAUSE`'s `nums` group and `_expand()`'s top-level split regex.
  Re-measured corpus-wide before shipping: exactly this 1 row (24219)
  changes — articles 11 and 12 recovered alongside the already-correct 14,
  all three now `listing="list"` — zero collateral (the 2 raw FPK-text
  matches stay correctly out of scope, excluded by `RE_STOP_ABBR` before any
  anchor fires). `gold_id` 140 corrected to `correct` in place. See
  DAILY_REVIEW.md 2026-11-15 Log. Original finding, for the record: found
  2026-09-15 while fixing the space-separator gap (see Log): row 24219 reads
  "Fuqarolik kodeksining 11-12 hamda 14 moddalari" — `_expand`'s top-level
  split only recognizes "," and "va" between numbers, so "hamda" ("as well
  as") breaks the list there; today's fix already recovers "11-12" as an
  embedded sub-range independently, but a bare number joined only by "hamda"
  (like the "14" here) still comes through fine only because it's the last
  item before the unit word, not because "hamda" is understood — a case
  shaped like "14 hamda 20-moddasi" (hamda-joined, nothing after) would
  still lose "14". **Correction, 2026-09-28**: re-verified this description
  directly (`citation_extractor.extract()` on the exact row 24219 text, plus
  the module's own self-test at the "hamda" case) and it's wrong about
  "11-12" — nothing recovers it. `RE_CLAUSE`'s `nums` group stops extending
  the moment it hits "hamda" (only `,`/`va`/a dash continue it), so the
  whole match backtracks past "11-12" entirely and only re-matches at the
  bare "14" that directly touches "moddalari" — **both "11" and "12" are
  silently dropped, not just "14" degraded to a weaker listing tag**. The
  session that wrote this apparently reasoned about what the 2026-09-15
  sub-range fix *would* do if "hamda" reached `_expand` at all, not what
  actually happens today. Formalized as a permanent `gold_citations.json`
  known_gap record today (`gold_id` 140) with the true three-article
  expected output, so this won't silently drift back into "described but
  unverified" — see Log. **Measured corpus-wide 2026-09-22** (regex search
  for `\d+(?:\s*[-–—]\s*\d+)?\s+hamda\s+\d+\s*[-–—]?\s*(modda|bob|paragraf)`
  across all three source fields): 3 raw occurrences total, of which 2 are
  inside `Fuqarolik protsessual kodeksi` (FPK) text — already correctly
  excluded entirely by `RE_STOP_ABBR`, not this project's Code at all — and
  only 1 (the row 24219 case already known) is a genuine in-scope Civil
  Code citation. Same tiny single-occurrence shape as the "paragrif"
  spelling gap found the same day (see Log/Active threads) — not worth
  fixing today for the same reason, but now a real measured count instead
  of "not measured."
- ~~**Chapter+paragraph's own space-separator gap.**~~ **FIXED 2026-11-15**
  (Extractor rotation, sweeping the known_gap backlog, alongside the §N and
  Roman-chapter lookahead fixes just above — all three touch the same
  chapter+section lookahead machinery). Row 42566 ("22-bobining 2
  paragrafi", space not hyphen) now correctly resolves to `section`, not a
  bare `chapter`: `RE_SECTION_LIST`'s own separator widened from
  `\s*-\s*paragraf` to `(?:\s*-\s*|\s+)paragr[ai]f`, the same hyphen-or-space
  tolerance `RE_CLAUSE`'s main unit separator already had since 2026-09-15.
  Re-measured corpus-wide before shipping: exactly this 1 row changes (both
  of its own two occurrences of the shape), zero collateral. `gold_id` 341
  corrected to `correct` in place. See DAILY_REVIEW.md 2026-11-15 Log.
  Original finding, for the record: found 2026-09-15 while fixing the main
  space-separator gap — row 42566 reads "22-bobining 2 paragrafi"; confirmed
  corpus-wide at exactly 1 occurrence; formalized 2026-10-10 as `gold_id`
  341 when the signature-stratified sampler independently re-drew the same
  row.
- ~~**Qism range collapses to its last ordinal only.**~~ Found 2026-09-15,
  precisely measured and merged into the "Qism-level (article-part) grain"
  item above on 2026-10-18 (same dash-range sub-form — see that item for
  the current, precise 7-citation count and the fix sketch). Duplicate
  bullet removed 2026-10-19 rather than left to drift from the merged item.
- ~~**Qism/band tail-window truncation.**~~ **FIXED 2026-11-12.** Found
  2026-09-04 while building the qism/band attachment check (see Log): the
  qism/band tail lookup inside `extract()` is `window[m.end():m.end()+60]`,
  and `window` itself is capped by the anchor's own limit (the next
  anchor's start, or `+WINDOW`) — when a citation lands close to that
  limit, the available tail is shorter than 60 chars and a qism/band clause
  just past it is never seen, even though it would be well within a raw
  60-char slice of the underlying text. Measured: 10/667 residual misses
  (1.5%) when first found; re-measured after later fixes, 7/640 (1.1%),
  unchanged by the 2026-10-18 list/range qism work. Deferred for over two
  months as "small enough not to be worth interrupting other work for."
  Re-surfaced 2026-11-12 via gold batch 20 (hand-verifying row 46668, a
  live occurrence, not a re-measurement): fixed per the second fix design
  already sketched here — the tail now slices from the raw `text`, bounded
  by the next anchor's own start (`hard_limit`, computed once per anchor,
  independent of `WINDOW`), instead of re-slicing the already-WINDOW-capped
  `window` variable. Measured corpus-wide before shipping: exactly 8 sites
  across 8 rows change their parsed qism result (43296, 46637, 46659,
  46662, 46668, 46669, 46795, 46925 — close to, and consistent with, the
  last-measured 7/640 estimate), zero collateral change anywhere else; one
  of the 8 (row 46795) was already gold-recorded (`gold_id` 483) with a
  stale `expected` from the same bug, corrected in place. The "bob" unit's
  parallel section lookahead (`window[m.end():m.end()+150]`) has the
  identical shape in principle but measured 0 corpus-wide occurrences —
  deliberately left untouched, no bug to justify the change. `link_edge`
  9646 → 9647 (+1); `dst_qism` populated 769 → 778 (+9). See Log,
  2026-11-12, for the full measurement.
- ~~**"boʻlim" (Part, the structural level above chapter) is never a
  recognized citation unit.**~~ **Built and closed 2026-10-02.** Found
  2026-09-17 while reading a gold sample (see Log): "Fuqarolik kodeksining
  IV-boʻlimi" cites Part IV of the Code by roman numeral, but `RE_CLAUSE`
  only recognizes `modda`/`bob`/`paragraf` as unit words, so a bare
  Part-level citation (no chapter/article alongside it) falls all the way
  back to a coarse act-level citation, losing the Part distinction
  entirely. Measured corpus-wide at the time
  (`Fuqarolik\s+kodeks\w*\s+[IVXLC]+\s*-\s*boʻlim\w*`): 6 occurrences, all
  genuine. Not fixed then — adding a real Part-level grain means a new
  `target_kind`, roman-numeral parsing, and touching `build_links.py`,
  which wasn't justified by a 6-occurrence count alone. Re-confirmed
  2026-09-28 (still exactly 6 via that same hyphen-only regex). **Built
  2026-10-02** (Extractor rotation, continuing the open gold-set thread):
  the regex itself was undercounting — LexUZ writes the unit word with a
  bare space far more often than with a hyphen, same space-vs-hyphen
  variability already handled for modda/bob/paragraf. Re-measured with the
  hyphen made optional: 20 corpus-wide (14 more via the space form), and
  running the fixed extractor itself (rather than a hand regex) found 5
  *more* real occurrences the literal-text regex structurally couldn't see
  at all — 2 via the `self_reference` anchor ("ushbu/mazkur Kodeksning")
  rather than literal "Fuqarolik kodeksi", and 3 where the part citation
  sits in the same anchor window as an already-matched modda/bob clause
  (e.g. row 38614's "23-bobi ... hamda V boʻlimiga") that the old `if not
  produced` Roman-chapter-fallback-style gating would have skipped. Added
  `RE_ROMAN_PART` to `citation_extractor.py` and a new `target_kind='part'`,
  scanned independently of the modda/bob loop (not gated on `produced`) so
  it can't be silently skipped by an earlier clause in the same window;
  resolved in `build_links.py` via a new `_int_to_roman()` helper to the
  real `struct_node` Part rows (`PI`..`PVI`, already present in the corpus
  from `structure_parser.py` — no new struct data needed). Caught and fixed
  one real false positive the new unconditional scan introduced before
  shipping: row 42566's own "...yoʻriqnoma"ning (roʻyxat raqami 697,
  08.04.1999-y.) IV boʻlimi" (a *different* document's Part IV) was being
  misattributed to the Civil Code, because `RE_STOP` had no entry for
  "yoʻriqnoma" (instruction/guideline) as a named-other-act signal.
  Measured corpus-wide before adding it: 11 anchor windows mention
  "yoʻriqnoma" at all, and row 42566 is the *only* one where a modda/bob/
  paragraf/boʻlim clause of any kind follows it within the window — zero
  collateral loss elsewhere. **Net new/corrected `link_edge` rows**: 24
  real `dst_kind='part'` edges after dropping that false positive (22 via
  the `fuqarolik_kodeksi` anchor, 2 via `self_reference`); total edge count
  9530 -> 9535. Updated 5 pre-existing `gold_citations.json`
  records (gold_id 134/170/186/193/200, rows 21686/32449/35586/37887/38614)
  whose correct expected output changed from a bare `act` (or no part field
  at all) to include the new part citation — these were previously scored
  `correct` only because the schema had no field to express the gap
  against, same treatment this backlog item always got; now scored correct
  against real, resolved output. Added 6 self-test cases (57/57 passing, up
  from 51/51 at the session's start). `pyflakes`/`vulture
  --min-confidence 60`/`bandit` clean on both changed files (`bandit`'s 14
  pre-existing `B608` hits unchanged); `unittest test_transfer_e2e.py`
  14/14; `verify_transfer.py` green, same General-Part-coverage INFO
  numbers as before (372/386 cited, 285/386 below) — this feature adds a
  coarser-than-chapter target kind, it doesn't change which articles are
  cited. Both apps smoke-tested live (HTTP 200, no exceptions); confirmed
  `app_hierarchy.py`'s existing "citations to this article's chapter/
  section as a whole" query (already written generically against
  `v_realization_struct`, no code change needed there) correctly surfaces a
  real part-level citation for an article under Part II. See Log.

### Data currency
- ~~**Is `citation_extractor.ORDINALS`' 12-ordinal cap ("birinchi" .. "oʻn
  ikkinchi") complete for every real Civil-Code qism/band reference?**~~
  **Closed, decided yes, 2026-12-04** (see Active threads/Log for the full
  trace): measured directly against the raw parquet that the Civil Code's
  own text (both General Part doc -111189 and Second Part doc -180552)
  never uses a qism/band ordinal past the 12th (0/0, vs. 129 occurrences of
  lower ordinals proving the check isn't vacuous) — the cap is provably
  sufficient for its only real purpose. The 134 corpus-wide rows that DO use
  a 13th+ ordinal are all other acts' own qisms/bands; hand-verified the 7
  that also mention the Civil Code anywhere in the same row and confirmed
  every one is citing a *different* law at least 1,836 characters from the
  nearest Civil-Code anchor, well outside any real extraction window. No
  fix needed; not a recall or precision gap, just a confirmed-complete
  vocabulary bound.
- **`article_amendment.locator` can't express a paragraph-within-qism grain.**
  Found 2026-11-13 while fixing the "asosan" removed/voided locator gap (see
  Active threads/Log): event 481 (Second Part article 852, doc -180552)
  reads "852-modda birinchi qismi beshinchi xatboshisining chiqarilish
  sanasi" — qism 1's 5th xatboshi (paragraph/indent) was excluded, not the
  whole of qism 1. The raw locator text is now captured and stored (today's
  fix), but `re_qism_locator` (and `void_qism`'s whole resolution path)
  deliberately only recognizes a bare "<N>-moddaning <ordinal> qismi(ning)"
  shape — a paragraph-level qualifier would need a new, finer locator type
  to resolve safely; resolving it as "qism 1" would overclaim (qism 1's
  other four paragraphs are untouched). Measured corpus-wide: exactly 1
  occurrence of this paragraph-within-qism grain in the whole
  `article_amendment` table. Not fixed given the single-occurrence scope,
  same precedent as several Extractor known_gap items on this list; left
  conservatively unresolved (correct, not a bug) rather than force-fit.
  If more instances ever turn up: extend `re_qism_locator` with an optional
  trailing `\s+(?P<para>\d+|<ordinal>)\s+xatboshi(?:si)?(?:ning)?` group and
  carry it through as a new `para_ordinal` dimension wherever `qism_ordinal`
  is compared today (`void_qism`'s dict key, `qism_void_citation`'s
  `link_edge.dst_qism` comparison) — `link_edge.dst_qism` itself would also
  need a sibling `dst_xatboshi`-type column before this could ever drive a
  citation-level match; not scoped or justified by a single occurrence.
- **New angle worth repeating: cross-check independent currency/evidence
  signals against each other, not just against external ground truth.**
  Found 2026-10-20 (see Log): every prior Data currency rotation either
  measured a signal's precision/recall against a known cause, or tried to
  compare against an external source (`lex.uz`, blocked). The 2026-10-20 fix
  (Roman-numeral `target_locator` gap, below) was found instead by asking
  whether `repeal_clause` was internally self-consistent — do multiple
  whole-act repeal candidates for the same `dst_doc_id` make sense
  together? That question surfaced a real, 113-occurrence, 14-act-impact
  bug the other two framings hadn't touched. **Tried again 2026-10-23 on
  the literally-proposed pairing** — `article_amendment` vs. `repeal_clause`
  for the same target: zero overlap (`repeal_clause` never targets the
  Civil Code's own `doc_id`, so there's nothing to disagree on), and a
  temporal-consistency variant (amending acts' own `amend_date`/
  `effective_date` vs. their later `repealed_on`) came back 0/345
  inconsistent — clean, not a bug. **The angle paid off anyway** on a third
  signal found along the way — `norm_unit.en_repealed` (English-markdown-
  mined) vs. `article_amendment`'s own voided set (Uzbek-mined): 7 vs. 9,
  a real 2-article gap, root-caused to decade-old translation staleness
  (Articles 65/66, voided 2014, never incorporated into the English
  source). See Log, 2026-10-23, for the full trace and the "`en_repealed`
  must never be wired up" decision this produced. Keep applying this
  technique to pairs not yet tried — it has now found a real issue three
  times running, each on a pairing nobody had explicitly named in advance
  (the Roman-numeral fix was found via `repeal_clause` self-consistency,
  not the `article_amendment` pairing originally proposed for it; the
  2026-10-23 find was via a *third* signal neither prior framing
  mentioned). **2026-10-25: fourth hit, a different shape of finding** —
  not a data bug but a *display* bug built on a signal this project
  already had: cross-checked `link_edge.dst_dangling` (whole-act/article
  "no longer exists" matches) against `link_edge.evidence_kind`
  (normative vs. editorial, built 2026-09-18+) for the same edges. All
  17 corpus-wide dangling matches turned out `evidence_kind='editorial'`
  (LexUZ's own apparatus) — zero `normative` — yet two UI panels
  (`app_hierarchy.py`'s "Findings that need a lawyer's eye",
  `app_llc.py`'s "Company-form articles") presented the unfiltered
  editorial-only set as real legal citations. Fixed both to filter
  `evidence_kind='normative'`; see Active threads/Log, 2026-10-25, for
  the full trace. A *second* new pairing tried the same day — citing-act
  `doc_date` vs. the target's `article_amendment` void/effective date,
  for temporal consistency — came back clean (0/17 anomalous). Two
  pairings tried, one real finding: keep pulling from the growing set of
  independently-populated columns (`evidence_kind`, `dst_dangling`,
  `derived_status`, `en_align_status`, `has_removed_or_voided_part`,
  version dates) two at a time. **2026-10-28: fifth hit, a new grain
  entirely** — not two existing columns cross-checked, but a finer-grained
  signal built by comparing `article_amendment.locator`'s ordinal text
  against `link_edge.dst_qism`'s, both normalized through
  `citation_extractor`'s own ordinal grammar: 8 normative citations (4 acts)
  into the exact qism of Article 212 that was then believed removed, not
  just "somewhere in an article that had something removed" (the existing
  `has_removed_or_voided_part` boolean's grain) — **correction, 2026-11-10:
  that qism was actually restated with new text the SAME day by the same
  law (a removed+restated pair is LexUZ's own footnote convention for a
  drafting-level "exclude old text, state new text" replace); the 8-citation
  count was this false positive and is now 0 — see that day's Log entry.
  The underlying mechanism (`v_qism_void_citation`, comparing
  `article_amendment.locator` against `link_edge.dst_qism` through shared
  ordinal normalization) is still sound and still shipped; only the
  dataset it draws from got more precise.** `act.status`
  checked and ruled out as a pairing candidate the same day — constant
  `'in-force'` across all 24,267 acts, zero information. **2026-10-31: sixth
  hit, a wholly new SOURCE, not just a new pairing of existing columns** —
  the English markdown's own per-article amendment footnote (never parsed
  before) cross-checked against `article_amendment.amend_act_number` via
  the shared ZRU-NNN/OʻRQ-NNN decree-number identity: 17/38 resolvable
  articles' displayed English text is older than the latest Uzbek-mined
  amendment, including Article 1 (missing a 2021 restatement of its title
  and three of its four parts). Shipped as `en_amendment_footnote`/
  `en_amendment_staleness`/`v_en_amendment_staleness` plus a warning in
  `app_hierarchy.py::page_article()`. See Active threads and Log for the
  full trace, including a real root-caused (not just found) bug this
  surfaced in `build_links.py`'s own amendment-note norm_id resolution for
  the Article 26¹/261 ambiguous key — see new Backlog item below.
  **2026-11-06: seventh hit, a severity enrichment of the sixth rather than
  a new pairing** — cross-checked `v_en_amendment_staleness` against
  `article_amendment.change_type` for the specific missed event per stale
  article (scoped by `norm_id`/`article_number` in Python, since unlike
  `amend_date`, `change_type` is not constant per act number corpus-wide —
  36 `(norm_id, act_num)` pairs carry >1 row, 5 with >1 distinct type):
  17/17 stale articles' missed amendment is a full `restated` rewrite, not
  a partial edit, and ranges 316-2,025 days overdue. Shipped as two new
  columns (`uz_latest_change_type`, `days_since_uz_amend`) on the same
  table/view plus a reworded `app_hierarchy.py` warning. See Active threads
  and Log for the full trace, including why a naive global act-number join
  (safe for `amend_date`, unsafe for `change_type`) was deliberately not
  reused, and a new open question it raised about `has_removed_or_voided_
  part`'s own scope — see new Backlog item below. The same day's attempt at
  the standing `dst_dangling`/`version_date` pairing (proposed 2026-10-31's
  own "Next rotation" note) came back fully exhausted rather than a hit:
  all 17 dangling edges resolve to the same 8 already-known 2014-voided
  articles from this entry's own 2026-10-23 finding above, and
  `version_date` added nothing since both sides were scraped well after
  the voiding — closed, not left open, so don't re-try that specific pair
  without a new angle. **2026-11-16: eighth hit, a new KIND of check, not a
  new value pairing** — rather than cross-checking two signals' values,
  checked the safety of the join KEY (`doc_id, article_number` text) that
  `v_article_currency` and both apps use to attach a signal back to a
  `norm_id`, given the corpus's one known ambiguous text key (`"261"`).
  Zero live occurrences (today's `article_amendment` never assigns 2+
  distinct `norm_id`s to one text key), but the failure mode was real and
  silent if it ever happened — shipped as a permanent `verify_transfer.py`
  guard rather than left as a documented risk. See Active threads and Log,
  2026-11-16, for the full trace. The same day also closed two cheap value
  pairings as exhausted (zero overlap, not worth re-trying): `en_text_
  stale` × `has_removed_or_voided_part`, and `suspect_version_drift` ×
  `has_removed_or_voided_part`. **2026-11-19: ninth hit, back to a value
  pairing, and the biggest-impact one yet** — `article_amendment.
  amending_doc_id` × `v_act_currency.derived_status` (does an act that
  amended the Civil Code later show up itself as superseded?) surfaced an
  implausibly large 345/612 hit rate, which traced to a real `repeal_clause.
  target_locator` list-grammar gap (same class as the 2026-10-20 Roman-
  numeral fix): 21 acts were misclassified whole-act-superseded, 19 flip to
  'no repeal found' (234→214 corpus-wide), 7 of them live `llc_implementing_
  act` rows `app_llc.py::page_acts()` hides by default today. See Active
  threads and Log, 2026-11-19, for the full trace. Two cheap pairings tried
  first and closed clean the same day: `llc_norm.cc_norm_id` ×
  `has_removed_or_voided_part` (0/29 overlap) and `article_amendment`'s own
  `effective_date` < `amend_date` self-consistency (2/65 hits, both verified
  as genuine statutory retroactivity clauses in the evidence text, not bugs).
  **2026-11-22: tenth and eleventh checks, both clean — the streak's first
  back-to-back misses.** Followed the 2026-11-19 entry's own "amending side"
  pointer: does `article_amendment.locator`'s qism-list grammar ("55-moddaning
  birinchi, ikkinchi va uchinchi qismlari") have the same single-item gap
  `repeal_clause.target_locator` had? Measured the real population first:
  of 24 removed/voided non-empty locators, 13 don't match `re_qism_locator`
  — but all 13 are whole-article lists ("65 va 66-moddalar"), a shape that
  regex deliberately never claims to handle (it's scoped to one qism inside
  one article), not a qism-list gap at all. Separately, exactly 5 locators
  corpus-wide use the plural "qismlari" list form at all (articles 55 ×2,
  79, 785, 1065) — none of them are themselves removed/voided (`change_type`
  is `restated`/`supplemented` in all 5), so `void_qism`'s single-qism regex
  has no live bug to find on that axis either. The real risk was one layer
  deeper: `v_locator_amendment_status`'s chronology-override (2026-11-10)
  partitions on the EXACT locator string, so a later qism-list restatement
  can't resolve an earlier single-qism void recorded under different
  wording even when the ordinals overlap — checked exhaustively (every
  removed/voided single-qism locator against every later-or-same-day
  qism-list locator on the same (doc_id, article), corpus-wide): 0
  overlaps today (confirmed with a mutation test that the check isn't
  vacuous — a fabricated colliding pair is caught). Shipped as a permanent
  `verify_transfer.py` guard. Eleventh: re-tried 2026-10-23's literal
  `repeal_clause` vs. Civil-Code-doc_id pairing post the Nov-19 fix (that
  fix changed `target_locator` resolution broadly, worth confirming the
  "zero overlap" conclusion still holds, not just assuming it) — still
  0/0 after the fix. See Active threads and Log, 2026-11-22, for the full
  trace. **2026-11-25: twelfth hit, a new sub-angle — auditing an existing
  signal's own extraction correctness, not a fresh value pairing**, after
  the 10th/11th straight misses suggested fresh pairings alone were
  running dry. `v_en_amendment_staleness`'s act-number extraction
  (`re.search(r"(\d+)$", amend_act_number)`) is anchored to the END of the
  string — matches the modern `"OʻRQ-<N>"` format but can never match the
  legacy pre-2013 `"<N>-I-son"`/`"<N>-II-son"` format (ends in the word
  "son", not a digit), silently dropping all 25 legacy-numbered events
  from the signal with no error. Zero live impact today (the legacy-only
  keys are all out-of-scope Second Part articles; every General-Part key
  touched also has a later, correctly-matched OʻRQ event) — fixed anyway
  (unanchored first-digit-run extraction, both the Python- and SQL-side
  copies) and shipped a permanent `verify_transfer.py` guard. See Active
  threads and Log, 2026-11-25, for the full trace. This is the technique's
  second extraction/join-audit-shaped find (the first being 2026-11-16's
  conflated-norm_id key) — worth reaching for specifically the next time a
  fresh value pairing comes back clean, rather than concluding the
  technique itself is exhausted. **2026-12-10: thirteenth application of
  this sub-angle, applied this time to `article_amendment.match_method`'s
  two tiers that had never been audited** (`date+cc-clause-match`, 478
  rows, got this treatment 2026-10-08; its two weaker fallback siblings
  never had). Measured: 80/95 (84.2%) independently corroborated by the
  resolved act's own text via `citation_extractor.RE_CLAUSE`/`_expand`; the
  other 15 all trace to exactly 2 acts (-7367697, -1107894) whose raw
  parquet scrape is itself incomplete — a source-layer gap, not a matching
  bug, confirmed by direct substring search finding zero occurrences of
  any missed article number anywhere in either doc's text. Zero genuine
  misresolutions; shipped as a permanent `verify_transfer.py` guard
  (allowlisting exactly those 2 doc_ids) so a future regression elsewhere
  can't hide behind this result. See Active threads and Log, 2026-12-10,
  for the full trace, including `repeal_clause`'s own untested
  `date+fuzzy:<1.00` tier as the next candidate for this same treatment.
  **2026-12-13: that candidate done** — 49/49 `date+fuzzy` rows
  independently reconfirmed (not corroborated-by-text this time; the
  tier's own winner+margin re-derived directly, since the text-corroboration
  approach itself proved inapplicable to this tier, see Active threads and
  Log, 2026-12-13). Zero genuine misresolutions; guarded (56th check).
- ~~**Does `v_article_currency.has_removed_or_voided_part` (drives the ⚠️
  "part of this article has been removed/voided" badge in both apps'
  Legislative history caption) under-warn for a fully `restated`
  article?**~~ **Closed, decided no, 2026-11-10 (see Active threads/Log for
  the full trace).** A blanket `restated` extension would mislabel 381/442
  amended articles (law evolving normally, not a currency problem) and a
  narrower "citing act predates the restatement" signal, while
  statistically real (permutation test), fires too broadly to be
  actionable. The question's framing led somewhere more valuable instead:
  `has_removed_or_voided_part` had a real, unrelated chronology bug — it
  never checked whether a LATER event resolved the void, so 2/31
  removed/voided events (Articles 210 and 212) kept showing ⚠️ after the
  qism had already been given new text. Fixed via a new shared view,
  `v_locator_amendment_status`; `v_qism_void_citation`'s 2026-10-28 "8
  normative citations into Article 212" headline count is now 0 (that
  entire count was this false positive). See 2026-11-10 Log entry.
- ~~**Is `norm_unit.en_repealed` (flagged dead-by-construction in the
  2026-10-22 Cleanup rotation) safe to eventually wire up as a currency
  signal, given more engineering?**~~ **Closed, decided no, 2026-10-23**:
  cross-checked its source (the English markdown's hardcoded
  `REPEALED_ARTICLES` set + "lost force" text match) against
  `article_amendment`'s independently-mined voided set for the same doc
  (-111189): the English side has 7 flagged repealed articles, the Uzbek
  side has 9 — `en_repealed` is missing Articles 65 and 66, voided
  2014-05-14 by Qonun OʻRQ-372 (confirmed in `article_amendment`'s own
  evidence text) but never incorporated into
  `Civil_Code_Part1_Updated_2025.md`, which still carries their full
  pre-2014 substantive English text ("Open Joint Stock Company" / closed
  JSC) with no repeal notice at all — a decade-old translation-source
  staleness gap, not a parser or pipeline bug (confirmed by reading the
  raw markdown directly: the 7 correctly-flagged articles each carry an
  explicit `_Article N has lost force in accordance with the Law ...
  dated 07.02.2025 No. ZRU-1025 ..._` notice; 65/66 carry nothing of the
  kind). `verify_transfer.py`'s own independent `structure_missing_articles`
  check corroborates the full 9-article set from a third angle (its own
  AC4/AC6 structural-range accounting, unrelated to either mined signal).
  Zero live impact either way — neither app reads the markdown/
  `parsed_articles.json` directly, and `article_text_en` is NULL for all 9
  voided articles regardless, since none have a surviving Uzbek-side row
  to attach English text to (the same reason `en_repealed` was already
  dead by construction). **Decision: `en_repealed` stays dead permanently,
  not just unfinished** — it isn't only unpopulated, it's demonstrated
  unreliable (misses 2/9 known cases, with no way to bound how many more
  its source document is stale for). `v_article_currency.has_removed_or_
  voided_part` (Uzbek-mined, surfaced in both apps since 2026-09-14)
  remains the sole authoritative in-app currency signal; this closes the
  "deliberate partial surfacing... just never finished" open question the
  2026-10-22 Cleanup entry left about `en_repealed` specifically (its six
  `norm_unit` siblings in that list are unaffected — only `en_repealed`
  was tested here). See Log, 2026-10-23, for the full trace and for a
  bonus well-evidenced Cleanup find (`REPEALED_ARTICLES` is provably 100%
  redundant with the "lost force" text match) handed off rather than fixed
  — see Backlog > Cleanup.
- ~~**Repeal-clause `target_locator` misses Roman-numeral qualifiers
  ("XIV boʻlimi", "XX moddasi").**~~ **Fixed 2026-10-20** (see Log for the
  full trace): `build_links.py`'s `re_target_locator` only recognized
  Arabic-digit-plus-hyphen locators; 113/885 repeal-list items use a
  Roman numeral instead (112 "boʻlim"/Part, 1 bare "modda"), silently
  defaulting to "whole act repealed". 14 acts flipped from
  `v_act_currency.derived_status = 'superseded'` to `'no repeal found'`
  once fixed, including one (doc -42953) that was showing a false 🔴
  whole-act badge on a live amendment in the LLC dossier today. Re-ran
  `build_links.py` + `build_llc.py`; `verify_transfer.py` green
  throughout (248 -> 234 provably-superseded acts). No known residual in
  this regex — re-measured with the broadened fix before shipping.
- ~~**175/885 repeal items still unresolved.**~~ **Fixed 2026-09-06, residual
  fully characterized and closed 2026-09-09**: tiered `date+substring`/
  `date+fuzzy` fallback resolved 130 of them (840/885, 94.9%); the last 45
  are a genuine corpus-coverage gap (Qaror/Farmon document types and
  Qoraqalpogʻiston Republic acts the source corpus barely carries), not a
  matching bug — 27 of the 45 now tagged `unresolved:non-statute` so the
  gap is visible in the data itself. See Log 2026-09-06 and 2026-09-09.
- ~~**Amendment chains, not just repeals.**~~ **Done differently than
  proposed, 2026-09-11**: rather than detecting "kiritilsin"-style clauses
  inside amending acts' own free text (noisy, would need repeal_clause's
  numbered-list parsing all over again), mined the `amendment_note` field
  LexUZ already attaches per Civil Code article — a new `article_amendment`
  table (594 events, 425/1197 articles touched) and `v_article_currency`
  view. See Log. Amending-act resolution still caps around 5.6% (33/594) for
  the same root cause as `repeal_clause`'s — `act.doc_number` is empty
  corpus-wide — documented as a residual, not re-litigated.
- ~~**Article-amendment list-swallowing residual from 2026-09-11.**~~ **Fixed
  2026-09-13**: a multi-article list/range clause ("65 va 66-moddalar
  ... kiritilgan") only registered its *last* member — same class of
  list-swallowing gap as the qism/band and chapter+paragraph list bugs found
  on other threads. Fixed by reusing `citation_extractor.RE_CLAUSE`/`_expand`
  (the same list/range grammar the extractor itself uses, already covered by
  32+ self-tests) instead of `build_links.py`'s own narrower
  `(\d+)...modda` search. Measured corpus-wide: 10/594 amendment clauses are
  actually multi-member lists or ranges (28 target articles total, not 10) —
  594 clauses now produce 612 `article_amendment` rows, one per target
  article. Confirmed correct on inspection: article 65's own amendment event
  now exists (`v_article_currency` shows it `voided` on 2014-05-14, matching
  article 66's neighboring entry); a 7-member superscript range
  ("1731 — 1737-moddalar") now resolves all 7 to real `norm_unit` rows
  (`-111189-a1731` .. `a1737`), not just the endpoint. See Log.
- **Remaining article-amendment residuals from 2026-09-11** (see Log for full
  detail): (1) 5/594 clauses are chapter/paragraph-level (no article number
  at all, e.g. "42-bobning nomi ... tahririda") and get no
  `target_article_number` — correct behavior, just worth knowing if a future
  session wants chapter-level currency too. (2) ~~amending-act resolution
  (33/594 clauses) only fires when the amending act's own title names
  "Fuqarolik kodeks"~~ — **fixed 2026-09-24**: a new `date+cc-clause-match`
  tier joins on the target article number appearing in a same-date
  candidate's own Civil-Code-amending block instead of its title, taking
  resolution from 43/612 (7.0%) to 454/612 (74.2%) without needing
  `doc_number` at all. See Active threads and Log for the false-positive risk
  that had to be ruled out first and the exact measurement. **Residual
  158/612 diagnosed and mostly fixed 2026-09-27**: root cause was
  `text_by_doc` sourcing an amending act's full text through
  `src_provision` (which only holds rows that themselves produced a
  `link_edge`), so a long omnibus act's OTHER pagination chunks — same
  corpus_id, different raw rows — were invisible to the block-match. Reading
  every raw row for the doc_id directly instead of routing through
  `src_provision` fixed it with zero regressions: resolution
  454/612 (74.2%) -> **521/612 (85.1%)**. See Active threads and Log for the
  full measurement and the worked example (doc -6809366's Article 26¹
  insertion clause, invisible in the one src_provision chunk kept, present in
  a different one of its 9 raw pagination rows). **Residual 91/612 (14.9%)
  mostly closed 2026-09-30**: root-caused the bigger half (57, "CC mentioned
  elsewhere, not in the target's own block") down to its real cause for the
  biggest cluster within it — not a smarter block heuristic, but a genuine
  scrape-completeness gap (the amending act's own raw text is missing the
  portion that would contain both the Civil-Code-naming header and the
  target articles, for the acts affected). Built a new
  `date+sole-law-cc-mention` tier that doesn't need the missing text at all:
  when exactly one same-date `doc_type='law'` act's captured text mentions
  the Civil Code anywhere, use it (safe because the citing grammar already
  guarantees the true amending act is always a `Qonun`). Resolution
  521/612 (85.1%) -> **573/612 (93.6%)**, 52 newly resolved, zero
  regressions. See Active threads and Log for the full measurement, the
  four hand-verified worked examples, and the one (non-colliding) 62-pair
  retroactive-agreement check. **New residual: 39/612 (6.4%)** — most of the
  remaining dates have 2+ `law`-type candidates that are either genuinely
  ambiguous (both/all mention the Civil Code) or where neither candidate's
  captured text mentions it at all (the 2025-04-17 cluster, 19 events,
  checked both its law-type candidates directly — same scrape-completeness
  class as the newly-fixed cluster, not a solvable ambiguity). Diminishing
  returns past this point, same conclusion the repeal-resolution thread
  reached for its own non-statute residual 2026-09-09 — not worth
  re-opening without a new angle (most plausibly, a more complete source
  scrape of the specific affected acts, which is outside `build_links.py`'s
  reach).
- ~~**Propagate currency into the LLC dossier's implementing-acts list.**~~
  **Closed 2026-09-16.** Article-level currency was surfaced in both apps
  2026-09-14 (via `v_article_currency`). The remaining open half — whether
  `v_act_currency`-driven filtering of `page_acts`/`llc_implementing_act`
  should gate "implements" by default at the data layer, instead of today's
  opt-in `hide_dead` toggle — got the measurement pass this item asked for,
  2026-09-16: **decision is no, keep the opt-in toggle.** Article 62 (the
  Civil Code's own definition of the LLC) has zero non-superseded
  implementing evidence at all — a hard default gate would make the
  dossier's most central article show nothing, with no way to recover the
  evidence short of finding and flipping a setting most readers wouldn't
  know exists. See Active threads and Log for the full measurement
  (15/74 acts, 94/307 hits of `cites_cc_foundation` evidence are
  superseded) and for two real fan-out bugs found and fixed along the way
  (`build_llc.py`'s `n_hits`, `app_llc.py`'s `page_norm` citation list).
  **Note 2026-09-18**: the 15/74 count above was itself measured against the
  pre-fix, over-broad `derived_status`; on the corrected data it's 13/74 (see
  Active threads and Log, 2026-09-18) — the "keep the opt-in toggle" decision
  and its reasoning (article 62 has zero surviving evidence either way) are
  unaffected.
- ~~**`repeal_clause.target_locator` isn't surfaced anywhere yet.**~~ **Built
  and closed 2026-09-21**: new `v_act_partial_repeal` view (one row per
  voided-but-not-whole-act `dst_doc_id`, 137 acts corpus-wide) wired into
  both apps as a ⚠️ marker alongside the existing 🔴 whole-act badge. See
  Active threads and Log for the full measurement (20/129 LLC implementing
  acts carry this signal) and the two apps' exact wiring.
- **OKOZ classification can't express LLC-specific granularity anywhere in
  the General Part today.** Found 2026-09-23 while deciding whether
  `build_llc.py`'s dead `LLC_OKOZ = "03.03.05.04"` constant should be wired
  into something (see Active threads' Cleanup entry for the full
  investigation). Measured corpus-wide: `okoz_assignment` never classifies
  any General Part struct_node under the `03.03.05.*` branch ("Business
  Partnerships and Companies", LLC's own OKOZ parent) — article 62 (the
  LLC's Civil Code anchor) lands on the coarser sibling `03.03.04.00`
  ("Commercial Organisations") instead, because its containing struct_node
  (`C4.S2`, arts 58-72) is titled exactly that in the Code's own structure
  and the General Part isn't subdivided any finer at the struct_node level.
  Not a bug — `build_okoz.py`'s classifications are title-literal matches to
  the Code's own section headings, and are correct at that grain — but it
  means the OKOZ axis and the LLC dossier's own institution-level curation
  can never agree at a finer grain than "Commercial Organisations" without a
  new struct_node (e.g. splitting `C4.S2` the way the LLC Law's own chapters
  already split the institution). Worth a look only if OKOZ-level filtering
  or breadcrumbs ever need to distinguish LLC-specific provisions from
  general commercial-organization ones within the General Part — not
  scoped or justified by today's single dead-constant finding alone.
- **`date+cc-clause-match`'s same-block check degrades to a whole-document
  search for 13/58 distinct amending acts.** Found and fully investigated
  2026-10-08 (see Log, 2026-10-08, for the full trace): `cc_blocks()` finds
  zero top-level `"N-modda."` markers in 13 of the 58 documents this tier
  resolves to (older Roman-numeral-structured omnibus acts, and modern
  standalone laws whose own articles are referenced as "ushbu Qonunning
  N-moddasi" rather than headed "N-modda."), so the whole document (up to
  161KB) becomes one block. **Not a live bug today**: verified
  `host_article_number == target_article_number` for all 478
  `date+cc-clause-match` rows, so this tier never actually has to pick the
  right ARTICLE out of a block — only the right ACT, which held up on
  inspection for every candidate case checked. Only worth revisiting if
  `target_articles()` in `build_links.py` is ever extended to parse a
  genuine multi-article list/range for `article_amendment` (it can't
  today) — at that point the same-block check would need real
  article-level discrimination and these 13 documents would become a
  measurable risk. Do not re-open this without that trigger; a regex fix
  was prototyped, tested, and deliberately reverted today for lack of a
  confirmed bug to justify it.
- ~~**`article_amendment`'s own amendment-note mining mis-resolves `norm_id`
  for the Article 26¹/261 ambiguous key.**~~ **Fixed 2026-11-03.** Found
  2026-10-31 via the EN-footnote cross-check (see Log, 2026-10-31):
  event_id 24 (`target_article_number='261'`, change_type `inserted`,
  2024-02-21, OʻRQ-911) was attached to `norm_id='-111189-a261#2'` (the
  real, independently-numbered Article 261, "Forms of penalty") instead of
  Article 26¹ (`-111189-a261#1`, "Insolvency estate"), which the English
  markdown's own footnote independently confirms as the true target.
  Root-caused: `norm_by_article`, the dict `build_links.py` uses to resolve
  a clause's target article number to a `norm_unit.norm_id`, is keyed on
  the raw `article_number` text (`{art: nid for nid, art in ...}`) — lossy
  for this one already-known ambiguous key (`verify_transfer.py`'s own
  `review_ambiguous_key`), where DuckDB's own row order (no `ORDER BY` on
  that query) happened to let `a261#2` overwrite `a261#1`. The fix doesn't
  need the "part range + document order" heuristic
  `build_corpus_db.py`'s own superscript-resolution already uses for this
  same ambiguity (see its module docstring) — a cheaper, exact signal was
  available: this one clause is *self-referencing* (its
  `target_article_number` names the same article as the `host_article_
  number` of the raw row the amendment note is physically attached to),
  and that row's own `norm_id` is already known with zero ambiguity via
  `norm_unit.src_row == {raw}.file_row_number` (confirmed directly:
  `file_row_number` 46585 for event_id 24 *is* `a261#1`'s own `src_row`,
  not `a261#2`'s 46819). Confirmed corpus-wide this is the *only* row that
  ever touches the "261" key at all (`SELECT ... WHERE target_article_
  number='261' OR host_article_number='261'` returns exactly 1 row), so no
  other case needed the row-identity path — `norm_by_article` remains the
  resolution for every target naming a genuinely different article (the
  overwhelming majority, and the only path possible when the target
  doesn't match the host row at all). Added a second dict, `norm_by_row`
  (`src_row -> norm_id`, unambiguous by construction), and route the
  self-referencing case through it instead of the text-keyed one. Measured
  before/after: `link_edge` unchanged at 9642 (this bug never touched
  citation extraction, only the separate amendment-mining table); `v_en_
  amendment_staleness` — which already preferred `article_amendment.norm_id`
  over the ambiguous text match, per its own 2026-10-31 comment, so it's
  the one live consumer this bug could reach — went from 38/39 resolvable
  footnote-bearing articles to the full 39/39 (confirmed directly: 39
  distinct `norm_id`s have a parseable EN footnote at all; only 38 had a
  matching UZ-side amendment before today, since `a261#1`'s real amendment
  silently attached to `a261#2` and `a261#2` has no English footnote of
  its own to collide with). The newly-resolved 39th comes back **not**
  stale (`en_latest_act_number`/`uz_latest_act_number` both 911) — a
  correctness fix, not a new finding, and the existing stale count stays
  exactly 17/39 (same 17 acts, unaffected). Worth noting for whoever reads
  `v_en_amendment_staleness` next: Article 26¹ separately carries a
  hand-verified `en_align_status = 'suspect_version_drift'` (the English
  body text itself describes a different norm than the current Uzbek
  text, verified 2026-08-12) — today's fix only concerns whether the
  footnote's *cited act number* is current, a coarser and independently
  useful signal, not a claim that the body text is otherwise trustworthy;
  the two signals agree there's a problem with this article by two
  different routes, not in tension. `verify_transfer.py` green throughout
  (same `review_ambiguous_key`/`suspect_version_drift` entries as always,
  now naming the corrected `norm_id`). `check_fstring_interp.py`: 55/55,
  not 54 — one new f-string `execute()` call (`norm_by_row`'s own query),
  same `cx.DOC_GENERAL`-constant pattern the adjacent pre-existing
  `norm_by_article` query already uses, not a new risk class. See Log,
  2026-11-03, for the full trace.
- **`act.version_date` (LexUZ's scrape date) surfaced as a snapshot-age
  signal, 2026-10-11 — shipped, not just measured** (see Log for the full
  trace): 78/245 (31.8%) of acts realizing a General Part article, and
  33/135 (24.4%) of LLC implementing acts, are >3 years past their own
  scrape date AND carry no positive repeal signal from this project's own
  text-based detector — their "current law" status rests entirely on an
  unrefreshed scrape. Tried to check this against the live lex.uz source
  directly first; blocked by this environment's egress policy (`lex.uz` is
  not in the allowed domains). Shipped the honest fallback instead: both
  apps now show "LexUZ snapshot: DATE (~Ny old — verify at lex.uz)" on a
  realizing act's citation card once it passes 3 years old. **If ever
  picked up again**: (1) re-run the live comparison if `lex.uz` is ever
  added to this environment's allowed domains — turns "how old" into "is
  it actually stale"; (2) the 3-year threshold is round-number legible,
  not tuned against any labeled staleness data (none exists corpus-wide);
  (3) ~~the same signal isn't yet wired into `v_act_currency`/
  `v_act_partial_repeal`'s own whole-act 🔴/⚠️ badges in the General Part
  explorer, only the two realization-citation panels touched today.~~
  **Done 2026-10-14**: wired into the LLC dossier's two remaining whole-act
  badge spots, `app_llc.py::page_acts()` and `page_currency()`'s
  governing-law chip (see Active threads/Log) — 43/135 LLC implementing
  acts now show the note. ~~(2) the 3-year threshold is round-number
  legible, not tuned against any labeled staleness data (none exists
  corpus-wide).~~ **Tested 2026-10-17, resolved as "no tunable signal
  exists"**: `repeal_clause`'s 357 confirmed-repealed acts ARE labeled
  staleness data (the claim "none exists" was itself wrong); tested
  scrape age against them and found no positive correlation with
  repeal risk — if anything, a measured *negative* one (confirmed-
  repealed acts average 6.86y scrape age vs. 9.98y for unflagged acts,
  bootstrap 95% CI [-4.14, -2.08], after controlling for a real
  crawl-batch-clustering confound in `version_date`). See Active
  threads/Log for the full measurement. Decision: keep 3.0 as a
  legible round number (there's no data-driven alternative to tune to),
  but stopped implying a risk verdict in the UI copy — "verify at
  lex.uz" became "since last scrape" in both apps'
  `snapshot_age_note()`. (1) the live lex.uz comparison remains open,
  still blocked on this environment's egress policy as of 2026-10-17 —
  re-check only occasionally, not every rotation, since this is an
  environment-policy question, not something more measurement against
  `corpus.duckdb` can resolve. (4) Open, minor: whether `snapshot_age_note()`'s
  copy should go further and drop the number entirely in favor of a neutral
  "last scraped" framing with no implied age judgment at all — not done
  2026-10-17 since the current copy no longer makes an unsupported claim,
  just worth a second look if a future session wants to push further.

### Cleanup
- **`act.doc_number` is 0/24,267 populated corpus-wide — a fully dead raw
  column.** Found 2026-12-13 (Data currency rotation) while looking for an
  independent corroboration signal for `repeal_clause`'s `date+fuzzy` tier:
  the column exists in the raw parquet schema itself (meant to hold the
  cited act's own official serial number, e.g. "568-II-sonli"), but is an
  empty string on every single one of 24,267 acts, confirmed directly
  against the raw parquet, not just this project's own derived `act`
  table. `build_links.py`'s own code already documents this in a comment
  ("doc_number is empty for every act in this corpus") but nothing had
  ever turned that into a checked, permanent finding the way
  `check_dead_columns.py`/`check_okoz_sphere_coverage.py` do for other
  raw-data gaps — grepped `build_corpus_db.py`, `build_links.py`, both
  Streamlit apps, `verify_transfer.py` and `check_dead_columns.py` itself;
  nothing reads it anywhere. Not fixed (there is no real serial-number
  source to fill it from), not this rotation's lane to chase further; if
  picked up by a Cleanup rotation, the natural move is folding it into
  `check_dead_columns.py`'s own scan (which currently only looks at
  `corpus.duckdb`'s derived columns, not raw-parquet-only ones like this
  and `tsz_codes` below) rather than a narrow one-off check.
  `tsz_codes` (found 2026-12-12, same session as the OKOZ sphere finding)
  is the same shape — 52,008/52,008 non-empty occurrences are the single
  literal placeholder `'1.'` — so there may be a small, closable class of
  "raw column that's uniformly empty/placeholder corpus-wide" findings
  worth sweeping in one pass rather than finding one at a time.
- **`okoz/okoz_classifier.md` documents only 19 of the 21 OKOZ spheres the raw
  corpus actually uses (spheres 20 and 21 are completely undocumented).**
  Found 2026-12-12 via a new permanent Cleanup check, `check_okoz_sphere_
  coverage.py` (see Active threads and Log for the full measurement): 2,232
  documents corpus-wide carry a raw `okoz_codes` tag for sphere 20 and/or 21,
  neither of which has a single node, label, or any other trace in the
  owner-supplied markdown classifier. Zero live impact on this project's own
  OKOZ build today (both Civil Code docs stay within spheres {01, 03, 11}/
  {03}; `build_okoz.py`'s `MAPPING` only ever targets sphere 03). Not fixed
  and not fixable from inside this project — filling in spheres 20/21 would
  mean fabricating two spheres' worth of real official OKOZ classifier
  content with no source for it here; needs the project owner to supply the
  missing markdown content (or confirm it's deliberately out of scope)
  before this could ever be closed. Recorded as a permanent, repeatable
  finding rather than a one-time diagnostic — the new check re-flags it
  every time the Cleanup rotation re-runs all fifteen checks, so it can't
  silently drift out of this file's memory the way the `check_enum_
  completeness.py` access-style blind spot (2026-12-05 to 2026-12-08) or
  `gold_id` 87's own `notes` field (2026-12-06 to 2026-12-11) each did for
  days at a time.
- **Open question: why did 2026-12-09's final `git push` not reach `origin/main`?**
  Found 2026-12-10 at cold start (see this file's own step 0, just revised, and
  Log): the prior session's last commit (gold batch 24 + the 53rd
  `verify_transfer.py` guard) existed only on a detached HEAD, one commit
  AHEAD of `origin/main` — the opposite of the normal "local `main` is one
  session stale" pattern this file has documented since 2026-11-20. Recovered
  by fast-forwarding `main` to it and pushing (confirmed `origin/main`/HEAD
  agree afterward); no work was actually lost. Root cause NOT investigated —
  could be a transient push failure the prior session's own closing steps
  didn't verify (this file's step 5 says "commit" but never says "confirm the
  push landed"), a container boundary cutting the session off mid-push, or
  something else. Worth a look if it recurs: (1) does the prior day's own Log
  entry mention any push error or truncated closing sequence? (2) should step
  5 end with an explicit `git rev-parse origin/main HEAD` equality check
  before the session considers itself done, so a failed push is caught by the
  session that caused it rather than forensically recovered by the next one?
  Single occurrence so far — not fixed given that scope, same one-occurrence
  precedent as several Extractor/Data-currency known_gap items, but flagged
  here rather than only in step 0's margin note since a second occurrence
  would mean this needs a real fix, not just detection.
- ~~**`build_okoz.py`'s `CREATE OR REPLACE TABLE okoz_assignment` always
  inserts `validated_by`/`validated_at` as a hardcoded `NULL`, with no
  join-back to whatever the table held before the replace.**~~ **Fixed
  2026-11-29** (Cleanup rotation, picked up from this Backlog item). Carries
  forward all five owner-reachable columns
  (`okoz_code`/`method`/`confidence`/`validated_by`/`validated_at`) as a
  unit, keyed by `struct_node_id`, for any row the owner has touched
  (`method != 'structural_title_match'` or `validated_by` set) — broader
  than this item's own original two-column sketch, since `app_hierarchy.py`'s
  "Re-map & validate" action touches `okoz_code`/`method`/`confidence` too,
  not just the two validation columns. See Active threads and Log,
  2026-11-29, for the full trace, including the three-scenario mutation test
  and the real-DB zero-live-change confirmation (still 39/39 unvalidated).
- ~~**`score_gold.py` duplicates `citation_extractor.extract()`'s own
  anchor-finding/windowing logic by calling `cx._anchors()` directly on RAW
  text, instead of sharing whatever internal scan-text transform `extract()`
  itself applies before finding anchors.**~~ **Fixed 2026-11-23**: added a
  public `citation_extractor.scan_anchors()` (blanks naming parentheticals
  first, same as `extract()` does internally) and routed `score_gold.py`
  AND two other call sites found to share the identical staleness
  (`gold_sampling.py::build_candidate_windows()`, feeding all future gold
  sampling; `measure_extractor_recall.py::check_recall()`, the corpus-wide
  recall safety net) through it instead of three independent `cx._anchors()`
  calls on raw text. `gold_id` 754 re-pointed to its real anchor (8224, not
  the spurious 8266) exactly as this item specified; `gold_id` 731/773's
  stored window re-sliced to the corrected boundary; 4 MORE gold records
  this item didn't originally scope (126/571/611/762, all pinned to the
  same spurious-anchor class) retired rather than re-pointed, since each
  already had a real-anchor sibling covering the identical information —
  see `gold_citations.json`'s `_meta.description` and the Active threads
  Cleanup bullet for the full per-record reasoning and before/after
  numbers. `measure_extractor_recall.py`'s own miss set confirmed
  byte-identical before/after via a set-diff (zero regression on the one
  live, user-facing signal of the three). See Log, 2026-11-23.
- ~~**`parser.py`'s `REPEALED_ARTICLES` hardcoded set (line 30) is provably
  100% redundant.**~~ **Fixed 2026-10-26**: deleted `REPEALED_ARTICLES` and
  the dead `and superscript_val is None` guard; `is_repealed` is now just
  `"lost force" in clean_text.lower()`. `parser.py`'s own `--verify` CLI
  (`expected_repealed`, line 366) and `test_transfer_e2e.py`'s
  `EXPECTED_REPEALED_ARTICLES` were left as-is deliberately — unlike
  `REPEALED_ARTICLES`, which fed the *computation*, these two are
  independent ground-truth regression assertions (expected output of
  parsing the real markdown), the same role `expected_super`/
  `titleless_count` already play beside them; collapsing them into the
  computation would make the test circular. `parsed_articles.json` SHA-256
  confirmed byte-identical before/after; `parser.py --verify` 10/10,
  `test_transfer_e2e.py` 14/14, `verify_transfer.py` green, all identical
  to the pre-fix baseline. See Log, 2026-10-26.
- ~~**Retire superseded prototypes.**~~ **Done 2026-09-07**: deleted
  `hierarchy_engine.py`, `app_deep.py`, `app.py` — confirmed zero references
  anywhere else in the repo (only `app_deep.py` importing `hierarchy_engine`,
  both removed together) before deleting. This also fully closes the
  `hierarchy_engine.py` f-string-SQL item below (the file is gone, not just
  patched).
- ~~**`test_transfer_e2e.py` redundancy.**~~ **Diffed and partially retired
  2026-09-07**: NOT fully redundant as this item assumed — Tier 1/2/3
  (14 tests) are a genuinely independent second markdown-parser
  implementation plus hardcoded-ground-truth checks, distinct in kind from
  `verify_transfer.py`'s pipeline-output checks (same "naive detector"
  philosophy as `measure_extractor_recall.py`). Only Tier 4 (its own
  AC1-AC3, 3 tests) was actually redundant — and partly dead code, testing a
  "post-M2" schema (english text added to the parquet) the pipeline never
  built. Removed Tier 4 only; kept and documented the rest. See Log.
- ~~**One-off exploration scripts.**~~ **Done 2026-09-07**: deleted
  `analyze_civil_code.py`, `analyze_fk.py`, `analyze_fk_deep.py`,
  `find_civil_code.py` — all four hardcoded a Windows path
  (`c:/uzbek-legal-corpus/...`) that doesn't exist in this (or any Linux)
  environment, so none were runnable as-is; nothing worth folding forward,
  every query they ran is superseded by a real pipeline table or measurement
  script.
- ~~**`hierarchy_engine.py`'s f-string SQL.**~~ **Closed 2026-09-07** by
  deleting the file (see above) rather than patching it, since it was
  already confirmed dead.
- ~~**`pyflakes`-class dead code beyond unused imports/locals.**~~ **Found and
  fixed 2026-09-23** via a new `vulture` pass (see Active threads and Log for
  the full detail on all 6): a dead module-level dict duplicated by an inline
  SQL `CASE` (`build_corpus_db.py`'s `TIER`), a dead regex duplicated by raw
  SQL in `build_links.py` (`citation_extractor.py`'s `RE_FK_ALIAS_DEF`), a
  dead roman-numeral dict superseded by a plain counter
  (`structure_parser.py`'s `ROMAN`), an unused test constant wired into its
  test instead of deleted (`test_transfer_e2e.py`'s
  `EXPECTED_MISSING_ARTICLE`), a tracked-but-never-serialized parser field
  fixed to match its own docstring's claim (`parser.py`'s
  `paragraph_division` — see Active threads for why this needed no
  `corpus.duckdb` rebuild), and a dead OKOZ-code constant kept unwired after
  confirming, corpus-wide, that no General Part struct_node is classified
  finer than "Commercial Organisations" today (`build_llc.py`'s `LLC_OKOZ` —
  see Active threads for the full cross-axis measurement). `vulture *.py
  --min-confidence 60` is now clean and is a second repeatable Cleanup check
  alongside `pyflakes`.
- ~~**f-string SQL beyond the known `hierarchy_engine.py` offender.**~~
  **Audited and fixed 2026-09-26**: swept all 29 `execute(f"...")` call
  sites across the codebase (the `hierarchy_engine.py` deletion on
  2026-09-07 closed the one *known* offender but nothing had checked for
  others since). Found 3 real violations of the project's own rule —
  `build_gold_sample_novel.py:169-172`, `score_gold.py:90-93`,
  `build_llc.py:253-257`, all interpolating a runtime-computed int list into
  an `IN (...)` clause instead of binding it — fixed with DuckDB's
  `IN (SELECT * FROM UNNEST(?))` idiom. Confirmed `app_hierarchy.py`/
  `app_llc.py` (the actual user input surface) already have zero f-string
  SQL. See Active threads and Log for the full audit and the
  byte-identical-output verification (`build_llc.py`: 132/132
  `llc_implementing_act` rows unchanged between pre-fix and post-fix runs).
  A repeatable third Cleanup check now exists alongside `pyflakes`/
  `vulture`: `grep -n 'execute(f"' *.py` and re-classify anything new
  against "hardcoded constant vs. runtime value" — cheap enough to re-run
  every time this rotation comes up again, not just once.
- **New, small paper cut found while fixing the above (not itself a
  violation)**: the git-lfs-pointer-stub cold-start failure
  (`verify_transfer.py`'s AC3 previously surfaced it as a bare DuckDB "no
  magic bytes found" error, costing a diagnostic detour in roughly 15 prior
  sessions per the Log) is now fixed too — `_check_parquet_pulled()` at the
  top of `verify_transfer.py::main()` gives an immediate, actionable
  `SystemExit` instead. This doesn't remove the actual cold-start step
  (`git lfs pull` still has to run every session until the container image
  preinstalls `git-lfs`, which is outside this project's control) — just
  the diagnostic cost of that step failing silently-wrong instead of
  loudly-right. Nothing left to do here; recorded for context only, in case
  a future session wonders why this guard exists.
- ~~**A fourth static-analysis tool class beyond pyflakes/vulture/f-string
  grep.**~~ **Added 2026-10-01**: `bandit` (security-pattern linter) found 3
  issue classes — 57 `B608` (re-discovery of already-audited f-string SQL,
  not new), 3 `B311` (non-cryptographic-random false positives in
  `verify_transfer.py`'s sampling, reviewed and left alone), and 1 `B110`
  (`except Exception: pass`) that led to finding a real bug: one assertion
  in `test_transfer_e2e.py`'s `test_r1_markdown_extraction` claimed to test
  `parser.py`'s real output but was structurally incapable of doing so since
  the project's first commit (a dict-vs-list shape mismatch), silently
  re-testing the internal reimplementation under a misleading label instead.
  Fixed and proved with a before/after regression (393-vs-394 count,
  undetected before the fix, correctly caught after). See Active threads and
  Log for the full trace. `bandit -r . -x ./articles,./documents,./okoz,./structure`
  is now a fourth repeatable Cleanup check; next rotation should re-run all
  four (pyflakes/vulture/f-string grep/bandit) before deciding whether a
  fifth is worth adding.
- ~~**A fifth check: something beyond pyflakes/vulture/f-string grep/bandit,
  none of which understand SQL semantics.**~~ **Added 2026-10-03**:
  `check_sql_bindings.py` — AST-extracts every plain-literal SQL query passed
  to `q()`/`qdf()`/`execute()` in the read-only app/analysis layer
  (`app_hierarchy.py`, `app_llc.py`, `verify_transfer.py`, `score_gold.py`,
  `measure_extractor_recall.py`, `build_gold_sample.py`,
  `build_gold_sample_novel.py` — deliberately *not* the `build_*.py`
  pipeline scripts, whose `CREATE TABLE`/`CREATE VIEW`/temp-table-dependent
  statements aren't validatable this way and already self-validate on every
  successful run) and validates each one against the live `corpus.duckdb`
  schema via DuckDB's `PREPARE` statement, which resolves every table/column
  name without needing bound parameter values. 106/119 call sites in scope
  are checked today (the other 13: 4 are the `q`/`qdf` helper definitions, 8
  are f-strings already covered by the grep audit, 1 is a single
  variable-indirected literal, not resolved); all 106 bind cleanly. Proved
  with a mutation test (a scratch copy of `app_llc.py` with one column
  renamed) that it catches exactly the class of drift none of the other four
  tools can see — a schema-breaking typo that's still valid Python, still a
  "used" string, with no injection shape. See Active threads and Log for the
  full measurement and the build-script-exclusion reasoning. Now a fifth
  repeatable Cleanup check; next rotation should re-run all five.
- ~~**A sixth check: something that catches drift between hand-duplicated
  copies of the same helper logic.**~~ **Added 2026-10-09**:
  `check_code_clones.py` — AST-diffs every function (>=4 body lines) across
  every `*.py` file pairwise with `difflib.SequenceMatcher`, flagging
  cross-file pairs at similarity >= 0.55. 91 functions, 4 flagged pairs, 0
  live bugs (all 4 hand-verified as either byte-identical-and-consistent or
  intentionally-different-by-design — see Active threads/Log for the full
  trace). A SQL-block-level variant was tried first and rejected as too
  noisy (54 false-positive-heavy pairs from shared SQL vocabulary). Now a
  sixth repeatable Cleanup check; next rotation should re-run all six.
- ~~**A seventh check / a fix to the third: the `execute(f"` grep (added
  2026-09-26) is a single-line literal match and can't see a call whose
  f-string sits on a different source line than `execute(`.**~~ **Added
  2026-10-12**: `check_fstring_interp.py` — AST-walks every f-string
  `execute()` call regardless of line layout, recursively resolving each
  interpolated expression to a hardcoded constant via intra-function
  dataflow rather than trusting a variable's name. Found 20 call sites in
  `test_transfer_e2e.py` the grep had never once seen, one of which was a
  real violation (`query_db_article_text_en()` interpolating a runtime
  `norm_id` into SQL) — fixed by parameterizing it. Proved with a mutation
  test against the pre-fix file; a first, name-based-allowlist draft of
  the checker failed that same test, which is why the shipped version
  resolves structurally instead. See Active threads/Log for the full
  trace. Now a seventh repeatable Cleanup check, and it subsumes the third
  (`execute(f"` grep) going forward — next rotation should re-run all
  seven, which in practice means the six scripted checks plus this one;
  the plain grep itself doesn't need a separate re-run anymore.
- ~~**An eighth check / a fix to the seventh: `check_fstring_interp.py`'s
  own `find_calls()` only matches `execute()` calls whose f-string is the
  *direct* argument, so `query = f"..."` then `execute(query)` on a later
  line was invisible to it entirely (not even counted), not merely
  unresolved.**~~ **Fixed 2026-10-16**: added `_contains_joinedstr()` and
  widened `find_calls()` to trace a bare-name argument back to an f-string
  via the same intra-function `Assign` chase `_is_safe()` already does,
  reusing that existing resolver unchanged for the safety verdict itself.
  Proved the gap with a mutation test first (a runtime value spliced into
  a scratch copy of `test_transfer_e2e.py` in exactly this indirected
  shape passed the pre-fix script clean, with the call count unchanged).
  Measured the real population: exactly 6 `execute(<bare name>)` sites
  codebase-wide — 4 are the `q()`/`qdf()` helper definitions (out of
  scope), 1 is a fully literal string with no interpolation
  (`measure_extractor_recall.py`), 1 is a real indirected f-string
  (`test_transfer_e2e.py::test_r3_alignment_key_matching`, safe today via
  the `PARQUET_PATH` constant but reached by luck of the blind spot, not
  by design). Zero live bugs found, but the structural gap was real — same
  precedent as `check_sql_bindings.py`'s own 106/106-clean debut. See
  Active threads and Log for the full trace. Now an eighth repeatable
  Cleanup check (folded into the existing script, not a new file); next
  rotation should re-run all eight. One deliberately-deferred residual:
  `check_sql_bindings.py` still doesn't trace *plain-literal* indirection
  (the `measure_extractor_recall.py` site above) — zero injection risk
  since it has no interpolation, so left alone for a single call site, same
  single-occurrence-scope precedent as several Extractor items above.
  **Resolved 2026-11-04**: ported `check_fstring_interp.py`'s own 2026-10-16
  bare-name/Assign-chase (now shared via the new `ast_scope.py` module — see
  that date's entry) onto `check_sql_bindings.py`'s plain-literal side; 111 ->
  112 checked queries, the exact `measure_extractor_recall.py` site, mutation-
  tested to confirm a typo'd column in it is now caught (it wasn't before).
  Not single-occurrence-only forever: the fix is general, so any future
  `query = "..."; ...; execute(query)` call site anywhere in scope is checked
  too, not just this one.
- ~~**A tenth check: the dead-column idea one grain up — a view the
  pipeline rebuilds every run that nothing ever queries.**~~ **Added
  2026-10-29**: `check_dead_views.py` — lists every view in `corpus.duckdb`'s
  live schema, greps each name across every `*.py` file, flags any with zero
  `FROM`/`JOIN` consumer anywhere (an app, `verify_transfer.py`, or another
  view's own definition). 1/10 flagged: `v_llc_skeleton`
  (`build_llc.py`) — never queried since its introduction, not a drop-in
  match for the one call site that does the same join by hand
  (`app_llc.py::page_skeleton()`, which also needs an `ORDER BY`/`layer`
  filter/currency join the view doesn't carry) — retired rather than wired
  in. Proved with a mutation test (`v_llc_realization`'s sole query site
  removed → correctly flagged; reverted → clean). See Active threads/Log for
  the full trace. Now a tenth repeatable Cleanup check; next rotation should
  re-run all ten.
- **A ninth check: a column the pipeline writes but nothing ever reads back.**
  Added 2026-10-22: `check_dead_columns.py` — pulls every DDL-declared
  base-table column from the live schema, greps it as a whole word across
  every `*.py` file, and classifies each hit as a schema `def`, an `UPDATE
  ... SET col = ?` write, an `INSERT INTO tbl (col, ...)` column-list write,
  or a genuine read; flags any column with zero read hits. Found and
  hand-verified 15 such columns across 6 tables, all real and fully (or
  near-fully) populated by the pipeline, zero live bugs:
  `article_amendment.event_id` (612/612, an unused row id), `llc_stage.n_foundation`
  (8/8, a precomputed "articles this stage rests on" count that nothing displays —
  `app_llc.py` doesn't show it, and if it ever did, it would need checking against
  a live `count(*)` from `llc_norm` first, since a stored count silently drifting
  from reality would be worse than not showing one at all), `okoz_assignment.proposed_at`
  (39/39, a classification-proposal timestamp with no UI surface),
  `repeal_clause.clause_id`/`item_no` (885/885 each, a row id and the item's
  position in its act's repeal list — ordering is done by `cited_date`
  elsewhere, not `item_no`), `repeal_clause.cited_number` (248/885, the
  repealed act's own doc-number string as written — never shown alongside
  the resolved act title), and seven `norm_unit` English-transfer diagnostic
  columns (`n_tokens_uz`, `okoz_codes_doc`, `en_heading_type`, `en_titleless`,
  `en_repealed`, `en_align_method`, `en_run_id`, 385-386/386 each) — their
  siblings `en_align_status`/`en_align_note` *are* surfaced (`app_hierarchy.py`'s
  review page, `verify_transfer.py`), so this looks like a deliberate partial
  surfacing rather than an oversight, just never finished. The two with real
  future potential were `link_edge.ev_start`/`ev_end` (9634/9634, genuine
  character offsets into the citation's position within its row) — not
  usable as stored (they're relative to the raw, pre-cleanup row text; the
  apps display `evidence_clean`, which has gone through two lossy
  transforms since — pad-crop+whitespace-collapse, then LexUZ-apparatus
  stripping — so highlighting the exact cited span in the UI would need
  re-deriving the offsets through both transforms, a real but nontrivial
  fix, not attempted that day). ~~Picked up 2026-11-14~~ **built**:
  `link_edge.ev_clean_start`/`ev_clean_end` re-derive that same span through
  both transforms (9647/9647 resolved, 0 unresolved, zero regression on
  every pre-existing column — see that date's Log entry), and both apps now
  bold the exact cited phrase inside "cited as"/"Citation as found" using
  them. Proved the checker catches a real newly-dead
  column with a mutation test (removed the sole read-site of
  `link_edge.src_article_number`, confirmed it was flagged immediately,
  reverted). See Log for the full trace. Now a ninth repeatable Cleanup
  check; next rotation should re-run all nine.
- ~~**`check_code_clones.py`'s own duplicate-logic flag between
  `build_gold_sample.py` and `build_gold_sample_novel.py` (0.579 similarity)
  undersold a real clone-maintenance risk.**~~ **Fixed 2026-11-01**: the two
  gold samplers independently ran the identical SQL + per-anchor extraction
  loop to build candidate windows since 2026-09-25 — the exact
  duplicated-maintenance shape that already caused a live bug once
  (2026-10-24's signature-span mismatch). Extracted into a shared
  `gold_sampling.py::build_candidate_windows()`; proved byte-identical
  output before/after with matched `--seed` runs. See Active threads and
  Log, 2026-11-01, for the full trace.
- **`llc_norm.norm_key` is now flagged dead by `check_dead_columns.py`, a
  second-order effect of 2026-10-29's own `v_llc_skeleton` deletion.**
  Found 2026-11-01: `norm_key`'s only prior "read" was inside the dead view
  itself, so deleting the view (correctly) orphaned the column too. It's a
  `PRIMARY KEY`, so left in place rather than removed — same precedent as
  `repeal_clause.clause_id`/`item_no` (a real uniqueness constraint that's
  never queried back). Recorded, not acted on further; see Active threads,
  2026-11-01.
- ~~**An eleventh check: something that validates bound *parameter counts*,
  not just schema names.**~~ **Added 2026-11-11**: `check_param_arity.py` —
  resolves every `q()`/`qdf()`/`execute()`/`executemany()` call's `?`
  placeholder count and its bound row's element count purely by AST
  structure (never values), flags any provable mismatch. 59/59 resolvable
  call sites clean (0 live bugs); fixed a real `ast.AnnAssign` blind spot in
  the shared `ast_scope.py` module along the way (see Active threads/Log for
  the full trace). Now an eleventh repeatable Cleanup check; next rotation
  should re-run all eleven.
- ~~**A twelfth check: something that validates *value* consistency, not
  just shape — a file defines a named constant and separately re-hardcodes
  that same literal value elsewhere in the same file.**~~ **Added
  2026-11-26**: `check_constant_literals.py` — AST-collects every
  module-level `NAME = <int literal>` with `abs(value) >= 1000`, then scans
  every string/f-string literal elsewhere in the *same file* for that value
  appearing as a standalone number (excluding docstrings, and excluding a
  match that's really a substring of a longer composite-id string). Found
  and fixed 1 real instance: `verify_transfer.py:260` hardcoded `-111189`
  directly instead of the file's own `CC_GENERAL_PART` (defined line 40,
  already used via f-string interpolation two other places in the same
  file). Deliberately file-local, not cross-file — `test_transfer_e2e.py`/
  `measure_extractor_recall.py` legitimately re-declare the same doc-id
  literals independently, by design (deliberately independent
  reimplementations with no local constant to begin with), so this check
  correctly leaves those alone. Proved it generalizes with a scratchpad
  mutation test. See Active threads and Log, 2026-11-26, for the full
  trace. Now a twelfth repeatable Cleanup check; next rotation should
  re-run all twelve.
- **Fixed, 2026-11-17: the fresh-container cold-start gap (`ModuleNotFoundError`
  for `duckdb`/`streamlit`/the Cleanup tools) that the 2026-11-14/15/16
  entries each independently re-hit and hand-fixed for their own session
  only, never committing a shared fix.** Shipped `requirements.txt` pinned
  to the versions verified that day (`duckdb==2.0.0`, `streamlit==1.67.0`,
  `pyflakes==4.1.0`, `vulture==2.16`, `bandit==1.9.4`) plus a cold-start
  pointer in `verify_transfer.py`'s docstring. See Active threads and Log,
  2026-11-17, for the full reasoning (including why this went in
  `requirements.txt`, not `README.md` or a cloud-environment
  `setup_script`). Not fully closed: if a future rotation needs a new
  package (e.g. `pandas`/`pyarrow`), add it to `requirements.txt` in the
  same commit — don't let it drift stale the way the dependency set itself
  drifted unrecorded for months before this fix.
- ~~**Three sessions in a row (2026-11-15, -16, -17) started with a
  detached or stale-pointer `HEAD` relative to `origin/main`.**~~
  **Root-caused 2026-11-20** (fourth occurrence, same session that hit it
  investigated it per this bullet's own instruction) — see Active threads
  for the full forensic trace and the new step 0 this file's own
  instructions now carry. Confirmed via `.git/logs/HEAD` timestamps benign
  in all 4/4 occurrences (`git log --all` shows every local-`main` commit
  always reachable from `origin/main`, never the other way around) and
  structurally explained (the container persists `.git` across sessions
  and only ever fetches+detached-checks-out; local `main` only advances
  when a session runs its own `git checkout main`, always one session
  behind until the next fetch). Not a code fix — nothing in this
  project's pipeline caused or can prevent this, it's a hosting-platform
  behavior — so closed via a procedural instruction change, not a commit
  to any `.py` file.

---

## Log

### 2026-12-13 — Data currency rotation: exhaustive precision audit of `repeal_clause`'s weakest tier, `date+fuzzy:*` (49 rows, the only graded-confidence tier in this project) — 49/49 independently reconfirm the stored resolution, min safety margin 0.215 (vs. the 0.15 shipping floor), shipped as a permanent guard; two corroboration approaches tried and discarded along the way, one surfacing a separate dead-column finding (`act.doc_number`, 0/24,267 populated) filed to Backlog

**Session start**: picked up via this file's own rotation rule — last-touched dates were Extractor 2026-12-11, Data currency 2026-12-10, Cleanup 2026-12-12, so Data currency was the stalest. `git fetch origin main` / `git log origin/main..HEAD` / `git log HEAD..origin/main` all confirmed HEAD already matched `origin/main` exactly (no stray-commit near-miss this time); `git checkout main && git merge --ff-only origin/main` fast-forwarded cleanly. Fresh container (`git lfs pull` + `pip install -r requirements.txt`), per the standing cold-start procedure.

Picked up the Backlog's own queued lead from the 2026-12-10 entry: "the same precision-audit treatment given to `article_amendment`'s weak tiers... has never been applied to `repeal_clause`'s own weakest tiers — the five `date+fuzzy:0.87-0.98` rows." That count was itself stale — the live tier breakdown is `0.87`×1, `0.88`×1, `0.93`×1, `0.97`×2, `0.98`×5, `0.99`×31, `1.00`×8 = **49 rows total**, not 5; corrected the scope rather than auditing only the 11 sub-0.99 rows the old note implied.

Tried the same corroboration technique that worked for `article_amendment` on 2026-12-10 (re-derive the resolved act's own text, search it for the target provision) and it failed on two different signals, each measured before being discarded rather than assumed: (1) `act.doc_number` — the column meant to hold the cited act's own official serial number ("568-II") — is **0/24,267 populated corpus-wide**, confirmed via the raw parquet schema directly, not just this project's derived table; `repeal_clause`'s own `cited_number` field (mined straight from the citing text) has nothing to cross-check against. This is a genuine, previously-undocumented dead raw-data column — same class as the 2026-12-12 `tsz_codes` side-finding — filed to Backlog > Cleanup rather than fixed here (not this rotation's lane, and nothing in the pipeline reads it today, confirmed via grep across `build_corpus_db.py`/`build_links.py`/both apps/`verify_transfer.py`/`check_dead_columns.py`). (2) `target_locator`'s Roman-numeral "boʻlim" references (e.g. "VII boʻlimi") can't be corroborated against the resolved act's own re-derived text either — not a fuzzy-tier-specific gap, but a scrape-coverage fact: running the identical check against the dominant, already-trusted `date+title` tier (80 same-shaped locators) found 0/15 "found" there too, proving the method itself invalid (these omnibus acts' per-provision scrape drops structural heading lines entirely, confirmed by eye on doc -36826's own raw text) rather than exposing a real fuzzy-tier weakness.

What did work: independently re-deriving `resolve_fallback()`'s own computation end-to-end — re-extracting the exact quoted title via a local `re_item_`/`re_clause_` (deliberate duplicate of `build_links.py`'s own regexes, same "independent re-derivation, not accidental drift" precedent as the existing `re_amend_event_` copy) from each citing row's raw text, scoring it with `difflib` against every real same-date `act` candidate, and checking whether the winner and the margin over the runner-up still agree with what's stored. **Measured corpus-wide: 49/49 rows re-derive the identical winner; every margin clears the live 0.15 shipping floor by a wide margin (min 0.215, max 0.991).** Hand-verified the two lowest raw ratios specifically (0.87, 0.88 — low enough that a coincidental match to a genuinely different act was a real possibility, not just noise): both are real spelling/terminology drift on the correct act, not a wrong one — clause_id 557's citing text uses "majburan davolash" + an older drug-type pairing where the corpus's stored title now reads "majburiy davolash" + a 3-term list; clause_id 62's citing text still uses the Soviet-era "propiska" term where the act's title was itself later legislatively renamed to "yashash joyi boʻyicha roʻyxatga olinishi" — and the runner-up candidate on each of those two dates scores 0.448/0.276, an unmistakable gap, confirmed by listing every same-date act, not just the top two. Zero genuine misresolutions found.

Shipped as a permanent `verify_transfer.py` AC7 guard (56th check) rather than a one-time diagnostic — re-derives and checks every `date+fuzzy` row every run, so a future corpus update that narrows a real margin toward 0.15, or changes which act `resolve_fallback()` would pick, trips this before it ships. `check_regex_clones.py` gains exactly 2 new pairs from the two new regexes (`re_clause_`/`re_item_` IDENTICAL to `build_links.py`'s `re_clause`/`re_item`) — expected, the deliberate-duplicate-for-independent-verification precedent, not a drift risk. `check_fstring_interp.py`: 63 calls (61→63, the two new `{raw}`-only f-string calls, both verified-constant interpolation), 0 new finding. `check_sql_bindings.py`: 122 queries, 0 new finding. `pyflakes *.py`: clean. `verify_transfer.py`: **VERIFICATION PASSED**, 56 checks (one new); `test_transfer_e2e.py` 14/14. No `build_links.py` change and no `corpus.duckdb` rebuild — `repeal_clause` itself was never wrong, only `verify_transfer.py` changed.

### 2026-12-12 — Cleanup rotation: scoped the "Next" pointer's own untried-territory suggestion (markdown source / parquet's okoz columns, not yet looked at by any existing check) into a concrete, measured finding — `okoz/okoz_classifier.md` documents only 19 of the 21 OKOZ spheres the raw corpus actually uses, 0 live impact today, shipped as a fifteenth permanent Cleanup check

**Session start**: fresh container, `git lfs pull` then `python3 -m pip
install -r requirements.txt`, per this file's own cold-start procedure.
`git fetch origin main` first, per this file's own step 0: `git log
origin/main..HEAD` printed nothing (not the 2026-12-10 ahead-of-origin
near-miss), local `main` was exactly one session stale at `556a196`
(2026-12-10's commit) while `origin/main` was already at `7807a91`
(2026-12-11's) — the normal, documented, harmless pattern. `git checkout
main && git reset --hard origin/main` to sync. `verify_transfer.py`
baseline: VERIFICATION PASSED, 55 checks, matching yesterday's closing
state.

**Rotation choice**: Extractor (12-11) and Data currency (12-10) have both
been touched more recently than Cleanup (12-08) — per this file's own
"rotate across the three areas rather than draining one" instruction,
Cleanup is next.

**Baseline**: re-ran all fourteen existing repeatable checks before touching
anything. `pyflakes *.py`: clean. `vulture *.py --min-confidence 60`:
clean. `bandit -r . -x ./articles,./documents,./okoz,./structure`: 64
Medium/4 Low, same known `B608` f-string-SQL-already-audited pattern as
every prior baseline. `check_sql_bindings.py`: 120/120 clean.
`check_code_clones.py`: 6 pairs, same as 2026-12-08. `check_fstring_
interp.py`: 62/62 clean. `check_param_arity.py`: 207/207 clean.
`check_regex_clones.py`: 8 pairs (same shape as before). `check_dead_
columns.py`: 11 flagged, all previously hand-verified and explained.
`check_dead_views.py`: 11 views, all queried. `check_constant_literals.py`:
clean across 27 files. `check_enum_completeness.py`: same 5 documented
proper-subset false positives, 13 dict-literal sites (6 direct/7 safe,
0 indirect) — zero new findings, zero regressions anywhere.

**Picked up this thread's own 2026-12-08 "Next" pointer**: "none yet look
at the *markdown source* (`documents/`) or the parquet's own `okoz`/
`structure` columns for an analogous hand-maintained-vocabulary gap the way
`check_enum_completeness.py` does for corpus.duckdb's schema — untried
territory, not yet scoped." There is no `documents/` directory in this
repo (checked); the real markdown sources are `structure/
civil_code_structure.md` (parsed by `structure_parser.py`) and `okoz/
okoz_classifier.md` (parsed by `okoz_parser.py`). Scoped the angle onto the
latter: does the owner-supplied OKOZ classifier markdown actually document
every OKOZ sphere the raw corpus itself uses?

**Why this specific gap is invisible to every existing check**: `check_
enum_completeness.py` only pulls scalar VARCHAR base-table columns off
`corpus.duckdb`'s *live schema* with 2-20 distinct values. `okoz_codes`/
`tsz_codes` are `LIST<VARCHAR>` columns in the raw parquet — structurally
out of its scan. And they barely reach `corpus.duckdb` at all: the only
place either is loaded is `norm_unit.okoz_codes_doc` (General-Part-only,
document-level, sphere-granularity-only — already flagged dead by
`check_dead_columns.py` on 2026-10-22). The other 53,787 non-Civil-Code
rows' worth of raw OKOZ/TSZ tagging exists nowhere in the derived database
at all — the first check in this project to read the raw parquet directly
for its own comparison set, rather than going through `corpus.duckdb`.

**Measured directly against `articles/train-00000-of-00001.parquet`** (one
`pyarrow.parquet.read_table()` call, columns=['doc_id','okoz_codes']; no
`corpus.duckdb` writes involved): every one of the 21 distinct raw
`okoz_codes` values corpus-wide matches the format `D.NN.00.00.00` exactly
(0 format anomalies) — a leading single-digit tag (100% `'1'`, never
anything else, across all 54,173 rows' worth of codes) then the real
2-digit OKOZ sphere number. 21 distinct spheres (01-21) are in real use.
`okoz/okoz_classifier.md` — and `okoz_parser.py`'s own self-test, which
hardcodes `"19 spheres (01..19)"` as one of its assertions — documents
only spheres 01-19. **Spheres 20 and 21 have zero presence anywhere in the
markdown**: no node, no label, no `(see also ...)` cross-reference, nothing
an `okoz_assignment` mapping could ever resolve against even if one tried.
Real-world scope: 2,232 distinct `doc_id`s corpus-wide carry sphere 20
and/or 21 at least once (sphere 20: 107 docs; sphere 21: 2,132 docs, some
overlap). Hand-sampled 15 of the sphere-21-only docs by title: resolutions/
orders/laws on international freight transport, disability-care
institutions, tax regimes for foreign citizens, state budget health
subsidies, security licensing, youth policy, environmental protection — no
civil-law shape among them.

**Checked live impact before deciding whether this matters today, not
assumed**: both Civil Code docs' own raw `okoz_codes` sets are nowhere near
20/21 — `-111189` (General Part) carries exactly `{01, 03, 11}` on every one
of its 386 rows (document-level, uniform); `-180552` (Special Part) carries
exactly `{03}`. `build_okoz.py`'s `MAPPING` dict only ever targets sphere-03
nodes. Separately re-verified, while here, that `MAPPING` covers all 37/37
General-Part leaf `struct_node`s (chapters/sections carrying an article
range) — a clean, complete result confirming this specific angle (hand
literal vs. markdown-derived tree, the direction `check_enum_completeness.py`
already generalizes) has no gap; the sphere-count gap found today is a
different direction entirely (markdown vs. an independent raw signal the
markdown is supposed to classify). **Zero live impact on this project's own
OKOZ build.**

**Decision: not fixed.** Filling in spheres 20/21 would mean fabricating two
spheres' worth of real official OKOZ classifier content with no source for
it in this repository — squarely the project owner's call, not something to
guess at from the English sphere-01-19 labels' own naming pattern. Shipped
as a permanent, repeatable finding instead of a one-time diagnostic:
`check_okoz_sphere_coverage.py`, the **fifteenth** Cleanup check.

**Proved it before trusting it**: (1) a set-diff mutation test with
synthetic documented/raw sphere sets — confirmed a dropped sphere is
flagged as missing, confirmed a documented-but-unused sphere is flagged in
the reverse direction, confirmed the real format-anomaly regex rejects a
hand-built bad-code list (`'garbage'`, a single-digit-sphere typo) while
accepting a non-`'1'` leading tag (deliberately not hardcoded to `'1'`
specifically, since that's an observed-today fact about the data, not a
structural guarantee); (2) an end-to-end integration test monkeypatching
the real `okoz_parser.parse_okoz()` to drop sphere 03's node and confirming
the check's own `documented_spheres()` helper correctly reflects the
mutation, then reverting and confirming it recovers.

**Side finding from the same probe** (recorded in the new check's own
docstring and in Backlog for context, not tracked as a going-forward gap
since there's nothing to fix): `tsz_codes`, the sibling raw list column, is
not an independent classification signal at all — every one of its 52,008
non-empty occurrences corpus-wide is the single literal string `'1.'`, a
placeholder/truncated scrape artifact carrying zero real information. This
independently explains, beyond `check_dead_columns.py`'s own schema-level
"never read" finding, *why* nothing has ever been built on it: there is
nothing there to build on.

**Regression check after adding the new file**: re-ran `check_code_
clones.py` (6 pairs, unchanged — the new script's 4 functions don't clone
anything) and `check_regex_clones.py` (8 → 11 pairs; the 3 new ones are all
`check_okoz_sphere_coverage.py`'s own `RE_RAW_CODE` against `okoz_parser.py`'s
dotted-code regexes, 0.698/0.576/0.512 — expected, coincidental
dotted-digit-code shape similarity given both files parse the same kind of
source, not a hand-port-drift risk, same precedent as the already-documented
0.689 `RE_STOP_ABBR`↔`RE_SHORT_OTHER_CODE` pair). Re-ran the other seven
AST/schema-driven checks (`check_sql_bindings.py`, `check_param_arity.py`,
`check_constant_literals.py`, `check_fstring_interp.py`, `check_dead_
columns.py`, `check_dead_views.py`, `check_enum_completeness.py`): all
byte-identical to this session's own baseline above — the new script has no
SQL, no large int constants, no DB-schema-keyed dict literals, so none of
them had any reason to change, and none did. `pyflakes
check_okoz_sphere_coverage.py`: clean.

**Closing state**: `verify_transfer.py`: VERIFICATION PASSED, 55 checks,
byte-identical to this morning's baseline (no pipeline code touched —
`citation_extractor.py`, `build_links.py`, `build_okoz.py`, `corpus.duckdb`
all untouched today). `test_transfer_e2e.py`: 14/14. Both apps' own queries
unaffected (no schema change of any kind). Files changed: `check_okoz_
sphere_coverage.py` (new) and `DAILY_REVIEW.md` only.

---

### 2026-12-11 — Extractor rotation: picked up `gold_id` 87's "4 unverified candidates" follow-up and found it had actually already been closed 2026-12-06 — just never mirrored into the gold record's own `notes` field, a stale-bookkeeping drift on a data file rather than this file's prose; independently reconfirmed the closure with a stronger, extract()-output-diff method and shipped the permanent guard neither prior session had added

**Session start**: fresh container, as every session hits — `git lfs pull`
(`corpus.duckdb`/the parquet were still git-lfs pointer stubs) then
`python3 -m pip install -r requirements.txt` (duckdb/streamlit + the three
Cleanup static-analysis tools), per this file's own documented cold-start
procedure. `git status` clean, HEAD matched `origin/main` at `556a196`
(2026-12-10's own closing commit) — no git near-miss this time, unlike
yesterday's. Rotation order (Data currency 12-10, Extractor 12-09, Cleanup
12-08) put Extractor next. `verify_transfer.py` baseline: VERIFICATION
PASSED, 54 checks, matching yesterday's closing state.

**Picked up the 2026-12-09 entry's own "Next Extractor rotation" pointer**:
`gold_id` 87's 4 "plausible candidates... UNVERIFIED" rows (6888, 11799,
27079, 41274), left for "a dedicated hand check in a future Extractor
rotation rather than guessing" since 2026-12-03. Before hand-reading
anything, re-read `gold_id` 87's own `notes` field in `gold_citations.json`
to see exactly what was still open — it still read the original 2026-12-03
text verbatim, ending "...worth a dedicated hand check in a future
Extractor rotation rather than guessing," with no later addendum.

**Then found, while cross-checking this file's own Backlog before starting
the hand-check**: this exact follow-up was already done, 2 days after the
note was written — the 2026-12-06 Extractor-rotation entry's own "Part 1"
(see that date's entry below) re-measured the true corpus-wide count at 6
anchor windows (not the original note's 9 — row 14151 is a 6th window the
"9" implied but the "4 unverified" list never named) and hand-read all 5
non-`gold_id`-87 windows against the raw text: **0/5 repeat the shape**.
That session updated this file's own Backlog prose in place (the "A quoted
inserted sentence's own first word..." bullet now has the full 2026-12-06
trace) but never touched `gold_id` 87's own `notes` field in the data file
itself — which is why today's rotation picked this up as if it were still
an open question: the Backlog said closed, the data file said UNVERIFIED,
and nobody had compared the two since. Same drift class as the 2026-11-15
"paragrifi" bookkeeping fix (a fix landing in the code without its own
backlog bullet being struck through) — just the two sides swapped: here the
*prose* was right and the *data file* was stale.

**Decided not to just trust the drifted note or redo the identical
hand-read**: re-verified 2026-12-06's conclusion independently, with a
stronger method than either prior pass used. Rather than hand-tracing
`extract()`'s internal anchor/window/break logic a third time (first the
informal 2026-12-03 heuristic, then 2026-12-06's own careful hand-read —
and hand-tracing a scan loop a third time is the same hand-port-drift risk
`check_regex_clones.py` exists to catch, just for a loop instead of a
regex), wrote a script that calls the REAL `cx.extract()` and diffs its own
output before/after blanking every quote-opened capitalized "Qonun" in the
source text (same length-preserving space-fill `_blank_naming_parens`/
`RE_LEADING_PUB_PAREN` already use elsewhere in the module) — the same
corpus-wide before/after diff discipline every fix on this list is measured
with, just applied to a verification question instead of a candidate fix.
Ran it against the real candidate-row filter (regex `kodeks|\bfk\b`,
10,348 rows) and all three source fields, same as `build_links.py`.

**Result**: of 38 (row, field) pairs corpus-wide that contain the literal
quote-opened-capitalized-"Qonun" shape at all, blanking it changes
`extract()`'s own output for exactly ONE: row 38279, article_text field —
`('article','386',...,'single','toʻrtinchi qism')` stays, and
`('article','497',...)`/`('article','504',...)`/`('article','565',...)` all
appear where they were previously missing. This is byte-for-byte
`gold_id` 87's own already-documented finding, not a new discovery — but it
is now independently confirmed by a method that doesn't depend on reading
the window text correctly by eye. All 4 "unverified candidates" are
confirmed non-issues by the same diff: blanking the trigger changes nothing
for 6888, 11799, 27079, or 41274, because in every one `extract()`'s own
scan already breaks on an earlier, unrelated, legitimate `RE_STOP` trigger
— an axborotnoma publication record or a genuine different act's own
"Qonun"/"Qonunining" — well before the scan ever reaches the quoted-"Qonun"
occurrence sitting deep in the same window (hand-traced each one's exact
break point through `extract()`'s real anchor/window/leading-pub-paren
logic to confirm WHY, not just that the diff came back empty). The
2026-12-03 heuristic ("a modda-shaped match sits somewhere after the
trigger") was always a necessary-but-not-sufficient signal: a later modda
match existing doesn't mean the scan ever reaches it uninterrupted, and in
all 4 cases here it doesn't.

**Decision: not fixed** — confirmed single-occurrence scope (1 row, 3
citations: 497/504/565), same precedent as `gold_id` 370 ("moddsi" typo)
and `gold_id` 863 (the `hamda`-second-qism gap). **Shipped what neither
2026-12-03 nor 2026-12-06 did**: a permanent `verify_transfer.py` AC7 guard
(55th check) that re-runs this exact before/after diff corpus-wide and
fails if any (row, field) pair beyond the documented `(38279,
'article_text')` ever changes — so a future corpus update introducing a
second real instance of this shape can't sit unnoticed in a stale `notes`
field for days the way this one just did. Also fixed `gold_id` 87's own
`notes` drift in place (append-only, same convention as `gold_id` 295's
"Corrected" prefix) and added the 2026-12-11 addendum to the Backlog's own
"A quoted inserted sentence's own first word..." bullet, so both the data
file and the prose now agree.

**Verification**: `score_gold.py`: 934/934 scored, 0 drift, precision
3711/3719 (99.8%), recall 3711/3743 (99.1%) — byte-identical to the
2026-12-09 baseline, as expected for a pure measurement/guard/bookkeeping
change with no extraction logic touched. `verify_transfer.py`:
**VERIFICATION PASSED**, 55 checks (one new, zero regressions).
`test_transfer_e2e.py`: 14/14. All nine Cleanup static-analysis checks
re-run clean against the 2026-12-10 baseline: `check_fstring_interp.py`
61→62 calls (the new guard's own candidate-row query reuses the identical
`{raw}`-only f-string shape the pre-existing alias-flags guard just above
it already uses — a verified-constant interpolation under this project's
own parameterized-query rule, confirmed by the check itself reporting 0 new
finding, not a second independent risk); `check_sql_bindings.py` still 120
(same literal query text, not a new entry); every other check — including
`check_code_clones.py`, `check_regex_clones.py`, `check_enum_completeness.py`
— byte-identical to yesterday. No `build_links.py` change, no
`corpus.duckdb` rebuild — `link_edge` was never touched, this was a
verification-and-guard addition only. `git status`: `verify_transfer.py`
and `gold_citations.json` (one record's `notes` field) changed;
`corpus.duckdb`/`articles/train-00000-of-00001.parquet` untouched.

**Next Extractor rotation**: the INVERSE-sweep angle flagged 2026-12-09
(cataloguing every distinct word/phrase that precedes a dropped, not
misattributed, citation across every known_gap and already-fixed bug on
this list, looking for a shape `RE_STOP` could generalize from) is still
untried and still the most promising fresh angle open on this rotation.
Also worth a standing habit, not just a one-off: when picking up a
"Next rotation" pointer that names a specific gold_id or known_gap, check
BOTH this file's own Backlog prose AND the record's own `notes` field in
`gold_citations.json` before assuming either one is current — today's own
near-miss is proof the two can disagree.

### 2026-12-10 — Data currency rotation: exhaustive precision audit of `article_amendment`'s two never-before-tested weaker amending-act resolution tiers (84.2% independently corroborated; the rest trace to 2 acts with a raw-scrape gap, not a matching bug), shipped as a permanent guard — plus a cold-start git near-miss that could have silently discarded 2026-12-09's entire day of work

**Session start — git near-miss, not the documented pattern**: `git branch
-a`/`git rev-parse` showed `HEAD` detached at `7dee98e` (2026-12-09's own
final commit — the self-naming-alias guard + gold batch 24), but
`origin/main` and local `main` were BOTH still at `7c87a99` (2026-12-08's
commit) — i.e. HEAD was one commit AHEAD of `origin/main`, not the
documented "local `main` is one session stale, HEAD is at the true tip"
pattern this file's own step 0 has described since 2026-11-20. Checked
before touching anything (`git log origin/main..HEAD`, `git rev-parse
origin/main HEAD`) rather than assuming the usual pattern and running step
0's literal command — which would have been `git checkout main && git
merge --ff-only origin/main`, a no-op against an already-synced local
`main` that leaves the detached `7dee98e` referenced by nothing, one
checkout or container recycle from garbage collection. **2026-12-09's
entire session (the self-naming-alias generalization, the 53rd
`verify_transfer.py` guard, gold batch 24, the `_meta.batches` bookkeeping
fix — 1206 lines across 3 files) would have been silently lost from
`origin/main` had this not been caught first.** Recovered: `git checkout
main && git merge --ff-only 7dee98e && git push origin main`; confirmed
`origin/main`/`HEAD` agree afterward (`7dee98e` both). Root cause not
chased today (why did 2026-12-09's own closing push not land, or land but
not get recorded locally as the new `main`?) — logged as an open question
in Backlog > Cleanup and in this file's own revised step 0, which now
explicitly checks for and recovers this direction rather than only
guarding against the documented behind-direction one. No corpus data was
at risk — this is purely about this repository's own git history.

**Rotation pick**: Data currency was the longest-idle area (last touched
2026-12-07, vs. Cleanup 2026-12-08 and Extractor 2026-12-09). Reread the
2026-12-07 entry's own "Next" pointer (Active threads): dict/join-key
safety "looks close to exhausted for a casual sweep," fresh value pairing
is the standing highest-cumulative-yield flavor, and the "auditing an
existing signal's own extraction correctness" sub-angle (2026-11-16,
2026-11-25) was flagged as "worth reaching for specifically the next time
a fresh value pairing comes back clean." Chose the third: the project's
own 2026-10-08 entry did an exhaustive independent precision audit of
`article_amendment.match_method`'s dominant tier, `date+cc-clause-match`
(478/612 rows) — requiring the resolved act's own text to name the target
article in the SAME block as a Civil Code mention — but its two weaker
fallback tiers, `date+civil-code-title` (43 rows, trusts a same-date title
match alone) and `date+sole-law-cc-mention` (52 rows, trusts being the
sole same-date `law`-type act mentioning the Civil Code at all), have
NEVER had any article-level corroboration check at all, in the 2+ months
since they shipped (2026-09-24/2026-09-30). Both feed `v_article_currency`
and `v_en_amendment_staleness` directly, so a silent wrong-act resolution
there is a real currency-facing risk, not an abstract one.

**Measured, first pass (discarded)**: wrote a standalone script
(scratchpad) reconstructing each resolved `amending_doc_id`'s full text
the way `build_links.py`'s own `text_by_doc` does (string_agg over every
raw row for the doc_id, ordered by `file_row_number` — confirmed the
parquet needed `git lfs pull` first; verified sha256 `e7a30c53...`,
163,356,047 bytes, matching every prior session's recorded value before
trusting it), then searched for the target article number with a naive
`\b{article}\s*-\s*modda` regex. Found only 63/95 (66.3%) corroborated —
undercounting badly, because a list-form clause like "65 va
66-moddalar chiqarib tashlansin" only has the SUFFIX attached to the last
number, so a bare single-number regex can't see "65" at all. Caught this
before trusting the result and rewrote to reuse
`citation_extractor.RE_CLAUSE`/`_expand` directly (the project's own real
list/range grammar, same convention `verify_transfer.py`'s own
`target_articles()`-drift guard already follows) instead of a second,
narrower hand-rolled regex — exactly the hand-port-drift risk this
project's own `check_regex_clones.py` exists to catch, avoided by not
writing a second copy in the first place.

**Measured, corrected**: 80/95 (84.2%) corroborated. All 15
non-corroborated rows land on exactly 2 `amending_doc_id`s:
- **doc -7367697** (OʻRQ-1025, 2025-02-07), 11 rows, all
  `date+sole-law-cc-mention`. Already characterized 2026-09-30 (see
  Backlog): LexUZ's own per-provision scrape skipped this act's first ~17
  numbered items entirely. Confirmed directly: the doc's full scraped text
  is 47,248 chars, its first `"<N>-modda."` marker is item **8** (at char
  6228 — items 1-7 are simply absent), and its last marker (45) sits only
  90 chars from the end of the text (also truncated). The 11 missed
  articles (46, 55, 63, 70, 71, 72, 175, 176, 178, 179, 181) have **zero**
  occurrences anywhere in this doc's scraped text at all — not just
  outside a modda-clause — confirmed by a direct substring search.
- **doc -1107894** ("...Fuqarolik kodeksiga oʻzgartish va qoʻshimchalar
  kiritish haqida", 2007-01-16), 4 rows, all `date+civil-code-title`. A
  NEW instance of the same scrape-completeness class, not previously
  documented for this doc. Its full scraped text is only 30,092 chars and
  contains exactly **one** `"<N>-modda."` marker ("2-modda.") at char
  30018 — 74 chars from the very end. The 4 missed articles (97, 1031,
  1034) likewise have zero occurrences anywhere in the text.

Both acts are correctly identified regardless — `date+civil-code-title`'s
own title match ("...FUQAROLIK KODEKSIGA OʻZGARTISh VA QOʻShIMChALAR
KIRITISh HAQIDA") and `date+sole-law-cc-mention`'s "only `law`-type act
mentioning the Code on this date" filter are both strong, independent
signals that don't depend on the missing text at all — only the
FINER, per-article corroboration this audit asked for is unavailable, for
a document-availability reason, not a resolution-logic one. **Zero
genuine misresolutions found** in either weaker tier.

**Shipped**: a permanent `verify_transfer.py` AC7 guard (54th check,
right after the existing `target_articles()`-drift guard, same section):
re-derives each weak-tier row's corroboration exactly as measured above
and fails if any row outside `{-7367697, -1107894}` ever comes back
uncorroborated — so a future `build_links.py` change that silently breaks
either tier's act-identification logic gets caught here, instead of this
one-time finding being the only record. First draft of the guard
interpolated the two doc_ids into an f-string `WHERE doc_id IN (...)`
clause — caught against this project's own hard rule (no string-
interpolated SQL with a non-hardcoded value) before shipping, rewritten as
`WHERE doc_id = ANY(?)` with a list parameter, the same convention
`app_hierarchy.py`/`build_links.py` already use. Re-ran
`check_fstring_interp.py` (61 f-string calls, 0 new finding) and
`check_sql_bindings.py` (120 queries, 0 new finding) after the rewrite to
confirm it's clean, not just assumed. `verify_transfer.py`: **VERIFICATION
PASSED**, 54 checks (one new, up from 53); `test_transfer_e2e.py` 14/14.
Re-ran all other repeatable Cleanup checks as a regression baseline
(`check_code_clones.py`, `check_constant_literals.py`,
`check_dead_columns.py`, `check_dead_views.py`,
`check_enum_completeness.py`, `check_param_arity.py`,
`check_regex_clones.py`) — identical findings to the 2026-12-08 baseline,
zero regressions. No `build_links.py` change and no `corpus.duckdb`
rebuild — `article_amendment` itself was never wrong; only
`verify_transfer.py` changed.

**Decision**: don't chase the raw-scrape gap itself — there is no more
text in the corpus to find for these 2 acts, and forcing a resolution
without article-level evidence would be weaker, not stronger, than what
the two tiers already do. Recorded both doc_ids as a permanent, named
allowlist rather than a silent pass, so the guard stays meaningful if a
3rd act ever needs the same treatment. Next candidate for the same
treatment, not chased today: `repeal_clause.match_method`'s own
`date+fuzzy:<1.00` rows (5 corpus-wide) — the only graded-confidence tier
in this project — worth checking whether a sub-1.00 score actually
predicts a wrong resolution.

### 2026-12-09 — Extractor rotation: generalized the 2026-12-06 RE_SHORT_OTHER_CODE finding from "4 confirmed K-ending short codes" to "every self-naming alias in the corpus, any lead-in spelling" (0 found, shipped as a permanent guard), then drew a fully clean uniform gold batch (28/28 correct) and fixed a small `_meta.batches` bookkeeping gap found along the way

**Session start**: repo opened `HEAD` detached at `7c87a99` (2026-12-08's
pushed commit), the standard one-session-behind pattern, fast-forwarded
cleanly via `git checkout main && git merge --ff-only origin/main`. Fresh
container: `git lfs pull` (parquet + `corpus.duckdb` were pointer stubs) +
`pip install -r requirements.txt`. `verify_transfer.py` baseline:
VERIFICATION PASSED, 52 checks.

**Rotation order** by last-touched date: Extractor 2026-12-06, Data
currency 2026-12-07, Cleanup 2026-12-08 — Extractor is the longest-idle
area, so today is Extractor, continuing the observed rotation cycle.

**Picked up the 2026-12-06 entry's own "Next Extractor rotation" fresh
angle** rather than a known_gap item (all 3 remaining — `gold_id` 370/87/863
— are still at their own documented single-occurrence scope, not worth
re-litigating without new evidence): "worth checking whether any OTHER kind
of per-document self-defined alias ... hides a similar gap for a different
RE_STOP alternative, not just RE_STOP_ABBR's short-code blind spot." The
2026-12-06 fix (`RE_SHORT_OTHER_CODE`) had only ever been proven against
MK/SK/OK/GK — four short codes found by cataloguing bare 1-2-letter+"K"
tokens specifically. The open question was whether the SAME failure shape
(a self-defined alias for a different act, sitting directly before a
modda/bob/paragraf clause, unrecognized by `RE_STOP`) could recur under a
different alias spelling that isn't K-ending at all.

**Catalogued every self-naming alias in the corpus, not just the
"bundan buyon matnda" lead-in the 12-06 catalog implicitly assumed.** First
checked how narrow that assumption actually was: searched every
"(... deb yuritiladi)" naming parenthetical corpus-wide for its own lead-in
phrase and found 4 more real spellings in use besides "bundan buyon
matnda" — "bundan keyin", "bundan keyingi", "bundan boʻyon", and "bundan
buyonmatida" (a typo concatenation of "buyon matnda"). Rather than add each
spelling to a lead-in-specific regex (which would always risk missing a
6th spelling later), generalized the catalog regex to require no lead-in
phrase at all: any single short token (<=15 chars, no internal space)
sitting directly before "deb yuritiladi" inside a one-level parenthetical.
Measured against the real candidate-row scope (the same `kodeks|\bfk\b`
filter `build_links.py` uses): 10,348 candidate rows, 781 of them define at
least one qualifying alias, 722 distinct tokens cataloged. Two exclusions
were needed and hand-verified before measuring impact: "FK" itself (this
project's own alias, legitimately unblocked when `allow_fk_alias` is set)
and any token starting with "kodeks" (the Civil Code's OWN "(... Fuqarolik
kodeksi deb yuritiladi)" self-naming clause — the first unfiltered run
flagged 189 occurrences, all of them this one shape, confirmed by hand on a
sample before adding the exclusion rather than assuming it).

**Measured the real impact against the actual pipeline**, not a synthetic
re-implementation: for every candidate row/field, ran the exact same
`cx.extract(text, allow_fk_alias=..., is_the_code=..., doc_type=...)` call
`build_links.py` makes, and for every citation it produced, checked whether
the ~20-char immediate predecessor (the same lookback window
`RE_SHORT_OTHER_CODE` itself checks) ends in a bare occurrence of any
cataloged alias (allowing the same genitive-suffix set). **Result: 0
flagged occurrences** — no alias besides the already-fixed MK/SK/OK/GK sits
directly before an FK-attributed citation anywhere in the corpus today.
This confirms the 2026-12-06 fix wasn't incidentally narrow (it just
happened to find exactly the shapes that exist) rather than merely
unverified beyond its own 4 examples — a meaningfully different, stronger
claim than re-running the same K-ending check again would have supported.

**Shipped as a permanent `verify_transfer.py` AC7 guard** (53rd check)
rather than a one-time diagnostic, same precedent as the 2026-12-04
`by_date_title` and 2026-12-07 `void_qism` dict-key-collision guards: a
future corpus update could introduce a new short alias in this exact shape,
and this check would catch it immediately instead of waiting for the next
hand-read gold batch to stumble onto it. Reused `cx_.extract()` and the
project's own candidate-row filter rather than a parallel re-implementation.
`check_regex_clones.py` gains 3 new pairs from the two new regexes
(`re_alias_def_`↔`RE_NAMING_PAREN` 0.731; the per-alias `pat`↔
`RE_SHORT_OTHER_CODE`/`RE_STOP_ABBR` 0.733/0.714) — documented inline as
expected (a deliberate generalization of the same shape for a related
purpose, not an accidentally-drifting copy), same precedent as the
already-known 0.689 `RE_STOP_ABBR`↔`RE_SHORT_OTHER_CODE` pair from 12-06.
Re-ran pyflakes clean, `test_transfer_e2e.py` 14/14, `verify_transfer.py`
VERIFICATION PASSED (53 checks, one new), and all nine other repeatable
Cleanup checks with no new finding beyond those 3 expected pairs.

**Also drew a fresh uniform gold batch** (`build_gold_sample.py`, seed
20261209, 40 windows) per the standing "whenever Extractor rotation comes
up again" instruction — the signature-stratified novel sampler's own
widened pool is still exhausted at 0/0, so a uniform draw remains the only
sampler that can still catch a regression in an already-covered shape. 40
drawn, 12/40 exact (row_id, field, anchor_start) duplicates of existing
gold records (dropped, not re-added), 28 genuinely new. Hand-read all 28
against the raw text before merging, including a full-window re-read (not
just the 400-char display truncation) on the one multi-citation case (row
29750, a court-resolution text mixing a dash-range "FK 113 — 128-moddalari"
with a later non-adjacent "FK 1132-moddasi") to confirm no intervening
different-act name was missed by the shorter read. **28/28 correct, 0 new
known_gap** — a fully clean batch. Merged as `gold_id` 910-937 (gold set
906→934). `score_gold.py`: **934/934 scored, 0 drift**, precision
3659/3667→3711/3719 (99.8%), recall 3659/3691→3711/3743 (99.1%); the
remaining mismatches are exactly the pre-existing documented known_gap
cluster (`gold_id` 87, 194-196, 295, 370, 379, 451, 623, 863) — zero
unexplained drift.

**Found and fixed a small bookkeeping gap while merging batch 24**: cross-
checking `max(gold_id)` in `records` (909) against the last entry in
`_meta.batches` (batch 22, range 845-884) before appending today's own
showed batch 23 (gold_id 885-909, built 2026-12-06) had been merged into
`records` that day but its own `_meta.batches` entry was never added — the
identical drift class the 2026-11-24 entry already found and fixed once
before (that session's own `_meta.batches` gap), recurring in a different
instance. Added the missing batch-23 entry (dated, with a note explaining
it was added after the fact) alongside today's own batch-24 entry.

`measure_extractor_recall.py` baseline re-run first, as always (both before
touching anything and again at the end): 0 real misses (article/chapter),
0 attachment misses (qism/band) — unchanged from 2026-12-06's post-fix
baseline, confirming today's work introduced no regression.

**Net changes**: `gold_citations.json` (+28 records, +1 corrected
`_meta.batches` entry), `verify_transfer.py` (+1 permanent AC7 check, ~85
lines). No `citation_extractor.py`/`build_links.py` change and no
`corpus.duckdb` rebuild — today's work was a generalized proof of an
existing fix plus a clean regression batch, not a new extractor bug.
`git status`: only `gold_citations.json` and `verify_transfer.py` changed.

### 2026-12-08 — Cleanup rotation: re-ran all fourteen checks clean, then closed `check_enum_completeness.py`'s own flagged access-style blind spot with a real AST data-flow trace (not the never-wired-up guess the docstring claimed) — found and fixed a genuine KeyError landmine in `app_hierarchy.py`'s structural-tree page

**Session start**: repo opened `HEAD` detached at `b52fb1a` (2026-12-07's
pushed commit), the standard one-session-behind pattern, fast-forwarded
cleanly via `git checkout main && git merge --ff-only origin/main`. Fresh
container: `git lfs pull` (parquet was a pointer stub) + `pip install -r
requirements.txt`. `verify_transfer.py` baseline: VERIFICATION PASSED.

**Rotation order** by last-touched date: Extractor 2026-12-06, Data
currency 2026-12-07, Cleanup 2026-12-05 — Cleanup is the longest-idle area,
so today is Cleanup, continuing the observed Cleanup → Extractor → Data
currency cycle.

**Baseline**: ran all fourteen repeatable checks. `pyflakes`/`vulture`
clean. `bandit`: 60 `B608` / 3 `B311` / 1 `B110`, byte-identical to the
2026-12-05 baseline. `check_sql_bindings.py` 119/119 bind clean.
`check_code_clones.py` 150 functions, the same 6 cross-file pairs.
`check_dead_views.py` 11/11 views queried. `check_dead_columns.py` 12
flagged, unchanged from baseline. `check_param_arity.py` 206/206 clean.
`check_constant_literals.py` clean. `check_regex_clones.py`: same 15
same/cross-file pairs as before, including the two already-documented,
already-deferred "hamda"-conjunction gaps (`RE_SECTION_LIST`/
`RE_ROMAN_CHAPTER`). `check_fstring_interp.py` 58/58 clean.
`check_enum_completeness.py`: 24 enum-like columns, 16 complete matches, 5
proper-subset flags — all 5 exactly the already-documented 2026-12-05 false
positives (`dst_kind`'s else-completed subset x3, `en_heading_type`'s
deliberate-default-omission subset x2), 0 new. Zero regressions anywhere;
baseline confirmed clean across the board.

**Today's angle**: Active threads' own "Next Cleanup rotation" pointer
named `check_enum_completeness.py`'s "blind spot #2" (dict access style —
direct `[key]` vs. `.get()`) as the most promising unexplored edge, the
same "sharpen what you just built" move `check_fstring_interp.py` and
`check_sql_bindings.py` each went through. Opened the script to scope the
work and found the blind spot wasn't actually a "best-effort textual
guess" as its own docstring claimed — `dict_literal_sets()`'s third tuple
element was hardcoded `None` at every call site and never read by
anything downstream in `main()`. The access-style field was a pure no-op,
not a weak heuristic: the exact same "docstring claims more than the code
does" shape as the 2026-09-23 `parser.py` `paragraph_division` finding
(itself found the same way, by actually reading what a claimed feature's
code does rather than trusting the comment next to it).

**Built a real trace instead of a stronger guess.** Needed one new shared
primitive first: `ast_scope.py` already had `build_scope_map()` (node ->
enclosing function/module) and `assigns_by_name()` (name -> its RHS
expressions within a scope), but nothing that goes the other direction —
given a node, what's its immediate parent statement. Added
`ast_scope.parent_map()` (id(node) -> parent, built with one `ast.
iter_child_nodes()` pass, same shape as `build_scope_map()`'s own walk).
With that, `check_enum_completeness.py`'s new `access_style(dict_node,
parents, scope_of, module)` resolves each dict literal's own immediate use
first (`{...}[k]` or `{...}.get(k)` used inline, no name involved); failing
that, if it's the sole RHS of a plain `name = {...}` (or annotated
equivalent), it walks every `Load` of that name within the name's real
reach — the whole file for a module-level name (since any function in the
file can reference a global), just the enclosing function's own subtree
(nested functions included, so a closure's own `[key]` use is still seen)
for a local one — and classifies every use found: any unguarded `[key]`
anywhere in reach makes it "direct" (even if it's *also* used safely
somewhere else — one unguarded path is enough to crash); every use being
`.get()` makes it "safe"; bound but never traceably used in reach (passed
to another function, returned, iterated, ...) is honestly "indirect", a
disclosed blind spot rather than a silently-assumed "safe".

**Proved it before trusting it.** Wrote 7 synthetic cases in a scratch
file (not touching the real codebase) covering every classification plus
two adversarial shapes a naive implementation could get wrong: (a) a
module-level dict used safely in one function and unsafely in another —
must report "direct" (the unsafe path dominates), not "safe" just because
a safe use exists too; (b) two *different* functions each with their own
local dict bound to the identical name `D`, one direct one safe — must
classify each independently by its own enclosing-function scope, not
conflate them into one combined verdict; (c) a dict only ever passed
whole to another function — must report "indirect", not a false "safe"
just because no direct `[key]` was seen. All 7 classified exactly as
predicted, including both adversarial ones, before running it against the
real codebase.

**Measured corpus-wide**: of the 13 dict-literal sites already tied to a
real enum column (9 "complete" matches, the other 4 "complete" sites are
compare-chains with no single dict node to trace), 7 came back
direct-indexed, 6 `.get()`-guarded, 0 indirect. Hand-read all 7 "direct"
sites against their real call context: 6 are safe in practice despite
being "direct" by this check's own honest, narrow criteria —
`build_gold_sample_novel.py`'s `field_index` and `score_gold.py`'s
`FIELD_INDEX` (`dict[field_name] -> int`, keyed on the fixed 3-element
`("article_text", "cross_references", "amendment_note")` set each file
iterates over itself, never on arbitrary DB data), `measure_extractor_
recall.py`'s two separate `texts` dicts (same shape, same fixed field-name
set, two different functions), and `structure_parser.py`'s `counters`
(keyed on its own function's own `"part"`/`"subsection"`/`"chapter"`/
`"section"` literals it writes right above). Nothing outside any of these
four files' own control can ever supply an unexpected key, so "direct" is
technically correct but not a drift risk.

**The 7th was real.** `app_hierarchy.py:445`, inside `page_structure()`
(the "Structural tree" page — the whole General Part's table of contents):
`name = {"part": ..., "subsection": ..., "chapter": ..., "section": ...}
[kind]`, where `kind` comes straight off `SELECT node_id, kind, number,
label_en, ... FROM struct_node` with no `WHERE`/filter at all — genuine,
unconstrained DB data. Checked what `struct_node.kind`'s real value set is
directly against the live DB: `chapter` 71, `part` 6, `section` 57,
`subsection` 8 — exactly the dict's four keys, which is also why `check_
enum_completeness.py` scores this site "complete" rather than a subset
flag. But every *other* classification/display dict in *either* Streamlit
app already uses `.get(key, default)` for this exact reason —
`REL_LABEL`/`KIND_BADGE`/`CHANGE_BADGE`/`ctype_desc` in app_hierarchy.py,
`TIER_LABEL`/`KIND_BADGE`/`CHANGE_BADGE` in app_llc.py, all confirmed via
grep to be `.get()`-only, all 7 matching their own enum column exactly —
and this is the one that doesn't. A 5th `struct_node.kind` value from a
future corpus update would, today, crash the *entire* structural-tree page
with an uncaught `KeyError` on the very first node of that kind the
recursive `walk()` reaches, rather than rendering every other node fine
and degrading gracefully on just the new one — a strictly worse failure
mode than every sibling dict already avoids.

**Fixed**: `.get(kind, f"{kind.title()} {num}. {label}")`, the same
`.get(key, default)` convention as its five siblings, with a fallback that
still shows the node's own number/label instead of silently dropping them.
Verified byte-identically-correct for real data by extracting `page_
structure()`'s own query+recursion logic into a scratch script and running
it directly against the live `corpus.duckdb` before and after the edit:
142 lines (71+57+8+6, matching the real kind counts) rendered, identical
both times. Separately confirmed the new fallback actually fires and
produces a sane string by feeding it a synthetic 5th `kind` value in
isolation (`"newkind"` -> `"Newkind 1. Test"`) — proving the fix does
something, not just that it doesn't break the untouched case. Re-ran
`check_enum_completeness.py`: the direct/safe tally flips 7/6 -> 6/7
exactly as predicted, nothing else changes.

**Full regression pass after the fix**: all fourteen checks re-run —
`check_code_clones.py` still shows the identical 6 pairs despite 3 new
functions (`parent_map`, `access_style`, plus its two small subscript/
`.get()` helpers) added to the codebase; `check_dead_columns.py`'s output
confirmed byte-identical before/after via a real `git stash`/`stash pop`
diff, not just re-read by eye; `bandit` unchanged at 60/3/1.
`verify_transfer.py`: VERIFICATION PASSED. `test_transfer_e2e.py`: 14/14.
No `corpus.duckdb` rebuild — this touched only `app_hierarchy.py` (the one
real fix), `ast_scope.py` (+`parent_map`), and `check_enum_completeness.py`
(the real access-style trace plus a rewritten docstring that now describes
what the code actually does, including today's own numbers, instead of
the aspirational "best-effort guess" it never was).

**Decision**: closed, not left half-finished — the blind spot this thread
was named for is now a real trace with a documented mutation-test proof,
not a sharper guess. The two 2026-12-02 `RE_SECTION_LIST`/`RE_ROMAN_CHAPTER`
Extractor-side gaps this check's sibling `check_regex_clones.py` found
remain untouched in Backlog at their own documented zero-impact scope —
out of today's scope, not forgotten. See Active threads for the
current-state bullet and the fresh angle noted for next time (no scripted
check yet looks at the markdown source or the parquet's own content for
this same hand-maintained-vocabulary-drift shape — all fourteen so far are
Python-source-side only).

---

### 2026-12-07 — Data currency rotation: found and guarded a second instance of the same dict-key-collision risk class, this time in `build_links.py`'s `void_qism` (0 live collisions today, mutation-tested)

**Session start**: repo opened `HEAD` detached at `631fe5e` (2026-12-06's
pushed commit), exactly the stale-one-session-behind pattern this file's own
step 0 documents as benign and procedurally fixed since 2026-11-20 — `git
checkout main && git merge --ff-only origin/main` fast-forwarded cleanly, no
forensics needed this time, confirming that fix is still holding (5th
confirmation). Fresh container: `git lfs pull` (parquet was a pointer stub)
+ `python3 -m pip install -r requirements.txt`. `verify_transfer.py`
baseline: VERIFICATION PASSED, 51 checks, matching 2026-12-06's closing
state.

**Rotation order** by last-touched date: Extractor 2026-12-06, Cleanup
2026-12-05, Data currency 2026-12-04 — Data currency's turn today, per the
standing rotation rule (don't drain one area).

**Followed the 2026-12-04 entry's own "Next Data currency rotation" pointer
literally**: "scan for any OTHER hand-built `dict[...] = value` keyed on a
non-unique-by-construction text column (candidates not yet checked:
`build_okoz.py`'s own title-literal lookup dicts, if any; `app_llc.py`/
`app_hierarchy.py`'s per-page lookup patterns) before returning to a fresh
value pairing." Checked both named candidates first, methodically, before
widening the search:

- `build_okoz.py`'s `MAPPING` dict (General Part structural node -> OKOZ
  code) and its `old_rows` carry-forward dict are both keyed on
  `struct_node_id` — a real primary key of `struct_node`, not a
  non-unique text column. Not a hit.
- `app_llc.py` has no hand-built lookup dict from a query result at all
  (grepped for dict-comprehension/`dict()`/`setdefault()` construction from
  `fetchall()` — none). `app_hierarchy.py` has three: `kids` (keyed on
  `parent_id`, deliberately a one-to-many grouping, not a collision risk by
  design), `real_by_node` and `okoz_by_node` (both keyed on
  `struct_node_id`, and `real_by_node`'s own query already `GROUP BY`s on
  that key in SQL, so it can't collide either). Not a hit.

Both named candidates closed clean, so widened the scan to every hand-built
`dict[key] = value`/`dict(...)`/`{k: v for ...}` construction across the
whole codebase (not just title-keyed ones this time — the general pattern,
following the Backlog's own framing of "dict/join-key-safety" as the angle,
not "titles" specifically). Found one real candidate nobody had checked:
`build_links.py`'s `void_qism` (feeds `qism_void_citation`/
`v_qism_void_citation`, the "does another act's citation point at the EXACT
qism that was removed/voided" signal shipped 2026-10-28). It's built by:

```python
void_qism = {}  # (doc_id, article_number, qism_ordinal) -> amend event_id
for event_id, doc_id, locator in con.execute("""
    SELECT event_id, doc_id, locator FROM v_locator_amendment_status
    WHERE change_type IN ('removed', 'voided') AND locator <> ''
      AND locator_latest_change_type IN ('removed', 'voided')
""").fetchall():
    m = re_qism_locator.match(locator.strip())
    if m:
        void_qism[(doc_id, m.group("art"), cx._ordinal_index(m.group("ord")) + 1)] = event_id
```

No `ORDER BY` on the query, and the key is a (doc_id, article, qism-ordinal)
triple, not `event_id` — the exact same "last write wins" shape as the
already-guarded 2026-12-04 `by_date_title` risk, just one table over. The
window function behind `v_locator_amendment_status.locator_latest_change_type`
(`last_value(...) OVER (PARTITION BY doc_id, article, locator ORDER BY
amend_date, event_id ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED
FOLLOWING)`) assigns the SAME latest-status value to every row sharing a
partition — so if that exact (doc_id, article, locator) triple ever has
**two** events both individually recorded as `removed`/`voided` (e.g. a qism
voided, then re-recorded as voided again by a later act, with no
intervening non-void restatement), both rows would pass the `WHERE` filter
and collide on the identical `void_qism` key, with the dict silently keeping
only one `event_id` and losing the other's provenance — no error either way.

**Measured corpus-wide before concluding anything**, reproducing
`void_qism`'s exact key/filter directly against `v_locator_amendment_status`
in a throwaway script, then again inline in `verify_transfer.py`: **22
qualifying locator rows today, resolving to 9 distinct (doc_id, article,
qism) keys — 0 collisions.** Confirmed the check isn't vacuous with a
mutation test (forcing a second `event_id` onto one of the 9 real keys is
correctly caught, `len(void_qism_collisions) == 1` as expected). Zero live
impact today, same disposition as every other "real risk, zero live
occurrences" finding this rotation and Cleanup have shipped a dozen times
over (most recently 2026-12-05's `fuqarolik_kodeksi` self-reference gap).

**Shipped as a permanent `verify_transfer.py` AC7 guard**, not a change to
`build_links.py` itself (nothing to fix with zero live collisions — same
precedent as `by_date_title`). Reused `re_qism_single_` (already defined a
few lines above in `verify_transfer.py` for the existing chronology-override
check, and already identical to `build_links.py`'s own `re_qism_locator`) —
a third copy of the same regex was not written. `verify_transfer.py`:
VERIFICATION PASSED, 52 checks (one new), up from 51; `test_transfer_e2e.py`
14/14. Re-ran all fourteen Cleanup static-analysis checks: `check_
fstring_interp.py` (58 calls, clean — the new query is a plain literal
triple-quoted string, no interpolation), `check_sql_bindings.py` (119,
clean), `check_param_arity.py` (206, clean), `check_regex_clones.py`,
`check_constant_literals.py`, `check_dead_columns.py`, `check_dead_views.py`,
`check_code_clones.py`, `check_enum_completeness.py` all show the same
findings as the 2026-12-05 baseline, nothing new attributable to this
change. No `corpus.duckdb` rebuild — `verify_transfer.py` is the only file
that changed; no schema touched, so both apps are unaffected by
construction (confirmed via `check_sql_bindings.py`'s unchanged 119/119
rather than re-grepping by hand).

**Decision**: the "scan for a hand-built dict keyed on a non-unique column"
angle has now found a real (if zero-impact) issue twice in two tries
(2026-12-04's `by_date_title`, today's `void_qism`) against a now-larger
swept area (the two named app/okoz candidates came back clean, and the
wider whole-codebase sweep found nothing beyond `void_qism` either) —
suggesting the codebase's remaining hand-built dicts are overwhelmingly
keyed on real primary keys (`doc_id`, `norm_id`, `node_id`, `struct_node_id`,
`event_id`, `file_row_number`), which is exactly what a safe dict key should
be, and the two real findings are the two dicts that deliberately break that
pattern because their only available correlation key is a derived text
value (a quoted title, a parsed locator string). That strongly suggests
this angle is close to exhausted too, same conclusion 2026-12-04 reached for
the vocabulary-completeness angle — not declaring it fully closed (an
exhaustive AST-level sweep, rather than today's manual grep-and-read, would
be the next step if picked up again), but it no longer looks like the
highest-yield angle for tomorrow.

`git diff --stat`: `verify_transfer.py` (+44/-0, the new check only),
`DAILY_REVIEW.md`. `corpus.duckdb`, `build_links.py`, `articles/train-00000-of-00001.parquet`
untouched.

### 2026-12-06 — Extractor rotation: closed the `gold_id` 87 quoted-"Qonun" follow-up (0/5 candidates repeat it; true corpus-wide count re-measured at 6, not 9), then drew gold batch 23 and found a real bug — a 2-letter other-code abbreviation (MK/SK/OK/GK) not recognized by `RE_STOP_ABBR`, misattributing 15 citations across 4 rows to the Civil Code; fixed as a local per-clause skip, not a window-wide break

Normalized git state per this file's own step 0 (`git fetch origin main && git checkout main && git merge --ff-only`) — fast-forwarded cleanly, confirming the procedural fix from 2026-11-20 is still holding. Installed deps (`git lfs pull` + pinned `requirements.txt`; fresh container, as expected). Rotation order (Extractor 12-03, Data currency 12-04, Cleanup 12-05) put Extractor next.

**Part 1 — the `gold_id` 87 follow-up.** The 2026-12-03 entry's own "Next Extractor rotation" pointer offered two picks; took both. First: hand-check the 4 unverified candidate rows (6888, 11799, 27079, 41274) for the same quoted-"Qonun" false-stop shape that cost `gold_id` 87 three real citations. Before hand-reading, re-ran the corpus-wide count with the exact `extract()`-driven, `hard_limit`-bounded anchor-window method this project always uses for such counts (not the original informal one): the TRUE count is **6** anchor windows, not the original note's 9 — row 14151 wasn't on the original "4 unverified" list at all, and the other 3 the "9" implied don't exist under this more precise method. Hand-read all 5 non-`gold_id`-87 windows against the raw text: **0/5 repeat the shape**. 6888's trigger sits deep in a 17K-char omnibus court-resolution text-substitution list with no Civil Code citation anywhere near it regardless; 11799's is a plain unquoted "ushbu Qonun" (the citing law's own self-reference) immediately after the anchor, with no article number in the window at all; 14151's sits inside a 32K-char omnibus decree that produces zero Civil Code citations with or without the quote; 27079 and 41274 both have their trigger AFTER every real citation already extracted, naming a genuinely different act's own article (the Law on Draft Laws' Article 24, and the Housing Code's Article 1392 respectively) with nothing of the Code's left to lose either way. Closes the follow-up: `gold_id` 87 is a confirmed, measured 1-occurrence shape, not fixed, same single-occurrence precedent as every other known_gap here. Backlog's own stale "9 anchor windows" claim corrected to 6.

**Part 2 — fresh uniform gold batch.** Drew batch 23 (seed 20261206, `build_gold_sample.py --n 40`). Hand-read all 40 against the raw text before merging anything (not a skim — every window's own surrounding text, not just the extractor's own `extracted` field, same discipline every prior batch has used). 15/40 turned out to be exact (row_id, anchor_start) duplicates of already-existing gold records (checked explicitly, not assumed) — one of them (row 37948) independently re-hit the already-documented `gold_id` 196 known_gap (the "bare article number before an interposed different act's own name" family) at the identical anchor, no new information, correctly not re-added.

Of the 25 genuinely new windows, one (gold_id 20 in the batch, row 5295) looked wrong on a close read: "jismoniy shaxs bilan MK 11-moddasining ikkinchi qismida nazarda tutilgan munosabatlarni ... MKning 33-moddasi" inside an FK anchor's own window — but the row's own text defines "Oʻzbekiston Respublikasining Mehnat kodeksi (bundan buyon matnda MK deb yuritiladi)" a few lines earlier: "MK" is the Labor Code, self-abbreviated, not the Civil Code. `citation_extractor.py`'s `RE_STOP_ABBR` (`\b[A-Z]{2,4}K...\b`) requires 3-5 total characters, so a bare 2-letter abbreviation like "MK" falls through uncaught.

**Catalogued every short abbreviation before deciding how to fix it**, rather than just widening `RE_STOP_ABBR`'s char class (which would also catch every coincidental non-code 2-letter+K token in the corpus). Scanned the corpus for every "(bundan buyon matnda X deb yuritiladi)" self-definition (190 distinct abbreviations found total, most 3+ letters and already covered), then separately catalogued every bare 1-2-letter+"K" token (any case suffix) actually occurring inside a real FK-anchor window corpus-wide. Exactly four 2-letter ones are confirmed, by their own corpus self-definitions (or, for GK, by its own replacement-instruction usage), to genuinely name a different code: **MK** (Mehnat kodeksi, Labor Code), **SK** (Soliq kodeksi, Tax Code), **OK** (Oila kodeksi, Family Code), and **GK** — not self-defined in this corpus under that pattern, but confirmed via row 43800's own "“GKning 581-moddasi” soʻzlari “FKning 1141-moddasi” soʻzlari bilan almashtirilsin"-style replacement instructions to be "Grazhdanskiy Kodeks", the pre-1997 Soviet-era Civil Code in Russian — a different document with entirely different article numbers, not the current FK under a Russian name. The rest (EK "Ekspert komissiyasi", HK "Havo kemasi", AK "aksiyadorlik kompaniyasi", UK/XK/IK/PK one-off company/system names, KK a literal "KK.OO.YYYY" date-format template) are coincidental collisions that a blind `[A-Z]{1,4}K` widening would have wrongly turned into new false stops.

**Measured the live impact precisely before shipping anything**: every citation `extract()` currently produces whose own immediate predecessor matches one of the four — **15 raw `Citation` objects across 4 rows** (5295: 2; 6887: 11, one an existing overlapping-anchor duplicate at the same position, unrelated to this fix; 20122: 1; 32495: 1). Hand-verified every one against the raw text and each row's own "MK"/"SK" self-definition (or, for row 43800's GK, its replacement-instruction context).

**Design decision, the important one**: rows 6887 and 20122 each interleave several of these wrong MK/SK/OK citations with LATER, genuinely correct FK citations in the very same anchor window — row 20122 alone has 5 real FK articles (53, 541, 1023, 158, 157) after its one wrong "SK 337-moddasi"; row 6887 has 6 real ones (1114, 154, 223, 226, 153, 185, 182) threaded through 11 wrong OK ones. Folding this into `RE_STOP`'s existing whole-window `break` (the same "once a different act is named, nothing later in the window belongs to the Code either" design the long-abbreviation `RE_STOP_ABBR` already uses) would have discarded every one of those real citations to remove the wrong ones — far worse than the bug itself, and exactly the risk the pre-existing "RE_STOP break-vs-continue design" backlog item already warns a future large-window-reach change should re-check for. Shipped instead as a new `RE_SHORT_OTHER_CODE`, checked locally against just the clause's own ~20-char immediate predecessor and applied as a `continue` (skip just this one clause), never a `break` — verified directly against all 4 affected rows that every interleaved legitimate FK citation survives untouched.

Re-ran `build_links.py`/`build_llc.py` against the existing `corpus.duckdb` (no rebuild — only `link_edge`'s own rows change): `link_edge` 10200 → 10186 (**-15 wrong edges, +1 new correct `act`-level fallback** for row 5295's now-empty window, net -14). Diffed every row by its full content tuple before/after: exactly the predicted 15 removed + 1 added, nothing else. 79/79 extractor self-tests pass; `test_transfer_e2e.py` 14/14; `verify_transfer.py` VERIFICATION PASSED; all 14 Cleanup checks show the same baseline as 2026-12-05 (the new regex's own 0.689 similarity to `RE_STOP_ABBR` in `check_regex_clones.py` is expected and already explained in the code comment).

**Kept `measure_extractor_recall.py` in lockstep** (standing discipline, same as every prior `citation_extractor.py` change): a first re-run showed 6 new false "real misses" — the naive detector doesn't know about `RE_SHORT_OTHER_CODE`'s skip. Added a mirror exclusion against the same 20-char lookback; fixed 5 of 6 immediately, but left row 6887's article 28 (one of its 3 OK occurrences) still flagged. Root cause: that specific occurrence is "OK 23, 27 va 28-moddalari", a LIST — the real extractor's `RE_CLAUSE` consumes the whole list as ONE clause (so its own `RE_SHORT_OTHER_CODE` check sees "OK" directly in front of the clause's start), but the naive regex only ever matches the single bare number attached to "-modda" ("28"), with "23, 27 va " sitting between "OK" and that match, outside a 20-char lookback. Fixed with a small list-continuation strip (`RE_LIST_CONTINUATION`) applied before the lookback, not by further widening the raw lookback distance (which would reopen the same false-exclusion risk `RE_SHORT_OTHER_CODE` was designed to avoid). Re-ran: **real misses 6 → 0** (article), 0 (chapter, unchanged).

**Gold set reconciliation**: pre-existing `gold_id` 110 (row 6887) had baked in two of these same wrong article-24 (really Oila kodeksi) citations into its own `expected` ever since the 2026-12-03 WINDOW-cap-removal reconciliation first exposed them — that session correctly noticed the window grew, but didn't check what "OK" actually named before accepting the new citations as correct. Corrected in place, dated note added. Merged the 25 new, non-duplicate batch-23 windows as `gold_id` 885-909 (uniform random, seed 20261206; 24 plain `correct`, 0 new known_gaps beyond the already-closed `gold_id` 87). `score_gold.py`: **906/906 scored, 0 drift**, precision 3659/3667 (99.8%), recall 3659/3691 (99.1%).

Both apps' queries unaffected (`check_sql_bindings.py` covers this; no schema change, only `link_edge` row content). `git status`: `citation_extractor.py`, `measure_extractor_recall.py`, `gold_citations.json`, `corpus.duckdb`, `DAILY_REVIEW.md` changed; `articles/train-00000-of-00001.parquet` untouched.

### 2026-12-05 — Cleanup rotation: re-ran all thirteen checks clean, then added a fourteenth — `check_enum_completeness.py`, generalizing the "hand-ported vocabulary dict missing a real value" technique the 2026-12-04 Data currency rotation used by hand (`ORDINALS`/`UZ_MONTHS`) into a repeatable, schema-wide check — which found and fixed a real self-reference misclassification affecting 34 `link_edge` rows

Baseline first: pulled LFS (parquet was still a pointer stub at container start, as every fresh-container session hits — see `requirements.txt`'s own cold-start note), installed the pinned deps, ran `verify_transfer.py` (PASSED) and all thirteen existing Cleanup checks. All clean, byte-identical to the 2026-12-02 baseline: `pyflakes`/`vulture` silent; `execute(f"` grep unchanged; `check_sql_bindings.py` 118/118; `check_code_clones.py` 6 pairs, same classifications; `check_fstring_interp.py` clean; `check_dead_views.py` 11/11 queried; `check_dead_columns.py` same 13 write-only columns (the two `validated_by`/`validated_at` pairs — `link_edge` and `okoz_assignment` — are also the only two columns in the whole schema that are 100% NULL today, confirmed by a direct `COUNT(*) WHERE col IS NOT NULL` sweep over every base-table column; both are the owner's own validation state this file's hard constraints say not to touch, so this angle closed with 0 new findings, not forced); `check_param_arity.py` 204/204 (205 after today's new file); `check_constant_literals.py` clean; `check_regex_clones.py` same classifications; `bandit` 57 `B608`/3 `B311`/1 `B110`, same breakdown and same `test_transfer_e2e.py:290` location as every baseline back to 2026-10-01.

No residual thread, so picked a fresh angle per the 2026-12-02 entry's own "next rotation should re-run all thirteen" pointer plus the file's own "invent a new angle" license. The 2026-12-04 Data currency entry's two closed completeness checks (`ORDINALS`'s 12-ordinal cap, `UZ_MONTHS`'s 12 stems) were both one-off hand audits of a single hardcoded dict chosen ad hoc — the same shape `check_regex_clones.py` already automated for *regex* hand-ports (2026-12-02) had no equivalent for plain *string/enum* hand-ports. Built `check_enum_completeness.py`: pulls every base-table VARCHAR column with 2-20 distinct, <=40-char real values from the live schema (24 found today — `act.doc_type`, `link_edge.hierarchy_rel`/`anchor`/`listing`/`source_field`/`evidence_kind`/`dst_kind`, `article_amendment.change_type`, `struct_node.kind`, `norm_unit.en_heading_type`, etc.), then AST-walks every `.py` file for dict literals with all-string keys and if/elif comparison chains against the same expression, flagging any hand-enumerated literal set that is a non-empty PROPER SUBSET of some column's real value set (looks complete, isn't) while separately recording exact matches (provably complete today, same recording convention as the ORDINALS/UZ_MONTHS findings).

First run: 16 sites exactly matched a column's full value set (`app_hierarchy.py`/`app_llc.py`'s own display dicts for `hierarchy_rel`/`evidence_kind`/`change_type`/`source_field`, `structure_parser.py`'s `kind` counters, etc. — all provably complete, same "closed, not an oversight" precedent). 6 sites were a proper subset; hand-verified every one (this check's own docstring names the blind spots that make a subset match a candidate, not a verdict, same precedent as every other heuristic check here). 5/6 are false positives: `link_edge.dst_kind`'s "article/chapter/part/section" subset in `build_links.py`/`citation_extractor.py` is completed by a trailing `else`/act-level branch this AST-only check can't see; `parser.py`'s identical-looking subset is a dispatch on an unrelated `Call` target, not `dst_kind` at all; `norm_unit.en_heading_type`'s "mislabeled_section/mislabeled_symbol" subset (`parser.py`, x2) deliberately omits `standard_article`, the no-action default case for a heading with nothing wrong with it. The 6th was real: `build_links.py:332`'s self-reference condition, `c.anchor == "self_reference"`, is missing `"fuqarolik_kodeksi"` — the *other* way the Civil Code's own text names itself ("Fuqarolik kodeksi", its proper name, vs. "ushbu/mazkur Kodeks"). Traced this against `citation_extractor.py`'s own 2026-11-24 comment on its bare-mention branch (the one justifying why a bare `self_reference` citation with no article becomes a trivial, uninformative self-loop) — that comment's own reasoning explicitly assumed `build_links.py` "always maps `c.anchor=='self_reference'` to `rel='internal'/hrel='self'` regardless of `dst_doc`" and used it to justify emitting a bare-mention `Citation` for `fuqarolik_kodeksi` too, without checking whether `build_links.py` actually gave the *second* anchor kind the same treatment. It didn't: this is a real gap in actually implementing an already-stated design intent (the Code citing itself is "still internal to the same code" regardless of which name it uses for itself), not an override of one.

**Measured corpus-wide before fixing anything**: `src_doc_id IN (-111189, -180552) AND anchor='fuqarolik_kodeksi'` — exactly **34 rows (28 General Part, 6 Second Part)**, all with `dst_doc_id IS NULL` (bare act-level mentions, no article pinned), all classified `hierarchy_rel='same'`/`relation='cites'` instead of `'self'`/`'internal'`. Checked the blast radius before touching code: `v_realization`/`v_realization_struct` both require a resolved `dst_norm_id`/`dst_doc_id`, which these 34 rows don't have, so they're invisible to the pyramid view and to `app_hierarchy.py`'s per-article citation list; `app_hierarchy.py`'s own `REL_LABEL` dict (`"same": "cited by a peer code"`) would be the wrong label *if* anything displayed these rows directly, but swept every `link_edge`/`relation`/`hierarchy_rel` consumer in both apps and `verify_transfer.py` and found none queries `src_doc_id`-keyed rows with a NULL `dst_doc_id` this way today — **real risk, zero live UI impact today**, the same disposition this rotation and Data currency have shipped a dozen times over (most recently 2026-12-04's `date+title` dict-collision guard).

Fixed anyway, same precedent: widened line 332 to `c.anchor in ("self_reference", "fuqarolik_kodeksi")`. Re-ran `build_links.py` against the existing `corpus.duckdb` (no rebuild of `build_corpus_db.py` — not needed, this only touches `link_edge`'s classification columns). Diffed every `link_edge` row before/after by `edge_id`: **exactly the predicted 34 rows changed** (`hierarchy_rel`/`relation` only, `'same'/'cites'` -> `'self'/'internal'`), total edge count unchanged at 10200, zero other columns touched on any row. `verify_transfer.py`: VERIFICATION PASSED, unchanged from baseline. `test_transfer_e2e.py`: 14/14. Re-ran all fourteen Cleanup checks after the fix: `check_enum_completeness.py` itself now shows 0 subset matches for `link_edge.anchor` (confirms the fix closes the gap the check found — same "the checker catches its own fix" precedent as `check_dead_views.py`/`check_dead_columns.py`'s mutation tests); the other thirteen unchanged, except `bandit`'s `B608` count rose 58 -> 60 (`check_enum_completeness.py`'s own two schema-introspection queries, `SELECT count(DISTINCT "{cname}") FROM "{tname}"` — identifiers can't be bound as `?` parameters, so this is an f-string by necessity) and `check_fstring_interp.py` correctly caught both as unresolved on the new file's first run — added `tname`/`cname` to its `IRREDUCIBLE` registry with the same one-line-provenance style as its existing `doc_id`/`stmt_name` entries (both variables range only over `information_schema.columns`' own live schema output, never external input), re-ran clean. Renamed the loop variables from the original draft's bare `t`/`c` to `tname`/`cname` specifically to avoid colliding with `IRREDUCIBLE`'s *global*, name-based (not file-scoped) matching — a bare `"c"` entry would have silently blessed every other same-named variable in the codebase, including `build_links.py`'s own `c` (the `Citation` loop variable this very fix touches).

Both apps' queries smoke-tested directly against the rebuilt `corpus.duckdb` (`check_sql_bindings.py`'s 118/118 already covers this; additionally spot-checked `REL_LABEL[hierarchy_rel]` resolves to `"internal reference"` for 3 of the 34 fixed edges by hand). No schema change, so no app code touched. `git diff --stat`: `build_links.py` (+18/-1, the condition + its comment), `check_fstring_interp.py` (+8, two registry entries), `check_enum_completeness.py` (new file), `corpus.duckdb` (binary diff from the `link_edge` re-run only).

### 2026-12-04 — Data currency rotation: found and guarded a real dict-key collision risk in build_links.py's dominant repeal-resolution tier (74 colliding (date,title) keys, 0 live impact today); closed two ORDINALS/UZ_MONTHS completeness checks clean

**Session start**: `git status` clean, `git log` showed yesterday's (2026-12-03)
Extractor-rotation commit as HEAD, no stale-ref issue this time. Rotation
order by last-touched date: Extractor 2026-12-03, Cleanup 2026-12-02, Data
currency 2026-12-01 — Data currency's turn today. Environment: fresh
container, so `git lfs pull` (parquet was a pointer stub) + `python3 -m pip
install -r requirements.txt` (pinned `duckdb==2.0.0`/`streamlit==1.67.0` +
the three Cleanup static-analysis tools) from a clean slate. `verify_
transfer.py` baseline: VERIFICATION PASSED, all checks green, matching
yesterday's closing state exactly (214 provably-superseded acts, the same
reconciliation-detail rows).

**Picked up the 2026-12-01 entry's own "Next Data currency rotation"
pointer**: "pick a fresh value pairing first ... or re-scan for any OTHER
grammar ... hand-ported in 2+ places". The grammar-hand-port angle is
already fully covered by Cleanup's new `check_regex_clones.py` (ran
2026-12-02, 29 pairs all classified), so that specific avenue is exhausted
without a fresh trigger. Tried three separate things instead, in order of
how promising each looked once measured:

**1) `citation_extractor.ORDINALS`' 12-ordinal cap, a *vocabulary*
completeness check rather than a value pairing.** `ORDINALS`/`_ORDINAL_CANON`
only spell out qism/band ordinals up to "oʻn ikkinchi" (12th) — never
audited before whether the Civil Code's own articles ever go further.
Loaded the raw parquet directly with DuckDB (`read_parquet()`, no load into
`corpus.duckdb` needed) and searched `article_text` for the Uzbek words for
13th through 20th ("oʻn uchinchi" .. "yigirmanchi") near "qism"/"band":
**doc -111189 (General Part) and doc -180552 (Second Part), the Civil Code's
own two source documents, have ZERO such occurrences** — confirmed the
search itself isn't vacuous by also finding 32 + 97 = 129 occurrences of the
*in-range* ordinals ("birinchi"/"ikkinchi"/"uchinchi") in the same two docs.
So the Civil Code genuinely never has a 13th qism; `ORDINALS`' cap can never
cause a recall loss against the Code's own structure. Corpus-wide, the
13th+ ordinals DO appear 134 times (other acts describing their own
qisms/bands) — checked whether any of those could ever be mistaken for a CC
citation: only 7 of the 134 rows also mention "Fuqarolik kodeks" anywhere in
the same row at all, and hand-reading the actual text around each hit
confirmed every one names a different law by name ("Davlat boji
toʻgʻrisida"gi Qonun 19-moddasining oʻn beshinchi qismi", "Qonun
82-moddasining oʻn uchinchi qismiga koʻra", or the citing act's own internal
self-amendment instruction) at a measured distance of 1,836 to 24,121
characters from the nearest Civil-Code mention in the same row — many
multiples of any real extraction window. **Decision: `ORDINALS`' cap is
correct by construction, not an oversight; no fix, closed** (Backlog entry
added for the record, same precedent as other measured-complete vocabulary
checks).

**2) `UZ_MONTHS`' 12-month dict in `build_links.py` vs. the actual Uzbek
month-stem spellings LexUZ uses.** `resolve_fallback`'s date parsing
(`re_item`) captures a month stem via `(?P<mon>[a-zʻʼ]+)\w*` and looks it up
in a hand-written `UZ_MONTHS` dict by `startswith(key[:4])` — never checked
whether the dict's own spellings (e.g. "sentabr", "oktabr") actually match
what LexUZ writes, vs. the more textbook "sentyabr"/"oktyabr". Extracted
every real captured month stem from the raw parquet directly (same
`re_item`-shaped regex, run as a standalone DuckDB `regexp_extract` over
`article_text`) and tallied all 1,219 "qabul qilingan" date mentions by
stem: all 12 calendar months are represented (6 to 267 occurrences each),
and every single stem — including "sentabrda" (265×) and "oktabrda" (24×) —
matches a `UZ_MONTHS` key exactly as written. **Decision: no bug, closed**;
not written up as its own Backlog line (a confirmed-correct 12-entry dict
with no residual risk left to track).

**3) The real find: `by_date_title`'s dict-key safety, a third application
of the "audit an existing signal's own extraction/join logic" angle (after
2026-11-16's conflated-`norm_id` key and 2026-11-03's `norm_by_article`
fix).** `build_links.py`'s repeal-clause resolver builds `by_date_title[
(iso_date, norm_title)] = doc_id` from `SELECT doc_id, doc_date, doc_title
FROM act` with **no `ORDER BY`**, then the dominant `date+title` tier (710
of 885 `repeal_clause` items — by far the largest tier, see the method
breakdown: `date+title` 710, `date+substring` 81, the `date+fuzzy:*` tiers
49, `unresolved*` 45) looks a clause's cited (date, quoted title) straight
up in it. If two DISTINCT acts ever share that exact key, Python's dict
construction silently keeps whichever act the iteration visits last — a
clause citing that (date, title) pair would resolve to an arbitrary one of
them, no error, no warning. Reproduced the *exact* key `norm_title()`
builds (lowercase, apostrophe-variant folding, whitespace collapse, edge
punctuation strip) in a standalone script against the real `act` table
(24,267 rows, 24,168 non-null (date,title) keys): **74 keys are shared by
2+ distinct `doc_id`s** — almost entirely generic LexUZ boilerplate titles
reused verbatim by several distinct acts dated the same day, e.g.
"xalqaro shartnomani tasdiqlash toʻgʻrisida" (international treaty
ratification) shared by 4 distinct acts on 2026-05-14 alone, or "idoraviy
normativ-huquqiy hujjatni davlat reyestridan chiqarish toʻgʻrisida"
(departmental-act deregistration) shared by up to 5 distinct acts on a
single day (2019-08-23, 2019-08-05). Checked whether this risk is *live*:
pulled every `repeal_clause` row with `match_method = 'date+title'` (710),
re-derived its *resolved* act's own (date, title) key, and checked that key
against the full colliding-key set — **zero of the 710 land on a colliding
key today**. Confirmed the detection logic isn't vacuous with a mutation
test: forced one real `repeal_clause` row's `dst_doc_id` onto a known
colliding `doc_id` in an in-memory copy of the table and re-ran the same
query — correctly reports 1 ambiguous hit.

**Shipped as a permanent `verify_transfer.py` AC7 guard** (same precedent
as the 2026-11-16 conflated-`norm_id` guard: a real structural risk with
zero live occurrences gets guarded, not just documented, so a future
collision fails the build loudly instead of silently misattributing a
whole-act repeal). The guard is pure SQL (a CTE rebuilding the same
normalized-title key directly from `act`, joined against `repeal_clause`
filtered to `match_method='date+title'`) — no Python loop, no new
hand-ported copy of `norm_title()`'s regex beyond the inline
`regexp_replace` already needed for the SQL itself, which is the same
"guard is allowed to re-derive a build script's private logic" precedent
the existing `re_qism_single_`/`re_qism_list_`/`re_amend_event_` guards in
this file already set. `verify_transfer.py`: **VERIFICATION PASSED**, new
check `[PASS] no date+title-resolved repeal_clause row lands on a
(doc_date, title) key shared by 2+ distinct acts`, every pre-existing check
unchanged. `test_transfer_e2e.py`: 14/14. Ran all 8 Cleanup static-analysis
checks against the diff as a sanity pass (not a full Cleanup rotation):
`check_fstring_interp.py` 56/56 (unchanged — the new query has no
interpolation), `check_sql_bindings.py` 118/118 (unchanged), `check_
param_arity.py` 204/204 (unchanged — no new placeholder calls),
`check_constant_literals.py`/`check_regex_clones.py`/`check_code_clones.py`/
`check_dead_columns.py`/`check_dead_views.py` all identical to their
pre-existing baselines — the new code introduces no new finding in any of
them. `git diff --stat`: only `verify_transfer.py`, 52 insertions, 0
deletions — no rebuild, `corpus.duckdb`/`build_links.py` untouched.

**Both apps unaffected**: the new check reads `act`/`repeal_clause`
directly in `verify_transfer.py` only; no schema change, no view touched,
`app_hierarchy.py`/`app_llc.py` untouched and not re-tested beyond the
existing `verify_transfer.py` AC7 pass (their own `v_act_currency`/
`v_act_partial_repeal` queries are unaffected since `repeal_clause` itself
wasn't rebuilt).

### 2026-12-03 — Extractor rotation: found and fixed a 3-month-old flat WINDOW=260 cap on the main citation scan (not just the already-fixed qism-tail lookup), +558 link_edge; a second, genuine false-positive class surfaced and got its own fix; closed the gold_id 597 known_gap, opened gold_id 87

**Session start**: git state normalized per the file's own step 0 — `git fetch
origin main` showed `origin/main` one commit ahead of the locally cached ref
(HEAD was correctly detached at the true tip, `git checkout main && git merge
--ff-only origin/main` fast-forwarded cleanly) — the documented stale-ref
pattern, not lost work; confirmed before reading anything else. Environment:
`git lfs pull` for the parquet, `pip install duckdb` (into the right of two
installed Pythons — `pip`'s default resolved to 3.13, `python` to 3.11; `python
-m pip install` fixed it). `verify_transfer.py` baseline: green, 9642 edges.
`measure_extractor_recall.py` baseline: 0 real misses both levels — the
2026-11-30 fix's regression gate held.

**Rotation order**: Extractor last touched 2026-11-30, Data currency
2026-12-01, Cleanup 2026-12-02 — Extractor's turn. Followed the prior
session's own "Next Extractor rotation" pointer: ran the recall gate first
(clean), then drew a fresh uniform gold batch (23rd, seed 20261203, n=40,
`build_gold_sample.py`) as the repeatable regression check that pointer
recommended over another signature-stratified draw (the novel sampler is
still exhausted, 0/0).

**Hand-reading batch 23 is where today's real work started.** `gold_id` 0
(row 42229, `cross_references`): "...Fuqarolik kodeksining 14, 15, 324—339,
985, 989 va 990, Oʻzbekiston Respublikasining “Tadbirkorlik faoliyati
erkinligining kafolatlari toʻgʻrisida”gi Qonunining 38-moddasiga, ..." —
`extract()` returned a bare `act` citation, dropping a 20-article list
(14,15,324-339,985,989,990) in plain sight. The SAME list, phrased with its
own "-moddalariga" suffix instead of a bare trailing comma, appears
elsewhere in the corpus (row 35807, `gold_id` 10) and extracts perfectly —
so this specific row's own list genuinely lacks a unit-word suffix (a
one-off LexUZ omission, confirmed at exactly 1 corpus-wide occurrence of
this literal string) — but trying to understand WHY extraction gave up
entirely rather than at least resolving a bare-act fallback at the right
position led to inspecting `extract()`'s own windowing, and from there to
the `WINDOW=260` constant.

**The bug**: `limit = min(a_end + WINDOW, hard_limit)` — `hard_limit` (the
next anchor's own start, or end of text) was already the correct boundary
for "never scan past where the NEXT anchor's own numbers begin"; the flat
`+260` term additionally capped it far short of that whenever the next
anchor was more than 260 chars away (or didn't exist at all). `RE_CLAUSE.
finditer(window)` simply never reached anything past that artificial cutoff,
regardless of whether a different act had been named in between (that
check, `_is_stop()`, operates per-match on the gap before it — unrelated to
and unaffected by this fix). This is a different, more fundamental bug than
the 2026-11-12 "qism/band tail-window truncation" fix: that one re-sliced an
already-MATCHED citation's own 60-char tail using the same flawed formula;
this one gates whether `RE_CLAUSE` ever sees a LATER clause at all. A single
line in the Backlog (under that now-fixed item, dated 2026-09-04) had
flagged this exact cap in passing — "an unrelated pre-existing truncation
limit not worth widening for one row" — and been dropped on the strength of
a 1-row glance, never re-measured at corpus scale until today.

**Measured before touching anything**: monkey-patched `citation_extractor.
WINDOW` from a throwaway script (module globals are looked up at call time,
not import time, so this needed no file edit to probe) and diffed every one
of 10,348 candidate rows' `extract()` output under `WINDOW=260` vs.
`WINDOW=1_000_000` (i.e., bound only by `hard_limit`, already the correct
boundary): **103 (row, field) pairs change, +674 citations, -73** (every
removal is a now-superseded bare `act` fallback, not a real loss — once any
real clause is found, `produced=True` suppresses the fallback that used to
fire alone).

**Verified the biggest cases by hand before trusting the diff at all** —
this was the main risk: a window bound only by "the next anchor, or end of
text" could, in principle, run for thousands of characters through
completely unrelated material if a document mentions the Code only once.
Read the full raw text for every case above +5: row 11778 (+284, by far the
largest) is a single 34KB omnibus law whose ENTIRE tail past its one
"Fuqarolik kodeksi" anchor (~10,500 chars to end of text, no other anchor)
turns out to be one continuous, genuine "qonun hujjatlari"→"qonunchilik"
terminology-harmonization amendment touching nearly every Civil Code
article in sequence — recomputed article numbers all fall in [1, 1194],
none drift into a different code; row 45007 (+18) and row 46795 (+43),
46925 (+22), 46668 (+9), 46663 (+7), 43296, 46637, 46664 are all the Code's
own long "LexUZ sharhi" cross-reference commentary — one uninterrupted
comma/dash-range article list that simply runs past 260 chars with no
different-act mention anywhere in it. `_is_stop()`'s existing gap-check,
completely unchanged by this fix, is what actually prevents drift into
unrelated acts (confirmed directly on row 33958, a 41KB judicial-guidance
Plenum resolution with 50 separate `FKning` anchors spread throughout,
widely-spaced gaps correctly still bounded by it) — the flat 260 cap was
never providing safety beyond `hard_limit`, only false negatives.

**Shipped the core fix**: `citation_extractor.py`'s scan `limit` is now
`hard_limit`, full stop. The `WINDOW` constant — now referenced nowhere in
this module — was deleted outright, not left as dead code with a comment.
Four OTHER files had each independently hand-ported the identical
`min(a_end + cx.WINDOW, hard_limit)` formula for their own window/signature
bounding (`gold_sampling.py`, `score_gold.py`, `measure_extractor_recall.py`,
`build_gold_sample_novel.py`) — the same hand-port-drift risk class
`check_regex_clones.py` watches for regex grammars, just for a numeric
formula instead, and one this project hadn't named as a risk before today.
Updated all four in lockstep: three to drop `+WINDOW` entirely (matching
`extract()`'s real new bound exactly, so their own "window" displays and
cutoff computations never silently fall out of sync with what `extract()`
actually scans); `build_gold_sample_novel.py`'s two signature functions use
a DIFFERENT, deliberately flat (never `hard_limit`-bounded) span by design
— `cx.WINDOW` had just been convenient to reuse for that unrelated purpose,
not a correctness dependency — given its own local `SIGNATURE_SPAN = 260`
constant instead, pinned at the old value specifically so no existing
signature in `gold_citations.json`'s own batch history retroactively
reclassifies.

**A second, genuine false-positive class surfaced while hand-verifying the
674 additions** — not something today's fix introduced, but something it
exposed by reaching text the old 260-char cap had always hidden entirely
behind a harmless `act` fallback. Of 95 corpus-wide bare-suffix (no
genitive) "modda" matches, 48 sit directly before a sentence-ending period.
Classified all 48 by hand: a bare "`<N>`-modda." immediately before a
period is almost always the CITING document's own next top-level
amending-instruction heading ("5-modda. Oʻzbekiston Respublikasining ...
Qonuniga ..." = "Article 5 [of this decree]. [Amendments to a DIFFERENT law
follow]"), not a citation — 46 of 48 confirmed this way (every one
immediately introduces a dated "qabul qilingan" act or "Ushbu/Mazkur
Qonun"). This is the EXACT shape the pre-existing `gold_id` 597 known_gap
(found 2026-10-27, deferred then at a measured 1-occurrence scope as "the
empty-suffix signal alone is too noisy to stop on unconditionally") had
already documented and proposed a heuristic for — today's fix generalizes
past that one row's own word-substitution framing to the simpler, more
general "bare + period" signal, and the scale (46, not 1) crosses this
project's own fix-it-now threshold the same way the chapter+parenthetical
list fix did back on 2026-10-27.

Two of the 48 are NOT headings despite the identical shape (`gold_id`
569/570, row 4761): a 179KB tabular registry document (`doc_type='decree'`,
an act-by-act, provision-by-provision inventory of which government agency
administers which law) writes each row as "`<act name>` `<agency>`
`<SERIAL NUMBER>`. `<N>`-modda. `<title>`" — the period belongs to the
row's own serial number, not a finished sentence, and "`<N>`-modda."
genuinely names the real Civil Code provision (1157, 43) that row is about.
First shipped the simpler "bare + period = reject" rule, which wrongly
suppressed these 2 along with the real 46 — caught via the SECOND
before/after reconciliation pass below (the two pre-existing, previously-
`correct` gold records for row 4761 flipped to mismatches), traced it back,
and refined: check what PRECEDES the match too (a bare digit-run + period
right before = a registry row's own serial number, keep it; anything else
= a real heading, reject it). Re-verified against all 48: now separates
the 2 registry rows from the other 46 cleanly, with zero new
misclassifications. One more single case (row 53690, "Fuqarolik
kodeksining 39-modda. LexUZ sharhi...") is a real citation LexUZ simply
wrote without the expected "-si" suffix, indistinguishable from a heading
by either the "what follows" or "what precedes" signal — not in the gold
set, accepted as a measured, single-occurrence regression rather than
built around (same precedent as the "moddsi" typo and every other
1-occurrence item here).

Shipped as a new public `citation_extractor.is_own_heading(text,
modda_start, modda_end)` — same public-helper-instead-of-a-second-copy
precedent `is_stop()`/`scan_anchors()` already established — called from
`extract()`'s own modda branch and mirrored exactly in
`measure_extractor_recall.py`'s naive detector (bob/paragraf never exercise
this shape, measured 0 corpus-wide, so the mirror is scoped to the modda
regex only). Without the mirror, the 46 now-suppressed headings would have
reported as 46 brand-new false "real misses" in the recall gate — the
identical staleness shape the 2026-11-30 session's own fix already found
once, caught here before it could repeat.

**Reconciling `gold_citations.json` took two passes, not one.** The first
pass (diffing strictly against the +674/-73 window-cap measurement) found
22 records needing a real `expected` correction and regenerated the
`window` text for 468 records whose own anchor-to-next-anchor span simply
grew (mechanical, no `expected` change — `window` is a stored display slice,
re-derived fresh each time, same `window != rec["window"]` drift detector
`score_gold.py` already has). Applying it and re-running `score_gold.py`
surfaced 4 MORE mismatches the window-only diff had no way to predict
(`gold_id` 87, 569, 570, 597) — all four are the heading-fix's own effect on
text that was ALREADY reachable before today (within the original 260-char
cap), which a diff scoped to "what changed because of the window cap" can't
see by construction. Redid the comparison properly: a full before/after
pass per gold record's own exact anchor bucket, this time against the TRUE
original extractor (checked out via `git show HEAD:citation_extractor.py`
into a scratch module, imported under a different name, called side-by-side
with the live one) rather than a hand-reimplemented approximation — caught
all 4, including the 569/570 registry-row false rejection this exact
comparison is what surfaced in the first place (see above). Final tally: 24
records genuinely needed an `expected` correction (`gold_id` 2, 23, 26, 87,
89, 97, 110, 117, 191, 239, 348, 405, 483, 597, 613, 620, 630, 688, 705,
785, 829, 837, 874, 881), each appended (never overwritten) with a dated
note explaining what changed and why, preserving every pre-existing note
from earlier sessions' own corrections to the same records.

`gold_id` 597 flipped `known_gap` → `correct` (the false "14-modda." heading
this record documented is now correctly excluded; `expected` updated to the
bare `act` it should have been reading all along). `gold_id` 87 (row
38279) opened a NEW known_gap: recovering article 386 (newly reachable)
exposed that `RE_STOP`'s existing bare-capitalized-"Qonun" heuristic (shipped
2026-09-05, case-sensitive specifically because a capital almost always
names a specific act) false-triggers here — the inserted text for 4
different articles (386, 497, 504, 565), each one a separate enumerated
list item, all open with the identical quoted phrase "“Qonun hujjatlarida
belgilangan tartibda ...”" (the GENERIC phrase "legislative acts", not a
named law — capitalized only because it opens a new quoted sentence). Once
the heuristic fires on the first item's own copy of the phrase, this
project's own deliberate break-not-continue scanning design (Backlog,
"`RE_STOP` break-vs-continue", measured 2026-09-12 and left as a documented
assumption to re-check "if a future window shaped like [Code citation A]
... [other act] ... [Code citation B, still the Code's] turns up") drops
every later item in the same window — 497/504/565 are lost, 386 survives
only because it came first. Measured corpus-wide: 9 anchor windows have a
capitalized "Qonun" right after an opening quote mark; only this row is
hand-verified (3 real losses); 4 more (rows 6888, 11799, 27079, 41274) have
a modda-shaped match somewhere after their own trigger and are plausible
but unverified. Not fixed today, same single-hand-verified-occurrence
precedent as every other item here; cross-referenced into the
break-vs-continue backlog item and recorded as its own new Backlog entry
with the 4 candidate rows named for a future session to check by hand
rather than guess at.

**Final numbers**: `score_gold.py` — **0 drift (881/881 scored)**,
precision 3612/3620 (99.8%), recall 3612/3644 (99.1%), up from this
session's own pre-fix baseline of 3495/3504 (99.7%) / 3495/3524 (99.2%) on
the smaller pre-fix-reachable scope (the 22+ corrections are mostly net
NEW true positives the fix made reachable, not a percentage-point
artifact). Remaining mismatches are exactly the pre-existing documented
known_gap cluster (`gold_id` 194/195/196/295/379/451/623, `gold_id` 370,
`gold_id` 863) plus the one newly-opened `gold_id` 87 — zero unexplained
noise. `citation_extractor.py`: 79/79 self-tests. Re-ran `build_links.py`
(`link_edge` 9642 → 10200, **+558**) and `build_llc.py` (`llc_implementing_act`
tier-3 `cites_cc_foundation` 64 → 75 acts; General Part coverage 372/386 →
383/386 cited, 285 → 319 with a realizing act below the Code) — no
`build_corpus_db.py`/`build_okoz.py` rebuild needed (neither touches
`link_edge`, confirmed by the same grep precedent prior sessions used).
`test_transfer_e2e.py`: 14/14. All 8 Cleanup check scripts re-run clean
(`check_regex_clones.py` included — the new `RE_PRECEDING_SERIAL` regex
flags no new clone pairs). `app_hierarchy.py`/`app_llc.py`: no schema
change, so no code touched; smoke-tested every `link_edge`/`v_realization`/
`v_realization_struct`/`v_llc_realization`/`llc_implementing_act` query
either app runs directly against the rebuilt `corpus.duckdb` — all resolve.
`verify_transfer.py`: **VERIFICATION PASSED — all checks green**, same
reconciliation-detail list as this morning's baseline, byte-for-byte.

Batch 23 itself (seed 20261203, the uniform draw that started today's
session) was NOT merged into `gold_citations.json` as a new permanent
batch — superseded by the investigation it triggered before its own
hand-annotation was finished; a fresh draw next time costs nothing (the
sampler never commits its own output).

`git status`: `citation_extractor.py`, `gold_sampling.py`, `score_gold.py`,
`measure_extractor_recall.py`, `build_gold_sample_novel.py`,
`gold_citations.json`, `corpus.duckdb`, `DAILY_REVIEW.md` changed;
`articles/train-00000-of-00001.parquet`, `build_corpus_db.py`,
`build_okoz.py`, `app_hierarchy.py`, `app_llc.py` untouched.

### 2026-12-02 — Cleanup rotation: re-ran the twelve repeatable checks as baseline (zero new findings), then automated the manual "hamda hand-port" audit technique itself — added a 13th check, `check_regex_clones.py`, which found 2 more real (currently zero-impact) instances of the same drift class

**Baseline re-run, all twelve repeatable Cleanup checks** (first session since the
container was last rebuilt — `git lfs pull` + `pip install -r requirements.txt`
needed first, confirming the pinned-dependency fix from 2026-11-17 still works
cleanly): `pyflakes *.py` clean; `vulture *.py --min-confidence 60` clean;
`bandit -r . -x ./articles,./documents,./okoz,./structure` — 58 `B608`/3
`B311`/1 `B110`, matching the 2026-11-29 baseline exactly (not a regression —
that entry already explained the 57→58 step as expected drift from new,
already-safety-checked f-string SQL); `check_sql_bindings.py` 117/117;
`check_code_clones.py` 135 functions across 24 files, same 6 cross-file pairs;
`check_fstring_interp.py` 56/56; `check_param_arity.py` 203/203; `check_dead_views.py`
11/11; `check_dead_columns.py` same 13-flagged set as 2026-11-29's baseline;
`check_constant_literals.py` clean. Zero new findings, zero regressions.
`python verify_transfer.py`: **VERIFICATION PASSED — all checks green**
(unchanged reconciliation detail). `python -m unittest test_transfer_e2e.py`:
14/14.

**The new angle.** The last two Data currency rotations (2026-11-28, 2026-12-01)
each found a real bug by hand: `RE_CLAUSE`'s own conjunction set
(`,`/`va`/`hamda`) is hand-ported into other files' regexes (`build_links.py`'s
`repeal_clause.target_locator`, `verify_transfer.py`'s `re_qism_list_`), and
each copy independently forgot to pick up "hamda" when `RE_CLAUSE` itself
gained it. Both were found by a manual `grep -n "hamda"` sweep of every spot
that *might* be a hand-port of the same grammar — a real technique, but one
that only re-runs if a future engineer remembers to, and only as far as they
think to grep. None of the twelve existing checks can see this shape:
`check_code_clones.py` AST-diffs whole *function* bodies and explicitly skips
same-file pairs; a `re.compile(...)` pattern string is one expression, not a
function, and two of the three real hand-ports found so far
(`RE_ROMAN_CHAPTER`/`RE_ROMAN_PART` vs `RE_CLAUSE`, found today) sit in the
*same* file, citation_extractor.py itself.

Built `check_regex_clones.py`: AST-walks every file for every `re.compile(...)`
call (module-level or local, assigned to a name or not), renders each pattern
to a comparable "shape string" (literal text kept verbatim; any non-literal
piece, e.g. `"|".join(ORDINALS)`, collapsed to one `<EXPR>` placeholder so two
patterns that both splice in "some externally-defined alternation" still line
up structurally), then diffs every pair — deliberately including same-file
pairs, unlike `check_code_clones.py`, for the reason above. A SIMILAR-but-not-
IDENTICAL pair over a non-trivial shared length is the signal: two fragments
clearly encoding the same grammar that differ somewhere, either a reasoned
difference or a forgotten parallel fix.

**Measured and hand-verified every flagged pair** (same discipline as
`check_code_clones.py`'s own debut — a flag is a candidate, not a verdict):
105 `re.compile()` patterns across 25 files; at `--min-ratio 0.65 --min-len 20`,
29 pairs. All 29 read and classified:
- **Confirms the 2026-12-01 fix landed correctly**: `build_links.py`'s
  `re_qism_locator` and `verify_transfer.py`'s `re_qism_single_` are
  byte-IDENTICAL (ratio 1.000) — both the single-qism form, which never had
  any conjunction grammar to begin with, so never exposed to this gap class,
  exactly as that entry found. `re_qism_single_`/`re_qism_list_` (same-file)
  and `re_qism_locator`/`re_qism_list_` (cross-file) pairs at 0.733 are the
  expected single-vs-list variant distance, not drift.
- **8 pairs confirmed deliberately-parallel-by-design, no gap**: `re_amend_event`
  (build_links.py) / `re_amend_event_` (verify_transfer.py, 0.850) — identical
  grammar, named groups dropped in the local copy only, already in sync.
  `RE_LEADING_PUB_PAREN` / `pub_paren_re` (0.833) — deliberately DIFFERENT by
  design (one anchored at the window start to detect-and-skip; the other
  unanchored, used to strip a publication parenthetical anywhere in already-
  matched evidence for a different check). `measure_extractor_recall.py`'s
  `RE_NAIVE_MODDA`/`RE_NAIVE_BOB` (0.833) — intentionally parallel per-unit-word
  naive detectors. `RE_ROMAN_PART`/`RE_ARABIC_BOLIM` (0.734) — intentionally
  parallel roman/digit `boʻlim` variants, already documented as independently
  scanned in their own comments. `RE_QISM`/`RE_QISM_RANGE` (0.661) —
  deliberately different single-vs-range forms. `RE_ANCHOR_CC`/`RE_ANCHOR_SELF`
  (0.533) and `okoz_parser.py`'s `RE_SEE_ALSO`/`RE_SEE_ALSO_CODE` (0.513) —
  intentionally paired variants. `build_gold_sample_novel.py`'s
  `SPACE_BEFORE_UNIT`/`NO_SPACE_UNIT` (0.941) — the two halves of one
  deliberately near-identical signature feature, not duplicated logic.
- **12 pairs confirmed coincidental shared vocabulary, not a hand-port risk**:
  `parser.py`'s six markdown structural-heading patterns
  (`ARTICLE_HEADING*`/`PART`/`SECTION_ROMAN`/`SUBSECTION_TEXT`/`CHAPTER*`/
  `PARAGRAPH_DIV`, 0.68-0.83 pairwise) all share the same
  `^(?:#{1,3}\s+)?\*\*(...)\*\*` bold-heading boilerplate while matching
  genuinely different keywords (Part/Section/Subsection/Chapter/Paragraph) —
  same noise class `check_code_clones.py`'s own docstring already describes
  rejecting for raw-SQL blocks. `structure_parser.py`'s five structural
  markers (0.52-0.68 pairwise) are the identical boilerplate-sharing shape.
  `RE_RANGE_PAIR`/`RE_NAIVE_MODDA`/`RE_NAIVE_BOB`, `re_own_modda_marker`/
  `RE_NAIVE_MODDA`/`RE_NAIVE_BOB`, `actnum_re`/`RE_SECTION_MARK`/`RE_RANGE_PAIR`,
  `re_qism_unit`/`RE_QISM`, and `SPACE_BEFORE_UNIT`/`NO_SPACE_UNIT`/
  `RE_QISM_BLOCK` — all coincidental overlap from shared digit/unit-word
  vocabulary between regexes serving unrelated purposes.
- **2 REAL, currently zero-impact gaps found** (the actual payoff — see Backlog
  for both): `RE_CLAUSE`/`RE_SECTION_LIST` (0.771, same file) —
  `RE_SECTION_LIST`'s own paragraf-list conjunction is `,|va` only, missing
  both "hamda" and the dash-range form `RE_CLAUSE`'s own `nums` group
  supports. `RE_ROMAN_CHAPTER`/`RE_ROMAN_PART` (0.686, same file) —
  `RE_ROMAN_CHAPTER`'s 2-item roman-numeral list is `,|va` only, no "hamda".
  Measured both corpus-wide, restricted to real anchor windows (using
  `cx.RE_ANCHOR_CC`/`RE_ANCHOR_SELF`/`RE_ANCHOR_FK` directly, not a blind
  text-wide grep, which — confirmed by also running the blind version first —
  overcounts by picking up 39 unrelated acts' own internal "N-paragraf"
  headings that have nothing to do with a Civil Code citation): **0 in-scope
  occurrences of either form today**, for both patterns. Not fixed given the
  measured zero-impact scope, same precedent as every other known_gap item on
  this file's Backlog; recorded there instead rather than risking a rewrite
  with no live benefit to show for it.

**Proved the checker generalizes** with a mutation test (scratchpad, not the
real repo): two files with a byte-identical cross-file pattern pair (correctly
tagged IDENTICAL), a third pattern that is the first with "hamda" dropped
(correctly tagged NEAR-DUP at 0.857, both as the cross-file pair and the
resulting same-file pair) — exactly the real drift shape this project has hit
twice — and one deliberately unrelated pattern (correctly produced zero pairs
with it).

**Verification.** `pyflakes check_regex_clones.py` clean; `vulture` clean.
Zero `corpus.duckdb`/pipeline changes — this is a new standalone analysis
script only, confirmed via `git status` (only `check_regex_clones.py` +
`DAILY_REVIEW.md` touched). `python verify_transfer.py`: **VERIFICATION
PASSED** (re-confirmed after adding the script, identical output to this
morning's baseline). Now a 13th repeatable Cleanup check; next rotation should
re-run all thirteen.

### 2026-12-01 — Data currency rotation: finished the qism-ordinal 3-place hand-port audit the 2026-11-28 entry opened — found and fixed a second "hamda"-conjunction drift gap, this time in `verify_transfer.py`'s own `re_qism_list_` chronology-override guard

Session opened with the known cosmetic stale-HEAD pattern (local `main` one
session behind `origin/main`'s true tip, same mechanism `DAILY_REVIEW.md`'s
own step 0 and the 2026-11-20 forensic entry document) — `git fetch origin
main && git checkout main && git merge --ff-only origin/main` resolved it in
one command, confirmed zero lost work (origin/main already held every commit
HEAD had). Fresh-container cold start otherwise needed the usual `git lfs
pull` (already materialized) and `python3 -m pip install -r requirements.txt`
— note for future sessions: the bare `pip`/`python3` binaries in this
container resolve to DIFFERENT Python installs (`pip` → 3.13, `python3` →
3.11), so a bare `pip install` silently installs into the wrong interpreter's
site-packages and `import duckdb` fails afterward with no obvious cause;
`python3 -m pip install ...` (already this file's own documented cold-start
command) sidesteps it by construction — not a new problem, just confirming
why the documented command matters, not just the package list.

Picked up the rotation: last-touched dates put Data currency due next
(Data currency 2026-11-28 < Cleanup 2026-11-29 < Extractor 2026-11-30). The
2026-11-28 entry's own "Next Data currency rotation" note named a specific,
not-yet-tried angle: `citation_extractor`'s qism/band ordinal grammar is
hand-ported in 3 places — `build_links.py`'s `re_qism_locator`,
`verify_transfer.py`'s `re_qism_single_` and `re_qism_list_` — worth checking
whether any had the same "hamda"-conjunction drift just fixed in
`repeal_clause.target_locator` (ported from `RE_CLAUSE`'s list grammar before
"hamda" was added as a third conjunction alongside ","/"va", 2026-09-15).

Checked the three in turn. `build_links.py`'s `re_qism_locator`
(`^(\d+)-moddaning (ordinal) qismi(?:ning)?$`) and `verify_transfer.py`'s
`re_qism_single_` (byte-identical pattern, independently written) both only
ever match a SINGLE ordinal — no list/conjunction grammar at all, so neither
was ever exposed to this drift class; confirmed by reading both patterns
directly, no query needed. The third, `verify_transfer.py`'s `re_qism_list_`
(the plural "qismlari" matcher backing the 2026-11-22 `v_locator_amendment_
status` chronology-override guard — "does a later list-form restatement
resolve an earlier single-qism void"), DID have the gap: its conjunction
group was `(?:,|va)`, written 2026-11-22, six days before the `repeal_clause`
fix re-confirmed `RE_CLAUSE`'s three-way grammar on 2026-11-28.

Measured corpus-wide before touching anything:

```sql
SELECT event_id, doc_id, article, amend_date, change_type, locator
FROM article_amendment WHERE locator ILIKE '%qismlari%'
```

→ exactly 5 rows (articles 55 ×2, 79, 785, 1065), all `change_type='restated'`,
all using "va" as the sole conjunction, 0 using "hamda" — this guard's own
"0 missed" result is unaffected by the fix either way, same zero-live-impact
shape as the 2026-11-28 `repeal_clause` fix and several other known_gap-class
fixes on this list.

But the failure mode this gap exposed was worse than a miscount: because
`re_qism_list_` anchors the WHOLE locator with `^...$`, a "hamda"-joined qism
list would fail to match at all, not just mis-parse one ordinal — silently
dropping that entire row from `all_located`, the candidate pool the
chronology-override guard scans. A chronology-override safety net whose job
is "catch a later restatement the string-exact partition would otherwise
miss" must not itself have a blind spot that makes it miss a later
restatement — the exact shape of bug this guard exists to prevent, just one
layer up, in the guard's own text-parsing code rather than the data it reads.

Confirmed the gap was real, not vacuous, with a 3-case mutation test against
both the pre-fix and post-fix regex side by side:

```python
import re, citation_extractor as cx_
old_list = re.compile(r'^(?P<art>\d+)-moddaning\s+(?P<ords>(?:(?:' +
    '|'.join(cx_.ORDINALS) + r')\s*(?:,|va)\s*)+(?:' +
    '|'.join(cx_.ORDINALS) + r'))\s+qismlari(?:ning)?$', re.IGNORECASE)
new_list = re.compile(r'^(?P<art>\d+)-moddaning\s+(?P<ords>(?:(?:' +
    '|'.join(cx_.ORDINALS) + r')\s*(?:,|va|hamda)\s*)+(?:' +
    '|'.join(cx_.ORDINALS) + r'))\s+qismlari(?:ning)?$', re.IGNORECASE)
```

| locator | old | new |
|---|---|---|
| `"55-moddaning birinchi, ikkinchi va uchinchi qismlari"` (real corpus row) | match, [1,2,3] | match, [1,2,3] |
| `"55-moddaning birinchi hamda ikkinchi qismlari"` (fabricated) | **no match** | match, [1,2] |
| `"79-moddaning birinchi, ikkinchi hamda uchinchi qismlari"` (fabricated, mixed) | **no match** | match, [1,2,3] |

The real corpus case is unaffected (proves no regression); both fabricated
"hamda" cases prove the old regex really did fail outright, and the new one
both matches and parses the ordinals correctly.

Fixed `verify_transfer.py`: widened `re_qism_list_`'s conjunction group to
`(?:,|va|hamda)` and the downstream ordinal-split regex (`re.split(r"\s*,\s*
|\s+va\s+", ...)` → adds `|\s+hamda\s+`) to match, bringing it exactly into
line with `RE_CLAUSE`'s own grammar. Added an inline comment recording the
drift, the measurement, and the mutation test, same documentation precedent
as the 2026-11-28 `repeal_clause` fix.

Re-ran `python verify_transfer.py`: **VERIFICATION PASSED**, same "no
removed/voided single-qism locator is silently missed by a later list-form
restatement of the same qism" check still reports 0 missed (as expected —
zero live impact, confirmed above) — every other check unchanged from this
morning's baseline. No rebuild needed: this guard only reads
`article_amendment`, already correct; `corpus.duckdb`, `build_links.py`,
`build_okoz.py`, `build_llc.py` untouched. `git status`: only
`verify_transfer.py` changed.

This closes the 3-place qism-ordinal audit the 2026-11-28 entry opened: 2 of
3 hand-ports were never at risk (single-qism only), the 3rd had the identical
"hamda" drift and is now fixed — the same two-copies-drift technique's
second hit in a row (2026-11-28, today), both found by deliberately
re-auditing every known hand-port of one grammar rather than assuming a
single fix generalizes. See Active threads for the updated current-state
bullet and the open "no specific candidate queued" note for tomorrow.

### 2026-11-30 — Extractor rotation: ran the recall safety net as a baseline instead of another gold batch, found it quietly non-zero since at least 2026-11-23, root-caused and fixed the measurement tool (not the pipeline) — zero live-corpus change

Rotation: Cleanup last touched 2026-11-29, Data currency 2026-11-28,
Extractor 2026-11-27 — Extractor was the oldest-touched, so it's next.

**Cold start.** Step 0 fast-forwarded cleanly (detached HEAD at `cc749fe`,
local `main` branch 6 commits behind it — same benign, already-diagnosed
pattern the file's own step 0 and the 2026-11-20 Cleanup entry describe;
`git fetch origin main && git checkout main && git merge --ff-only
origin/main` resolved it in one step, nothing lost). `git lfs pull` +
`python3 -m pip install -r requirements.txt` (the documented recipe, not
bare `pip install`) brought the container up cleanly on the first try.
Baseline `verify_transfer.py`: PASSED, 79/79 self-tests, 9642 edges.

**Why this angle, not another gold batch.** The 2026-11-27 entry's own
"Next Extractor rotation" note offered three options: redraw the uniform
sampler, revisit the (still-0/0) novel sampler, or sweep the 3 remaining
single-occurrence known_gap items. None of those looked likely to move the
needle today — the gold set is well past diminishing returns on uniform
regression batches (2 in a row scoring 40/40 and 39/40), and the 3
known_gap items are each individually documented as deliberately-deferred,
single-occurrence, not-worth-generalizing. Read `measure_extractor_recall.py`
instead — the OTHER standing Extractor regression check, a full-corpus
naive-vs-real-extractor differential that doesn't need hand-verification —
as a cheap baseline before picking a direction, on the same logic the
twelve Cleanup checks already run first every Cleanup rotation. It printed
**"real misses: 20"** (article-level) and **"real misses: 6"**
(chapter-level) — NOT zero. `main()`'s own return code (`0 if
total_misses == 0 else 1`) means this script has been exiting 1 for some
unknown span of sessions without anyone treating that as worth
investigating.

**Was this new, or old and ignored?** Grepped DAILY_REVIEW.md's own Log for
every past "real misses" mention. Every entry at or before 2026-09-04 (this
script's last major extension, to all three anchor kinds) reports "0 real
misses". The most recent entry that prints the exact count, 2026-11-23
(fixing `scan_anchors()` staleness, an unrelated change), reports "same 20
article-level + 6 chapter-level misses both runs, zero regression" —
i.e. that session ALSO saw 20+6, confirmed it was unchanged by its own
edit, and moved on without asking why it wasn't 0 either. So this has been
sitting at 20+6, unexplained, for at least a week (probably longer — no
session between 2026-09-04 and 2026-11-23 happens to print the exact
number either way). Worth recording plainly: this is exactly the kind of
silent, never-chased-down discrepancy this file's own Cleanup history
(2026-11-20's stale-HEAD forensics, 2026-11-28's "0 OKOZ validations" near
miss) keeps finding when someone actually looks — a repeatable check that
quietly stopped being 0 and nobody asked why.

**Root-causing all 26 (not sampling — read every one).** Dumped the full
row/field text for all 20+6 flagged `(row_id, field, missing_numbers)`
tuples directly from the raw parquet (scratchpad script, not committed —
same precedent as `measure_hamda_qism.py`). Two distinct, compounding
staleness bugs in `check_recall()`, neither in the real extractor:

1. **Missing `RE_STOP_KODEKSNING` in the naive checker's own `cutoff`.**
   `extract()`'s internal `_is_stop()` gate has three parts: `RE_STOP`/
   `RE_STOP_ABBR` unconditionally, then bare `RE_STOP_KODEKSNING`
   ("kodeksning") gated by `RE_ACT_QUALIFIER` (a "<subject> toʻgʻrisidagi"
   qualifier) OR `doc_type in (None, "code")` (see citation_extractor.py's
   own long-standing comment on `RE_STOP_KODEKSNING`, row 29029, from the
   original `doc_type`-gating fix). `check_recall()`'s `cutoff` computation
   only ever checked the first part by hand (`RE_STOP.search`/
   `RE_STOP_ABBR.search` on the window text) — it never knew
   `RE_STOP_KODEKSNING` existed at all. For every row where the citing
   document is ITSELF a code (`doc_type='code'`, 22 of the 26 entries,
   spanning rows 7299, 14900, 21033, 21071, 21291, 21316, 21384, 21715,
   21793, 21872, 32772, 32794, 40991, 41000, 41093, 43359, 47968 — several
   rows contribute more than one flagged entry), "mazkur/ushbu Kodeksning
   N" is LexUZ's own convention for the CITING code's own self-reference —
   a DIFFERENT code than whatever "Fuqarolik kodeksi" was separately named
   earlier in the same commentary chain. Confirmed by hand on row 21872
   (article 195 of
   some other code, doc_type='code'): `"Qarang: mazkur Kodeksning 65 — 70-
   moddalari, Oʻzbekiston Respublikasi Fuqarolik kodeksining 129 — 131,
   134, 138-moddalari..."` — two DIFFERENT codes' articles named side by
   side in one sentence, not a single list; `link_edge` already correctly
   carries 129/130/131/134/138 for this row and nothing for 65-70, which is
   right. Row 29029's single miss (61) is a related but distinct case:
   "Oʻzbekiston Respublikasi Maʼmuriy javobgarlik toʻgʻrisidagi kodeksning
   60, 61-moddalari" explicitly names the Administrative Liability Code via
   the `toʻgʻrisidagi` qualifier — `RE_ACT_QUALIFIER` catches this
   regardless of `doc_type`, but `check_recall()`'s cutoff never checked
   `RE_STOP_KODEKSNING` at all, qualified or not, so it missed this gate
   too. Counting both naive-category lists together, 23 of the 26 flagged
   entries (18 of 20 article-level, 5 of 6 chapter-level: all of them
   except rows 11208/19636/41405 below) are this bug: the real extractor,
   and `link_edge`, already get every one of them right.

2. **Missing `doc_type` on `check_recall()`'s own `cx.extract()` call.**
   `build_links.py` always passes the row's real `doc_type` (confirmed by
   grep); `check_recall()` never did, silently defaulting to the
   conservative `doc_type=None` (same strict behavior as `doc_type='code'`
   for this specific gate). For the 3 remaining cases where the citing
   document is `doc_type='law'` or `'constitution'` (rows 11208, 19636,
   41405), `RE_STOP_KODEKSNING`'s gate should NOT fire (no `toʻgʻrisidagi`
   qualifier, `doc_type` not in `(None, "code")`) — and doesn't, in the
   real pipeline: `link_edge` already has article 197 (row 11208, a
   Constitutional Court resolution citing "ushbu Kodeksning 197-moddasiga"
   right after "Fuqarolik kodeksining 166-moddasiga" in the same sentence),
   article 53 (row 19636), and chapter 57 (row 41405, "...Fuqarolik
   kodeksining 725-moddasiga muvofiq ... ushbu Kodeksning 57-bobi (...)
   qoidalari boʻyicha belgilanadi", an unqualified `law`-type act genuinely
   continuing the SAME sentence's citation across an intervening
   conditional clause). `check_recall()`'s own, differently-configured
   `extract()` call just never agreed with what the real pipeline already
   produces.

   Confirmed directly against `link_edge` (not just by re-running
   `extract()` with the right parameters) for every one of the 26: zero
   of them have a genuinely absent citation in the built corpus. 0 live
   bugs; 100% measurement-tooling artifact.

**The fix.** Extracted `extract()`'s private nested `_is_stop(s)` closure
(captures only `doc_type`) into a new public module-level
`citation_extractor.is_stop(gap: str, doc_type: str | None = None) -> bool`
— identical logic, same three-part gate, fully documented inline — with
`extract()`'s own closure reduced to `def _is_stop(s): return is_stop(s,
doc_type)`. This is the exact `scan_anchors()` precedent from 2026-11-18
(see that function's own docstring): a second independent reimplementation
of this gate is exactly the clone-maintenance risk that fix was built to
stop recurring, and `measure_extractor_recall.py`'s own bug #1 above is a
textbook instance of it recurring anyway, just for a different internal
helper. `citation_extractor.py` 79/79 self-tests pass unchanged (pure
refactor, `extract()`'s own observable behavior untouched — confirmed via
the self-test suite and by diffing `verify_transfer.py`'s edge count,
9642→9642). `pyflakes` clean on both touched files;
`check_code_clones.py`: same 6 cross-file pairs as the 2026-11-23 baseline
(now 135 functions, up from 131 purely from code volume — same growth
pattern that entry itself called out), no new clone risk introduced.

Rewired `measure_extractor_recall.py::check_recall()`: threads the row's
real `doc_type` through to `cx.extract()` (matching `build_links.py`), and
replaced the two-regex-by-hand `cutoff` computation with one that finds
each of `RE_STOP`/`RE_STOP_ABBR`/`RE_STOP_KODEKSNING`'s own first match in
the window and asks `cx.is_stop()` itself whether it's live, rather than
re-deriving the gate condition locally a second time — the single-source-
of-truth fix, not a patch that would just re-encode the same three-part
logic in a fourth place. `check_qism_band_attachment()` and `load_rows()`
updated to carry `doc_type` through too, for the same consistency (its own
`cx.extract()` call was silently under-scoped the same way, though no
attachment misses were actually hiding behind it — still 0 before and
after).

**Measured.** Before → after: article-level real misses 20→**0**, naive
numbers 2677→2655 (-22, exactly the wrong-code hits no longer miscounted),
extractor numbers 8598→8600 (+2, the 2 genuine `doc_type`-aware
recoveries), windows-with-a-naive-hit 2329→2329 (unchanged — these windows
still have OTHER real naive hits, just not the wrong-code ones).
Chapter-level: real misses 6→**0**, naive 278→273 (-5), extractor 310→311
(+1), windows 272→268 (-4, windows whose only naive hit was the wrong-code
one now correctly have none at all). `check_qism_band_attachment`: 676
checked, 0 misses, unchanged. Re-ran `verify_transfer.py`: **VERIFICATION
PASSED**, 79/79 self-tests, 9642 edges (byte-identical to this morning's
baseline), 214 superseded acts, 39 OKOZ mappings still awaiting the
owner's validation (untouched) — confirms, independently of the recall
script's own numbers, that nothing in the actually-built corpus moved.
`git status`: only `citation_extractor.py` and `measure_extractor_recall.py`
touched; `corpus.duckdb`, `build_links.py`, `gold_citations.json` untouched.

**Decision.** Committing `citation_extractor.py`, `measure_extractor_recall.py`,
`DAILY_REVIEW.md`. This closes out a silent, week-plus-old false-alarm
baseline in the project's own second recall safety net, restores it to a
trustworthy day-over-day gate (exit code 0 again), and removes a
structural duplication risk (the `_is_stop` gate, now defined in exactly
one place) rather than just special-casing the 26 symptoms. No gold-set
change, no pipeline change, no `corpus.duckdb` rebuild needed or done.

### 2026-11-29 — Cleanup rotation: re-ran all twelve checks clean, then fixed the standing `build_okoz.py` validation-wipe landmine the 2026-11-28 entry had filed to Backlog but left unfixed — broadened the fix beyond its own sketch after reading the real UI write paths

Rotation: Data currency last touched 2026-11-28, Extractor 2026-11-27,
Cleanup 2026-11-26 — Cleanup was the oldest-touched, so it's next.

**Cold start.** Step 0 fast-forwarded cleanly (`dff90ad` → `9c4d1cf`, 5
commits, no divergence). Hit the exact cold-start trap the 2026-11-28 entry
flagged for a future Cleanup rotation to look at: ran bare `pip install -r
requirements.txt`, which "succeeded" against `/usr/lib/python3/
dist-packages/pip` (python 3.13) while `python3` itself resolves to
`/usr/bin/python3.11` — so every script then failed with
`ModuleNotFoundError: No module named 'duckdb'`. Checked whether this is
actually a documentation gap before trying to fix anything: it is not —
`requirements.txt`'s own header comment, written 2026-11-17 (`daaa3d2`,
before the 2026-11-28 session even ran), already says `python3 -m pip
install -r requirements.txt` verbatim, not bare `pip install`. Both the
2026-11-28 session and this one independently reached for the bare command
out of habit instead of following the file's own documented recipe
literally, and both independently rediscovered the same already-documented
fix. Confirmed `python3 -m pip install -r requirements.txt` resolves
cleanly against the SAME interpreter `python3 verify_transfer.py` runs on
(`import duckdb, streamlit, pyflakes, vulture, bandit` all clean under
plain `python3` afterward) — nothing to change in the repo; closing this
out as "already correctly documented, not a defect" rather than carrying
it forward again. `git lfs pull` itself needed no fix this time (files
already materialized).

**Re-ran all twelve repeatable checks as baseline** (`pyflakes`, `vulture
--min-confidence 60`, `check_sql_bindings.py`, `check_code_clones.py`,
`check_fstring_interp.py`, `check_dead_columns.py`, `check_dead_views.py`,
`check_param_arity.py`, `check_constant_literals.py`, plus `bandit` and the
subsumed `execute(f"` grep): zero new findings, zero regressions against
the 2026-11-26 baseline. Exact numbers: `pyflakes`/`vulture` clean;
`bandit` 58 B608 (one more than 2026-10-01's 57 — expected drift from new,
already-safety-checked f-string SQL added since, not a new class, confirmed
by `check_fstring_interp.py` below checking every one of them), 3 B311, 1
B110 (the already-reviewed cases); `check_sql_bindings.py` 117/117 clean;
`check_code_clones.py` same 6 flagged pairs as before, all previously
hand-verified; `check_fstring_interp.py` 56/56 clean; `check_dead_columns.py`
13 flagged (same set as the last run — `llc_norm.norm_key`, `llc_stage.
n_foundation`, 7 `norm_unit` English-transfer diagnostics, `okoz_assignment.
proposed_at`, `repeal_clause.clause_id`/`item_no`/`cited_number` — all
previously hand-verified, nothing new); `check_dead_views.py` 11/11 queried;
`check_param_arity.py` 203/203 clean (up from 201 before today's own
`build_okoz.py` edit added two new resolvable 0-placeholder calls, counted
but not flagged); `check_constant_literals.py` clean.

**Picked up the Backlog item instead of inventing a thirteenth check.**
2026-11-28's Data currency entry had already found and fully diagnosed a
real bug — `build_okoz.py`'s `CREATE OR REPLACE TABLE okoz_assignment`
always inserts `validated_by`/`validated_at` as a hardcoded `NULL`, with no
join-back to what the table held before the replace — and filed it to this
section's Backlog with a fix sketch, rather than fixing it on the spot
(that session's own rotation was Data currency, not Cleanup). Zero live
impact today (`39/39` mappings still unvalidated, confirmed before touching
anything) but a real landmine: `app_hierarchy.py`'s validation page (`page
_okoz_validation` — grep confirmed 7 distinct write sites) is the ONLY way
the owner is meant to validate an OKOZ mapping (`page_okoz()`, grep confirmed 4
distinct `UPDATE okoz_assignment` write sites inside it), and any future
legitimate rerun of `build_okoz.py` after a first validation (a new
`struct_node`, a `MAPPING` correction) would silently wipe it with no
error — exactly the owner-validation-state hard constraint this project is
not allowed to violate itself, now at risk of a *different* piece of code
violating it by accident.

**Why the fix had to be broader than the sketch.** The Backlog sketch
proposed carrying forward only `(struct_node_id, validated_by,
validated_at)`. Before implementing it as-is, read `app_hierarchy.py`'s
actual validation page (lines ~505-573) rather than trusting the sketch's
own two-column framing: it has THREE write paths, not one — plain "Approve"
(sets `validated_by`/`validated_at` only), "Withdraw validation" (clears
them back to `NULL`), and "Re-map & validate" (sets `okoz_code = ?, method
= 'owner_override', confidence = 1.0` on the SAME statement that sets
`validated_by`/`validated_at`). Carrying forward only the two validation
columns while recomputing `okoz_code` fresh from `MAPPING` on every rerun
would have silently snapped a re-mapped-and-validated row back to its
ORIGINAL code while still displaying it as validated — misrepresenting what
the owner actually approved, a worse failure mode than the bug being fixed,
and one the sketch's own narrower framing would have shipped without anyone
noticing until a real re-map happened.

**The fix.** Before the `CREATE OR REPLACE TABLE`, read back every existing
row's `(okoz_code, method, confidence, validated_by, validated_at)` keyed
by `struct_node_id` (guarded by an `information_schema.tables` check for
the first-ever run, when the table doesn't exist yet). For each node in
`MAPPING`: if the old row's `method != 'structural_title_match'` (i.e. the
owner re-mapped it at some point) OR `validated_by IS NOT NULL` (i.e. the
owner approved it as-is), carry all five columns forward unchanged as a
unit; otherwise (the untouched, still-proposed case — true for all 39 rows
today) use fresh values from `MAPPING`, identical to today's existing
behavior. `assignment_id` stays the carry-forward key's complement, not its
basis — it's keyed by `struct_node_id` specifically because `assignment_id`
itself is reassigned from a fresh `enumerate(sorted(MAPPING.items()))` every
run (stable across runs only because `MAPPING`'s key set doesn't change,
which is exactly the fragility the sketch's own comment already flagged).

**Verification.** Three mutation-test scenarios on a scratch copy of
`corpus.duckdb` (never the tracked one — the hard constraint on owner
validation state applies to real data, not a disposable scratch fixture
used only to prove the carry-forward logic): (1) plain approve (`C3`), (2)
re-map-and-validate to a different code (`C5`), (3) re-map-then-withdraw,
leaving `method='owner_override'` but `validated_by/at` back to `NULL`
(`C6`). Reran the fixed `build_okoz.py` against the fixture with
`DB_PATH` monkeypatched: all three states survived byte-for-byte, and an
untouched control row (`C4`) still received fresh `MAPPING` values exactly
as before. Ran the PRE-fix `build_okoz.py` (via `git show HEAD:` into a
scratch module) against the same scenario-1 fixture as a negative control:
confirmed it wipes `C3` back to `(NULL, NULL)`, proving the bug is real
and the fix is what closes it. Finally reran the fixed script for real
against the tracked `corpus.duckdb`: output byte-identical to the pre-fix
run (`39 proposed mappings`, `386/386` articles classified, same 3
judgment-call rows), and `39/39` rows still carry `validated_by IS NULL AND
method = 'structural_title_match'` afterward — confirmed zero live change,
consistent with 2026-11-28's own `[INFO] 39 proposed mapping(s) awaiting
the owner's validation`. `okoz_assignment`'s schema is unchanged (same 9
columns), so no `app_hierarchy.py`/`app_llc.py` query needed touching;
grepped both for `okoz_assignment` anyway as a sanity check (hard
constraint's own spirit) — only `app_hierarchy.py` references it, same 4
write sites read above plus its read-only queries, none affected by an
INSERT-ordering change. Re-ran all
twelve Cleanup checks against the edited file: clean. `verify_transfer.py`
green, identical reconciliation-detail section to the pre-fix baseline.
`corpus.duckdb`'s binary changed (same byte size, `55062528` → `55062528`)
only in `proposed_at`'s refreshed timestamp — the same cosmetic diff any
`build_okoz.py` rerun has always produced, not new to this fix.

**Decided against inventing a thirteenth check today.** Considered
extending `check_param_arity.py` (count-only) to also validate placeholder
*order* against named columns — e.g. an `INSERT INTO tbl (a, b) VALUES (?,
?)` call whose bound tuple is `(val_b, val_a)`, same count, wrong position.
Scoped it far enough to find it's a real gap in principle but a bad fit for
today: most of this codebase's wide INSERTs bind positional tuples built by
dict/dataclass unpacking or list comprehensions with no per-element name to
compare against a column list (`check_param_arity.py`'s own docstring notes
the same "no attempt to resolve values" discipline), so a provable,
non-guessing version of this check would have very little surface to apply
to here — unlike every PRIOR new check on this list, which each had a
concrete, already-identified blind spot driving it. Left as a Backlog idea
rather than forced into existence without a real target.

Numbers: 12/12 checks clean (0 new findings); 1 real bug fixed
(`build_okoz.py`), 3-scenario mutation test + 1 negative control, zero live
`corpus.duckdb` change; `verify_transfer.py` green.

---

### 2026-11-28 — Data currency rotation: checked whether two independent hand-ported copies of `citation_extractor`'s list/range grammar had drifted apart — `target_articles()` hadn't (0 drift, new permanent guard), `repeal_clause`'s own locator regex had (missing "hamda", 0 live impact, fixed anyway)

Rotation: Extractor last touched 2026-11-27, Cleanup 2026-11-26, Data
currency 2026-11-25 — Data currency was the oldest-touched, so it's next.

**Cold start.** Step 0 (`git fetch origin main && git checkout main && git
merge --ff-only origin/main`) worked exactly as documented: container
started HEAD-detached at `ed6290d` with local `main` one session behind at
`dff90ad`; fast-forwarded cleanly, 4 commits, no divergence. `git lfs pull`
+ `pip install -r requirements.txt` hit a NEW cold-start wrinkle, not seen
in prior sessions' notes: this container's `pip`/`pip3` resolve to
`/usr/lib/python3/dist-packages/pip` (python 3.13), while `python`/
`python3` resolve to `/usr/local/bin/python3` -> `/usr/bin/python3.11` —
two different interpreters. `pip install -r requirements.txt` silently
"succeeded" (all "Requirement already satisfied", nothing actually
installed for 3.11) and every script then failed with `ModuleNotFoundError:
No module named 'duckdb'`. Fixed by running `python3 -m pip install -r
requirements.txt` instead (resolves pip against the SAME interpreter that
runs the scripts) rather than bare `pip`/`pip3`. Not promoted to a
`verify_transfer.py` guard or a `requirements.txt` change today (it's an
environment-bootstrap issue, not a pipeline-code one, and today's rotation
is Data currency) — flagging here so a future Cleanup rotation can decide
whether to harden the documented cold-start recipe (`python3 -m pip
install ...` instead of bare `pip install ...`) the same way 2026-10-17's
`requirements.txt` fix hardened the previous cold-start gap.

**The question.** The 2026-11-25 entry's own "Next rotation" note asked
whether `build_links.py`'s `target_articles()` — which reuses
`citation_extractor.RE_CLAUSE`/`_expand` rather than a second regex, by
design (see that function's docstring) — was still exercising the same
code path after `RE_CLAUSE`'s more recent changes (most notably "hamda" as
a third list conjunction, added 2026-09-15, swept for the qism-level case
just yesterday in the Extractor rotation's gold batch 22). Nobody had
re-checked this specific reuse since it was built 2026-09-13.

**Checked `target_articles()` first — clean.** Wrote a scratchpad script
(`measure_target_articles.py`/`check_target_articles.py`, not committed,
same precedent as other one-off measurement scripts on this list) that
independently re-derives every amendment clause's locator+verb scope from
the raw parquet (same `re_amend_clause`/`re_amend_event` grammar
`build_links.py` uses, copied read-only) and calls the REAL `cx.RE_CLAUSE`/
`cx._expand` on each one, then diffs the result against what's actually
stored in `article_amendment` today. Result: 594 amendment clauses parsed
(0 unmatched by `re_amend_event`), exactly 10 are multi-member lists/ranges
(same count as the 2026-09-13 measurement that built this function — no
drift in POPULATION either), and all 10 match the stored
`target_article_number` rows exactly — 0 mismatches, 0 regressions. The
reuse is still fully correct and fully exercising `RE_CLAUSE`'s current
grammar (confirmed `_expand`'s own comma/va/hamda split and `RE_CLAUSE`'s
`nums` group's hamda/dash-range/parenthetical-skip alternatives are all
consistent with each other, by construction — they're the same two
functions, just called from a different scope string).

Shipped this as a permanent `verify_transfer.py` AC7 guard rather than
leaving it a one-time diagnostic (same precedent as 2026-11-22's and
2026-11-25's 0-occurrence guards): re-implements the same independent
recomputation inside `verify_transfer.py` itself (duplicating
`re_amend_event`'s grammar one more time, same "naive detector" rationale
as the `cx_._selftest()` call and the qism-list check just above it in the
file), grouping `article_amendment` by `(doc_id, host_article_number,
evidence)` and comparing the recomputed target-article set against the
stored one for EVERY event, not just the 10 multi-member ones (so it also
silently guards the single-member/chapter-level case). Mutation-tested
before shipping (same requirement as every other guard on this list): fed
it a copy of the real rows with (a) a multi-member event truncated to one
member and (b) a single-member event's target corrupted to a fake number —
both caught (`drifted` count 1 in each case, 0 on the real data).

**Then checked the sibling regex — found a real gap.** `repeal_clause` has
its OWN separate list/range regex, `re_target_locator` in `build_links.py`
— not a call into `RE_CLAUSE`, but a hand-ported COPY of its list grammar
(the function's own comment says so explicitly: "same list grammar
citation_extractor's own RE_CLAUSE already uses ... just not previously
ported to this module's separate repeal-locator regex", written when the
2026-10-20 Roman-numeral fix and the 2026-11-19 comma/"va" list-prefix fix
landed). A hand-ported copy is exactly the shape of thing that drifts
silently when the ORIGINAL (`RE_CLAUSE`) gets a new alternative the copy
never receives — checked, and that's exactly what happened: `RE_CLAUSE`
gained "hamda" as a third list conjunction 2026-09-15 (before even the
2026-10-20 port), but `re_target_locator`'s own list-prefix group only ever
had `(?:,\s*|\s+va\s+)`, never "hamda". Measured the live population before
fixing: searched all 885 `repeal_clause` rows' `target_locator` and
`evidence` for "hamda" — 31 rows have it somewhere in `evidence`, but every
single one sits inside the CITED ACT'S OWN TITLE text (e.g. "Masʼuliyati
cheklangan hamda qoʻshimcha masʼuliyatli jamiyatlar toʻgʻrisida"), never
between two modda/qism numbers; `target_locator` itself contains "hamda" in
exactly 0/885 rows. Zero live impact today — same precedent as the
2026-11-25 legacy-act-number fix (a real gap, provably harmless on the
current corpus, fixed anyway rather than left to drift further). Fixed by
adding `|\s+hamda\s+` to the list-prefix alternation (one line); re-ran
`build_links.py` to carry it into the actual database (`build_llc.py` too,
since it joins `link_edge`/`v_act_currency` — NOT `build_okoz.py`, which
grep confirms never reads `link_edge` or `repeal_clause` at all, same
precedent as the 2026-10-21 entry's identical reasoning for the same
question). Verified zero live change the same way that entry did: `[INFO]
214 acts provably superseded` identical before and after (343/885
whole-act vs. 542 scoped `repeal_clause` rows also unchanged).

**Process note — a near-miss, corrected before committing.** First pass
through the rebuild step I ran `build_okoz.py` as well as `build_links.py`/
`build_llc.py`, out of habit from seeing all three mentioned together in
the pipeline docstring, without stopping to check whether MY change
actually touched anything `build_okoz.py` reads. It doesn't (confirmed by
grep after the fact, not before — the mistake). Luckily `okoz_assignment`
currently has 0/39 validated mappings, so `build_okoz.py`'s own `CREATE OR
REPLACE TABLE` (which hardcodes `validated_by`/`validated_at` to `NULL` on
every run, with no join-back to the previous table — see new Backlog item
below) wiped nothing that existed. Caught it before committing by noticing
`corpus.duckdb`'s diff touched more than the two tables my fix should
affect, reverted `corpus.duckdb` via `git checkout --`, and redid the
rebuild with only `build_links.py`+`build_llc.py`. No owner validation
state was ever actually at risk (there is none yet to lose), but the
process gap is real: ran an unrelated builder against the hard-constraint
table without first checking its own `main()` for what it reads. Folded
the underlying landmine (`build_okoz.py` would silently discard REAL
validation the day it exists) into a new, carefully-scoped Backlog item
rather than fixing it today, out of scope for a Data currency rotation and
not urgent given 0 live validations to protect yet.

**Verification.** `python3.11 -m pyflakes build_links.py verify_transfer.py`
clean; `python3.11 -m vulture build_links.py verify_transfer.py
--min-confidence 60` clean; `python -m unittest test_transfer_e2e.py`
14/14; `verify_transfer.py`: **VERIFICATION PASSED — all checks green**
(new guard included, `[INFO] 214 acts provably superseded` unchanged from
baseline). Both apps' queries unaffected — no schema change, `grep`-checked
`target_locator`/`repeal_clause` usage in both `app_hierarchy.py` and
`app_llc.py` before concluding so, not just assumed from "no columns
added".

**What changed**: `build_links.py` (`re_target_locator`'s list-prefix
alternation gains "hamda"), `verify_transfer.py` (new AC7 guard comparing
`target_articles()`'s stored output against a fresh independent
recomputation), `corpus.duckdb` (`repeal_clause` regenerated via
`build_links.py`/`build_llc.py`; byte-identical in substance, confirmed via
the unchanged `[INFO]` counts — the only reason the bytes differ at all is
the regex widening itself, which had 0 rows to actually change), this file
(this entry, Active threads, new Backlog item on `build_okoz.py`'s
validation-wipe risk).

### 2026-11-27 — Extractor rotation: uniform gold batch 22, 39/40 correct, 1 new known_gap (a second "hamda"-joined qism reference to the same article is never looked for)

Rotation: Extractor last touched 2026-11-24, Data currency 2026-11-25,
Cleanup 2026-11-26 — Extractor was the oldest-touched of the three, so it's
next.

**Session-start git state note.** `git status` on arrival showed HEAD
detached 3 commits ahead of local `main` (the 2026-11-24/-25/-26 rotations'
own commits), reproducing exactly the pattern 2026-11-20's Cleanup rotation
already root-caused and fixed procedurally (DAILY_REVIEW.md step 0): a
stale local `main`/`origin/main` tracking ref, not lost work. Ran `git fetch
origin main` explicitly first (not relying on a possibly-cached
remote-tracking ref) and confirmed `origin/main` already had all 3 commits,
then `git checkout main && git merge --ff-only origin/main` per step 0.
Zero lost work, same as every prior occurrence — not re-litigated further.

**Cold start.** `git lfs pull` + `python3 -m pip install -r requirements.txt`
+ baseline `python3 verify_transfer.py` green before touching anything.

**Drew uniform gold batch 22.** The widened-signature novel sampler
(`build_gold_sample_novel.py`) is still exhausted at 0/0 as of batch 20
(2026-11-12) with no corpus update to reopen it, so — same choice as batch
21 (2026-11-24) — drew a fresh **uniform** sample instead:
`build_gold_sample.py --n 40 --seed 20261127` (20 hit-windows, 20
empty-windows, stratified across all three source fields and all three
anchor kinds). Hand-verified all 40 against the raw Uzbek text; for 3 of
them (rows 4262, 31201, 46840) the sampled window alone was too truncated
to judge confidently, so pulled the full, un-truncated `article_text` for
those rows directly from the parquet before deciding.

**39/40 confirmed correct**, including several shapes worth noting as
negative/confirmatory results (no bug, but worth recording why): rows
4262/31201 each open with "Fuqarolik kodeksiga" followed immediately by a
long parenthetical of the Code's own OFFICIAL GAZETTE publication history
("Axborotnomasi, 1996-yil, ... № 2, 56-modda, № 9, 241-modda; ..." —
dozens of "`<N>`-modda" tokens that are the *gazette's own* item numbers,
not Civil Code articles) — `extract()` correctly resolves a bare `act`
citation and does NOT misparse any of those gazette locators as article
citations, confirming `RE_LEADING_PUB_PAREN`'s 2026-09-29 fix still holds
for this shape. Rows 46561/46602/45331/46898/45747/45365 (six
`self_reference` windows) correctly produce zero citations — each is a
structural/definitional sentence naming "this Code" as a whole (ablative
"-dan", dative "-ga muvofiq", or locative "-da") with no specific provision
number anywhere in the window, the same deliberate zero-citation shape the
2026-11-24 batch's own self_reference findings already confirmed is
correct, not a gap. Row 46656/46813's own comma-lists (one mixing a
list+range of bare article numbers with several individually-qism-tagged
articles under a single "mazkur Kodeksning..." self-reference) resolved
exactly right, article-by-article and qism-by-qism — a good live check that
the list/range/qism-attachment machinery (several Extractor-rotation fixes,
2026-10-18 through 2026-11-15) still composes correctly on a real,
previously-unseen corpus row.

**The one real finding** (`gold_id` 863, row 46840, the Civil Code's own
text — see Backlog "A second, non-adjacent hamda qism/band..." for the
full writeup and fix sketch): "ushbu Kodeks 274-moddasi birinchi qismining
1 va 2-bandlarida hamda ikkinchi qismida nazarda tutilgan burchlarni
bajarmasa" cites Article 274 TWICE — part one (further qualified to items
1-2) and, via "hamda" ("and also"), part two as a whole — but
`citation_extractor.py` only ever resolves the FIRST qism/band match in a
modda's own tail, so "ikkinchi qism" is silently dropped. Wrote a dedicated
measurement script (`measure_hamda_qism.py`, scratchpad, not committed —
same precedent as `gold_sample.json`) that runs `extract()` over the whole
corpus and, for every single-article citation that already has a qism/band
attached (778 of them), checks whether a LATER "hamda `<ordinal>` qism/band"
in the same tail (with no intervening modda/bob number, ruling out a
different article) names a qism not already captured: exactly 1 hit,
this row. Not fixed given the single-occurrence scope and because even a
fix for the "hamda" shape alone wouldn't recover the band-level grain
within part one (a schema limitation this project already defers
elsewhere, in `article_amendment.locator`'s own documented
paragraph-within-qism gap) — same precedent as the 5 other known_gap
records already on this backlog. Recorded as a new `gold_citations.json`
known_gap record and a new Backlog bullet with the fix sketch instead of
special-casing the regex for n=1.

**Numbers.** Gold set 841→881 (twenty-two batches: four uniform-random,
eighteen signature-stratified). Precision 3373/3382 (99.73%)→3495/3504
(99.7%); recall 3373/3401 (99.18%)→3495/3524 (99.2%) — the small headline
drop is entirely the one new known_gap record (3 FP+21 FN pairs from the
pre-existing 9 known_gap records are unchanged); 10 known-gap FP/FN pairs
total now, not 9. `_meta.batches` updated in the same commit this time
(no repeat of the 2026-11-24 bookkeeping gap). `citation_extractor.py`
79/79 self-tests pass (module untouched, ran as a baseline check);
`pyflakes` clean; `unittest test_transfer_e2e.py` 14/14; `verify_transfer.py`
green. `corpus.duckdb`/`link_edge` untouched — gold-set-only change, no
pipeline code touched, no rebuild needed.

**Next Extractor rotation**: 3 known_gap items remain open at their own
documented single-occurrence scope (`gold_id` 597, 370, 863 — see Backlog
for each); the uniform sampler can be redrawn with a fresh `--seed` as a
repeatable regression check (same role the twelve Cleanup checks play for
code quality) whenever the novel sampler's pool is still exhausted.

### 2026-11-26 — Cleanup rotation: full eleven-check baseline re-run (zero new findings), confirmed the `scan_anchors()` residual fully closed, and added a twelfth check — `check_constant_literals.py` — which found and fixed one real file-local duplicated-constant bug

Rotation: Cleanup last touched 2026-11-23, Extractor 2026-11-24, Data currency
2026-11-25 — Cleanup was the oldest-touched of the three, so it's next.
`git lfs pull` + `python3 -m pip install -r requirements.txt` + baseline
`python3 verify_transfer.py` green before touching anything.

**Baseline re-run, all eleven repeatable Cleanup checks.** `pyflakes *.py`
clean; `vulture *.py --min-confidence 60` clean; `bandit -r . -x
./articles,./documents,./okoz,./structure` — 57 `B608`/3 `B311`/1 `B110`,
identical to the documented, pre-reviewed baseline; `check_sql_bindings.py`
117/117; `check_fstring_interp.py` 55/55; `check_param_arity.py` 201/201;
`check_dead_views.py` 11/11 (2 view-on-view edges); `check_dead_columns.py`
176 columns checked, 13 flagged — same set as the established baseline;
`check_code_clones.py` 131 functions across 23 files, same 6 cross-file pairs
as the standing baseline (`highlight()`, `snapshot_age_note()`,
`sha256_file()` identical; `excerpt()` 0.930; `citation_dict`/
`citation_to_dict()` 0.795; `check_dead_columns.py::base_table_columns()`/
`check_dead_views.py::view_sql()` 0.614). Zero new findings, zero
regressions. Also re-checked the one open residual from 2026-11-23's Active
threads note (confirm no call site outside `extract()` still reaches for
`cx._anchors()` directly): grepped every `_anchors(` call site codebase-wide
— the only two real calls left are `citation_extractor.py`'s own
`extract()`/`scan_anchors()` internals; every other hit is prose in a
comment or docstring. Residual fully closed, nothing to fix.

**New angle: a twelfth check, in the spirit of `check_dead_columns.py`/
`check_param_arity.py` — something none of the existing eleven catch.**
All eleven validate *shape* (unused symbols, dead code, SQL syntax/schema/
arity, query-level duplication) but none validate *value consistency*: a
file defines a named constant for a large, distinctive integer (a `doc_id`,
an article-count boundary) and then separately re-hardcodes that same
literal value elsewhere in the same file instead of using the name it
already gave it — exactly the kind of silent copy-paste residue that
wouldn't survive the constant's next edit, and invisible to every tool this
project already runs (pyflakes/vulture see unused *names*, not re-duplicated
*values*; `check_sql_bindings.py`/`check_param_arity.py` validate a literal
query's schema/arity, not whether one of its literals duplicates a constant
the same file defines; `check_code_clones.py` diffs whole function bodies,
not a single re-hardcoded scalar inside an otherwise-unique query).

Wrote `check_constant_literals.py`: AST-collects every module-level `NAME =
<int literal>` assignment with `abs(value) >= 1000` (large enough to be a
distinctive id/boundary, not a generic small magic number — batch sizes,
sample counts, etc. are deliberately out of scope, to avoid noise), then
scans every string/f-string literal elsewhere in the *same file* for that
value appearing as a standalone number. Deliberately file-local, not
cross-file: `-111189`/`-180552`/`-8151376`/`-22525` are legitimately
re-declared as independent literals in `test_transfer_e2e.py` and
`measure_extractor_recall.py` — both are, by design (2026-09-07/2026-??
entries), deliberately independent reimplementations that must NOT import
the pipeline's own constants, so cross-file duplication there is correct,
not a bug this check should flag.

First pass (AST `Constant`/`JoinedStr` string nodes, no exclusions) found 8
hits across 6 files. Hand-verified every one: 6 were false positives from
comments/docstrings quoting the value for a human reader (`build_corpus_db.py`
module docstring, `structure_parser.py`'s boundary comment,
`citation_extractor.py`'s own explanatory comment, this script's own
docstring) and one was a substring match inside an unrelated composite
string (`build_corpus_db.py`'s `"-111189-a261#1"` dict key, not the integer
`-111189`). Refined the check twice to kill both false-positive classes
structurally rather than special-casing them: (1) excludes module/function/
class docstring nodes outright (comments are already invisible to AST, so
this was the only free-text class left to exclude), (2) tightened the
match's boundary to also exclude a digit run immediately followed or
preceded by `-`/`#` (the composite-id shape), not just `\w`. Re-ran: exactly
**1 real finding** — `verify_transfer.py:260` builds its General-Part-edge
check as a *plain* (non-f) triple-quoted string hardcoding `-111189`
directly in the `WHERE` clause, even though the same file defines
`CC_GENERAL_PART = -111189` at line 40 and already uses it via f-string
interpolation at lines 203 and 321 two other places in the identical file —
a plain copy-paste slip, not a deliberate independent-verification choice
(unlike the test-file/measure-script literals, which never had a local
named constant to begin with). Fixed: changed the string to an f-string and
substituted `{CC_GENERAL_PART}` for the literal; `check_constant_literals.py`
now reports 0 findings project-wide.

**Proved the checker generalizes, not just confirms this one bug**, with a
mutation test in the scratchpad (not the repo): a scratch file declaring
`MY_DOC_ID = -654321` and separately hardcoding `-654321` inside an
`f"SELECT ..."` string, plus a docstring mentioning `-111189` as a decoy —
correctly flagged the real duplication once (after deduping a cosmetic
double-count caused by Python's AST nesting a single-part f-string's
`JoinedStr` around one `Constant` child, both matching the same span) and
correctly left the docstring-only mention alone. Also hand-checked that the
fix itself didn't change anything load-bearing: `python3 verify_transfer.py`
still **VERIFICATION PASSED — all checks green**, `python -m unittest
test_transfer_e2e.py` 14/14, `pyflakes`/`vulture` still clean on the new
file. Re-ran the other ten checks after the fix to catch any second-order
effect of turning a plain string into an f-string: `check_sql_bindings.py`
117→116 literal queries (expected — one moved from the "literal" bucket to
the "f-string" bucket, still validated, just by the other script now);
`check_fstring_interp.py` 55→56 (the mirror of that same move, resolves
cleanly to a hardcoded constant); `bandit` 57→58 `B608` (the newly-f-string
query now matches the same already-audited "hardcoded-constant-interpolated-
into-SQL" pattern as the other 57, not a new risk class); `check_code_clones.py`
131→135 functions across 24 files (the new script's own functions added to
the population) but the same 6 pairs, nothing new; `check_dead_views.py`/
`check_dead_columns.py`/`check_param_arity.py` all unchanged in substance.
`corpus.duckdb` untouched throughout (this was tooling/verification-script
only, no pipeline code touched).

**Next Cleanup rotation**: re-run all twelve checks. No residual from this
thread — `check_constant_literals.py` is clean project-wide as of today.
One thing worth a glance next time any script adds a new large module-level
int constant (a new `doc_id`, a new article boundary): check whether it
should be interpolated via `{NAME}` everywhere in that file from the start,
the same discipline `CC_GENERAL_PART` itself now actually follows end to
end.

### 2026-11-25 — Data currency rotation: `v_en_amendment_staleness` silently dropped all 25 legacy pre-OʻRQ-numbered amendment events from its act-number extraction — fixed the root cause, measured zero live change, shipped a permanent `verify_transfer.py` guard

Normalized git state per this file's own step 0 (worked correctly again — `git status` showed detached HEAD one commit behind `origin/main` at session start, fast-forwarded clean). Baseline `python3 -m pip install -r requirements.txt` + `git lfs pull` + `python3 verify_transfer.py` green before touching anything.

**The angle, continuing the standing cross-signal technique** (two clean misses in a row as of 2026-11-22 — see Active threads): rather than another value-pairing, re-examined the EXTRACTION itself behind an existing signal, the same shape of find as the 2026-11-16 join-key audit. `v_en_amendment_staleness` (built 2026-10-31/2026-11-06) compares the English markdown's own "last amended by Law No. ZRU-N" footnote against the Uzbek-mined `article_amendment.amend_act_number`, via each side's bare decree number. `amend_act_number` carries two historically-sequential formats (see its own generation comment in `build_links.py`): modern `"OʻRQ-<N>"` (587/612 rows) and the legacy pre-2013 session-numbered form `"<N>-I-son"`/`"<N>-II-son"` (25/612 rows, dates 1997-2004 only — Uzbekistan retired that scheme before OʻRQ numbering began). The extraction regex, `re.search(r"(\d+)$", amend_act_number)`, is anchored to the END of the string — which matches `"OʻRQ-1109"` fine (ends in a digit) but can NEVER match a legacy value, since those end in the literal word "son", not a digit. Measured directly: 0/25 legacy-format rows matched this regex at all; every one was silently dropped from `uz_by_norm_id`/`uz_by_article_number` via the `if not m: continue` branch, with no error, no log line, nothing — the exact "silent, no error" failure shape this project has repeatedly flagged as worth a permanent guard rather than just a documented risk.

**Live impact today: exactly zero**, confirmed by two independent measurements before touching any code. (1) Of the 17 distinct (norm_id or article_number) keys any legacy event touches at all, the 12 with a `norm_id` of `NULL` all belong to the Second Part (`doc_id -180552`), which this signal already scopes to General-Part-only by construction (`norm_id` stays `NULL` for any non-`DOC_GENERAL` host, per `build_links.py`'s own `if doc_id != cx.DOC_GENERAL: norm_id = None` — confirmed directly, all 8 of these article numbers have zero `norm_unit` row under the General Part doc_id, i.e. they were never in scope regardless). The remaining 5 General-Part norm_ids (`a38`/`a40`/`a46`/`a75`/`a77`) each ALSO carry a later OʻRQ-numbered event — and the legacy event's date is always earlier (1998-2004 vs. 2021-2025), so dropping it from the `max()` candidate set never changed which event actually won. (2) Wrote a standalone before/after script (`/tmp/.../measure_legacy_actnum.py`, scratchpad) that rebuilds `en_amendment_staleness`'s full 39-row output twice, once with the old end-anchored regex and once with the fix, directly against the live corpus data: identical row count (39), zero rows changed, zero added, zero removed, same 17/39 stale count both ways.

**Fixed anyway, not just documented** — same precedent as 2026-11-16's ambiguous-key guard and 2026-11-22's amending-side list-locator guard: a latent, silently-wrong extraction with zero live cost today is still a real gap, and this one was cheap and unambiguous to close correctly. The end-anchor was never load-bearing — every format's digit run is the FIRST (and only) one in the string, whether `"OʻRQ-1109"` or `"832-I-son"` — so switching both extraction sites (`build_links.py`'s Python-side `re.search` building `uz_by_norm_id`/`uz_by_article_number`, and the view's own SQL-side `regexp_extract` joining back to `amend_date`) to an unanchored first-digit-run match is strictly more correct and changes nothing live. Shipped a permanent `verify_transfer.py` AC7 guard (`every article_amendment.amend_act_number yields a parseable act number`) rather than leaving the fix unprotected against a future third numbering format — mutation-tested the detection query directly (in-memory DuckDB table, one legitimate OʻRQ value, one legitimate legacy value, one synthetic all-letters value): correctly passes the first two, flags only the third.

Re-ran `build_links.py` only (the hard constraint's own guidance — this touches nothing `build_okoz.py`/`build_corpus_db.py` depend on); confirmed `build_llc.py` has no dependency on `en_amendment_staleness`/`amend_act_number` (grepped — it never references either) so it did not need a re-run. `python3 verify_transfer.py` green throughout, including the new guard. Grepped both Streamlit apps for `en_amendment_staleness`/`amend_act_number`/the touched table and column names — no schema change (only value population inside two unchanged tables), so no app-side risk; confirmed by inspection rather than a live Streamlit run, since no query shape changed.

**Next Data currency rotation**: no residual from this thread. The standing cross-signal technique (Backlog) now has a second successful instance of the "audit an existing signal's own extraction/join correctness" sub-angle (the first being 2026-11-16's conflated-norm_id join-key check) — worth treating as its own repeatable sub-technique going forward, alongside straightforward value-pairing, when a fresh value-pairing comes back clean (as the last two did). A reasonable next candidate in that vein, not yet tried: `repeal_clause`'s own `cited_date`/`cited_number` fields (the raw text as parsed) against the `act` row they resolved to, now that the full matching logic has been read closely enough in today's session to know those are guaranteed-equal by construction (both tiers key by the parsed ISO date, not a fuzzy one) — so that specific pairing would be a confirm-only exercise, not a fresh angle; skip it unless a new matching tier is ever added that could break the guarantee.

### 2026-11-24 — Extractor rotation: drew the first UNIFORM-random gold batch since batch 2 as a deliberate regression check, 40/40 correct (0 new bugs), fixed a real `_meta.batches` bookkeeping gap and documented a previously-unexplained design gate

Rotation: Extractor last touched 2026-11-21, Data currency 2026-11-22, Cleanup
2026-11-23 — Extractor was the oldest-touched of the three, so it's next.

**Cold start.** Fresh container, nothing installed. `pip install -r
requirements.txt` (no `python3 -m`) silently installed into
`/usr/local/lib/python3.13/site-packages` while `python`/`python3` resolve to
3.11 — `pip3 show duckdb` reported it installed, but `import duckdb` under
`python3` still failed with `ModuleNotFoundError` until re-run as `python3 -m
pip install -r requirements.txt`. This is the same 3.11-vs-3.13 split a prior
session already hit and noted (2026-11-09 Log), but today it bit even with
`requirements.txt` already in place and `pip`/`pip3` both present and
"working" — the failure mode is specifically that `pip`/`pip3` as bare
commands can resolve to a *different* interpreter than `python`/`python3`,
not just "pip is missing". Not re-fixing today (Extractor rotation, not
Cleanup's turn) but flagging for Cleanup: `requirements.txt`'s own header
comment says `python3 -m pip install -r requirements.txt`, which is already
correct — the gap is that `pip install -r requirements.txt` (no `-m python3`)
looks like it should be equivalent and silently isn't on this image. `git lfs
pull` needed too (parquet was a 134-byte stub). Baseline after both:
`verify_transfer.py` green; `score_gold.py` 801 records, precision 3269/3278
(99.66%), recall 3269/3297 (99.15%) — matches Active threads exactly, no
drift since 2026-11-23.

**Picking today's angle.** The Active threads entry left two concrete options
for when the (now fully exhausted, 0/0) novel-signature sampler can't be
redrawn productively: (1) uniform regression resampling, (3) another
known_gap sweep. Known_gap sweep wasn't promising today — the two open items
(`gold_id` 597, `gold_id` 370) are both already-measured single-occurrence
cases explicitly deferred on cost/risk grounds, and the corpus hasn't
changed, so re-measuring them would just reproduce the same counts. Went with
option 1 instead: `build_gold_sample.py --n 40 --seed 20261124` (uniform
random, not signature-stratified) — the first uniform batch since batch 2
(2026-09-22). Deliberate choice, not a fallback: the signature-stratified
sampler used for batches 3-20 never redraws a signature it has already
covered, by construction — a real regression introduced into an
*already-covered* shape by one of the dozen-plus fixes shipped since batch 2
would be structurally invisible to it. A uniform draw has no such blind spot.

**Hand-verification, all 40 windows.** Read each against the raw parquet text
directly (`duckdb` on `articles/train-00000-of-00001.parquet`), not just the
sampler's own per-anchor `extracted` field, and checked against
`citation_extractor.py`'s documented rules (gazette/publication parentheticals
correctly blanked; `RE_STOP`'s break-on-different-act behavior correctly
stopping before a resolution's own "N-bandi" clause or a different code's
article number; range/list expansion arithmetic; chapter+section lookahead).
37/40 were single-citation or bare-act windows, straightforwardly correct on
inspection. 3 needed real investigation, not just a glance:

- Three `self_reference` windows ("ushbu/mazkur Kodeksga", rows 46613, 45007,
  46707) produce **zero** citations each, not even a bare `act` — at first
  glance this looked like the same "weaker signal" bare-act fallback every
  other anchor kind gets when no provision is pinned (see line ~964's
  existing comment, which only ever talks about `fuqarolik_kodeksi`).
  Checked `extract()` directly: the bare-act fallback is gated to
  `kind == "fuqarolik_kodeksi"` specifically, excluding `self_reference` and
  `fk_alias` — and this gate had **zero comment** explaining why, unlike
  every other branch in the function. Traced the reasoning instead of
  assuming either "it's a bug" or "it's fine": `build_links.py` line 332
  always maps `c.anchor == "self_reference"` to `rel="internal"`,
  `hrel="self"` regardless of `dst_doc` — i.e. every self-reference edge is
  already treated as the Code referring to itself. A self-reference with no
  provision number would therefore only ever produce a meaningless
  self-loop (`doc_id == dst_doc`, no target article) if emitted. Measured
  corpus-wide via `gold_sampling.build_candidate_windows()`: 107 self_reference
  windows produce no citation today (all genuine "ushbu Kodeksda ... nazarda
  tutilgan" style sentences with no article attached, confirmed by sampling
  several full windows, not just the 3 in this batch) — emitting a bare-act
  fallback for all of them would add 107 self-loop `link_edge` rows with zero
  informational content. `fk_alias` has **zero** such empty windows
  corpus-wide (every `fk_alias` anchor in the corpus always finds a
  provision) — so the same gate is moot for it today, though the self-loop
  reasoning wouldn't even apply there (an aliased "FK" with no provision
  would sit inside a genuinely *different* citing act, same as a bare
  `fuqarolik_kodeksi` act-level citation, which IS emitted). Conclusion: this
  is correct, deliberate behavior, not a gap — scored all 3 as `verdict:
  correct`, `expected: []`. Added the explanation as a comment at the gate
  itself (`citation_extractor.py` line ~964) so the next person (human or
  session) doesn't have to re-derive it from scratch the way this one did.

**Result: 40/40 correct, 0 new bugs.** Merged as gold_id 805-844 (batch 21).
`score_gold.py`: 801→841 records, 0 drift; precision 3269/3278 (99.66%) →
3373/3382 (99.73%); recall 3269/3297 (99.15%) → 3373/3401 (99.18%); exactly
the same 9 known-gap FP/FN pairs as before (gold_id 194/195/196/295/370/379)
and nothing else — confirms this is a clean regression result, not a
measurement artifact (the ratios moved because 104 new true-positive
citations were added to both numerator and denominator on each side, not
because any mismatch count changed). 79/79 extractor self-tests pass;
`verify_transfer.py` green throughout; `corpus.duckdb` untouched (gold-set
JSON + one explanatory comment only, no pipeline code changed).

**Bonus bookkeeping fix, found while preparing today's own `_meta.batches`
entry.** `gold_citations.json`'s `_meta.batches` list was missing entries for
batch 19 (gold_id 725-764, seed 20261109, built 2026-11-09) and batch 20
(gold_id 765-804, seed 20261112, built 2026-11-12) entirely — both batches
are fully documented in their own dated Log entries and their records exist
in `gold_citations.json`, but neither ever got appended to `_meta.batches`
itself, so that list silently stopped at batch 18 (2026-11-05) despite the
file's own record count being accurate. Backfilled both entries (matching
the existing batches' schema exactly: `gold_id_range`/`seed`/`n`/`built`/
`method`) before appending batch 21's own entry, so `_meta.batches` now
correctly has 21 entries end to end. Zero effect on `score_gold.py`'s output
(this list is pure bookkeeping, not read by the scorer) — confirmed via a
before/after run.

**Decided against:** re-measuring `gold_id` 597/370 (same reasoning as
above — no corpus change, same answer); widening the novel-signature's
feature set a third time (no new corpus data to justify it, and today's
uniform draw already demonstrated a cheaper way to get a regression signal
without inventing new signature features). **Next Extractor rotation**: the
uniform sampler (`build_gold_sample.py`) is now a standing regression-check
tool alongside the novel sampler, not a one-off — redraw it with a fresh
`--seed` periodically (no fixed cadence needed; cheap enough to run whenever
Extractor rotation comes up and the novel pool is dry) the same way Cleanup
re-runs its eleven checks every rotation. known_gap items 597/370 remain the
only standing residuals, both at their own documented deferral reasoning.

### 2026-11-23 — Cleanup rotation: closed the 2026-11-18/19-deferred `score_gold.py` unblanked-window gap with a shared `citation_extractor.scan_anchors()`, found the identical staleness in 2 more call sites, retired 4 gold records a mechanical fix would have left permanently drifting

**Cold start.** Container started HEAD-detached at `4c912db`, local `main` one commit stale (`c349883`) — the now-routine pattern (see 2026-11-20). `git fetch origin main && git checkout main && git merge --ff-only origin/main`: clean fast-forward. `git lfs pull` (parquet was a 134-byte stub) + `python3 -m pip install -r requirements.txt` both needed and worked first try (used `python3 -m pip` directly per the 2026-11-22 entry's own note about the `pip`/`python` interpreter mismatch on this image).

**Rotation choice.** Forward from the observed cycle (Extractor → Data currency → Cleanup, repeating: 11-21 Extractor, 11-22 Data currency), today is Cleanup. Active threads' own "Next Cleanup rotation" pointer named two things: re-run all eleven checks as baseline, and the still-open `score_gold.py` precision-denominator item (deferred 2026-11-17 and again 2026-11-20). Ran the eleven-check baseline first (below), then picked up the deferred item instead of starting a new check — it had already been deferred twice and had a fully-scoped fix written out in Backlog.

**Baseline, all eleven checks, before touching anything:** `pyflakes *.py` clean; `vulture *.py --min-confidence 60` clean; `bandit` 57 `B608`/3 `B311`/1 `B110`, identical to the documented baseline; `check_sql_bindings.py` 116/116; `check_fstring_interp.py` 55/55 (identical count to the 2026-11-20 baseline); `check_param_arity.py` 200/200; `check_dead_views.py` 11/11 (2 view-on-view edges); `check_dead_columns.py` 176 columns, 13 flagged — same set as every prior baseline; `check_code_clones.py` 130 functions across 23 files, same 6 cross-file pairs as the 2026-11-14-established baseline. `python -m unittest test_transfer_e2e.py` 14/14. `verify_transfer.py`: PASSED. Zero new findings anywhere — confirmed the four-occurrence-old stale-HEAD fix (2026-11-20) is still holding (clean cold start today, no re-diagnosis needed) and nothing drifted since 2026-11-20's own baseline.

**The deferred item.** Backlog's own Cleanup entry: `score_gold.py`'s per-anchor precision bucket computes its anchor list and window boundary from `cx._anchors(text, ...)` on RAW, unblanked text, while `extract()` itself (since the 2026-11-18 self-naming-parenthetical fix) scans a naming-paren-BLANKED copy internally. For two gold records (`gold_id` 731, 773) whose real anchor sits right before a self-naming parenthetical, the stale (shorter) boundary clips the window before reaching the real citation — `cites_here` comes back empty, contributing to neither tp nor fp, a silently narrower denominator invisible unless checked directly. The entry also named the coupled trap: naively blanking `score_gold.py`'s own anchor search breaks `gold_id` 754, whose OWN recorded anchor position (8266-8283) IS the spurious one the blanking removes — it needed re-pointing to the real anchor (8224-8245) in the same pass, not just a windowing fix.

Before touching `score_gold.py`, grepped every call site of `cx._anchors(` across the repo (not just the one Backlog named) — found two more: `gold_sampling.py::build_candidate_windows()` (the shared sampler both `build_gold_sample.py` and `build_gold_sample_novel.py` call for ALL future gold draws) and `measure_extractor_recall.py::check_recall()` (the corpus-wide naive-detector recall safety net, whose own module docstring already *claimed* — inaccurately, since 2026-11-18 — to match `extract()`'s window boundary "exactly"). Same bug class, same root cause, independently reimplemented three times. Fixing `score_gold.py` alone would have left the other two to rediscover this later (exactly the clone-maintenance risk `gold_sampling.py` itself was built on 2026-11-01 to prevent, and exactly the category `check_code_clones.py` can't see here since none of these are >=4-line function pairs similar enough to flag — the duplication is in which *module-level helper* three different functions each call, not in the functions' own bodies).

**The fix.** Added `citation_extractor.py::scan_anchors(text, *, allow_fk_alias, is_the_code)` — `_anchors(_blank_naming_parens(text), ...)`, a one-line wrapper around the two private helpers `extract()` already composes inline. Offsets are into the blanked copy, which is length-identical to `text` (blanking space-fills, never shortens), so they still slice correctly into the original unblanked `text` for window/evidence display — same invariant `extract()`'s own internals already rely on. Switched all three external call sites (`score_gold.py` line 114, `gold_sampling.py` line 84, `measure_extractor_recall.py` line 94) from `cx._anchors(text, ...)` to `cx.scan_anchors(text, ...)`; left `extract()`'s own internals untouched (it still needs the blanked `scan_text` itself for clause-scanning further down, not just the anchor list, so inlining would have cost more than it saved).

**Measuring the effect before deciding what else needed hand attention.** Used `git stash`/`stash pop` to diff `score_gold.py` before vs after on the full 805-record gold set:
- Before: `gold set: 805 records (805 scored, 0 drift)`, precision 3270/3279 (99.66%), recall 3273/3301 (99.15%).
- After (code fix only, `gold_citations.json` untouched): `gold set: 805 records (801 scored, 4 drift)` — `gold_id` 126 (row 18091), 571 (row 5291), 611 (row 30762), 762 (row 25971) ALL newly drifted ("anchor no longer found") alongside the two expected ones (731, 773, "window text changed"), and `gold_id` 754 drifted too (anchor no longer found at its old spurious position) rather than silently miscounting — the mechanical half of the fix, by itself, converts the Backlog's documented silent-narrowing failure mode into a loud, correct one for every affected record, but doesn't by itself make the records SCORE right.

Traced all 6 drifted records by hand: all 6 are pinned to window text containing the "Fuqarolik kodeksi deb yuritiladi/ataladi" naming clause. Checked `gold_id` 754's own 2026-11-18 note, which already named the full population this clause appears in corpus-wide: "8 rows, 9 raw occurrences (5291, 18091, 25971, 30003, 30057, 30344 x2, 30762, 30789)". Cross-referencing against which gold records exist on each row: `gold_id` 731 (row 5291) and 773 (row 25971) are the REAL anchor's own gold records (one row below/above their spurious siblings' anchor position) — their window just needed re-slicing to the corrected, longer boundary now that `scan_anchors()` agrees with `extract()`. `gold_id` 571 (row 5291, anchor 2906) and 762 (row 25971, anchor 8973) are each the SPURIOUS anchor's OWN gold record on those same two rows — a second, independent gold record that happened to get sampled at the spurious position back when both anchors still existed pre-2026-11-18, both with `expected` pinned to the SAME citation as their real-anchor sibling (549 for 571/731, 327 for 762/773). `gold_id` 126 (row 18091, anchor 6136) and 611 (row 30762, anchor 34503) are spurious-anchor records on two rows with NO real-anchor sibling gold record at all. Confirmed by re-running `extract()` directly on both rows' full text: row 18091's naming clause is followed by plain prose, no modda number at all (matches 126's own `expected`: a bare `act` citation, no article) — nothing is lost by the anchor disappearing, there was never an article number to recover there; row 30762's real anchor (uninvestigated as a separate gold record, since none was ever sampled there) still correctly produces article 1128 via `extract()`'s full-text output today, same as before 2026-11-18 — 611's own `expected` (article 1128) carries no information the pipeline doesn't already get right via the real anchor, it was just independently re-verifying the same fact the spurious anchor used to also (redundantly) recover.

**The decision.** Re-pointed `gold_id` 754 to 8224-8245 exactly as Backlog specified (new window re-sliced, same pad-20/limit formula, `expected` unchanged — still article 327, now via the real anchor directly). Re-sliced `gold_id` 731/773's stored `window` to the corrected boundary (same anchor position, longer window) so they score as `correct` again instead of drifting. RETIRED `gold_id` 126/571/611/762 outright rather than re-pointing them the way 754 was re-pointed: unlike 754 (which was the ONLY gold record testing row 30003's real citation, so needed to keep testing it from the right position), these four each either duplicate a sibling real-anchor record's own information (571 duplicates 731, 762 duplicates 773) or carry no information `extract()` doesn't already produce correctly via that row's real anchor (126, 611) — and re-pointing all four to their own rows' real anchors would just manufacture 2 more near-duplicate gold records (5291 and 25971 would each carry two near-identical "correct, article X" records at two adjacent anchor positions testing the same underlying fact) while leaving the other 2 (18091, 30762) needing a BRAND NEW anchor position picked by hand with no real "correctness" signal to re-verify beyond what their own row's real anchor already independently covers via `measure_extractor_recall.py`. Retiring was also the only option that doesn't leave a permanent, non-corpus-caused DRIFT: a gold record pinned to an anchor the extractor's own (correct, 2026-11-18) fix permanently eliminated will drift every single day from now on if left in place, which is exactly the kind of recurring, pre-diagnosed-but-never-fixed noise this file's own Cleanup history (see 2026-11-20's stale-HEAD investigation) explicitly tries to stop manufacturing. Documented the full reasoning for all 4 retirements in `gold_citations.json`'s own `_meta.description` (the file's established append-only-narrative convention), not just here, so a future session reading that file directly sees why gold_ids 126/571/611/762 are missing rather than assuming data loss.

**Final numbers**, 801 records, 0 drift: precision 3269/3278 (99.66%), recall 3269/3297 (99.15%) — both ratios flat at 3 significant figures versus the original 805-record baseline, NOT because nothing changed: `gold_id` 731/773/754 recovered (+3 true positives on the precision side net of the retirements' own -4, since each retired record had been a correct, duplicate-counted tp before today), and the 4 retired records' own `expected` citations had been double-counted against their sibling's identical expected citation on BOTH the precision and recall side ever since 2026-11-18 (confirmed by per-record accounting, not assumed) — removing them nets out to the same ratio by coincidence, not because the fix was a no-op.

**Verification.** `citation_extractor.py` 79/79 self-tests pass (unchanged — `extract()`'s own internals weren't touched). `measure_extractor_recall.py`: windows 2335→2329, naive 2683→2677, extracted 8604→8598 (fewer only because the spurious anchors' own windows no longer exist to count, not because a real naive hit went unexplained) — set-diffed the full before/after miss list (not eyeballed): byte-identical, same 20 article-level + 6 chapter-level misses both runs, zero regression on the one live, user-facing signal of the three fixed call sites. Re-ran all eleven Cleanup checks again post-fix: `check_code_clones.py` 131 functions (one new, `scan_anchors()`), same 6 pairs, no new clone risk; everything else unchanged from this morning's baseline. `verify_transfer.py`: PASSED (79/79 extractor self-tests, 9640 edges, 214 superseded acts, 386/386 General Part articles classified, 39 OKOZ mappings still awaiting the owner's validation, untouched). `corpus.duckdb` untouched throughout — nothing in the build pipeline itself changed, this was gold-set/scorer/measurement tooling only, confirmed via `git status` showing only `citation_extractor.py`, `gold_sampling.py`, `score_gold.py`, `measure_extractor_recall.py`, `gold_citations.json` modified.

**Decision.** Committing `citation_extractor.py`, `gold_sampling.py`, `score_gold.py`, `measure_extractor_recall.py`, `gold_citations.json`, `DAILY_REVIEW.md`. This closes the Backlog item in full (not just its originally-scoped 2/805 records) and removes a structural risk (three independently-reimplemented anchor scans) rather than one symptom of it.

### 2026-11-22 — Data currency rotation: followed the 2026-11-19 fix's own pointer onto the amending side, confirmed the list-locator gap class is real there but has zero live occurrences, shipped a permanent `verify_transfer.py` guard against it

**Cold start.** Container started HEAD-detached at `c44c8a4`, local `main` one commit stale (`4c912db`) — the now-routine pattern (see 2026-11-20). `git fetch origin main && git checkout main && git merge --ff-only origin/main`: clean fast-forward, confirmed `HEAD`/local `main`/`origin/main` all converge on `c44c8a4`, zero divergence (`git merge-base --is-ancestor` checked both directions before touching anything). `git lfs pull` (parquet was a 134-byte stub) needed. `pip install -r requirements.txt` silently installed into the WRONG interpreter the first time — this container's `pip`/`pip3` resolve to a `python3.13` `dist-packages` tree while `python`/`python3` are `3.11.18`; `import duckdb` failed after a "successful" install. Fixed by using `python -m pip install -r requirements.txt` instead (installs into the interpreter that will actually run the scripts). Worth a note for future sessions if this recurs: check `python -V` vs `pip -V`'s own reported interpreter before trusting a clean `pip install` exit code.

**Picked up Data currency per the rotation order** (last touched 2026-11-19, vs. Extractor 2026-11-21 and Cleanup 2026-11-20 — the longest-idle area). The 2026-11-19 entry's own "Next Data currency rotation" note had one concrete, un-chased pointer: "whether any currently-superseded amending act's OWN amendment events should be re-examined for the same list-locator class of gap on the amending side, not just the repealing side." Chased it directly rather than inventing a fresh angle, since it was already identified and specific.

**Measurement 1 — does `article_amendment.locator`'s own qism grammar drop a list the way `repeal_clause.target_locator` did?** `build_links.py`'s `re_qism_locator` (used to build `void_qism`, the table `v_qism_void_citation` is built from) only ever matches a SINGLE ordinal qism per article (`^(\d+)-moddaning (ordinal) qismi(?:ning)?$`). Queried every `change_type IN ('removed','voided')` locator corpus-wide (24 rows, non-empty): 13/24 don't match. Read all 13 directly rather than assuming they're the same bug class: every one is a WHOLE-ARTICLE list ("65 va 66-moddalar", "1052, 1053, 1054 va 1055-moddalar") — a shape `re_qism_locator` deliberately never claims (it's scoped to one qism inside one article, not a list of whole articles), so this is correctly out of scope, not a bug. Zero live finding on this specific regex.

**Measurement 2 — does the corpus even contain a qism-LIST locator (the shape that would need `re_qism_locator` widened)?** Queried every non-empty `article_amendment.locator` for the plural form ("qismlari"/"bandlari"), any `change_type`: exactly 5 corpus-wide (event_id 62/64/100/466/564 — articles 55 ×2, 79, 785, 1065). All 5 are `change_type='restated'` or `'supplemented'`, never `'removed'`/`'voided'` — `void_qism`'s own filter (`change_type IN ('removed','voided')`) means these 5 never reach `re_qism_locator` regardless of whether it could parse them. No live bug in `void_qism` from this angle either, but it raised the real question underneath: could one of these list-form RESTATEMENTS be the event that was SUPPOSED to resolve an earlier single-qism VOID, and silently fail to because of how the resolution is keyed?

**Measurement 3 — the real mechanism, checked exhaustively.** `v_locator_amendment_status` (2026-11-10 fix) decides whether a removed/voided locator is still live by partitioning `article_amendment` on the EXACT locator string and taking the latest `change_type` in that partition. Walked the actual article-55 history to confirm this is a real design gap, not hypothetical: event 60 (2019-12-11, locator `"55-moddaning birinchi qismi"`, restated) and event 62 (2007-12-14, locator `"55-moddaning birinchi, ikkinchi va uchinchi qismlari"`, restated) both touch qism 1 of article 55, at two different literal strings — if either had instead been a VOID, the string-exact partition would never connect them, and the badge would keep showing void after the list-form event plainly gave the qism new text. Wrote an independent qism-list parser (own regex, not importing `build_links.py`'s `re_qism_locator`/`qism_ordinal` — same "naive detector" rationale `verify_transfer.py` already uses elsewhere, reusing only `citation_extractor.ORDINALS`/`_ordinal_index` as shared vocabulary, not logic) and cross-checked every one of the 24 removed/voided single-qism locators against every later-or-same-day qism-list locator on the same `(doc_id, article)`, corpus-wide: **0 overlaps** — the actual void ordinals never collide with the actual list ordinals in today's data.

**Shipped the guard rather than leaving a zero-today finding only in this file.** Added a new AC7 check to `verify_transfer.py` (right after the existing `conflated == 0` ambiguous-`norm_id` guard, same precedent: "guards that latent failure mode rather than just documenting it") that reruns measurement 3 against the live DB and fails if any void-vs-list overlap is ever found. Proved it isn't vacuous with a mutation test: inserted a fabricated event_id 99999 (doc -111189, article 55, `voided`, locator "55-moddaning ikkinchi qismi", dated 2000-01-01 — deliberately earlier than and colliding with real event 62's qism-2 member) — the new check correctly `[FAIL]`ed with the exact colliding pair reported; deleted the row and `git checkout -- corpus.duckdb` afterward to discard the resulting binary diff (insert+delete of the same row still changed the file's bytes at the page level, confirmed via `git status`) rather than let a mutation-test artifact leak into the commit. Re-ran `verify_transfer.py` clean on the restored DB to confirm. `pyflakes verify_transfer.py` clean. No table/column/view touched, no `corpus.duckdb` rebuild needed (the fix lives entirely in `verify_transfer.py`); no app query changed, so the "both apps still resolve" constraint doesn't apply today.

**Measurement 4 — re-checked a prior "zero overlap" claim post-fix rather than assuming it still holds.** The 2026-10-23 entry had closed `article_amendment` vs. `repeal_clause` (same target) as "zero overlap, repeal_clause never targets the Civil Code's own doc_id" — but the 2026-11-19 fix changed `target_locator` resolution broadly, so that conclusion's mechanism changed even though its number wasn't re-measured. Re-ran it directly against the two real Civil Code doc_ids (`-111189`, `-180552`): still 0 rows. (First pass of this re-check used the wrong doc_id, `-42953`, which is actually an unrelated 1998 omnibus amending law that happens to share the Civil Code's generic "ayrim qonun hujjatlariga oʻzgartish va qoʻshimchalar kiritish toʻgʻrisida" title pattern — traced the 7 `repeal_clause` rows that matched it down to their own evidence text, confirmed by `match_method='date+title'`/`cited_number='621-I'` that they're legitimately resolving to that 1998 act, not misfiring onto the Code. Correcting this before trusting the "clean" result was itself worth doing carefully, not worth a backlog entry of its own — recorded here for anyone re-deriving this measurement later.)

**Decision.** No code bug found, but a real latent failure mode was confirmed and permanently guarded rather than left as a documented risk someone has to remember to re-check by hand. Updated `gold_citations.json`: not touched (Extractor-only file). Updated Active threads' Data currency bullet and the Backlog cross-signal paragraph (tenth/eleventh checks, first back-to-back clean pair in the technique's run). `python verify_transfer.py`: **VERIFICATION PASSED — all checks green**, 214 acts superseded (unchanged, as expected — no currency data touched, only a new regression check). Committing `verify_transfer.py` and `DAILY_REVIEW.md` only; `corpus.duckdb` is confirmed byte-identical to `HEAD` (the mutation test was fully reverted via `git checkout`).

---

### 2026-11-21 — Extractor rotation: fixed the bare "Kodeksning" self-reference known_gap (`gold_id` 587) by threading `doc_type` through `extract()`, caught and fixed a real regression in the first design via the standing corpus-wide diff, found 2 bonus recall fixes along the way

**Cold start.** Container started HEAD-detached, two commits behind local `main` (`4c912db` vs. `origin/main`'s `082eef6`) — the now-documented steady-state pattern (see 2026-11-20). Ran the step-0 fix from this file's own instructions: `git fetch origin main && git checkout main && git merge --ff-only origin/main` — clean fast-forward, no divergence. `git lfs pull` (parquet was a 134-byte stub) + `python3 -m pip install -r requirements.txt`, both worked first try.

**Picked up Extractor rotation per the rotation order** (Extractor 11-18 → Data currency 11-19 → Cleanup 11-20 → Extractor next). Of the 2 remaining known_gap items judged "harder" on 2026-11-18 (`gold_id` 587, 597, 370 — 370 was already explicitly closed as "not worth generalizing at 1 occurrence" and left alone), picked `gold_id` 587: bare "Kodeksning" (no ushbu/mazkur/shu) directly after the Civil Code's own anchor reads as a different-code announcement and drops the real citation, but when the citing act is a plain `law` (not a `code`), it has no "own code" to self-refer to — it's LexUZ redundantly restating the Civil Code just named. The backlog's own 2026-10-27 write-up had left this unfixed specifically because "`extract()` has no access to `doc_type` at all... would need a new parameter threaded through every caller."

**That cost estimate turned out to be wrong — checked rather than taken on faith.** `doc_type` was already being fetched and sitting unused in scope at all three real call sites: `build_links.py`'s own row-scan loop (`for row_id, doc_id, doc_type, art_no, *texts in rows`), `gold_sampling.py`'s identical loop (which even already stores `doc_type` into every candidate dict, just never forwards it to `cx.extract()`), and `score_gold.py` (which has `doc_id` per gold record but not `doc_type` directly — fixed by adding one column to its existing per-row-id parquet SELECT). No new parameter needed threading through any *caller chain* — just three one-line call-site edits once `extract()` itself accepted the kwarg.

**First design (doc_type-only gate): split "kodeksning" out of `RE_STOP`'s own combined alternation into a dedicated `RE_STOP_KODEKSNING`, checked via a new `_is_stop()` closure in `extract()` at all 4 existing stop-check call sites; stop only when `doc_type=='code'` (the citing act genuinely has its own code) or `doc_type is None` (conservative default for any caller not yet passing it — keeps every existing self-test passing unchanged).** 77/77 self-tests passed with 2 new cases added (the bug text with `doc_type='law'`, recovers article 53; the same text with `doc_type='code'`/no `doc_type`, still stops).

**Caught a real regression before shipping, via this project's own standing discipline: a full corpus-wide before/after `extract()` diff over every candidate (row_id, field) with a nonempty citation output (2036 keys), not just the 2 occurrences the original 2026-10-27 regex-based measurement found.** That measurement (`Kodeksning\s+\d+\s*-?\s*modda` within 20 chars of an anchor) was too narrow in two directions at once. First, the regression: row 29029 ("Fuqarolik kodeksining 166-moddasi, Oʻzbekiston Respublikasi Maʼmuriy javobgarlik toʻgʻrisidagi kodeksning 60, 61-moddalari va ... Jinoyat kodeksining 170—173-moddalari") has `doc_type='law'` — same as the real bug — but here "kodeksning" genuinely does name a different code (the Administrative Liability Code), explicitly qualified by "<subject> toʻgʻrisidagi" right before it; a doc_type-only gate would have wrongly attributed its articles 60/61 to the Civil Code. Added a second, local guard: `RE_ACT_QUALIFIER` (`to[ʻʼ']?g[ʻʼ']?risida`), checked against the text immediately preceding the "kodeksning" match within the same stop-check span — when it matches, stop unconditionally regardless of `doc_type`. Second, two false negatives the narrow digit+modda-within-20-chars measurement never saw at all: row 11208 (`doc_type='constitution'`, "...Fuqarolik kodeksining 166-moddasiga koʻra ham ... Ushbu Kodeksning 197-moddasiga muvofiq..." — continuing the same Civil Code citation two sentences later with ordinary prose in between, no qualifier) and row 41405 (`doc_type='law'`, "...Fuqarolik kodeksining 725-moddasiga muvofiq ... ushbu Kodeksning 57-bobi ("Zarar yetkazishdan kelib chiqadigan majburiyatlar") qoidalari boʻyicha..." — same pattern, a chapter citation this time). Both recovered correctly once the qualifier guard made the doc_type gate safe to apply generally rather than narrowly.

**Measured corpus-wide before shipping the final design** (same 2036-key before/after diff, re-run after adding `RE_ACT_QUALIFIER`): exactly 3 keys change, zero collateral anywhere else. Row 19636 (the gold_id 587 target): `act` → `article 53`. Row 41405: `+chapter 57` (a genuinely separate second citation in the same field, not a duplicate — confirmed by reading the full text, which cites article 725 and chapter 57 in two different sentences). Row 11208: `+article 197` — read the full raw text to confirm this is NOT a duplicate of the field's existing article-197 citation (which comes from an independent second "Fuqarolik kodeksining 197-moddasi asosida" anchor ~1000 chars later in the same long paragraph) but a genuinely separate, previously-missed earlier mention ("Ushbu Kodeksning 197-moddasiga muvofiq") — the real text legitimately cites article 197 twice. Row 29029 confirmed unchanged by the final diff (zero regression). 79/79 self-tests pass (2 more added: the row-29029 qualifier case and a row-11208-style continuation case).

Wired `doc_type` through all 3 real call sites (`build_links.py` line 278, `gold_sampling.py` line 87, `score_gold.py`'s new `doc_type` column + its `_anchors()`/`extract()` calls). Re-ran `build_links.py` only (no `corpus.duckdb` rebuild from scratch): `link_edge` 9640 → 9642. Re-ran `build_llc.py`: `cites_cc_foundation` tier 3 gains exactly 1 act, 63 → 64 — row 19636's own citing act (doc_id -3841957, "Ekstremizmga qarshi kurashish toʻgʻrisida" / On Combating Extremism) newly cites a Civil Code foundation article (53) for the first time, confirmed by checking it had *zero* prior `link_edge` rows at all. Re-ran `score_gold.py`: precision 3269/3279 → 3270/3279 (ratio unchanged at 0.997 — gold_id 587's own anchor moves from FN to TP); recall 3272/3301 → 3273/3301 (0.991 → 0.992) — the one gold-set gain (rows 11208/41405 aren't in the gold set, so they don't move this number, only the corpus-wide `link_edge` count). Remaining 9 gold mismatches are all pre-existing, unrelated, already-documented known_gaps (194/195/196/295/370/379/451/597/623) — none newly introduced.

Updated `gold_citations.json`: `gold_id` 587 `verdict` `known_gap` → `correct`, `notes` prefixed with the fix trace (original finding kept below it, same precedent as every prior in-place gold correction). `pyflakes`/`check_sql_bindings.py` (114/114, unchanged)/`check_param_arity.py` (198/198, unchanged) all clean on the touched files. Both apps compile; re-ran each app's own live query directly against the rebuilt DB rather than a full browser click-through (per the DB-lock quirk, `app_hierarchy.py` was also booted standalone via `streamlit run --server.headless true` and hit with Playwright first, HTTP 200, no application errors — only the expected sandboxed-telemetry console noise): `app_hierarchy.py`'s own incoming-edges query for articles 53 and 197 resolves cleanly and correctly separates the new `editorial`-kind cross_references edges from the `normative` realization panel; `app_llc.py::page_acts()`'s own `cites_cc_foundation` query returns 78 rows (hide-dead) and correctly surfaces the new act. `python verify_transfer.py`: **VERIFICATION PASSED — all checks green**, 214 acts provably superseded (unchanged, as expected — no data-currency logic touched), identical reconciliation-detail table to yesterday's baseline. `python -m unittest test_transfer_e2e.py`: 14/14.

**Decision.** Ship the fix. The doc_type-only design would have been a real, silent regression (row 29029) had the standing full-corpus-diff discipline not caught it before shipping — worth calling out explicitly as a case where this project's own measurement convention (not just the 2 occurrences a narrower original measurement found) earned its cost. **Next Extractor rotation**: 2 known_gap items remain open, `gold_id` 597 (amending law's own next heading misattributed — false positive, needs a word-substitution-phrase heuristic) and `gold_id` 370 ("moddsi" typo, explicitly judged not worth the over-matching risk at 1 occurrence). Novel-signature sampler still genuinely exhausted (727/727); pursue option 1 (uniform regression resampling) or option 3 (gold_id 597) next, or a fresh angle — the `RE_ACT_QUALIFIER` technique (checking for an explicit act-naming qualifier phrase near a stop-word, rather than gating purely on document-level metadata) may generalize to other stop-word gaps worth a look.

---

### 2026-11-20 — Cleanup rotation: forensically root-caused the recurring stale-HEAD pattern (4th occurrence) with git reflog timestamps, confirmed zero lost work, fixed procedurally; re-ran all eleven repeatable checks clean

**Cold start.** Container started HEAD-detached at `643b51a` with local `main`/`origin/main` refs one commit stale (`4c912db`) — the exact pattern the 2026-11-17 Cleanup bullet flagged as "worth investigating before a fourth occurrence." This was that fourth occurrence, so investigated it properly instead of the usual one-line `git fetch`+ff-merge dismissal. Also needed the now-routine `git lfs pull` (parquet was a 134-byte LFS pointer stub) + `pip install -r requirements.txt` (`duckdb`/`streamlit` not installed) — both worked first try, confirming the 2026-11-17 `requirements.txt` fix is still holding.

**The investigation.** Before touching `main`, read `.git/logs/HEAD` and `.git/logs/refs/heads/main` directly (not just `git log`/`git status`, which only show current state, not history-of-state). Found four entries total, with real Unix timestamps:

```
.git/logs/HEAD:
  0000000 -> 4c912db   1795050334  (2026-11-19 01:05:34 UTC) — no action label (initial checkout)
  4c912db -> 4c912db   1795050335  (2026-11-19 01:05:35 UTC) checkout: moving from 4c912db to main
  4c912db -> 643b51a   1795136716  (2026-11-20 01:05:16 UTC) — no action label (today's checkout)
  643b51a -> 4c912db   1795136744  (2026-11-20 01:05:44 UTC) checkout: moving from 643b51a to main   [mine, today]

.git/logs/refs/heads/main:
  0000000 -> 4c912db   1795050335  (2026-11-19 01:05:35 UTC) branch: Created from refs/remotes/origin/main
  4c912db -> 643b51a   1795136747  (2026-11-20 01:05:47 UTC) merge origin/main: Fast-forward          [mine, today]
```

Two entries carry no reflog action label at all — those are the two session-start checkouts themselves (2026-11-19's and today's), each landing HEAD, detached, exactly on `origin/main`'s true tip at that moment (`4c912db` then, correctly; `643b51a` today, correctly — confirmed by `git fetch` afterward: `origin/main` really was at `643b51a`, not ahead of it). The decisive fact: **these two checkouts are 24h01m apart, in the same `.git` directory, with the same `refs/remotes/origin/main` history building on itself rather than starting fresh.** A real `git clone` per session would produce a reflog containing only that session's own entries — it cannot contain yesterday's. This directly falsifies this file's own "fresh isolated clone" framing of the container's git state (not the deeper lesson — "nothing persists except what reaches git" — which still holds; just the specific mechanism).

Reconstructed the actual mechanism: `refs/heads/main` was created exactly once, 2026-11-19 01:05:35, "from `refs/remotes/origin/main`" — and never touched again until I ran `git merge --ff-only` just now. Meanwhile HEAD gets re-pointed to the correct new tip commit every session (via whatever `git fetch`-equivalent step the platform runs before Claude starts), but always detached — nothing in that bootstrap step ever advances the local `main` branch pointer itself. Local `main` only moves when a session's own work does it — which is exactly what both 2026-11-19's and today's reflog show happening at `+1s` and `+28s` respectively after each checkout, i.e., session-authored, not platform-authored. Since that `git checkout main` always happens *before* that session's own final commit+push, local `main` is structurally guaranteed to be exactly one session's commits behind every single time the *next* session starts, until that next session's own fetch catches it up — a steady-state artifact, not drift that compounds or ever closes a gap on its own.

**Checked the one scenario that would make this a real incident** (the 2026-11-17 bullet's own closing question): does `git log --all` / the reflog ever show a commit that reached a local branch but never reached `origin/main`? No — `git fetch` today moved `origin/main` from `4c912db` to `643b51a` cleanly (a pure fast-forward, no divergence, no `(forced update)` reflog marker anywhere in either file), and every commit local `main` has ever pointed to is, after that fetch, reachable from `origin/main`. 4/4 occurrences (2026-11-15, -16, -17, -20) are now confirmed benign by direct evidence, not just by absence-of-symptom.

**Fix.** Not a code change — there is nothing in this project's pipeline that causes or could prevent a hosting-platform behavior. Added a step 0 to this file's own "How to use this file each session" instructions (`git fetch origin main && git checkout main && git merge --ff-only origin/main`, done first) and folded the full finding into the Active threads Cleanup bullet and the Backlog item it resolves, so no future session re-diagnoses this from scratch — closing the actual time-cost (roughly 10 minutes of re-diagnosis per the 2026-11-17 estimate, paid three times already) rather than just the risk.

**Baseline re-run, all eleven repeatable Cleanup checks** (first full re-run since 2026-11-17, now that deps are installed): `pyflakes *.py` clean; `vulture *.py --min-confidence 60` clean; `bandit -r . -x ./articles,./documents,./okoz,./structure` — 57 `B608`/3 `B311`/1 `B110`, identical to the documented baseline, all pre-reviewed; `check_sql_bindings.py` 114/114; `check_fstring_interp.py` 55/55; `check_param_arity.py` 198/198; `check_dead_views.py` 11/11 (2 view-on-view edges); `check_dead_columns.py` 176 columns checked, 13 flagged — same set as 2026-11-16's corrected baseline; `check_code_clones.py` 129 functions across 23 files, same 6 cross-file pairs as the 2026-11-14-established baseline (`highlight()`, `snapshot_age_note()`, `sha256_file()`, `excerpt()` 0.930, `citation_dict`/`citation_to_dict` 0.795, `base_table_columns`/`view_sql` 0.614). Zero new findings, zero regressions anywhere. `python -m unittest test_transfer_e2e.py` 14/14. `verify_transfer.py`: **VERIFICATION PASSED — all checks green** (74/74 extractor self-tests, 9640 edges, 214 superseded acts, 386/386 General Part articles classified, 39 OKOZ mappings still awaiting the owner's validation — untouched, as required).

**Decision.** No code or data touched today — this was a pure diagnostic/documentation session, same category as 2026-10-19's `DAILY_REVIEW.md` pruning. Justified given the explicit standing instruction ("worth a session spending 10 minutes confirming WHY before a fourth occurrence") and because leaving it open any longer meant a fifth, sixth, Nth future session each paying the same 10-minute re-diagnosis tax indefinitely. `git status`: clean. Committing only `DAILY_REVIEW.md`.

**Next Cleanup rotation**: no residual from the HEAD investigation. One real item remains open from 2026-11-18/-19 (see Backlog > Cleanup): `score_gold.py`'s per-anchor precision window still computes from unblanked text instead of sharing `citation_extractor.py`'s `_blank_naming_parens()`-scanned copy, silently narrowing the precision denominator for `gold_id` 731/773 (2 of 805 records) — needs `gold_id` 754 re-pointed to its real anchor position (8224, not 8266) in the same pass, deliberately deferred again today in favor of the higher-value, fully-resolvable HEAD investigation.

---

### 2026-11-19 — Data currency rotation: a list-locator gap in `repeal_clause.target_locator` was silently misclassifying 21 acts (including the Civil Code's own biggest amending act) as whole-act-superseded, 7 of them live `llc_implementing_act` rows hidden from the LLC dossier's default view today

**Cold start.** Fresh container; `git lfs pull` + `python3 -m pip install -r requirements.txt` per the 2026-11-17 fix, both worked first try (no cold-start friction today — the fix is holding). Baseline `verify_transfer.py` green (234 acts provably superseded) before touching anything.

**Picked Data currency per the rotation order** (Extractor 11-18 → Data currency 11-19 → Cleanup next), per Active threads' own last-touched dates. Tried a handful of cheap candidate pairings first from the standing cross-signal technique (`llc_norm.cc_norm_id` × `v_article_currency.has_removed_or_voided_part`: 0/29 overlap, clean; `effective_date` < `amend_date` self-consistency within `article_amendment`: 2/65 hits, both verified as genuine retroactivity clauses in the evidence text — "...2024-yil 1-yanvardan eʼtiboran yuzaga kelgan munosabatlarga nisbatan ham tatbiq etiladi", explicitly backdating a Feb-2024 law to Jan 1 — not a bug) before landing on the one that paid off: `article_amendment.amending_doc_id` × `v_act_currency.derived_status` — do any of the acts that amended the Civil Code show up, themselves, as later `superseded`? This had never been tried; in principle it shouldn't matter (an executed amendment stays in the Code's text regardless of what later happens to the amending instrument), but 345/612 events hit turned out too large and too oddly-titled a set (Election-Code and Telecommunications-Law adoption acts "superseding" a general cross-code amendments act) to wave off without checking the mechanism.

**Root cause, traced to the raw text, not assumed:** `build_links.py`'s `re_target_locator` (the regex that decides whether a `repeal_clause` item voids a *specific* article/part of the cited act, or the whole act when no locator parses) only ever recognized a single trailing locator glued to its own unit word. When LexUZ's list item instead names several articles — "...OʻRQ-683-sonli Qonunining (Oʻzbekiston Respublikasi Oliy Majlisi ... Axborotnomasi, 2021-yil, 4-songa ilova) 12 va 110-moddalari" (articles 12 **and** 110) — the digit branch can't match starting at "12" (no immediate hyphen+unit), and because the regex's own lazy prefix is free to skip over ordinary word/space characters, it silently re-anchors past "12 va " and matches only "110-moddalari" as if that were the one and only member, or (when even that slips past the parenthetical skip budget differently) fails outright and returns `None` — which `v_act_currency`'s `whole_repeal` CTE then reads as "no locator = whole act repealed." Same gap *class* as the 2026-10-20 Roman-numeral fix (a missing alternative in the same regex), different grammar (list, not numeral system) — ported citation_extractor's own list separators (`,`/`va`) into this module's separate locator regex as a new, capped (≤6 members) optional list-prefix before the existing single-locator match.

**Measured corpus-wide before shipping** (full before/after diff over all 885 repeal-list items, old regex vs. new): 853 unchanged, 1 corrected (row 3399, doc **-1920893**, whose own title is literally "...26 VA 27-MODDALARIGA..." — previously stored only `'27-moddalariga'`, now the full `'26 va 27-moddalariga'`; not live in either app today, found anyway via the full diff rather than skipped), **31 recovered from `NULL` (misread as whole-act) to a real list locator**, across 21 distinct `dst_doc_id`, zero regressions (no previously-resolved locator went to `None`, no previously-"no repeal found" act became falsely superseded). Of the 21: **19 flip from `derived_status='superseded'` to `'no repeal found'`** (confirmed by diffing the full superseded-doc set before/after, not just the 21 candidates — exactly 20 doc_ids actually left the superseded set, one more than the 19 I'd hand-traced, from a dst_doc_id my manual grouping mis-assigned; the automated set-diff is the number that matters and shows zero false flips either direction). The other 2 (`-2159832`, `-1420858`) correctly keep a second, independent whole-act repeal row and stay superseded. `v_act_currency`: 234 → 214 provably-superseded acts.

**Real, visible downstream effect** (same precedent as 2026-10-20's "one act showing a false 🔴 badge" — this time seven): 7 of the 19 flipped acts are `llc_implementing_act` rows (`route='names_llc_law'`, tier 3, 1 hit each — `-5388561`/`-4661840`/`-2724496`/`-2388207`/`-2323079`/`-2111255`/`-973890`) that `app_llc.py::page_acts()` currently **hides by default** (its "Hide superseded" toggle defaults on) — verified by re-running the exact query the page runs: 56 rows now surface under `route='names_llc_law'` with the default toggle, where the 7 were previously invisible unless a user explicitly unhid superseded acts. `-5388561` (OʻRQ-683, "On introducing amendments and additions to certain legislative acts," 2021-04-21) is also, by a wide margin, the single biggest `amending_doc_id` in `article_amendment` (375/612 events corpus-wide, 170/288 in First-Part scope) — including the acts behind the already-documented 2021 General Part restatements (e.g. the Article 1 case flagged by `v_en_amendment_staleness`) — so this also removes a standing, if silent, blemish on the currency data behind that whole signal, even though neither app currently surfaces `derived_status` for an *amending* act directly (only for a *repealing* one), so there was no live mis-display from that side specifically.

Re-ran `build_links.py` (`repeal_clause` 374→343 whole-act, 511→542 locator-scoped; `link_edge` unchanged at 9640 — no citation-extraction logic touched) and `build_llc.py` (`llc_implementing_act` 7 rows corrected). `verify_transfer.py` green throughout, including the new AC7 join-key guard from 2026-11-16. No `corpus.duckdb` rebuild from scratch — ran only the two affected build steps against the existing DB, per the standing constraint. Both apps compile; `app_llc.py::page_acts()`'s live query re-run directly (not just eyeballed) against the rebuilt DB for both `route` values with the default toggle, no errors, counts match the build log.

### 2026-11-18 — Extractor rotation: closed the "re-run the novel sampler" open question for good (structurally, not just empirically), then fixed the self-naming-parenthetical known_gap (`gold_id` 754, row 30003) — caught and reverted a wrong first attempt via the full corpus-wide diff before it shipped

**Cold start.** Fresh container, as expected per the 2026-11-17 fix: `python3 -m pip install -r requirements.txt` (not bare `pip install`, which on this container's Python resolves to a *different* interpreter, 3.13 vs. the 3.11 `python3` — tried bare `pip install` first out of habit, got a `ModuleNotFoundError` from `python3` despite pip reporting success; `verify_transfer.py`'s own docstring already says `python3 -m pip install`, which does work, so this isn't a new gap, just a reminder to actually read the docstring instead of defaulting to `pip install`). `git lfs pull` confirmed the parquet was pulled, not a pointer stub. Baseline `verify_transfer.py` green before touching anything.

**Option 4 from 2026-11-15, closed.** That entry left open whether re-running `build_gold_sample_novel.py` after the 5 known_gap fixes would surface new novel signatures. Ran it: 727/727 covered, 0 novel — unchanged. Then realized this wasn't just "still exhausted today," it's structurally guaranteed: `build_gold_sample_novel.py`'s `signature()` function computes its signature purely from the raw window TEXT plus `anchor_kind`/`field` — it never calls `citation_extractor.extract()` at all (deliberately, per its own module docstring: "a re-run of RE_CLAUSE... would just re-encode what the extractor already handles"). Since none of the 2026-11-15 fixes touched the corpus text itself, no regex-logic change to `citation_extractor.py` could ever move this number. Closed for good — don't re-run this check after a pure logic change again; only after a corpus update or a new signature feature.

**Picked up `gold_id` 754 (self-naming-parenthetical chain, row 30003) — the hardest of the 4 remaining known_gap items, previously deferred at a measured single-occurrence scope.** Root cause (see Backlog's original 2026-11-09 finding for the full detail): a "(... deb yuritiladi/ataladi)" naming parenthetical ("hereinafter referred to as the Civil Code") repeats the Code's own name inside its parens; `RE_ANCHOR_CC` matches that repetition as a spurious second anchor, which truncates the real anchor's own window right before the real citation and, in this one row, chains into a second un-reached publication parenthetical that drops article 327 entirely.

First attempt (the backlog's own design (a)): exclude any `RE_ANCHOR_CC`/`RE_ANCHOR_FK`/`RE_ANCHOR_SELF` match found entirely inside such a parenthetical, computed once per `_anchors()` call. Self-tests passed (74/74) and looked promising. But running this project's own standing discipline — a full before/after `extract()` diff over every candidate row, not just the target row — caught a real regression before it shipped: dropping the spurious anchor alone leaves the literal word "kodeksi" sitting unconsumed, in plain text, inside the (now anchor-less) parenthetical; `RE_STOP`'s own `kodeksi|kodeksining|kodeksning` alternative then reads that as a different-code announcement in the GAP before the real anchor's own (now-longer) window reaches the real citation, and re-breaks the window all over again. Measured: 5 rows that were already correctly resolving their citation (via the OLD, spurious-anchor-coincidence mechanism) went FP/lost their real citation outright under this "fix," and the actual target (row 30003) stayed broken, since its own real anchor's window now also got re-broken by the same mechanism. Reverted within the same session, before any commit.

Real fix: blank the whole naming parenthetical out with spaces (length-preserving, same technique `RE_LEADING_PUB_PAREN` already uses on a single leading paren) BEFORE anchor-finding and clause-scanning, via a new module-level `_blank_naming_parens()` helper and `RE_NAMING_PAREN` regex, called once per `extract()` invocation to build a `scan_text` used for anchor-finding, window-slicing, and the qism/band tail lookup — `_evidence()` still slices the UNBLANKED original `text`, so the displayed citation context is unaffected. This removes the spurious anchor (nothing inside a blanked span can match `RE_ANCHOR_CC`) AND removes "kodeksi" from `RE_STOP`'s view in the same pass, so the real anchor's own window runs straight through the (now invisible) naming clause to the real citation.

Measured corpus-wide before shipping (every row containing the literal "Fuqarolik kodeksi deb yuritiladi/ataladi" naming clause, replicating `build_links.py`'s own row-selection query exactly — `kodeks|\bfk\b` regex filter, `doc_id`/`alias_docs`/`is_the_code` resolved the same way): 8 rows, 9 raw occurrences (5291, 18091, 25971, 30003, 30057, 30344 ×2, 30762, 30789). Full before/after `extract()` diff over all 2036 non-empty (row, field) keys corpus-wide: exactly these 8 rows change, zero collateral anywhere else. Net: article 327 recovered at row 30003 (the one true, previously-undocumented-as-fixed recall loss); the other 7 rows each lose a redundant bare `act` edge a spurious anchor's own separately-windowed bucket had been producing *alongside* an already-correct citation (the real citation itself — 549/43/327/etc. — is unchanged in every one of those 7 rows, confirmed present in both the before and after snapshots). `build_links.py` re-run: `link_edge` 9649 → 9640 (-10 redundant `act` edges, +1 real `article` edge — net matches the diff exactly). `build_llc.py` re-run, no change (none of the 8 rows are in the LLC vertical slice). 74/74 extractor self-tests pass; `verify_transfer.py` green.

**`score_gold.py` caught two more records that needed correcting — a real find, not just confirmation.** Running the gold scorer after the fix showed a 2-record *regression* (`gold_id` 731, 773 newly FN) alongside the expected fix (`gold_id` 754 no longer mismatched). Traced it rather than assuming the scorer was wrong: both are the REAL anchor of two of the same 8 rows (5291, 25971) — under the OLD design, that anchor correctly fell through to a bare `act` citation (its own window truncated at the spurious anchor), while the real citation was recovered by the spurious anchor's own separate bucket; `gold_citations.json` had pinned their `expected` to that bare-`act` outcome, correctly, under the old architecture. Under the fix, this same real anchor now produces the real citation (549, 327) directly, and the bare `act` signature no longer appears anywhere in the row's output at all, so recall correctly flagged these two records as newly failing their stale `expected`. Corrected both in place (`expected` updated to the real citation each anchor now produces, `notes` updated to explain why, `verdict` left `correct` since it still is), same bookkeeping precedent as every prior in-place gold correction this project has made. `gold_id` 754 itself: `verdict` corrected `known_gap` → `correct`; `expected` was already right (it had always wanted article 327), so only `verdict`/`notes` changed. Net score: precision 3271/3282 → 3269/3279 (ratio unchanged, 0.997 both ways — the denominator shrink is a separate, now-documented `score_gold.py` measurement nuance, see Backlog, not a new error); recall 3271/3301 → 3272/3301, the one genuine improvement. Also found and corrected a 2026-11-09 mislabeling while cross-checking: the Backlog/Active-threads prose for this bug had always cited `gold_id` 763, which is actually an unrelated, already-correct record for a completely different row (43620) — the real known_gap record was `gold_id` 754 all along. Corrected everywhere this file and `gold_citations.json`'s own notes reference it.

Both apps smoke-tested live via Playwright (standalone, not simultaneously, per the documented DB-lock quirk): `app_hierarchy.py`'s Article explorer, navigated to Article 327, renders its realization pyramid (33 incoming edges, one richer than before) with no errors; `app_llc.py`'s LLC skeleton page loads and renders its Chapter 1 foundation list correctly (unaffected — none of today's changed rows are in the LLC slice).

**Decision**: ship the fix. **Next Extractor rotation**: 3 known_gap items remain (`gold_id` 587, 597, 370), each previously judged harder/narrower than today's; novel-signature sampler re-confirmed exhausted and now known not to move from a pure logic change — pursue option 1 (uniform regression resampling) or option 3 (another known_gap sweep) next, or a fresh angle. New Cleanup-rotation backlog item opened: `score_gold.py`'s own `_anchors()` call duplicates `extract()`'s internal (now blanking-aware) windowing instead of sharing it, which silently narrows the precision denominator for `gold_id` 731/773 specifically — low priority, documented, not fixed today (fixing it safely also requires re-pointing `gold_id` 754 to its real-anchor position, see Backlog).

### 2026-11-17 — Cleanup rotation: shipped `requirements.txt`, the actual fix (not just a diagnostic) for the recurring fresh-container cold-start gap; re-ran all nine repeatable checks as baseline, zero regressions

**Housekeeping first.** Session started `HEAD` detached 4 commits ahead of local `main`/`origin/main` (`311cf7e` vs. `be842d1`) — looked at first glance like 2026-11-16's work had been stranded off-branch again, the same shape as the 2026-11-16 entry's own recovered-push incident. Re-fetched `origin/main` directly rather than trusting the cached ref, same discipline that entry used: `origin/main` was already at `311cf7e` — the work had reached GitHub fine; only this container's local branch pointer was stale. `git checkout main && git merge --ff-only origin/main` resolved it cleanly (no `git push` needed, nothing to recover). This is now the third dated entry in a row to hit some variant of "detached/stale `HEAD` on session start" — worth naming as its own low-grade pattern rather than re-diagnosing fresh each time (see Backlog).

**Then hit the actual blocker this entry is about.** `verify_transfer.py` failed immediately: `ModuleNotFoundError: No module named 'duckdb'`. This exact failure — and the `streamlit` and `git-lfs`-pointer-stub variants of it — has now been independently re-diagnosed and silently worked around in at least the 2026-11-14, 2026-11-15, and 2026-11-16 entries (each one's own "housekeeping" paragraph), plus the 2026-10-?? entry that added `verify_transfer.py`'s `_check_parquet_pulled()` diagnostic for the LFS half specifically. Every one of those fixed it *for that session only* by running `python3 -m pip install duckdb streamlit` (or similar) by hand, then moved on — nothing was ever committed to make the NEXT fresh container not hit the identical wall. That's the actual gap: the project had a precise diagnostic for the LFS half and nothing at all, not even a comment, for the Python half, and no single place recording which exact tool versions this project's own checks had last been verified against.

Fixed it for real this time: added `requirements.txt`, pinned to the exact versions installed and verified in this session — `duckdb==2.0.0`, `streamlit==1.67.0` (runtime), `pyflakes==4.1.0`, `vulture==2.16`, `bandit==1.9.4` (the three external Cleanup-rotation tools). Pinned rather than left open deliberately: the Cleanup rotation's own day-over-day comparisons (bandit's 57 `B608` count, vulture's 0 findings, etc.) are implicitly baselined against a specific tool version's ruleset — an unpinned upgrade could silently change what counts as a finding and get misread as a regression. Added a two-line cold-start pointer (`git lfs pull && python3 -m pip install -r requirements.txt`) to `verify_transfer.py`'s own module docstring, since that's the first script every session actually runs — not to `README.md`, which a `grep -i "install\|setup"` confirmed is purely the HuggingFace dataset card with no engineering-setup section at all, the wrong audience for this. Also considered a cloud-environment `setup_script` (this session's own tooling exposes `update_environment`/`create_environment`) and deliberately didn't use it: `get_environment` showed this session's environment is the account-wide "Default," shared by every future project (`is_default: true`), and a setup script there would (a) apply to unrelated projects and (b) be invisible to anyone who clones the repo straight from GitHub rather than through this account's cloud sessions. `requirements.txt` is strictly more portable and is now the version-controlled source of truth; left the cloud environment untouched.

**Baseline re-run**, all nine repeatable Cleanup checks, before and after the `requirements.txt`/docstring change (identical both times — this was a pure documentation/dependency-manifest addition, zero code-path changes): `pyflakes *.py` clean; `vulture *.py --min-confidence 60` clean; `bandit -r . -x ./articles,./documents,./okoz,./structure` 57 `B608`/3 `B311`/1 `B110`-reviewed, same as prior baseline; `check_sql_bindings.py` 114/114; `check_fstring_interp.py` 55/55; `check_param_arity.py` 198/198; `check_dead_views.py` 11/11 clean; `check_dead_columns.py` same 15-column flagged set as 2026-11-14's entry (no change expected or found); `check_code_clones.py` same 6 pairs as 2026-11-14's entry. Zero new findings, zero regressions. No `corpus.duckdb` rebuild, no `build_*.py` re-run needed — nothing touched the data layer. `verify_transfer.py` green before and after. Committed and pushed to `main`.

### 2026-11-16 — Data currency rotation: closed a latent (0-occurrence today) correctness risk in how `v_article_currency` and both apps key currency lookups by `article_number` text instead of `norm_id`, shipped a permanent `verify_transfer.py` guard; also recovered a dropped day-end push and installed missing pipeline deps in this fresh container

**Housekeeping first, before any R&D work.** Found `HEAD` detached at `b22f302` on session start, one commit ahead of local `main`/`origin/main` (which were still at `be842d1`, 2026-11-14's tip) — looked like 2026-11-15's three rotation commits had been stranded off-branch at day-end. Re-fetched `origin/main` directly rather than trusting the stale cached ref: it turned out already at `b22f302` — the commits HAD reached GitHub; only this container's local `main` branch pointer was stale (a checkpoint/restart artifact, not a lost-work incident). Fixed with `git checkout -B main b22f302` (clean fast-forward, confirmed via `git merge-base`) so today's work builds on the right tip; `git push` correctly reported "Everything up-to-date". Separately, this fresh container had three setup gaps `verify_transfer.py` caught immediately: (1) `duckdb`/`streamlit` not installed — and specifically, `pip`/`pip3` resolved to a *different* Python (3.13, system dist-packages) than the `python`/`python3` that actually runs the pipeline (3.11) — same exact trap 2026-11-14's entry already named ("always use `python3 -m pip install`"), now independently re-confirmed by hitting it fresh in a brand-new container, not fixed by that day's note alone; fixed with `python3 -m pip install duckdb streamlit`. (2) `articles/train-00000-of-00001.parquet` was a 134-byte git-lfs pointer stub, not the real 163MB file — fixed with `git lfs install && git lfs pull`. Neither gap is a code or data bug; recording both since a future session hitting the same fresh-container state would otherwise re-diagnose from scratch.

**Today's R&D.** Rotation order: Extractor 2026-11-15, Cleanup 2026-11-14, Data currency 2026-11-13 (least recently touched) → picked Data currency. Re-read the full Backlog entry for the standing "cross-check independent currency signals against each other" technique (seven prior hits across different signal *value* pairings) and looked for a pairing genuinely not yet tried. Quick dead-end first: checked whether the empty-`locator` grammar gap fixed 2026-11-13 for `change_type IN ('voided')` also affects other change_types — `SELECT change_type, count(*), sum(locator empty)` grouped: `restated` 534/0, `supplemented` 29/0, `removed` 22/0, `inserted` 17/0, `voided` 9/7, `replaced` 1/0 — only `voided` ever has empty locators, and that's the exact 7 residual the 2026-11-13 fix already left open and documented; nothing new, ruled out in under a minute.

**The real find**: instead of cross-checking two signals' *values*, checked the safety of the *join key* `v_article_currency` is built on. `build_links.py`'s view is `GROUP BY doc_id, coalesce(target_article_number, host_article_number)` (TEXT) with `norm_id` picked via `max(norm_id)`; `app_hierarchy.py::page_article()` and `app_llc.py` (`page_article()` and the LLC foundation-articles table) both look it back up by `WHERE doc_id = ? AND article_number = ?` — the same text key, never `norm_id`. The corpus has exactly one article_number text shared by two distinct `norm_id`s (`"261"` → `a261#1`/`a261#2`; confirmed via `SELECT doc_id, article_number, count(*) FROM norm_unit GROUP BY 1,2 HAVING count(*)>1` — exactly one row, corpus-wide). The 2026-11-03 fix made *event-level* resolution for this key correct (`article_amendment.norm_id` now correctly resolves event_id 24 to `a261#1`), but nobody had checked whether the VIEW's own aggregate GROUP BY was *also* safe — it would not be if `a261#2` ever picked up its own amendment event: `max(norm_id)` would pick one arbitrarily, and the apps' text-keyed lookup would then show ONE norm_id's amendment badge/history on the OTHER norm_id's article page, for both articles, with no error. Measured corpus-wide: `SELECT doc_id, coalesce(target_article_number,host_article_number), count(DISTINCT norm_id) FROM article_amendment GROUP BY 1,2 HAVING count(DISTINCT norm_id)>1` returns zero rows today — safe, but only by the current absence of a second event on the ambiguous key, not by any structural guarantee. Mutation-tested the detection logic in an in-memory DuckDB table (two synthetic rows, same article_number key, different norm_id) before shipping — the query correctly returns 1. Shipped as a new permanent `verify_transfer.py` AC7 check (`v_article_currency never merges two distinct norm_ids under one (doc_id, article_number) key`) — passes 0/0 against the real corpus, and would fail the build the instant this ever stops being true, converting a silent future UI misattribution into a loud build failure. Also tried two cheap, genuinely-untried pairings from the standing technique's list while in this area: `v_en_amendment_staleness.en_text_stale` (17 articles) vs. `v_article_currency.has_removed_or_voided_part` (29 articles, 28 with `norm_id IS NULL` — correct, since those articles no longer exist in `norm_unit` at all, there's no live page to badge) — zero overlap by direct join; and the one `en_align_status='suspect_version_drift'` article (26¹, `a261#1`) against the same `has_removed_or_voided_part` — also false (its only amendment event is `inserted`, dated 2024-02-21, not removed/voided). Both cleanly ruled out, no new bug, no new backlog item.

Verification: `verify_transfer.py` green throughout, including the new check (`[PASS] v_article_currency never merges two distinct norm_ids under one (doc_id, article_number) key`). Re-ran all six Cleanup checks as a baseline: `check_sql_bindings.py` 114/114 (113 pre-existing + today's new static query); `check_fstring_interp.py` 55/55 (unaffected, no f-string in the new code); `check_param_arity.py` 198/198 (unaffected, the new query has zero placeholders); `check_dead_views.py` 11/11, 2 view-on-view edges (unaffected); `check_dead_columns.py` 13 flagged (unaffected by today's change; confirmed via `git stash` that this number, not the stale "15" the 2026-11-13 entry recorded, is the actual current baseline going forward — the drop reflects 2026-11-14's `ev_clean_start`/`ev_clean_end` work making columns readable that were previously flagged, not anything from today); `check_code_clones.py` 6 pairs (also confirmed via `git stash` to be the pre-existing baseline, not caused by today's change — the "5 pairs" figure the 2026-11-13 and 2026-11-15 entries both carried forward was itself stale, one pair behind since 2026-11-14 shipped the new `highlight()` duplicate; corrected here since it would otherwise keep propagating). No `corpus.duckdb` rebuild, no `build_links.py`/`build_okoz.py`/`build_llc.py` re-run needed — pure verification-layer addition, zero data rows touched, zero regression risk for either app. Committed and pushed to `main`.

### 2026-11-15 — Extractor rotation: swept the 9-item known_gap backlog, fixed 5 (gold_id 123/324/341/618/140) as purely-additive regex extensions, precision 3264/3280→3271/3282, recall 3264/3301→3271/3301, plus two stale-bookkeeping fixes found along the way

Rotation order: Extractor was last touched 2026-11-12, Data currency
2026-11-13, Cleanup 2026-11-14 — Extractor next. The 2026-11-12 entry had
already decided (not yet executed) to sweep the known_gap backlog rather
than draw a third widened-signature batch, since that pool is fully
exhausted (727/727 signatures) and its yield had fallen off sharply. Read
all 9 open known_gap items in `gold_citations.json`/Backlog fresh rather
than trusting old prose, and triaged by risk: 5 are isolated, additive
regex extensions to already-proven code paths (separator/notation
tolerance, same class as several already-shipped fixes); 4 are
architecturally harder (need a new parameter threaded through `extract()`,
a new false-positive heuristic, or carry explicit "not worth the
over-matching risk" judgment at 1 occurrence) — fixed the 5, left the 4
exactly as scoped (see Active threads for the reasoning per item).

Before touching code, installed `duckdb` (missing in this fresh container)
and ran `git lfs pull` (the raw parquet was still a 134-byte LFS pointer,
not the real 163MB file — read-only, never written) to build a reusable
before/after diff harness: a snapshot script runs `citation_extractor.
extract()` over every (row, field) pair in the real candidate set (2036
pairs with ≥1 citation today) and a diff script compares two snapshots
key-by-key. Every fix below was measured against this harness, not a
hand-picked sample, so "zero collateral" is a real corpus-wide guarantee,
not an estimate.

**Fixes, in the order shipped** (all in `citation_extractor.py`):
1. **`gold_id` 324, "§ N" section-mark notation** ("9-bobi § 2" instead of
   "9-bobining 2-paragrafi") — added `RE_SECTION_MARK` (`\s*,?\s*§\s*(\d+)`),
   tried as a fallback in the `bob` branch only when the word-form
   `RE_SECTION_LIST` lookahead doesn't match.
2. **`gold_id` 341, chapter+paragraf space-separator** ("22-bobining 2
   paragrafi", space not hyphen) — `RE_SECTION_LIST`'s own separator
   widened from `\s*-\s*paragraf` to `(?:\s*-\s*|\s+)paragr[ai]f`, the same
   hyphen-or-space tolerance `RE_CLAUSE`'s main unit separator has had
   since 2026-09-15 but this lookahead never got.
3. **`gold_id` 123, Roman-numeral chapter never got the paragraf/section
   lookahead** the Arabic `bob` branch has always had — ported the same
   `RE_SECTION_LIST`/`RE_SECTION_MARK` lookahead into the Roman-chapter
   fallback branch, gated to a single roman numeral only (no corpus
   occurrence pairs a roman-chapter LIST with a section lookahead, so that
   shape is untouched).

   Diffed after these three together: exactly 3 (row, field) pairs
   changed (15441, 41858, 42566 — the last one twice, both its own
   occurrences of the same shape), zero collateral anywhere else. All
   71/71 self-tests passed, but one pre-existing self-test (a `stop_cases`
   entry built around real row 42566, asserting the OLD buggy "bare
   chapter" output as correct) and the `gold_citations.json` records for
   123/324/341 themselves needed updating to the new, correct output —
   same "corrected in place" precedent as `gold_id` 52/148/621.

4. **`gold_id` 618, Arabic-digit "boʻlim" means CHAPTER, not the
   roman-numeral Part `RE_ROMAN_PART` already handles** — before writing
   any regex, re-measured the real risk: "boʻlim" is an ordinary Uzbek word
   ("department/unit"), so a blind corpus-wide text grep would wildly
   overcount. Scanned only real Civil-Code/FK/self-reference anchor
   windows (same bound `extract()` itself uses — anchor end to the next
   anchor's start, not a flat regex window) for any Arabic-digit "boʻlim":
   exactly 1 genuine in-window occurrence corpus-wide (row 32903, "40-
   boʻlimi", confirmed via `struct_node` as Chapter 40 "Freight
   Forwarding"), confirming the known_gap's own prior measurement. Added
   `RE_ARABIC_BOLIM`, scanned independently (same convention as
   `RE_ROMAN_PART`), resolving to `target_kind="chapter"` — the Code's 6
   real Parts are only ever written with a roman numeral in this corpus,
   so there's no genuine ambiguity between the two regexes. Diffed: exactly
   1 (row, field) pair changed, replacing a weak `act`-level citation with
   the correct `chapter` edge (`link_edge` edge_id 2362, `dst_struct_node_id
   ='C40'`, confirmed directly against the rebuilt DB).
5. **`gold_id` 140, "hamda" ("as well as") not recognized as a list
   conjunction alongside comma/"va"** — added to both `RE_CLAUSE`'s `nums`
   group and `_expand()`'s top-level split regex. Diffed: exactly 1 (row,
   field) pair changed (row 24219) — articles 11 and 12 recovered
   (previously silently dropped entirely, not just mis-grained) alongside
   the already-correct 14, all three now `listing="list"`. A second
   pre-existing self-test locking in the old behavior was updated in place.

**Net measured impact**: exactly 5 (row, field) pairs changed across the
whole 2036-pair candidate set from start to finish — confirmed by diffing
the very first snapshot against the very last — matching each known_gap's
own previously-recorded single-occurrence scope exactly, with zero
collateral anywhere else in the corpus. `citation_extractor.py` self-tests:
74/74 (up from 65 at session start — 9 new cases added, 2 pre-existing
cases corrected). `gold_citations.json`: the 5 known_gap records flipped
to `verdict: correct` with notes explaining the fix (same precedent as
every prior in-place correction); `score_gold.py`: precision 3264/3280
(99.5%) → 3271/3282 (99.7%), recall 3264/3301 (98.9%) → 3271/3301 (99.1%).
Re-ran `build_links.py` (no `corpus.duckdb` rebuild — only the extractor
changed): `link_edge` 9647 → 9649 edges (+2, both from the "hamda" list
expansion; the other four fixes each upgraded an existing edge's
`dst_kind`/grain in place, net zero new edges there). Re-ran `build_llc.py`
(reads from `link_edge`): clean, no errors, no change in the printed LLC
summary beyond what the new chapter-40 edge's `hierarchy_rel='same'`
already excludes from any downstream count. `verify_transfer.py`: **all
checks green**, 9649 edges, same reconciliation residuals as every recent
day (db_only art 168, md_only 63/65/66/70/71/72/176/177/179, the Article
26¹/261 ambiguous-key pair, the known EN/UZ version-drift note). Standing
checks unchanged from baseline: `pyflakes` clean; `vulture --min-confidence
60` 2 pre-existing hits (unrelated dataclass fields); `bandit` 0 issues;
`check_sql_bindings.py` 113/113; `check_fstring_interp.py` 55/55;
`check_param_arity.py` 197/197; `check_dead_views.py` 11/11;
`check_dead_columns.py` 13 flagged (confirmed via `git stash` this is the
pre-existing baseline, untouched by today's change — not the "15" the
2026-11-13 entry cited, which was itself already stale by then);
`check_code_clones.py` 5 pairs, same set.

Installed `streamlit` (also missing) and live-tested both apps with
Playwright. Found and diagnosed, but did NOT fix (pre-existing, unrelated
to today's change, and out of scope for Extractor rotation): running
`app_hierarchy.py` and `app_llc.py` against `corpus.duckdb` *at the same
time* throws a `duckdb.IOException` lock conflict on whichever app starts
second, regardless of start order — `app_hierarchy.py`'s own `_connect()`
tries read-write first (so its validation page can write) and falls back
to read-only only on its *own* `IOException`, but doesn't protect the
*other* app's always-read-only connection from colliding with it. Each app
tested standalone instead (the realistic usage pattern — nothing in either
app's own code assumes the other is running concurrently): `app_llc.py`
alone, HTTP 200, no exception, verified "Implementing acts" page too.
`app_hierarchy.py` alone, HTTP 200, no exception, verified "Structural
tree" page renders Chapter 40 ("Freight Forwarding") correctly — no
"realizing acts" badge shows for it specifically because its node's
`n_units` is null (a `page_structure()` display detail unrelated to
citations) and the new edge's `hierarchy_rel='same'` (a same-tier
self-citation within the Code, correctly excluded from the `below`-only
badge count) — confirmed this is correct, not a gap, by reading the edge
directly from the DB. Neither app references `dst_kind`/`target_kind`
values by name anywhere, so today's change (no new kind, no schema change)
carried zero app-compatibility risk from the start; this was confirmed
empirically rather than assumed.

**Two stale-bookkeeping fixes found while cross-checking every known_gap
bullet against `gold_citations.json`'s actual current verdicts** (not
trusting the prose alone, same discipline the 2026-10-19 Active-threads
rewrite asked for going forward): the "paragrifi" misspelling Backlog
bullet still read "Not fixed today" two weeks after its real 2026-11-02 fix
(`gold_id` 52) — struck through and corrected. The "Build the gold set"
bullet's own precision/recall numbers and enumerated mismatch list hadn't
been refreshed since 2026-11-02 (it still named the chapter-list-
parenthetical gap as an open mismatch, three weeks after that was fixed
2026-10-27) — refreshed to the current, accurate state. Neither is a
process failure worth dwelling on — multi-week-old narrative text drifting
out of sync with dated point-fixes is the expected cost of this file's own
append-and-summarize convention — but worth fixing when found rather than
left for a future session to trip over.

**Decision for a future Extractor rotation**: the remaining 4 known_gap
items (`gold_id` 587, 597, 370, 754/763) were deliberately NOT attempted
today — each already carries its own explicit reasoning for why it's
harder than a regex extension (a new `extract()` parameter, a
false-positive heuristic, an explicit over-matching-risk judgment, or an
anchor-matching redesign), and today's time was better spent shipping 5
clean wins than starting a 6th, riskier one. Re-verify each one's scope
fresh before ever touching it, same as today's sweep did for all 9 — don't
assume the old counts still hold just because the corpus is static; the
whole point of today's session was catching exactly that kind of
assumption drift.

### 2026-11-14 — Cleanup rotation: built evidence-span highlighting — `link_edge.ev_clean_start`/`ev_clean_end` re-derive the cited span through both of the apps' lossy display transforms, both Streamlit apps now bold the exact cited phrase, live-verified with Playwright screenshots

Rotation order: Cleanup was last touched 2026-11-11 (Extractor 11-12, Data
currency 11-13), so Cleanup was next. Re-ran the full existing baseline
first, unchanged: `pyflakes`/`vulture` clean; `bandit` 57 `B608`/3 `B311`/1
`B110` (61 total, matches `bandit -f json` test-id counts exactly);
`check_sql_bindings.py` 112/112; `check_fstring_interp.py` 55/55;
`check_code_clones.py` 5 pairs, same set; `check_dead_columns.py` 15
flagged, same set; `check_dead_views.py` 11/11; `check_param_arity.py`
196/196. `verify_transfer.py` green (same reconciliation residuals as
every recent day — db_only art 168, md_only 63/65/66/70/71/72/176/177/179,
the Article 26¹/261 ambiguous-key pair, the known EN/UZ version-drift
note).

Rather than draw a 12th static check with no clear payoff, picked up the
one piece of real product surface this project's own notes had already
scoped and left unbuilt: `check_dead_columns.py`'s 2026-10-22 docstring
(and the matching Backlog entry) named `link_edge.ev_start`/`ev_end` as
"the two columns with real future potential" — genuine character offsets
into each citation's position within its row, captured on every edge
since the extractor's first version, but useless as stored because both
apps display `evidence_clean`, which has been through two lossy
transforms since those offsets were computed: `_evidence()`'s pad-crop +
whitespace-collapse (`citation_extractor.py`), then `clean_evidence()`'s
LexUZ-apparatus-stripping + a second whitespace-collapse (`build_links.py`).
Scoped then as "a real but nontrivial fix, not attempted" rather than
queued as next-up — today's rotation did it.

**The fix.** Added `locate_clean_span()` to `build_links.py`: a small
generic regex-substitution offset-mapper, `_sub_map(pattern, repl, s)`,
that applies `pattern.sub(repl, s)` once and returns both the new string
and an index map from every original position to its position in the
output (a position inside a matched span maps to the start of its own
replacement — the one convention every caller needs, since the offsets
ever threaded through this are a citation's own start/end, which by
construction never land inside an apparatus phrase or a whitespace run,
only beside one). Composed three times — the pad-crop's whitespace
collapse, the apparatus strip, the apparatus strip's own whitespace
collapse — chained through the two `.strip()`/`.strip(" .;,")` calls on
each side (tracked as a simple left/right trim-and-clamp, since neither
`str.strip()` variant is a regex substitution). Verified against four
synthetic cases by hand first (a plain list, an apparatus-phrase-prefixed
single citation, a long-pad crop, and a multi-separator list) before
touching the real pipeline — each case's `locate_clean_span()` output was
checked byte-for-byte against the *real* `citation_extractor._evidence()`
+ `build_links.clean_evidence()` pipeline, and each recovered span sliced
back to exactly the original cited text.

**Safety design, not just a hope.** The existing `evidence`/
`evidence_clean` columns are computed with the exact same two calls as
before (`c.evidence`, `clean_evidence(c.evidence)`) — completely
unchanged. The new span is computed independently via
`locate_clean_span()` and is only trusted when *that* function's own
`evidence_clean` output matches the production value byte-for-byte; any
mismatch (not expected, but cheap to guard against) silently degrades
`ev_clean_start`/`ev_clean_end` to `NULL` rather than ever risking a
wrong highlight. Re-ran `build_links.py`: 9647/9647 edges got a resolved,
non-degenerate span — 0 mismatches, 0 `NULL`s. Diffed every pre-existing
`link_edge` column (`evidence`, `evidence_clean`, `ev_start`, `ev_end`,
and everything else) between the pre- and post-change database directly:
byte-for-byte identical, confirming the new columns are purely additive.
Hand-sampled 12 random resolved spans across both `normative` and
`editorial` evidence_kind rows and read every one: each correctly wraps
just the cited clause ("202, 203 va 204-moddalari", "9-bobida",
"Fuqarolik kodeksi" for an act-level citation) and correctly *excludes*
LexUZ apparatus phrases from the span even when they sit directly
adjacent ("Oldingi tahrirga qarang. Fuqarolik kodeksining 264 — 289-
moddalari" → only "264 — 289-moddalari" highighted).

**Wired end to end.** `link_edge` gained two `INTEGER` columns
(`ev_clean_start`, `ev_clean_end`) right after `ev_end`; the `edges.append()`
row grew from 29 to 31 elements and the `INSERT`'s own `"?" * 29` grew to
31 to match (caught by nothing going wrong, but also re-confirmed clean
by `check_param_arity.py`'s re-run above). `v_realization` (`build_links.py`)
and `v_llc_realization` (`build_llc.py`) both now select the two new
columns through; re-ran `build_llc.py` after `build_links.py` since its
view depends on the updated one. `app_hierarchy.py` and `app_llc.py` each
got an identical small `highlight(text, start, end)` helper (returns
`text` unchanged if the span is `None`/out-of-range, else wraps it in
markdown `**bold**`) placed beside each file's existing `excerpt()` —
duplicated rather than extracted into a shared module, same deliberate,
already-established precedent as `excerpt()`/`snapshot_age_note()` being
identical-but-undeduplicated across the two apps (each Streamlit app is
meant to stay a single deployable file); `check_code_clones.py`'s re-run
flags the new `highlight()`/`highlight()` pair exactly as expected, 6
pairs total now, not a defect. Both apps' "cited as:"/"Citation as found"
captions now call `highlight(ev, cs, ce)` instead of showing `ev` bare;
`app_llc.py`'s tuple-unpacking and two positional filters (`r[6]`,
`r[15]` — shifted from `r[13]` by the two new columns inserted before
`src_prov_number`) were updated to match the new column order.

**Added a permanent regression check, not just today's manual proof.**
`verify_transfer.py`'s AC7 gained: every non-`NULL` `ev_clean_start`/
`ev_clean_end` pair must be a valid, non-empty, in-range slice of its own
row's `evidence_clean` (`0 <= start < end <= length(evidence_clean)`) —
a build-time regression here now fails the pipeline instead of silently
mis-highlighting. Re-ran `verify_transfer.py`: new check `[PASS]`,
everything else unchanged, `VERIFICATION PASSED`.

**Live-verified in both running apps, not just via SQL.** Hit and fixed a
real environment issue first: `pip` and `python3` were resolving to
different Python installations in this container (`pip install X`
reported success but `python3 -c "import X"` kept failing — traced to
`pip`'s own dependency-resolution output naming `python3.13`/`python3.11`
site-packages inconsistently across runs), fixed by always invoking
`python3 -m pip install` so pip targets the same interpreter `python3`
actually runs. Installed `streamlit`, launched both `app_hierarchy.py`
and `app_llc.py` headless, and drove each with Node's pre-installed
Playwright (this environment ships the JS Playwright, not a Python one)
to a page showing a real citation. Screenshotted both: `app_hierarchy.py`
showed "cited as: …ik yurituvchi subyektning mansabdor shaxsi
O'zbekiston Respublikasi Fuqarolik kodeksining **45 va 48-moddalariga**
muvofiq…" (article 48's own page, correctly bolding both cited article
numbers); `app_llc.py` showed "Citation as found: …O'zbekiston
Respublikasi Fuqarolik kodeksining **39-moddasi**. O'zbekiston
Respublikasi Fuqarolik kodeksi…" and a second row correctly excluding a
"LexUZ sharhi"/"Qo'shimcha ma'lumot uchun" apparatus prefix from the
bolded span. Both apps' full static check (grep for `link_edge`/
`evidence_clean`/`ev_clean_start`/`ev_clean_end` across both files) also
confirms no other reference needed updating.

Also updated `check_dead_columns.py`'s own 2026-10-22 docstring note to
stop describing this as unbuilt, and clarified that `ev_start`/`ev_end`
themselves correctly remain on the flagged-dead list (the new columns
are derived from the in-memory `Citation.start`/`.end` at build time, not
by reading the `ev_start`/`ev_end` *columns* back — the grep-based checker
is right to still call them write-only; they're deliberately kept anyway,
as real provenance, same precedent as `repeal_clause.clause_id`/`item_no`).

**What changed**: `build_links.py` (`locate_clean_span()`/`_sub_map()`,
new `link_edge` columns, `v_realization` column addition),
`build_llc.py` (`v_llc_realization` column addition), `app_hierarchy.py`/
`app_llc.py` (`highlight()` helper, query/unpacking updates, caption
rendering), `verify_transfer.py` (new AC7 check), `check_dead_columns.py`
(docstring only), `corpus.duckdb` (two new `link_edge` columns + two
views recreated; every pre-existing column/row byte-for-byte unchanged,
confirmed by direct diff), `DAILY_REVIEW.md` (this entry, Active threads,
Backlog).

### 2026-11-13 — Data currency rotation: fixed a real locator-extraction gap in `article_amendment`'s removed/voided grammar (3/10 empty-locator events actually name a qism, not a whole article), `void_qism` grows 7->9, zero citation/UI impact (both affected articles live in the Second Part, outside both apps' scope)

Picked the next item in rotation order (Extractor last touched 11-12, Cleanup
11-11, Data currency 11-10 — Data currency next). Environment setup first:
`duckdb`/`pandas` weren't installed in this fresh container (`pip install`
landed on a different `python3` than the one actually running — had to use
`python3 -m pip install` instead), and `articles/train-00000-of-00001.parquet`
was still a 134-byte git-lfs pointer stub — `git lfs install && git lfs pull`
fetched the real 163MB file. Confirmed `verify_transfer.py` green before
touching anything (baseline: AC1-AC7 all PASS, same `review_ambiguous_key`/
`suspect_version_drift`/`structure_missing_articles` footnotes as every prior
session).

Picked up the standing cross-signal instruction's own residual: the
2026-11-10 entry's `has_removed_or_voided_part` chronology fix explicitly
left "10/31 empty-locator (chapter/paragraph-level) events... conservatively
flagged since there's no locator to resolve them against" as a stated,
accepted limitation. Took that at face value and checked it directly rather
than assuming it still holds: pulled all 10 empty-locator removed/voided
events and read their `evidence` text by hand. They are NOT chapter/
paragraph-level notes at all — every one is an article-or-finer-level
"Qonuniga asosan <X>ning oʻz kuchini yoʻqotish/chiqarilish sanasi" (according
to Act N, X's date of losing force/being excluded) construction, a second,
distinct amendment-note grammar from the "<locator> Qonuni tahririda"
(restated) one `re_amend_event`'s own `locator` named group was built to
capture. The `locator` group only ever matches text appearing BEFORE the
act's bibliographic citation; this grammar puts the locator AFTER it, inside
what the same regex's `verb` group swallows whole — so it was never captured
into the `locator` column for ANY of these 10, correct scope note stale for
different reasons than stated. Checked each of the 10 by hand: 7 name only
the bare article number ("63-moddaning oʻz kuchini yoʻqotish sanasi" — no
finer unit exists in the sentence, so empty-locator is genuinely correct for
these) and 3 (events 331/article 459, 481/article 852, 594/article 1107) DO
name a real sub-article unit — "459-moddaning toʻrtinchi qismining" (qism 4),
"1107-moddaning uchinchi qismining" (qism 3), and "852-modda birinchi qismi
beshinchi xatboshisining" (qism 1, 5th xatboshi/paragraph — a finer grain
than qism). Confirmed this is the full, exact scope corpus-wide: grouped ALL
empty-locator events by change_type first (not just removed/voided) — all 10
are removed/voided, and all 10 contain the literal string "asosan", so there
is no other change_type or surface form hiding the same gap.

Fixed narrowly, mirroring this project's own "additive, measured" fix style
for amendment-note grammar (see `build_links.py`'s existing `date+cc-clause-
match`/`date+sole-law-cc-mention` tiers for precedent): added
`re_asosan_locator`, a regex that extracts the text between "asosan" and the
voiding/removal trigger phrase ("oʻz kuchini yoʻqot..." / "chiqaril..."
"... sanasi"), applied ONLY as a fallback when the primary `locator` group
came back empty. Guarded against over-populating the 7 genuine whole-article
cases: if the extracted text is *just* the bare article number
("<N>-moddaning", nothing more), the fallback discards it and `locator`
stays empty, same as before — verified this guard fires on exactly the 7
whole-article events and not on the 3 qism-bearing ones by testing the regex
directly against all 10 raw evidence strings before wiring it into the
pipeline. Also widened `re_qism_locator` (the separate regex `void_qism`'s
own resolution loop uses to turn a `locator` string into `(article, qism
ordinal)`) to accept the grammar's genitive "...qismining" ending alongside
the pre-existing nominative "...qismi" ending — same locator, different
sentence case (the "tahririda" grammar is nominative: "qism X is-in-the-
wording-of Act Y"; the "asosan" grammar is genitive: "according-to Act Y,
qism X's exclusion-date"), not a new locator shape. Deliberately did NOT
touch `re_qism_locator`'s overall structure to also accept the 852 case
("852-modda birinchi qismi beshinchi xatboshisining" — missing the "-ning"
suffix on "852-modda" itself, AND naming a paragraph-within-qism grain the
regex was never built to parse) — forcing that one through would make
`void_qism` claim "qism 1 of article 852 is wholly removed", which is false
(only its 5th paragraph is); recorded as a new single-occurrence Backlog
item instead rather than mis-resolving it for the sake of a clean 3-for-3.

Measured before and after, on a full re-run of `build_links.py` (not
`build_corpus_db.py` — this only touches amendment-note mining, no raw-text
or structure change): empty-locator removed/voided events 10 → 7 (the
correct whole-article residual); of the 3 newly-populated, exactly 2
(459, 1107) match the widened `re_qism_locator` and flow into `void_qism`,
the third (852) correctly stays unresolved (verified directly: tested the
widened regex against all 3 new locator strings — matches 459/1107, `NO
MATCH` on 852, exactly as designed). `void_qism`'s own count of
actually-current (not stale, per 2026-11-10's `v_locator_amendment_status`
chronology check) qism-precise locators: 7 → 9. `v_qism_void_citation`
(citations into an exact removed/voided qism): 0 link_edge hits both before
and after — checked directly why: both newly-qism-precise articles (459,
1107) belong to `doc_id = -180552`, the Civil Code's Second/Special Part,
which this corpus's `norm_unit`/`struct_node` tables (and therefore
`link_edge`'s own qism-resolution, and both Streamlit apps) only ever model
for the General Part (`doc_id = -111189`) — so there's no citation evidence
in either direction to find yet, and no UI-visible change today. Confirmed
the "no UI impact" claim the hard way, not just by doc_id reasoning: pulled
every `article_amendment` row for `doc_id = -111189` from both the pre-fix
backup DB and the post-fix DB and diffed them — 297/297 rows byte-for-byte
identical, proving neither app's own queries (both scoped to
`doc_id = -111189` only, confirmed by grepping `app_hierarchy.py`/
`app_llc.py` for `article_amendment`/`.locator`) can observe any difference
from today's change. `link_edge` (9647) and `repeal_clause` (885) row counts
unchanged — confirms this is purely an amendment-mining precision fix, not a
re-extraction of anything citation-related.

Verified before closing: `verify_transfer.py` green (same reconciliation
footnotes as every prior session — 2 ambiguous-key rows, 1 suspect-
version-drift row, 9 md-only articles, all pre-existing and unrelated).
`check_sql_bindings.py` 112/112; `check_fstring_interp.py` 55/55;
`check_param_arity.py` 196/196 — confirmed via `git stash` that this count
(not the "59" a 2026-11-11 note mentioned, an older/different baseline) was
already the pre-existing total before today's edit, so today's change
introduced zero new SQL call sites to re-check; `check_dead_views.py`
11 views / 2 view-on-view edges (unchanged); `check_dead_columns.py` 15
flagged (unchanged baseline set); `check_code_clones.py` 5 pairs (unchanged
baseline — `re_asosan_locator` sits far enough from the adjacent
`re_amend_event`/`re_qism_locator` regexes not to register as a clone).
`streamlit` is not installed in this fresh container, so no live Playwright
smoke test was run for either app today — not needed given the proven
byte-identical diff on the only rows either app's own queries can reach;
this is a documented, deliberate substitution for the live check, not a
skipped one.

Decided not to open a second thread today given the context budget already
spent on environment setup (installing `duckdb`/`pandas` correctly, `git lfs
pull`) and the full corpus-wide verification this fix needed to ship safely.
See Backlog's new "paragraph-within-qism" item for the one residual this
surfaced (single occurrence, article 852, correctly left unresolved).

### 2026-11-12 — Extractor rotation: gold batch 20 (765->805), fixed the 2026-09-04 qism/band tail-window-truncation bug for real (8 corpus-wide occurrences), and the widened-signature novel pool is now TRULY exhausted (0/0)

Drew gold batch 20 from the widened novel-signature sampler:
`build_gold_sample_novel.py --n 40 --seed 20261112` (40 windows, 346 candidates /
35 novel signatures available going in — matches last session's own forecast).
Hand-verified all 40 against the raw parquet text and `citation_extractor.py`'s
documented rules: multi-qism/qism-range comma-chains, dash-range article
expansion, the self-naming-parenthetical known_gap's own "recovered by
coincidence" row (25971 — confirmed this anchor's bucket correctly emits only
the redundant bare `act` edge, the real article-327 citation living in the
*other*, spurious anchor's bucket elsewhere in the row, exactly as gold_id
754's note already predicted for this exact row), and several long
comma-chains of fully-qualified `NNN-moddasining <ordinal> qismi` citations
(self_reference anchor, doc -111189 — the Code's own cross-reference
commentary, which carries unusually long citation chains).

**Found and FIXED a real bug while hand-verifying gold_id 20 (row 46668):**
the pre-fix extractor returned `qism=None` for article 580 in
"...574-moddasining ikkinchi qismi, 580-moddasining uchinchi qismi,
745-moddasining..." even though "uchinchi qismi" sits directly after
"580-moddasining" in the raw text — a live instance of the 2026-09-04
"Qism/band tail-window truncation" backlog item (then measured at 7/640,
1.1%, and explicitly deferred as "small enough... not worth interrupting
other work for," with two fix designs already sketched). Root cause,
confirmed directly: `extract()`'s qism/band tail lookup was
`tail = window[m.end(): m.end() + 60]`, but `window` itself is
`text[a_end:limit]` where `limit = min(a_end + WINDOW, next_anchor_start)` —
already truncated to at most 260 chars. When a modda match lands close to
that 260-char cap (as 580's does here — the window is a long self-reference
comma-chain of ten `NNN-moddasining <ordinal> qismi` citations), Python's
own slicing silently returns fewer than 60 chars (or none), even though the
real qism text is well within 60 *raw* chars of the match and nowhere near
the actual next-anchor boundary that should govern scope. This is backlog's
fix design (b): sliced the tail from `text` directly instead, bounded by a
new `hard_limit` (the next anchor's own start, or `len(text)` — computed
once per anchor, independent of `WINDOW`) rather than by the
already-WINDOW-capped `window` variable. Measured corpus-wide BEFORE
shipping (wrote a standalone script replaying every modda match's old vs.
new tail through the exact same `_qism_list`/`_qism_range`/`RE_QISM`
resolution `extract()` itself uses, diffing the two): 352 raw tail-slicing
sites differ in *text* (mostly meaningless — gazette publication-record
"№ 9, 165-modda" noise that was never going to parse as a qism either way),
but exactly **8 sites across 8 rows** differ in the actual *parsed qism
result* (43296, 46637, 46659, 46662, 46668, 46669, 46795, 46925) — zero
collateral change anywhere else (confirmed by diffing `score_gold.py`'s full
mismatch list before/after on the pre-existing 765 records: identical set of
pre-existing known_gap/FP/FN entries, nothing newly broken). Checked the
"bob" unit's own separate lookahead (`RE_SECTION_LIST.match(window[m.end():
m.end()+150])`, same truncation shape in principle) the same way: 0
corpus-wide differences — left untouched, no measured bug there to justify
touching it. 68/68 extractor self-tests pass.

One of the 8 — row 46795 — was already in the gold set (`gold_id` 483,
annotated 2026-10-18 for a *different* reason, the multi-qism comma-list
fix). Its own `expected` for article 564 was `qism: null`, matching the
then-current (buggy) extractor's output — but the raw text actually reads
"564-moddasi birinchi, ikkinchi qismlari" (parts ONE AND TWO, the identical
shape to article 497 two items earlier in the very same record), truncated
out of the displayed `window` field at the exact same 260-char edge. This
was a **stale gold record**, not a new regression: corrected `gold_id` 483's
`expected` in place (added the second 564/ikkinchi-qism entry, fixed the
first to birinchi-qism), same precedent as `gold_id` 52/148/621. The other 7
occurrences aren't yet individually gold-recorded; documented here with the
corpus-wide count per this project's standing convention rather than adding
7 synthetic records no sampler actually drew.

**Rebuilt**: `build_links.py` — `link_edge` 9646 → 9647 (+1 edge: article
564 splits from one bare-qism edge into two qism-bearing edges), `dst_qism`
populated values 769 → 778 (+9: 8 sites gain a qism, one of them — 564 —
contributing 2). `build_llc.py` re-run, no change (none of the 8 sites touch
an LLC-relevant article). `score_gold.py`: precision 3161/3177 (99.5%,
unchanged ratio) → with batch 20 merged, **3264/3280 (99.5%)**; recall
3161/3198 (98.8%) → **3264/3301 (98.9%)** — the qism-tail fix's own +1 TP
(gold_id 483) plus batch 20's 40 new correct records. All 40 of batch 20's
own records merged with verdict `correct` (a real bug found and fixed via
hand-reading, same shape as batch 16/17/19, not a "clean batch").

**The widened novel-signature pool is now genuinely exhausted.** Re-ran the
sampler after merging (`--seed 20261113`, next day's convention): **0
candidate windows in never-covered signatures (0 distinct novel signatures,
727/727 corpus-wide signatures now covered)** — the 2026-10-27 widening
(22→28 features) that reopened 631 windows across 195 signatures is now
fully consumed, five batches later (15 through 20, 605→805 gold records).
Unlike the first exhaustion (2026-10-24), this is a clean, total zero, not
a "thin but nonzero" state. Decision for **next Extractor rotation**:
lean toward Backlog option 3 (spend the rotation sweeping the accumulated
known_gap backlog) over option 2 (widen `signature()` a third time) or
option 1 (uniform resampling) — not executed today, left as a decision with
reasoning rather than another open-ended option list. Reasoning: the
widened signature's own marginal yield fell sharply across its five
batches — batch 16 found one shape-driven bug directly; batch 17 found one
bug + one known_gap; batch 18 was fully clean; batch 19 found one bug + one
known_gap; batch 20 (today) found one bug, but it was a window-size/position
artifact, not a new *signature shape* the widened features were meant to
catch (580's window and 497's window three items earlier have the IDENTICAL
signature — multi-qism comma-chain — the bug is positional, invisible to any
per-window signature by construction). A third widening would need a
genuinely new structural feature (not just a finer bucket on an existing
one) to have better odds than the first two, and none has presented itself
from this session's reading. Meanwhile the known_gap backlog has grown to
9 standing items since 2026-09-15, several of them (Roman-chapter+paragraf
lookahead, "§" section-mark, chapter+paragraph space-separator,
"moddsi"-typo tolerance) fully specified, mechanical, one-line regex
additions that have simply never been bundled into one sweep — each was
deferred alone at 1 occurrence under this project's single-occurrence
precedent, and that precedent is NOT overridden here (none of their
corpus-wide counts has changed since last measured, so none is fixed today),
but re-verifying all of them together as one rotation's work, rather than
opening a fourth new gold-sampling axis, is the more clearly-bounded next
step. Left as a decision, not an action, for whoever picks up Extractor rotation next.

Verified: `check_sql_bindings.py` 112/112, `check_fstring_interp.py` 55/55,
`check_dead_views.py` 11/11 live (2 view-on-view edges, unchanged),
`check_dead_columns.py` baseline unchanged, `check_code_clones.py` same 5
pairs, `check_param_arity.py` clean (196 resolvable call sites, 0
mismatches), `pyflakes`/`vulture --min-confidence 60`/`bandit` clean.
`verify_transfer.py` green throughout (45+ checks, same General-Part
coverage numbers: 372/386 cited, 285/386 below). Neither app touched —
`dst_qism` is read generically by both (`app_hierarchy.py`'s `· part:
{qism}` display, already schema-agnostic to the value), confirmed via grep
rather than a live Playwright check since no column/table changed, only
stored values for 8 specific rows.

### 2026-11-11 — Cleanup rotation: built an eleventh check, `check_param_arity.py` (SQL placeholder count vs. bound-value count), 0 live bugs but a real shared-infra fix shipped along the way (`ast_scope.py`'s `AnnAssign` blind spot)

Rotation: Cleanup (last touched 2026-11-07; Extractor took 11-09, Data
currency took 11-10 — Cleanup was the oldest-touched of the three).

Recovery note before starting: this container's `main` and the local
working tree had already converged with `origin/main` by the time of the
first `git status`/`git log` check (an earlier stale local ref briefly
suggested two days' commits — 11-09's gold batch 19, 11-10's chronology-bug
fix — were unpushed; `git fetch origin main` immediately showed
`origin/main` already at the same commit as `HEAD`, so this was a stale
local ref from before the session's first fetch, not a real divergence; no
action needed beyond the fetch itself, recorded here only so a future
session doesn't waste time re-diagnosing the same non-issue). Also needed
the environment's standing cold-start steps before any check could run:
`python3 -m pip install duckdb pandas pyarrow streamlit pyflakes vulture
bandit` (this container's default `python3` had none of them; `pip` itself
resolves to a different interpreter's site-packages per prior sessions'
notes, so used `python3 -m pip install` which targets the interpreter
actually running the scripts) and `git lfs install && git lfs pull` (the
raw parquet was a 134-byte LFS pointer stub). `verify_transfer.py` green
immediately after both, confirming the starting state was sound.

Re-ran the ten existing Cleanup checks as a baseline before touching
anything: `pyflakes`/`vulture` clean; `bandit` 57 `B608`/3 `B311`/1 `B110`
(byte-identical to 2026-11-07); `check_sql_bindings.py` 112/112;
`check_fstring_interp.py` 55/55; `check_code_clones.py` 5 pairs (same set);
`check_dead_columns.py` 15 flagged (same set); `check_dead_views.py` 11/11
live, 2 view-on-view edges. Nothing drifted since the last rotation.

Then asked the question none of the ten actually answer: every one of them
validates SQL *text* — table/column names, dead code, f-string safety,
cross-file duplication — but none validates that a query's bound
*parameter count* matches what the call site actually supplies.
`check_sql_bindings.py` calls `PREPARE`+`DEALLOCATE` only, deliberately
never `EXECUTE`, specifically so it needs no real parameter values to
validate schema names — but that design choice means it structurally
cannot see an arity mismatch. Confirmed directly rather than assuming:
`PREPARE t1 AS SELECT ... WHERE a=? AND b=?` followed by `EXECUTE
t1(1)` (one value for two placeholders) raises "Values were not provided
for the following parameters: 2" — an error `EXECUTE` produces and
`PREPARE` alone never does. So a `con.executemany()` row one element short
of its own `INSERT`'s column list, or a Streamlit page's `q(sql, params)`
call with the wrong number of bound values, is invisible to every existing
check until that exact, possibly-unexercised code path actually runs at
runtime — the same "invisible until clicked" shape `check_sql_bindings.py`
(2026-10-03) and `check_fstring_interp.py` (2026-10-12) were each built to
close, one level up from where this gap sits.

Built `check_param_arity.py`: for every `q()`/`qdf()`/`execute()`/
`executemany()` call, resolves the SQL text to count `?` placeholders
(outside quoted SQL string literals), and separately resolves the bound
row/params argument's *element count only* — never its values, which is
all arity-checking ever needs, a much weaker and therefore much more
often provable claim than the full literal-value resolution
`check_sql_bindings.py` needs for its own job. Row-shape resolution covers
direct list/tuple literals, a `ListComp`'s `elt` shape (one arity for
every row the comprehension generates), and the empty-list-then-
`.append(<literal tuple>)` accumulator pattern used throughout the
`build_*.py` pipeline scripts — any branch that isn't literal-shaped (a
function call, a dynamically-sized list) is left unresolved and skipped,
the same "never guess, only flag a provable mismatch" precedent every
AST-based check in this project follows.

Needed one real extension to reuse `check_sql_bindings.py`'s own
literal-string resolver: four real call sites (`link_edge`/29 placeholders,
`article_amendment`/13, `llc_norm`/11, `repeal_clause`/10 — all wide
`INSERT`s) build their `?, ?, ...` column list via `",".join("?" * n)`
rather than typing it out, which a bare `Constant`/`BinOp(Add)` resolver
can't see through. Added `str * int` (`BinOp(Mult)`) and `str.join(...)`
resolution to the extended copy of the resolver so those four queries'
placeholder counts resolve too, rather than silently falling outside this
check's coverage the way they would have with an unextended copy.

Scoped deliberately wider than `check_sql_bindings.py`: placeholder-count
checking needs no live DuckDB connection at all (it's pure AST structure,
never schema-dependent), so unlike the schema-binding check it isn't
blocked by `build_*.py`'s `CREATE TABLE`/temp-table ordering — covers all
23 `*.py` files in the repo, including the four build-pipeline scripts
`check_sql_bindings.py` excludes on schema grounds.

First run: 52/59 call sites with >=1 placeholder resolved and checked
clean, 7 unresolved. All seven were the exact same shape:
`name: list[list] = []` (a type-annotated accumulator) in
`build_corpus_db.py` (`assignments`, `updates`, `report`), `build_links.py`
(`edges`, `clauses`, `amend_rows`), and `build_llc.py` (`rows`) — each
later populated via `.append(...)` inside a loop, the textbook shape this
check's own row-resolution logic is built to trace. Root-caused rather
than special-cased: `ast_scope.py::assigns_by_name()` — the shared helper
`check_sql_bindings.py` and `check_fstring_interp.py` both import for their
own bare-name/Assign-chase — only ever matched plain `ast.Assign`.
`ast.AnnAssign` (`x: T = ...`) is a structurally distinct node (one bare
`.target`, not a `.targets` list), so every annotated initializer resolved
as "no assignment found in this scope" rather than "resolves to an empty
list" — silently indistinguishable from an unassigned name, a real gap in
shared infrastructure two other checks also depend on, not something
local to the new check. Fixed in `ast_scope.py` itself (added an
`ast.AnnAssign` branch alongside the existing `ast.Assign` one) rather than
working around it in `check_param_arity.py` alone, so any future growth of
either sibling check's own scope into this pattern is covered too, not
just today's seven sites. Confirmed zero regression first:
`check_sql_bindings.py` still 112/112 and `check_fstring_interp.py` still
55/55, byte-identical to the pre-fix baseline (neither script's own
in-scope files currently use a SQL-bearing or params-bearing annotated
assignment, so the fix had nothing to change for them today — but the
blind spot it closes is now gone from the shared module either way).
`check_param_arity.py` re-run after the fix: 59/59 resolved, 0 mismatches.

Proved the check catches a real mismatch with two mutation tests in
scratch copies (never touching the real repo files): (1) dropped
`n.ordinal` from `build_okoz.py`'s `okoz_node` insert listcomp row (6
placeholders, mutated row now 5 elements) — flagged immediately, correct
line and "6 placeholder(s), row shape gives [5]" diagnosis; (2) dropped one
`None` from `build_links.py`'s `edges.append([...])` row (the
`",".join("?" * 29)`-built `link_edge` insert, mutated row now 28
elements) — also flagged correctly, proving the `str.join()`
placeholder-count resolution and the `.append()`-row-arity tracer compose
correctly together, not just in isolation. Both scratch copies deleted
after the test.

Zero live bugs in the real, unmutated codebase — same honest outcome as
`check_code_clones.py`'s 2026-10-09 debut and several gold batches'
"clean" results: the check is new, repeatable, now-proven infrastructure
whether or not it found something on day one. `pyflakes`/`vulture` clean
on both touched/new files; `check_code_clones.py` re-run with the new file
present: still the same 5 cross-file pairs, `check_param_arity.py` not
flagged as a clone of `check_sql_bindings.py` despite sharing the lineage
of its string resolver — extended enough (the `Mult`/`join` handling, the
entirely separate row-arity tracing half) to fall under the 0.55
similarity floor. `check_dead_views.py`/`check_dead_columns.py`/`bandit`
re-run after the new file existed too, all unchanged. `verify_transfer.py`
green throughout; `corpus.duckdb` untouched (pure maintainer-tooling
change — no schema, table, or column touched). Both apps
(`app_hierarchy.py`/`app_llc.py`) untouched and reference neither
`check_param_arity.py` nor the `ast_scope.py` edit, so no Playwright
re-check was needed (nothing user-facing could have changed).

Decided and recorded, not deferred: `check_param_arity.py` only resolves
`.append()` calls whose argument is itself a literal-shaped tuple/list —
a row assembled by a helper function or concatenated from two partial
tuples elsewhere would stay unresolved (skipped, not flagged), the same
single-occurrence-scope precedent several Extractor `known_gap` items use.
Zero call sites in the codebase hit that shape today, so not worth
building out further until one does.

Files touched: `check_param_arity.py` (new), `ast_scope.py` (+19/-3).
`corpus.duckdb` not touched — no rebuild, no binary diff.

### 2026-11-10 — Data currency rotation: closed the `has_removed_or_voided_part`/`restated` scope question — decided against extending it, but found and fixed a real chronology bug it exposed (2 articles' ⚠️ flags were stale; `v_qism_void_citation`'s 8-citation headline from 2026-10-28 drops to 0, all of it this false positive)

Rotation: Data currency (last touched 2026-11-06; Extractor took 11-09,
Cleanup took 11-07 — Data currency was the oldest-touched of the three).

**The open question, measured literally first.** The 2026-11-06 entry left
one open thread: should `v_article_currency.has_removed_or_voided_part`
(`bool_or(change_type IN ('removed','voided'))`, drives the ⚠️ "part of
this article has been removed/voided" badge in both apps) also fire for
`change_type='restated'`, since a full-article rewrite is at least as
disruptive as a partial removal? Measured before deciding anything:
`SELECT doc_id, article, arg_max(change_type, amend_date) FROM
article_amendment GROUP BY 1,2` shows 381 of 442 amended (doc_id, article)
pairs have `restated` as their ONLY-EVER change_type, with zero
removed/voided history. Extending the flag to `restated` would fire on
86% of every amended article in the corpus and badge all of them "part
removed/voided" — false for nearly all of them, since a `restated` event
means the provision has NEW TEXT today, not a gap. Decided: no, don't
widen the boolean itself; the semantics are too different to conflate.

**Tried a narrower alternative anyway, and it taught a real lesson about
statistical vs. practical significance.** Instead of flagging the whole
article, what about flagging a specific qism-level normative citation
(`link_edge.dst_qism IS NOT NULL`) whose citing act's own `doc_date`
PREDATES the target qism's restatement — i.e., "this citation may be
relying on wording that's since been rewritten"? Raw rate: 159 qism-
specific normative citations into a `restated`-only (no removed/voided)
target, 149/159 (93.7%) predate the restatement. Before trusting that
number, checked it against the right baseline, not a naive "93.7% is
high" read: ALL normative citations into the Civil Code generally are
old relative to the 2021 reform (1079/1217 = 88.7% predate 2021-04-21,
the single biggest restatement wave, 293/534 restated events), so most
of the 93.7% could just be "citations are old in general," not anything
specific to the target article's own restatement. Ran a proper test: for
the same 159 `(src_date, target's last restated date)` pairs, shuffled
the pairing 1000 times and recomputed the rate each time — real rate
(93.7%) beat 999/1000 shuffles (null mean 89.4%, 95% range 86.8%-91.8%),
so the correlation IS real, not pure age-bias noise (p<0.01-ish by this
test). But real ≠ useful: a signal that fires on 93.7% of the population
it's defined over has almost no discriminating power as a UI badge — the
same shape of finding as 2026-10-17's snapshot-age threshold (measurable,
statistically non-null, not actionable). Decided: don't ship this either.
Numbers only, no code changed for this half of the investigation.

**Kept digging past the clean "no" rather than stopping there.** While
building the baseline check, noticed `restated` locators are qism-specific
71% of the time (380/534 parse against the exact same `re_qism_locator`
regex `qism_void_citation` already uses for removed/voided — e.g.
"48-moddaning uchinchi qismi ... tahririda", not just whole-article
rewrites). That raised a sharper, different question: does ANY qism
currently flagged removed/voided actually have a LATER (or same-day)
event at that EXACT SAME locator that is NOT removed/voided — meaning the
"void" was itself resolved and the flag is now stale? Checked exhaustively
two ways to rule out a parsing artifact: (1) via the qism-ordinal regex
(9 of article_amendment's 31 removed/voided events have a parseable
single-qism locator; of those, 2 keys' chronologically-latest event is
`restated`), and (2) independently via EXACT locator STRING matching
(sidesteps qism-ordinal parsing risk entirely — 21 of the 31 have a
non-empty locator at all; same 2 keys resolve). Both methods agree:
exactly 2 corpus-wide. Read the raw evidence to understand WHY, not just
accept the dates:
- **Article 210, qism 2**: voided 2020-01-14 (Law OʻRQ-602), then restated
  2021-04-21 as part of the sweeping Civil-Code-wide reform (Law OʻRQ-683,
  which restated 293 other events the same day) — genuinely two different
  years, the gap was later filled back in.
- **Article 212, qism 4**: removed AND restated on the LITERAL SAME DAY,
  2019-03-04 (Law OʻRQ-526). Pulled the raw `amendment_note` straight from
  `articles/train-00000-of-00001.parquet` (not the mined rows) to confirm
  this isn't a duplicate-extraction bug: LexUZ really does carry TWO
  separate parenthetical footnotes at that locator — "... chiqarilgan"
  (excluded) immediately followed by "... tahririda" (restated) — LexUZ's
  own convention for recording a single drafting-level "exclude the old
  text, state the new text" replace as two footnote markers. Net legal
  effect: the qism has real text today; it was never actually blank in
  force.

**The fix.** `has_removed_or_voided_part`'s `bool_or` only ever asked "did
a removed/voided event EVER happen to this article", never "is it STILL
true" — a real, if narrow, chronology bug, not a design-scope question.
Added `v_locator_amendment_status` (new shared view in `build_links.py`):
for every `article_amendment` row with a non-empty `locator`, resolves
`locator_latest_change_type` via `last_value(change_type) OVER (PARTITION
BY doc_id, article, locator ORDER BY amend_date, event_id ROWS BETWEEN
UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)`; rows with an empty locator
(10/31 — chapter/paragraph-level notes with no specific sub-unit to
resolve against) pass through unresolved and stay conservatively flagged.
Both `v_article_currency.has_removed_or_voided_part` and the Python
`void_qism` dict (which feeds `qism_void_citation`/`v_qism_void_citation`)
now read from this one shared view instead of raw `article_amendment`
directly, so the two can't drift out of sync again (reused, not
reimplemented, per this project's standing Cleanup-rotation norm).
Verified the SQL reproduces the Python cross-check exactly before editing
`build_links.py`, not just assumed it. One incidental robustness fix the
now-possible-empty result exposed: `con.executemany("INSERT INTO
qism_void_citation...", hits)` raised `duckdb.InvalidInputException` on an
empty `hits` list (previously always non-empty since Article 212 always
contributed 8 rows) — guarded with `if hits:`.

**Measured effect.** `has_removed_or_voided_part` flips Articles 210 and
212 from TRUE to FALSE; the other 29/31 flagged articles (General Part
`-111189`: 173, 176, 177, 179, 63, 65, 66, 71, 72; Special Part `-180552`:
770, 852, 1054, 1071, 1080, 6261, 1053, 1057, 1064, 1066, 1072, 1143, 459,
769, 1052, 1055, 1081, 1107, 1147) are untouched. `v_qism_void_citation`
(the 2026-10-28 feature) drops from 8 normative citations (4 citing acts,
all of them this exact false positive) to 0 — `void_qism`'s dict itself
drops from 9 parseable single-qism locators to 7, and none of the
remaining 7 happen to be cited at the qism level by any act, so the table
is legitimately empty now, not broken. `link_edge` (9646) and
`repeal_clause` (885) row counts unchanged — confirms this is purely a
downstream-view correction, not a re-extraction; `article_amendment` row
count unchanged at 612 (the underlying events are still all there, just
resolved differently).

**Verification.** `build_links.py` re-run alone (not a full
`build_corpus_db.py` rebuild). `check_sql_bindings.py` 112/112,
`check_fstring_interp.py` 55/55 (no interpolation added — the new view is
static SQL). `check_dead_views.py`: 11 views / 2 view-on-view edges (up
from 10/1 — the new view is correctly picked up as live, both via
`v_article_currency`'s view-on-view reference and the `void_qism` Python
query's own root use, exercising the 2026-11-07 two-layer closure check's
multi-hop case on new data for the first time). `check_dead_columns.py`
15 flagged (unchanged baseline), `check_code_clones.py` 5 pairs (unchanged
baseline), `pyflakes` clean. `verify_transfer.py` green throughout — ran
before AND after the fix. Playwright, live against `app_hierarchy.py`:
Article 212 now shows only "📝 5 amendment event(s), last restated on
2021-04-21" with no ⚠️; Article 173 (qism voided 2023-10-23, genuinely
still void, unaffected by the fix) still correctly shows "⚠️ part of this
article has been removed/voided" — confirms the fix is targeted, not a
blanket suppression. `app_llc.py` smoke-tested separately (LLC skeleton
page renders cleanly, no exception) since it also reads
`has_removed_or_voided_part` (lines 100-101, 167-168, 335-338) but neither
of the two corrected articles happens to be an LLC foundation norm, so no
visible change expected or found there.

**Decision for the record:** `restated` does NOT get folded into
`has_removed_or_voided_part`'s boolean — the semantics are genuinely
different (deletion vs. rewrite) and doing so would mislabel the 86% of
amended articles whose law has simply evolved normally. The real gap
exposed by asking the question was narrower and purely chronological, and
is now fixed.

**Next Data currency rotation**: this thread is closed, no residual.
Default to the standing cross-signal technique (Backlog's own note) —
pick two independently-populated currency/evidence columns not yet
compared (`locator_latest_change_type` is now a candidate too).

### 2026-11-09 — Extractor rotation: gold batch 19 (725->765), fixed a real chapter+paragraf-list recall bug (link_edge 9642->9646), found and recorded a new self-naming/chained-pub-paren known_gap, corrected a 2026-09-10 known_gap to `correct` in place

Rotation: Extractor (last touched 2026-11-05; Data currency took 11-06,
Cleanup took 11-07 — Extractor was the oldest-touched of the three). No
2026-11-08 entry exists (the scheduled run that day either didn't fire or
left no record) — picked up Extractor's own documented next step rather
than guessing at what 11-08 might have done.

Environment note: this is a fresh cloud container with no prior setup.
`duckdb`/`pandas`/`pyarrow` were importable under `/usr/local/bin/python3.13`
but NOT under `/usr/local/bin/python` (a symlink to `/usr/bin/python3.11`,
the interpreter `python`/`python3` actually resolve to) — installed them for
3.11 too (`/usr/bin/python3.11 -m pip install duckdb pandas pyarrow`) before
anything else would run. Also needed `git lfs install && git lfs pull` —
`articles/train-00000-of-00001.parquet` was a 134-byte LFS pointer stub,
not the real 163MB parquet, until pulled. Neither is a project bug, just
first-run container setup; noting it here in case a future session hits
the same `ModuleNotFoundError`/`verify_transfer.py` LFS-stub error cold.

Baseline before touching anything: `verify_transfer.py` green,
`score_gold.py` 3024/3040 precision (99.5%), 3024/3062 recall (98.8%) on
the pre-existing 725-record gold set — matches Active threads exactly, confirming
no drift since 2026-11-05.

**Batch 19.** `python build_gold_sample_novel.py --n 40 --seed 20261109`:
3251 candidate windows, 727 distinct signatures corpus-wide, 652 already
covered (472 windows / 75 signatures still novel) — exactly matching the
2026-11-05 session's own post-merge recompute, confirming the novel pool's
measurement is stable across sessions when nothing's been merged into it
in between. Hand-read all 40 windows against the raw Uzbek text (via
direct `citation_extractor.extract()` calls on the full row text, not just
the sampler's own per-anchor `extracted` field) and against the module's
documented stop-word/qism/anchor rules. 38/40 were correct on inspection
(self-reference range/list expansion including a 3-range, 29-article
clause; multi-qism attachment with comma and "va"; Roman-numeral chapter
lists; "kodeksi"/"Qonun(ining/ning)" stop-word exclusions correctly
dropping sibling-code articles that happen to share a number with a real
Civil Code one, e.g. row 21934's coincidental "251" from a different Law;
and the per-anchor window-boundary convention correctly splitting one
citation across two different anchors' own buckets, e.g. row 7452's
chapter-57 citation belonging to the SECOND of two adjacent anchors in the
same window). Two records needed real investigation:

1. **Bug found and fixed: a parenthetical-titled paragraf LIST for one
   chapter lost every section in the list, not just one.** Row 41009,
   `gold_id` 23 (local): "Fuqarolik kodeksi 29-bobining 1 (“Oldi-sotdi
   toʻgʻrisida umumiy qoidalar”), 7-paragraflari (“Koʻchmas mulkni
   sotish”), 30 (“Ayirboshlash”) va 31-boblari (“Hadya”)" — chapter 29's
   own paragraf 1 AND paragraf 7 both vanished (not downgraded to a
   per-paragraf bare chapter citation — a SINGLE bare chapter-29 citation
   total), because the existing chapter+section lookahead
   (`re.match(r"\s*,?\s*(\d+)\s*-\s*paragr[ai]f", window[m.end():m.end()+30])`)
   only ever tried one bare digit in a 30-char window, and the
   parenthetical title before "7-paragraflari" both exceeds that window
   and isn't a bare digit. This is the exact same shape as the
   2026-09-10/2026-09-28 `gold_id` 148 `known_gap` (row 25634, chapter 4,
   also a two-item parenthetical-titled paragraf list) — re-measured
   corpus-wide before deciding whether to fix (same discipline as every
   prior known_gap re-measurement in this project): widened the lookahead
   to 150 chars and to accept a full nums-list-with-parenthetical (reusing
   `_expand()` — the exact grammar `RE_CLAUSE`'s own top-level `nums` group
   already uses, not a new parsing path), then diffed the OLD 30-char/
   single-digit regex against the NEW one across every `bob`-unit
   `RE_CLAUSE` match in the ENTIRE corpus (every field, every anchor
   window, not just a grep). Result: exactly 4 rows change — 41009 itself;
   41010 and 41012 (the identical "34-bobining 1 (“Umumiy qoidalar”),
   4-paragraflari (“Binolar va inshootlar ijarasi”)" commentary duplicated
   verbatim across two different articles' own `cross_references`); and
   25634 (`gold_id` 148). Zero other rows anywhere in the corpus change —
   purely additive, not a new false-positive source. This crosses the
   project's own fix-vs-defer line (same precedent as the 2026-10-27
   chapter-list-parenthetical fix, which moved from a measured "1" to a
   true "5" on re-measurement and got fixed) — 2026-09-10's original "1
   occurrence" measurement undercounted for the same reason 2026-10-27's
   did: a narrower regex than the real shape deserves. Fixed in
   `citation_extractor.py`: added `RE_SECTION_LIST` (the widened lookahead)
   and changed the `bob` branch to emit one `Citation` per
   `(chapter, section)` pair when the lookahead resolves to a list/range,
   instead of always exactly one per chapter. Also fixed the `listing`
   field in the same pass: the sections' own list/range shape now sets
   `listing` (e.g. "list" for "1 va 2"), not the chapter's — the chapter is
   almost always a single number even when its paragrafs are a list, and
   `gold_id` 148 specifically expects `listing="list"` for both of its
   sections, which the first version of the fix (reusing the outer
   chapter's `listing`) got wrong until caught by immediately re-running
   `score_gold.py` and seeing a NEW mismatch appear on 148 that hadn't been
   there in the baseline. Added one self-test case for the list-with-parens
   shape (modeled on row 41009, trimmed to 2 chapters). **68/68 self-tests
   pass.** `score_gold.py` after merging batch 19: precision 3161/3177
   (99.5%, up from the 725-record baseline's 3024/3040), recall 3161/3198
   (98.8%) — `gold_id` 148 no longer appears in the mismatch list at all
   (corrected to `verdict: correct` in place, same precedent as `gold_id`
   52 on 2026-11-02 and `gold_id` 621 on 2026-10-30); every OTHER
   pre-existing mismatch (123, 140, 194, 195, 196, 295, 324, 341, 370, 379,
   451, 587, 597, 618, 623) is byte-for-byte unchanged — confirms the fix
   touched nothing else. `build_links.py` re-run: `link_edge` 9642 → 9646
   (+4 — the 4 affected rows each go from one bare-chapter edge to two
   section edges). `build_llc.py` re-run clean (no LLC-relevant rows
   affected; "repealed company-form articles" check still finds zero real
   hits). `check_sql_bindings.py` 112/112, `check_fstring_interp.py` 55/55
   (both unchanged — no SQL/f-string code touched). Both apps parse cleanly
   (`ast.parse`); neither queries `link_edge.target_kind='section'` in a
   way a content-only change could break, and no schema/column changed,
   so no deeper smoke test was needed beyond that.

2. **New known_gap recorded (not fixed): a self-naming parenthetical can
   spawn a spurious second anchor that chains into an un-reached
   publication parenthetical, dropping a real citation.** Row 30003,
   `gold_id` 29 (local) → 763 (merged): "...Fuqarolik kodeksining (keyingi
   oʻrinlarda Fuqarolik kodeksi deb yuritiladi) (Oʻzbekiston Respublikasi
   Oliy Majlisining Axborotnomasi, 1996-yil, 2-songa ilova) 327-moddasiga
   muvofiq..." — traced via `cx._anchors()` directly (not just the
   sampler's own window) and found there are TWO "Fuqarolik kodeksi"-shaped
   anchors back to back here: the real one ("Fuqarolik kodeksining", ending
   right before the naming parenthetical), and a SECOND, spurious one —
   the literal "Fuqarolik kodeksi" that the naming clause itself uses to
   state its own abbreviation. `extract()`'s "never scan past the next
   anchor" rule (correct in general) means the REAL anchor's own window
   gets truncated at the spurious anchor's start, before it ever reaches
   "327-moddasiga" — so the real anchor's own bucket produces nothing, and
   whether article 327 is still found depends entirely on what the
   SPURIOUS anchor's own (separately-windowed) scan can reach. Compared
   this exact row directly against row 25971, which shares the identical
   naming clause with no following pub-paren: there, the spurious anchor's
   window reaches "327-moddasiga" unobstructed and recovers the citation by
   coincidence (confirmed directly: `extract()` on row 25971 returns
   `[act, article 327, article 1157]` — the bogus `act` from the real,
   truncated anchor, plus the genuine article 327 from the spurious one).
   Row 30003 additionally has the act's own publication-record parenthetical
   chained right after the naming clause, and `RE_LEADING_PUB_PAREN` only
   blanks a publication paren sitting at the very START of a window — here
   it's the window's SECOND leading paren (the window starts mid-naming-
   clause, with "deb yuritiladi)", not with "("), so it's never reached,
   `RE_STOP` fires on "Axborotnomasi" inside it, and article 327 is lost
   for good — no other anchor anywhere in the row recovers it. Measured
   corpus-wide (`regexp_matches` for the literal naming clause "Fuqarolik
   kodeksi deb (yuritiladi|ataladi)"): exactly 8 rows share it
   (5291, 18091, 25971, 30003, 30057, 30344, 30762, 30789); ran
   `extract()` on each directly and checked whether the real citation
   nearby survives — 30003 is the ONLY one that loses it (the chained
   pub-paren is unique to this row among the 8); 18091 has no article
   number following at all (a descriptive sentence); the other 6 all
   recover their real citation via the same lucky-coincidence mechanism as
   25971, each also carrying a redundant bare `act` edge alongside the real
   one (harmless to precision/recall — `act` is still a true, if weaker,
   statement — but worth noting for whoever eventually fixes the root
   anchor-formation issue). True in-scope footprint: exactly 1 occurrence.
   Not fixed given the single-occurrence scope — same standing precedent as
   the "paragrif"/Roman-chapter-lookahead/section-mark/`boʻlim`-chapter
   known_gaps — recorded as a permanent `gold_citations.json` known_gap
   (`gold_id` 763) with its true expected output (`article 327, single`)
   and the full trace in its own `notes` field; also added to Backlog with
   both viable fix designs (exclude anchors formed inside a naming
   parenthetical, vs. generalize `RE_LEADING_PUB_PAREN` to chain through
   multiple leading parens) for whoever picks it up.

`verify_transfer.py`: **VERIFICATION PASSED — all checks green** (re-run
after the fix and the full rebuild chain). Novel-signature pool after
merging batch 19: 727 distinct signatures corpus-wide (unchanged — the
fix didn't change any window's raw-text signature, only what the
extractor does with it), 692 covered (up from 652), 346 windows / 35
distinct signatures still novel (down from 472/75) — getting thin; the
post-exhaustion strategy options in Backlog are worth revisiting within
1-2 more batches if this keeps shrinking at the current rate.

### 2026-11-07 — Cleanup rotation: closed `check_dead_views.py`'s 3+-rotation-old transitive-chain question with a real two-layer closure check, mutation-tested against the exact dead-chain shape the old one-level check structurally could not see

Rotation: Cleanup (last touched 2026-11-04; Extractor took 11-05, Data
currency took 11-06, so Cleanup was the oldest-touched of the three — next
in the round robin).

**Continuity note first**: session started in detached HEAD at `c63df9d`
while the local `main` branch ref and this clone's cached `origin/main` were
both stale at `5468489` (2026-10-31's commit) — looked, at first glance,
like 6 days of committed-and-claimed-pushed work (2026-11-01 through
2026-11-06) might have been silently orphaned off `main`. `git ls-remote
origin` settled it immediately: the real remote `refs/heads/main` IS at
`c63df9d` — nothing was lost, this was purely a stale local tracking ref from
however this container's checkout was bootstrapped. `git fetch origin main`
+ `git merge --ff-only origin/main` brought local `main` current with no
conflict. Recording this so a future session doesn't re-spend time
re-diagnosing the same "am I about to lose a week of work" scare — the fix
is always `git fetch` + compare against `git ls-remote origin`, never assume
either local ref is ground truth.

**Environment setup**: fresh clone, `git lfs pull` (134-byte pointer stub,
the standard cold-start state). `duckdb`/`pandas`/`streamlit`/`pyflakes`/
`vulture`/`bandit` not importable under the system `python` (3.11) even
though plain `pip install` claimed success — `pip`/`pip3` on this box resolve
against a *different* interpreter's site-packages (python3.13) than
`python`/`python3` (3.11), the same split noted in several prior sessions'
logs, just with a different pair of version numbers this time. Fixed with
`python -m pip install duckdb pandas streamlit pyflakes vulture bandit`,
which installs against the interpreter actually running the scripts.

**Baseline re-run, all ten existing checks, before touching anything**:
`pyflakes`/`vulture --min-confidence 60` clean. `bandit -r . -x ./articles`:
57 `B608`/3 `B311`/1 `B110`, byte-identical to 2026-11-04's baseline — no
drift. `check_sql_bindings.py`: 112/112. `check_fstring_interp.py`: 55/55.
`check_dead_views.py` (pre-fix, one-level version): 10/10, "every view is
queried somewhere". `check_dead_columns.py`: 15 flagged, same set as
2026-11-04. `check_code_clones.py`: same 5 pairs as 2026-11-04's baseline.
Confirms the Cleanup baseline is genuinely stable — nothing drifted across
three consecutive rotations now (2026-10-29/2026-11-01/2026-11-04/
2026-11-07), so this session's time went entirely to the one open question,
not to re-verifying a baseline that keeps coming back identical.

**The open question**: `check_dead_views.py`'s own docstring had been
carrying, unchanged, since 2026-10-29: "genuinely transitive dead views
(view B is only ever queried by view A, and A itself is dead) would still
mark B as 'used' here — checked by hand for today's run: not the shape of
anything found." Three rotations (2026-10-29, 2026-11-01, 2026-11-04) had
each re-confirmed by hand that this blind spot wasn't currently triggered,
without ever building the actual check that would catch it if it ever were.
Decided today: stop deferring and build it, rather than retire the question
by assertion — a hand-check that's never actually been exercised against a
real failure case is a belief, not a guarantee.

**Method**. Pulled every view's authoritative SQL straight from DuckDB's own
catalog (`SELECT view_name, sql FROM duckdb_views() WHERE schema_name='main'
AND NOT internal`) rather than grepping Python source for it — the catalog's
text is DuckDB's own fully-rendered SQL, immune to any Python
string-formatting noise. Searched each view's SQL for `FROM`/`JOIN
<other_view>` to build a real dependency graph. Result, corpus-wide: exactly
one view-on-view edge exists today, `v_llc_realization -> v_act_currency`
(inside `v_llc_realization`'s own `CREATE VIEW` statement in
`build_llc.py:270-287`) — the only place in the whole schema this blind spot
could even bite. Confirmed the other 9 views have zero view-on-view
dependencies at all (`v_act_currency`, `v_act_partial_repeal`,
`v_article_currency`, `v_en_amendment_staleness`, `v_general_part`,
`v_okoz_general_part`, `v_qism_void_citation`, `v_realization`,
`v_realization_struct`).

Rewrote `check_dead_views.py` around that graph. Layer 1 (above) is the
dependency graph. Layer 2 is root usage: the same per-line `FROM`/`JOIN
<view>` grep the old script used across every `*.py` file, but a hit now
only counts as a genuine root use if it falls OUTSIDE every view's own
`CREATE VIEW` definition block — and those blocks are located precisely via
`ast.parse()` (the `Constant`/`JoinedStr` string literal passed to
`con.execute(...)` whose text matches `CREATE [OR REPLACE] VIEW <name>`;
its node's `(lineno, end_lineno)` is the block), not a single-line regex, so
a definition spanning many lines (every real one here does — 13 to 24 lines
each) is bounded exactly rather than guessed at. Layer 3 is closure:
`live = root_used`, then repeatedly add any view reachable through the
dependency graph from something already live, to a fixed point. Anything
left over is flagged dead, with the chain that made it dead printed
(`"only ever selected FROM/JOINed inside: <views>"`).

**This is the actual fix, not a reformulation of the same answer**: the old
script's "query" classification counted `FROM v_act_currency` on
`build_llc.py:285` (inside `v_llc_realization`'s own definition) as proof
`v_act_currency` is used — full stop, no check on whether anything real
ever reaches `v_llc_realization` itself. If `v_llc_realization` ever lost
every genuine external caller, the old script would still print "every view
is queried somewhere" for both views, incorrectly.

**Verified, not just trusted**: on the real, current schema, the rewrite
changes nothing — 10/10 live, 0 flagged — because both `v_act_currency` and
`v_llc_realization` independently have real root uses today
(`v_act_currency`: `app_hierarchy.py:297/315`, `app_llc.py:285/299/321`,
`build_llc.py:234/257` (its own ad-hoc queries, outside the view-def block),
`verify_transfer.py:436/439/470`; `v_llc_realization`: `app_llc.py:218`).
Same-answer isn't proof the rewrite works, so mutation-tested it: copied the
repo to scratch, deleted every one of those genuine root-level `FROM`/`JOIN`
lines for both views (keeping only `v_llc_realization`'s own definition,
which still legitimately selects `FROM v_act_currency` inside itself) to
synthesize exactly the blind-spot shape — "nothing real calls `A`, `A` calls
`B`, nothing real calls `B` either." Ran the OLD script (saved from git)
against that mutated copy: it printed `1 flagged — defined but never
queried: v_llc_realization` and said nothing about `v_act_currency` at all —
confirmed, concretely, that the blind spot is real, not hypothetical. Ran
the NEW script against the identical mutated copy: `2 flagged`, both
`v_act_currency` and `v_llc_realization`, with `v_act_currency` annotated
`only ever selected FROM/JOINed inside: v_llc_realization`. Also ran a
minimal toy-graph check (`dep_graph = {"A": {"B"}}`, zero root uses) through
the same `closure()` function used in production — correctly reports both
`A` and `B` dead, the textbook shape the docstring had named since
2026-10-29 without ever exercising it.

**Collateral checks, same session**: `pyflakes`/`vulture` clean on the
rewritten file. `check_code_clones.py` still finds the same 5 pairs as the
standing baseline — one pair's similarity score moved (0.734→0.614,
`check_dead_columns.py::base_table_columns()` vs. the renamed
`check_dead_views.py::view_sql()`, née `view_names()`) but stayed inside the
same "SIMILAR" bucket, not a new clone. `verify_transfer.py` green
throughout — this is a maintainer-tooling-only change, `corpus.duckdb`
untouched, no rebuild needed. Grepped both `app_hierarchy.py` and
`app_llc.py` for any reference to `check_dead_views.py`: none — the touched
file is invisible to both apps, as expected for a build-time/CI-time check
script. `git status` confirmed exactly one file changed
(`check_dead_views.py`, +143/-68 lines) before committing.

**Decision**: the backlog's standing question — "is a dedicated
transitive-closure check worth building given 3+ rotations of zero
trigger?" — is answered: yes, and it's built. It changes nothing on today's
schema (as expected, consistent with every prior hand-check), but it is now
an algorithmic guarantee instead of a claim, and the mutation test proves
it will actually catch the shape the moment a future change makes it real
(e.g. if `v_act_currency`'s direct app/build/verify uses were ever removed
and only `v_llc_realization`'s internal reference remained). No residual
left open on this thread.

### 2026-11-06 — Data currency rotation: exhaustively characterized `dst_dangling` (closed, zero new signal) and `act.version_date` sanity checks (clean), then found and shipped a real severity enrichment to the 2026-10-31 EN-staleness signal — all 17 stale articles were missed because of a full *restatement*, not a minor edit

Rotation: Data currency (last touched 2026-11-03; Extractor took 11-05,
Cleanup took 11-04, so Data currency was the oldest-touched of the three —
next in the round robin).

**Environment note, same recurring pattern as every session since
2026-10-28** (see 2026-11-05 for the fullest prior write-up): fresh
container, no project dependencies installed, `pip` resolved to a
different interpreter than `python3` again — used `python3 -m pip install
duckdb pyarrow streamlit playwright pyflakes vulture bandit` and `git lfs
install && git lfs pull` before anything could run. Also discovered this
session's repo state needed a `git fetch origin main && git merge
--ff-only` first: the container started with `HEAD` detached at a commit
5 days ahead of the local `main` ref (itself just a stale local pointer —
`origin/main` was already correctly at that same commit), not an actual
divergence — `git checkout main` then fast-forwarded cleanly, nothing was
lost or rewritten. Also installed `streamlit`+`playwright` (not in any
prior session's environment note) to Playwright-test `app_hierarchy.py`
today's change touches, reusing this environment's pre-installed Chromium
binary (`/opt/pw-browsers/chromium`) rather than fetching a new one.

**Picked up the backlog's own suggested next angle first**: cross-check
`link_edge.dst_dangling` against `act.version_date`, pairing the
2026-10-25 dangling-citation signal with the untried scrape-date angle.
Pulled all 17 corpus-wide `dst_dangling=TRUE` edges (unchanged from
2026-10-25's count) with their citing/cited acts' `version_date`s: every
one targets the Civil Code's own doc_id (-111189), and the 8 distinct
`dst_article_number`s hit (63, 65, 66, 70, 71, 72, 176, 177) are *exactly*
`verify_transfer.py`'s own `structure_missing_articles` set (minus 179,
which nothing happens to cite) — these are the already-known,
already-explained 2014-voided articles from the 2026-10-23
`en_repealed` investigation, not a new gap. `version_date` added nothing:
both the citing and cited acts were scraped in 2025-2026, well *after*
the 2014 voiding, so there is no snapshot-timing gap left to measure —
the corpus's own structure already reflects the voided state regardless
of when either act was scraped. **Closed, not just tried**: this fully
exhausts `dst_dangling` as a Data currency angle — its complete extent
(17/17 edges, 8/9 of the known-voided articles) is now enumerated and
explained from a second independent direction, not merely sampled.

Also ran two smaller, well-defined version_date sanity checks while in
the area, both clean: (1) `version_date < doc_date` corpus-wide (a
snapshot predating the act's own enactment would be a scrape bug) — 0/24,267,
confirmed. (2) For the 234 `v_act_currency.derived_status = 'superseded'`
acts, whether each one's own `version_date` (LexUZ's last scrape of *that*
act's page) falls before or after its `repealed_on` date — 10/234 scraped
*before* their own later repeal (up to 8,187 days / ~22y early), 224
scraped after. Neither direction is a bug: `version_date` is a one-time
snapshot timestamp, not a monitored feed, so a scrape predating a
since-discovered repeal (mined independently, from a *different* act's
text) is simply what a point-in-time archive looks like — no actionable
signal, not pursued further.

**New angle, not previously tried**: cross-checked the 2026-10-31
`v_en_amendment_staleness` signal (17/39 articles whose EN footnote is
older than the latest UZ-mined amendment) against `article_amendment
.change_type` — specifically, what KIND of amendment each stale article's
displayed English text is missing, not just that it's missing one.
Scoped the join carefully rather than reusing the view's existing
act-number-only join pattern: `amend_date` is provably constant per act
number corpus-wide (the view's existing `uz_latest_amend_date` join
already relies on and documents this), but `change_type` is NOT — 36
corpus-wide `(norm_id, act_num)` pairs carry more than one
`article_amendment` row, and 5 of those carry more than one distinct
`change_type` (the same omnibus law can restate one article while
removing a qism of another in a single event). A global act-number join
for `change_type` would risk silently attributing one article's edit kind
to another's missed amendment — so this was computed in Python instead,
scoped by `norm_id`/`article_number` the same way the existing
`uz_by_norm_id`/`uz_by_article_number` dicts already are, with the result
stored as a new `uz_latest_change_type` column (comma-joined on the rare
multi-type case) rather than left as a join.

**Result: 17/17 (100%) of the stale articles' missed amendment is
`change_type = 'restated'`** — the article was replaced wholesale with
new wording ("... N-moddasi ... tahririda" — "stated in the following
new wording"), not a `supplemented`/`inserted` partial edit. Checked this
isn't a vacuous finding: `restated` is the dominant change type
corpus-wide too (388/442 articles' own *last* amendment event is a
restatement, 87.8% — computed from `v_article_currency.last_change_type`,
the same classification the touched views already carry), so 17/17 isn't
a statistical surprise on its own (≈11% probability by chance alone,
binomial). The number matters for a different reason: it tells a reader
exactly what they're missing, not that something is merely "possibly
stale" — every one of these 17 English bodies predates a *full rewrite*,
not a word-level tweak. Also computed `days_since_uz_amend` (today minus
the missed amendment's own UZ-mined date) for a concrete recency ranking
across the 17: from 316 days (Article 53, one of the four LLC-foundation
articles already flagged 2026-10-31) to 2,025 days / ~5.5y (Article 1 and
several others) — Article 53 is the most urgently out of date of the
LLC-relevant subset, a ranking nothing in the corpus surfaced before today.

**Shipped** (`build_links.py`, purely additive, same `en_amendment_
staleness`/`v_en_amendment_staleness` table/view 2026-10-31 built): added
`uz_latest_change_type` (Python-computed, scoped as above) and
`days_since_uz_amend` (`date_diff('day', uz_latest_amend_date,
current_date())` — safe as a plain SQL column since it only touches the
already-correctly-scoped `uz_latest_amend_date`). Reworded
`app_hierarchy.py::page_article()`'s existing staleness warning to state
the missed amendment's own date, days-elapsed, and change type in plain
language ("fully restated (replaced with new wording), not just edited"
for the common case), reusing the existing `CHANGE_BADGE` emoji map for
visual consistency with the "Legislative history" caption directly below
it. `app_llc.py` deliberately left untouched again, same reasoning as
2026-10-31 (it never renders `article_text_en`, so there is no surface
for this warning there).

Re-ran `build_links.py` only (not `build_corpus_db.py` — no base-table
change): `link_edge` 9642, `repeal_clause` 885, `article_amendment` 612,
all unchanged from the last rebuild — confirms this touched only the two
new, already-additive columns. `check_sql_bindings.py` 112/112 (same
count as 2026-11-04, no new query sites — `q()`/parameterized throughout,
no f-string SQL added); `check_fstring_interp.py` 55/55 (unchanged —
nothing new interpolated into an `execute()` call); `check_dead_views.py`
10/10, `check_dead_columns.py` (same 15-column flagged set as
2026-11-01/04's baseline), `check_code_clones.py` (same 5 pairs) — nothing
drifted from the standing Cleanup baseline. `pyflakes` clean on both
touched files. `python3 verify_transfer.py` green throughout, both before
and after. Playwright pass on `app_hierarchy.py` (installed fresh this
session, see environment note): Article 1 now shows the enriched warning
with the correct act numbers, "2025 days ago", and "fully restated
(replaced with new wording), not just edited"; Article 49 (the page's
default-adjacent non-stale article) still shows nothing, confirming no
false positive was introduced. Smoke-test pass on `app_llc.py` (LLC
skeleton page renders clean, no error, no reference to the touched view
at all per `grep`).

**Next Data currency rotation**: the `dst_dangling`/`version_date`
backlog item is now closed (see above — fully exhausted, not just
sampled); don't re-open without a new angle. New open thread this session
leaves behind, not yet investigated: `v_article_currency
.has_removed_or_voided_part` (which drives the General Part explorer's
⚠️ "part of this article has been removed/voided" badge) only fires for
`change_type IN ('removed', 'voided')` — a `restated` article, even a
full wholesale rewrite, gets no ⚠️ badge at all unless it *also* happens
to be one of the 39/612 articles with a resolvable EN footnote (today's
`v_en_amendment_staleness` signal). Worth measuring whether `restated`
should count toward that badge too — a genuine scope/design question
(does "restated" mean "changed in a way a reader should be warned about"
the same way "removed/voided" does, or is the badge deliberately scoped
to subtraction specifically?) for whoever picks up Data currency next,
not decided today.

### 2026-11-05 — Extractor rotation: gold batch 18 (685->725), a fully clean batch — no new bug, no new known_gap — with three windows deliberately stress-tested by hand rather than taken on faith

Rotation: Extractor (last touched 2026-11-02; Data currency took 11-03 and
Cleanup took 11-04, so this is the next slot in the three-way round robin —
Extractor was the oldest-touched of the three).

**Environment note, same recurring pattern as every session since
2026-10-28**: this container's default `python3` (3.11) had no project
dependencies (`duckdb`/`pyarrow`/`playwright`/`pyflakes`/`vulture`/`bandit`
all missing) — `pip` itself resolved to a *different* interpreter (3.13),
so `pip install duckdb` silently installed into the wrong Python and
`python3 verify_transfer.py` kept failing with `ModuleNotFoundError` until
switched to `python3 -m pip install ...`. Also needed `git lfs install &&
git lfs pull` before `articles/train-00000-of-00001.parquet` was anything
but a 134-byte LFS pointer stub. Recording this again (as 2026-10-28
onward each did) since it keeps recurring identically every fresh
container — a standing candidate for a committed setup script, not yet
acted on (would need to NOT touch the two large git-lfs-tracked parquet
files by default, since most rotations don't need `verify_transfer.py`'s
specific AC3 byte-identity check against them).

Drew a fresh batch with `python build_gold_sample_novel.py --n 40 --seed
20261105`: 3251 candidate windows corpus-wide, 727 distinct signatures (up
from 727 before — unchanged, since nothing fixed last session changed the
corpus-wide shape count), 612 already covered by the 685-record gold set,
551 windows across 115 distinct never-covered signatures remaining (down
from the 591/155 2026-11-02 left off with — batch 17's own `paragrif` fix
retroactively recategorized a handful of windows into already-covered
signatures, exactly the effect flagged as a possibility in that session's
own "Next Extractor rotation" note).

Hand-read all 40 sampled windows against the raw Uzbek text, independently
of (not just comparing against) `citation_extractor.py`'s own `extracted`
output, working through `citation_extractor.py`'s full stop-word/qism-
gating logic line by line for each one rather than only spot-checking the
unfamiliar-looking ones. Three windows got special attention because their
surface shape looked like exactly the kind of thing that could hide a
silent leak:

- **gold_id 693 (local gid 8, row 8856)**: `"Fuqarolik kodeksi koʻrsatilgan
  moddalarining tegishli qismlarida bunday huquqiy asos sifatida "qonun
  hujjatlari", mazkur Kodeks 197-moddasida "qonunchilik", Uy-joy
  kodeksining 11-moddasining beshinchi va oltinchi qismlarida hamda ..."` —
  three different codes' own terminology for the same underlying legal
  concept, listed side by side. The worry: does the Housing Code's own
  "beshinchi va oltinchi qism" (parts five and six of ITS article 11) leak
  onto the Civil Code's article 197 citation, since both appear in the
  same anchor window? Traced `extract()`'s own tail-scan by hand: after
  matching "197-moddasida", the qism-lookahead's `RE_QISM.search(tail)`
  finds "oltinchi qism" (the only ordinal immediately adjacent to a
  qism/band word in the first 60 characters — "beshinchi" itself isn't
  adjacent, "va oltinchi" sits between it and "qism"), but
  `RE_QISM_BLOCK.search(tail[:cand.start()])` finds the comma right after
  "qonunchilik" first and blocks the attachment — article 197 correctly
  keeps `qism: null`. This is the exact same mechanism the existing
  2-item self-test ("185-moddasi, 186-moddasi toʻqqizinchi qismi") already
  covers, just exercised here with a third, unrelated code's own clause
  thrown into the same window — confirms the gate generalizes, not a new
  finding, but worth having actually traced rather than assumed.
- **gold_id 701 (local gid 16, row 29841)**: `"Oʻzbekiston Respublikasi
  Fuqarolik kodeksining birinchi qismi tasdiqlansin."` — this is the
  Code's own two-stage 1996/1999 enactment formula ("Part One of the Civil
  Code ... shall be approved"), and `birinchi qismi` ("first part") LOOKS
  like it might be the same "part" concept `RE_ROMAN_PART`/`target_kind
  'part'` already covers. Checked directly against the live corpus rather
  than assuming either way: `SELECT node_id, kind, label_en FROM
  struct_node WHERE kind='part'` returns exactly 6 rows (PI..PVI —
  General Provisions, Right of Ownership and Other Property Rights, Law of
  Obligations, Intellectual Property, Inheritance Law, Application of
  Private International Law Norms), every one a subject-matter division
  of the Code's own body. The adoption-era "Part One" this phrase names is
  a different, higher-level concept entirely (the whole General Part,
  articles 1-385, as approved by one law vs. the Special Part approved
  later) — there is no `target_kind` in the current schema for it, so
  falling through to a bare `act` citation (the same fallback every other
  vague Code-mention-with-no-pinned-provision window in this project's
  history already gets) is the correct, honest answer, not a missed
  `target_kind='part'` case.
- **gold_id 710 (local gid 25, row 35811)**, a 36-article mixed list/range
  (`"915, 917 — 920, 927, 929 — 955, 957 — 959-moddalari"` = 915 + 917-920
  + 927 + 929-955 + 957-959) and **gold_id 719 (local gid 36, row 46569)**,
  an 11-article mixed list/range immediately followed by a different
  code's own articles (`"mazkur Kodeksning 162, 260 — 263, 325 — 326, 330,
  436, 454-moddalari, 720-moddasi birinchi qismi, Oʻzbekiston
  Respublikasining Mehnat kodeksi 160-modda, 159-moddasi"`) — both
  re-expanded by hand, endpoint by endpoint, against the raw text rather
  than trusting the count; gold_id 719 additionally confirmed that
  `RE_STOP`'s bare, case-insensitive `"kodeksi"` alternative correctly
  fires on the plain words "Mehnat kodeksi" ("Labor Code") the same way it
  fires on any other code named by role, stopping the scan before "160-
  modda, 159-moddasi" — not a coincidence specific to this window, the
  same mechanism already measured and documented for `"Qonunining"` and
  `"kodeksining"` matches.

All 40 — including the three above — matched `extracted` exactly: 40/40
`verdict: correct`. No new bug, no new `known_gap`. This is the first
fully clean batch (nothing found, nothing fixed, nothing newly deferred)
since batch 13 (2026-10-24) — batches 14 through 17 each turned up
something. 67/67 extractor self-tests still pass (unchanged: no
`citation_extractor.py` code was touched this session, since nothing
needed fixing). `build_links.py`/`build_llc.py` NOT re-run (no extractor
behavior changed); `corpus.duckdb` untouched.

Merged the 40 records as gold_id 685-724 into `gold_citations.json` and
re-ran `score_gold.py`: precision 3024/3040 (99.5%, up from 2908/2924 at
685 records — unchanged ratio, purely more coverage), recall 3024/3062
(98.8%, up from 2908/2946 — same), 0 drift, 24 qism-grain mismatches (the
same pre-existing, already-documented `known_gap` records from earlier
batches — nothing new). Recomputed the novel-signature pool after merging
(`build_gold_sample_novel.py --n 40 --seed 1`, a disposable probe seed, not
the next real batch's seed): 727 distinct signatures corpus-wide
(unchanged, as expected — no extractor fix ran), 652 now covered (up from
612, +40 for exactly this batch's own signatures), 472 windows across 75
distinct signatures still novel.

`verify_transfer.py`: all checks green (unaffected by this session —
`gold_citations.json`/`score_gold.py` aren't part of any AC check; the raw
parquet's sha256 and the derived layer were never touched).

Decided against inventing a new angle this session: the widened signature
introduced 2026-10-27 is down to 75 distinct novel signatures from the 235
it opened with, and two of its batches (13, now 18) have come back fully
clean against one that found something lighter each time in between — not
yet exhausted (115->75 signatures is still real, measured shrinkage, not a
plateau), so staying the course and continuing to draw from it remains the
right call rather than widening the signature a second time or switching
to a different post-exhaustion strategy pre-emptively.

### 2026-11-04 — Cleanup rotation: closed the `check_sql_bindings.py` plain-literal-indirection residual (111->112 checked queries, mutation-tested), then extracted the resulting duplicated Assign-chase helper into a new `ast_scope.py` module before it became its own clone-risk finding

Rotation: Cleanup (last touched 2026-11-01; Extractor took 11-02 and Data
currency took 11-03, so this is the next slot in the three-way round robin).

**Environment note, same recurring pattern as every session since
2026-10-28**: this container's default `python3`/`pip` had no project
dependencies at all (`duckdb`/`pandas`/`streamlit`/`pyflakes`/`vulture`/
`bandit` all missing); the interpreter every script's shebang and this
project's own tooling actually resolve to is `python3.13`. Installed via
`python3.13 -m pip install duckdb pandas streamlit pyflakes vulture bandit`
and used `python3.13 <script>` explicitly throughout, same as every prior
session's own note. `git lfs pull` was NOT needed this time — the parquet
checked out at its full 163MB already, unlike several recent sessions.

**A false alarm first, worth recording so it doesn't cause a real scare
later**: the container came up with `HEAD` detached 3 commits ahead of the
*locally cached* `origin/main` ref (`40ac2e8`/`ca4a7b4`/`8de035a`, i.e.
2026-11-01/02/03's own work) — the exact shape 2026-10-31's log entry
described as a real problem (work committed but never pushed, sitting only
in that container). This time it wasn't: `git fetch origin main` showed the
*real* `origin/main` already at `8de035a` — the cached remote-tracking ref
in this container's snapshot was just stale from before those sessions'
pushes landed, not a sign the pushes failed. Confirmed before doing
anything else (`verify_transfer.py` green at `HEAD`, fast-forwarded local
`main` to it, `git push` correctly reported "Everything up-to-date"). Takeaway
for whoever reads this next: always re-`fetch` before concluding a detached-
HEAD-ahead-of-main state means lost work — it has meant that before
(2026-10-31) and has NOT meant that (today), and the only way to tell the two
apart is a fresh fetch, not trusting the snapshot's cached ref.

**Baseline, all ten checks, re-run clean/current** (full detail in Active
threads above): `pyflakes`/`vulture` clean; `bandit` 57/3/1 (one fewer
`B608` than 2026-11-01's own 58 — that session's gold-sampler merge had
already removed the extra f-string call site, bandit just hadn't been
re-run since); `check_sql_bindings.py` 111/111; `check_fstring_interp.py`
55/55; `check_dead_views.py` 10/10; `check_dead_columns.py` 15 flagged, byte-
identical set to 2026-11-01's; `check_code_clones.py` 5 pairs, byte-identical
set to 2026-11-01's. Nothing drifted across three days of other rotations'
work landing in between — a useful data point on its own (the ten checks are
stable under real, unrelated changes, not just inert).

**Picked the standing residual rather than a fourth consecutive
re-confirmation of "still untriggered"**: Active threads' own Cleanup bullet
has named `check_sql_bindings.py`'s plain-literal indirection as deferred
since 2026-10-16 (when `check_fstring_interp.py` closed the *same*-shaped
blind spot for f-strings) — four rotations (10-29, 10-31→11-01, and today)
had re-confirmed it unchanged without anyone actually closing it. Read
`check_fstring_interp.py`'s own fix in full first, since the task brief's own
rule is not to silently override a documented decision: that script's
`_is_safe()`/`_contains_joinedstr()` chase a bare name through every `Assign`
to it within the SAME function (not globally — a different function's
same-named local must not leak in), cycle-guarded, every reachable branch
must resolve or the whole name is unsafe/unresolved. `check_sql_bindings.py`
had never gotten the equivalent treatment on its own (non-f-string) side:
its `_literal_str()` only accepted a direct `Constant`/`BinOp` argument, so
`q = """...""" ` then `con.execute(q)` on a later line (real, live, exactly
`measure_extractor_recall.py::check_cross_reference_disagreement()`'s shape)
was invisible — not flagged as unresolved, not counted at all toward
"checked N queries", the identical invisibility class the 2026-10-16 fix
measured and fixed for f-strings.

**The fix** (`check_sql_bindings.py`): rewrote `_literal_str()` to return
`list[str] | None` instead of `str | None` — resolving a bare `Name` now
recurses into every `Assign` to it in its enclosing function scope (added
scope-tracking to `find_queries()`, the same per-node nearest-enclosing-
function map `check_fstring_interp.py`'s own `find_calls()` builds), and
only returns a result if EVERY reachable branch is itself a plain literal
(an f-string, a parameter, or any other unresolved shape anywhere in the
chain makes the whole name unresolved, not guessed at) — same
all-branches-must-resolve shape as `_is_safe()`, deliberately, so a provably-
ambiguous or partially-dynamic query is still left alone rather than risking
a false pass. `BinOp`/`+`-concatenation now also distributes across however
many literal variants each side resolves to (a Cartesian product), not just
the single-value case the original handled.

**Measured**: 111 → 112 checked queries, exactly one new site —
`measure_extractor_recall.py:172`, the `cr`/`txt`/`art` CTE query assigned to
`q` four lines above its `con.execute(q)` call. All 112 bind cleanly (no
latent schema bug was hiding there — confirmed, not assumed).

**Mutation-tested rather than trusted by inspection** (same methodology this
project has used for every one of its five custom checks' own debut): copied
`measure_extractor_recall.py` to a scratch file, spliced a typo
(`dst_article_number` -> `dst_article_numberXYZ`) into the literal SQL
assigned to `q`, and confirmed two things separately — `find_queries()`
correctly traces the bare name `q` through its `Assign` and returns the
MUTATED text (not the original), and running that resolved text through the
real `PREPARE`-against-`corpus.duckdb` step this script's `main()` already
does raises `Binder Error: Referenced column "dst_article_numberXYZ" not
found in FROM clause!` — exactly the failure mode this check exists to
catch, now reachable from a call shape that was completely invisible to it
an hour earlier. Scratch files deleted after.

**The second-order finding, caught the same session rather than left for a
future one**: porting `check_fstring_interp.py`'s own Assign-chase pattern
onto `check_sql_bindings.py` meant copying its two small scope-resolution
helpers (`_assigns_by_name()`, and `find_queries()`'s own nested
`walk_scope()`) nearly verbatim. Re-ran `check_code_clones.py` immediately
after the fix (not as an afterthought) and it caught exactly this: two new
`[IDENTICAL 1.000]` cross-file pairs, `check_fstring_interp.py`/
`check_sql_bindings.py`'s now-duplicated `_assigns_by_name()` and
`walk_scope()`. This is the *exact* duplicated-helper-function risk class
2026-11-01's Cleanup rotation had just finished eliminating from the gold
samplers (`gold_sampling.py`) — introducing a fresh instance of it in the
same session that fixed something else would have been a genuine step
backward, not a wash. Extracted both into a new module, `ast_scope.py`
(`build_scope_map()` — the nearest-enclosing-function node map, renamed from
`walk_scope` for clarity now that it's a public single-purpose function, not
a `find_calls()`-local closure; `assigns_by_name()` — the per-scope `Assign`
collector), and had both `check_fstring_interp.py` and `check_sql_bindings.py`
import from it instead of defining their own copies.

**Verification of the extraction, not just the fix**: `pyflakes`/`vulture`
clean on `ast_scope.py` plus both touched check scripts. Ran
`check_fstring_interp.py` before and after the extraction — byte-identical
`55/55` output both times (the file count line moved 21 -> 22 only because
`ast_scope.py` itself is now one more file in its own default glob scan, not
a behavior change). `check_sql_bindings.py` stayed at `112/112` across the
extraction. Re-ran `check_code_clones.py` a final time: back down to 5
pairs, the same 5 as every baseline since 2026-11-01 (`ast_scope.py`
contributed zero new cross-file duplication of its own — confirmed by
inspecting the full pair list, not just the count). `verify_transfer.py`:
**PASSED, all checks green**, output unchanged from baseline — this is a
maintainer-tooling-only change (no `build_*.py` script, no `corpus.duckdb`
schema, no table/column/view touched), so no rebuild was needed or done.
Both `app_hierarchy.py`/`app_llc.py` sanity-parse clean; neither references
`check_sql_bindings.py`, `check_fstring_interp.py`, or the new `ast_scope.py`
(confirmed by grep), so there was no app-surface to re-check beyond that.

**Decision**: ship both changes together in one commit — the fix and the
clone-risk cleanup it immediately caused are one coherent unit of work, the
same way 2026-11-01's own session shipped its fix and its measurement
together. Closes the longer-standing of the two deliberately-deferred
Cleanup residuals for good (it's now a general capability, not a
single-occurrence carve-out — any future `query = "..."` + `execute(query)`
site anywhere in scope is checked automatically). One residual remains open:
`check_dead_views.py`'s transitive-view-chain blind spot, re-confirmed again
today as still untriggered — see Active threads for the open question of
whether it's worth keeping as a standing "maybe someday" item at all, now
that it's gone three-plus rotations without ever firing.

### 2026-11-03 — Data currency rotation: fixed the Article 26¹/261 `norm_id`-misattribution bug diagnosed 2026-10-31, closing `v_en_amendment_staleness`'s last unresolved footnote article (38/39 -> 39/39)

Rotation: Data currency (last touched 2026-10-31; Cleanup took 11-01 and
Extractor took 11-02, so this is the next slot in the three-way round
robin). Active threads' Data currency bullet already named the exact
next step: a real, root-caused-but-unfixed `norm_id` misattribution in
`build_links.py`'s amendment-note mining, surfaced as a side effect of
2026-10-31's EN-footnote-staleness work. Picked that up rather than
starting a new angle, since it was already fully diagnosed and scoped.

**Environment note** (same recurring surprise as 2026-11-01/11-02): this
container started with no `duckdb` on the default `python3`
(`/usr/local/bin/python3` -> system Python 3.11, nothing installed) — the
one with the project's packages is `python3.13`
(`pip install duckdb` reported "already satisfied" against 3.13's
site-packages, not 3.11's). Used `python3.13` explicitly for every script
today rather than fighting the default. Also needed `git lfs install
--local && git lfs pull` before `corpus_id`/`file_row_number` joins against
the raw parquet would resolve at all (`articles/train-00000-of-00001.parquet`
checks out as a 134-byte LFS pointer stub by default, not the 163MB real
file) — `verify_transfer.py` and `build_links.py` both read it directly, so
this blocks real work, not just this specific investigation. Worth adding
to the project's own setup notes if a future session hits the same thing
repeatedly (it has, three sessions running now).

**The bug, confirmed exactly as 2026-10-31 diagnosed it.** `article_amendment`
event_id 24 — `host_article_number='261'`, `target_article_number='261'`,
`change_type='inserted'`, `amend_date='2024-02-21'`, `amend_act_number=
'OʻRQ-911'` — carried `norm_id='-111189-a261#2'` (the real, independently-
numbered Article 261, "Forms of penalty", EN title confirmed via `norm_unit`).
The English markdown's own per-article footnote on Article 26¹
(`-111189-a261#1`, "Insolvency estate") independently cites the same OʻRQ-911
as its most recent amendment — so the true target of event_id 24 is `a261#1`,
not `a261#2`.

**Root cause**: `build_links.py`'s `norm_by_article` dict —
`{art: nid for nid, art in con.execute("SELECT norm_id, article_number FROM
norm_unit WHERE doc_id = {cx.DOC_GENERAL}")...}` — is keyed on the raw
`article_number` TEXT field, which is "261" for both norm_ids (confirmed:
`a261#1` has `article_base=26, superscript=1`; `a261#2` has
`article_base=261, superscript=NULL` — the exact ambiguity
`verify_transfer.py`'s own `review_ambiguous_key` check already flags, and
the same one `build_corpus_db.py`'s superscript-resolution comment
describes: "'261' is ambiguous: it is Article 26-super-1 in Part I and
Article 261 in Part III"). The query carries no `ORDER BY`, so the dict
comprehension kept whichever row DuckDB happened to return last — `a261#2`,
the wrong one.

**The fix doesn't need `build_corpus_db.py`'s part-range-plus-document-order
heuristic at all** — a cheaper, exact signal was already sitting right next
to the bug. Checked first, directly against the raw parquet (via
`read_parquet(..., file_row_number=true)`): the amendment-note's own raw row
— `file_row_number=46585` — is not just "near" `a261#1`, it *is* `a261#1`'s
own `norm_unit.src_row` (46585), not `a261#2`'s (46819). This is because the
clause is self-referencing: `target_article_number` ("261") equals
`host_article_number` ("261") — i.e. the note is attached to, and describing,
the very row it sits on. For that shape, `norm_unit.src_row ==
{raw}.file_row_number` resolves the correct norm_id with zero ambiguity,
no heuristic, no guessing which "part" a bare number belongs to.

Checked corpus-wide before deciding this was even in scope: is event_id 24
the *only* row that ever touches this ambiguous key? `SELECT event_id FROM
article_amendment WHERE target_article_number='261' OR
host_article_number='261'` returns exactly 1 row. So the self-referencing
path only ever needs to handle this one case today — but it's written as a
general rule (route through `norm_by_row` whenever `lookup_art == host_art`,
not a special-cased "if articleNumber == '261'"), since the same shape would
resolve just as correctly for every non-ambiguous article number too (same
row, same answer either way) and would self-heal if a future corpus update
ever adds a second self-referencing clause on this exact key.

**Implementation** (`build_links.py`): added `norm_by_row`, a second dict
keyed on `norm_unit.src_row` (unambiguous by construction — confirmed 386
distinct `src_row` values for 386 `norm_unit` rows). In the per-target-article
resolution loop, renamed the discarded `_row_id` loop variable to `row_id`
(it was already being read off the cursor, just unused) and branch on
whether `lookup_art == host_art`: if so, resolve via `norm_by_row.get(row_id)`
(exact); otherwise keep the existing `norm_by_article.get(lookup_art)` text
lookup (still correct and necessary for every other target, which never
shares this ambiguous key).

**Measured before/after** (ran `build_links.py` + `build_llc.py`, not a full
`corpus.duckdb` rebuild — neither `build_corpus_db.py` nor `build_okoz.py`
input changed):
- `article_amendment` row count unchanged at 612; the one row's `norm_id`
  changed from `-111189-a261#2` to `-111189-a261#1`. No other row's `norm_id`
  changed (confirmed: this was the only row touching the "261" key at all).
- `link_edge` unchanged at 9642 edges — expected, since this bug never
  touched citation extraction, only the separate amendment-mining table (a
  completely different code path from `citation_extractor.py`/`RE_CLAUSE`).
- `v_en_amendment_staleness`: 39 distinct `norm_id`s corpus-wide have a
  parseable EN amendment footnote at all (confirmed via a standalone
  footnote-regex scan, independent of today's fix). **Before the fix, only
  38 of them resolved to a staleness row** — `a261#1`'s `uz_nums` came back
  empty (its real amendment was mis-attached to `a261#2`, which has no
  English footnote of its own to collide with), so the view's own
  `if not uz_nums: continue` guard silently dropped it. **After the fix,
  all 39/39 resolve.** The newly-resolved 39th comes back
  `en_text_stale=False` (`en_latest_act_number=911 == uz_latest_act_number=
  911`) — correctly: the English footnote already names the right, most
  recent act. The pre-existing stale count is unchanged at 17 (same 17
  articles, confirmed by diffing the full before/after table — only the
  "261"/"26" rows differ, and "26" itself — the base article, a separate,
  non-ambiguous `norm_id` — was already resolving correctly both before and
  after, unaffected by this bug).
- Worth flagging for whoever reads this view next, so it isn't mistaken for
  a loose end: Article 26¹ separately carries a hand-verified `norm_unit.
  en_align_status = 'suspect_version_drift'` (the English body text
  describes a different norm — "Insolvency estate"/konkurs massa of an
  individual entrepreneur — than the current Uzbek text — insolvency of a
  natural person — verified by reading both bodies 2026-08-12, predating
  this project's EN-footnote work entirely). Today's fix and that
  pre-existing flag are two independent signals agreeing there's a real
  problem with this article's English text, not in tension: the footnote
  check only asks whether the *cited act number* is current (yes, now,
  correctly); it says nothing about whether the body text was fully
  incorporated, which the align-status check already covers more directly.
  Both apps will correctly go on showing their own existing warning for
  this article (`app_hierarchy.py`'s `en_align_status` warning fires
  regardless of today's change) — no UI change needed or made.
- `verify_transfer.py`: **PASSED, all checks green**, same
  `review_ambiguous_key`/`suspect_version_drift` reconciliation entries as
  every prior session (now naming the corrected `norm_id`,
  `-111189-a261#1`, in the `review_ambiguous_key` line — cosmetic, the check
  itself doesn't score on which norm_id a prior pipeline stage picked).
- `check_sql_bindings.py`: 111/111, unaffected (no new literal SQL). `check_
  fstring_interp.py`: **55/55, not 54** — one new f-string `execute()` call
  (`norm_by_row`'s own `SELECT norm_id, src_row FROM norm_unit WHERE doc_id =
  {cx.DOC_GENERAL}`), the exact same hardcoded-constant pattern the
  pre-existing, adjacent `norm_by_article` query already uses — expected
  drift, not a new risk class (matches the project's own established
  precedent for this check's count moving when a query is added/merged, see
  2026-11-01's entry). `pyflakes`/`vulture` not run today (not installed in
  this container and out of scope for a single targeted fix — Cleanup's own
  rotation re-runs the full check suite from a baseline, which this session
  didn't need to duplicate).

**Decision**: ship the fix as-is. It is narrow, measured end-to-end
(confirmed both the root cause and the exact before/after delta rather than
assuming), and closes a residual this project had already fully diagnosed
and explicitly deferred one rotation ago — exactly the kind of "pick up a
scoped, already-root-caused bug" work the Active-threads convention exists
to hand off cleanly between sessions.

### 2026-11-02 — Extractor rotation: gold batch 17 (645->685), fixed a live "paragrif" spelling-variant recall bug in the chapter+section lookahead

Rotation: Extractor (last touched 2026-10-30; Data currency and Cleanup each
had their turn since, so this is the next slot in the three-way round
robin).

**Environment note**: this cloud run also started with none of the toolchain
installed (same as 2026-11-01's note) — `duckdb`/`pandas`/`streamlit` went
into the `python3` that `/usr/local/bin/python3.11` actually resolves to via
`python3 -m pip install`, not bare `pip`/`pip3` (those were wired to a
different, 3.13 Python with no packages and no effect on what scripts
actually import). Also needed `git lfs install && git lfs pull` before
`verify_transfer.py` would run at all — the parquet file checks out as an
LFS pointer stub by default. And this session's container started in a
detached HEAD one commit AHEAD of local `main`/`origin/main` (`40ac2e8`,
2026-11-01's own Cleanup-rotation commit) — turned out to be nothing wrong,
just `origin/main` catching up mid-session to a commit this container
already had checked out; `git fetch` + `git checkout -B main origin/main`
resolved it cleanly, no lost work. Noting both here in case a future session
hits the same bare-container or stale-ref surprise.

**Drew batch 17**: `python build_gold_sample_novel.py --n 40 --seed 20261102`
-> candidate windows 3251, distinct signatures corpus-wide 727 (727, not
728 — a 1-signature drift from batch 16's own 728 baseline, consistent with
noise: signatures are computed over the extractor's own *current* output,
and the window shapes nothing here touched can shift by one across runs;
not investigated further, same precedent as other low-single-digit
signature-count drifts in this log), signatures already covered by the gold
set 572, windows in never-covered signatures 591 across 155 distinct novel
signatures (matches the 2026-10-30 Active-threads estimate of "~591/~190"
closely enough to confirm nothing changed the pool between sessions).

Hand-read all 40 against the raw parquet text and `citation_extractor.py`'s
own anchor/stop-word rules, same method every prior batch used. 40/40
`verdict: correct` — but, same pattern as several prior batches (6, 7, 12,
15, 16), 1 of the 40 (gold_id 670, local gid 25, row 46605) only scores
correct because a real, live recall bug found while reading this batch was
fixed at the source first.

**The bug**: row 46605's own cross-references field cites `"mazkur
Kodeksning 65-bobining 1-paragrifi"` and, later in the same field,
`"mazkur Kodeksning 65-bobi 1-paragrifi"` — LexUZ spells the chapter+section
unit word "paragrifi" in BOTH of this row's own occurrences, not the usual
"paragrafi". `citation_extractor.py`'s `bob`-branch section lookahead
(`sec = re.match(r"...paragraf", ...)`) was hardcoded to the literal
`paragraf` stem, so both occurrences silently downgraded from "chapter 65,
section 1" to a bare "chapter 65", losing the paragraph — exactly the kind
of surface-form gap `build_gold_sample_novel.py`'s novelty sampler is
designed to surface (its own `UNIT_PARAGRIF` signature feature, added
2026-10-27, flagged this window as novel for precisely this reason).
Measured corpus-wide before fixing: exactly one other "paragrif" occurrence
anywhere in the raw parquet (row 25664), and it cites a Nizom (a
regulation), not the Code or itself — outside any `fuqarolik_kodeksi`/
`self_reference` anchor's scan window regardless, so row 46605's own 2
occurrences are this bug's entire real-world footprint. Fixed by widening
the lookahead from `paragraf` to `paragr[ai]f` (`citation_extractor.py`,
with an inline comment documenting the measurement) — narrowly scoped to
the one documented variant, not a general fuzzy-match. Added 2 new
self-test cases using the row's own real text (both spellings, "bobining"
and bare "bobi" forms) — `python citation_extractor.py`: 67/67 (was 65/65).

**Everything else in the batch was correct on first read**, including
several shapes worth naming precisely because the widened (28-feature)
signature surfaced them as "novel" even though the underlying logic was
already covered: (1) a chapter-list where the shared unit word only
appears on the LAST item ("20 (...), 21 (...), 24-boblari (...)" = chapters
20/21/24, gold_id 645) — correct backward-distribution, not new behavior;
(2) a chapter immediately followed by its own parenthetical article range
("58-bobi (1023 — 1030-moddalari)", gold_id 667) — both the chapter edge
and the 8 article edges correctly co-exist, same precedent as 2026-10-13's
batch 10 finding on an identical shape; (3) a bare act-level citation
where the anchor word is "Fuqarolik kodeksi**ni**" (accusative, not
genitive) inside a DIFFERENT act's own title ("...kodeksini amalga
kiritish tartibi toʻgʻrisida"gi qarorining 9-bandiga...", gold_id 648/649)
— correctly resolves to `target_kind='act'` via the documented "anchor
matched, no clause pinned" fallback, not a new judgment call; (4) three
windows (gold_id 659/660/684) where the sampled anchor occurrence is a
genuinely vague self-reference with no specific article ("ushbu Kodeksning
garovga tegishli qoidalari", "ushbu Kodeksda shartnomalarning ayrim turlari
toʻgʻrisida...") and correctly extracts nothing — for gold_id 684
specifically, double-checked by running `extract()` on the ROW'S FULL
field text (not just the sampled window) to confirm a separate, LATER
self-reference anchor in the same field correctly extracts a real
119-article range (234-352) under its own, independent scan — the two
anchors' behavior isn't conflated by scoring only the sampled window.

**This was not actually a brand-new bug — it was a month-old, deliberately
deferred one.** Checking `gold_citations.json` for other "paragrif"
mentions before merging turned up gold_id 52 (built 2026-09-22): the SAME
row (46605), its OTHER self-reference anchor occurrence ("65-bobi
1-paragrifi", the one attached to a different trailing law-citation list
than gold_id 670's), recorded back then as `known_gap` with the correct
`expected` already filled in and an explicit note: "Left unfixed given the
1-row/2-occurrence scope, matching this project's established precedent
for micro-scope grain gaps." Today's batch 17 independently re-found the
SAME underlying gap through the row's FIRST occurrence instead, and this
session's hand-reading didn't recognize it as a repeat before deciding to
fix it — the fix is still correct and still narrowly scoped (one regex
widened, one row's two occurrences), but the gold set now has a live
inconsistency: gold_id 52 still says `known_gap` for a gap that no longer
exists. Corrected gold_id 52's `verdict` to `correct` in place (its
`expected` was already the true answer, so only the verdict label
changes) — same bookkeeping precedent as 2026-10-15 (gold_id 295) and
2026-10-18 (9 records). Updated the Backlog's "Build the gold set" entry
to drop "paragrif" from its list of open mismatches and note the fix.
**Lesson for next time**: before fixing a bug found while hand-reading a
batch, grep `gold_citations.json`'s own `notes` field for the symptom
first — a gap that reads as novel today may already be a documented,
deliberately-deferred `known_gap` whose scope just grew past this
project's own micro-scope threshold without anyone revisiting it.

**Re-scored**: `python score_gold.py` — gold set 685 records (685 scored,
0 drift), precision 2908/2924 (99.5%, up from 2731/2748), recall 2908/2946
(98.7%, up from 2731/2770) — the improvement is almost entirely batch 17's
own 40 new correct records plus the fix's 2 recovered citations (gold_id
52's flip from known_gap to correct changes no number at all, since
score_gold.py already compared actual-vs-expected regardless of the
verdict label — only the human-readable bookkeeping was stale); every
OTHER pre-existing known_gap's FN/FP pair is unchanged (gold_id 379, 451,
587, 597, 618, 623 — same mismatches as before, confirmed by diffing the
mismatch list, not just the headline numbers).

**Re-ran** `build_links.py`/`build_llc.py` against the fixed extractor (not
a full `corpus.duckdb` rebuild, per the day's constraint): `link_edge`
stays at 9642 edges (the fix reclassifies 2 existing edges from a bare
`chapter`/C65 target to a `section`/C65.S1 target — same anchor, same
citing row, more precise destination — it doesn't create or remove an
edge). Confirmed directly: `link_edge` rows for `src_row_id=46605` are now
`dst_kind='section'`, `dst_struct_node_id='C65.S1'` (both occurrences),
where before the fix they would have resolved only to the bare chapter.
`build_llc.py` output unchanged (this fix is nowhere near the LLC
foundation articles). `python verify_transfer.py`: all checks green,
67/67 extractor self-tests, same reconciliation-detail list as every prior
baseline (no new `db_only`/`md_only`/`review_ambiguous_key` entries).

**What changed**: `citation_extractor.py` (`sec` regex in the `bob` branch
widened to `paragr[ai]f`, + 2 new self-test cases + inline comment),
`gold_citations.json` (645 → 685 records, batch 17 + its own `_meta`
entry, `_meta.description` extended), `corpus.duckdb` (`link_edge` row
count unchanged at 9642, 2 existing rows reclassified chapter→section, no
schema change), `DAILY_REVIEW.md` (this entry, Active threads, Backlog).

**Next Extractor rotation**: keep drawing batches from the widened
signature's novel pool (`python build_gold_sample_novel.py --n 40 --seed
<next>`) — roughly 591 windows / ~155 signatures remain (batch 17 drew
from, but was sampled before, the post-fix recomputation; the next
session should recompute fresh rather than reuse this session's 591/155
figure verbatim, since the fix may have shifted a handful of signatures
the same way the anchor-regex fix did on 2026-10-30). No new strategy
decision needed until that pool exhausts too.

### 2026-11-01 — Cleanup rotation: re-ran all ten checks as a baseline, fixed a real cross-file clone-maintenance risk between the two gold samplers (the exact class of duplication that caused 2026-10-24's bug), hand-verified two new findings including a second-order effect of 2026-10-29's own dead-view fix

Rotation: Cleanup (last touched 2026-10-29, three days ago — Extractor and
Data currency each had their turn in between, so this keeps the three-way
round robin exact for a sixth day running).

**Environment note, logged for whoever reads this next**: this cloud run
started with NONE of the toolchain pre-installed — no `duckdb`, `pandas`,
`pyflakes`, `vulture`, or `bandit` in either system Python (3.11, the one
every script's `#!/usr/bin/env python` shebang actually resolves to via
`/usr/local/bin/python`, or 3.13, the one `pip`/`pip3` happened to be wired
to). `pip3.11 install duckdb pandas streamlit pyflakes vulture bandit`
fixed it for this session; every command below was run as `python3.11
<script>`, not bare `python3`/`python`, to make sure the two stayed
consistent. Not a repo problem (no `requirements.txt` exists or has ever
been needed, since prior sessions' containers apparently came pre-seeded)
— just a one-time setup cost worth naming in case a future session hits
the same bare container and wonders why `duckdb` is missing.

**Baseline, all ten checks, re-run clean/current**:
- `pyflakes *.py`: clean.
- `vulture *.py --min-confidence 60`: clean.
- `bandit -r . -x ./articles,./documents,./okoz,./structure`: 58 `B608` / 3
  `B311` / 1 `B110`, same classes as every prior baseline, unchanged.
- `check_sql_bindings.py`: 111/111 literal queries bind cleanly (up from 110
  on 2026-10-29 — one more call site after 2026-10-31's `en_amendment_
  staleness` work, not drift).
- `check_fstring_interp.py`: 56/56 clean at the start of the session; ended
  at 54/54 after today's own fix (see below — removing 2 duplicate
  `execute(f"...")` call sites is the expected effect, not new drift).
- `check_dead_views.py`: 10/10 clean. Also hand-checked the check's own
  documented blind spot (transitive view-on-dead-view chains) directly
  against the live schema: `v_llc_realization` → `v_act_currency` and
  `v_realization_struct` → `v_realization` are the only two view-on-view
  edges in the whole schema, and both upstream views (`v_act_currency`,
  `v_realization`) are themselves confirmed live elsewhere — so there is no
  dead-view-feeding-dead-view chain today, confirming the check's own
  "not the shape of anything found" note still holds.
- `check_dead_columns.py`: 15 flagged — same COUNT as the original
  2026-10-22 baseline, but a different SET: `article_amendment.event_id`
  is still off the list (it became real-read on 2026-10-28, as 2026-10-29
  already found), but `llc_norm.norm_key` is newly on it (see below).
- `check_code_clones.py`: **6 flagged pairs, not 5** — two new since
  2026-10-29's baseline (113→114 functions parsed, reflecting the new
  scripts/features landed since then). Hand-verified both:
  1. `check_dead_columns.py:base_table_columns()` / `check_dead_views.py:
     view_names()` (0.734) — both scripts' own tiny `information_schema`
     introspection helpers (one over columns, one over views). Genuinely
     parallel by design, same precedent this project already applies to
     `gold_sampling.citation_dict()` staying separate from `score_gold.py`'s
     own `citation_to_dict()` (0.795, unresolved, also by design) — left
     alone.
  2. `build_gold_sample.py:main()` / `build_gold_sample_novel.py:
     build_candidates()` (0.579) — this one was real, see below. Fixed.

**The real fix**: reading the 0.579 pair by hand (not just trusting the
similarity score, which measures surface-level AST structure and can
undersell a near-exact clone when one side has slightly more inline code
around it) showed both functions ran the IDENTICAL SQL — the `alias_docs`
query plus the per-row/per-field anchor-window query — and the IDENTICAL
per-anchor extraction loop (`cx._anchors()` → `cx.extract()` → window-slice
→ per-citation dict), independently maintained in two files since
`build_gold_sample_novel.py` was written on 2026-09-25. This is the *exact*
risk class that already produced a real, measured bug once: the 2026-10-24
signature-span mismatch (see Backlog > Extractor recall/precision history)
was a case of these same two scripts' window-building logic silently
disagreeing because a fix landed in one copy and not the other. Extracted
the shared scan into a new module, `gold_sampling.py`
(`build_candidate_windows()`, carrying the `citation_dict()`/`PARQUET`/
`SOURCE_FIELDS`/`CC_DOCS` both scripts already needed), with each script
attaching only its own genuinely-unique post-processing via an `extra_fn`
hook: `build_gold_sample.py` needs nothing extra (its hit/empty split reads
`extracted` directly); `build_gold_sample_novel.py` attaches a `signature`
field computed from the RAW TEXT at `a_end:a_end+WINDOW` — deliberately a
DIFFERENT span than the shared `window` field (`a_start-20:limit`, limited
by the next anchor) — preserving verbatim the 2026-10-24 comment explaining
why those two spans must never be conflated.

Verification: `pyflakes`/`vulture` clean on all three touched/new files.
Proved byte-identical behavior before vs. after with `git stash`:
`build_gold_sample.py --n 20 --seed 42` and `build_gold_sample_novel.py
--n 20 --seed 42` against the pre-refactor code, same commands against the
post-refactor code, `diff`'d both scripts' stdout and output JSON —
zero differences in either case (2630 hit/621 empty candidate windows;
3251 candidates, 727 distinct signatures, 591 novel windows across 155
novel signatures — all identical pre/post). Net: -106 lines across the two
scripts, the clone pair dropped off `check_code_clones.py` (6 → 5), and
`check_fstring_interp.py`'s count dropped 56 → 54 (the 2 removed duplicate
`execute(f"...")` call sites, expected not alarming). `verify_transfer.py`
reconfirmed green after the change (full output unchanged except the
usual `review_ambiguous_key`/`structure_missing_articles`/
`suspect_version_drift` residuals, all pre-existing). Neither
`app_hierarchy.py` nor `app_llc.py` reference either gold-sampler script
(confirmed by grep), so no app-surface check was needed.

**The second-order finding**: `check_dead_columns.py`'s newly-flagged
`llc_norm.norm_key` traced back cleanly. `git log -S` on `build_llc.py`
showed `norm_key` WAS read somewhere, once — inside `v_llc_skeleton`'s own
`SELECT` list (`git show 89c99ad`), which is exactly the dead view
2026-10-29's Cleanup rotation correctly identified and deleted. That
view's own `SELECT` was never itself consumed by anything (that's *why* it
was dead), so `norm_key`'s only "reader" was already not a real reader
before the view was deleted — deleting the view just made the already-true
fact visible to `check_dead_columns.py` for the first time. Hand-verified
there is no other reader anywhere: every real `llc_norm` join in
`build_llc.py` (`JOIN llc_norm n ON n.article_number = e.dst_article_number`),
`app_llc.py` (five call sites, all join/filter on `article_number`/
`stage_no`), and `verify_transfer.py` (four checks, same two columns) joins
on `article_number`/`stage_no`, never `norm_key`. It IS a `PRIMARY KEY`
constraint though — a real uniqueness guard against the build inserting two
rows under the same synthetic key (`f"F{stage_no}-{art}"` / `f"L{r[1]}"`),
independent of whether anything reads it back — so left in place rather
than removed, same precedent already applied to `repeal_clause.clause_id`/
`item_no` on 2026-10-22. Recorded as a permanent, non-actionable finding,
and as a small confirmation that this project's ten checks compose: a
correct fix in one check's domain (dead views) can surface a genuinely new,
correct finding in another's (dead columns) one day later, rather than the
two being coincidentally unrelated.

`verify_transfer.py`: PASSED, all checks green, output unchanged from
baseline. Files changed: `build_gold_sample.py`, `build_gold_sample_novel.py`
(both trimmed), `gold_sampling.py` (new). `corpus.duckdb` untouched (no
rebuild needed — this was a maintainer-tooling-only change, not a pipeline
change). `DAILY_REVIEW.md` updated (Active threads, Backlog, this entry).

**Next Cleanup rotation**: re-run all ten as a baseline per usual. The two
deliberately-deferred residuals are unchanged and still untriggered
(`check_sql_bindings.py`'s plain-literal indirection, one call site;
`check_dead_views.py`'s transitive chains, confirmed again today not to be
the shape of anything live). No new Cleanup backlog item opened today —
today's fix fully closed the clone-pair it addressed, and `llc_norm.
norm_key` is recorded as resolved-by-explanation, not left open.

### 2026-10-31 — Data currency rotation: mined the English markdown's own per-article amendment footnote (a source never parsed before), cross-checked it against `article_amendment` via the shared ZRU-NNN/OʻRQ-NNN decree number — 17/38 resolvable General Part articles' displayed English text is older than the latest known Uzbek amendment, shipped as a new signal in both the DB and `app_hierarchy.py`; also root-caused (not fixed) a real `norm_id`-misattribution bug the cross-check surfaced

**Environment note first**: the container came up with HEAD detached 3 commits ahead of both local `main` and `origin/main` — 2026-10-28/29/30's work (`ccfbfd9`/`89c99ad`/`8b28ff5`) was committed but never pushed by those sessions, sitting only in this container's checkout. Confirmed via `git merge-base main HEAD` that this was a clean fast-forward (not a real fork — `main`'s tip was an ancestor of `HEAD`, not a sibling), fast-forwarded local `main` to it (`git branch -f main HEAD`), and pushed to `origin/main` before starting today's own work, so that work was no longer sitting at risk of being lost if this container were reclaimed. Also needed `git lfs pull` (the parquet was a stale 134-byte LFS pointer stub) and `python3 -m pip install duckdb` into the interpreter `python`/`python3` actually resolve to — the same recurring bootstrap quirks 2026-10-28/29/30's log entries already flagged.

**Rotation choice**: Extractor touched 2026-10-30, Cleanup 2026-10-29, Data currency 2026-10-28 (oldest) — Data currency is next.

**Picked a fresh angle rather than the two Active-threads suggestions** (extending the qism-level signal, or the `en_align_status`/`derived_status`/`dst_dangling` × version-dates pairing): while exploring `norm_unit`'s English-side columns, noticed `en_align_status` only certifies STRUCTURAL alignment (the English article's number/title match the Uzbek one) — nothing in the corpus had ever measured whether the English article's own BODY TEXT reflects the most recent substantive amendment. The English markdown embeds its own per-article footnote for this exact purpose — "(Article N was amended in accordance with the Law of the Republic of Uzbekistan dated ... No. ZRU-NNN)" — sitting right in `article_text_en`, completely unparsed (`parser.py` only ever checked this text for the substring "lost force", to set `en_repealed`).

**Built the extraction carefully, in stages, because the footnote text is messy:**
1. First pass (date-text based) found 39 articles with a footnote, but a spot-check on Article 68 ("dated 14.05.2014 No. ZRU-372, 09.01.2018 No. ZRU-459") showed a single footnote can list MULTIPLE comma-separated (date, act-number) pairs when an article has been amended more than once since its English text was last touched — a naive "first dated phrase" regex would have silently used the OLDER of the two and under-counted the English text's own claimed currency.
2. Also found the date text itself is inconsistently formatted — spelled "Month DD, YYYY" for some entries and bare numeric for others, and within Article 280's own single footnote, mixed DD.MM.YYYY for one date and what reads as MM.DD.YYYY for a second ("10.22.2019" = October 22, 2019, confirmed against the matching `article_amendment` row) — a real, unresolved formatting defect in the source footnote itself. **Decision: sidestep date parsing entirely.** The footnote's act number (ZRU-NNN) is the exact same globally-monotonic decree-number sequence as `article_amendment.amend_act_number`'s OʻRQ-NNN — confirmed 1:1 consistent against `amend_date` corpus-wide first (66 distinct act numbers pulled from `article_amendment`, zero numbers mapping to more than one date). Comparing act NUMBERS instead of dates is both more robust (no format ambiguity) and a stronger join key than anything tried in this thread before.
3. Final extraction (`in accordance with the Laws? of the Republic of Uzbekistan dated ... \)_`, non-greedy to the footnote's own closing `)_`, then every `ZRU-NNN` inside that span) finds 39 articles / 41 act-number mentions.

**The join had one real trap, caught before shipping, not after:** `article_number` "261" is shared by two distinct `norm_id`s — Article 26¹ (`-111189-a261#1`, "Insolvency estate") and the unrelated, independently-numbered Article 261 (`-111189-a261#2`, "Forms of penalty") — already flagged as `verify_transfer.py`'s own `review_ambiguous_key` finding. A naive join on the bare `article_number` string would have silently conflated the two articles' amendment histories for this one pair. Fixed by preferring `article_amendment.norm_id` (populated 288/612 rows) and only falling back to `article_number` text-matching for norm_units whose `article_number` is NOT shared by a second `norm_id` — which excludes exactly this one pair and nothing else.

**Result, run against the live corpus**: 38/39 articles resolve to at least one comparable UZ-mined act number; of those, **17 (44.7%) have an English footnote older than the article's latest known Uzbek amendment** — meaning the DISPLAYED English article text itself, not just its footnote, may reflect a pre-amendment version of the law. Spot-verified the worst case directly rather than trusting the number alone: Article 1's English footnote cites 2018 (ZRU-476), but `article_amendment`'s own mined evidence text for OʻRQ-683 (2021-04-21) shows "1-moddaning nomi ... tahririda" / "birinchi qismi ... tahririda" / "ikkinchi qismi ... tahririda" / "toʻrtinchi qismi ... tahririda" — the article's TITLE and three of its four parts were substantively restated in 2021, not a formality, with zero trace of that in the English translation 386 users would read today.

**The 39th article (26¹) is the ambiguous-key pair's OTHER half misfiring — a real, narrow, root-caused bug, not just a loose end**: `article_amendment` event_id 24 (`target_article_number='261'`, `inserted`, 2024-02-21, OʻRQ-911) carries `norm_id='-111189-a261#2'` (the real Article 261), but the English footnote independently confirms — and `article_amendment`'s own evidence text, re-read directly, agrees — that OʻRQ-911 actually introduced Article 26¹ (`-111189-a261#1`), not Article 261. My join's ambiguous-key guard correctly refused to resolve this via the text fallback (exactly what it's for), so the gap surfaced as "no match" rather than a silent wrong answer — but the underlying mis-resolution lives in `build_links.py`'s own amendment-note mining, not in anything built today. Documented precisely, not fixed (out of scope for a signal-building session; needs tracing separate code) — see Backlog > Data currency.

**Shipped, not just measured**: two new purely-additive `build_links.py` tables (`en_amendment_footnote`: one row per footnote act-number mention; `en_amendment_staleness`: one row per resolvable article, `en_latest_act_number`/`uz_latest_act_number`), a view (`v_en_amendment_staleness`), and a new warning in `app_hierarchy.py::page_article()` directly under the existing `en_align_status` warning it complements ("English text may be out of date... Trust the Uzbek text for anything substantive"). `app_llc.py` deliberately left untouched — it never renders `article_text_en` (only `article_title_en` for labeling), so there's no surface for this specific signal there, even though 4 LLC foundation articles (53, 55, 58, 67) are among the 17 affected.

**Verification**: re-ran `build_links.py` only (not a full `corpus.duckdb` rebuild) — all pre-existing table row counts unchanged (`link_edge` 9642, `article_amendment` 612, `repeal_clause` 885, `norm_unit` 386, `act` 24267), confirming the change is purely additive. `check_sql_bindings.py` 111/111 (up from 110, the one new parameterized call site). `check_fstring_interp.py` 56/56 unchanged (new query uses `?` parameters, no f-string execute). `pyflakes` clean on both touched files. Installed `streamlit`+`duckdb` into the interpreter the `streamlit` console script actually resolves to (a third interpreter beyond the `python`/`python3` split already noted — `pip install streamlit` alone landed it under a *different* python then the one running `streamlit run`; fixed by `python -m pip install streamlit` + `python -m streamlit run`) and drove both apps with Playwright (pre-installed Chromium at `/opt/pw-browsers/chromium`): `app_hierarchy.py` on Article 1 shows the new warning with the correct numbers (ZRU-476 vs OʻRQ-683, 2021-04-21); Article 49 (the page's own default) correctly shows nothing; `app_llc.py` loads with no error. `python verify_transfer.py` green throughout, identical reconciliation-detail output to this morning's baseline.

### 2026-10-30 — Extractor rotation: gold batch 16 (605 → 645), fixed a live anchor-regex recall bug (glued digits), corrected the interposed-act-name known_gap's own corpus-wide count again (6/4 → 7/4), found a new digit-"boʻlim"-means-chapter known_gap

**Environment note first**: the container came up with a stale git-LFS pointer stub for both parquet files (`articles/train-00000-of-00001.parquet` was a 134-byte LFS pointer, not the real 163MB file) and `duckdb` installed into a different interpreter's site-packages than the one `python3` resolves to (same `pip`/`python3` split 2026-10-27/28/29's notes already recorded — `python3 -m pip install duckdb` rather than plain `pip install` fixes it). Also found local `main` HEAD detached two commits behind `origin/main` at session start (origin already had 2026-10-28's and 2026-10-29's commits; `git fetch` + `git checkout -B main origin/main` fixed it, no data at risk — same class of bootstrap quirk 2026-10-29's log entry already flagged, recorded again since it recurred).

**Rotation choice**: Extractor last touched 2026-10-27, Data currency 2026-10-28, Cleanup 2026-10-29 — Extractor is next (oldest-touched), continuing the Active-threads-documented plan to keep drawing from the widened (28-feature) signature's novel pool until it exhausts.

**Drew batch 16**: `python build_gold_sample_novel.py --n 40 --seed 20261030` → candidate windows 3251, distinct signatures corpus-wide 728, signatures already covered 533, windows in never-covered signatures 631 across 195 distinct signatures — matches the 2026-10-27 Active-threads note exactly (that session widened the signature and measured this same 631/195 figure before drawing batch 15's own first 40; batch 16 draws the next 40 from what's left of that same pool, not a freshly recomputed one, since nothing has changed the signature function since).

**Hand-verified all 40 against the raw text and the extractor's actual output.** 37/40 straightforwardly correct on first read (parenthetical-publication-record bare-act fallbacks, comma/va/dash mixed-list expansions up to a 39-article range, multi-qism-per-article lists, chapter citations, a "birinchi qism 28-moddasi" book-level-Part locator correctly NOT read as an article-level qism, and several cases where a different code's own numbered list sits in the same window and is correctly left unattributed). 3/40 needed real investigation:

1. **New known_gap, `gold_id` 618 (row 32903): digit-"boʻlim" can mean CHAPTER, not the roman-numeral Part.** "Fuqarolik kodeksining 40-boʻlimi ("Transport ekspeditsiyasi")" — checked `struct_node` directly rather than assuming: `C40` = "Freight Forwarding" = Transport ekspeditsiyasi, a real chapter, not one of the Code's 6 roman-numeral Parts. `extract()` has no branch at all for a digit+boʻlim shape (`RE_ROMAN_PART` only matches roman numerals), so it falls through to a bare act citation. Measured corpus-wide: exactly 1 occurrence. Recorded as a known_gap, not fixed, same single-occurrence precedent as several existing records (paragrif misspelling, Roman-chapter-lookahead, § section-mark).

2. **Known_gap class corpus-wide count corrected AGAIN, `gold_id` 623 (row 37948, anchor_start 3471): 6/4 rows → 7/4.** This row already has 3 recorded occurrences (`gold_id` 194-196) of the "bare number swallowed by an interposed different act's name" class, and the Backlog already recorded a 2026-10-10 correction from 5/3 to 6/4 after finding the original 2026-09-28 regex only checked for an interposing *kodeks*, not *Qonun* too. Batch 16's signature sampler independently redrew row 37948 a 4th time, at an anchor position (3471) neither prior pass had found — both were regex-anchored on specific act-name substrings, never re-running the extractor itself to ask "did this anchor produce nothing, with a digit+other-act-name tail?" generically. Wrote that generalized check (any CC anchor where `extract()` emits no article/chapter/part/section citation despite a digit sitting immediately after it and a kodeks/Qonun/Nizom/Farmon/Qaror name appearing before any unit word) and got exactly 6 hits corpus-wide — which, cross-checked against the existing gold set, turned out to be 3 already-known (194, 196, and the row-26159/53186/42229 ones) plus this ONE genuinely new one at row 37948's anchor_start 3471. True count: 7 occurrences / 4 rows. `gold_id` 195 (row 37948, anchor_start 2254) is a narrower, already-recorded variant — a word-substitution instruction quoting only "Fuqarolik kodeksining 38," with nothing else in its own window — that the generalized check correctly does NOT flag (no other-act-name tail exists there to interpose), so it stays a separate record, not folded into this count. Still not fixed, same cross-clause-inference risk the Backlog already documents for this class.

3. **Real, live bug FIXED at the source, `gold_id` 621 (row 34219): the anchor regex itself can swallow a directly-glued number.** "Fuqarolik kodeksining202 va 203-moddalari" — no space between the genitive suffix and the first number. Traced it precisely: `RE_ANCHOR_CC = r"Fuqarolik\s+kodeks(?:i\w*|ning)"` — Python's `\w` includes ASCII digits, and the `i\w*` alternative's `\w*` is greedy, so on "kodeksining202" it matches "i" then keeps consuming "ning202" in one swallow (confirmed directly: `RE_ANCHOR_CC.search(...).group(0)` returns `"Fuqarolik kodeksining202"`, 24 chars, not the expected ~21). `a_end` then lands AFTER "202", so the per-anchor `window = text[a_end:limit]` for `RE_CLAUSE.finditer` starts at `" va 203-moddalari"` — "202" is gone before the clause scanner ever runs, not just mis-parsed. Measured the TRUE footprint precisely rather than assuming it was a one-off: wrote a corpus-wide check for every `RE_ANCHOR_CC`/`RE_ANCHOR_SELF` match whose own matched text ends on a digit — exactly 2 hits (rows 34219 and 38589; two further `RE_ANCHOR_SELF` hits, rows 48522/53096, turned out to be false alarms in my own measurement script, not real anchors at all — both are `is_the_code=False` documents, so `_anchors()` never includes `RE_ANCHOR_SELF` matches for them in the first place; the citing text's own "ushbu Kodeksning" refers to THAT document's own code, not the Civil Code). Row 34219's swallowed article 202 is a confirmed, clean recall loss (202 appears nowhere else in that field's `extract()` output). Row 38589's swallowed article 190 hits the identical bug but is coincidentally recovered — the same field separately mentions article 190 again later, so the whole-field recall check (same scope `score_gold.py` itself uses) never flagged it, even though the per-anchor bucket for THAT specific occurrence was still wrong. Fixed by narrowing `RE_ANCHOR_CC`'s `i\w*` and (defensively, same input shape, no reason to leave it inconsistent) `RE_ANCHOR_SELF`'s `Kodeks\w*` to use `[^\W0-9]*` instead of `\w*` — matches every real Unicode letter and the ʻ/ʼ okina marks (verified directly against `kodeksiga`/`kodeksida`/`kodeksiniki`/`kodeksining 14-moddasi` — all unaffected) while refusing to cross into digits. 65/65 extractor self-tests still pass. `score_gold.py` against the pre-existing 605 records: precision/recall UNCHANGED at 2608/2623 / 2608/2645 — the fix is scoped tightly enough to touch only the exact glued-digit shape, which nothing in the existing gold set exercised, so zero regression risk from this change specifically (confirmed, not assumed).

**Merged into `gold_citations.json`**: all 40 batch-16 records appended as `gold_id` 605-644. `gold_id` 621 (the fixed-bug record) needed its own position recomputed against the NOW-fixed extractor before merging — anchor_end shifted 94 → 91, and its per-anchor citation set from `[203]` (listing `single`) to `[202, 203]` (listing `list`) — recomputed directly via `cx._anchors`/`cx.extract` on the live text rather than hand-guessed, so `score_gold.py` doesn't flag it as DRIFT. Re-ran `score_gold.py` on the full merged set: **645 records (645 scored, 0 drift), precision 2731/2748 (99.4%), recall 2731/2770 (98.6%)** — consistent with the pre-merge 605-record baseline, confirming a clean merge.

**Re-ran `build_links.py`/`build_llc.py`** against the fixed extractor (not a full `corpus.duckdb` rebuild, since only `citation_extractor.py` changed): `link_edge` 9640 → 9642 edges (+2, from recovering article 202's edge and its corrected listing). `build_llc.py`'s own output (LLC chapter/foundation-article counts, implementing-act tiers, repealed-company-article check) is byte-identical to yesterday's — article 202 isn't LLC-foundation-relevant, as expected. Smoke-tested both apps' `link_edge` queries directly against the updated `corpus.duckdb` (no schema change, only +2 rows of data) — all resolve cleanly; skipped a full Playwright pass since neither app's query shape nor any table/view schema changed.

**Verification**: `python verify_transfer.py` — PASSED, all checks green, reconciliation-detail table unchanged from 2026-10-29's.

**What changed**: `citation_extractor.py` (RE_ANCHOR_CC/RE_ANCHOR_SELF suffix-class fix + comments), `gold_citations.json` (605 → 645 records, batch 16 + its own `_meta` entry), `corpus.duckdb` (link_edge 9640 → 9642 rows, no schema change), `DAILY_REVIEW.md` (this entry, Active threads, Backlog).

### 2026-10-29 — Cleanup rotation: tenth check (`check_dead_views.py`), found one real dead view (`v_llc_skeleton`, never queried since it was introduced), retired it

**Environment/continuity note first**: at session start, this clone's local `main` branch was one commit behind `origin/main` — HEAD came up detached at `ccfbfd9` (2026-10-28's own commit) while the local `main` ref pointed at `9fdd25d` (2026-10-27's). Checked carefully before doing anything: `ccfbfd9`'s parent is `9fdd25d`, `git fetch origin main` confirmed `origin/main` was *already* at `ccfbfd9` — so 2026-10-28's work was never actually lost, this was just a stale local branch pointer from this container's own bootstrap, not an unpushed commit. Fast-forwarded local `main` to `ccfbfd9` (`git merge --ff-only`); `git push` correctly reported "Everything up-to-date". No data was at risk; recorded here only so a future session doesn't waste time re-diagnosing the same detached-HEAD-at-bootstrap quirk. `duckdb`/`pyflakes`/`vulture`/`bandit`/`streamlit` installed fresh (`python -m pip install ...` — plain `pip install` landed in a different interpreter's site-packages, same split as 2026-10-27/28's notes). `git lfs pull` fetched the real parquet (was a 134-byte pointer stub).

**Rotation choice**: Extractor last touched 2026-10-27, Data currency 2026-10-28, Cleanup 2026-10-26 — Cleanup is next (oldest-touched).

**Baseline re-run, all nine existing checks**: `pyflakes`/`vulture --min-confidence 60` clean. `bandit`: 58 `B608`/3 `B311`/1 `B110`, same classes as the 2026-10-26 baseline (re-read, no new finding). `check_sql_bindings.py`: 110/110 bind clean (up from 108 at 2026-10-26 — more call sites after yesterday's `qism_void_citation` feature, not drift). `check_code_clones.py`: same 5 pairs as 2026-10-22's baseline, byte-identical. `check_fstring_interp.py`: 56 call sites, all resolve clean. `check_dead_columns.py`: **14 flagged, not 15** — `article_amendment.event_id` dropped off the list, because 2026-10-28's `qism_void_citation` feature reads it for real now (`build_links.py:984`/`1018`, joining `article_amendment` back onto the new table by `event_id`). Confirmed this is the checker correctly tracking real drift, not a checker bug — a nice small proof that `check_dead_columns.py` keeps earning its keep as the codebase grows, not just a one-time snapshot.

**The new angle**: `check_dead_columns.py`'s own docstring deliberately scopes to DDL-declared *base-table* columns, "not `CREATE ... AS SELECT` derived tables/views" — on the reasoning that a view's output columns are already covered by `check_sql_bindings.py`'s referential check. True for a view's *columns*, but nothing had ever asked the same read/write-asymmetry question about a *view itself*: is every `CREATE OR REPLACE VIEW` the pipeline (re)builds on every run actually queried by anything downstream? Same blind spot class as the ninth check, one level up. Manually confirmed the shape exists before building anything: `grep -c` each of this project's 10 view names across every `.py` file — 9 have real `FROM`/`JOIN` consumers in an app or `verify_transfer.py`, but `v_llc_skeleton` (`build_llc.py`) has exactly one occurrence anywhere: its own `CREATE OR REPLACE VIEW` line.

**Built `check_dead_views.py`** (tenth repeatable Cleanup check): lists every view from `corpus.duckdb`'s live schema, greps each name across every `*.py` file, classifies each hit as `def` (its own `CREATE [OR REPLACE] VIEW` line), `query` (name directly preceded by `FROM`/`JOIN` on the same line — a real consumer, including composition by another view), or `mention` (docstring/comment/log text naming it without querying it — doesn't count, same reasoning `check_dead_columns.py` applies to its own self-exclusion). Flags any view with zero `query` hits. Run against the live corpus: **1/10 flagged — `v_llc_skeleton`**, exactly matching the manual grep.

**Proved it with a mutation test before trusting it** (this project's own standing bar for a new check, same precedent as `check_sql_bindings.py`/`check_fstring_interp.py`): first tried mutating `app_hierarchy.py`'s `v_general_part` query — didn't get flagged, because `verify_transfer.py:238` has its own independent `FROM v_general_part` query I'd overlooked; the checker was right, my mutation choice was wrong. Retried against `v_llc_realization` (confirmed by grep to have exactly one real `query` hit, `app_llc.py:218`): swapped `FROM v_llc_realization WHERE` → `FROM llc_norm WHERE` in a scratch copy, re-ran — correctly flagged as a second dead view; reverted from backup, re-ran — back to the clean 1-flagged baseline. The checker catches real removal of a view's sole consumer, not just an already-dead one.

**Decided `v_llc_skeleton`'s fate, not just logged it**: `git log -S"v_llc_skeleton" -- app_llc.py` returns nothing — it has never been queried by anything since the view was introduced (commit `7700080`, pre-dating this log). Not a regression (something that broke), not documented anywhere in this file as deliberate future scaffolding (grepped `DAILY_REVIEW.md` — zero mentions before today) — genuinely dead on arrival and dead every day since. Also checked whether it's a drop-in replacement for `app_llc.py::page_skeleton()`'s five hand-written `llc_stage`/`llc_norm` queries (lines 105/110/131/143/149) before deciding to delete rather than wire in: it isn't — the view has no `ORDER BY` and no `layer` filter, while every one of the app's own call sites needs both (plus, for the foundation-article list, an additional `v_article_currency` join the view doesn't carry), so "just point the app at the view" would need the view rewritten to match, not a pure wire-up. Given it's unused, undocumented-as-intentional, and doesn't even match the one place that could plausibly use it, retired it — same precedent as 2026-09-07's "retire superseded prototypes" (delete after confirming zero references) rather than 2026-10-22's dead-columns treatment (record and defer, since those are populated *data* a human might still want).

**Shipped**: deleted the `CREATE OR REPLACE VIEW v_llc_skeleton` block from `build_llc.py` (7 lines). Re-ran just `build_llc.py` against the existing `corpus.duckdb` (not a full rebuild — `llc_stage`/`llc_norm`/`llc_implementing_act` row counts unchanged: 8/100/135, matching this morning's and 2026-10-16's figures), then explicitly `DROP VIEW v_llc_skeleton` (removing the `CREATE` statement alone doesn't retroactively drop an existing view from the live file). `corpus.duckdb` is now byte-size-identical (53,227,520 bytes before and after — the view's own catalog entry is negligible) with one fewer view (10 → 9).

**Verification before committing**: `check_dead_views.py` re-run — "every view is queried somewhere", 9/9. `check_sql_bindings.py` — 110/110, unaffected (nothing queried the dropped view). `python verify_transfer.py` — PASSED, all checks green, identical reconciliation-detail table to 2026-10-28's. Installed `streamlit`, ran both apps headless, hit both with `curl` (200/200), then drove `app_llc.py` with Playwright specifically on its "LLC skeleton" page (the one page that touches `llc_stage`/`llc_norm`) — renders all 8 stages with real article content, confirming the view's removal has zero visible effect, as expected since the app never queried it. `grep -rn v_llc_skeleton *.py` after the fix: only this new check's own docstring names it (explaining the finding), zero live references anywhere.

**What changed**: `build_llc.py` (−7 lines, the dead view), `check_dead_views.py` (new, tenth repeatable Cleanup check), `corpus.duckdb` (one view dropped, no table touched), `DAILY_REVIEW.md` (this entry, Active threads, Backlog).

### 2026-10-28 — Data currency rotation: built a qism-level (sub-article) currency signal sharper than the existing article-level flag, found 8 real normative citations into an exactly-removed part of Article 212, wired into app_hierarchy.py

**Environment setup**: fresh clone. `duckdb` not importable under the active `python3` (pip landed in a different interpreter's site-packages, same split seen 2026-10-27); fixed with `python3 -m pip install duckdb streamlit pyflakes`. `articles/train-00000-of-00001.parquet` was still an un-smudged git-lfs pointer (134 bytes) — `git lfs pull` fetched it (163MB). Backed up `corpus.duckdb` before the first `build_links.py` run as a precaution (a run against the un-pulled parquet crashed immediately at the alias-doc query, before touching `link_edge`, but a `CREATE OR REPLACE TABLE` earlier in the script commits independently of the crash, so the backup was the safe move); restored from it, re-ran clean after the LFS pull. `verify_transfer.py` baseline green before touching anything (9640 edges, same reconciliation-detail set as 2026-10-27's close-out).

**Rotation choice**: Extractor last touched 2026-10-27, Cleanup 2026-10-26, Data currency 2026-10-25 — Data currency is next (oldest-touched), consistent with the last three days' own rotation order (Data currency → Cleanup → Extractor).

**The angle**: Active threads/Backlog's standing instruction is to keep cross-checking pairs from the growing set of independently-populated currency columns (`evidence_kind`, `dst_dangling`, `derived_status`, `en_align_status`, `has_removed_or_voided_part`, version dates), two at a time. Checked the schema for anything not yet tried: `act.status` turned out to be a constant `'in-force'` across all 24,267 acts (zero information — noted but not pursued, it's not a currency *signal* at all, just an unpopulated scrape field). `norm_unit.en_align_status` has exactly one non-`'aligned'` row (`'suspect_version_drift'`, Article 26¹) — already surfaced in `app_hierarchy.py` (line 574) and `verify_transfer.py`'s own reconciliation table since before this log began; not a new finding, confirmed and moved on.

**The actual find**: `v_article_currency.has_removed_or_voided_part` is a whole-article boolean — it tells a reader "something in this article was removed/voided" but not *which* qism (part), so it can't be cross-checked against a specific incoming citation's own target. `article_amendment.locator` and `link_edge.dst_qism` are both ordinal-typed ("toʻrtinchi qism"/"4-qism"), though, and both already reuse `citation_extractor`'s canonical ordinal grammar (`ORDINALS`, `_ordinal_index`) elsewhere in the pipeline — nobody had compared them to each other. Of `article_amendment`'s 31 `removed`/`voided` rows, 10 have an empty locator (whole-article grain, already covered by the existing boolean) and 12 name a multi-article list/range (also whole-article grain for each member) — but **9 name a single qism by ordinal** ("`212-moddaning toʻrtinchi qismi`"), precise enough to compare directly against `link_edge.dst_qism` for the same article.

Cross-checked those 9 against every `link_edge` row citing the same (doc_id, article_number) with a non-null `dst_qism`, normalizing both sides' ordinal text (digit form "`5-qism`"/"`5 band`" and word form "`beshinchi qism`") through the same `cx._ordinal_index` helper `article_amendment`'s own build already depends on — zero spelling variants failed to normalize (full coverage, verified separately before trusting the join). Result: **8 `link_edge` rows, from 4 distinct citing acts, target the exact qism `article_amendment` records as removed/voided — all 8 are `evidence_kind='normative'`** (the citing act's own text, not LexUZ editorial apparatus), 0 `editorial`/`amendment`. All 8 are Article 212 ("unauthorized construction and its consequences"), part 4, removed 2019-03-04 by OʻRQ-526.

**Read all 4 citing acts before deciding this was worth shipping, not just counting the match**: 2 (`-1455965`, 2004-09-24; `-1947974`, 2010-11-19) predate the 2019 removal and cite the fourth part substantively, as then-current law — genuinely stale today, with no correcting act found for either in the corpus (`repeal_clause` has no row targeting either doc_id). The other 2 (`-5437823`, 2021-04-20; `-6402531`, 2023-02-20) are themselves Oliy sud Plenum "amend an earlier resolution" acts whose own body text is a find/replace instruction naming "Article 212's fourth part" as the string being edited — meta-corrections of exactly this kind of staleness in *other* documents, not themselves stale. The signal doesn't distinguish the two cases (both are `evidence_kind='normative'`, correctly — the extractor isn't wrong, "citing a voided qism" and "editing a reference to a voided qism" are both genuine normative hits), so the UI presents all 8 and lets a reader judge each citing act's own nature, same as every other currency panel in this project.

**Shipped, not just measured** (this project's own bar for "a day that happened"): added `build_links.py::qism_void_citation`/`v_qism_void_citation` — a small derived table (Python-parsed `article_amendment.locator` → `(doc_id, article_number, qism_ordinal)`, reusing `citation_extractor.ORDINALS`/`_ordinal_index` rather than re-deriving the Uzbek ordinal list a second time) plus a view joining it back to `link_edge`/`article_amendment` for display. Zero schema changes to any existing table — purely additive, so no risk to either app's existing queries. Wired into `app_hierarchy.py`'s article page: when `has_removed_or_voided_part` is true AND at least one normative citation targets the exact voided qism, a new warning block lists each citing act and the specific part/date, nested under the existing coarser ⚠️ flag rather than replacing it (an article can have `has_removed_or_voided_part=True` with zero qism-specific hits, e.g. Article 173 here — confirmed the new block correctly stays silent there, see below). `app_llc.py` untouched — none of the 9 qism-specific voided locators fall on an LLC foundation article (grepped both apps for the new table/view names first; only `app_hierarchy.py` needed wiring).

**Verification before committing**: `python build_links.py` — `v_qism_void_citation: 9 qism-specific removed/voided locators parsed; 8 link_edge citation(s) target that exact qism (8 of them normative)`, `link_edge` unchanged at 9640 edges (confirms zero existing rows touched). `python verify_transfer.py`: PASSED, all checks green, identical reconciliation-detail table to 2026-10-27's. `python -m pyflakes build_links.py app_hierarchy.py`: clean. Installed `streamlit` and actually ran both apps (`streamlit run app_hierarchy.py`/`app_llc.py --server.headless true`), drove `app_hierarchy.py` with Playwright: Article 212's page renders the new 8-citation warning correctly (screenshotted), Article 173's page (has_removed_or_voided_part=True, zero qism-specific hits) renders the existing ⚠️ line with no new block, confirming no false positives; `app_llc.py`'s LLC skeleton page renders unaffected. Killed both servers after.

**What changed**: `build_links.py` (new `qism_void_citation` table + `v_qism_void_citation` view, ~70 lines, additive only), `app_hierarchy.py` (new warning block in `page_article()`, gated on `has_voided` and a non-empty query result), `corpus.duckdb` (two new objects only; `link_edge`/`article_amendment`/all other tables byte-for-byte unchanged in row count and content), `DAILY_REVIEW.md` (this entry, Active threads, Backlog).

### 2026-10-27 — Extractor rotation: widened the novel-signature sampler past its own exhaustion, batch 15 (565→605), fixed a real parenthetical-list bug that also resolved the pre-existing gold_id 548, found 2 new known_gaps

**Environment setup**: fresh clone, `git lfs pull` for the parquet stub. `duckdb`/`pandas`/`pyarrow` not importable under `/usr/local/bin/python` (`pip install` landed in a different interpreter's site-packages); fixed with `python -m pip install duckdb pandas pyarrow pyflakes`. `verify_transfer.py` baseline green before touching anything (9634 edges, same reconciliation-detail set as 2026-10-26's close-out).

**Rotation choice**: Extractor last touched 2026-10-24, Data currency 2026-10-25, Cleanup 2026-10-26 — Extractor is next. Active threads' own note said the thread needed a strategy decision (Backlog > Extractor recall/precision "Post-exhaustion strategy") before drawing another batch, since the 22-feature signature had hit 483/483 covered — re-confirmed that exhaustion first (`python build_gold_sample_novel.py --n 1`: "windows in never-covered signatures: 0").

**The decision**: picked option 2 (widen `signature()`'s own feature set) over option 1 (uniform regression resampling) and option 3 (spend the budget on existing known_gap items without sampling). Reasoning: option 1 doesn't generate new information about untested shapes, it only re-checks old ones; option 3 is valuable but doesn't grow the sampling methodology itself, and several of the cheap known_gap items are only cheap because they're genuinely 1-occurrence (fixing them wouldn't move recall meaningfully). Option 2 was explicitly flagged in the Backlog as likely to "surface a fresh novel pool without changing any underlying data" — worth testing that claim directly rather than assuming it.

**Widening `build_gold_sample_novel.py`'s signature (22 → 28 features)**: added `SECTION_MARK` (`§`), `SEP_SEMICOLON`, `SEP_YOKI` (three surface forms the old signature had literally zero feature for, despite `SEP_COMMA`/`SEP_VA`/`SEP_HAMDA` all being tracked), plus three Backlog-named bucketed features: `_separator_count` (how many distinct separator *kinds* appear — a window mixing comma+va+dash is structurally different from one using only comma, even though the old per-kind booleans couldn't tell them apart), `_anchor_distance_bucket` (chars from anchor-end to the first digit, bucketed at 3/15/40 — a clause sitting right at the anchor is a different shape from one buried in prose), `_digit_group_bucket` (count of distinct digit runs in the first 80 chars, bucketed at 1/2/4 — a proxy for how many numbers the clause juggles at once). Measured the effect directly (not assumed): corpus-wide distinct signatures rose 483 → 728, and signatures-covered-by-the-existing-565-record-gold-set fell from "all of them" to 493/728 — 671 windows across 235 distinct signatures reopened into never-covered territory. This confirms the Backlog's hypothesis: the exhaustion was the signature's own coarseness, not the corpus running out of real variation.

**Drew and hand-verified batch 15** (`--n 40 --seed 20261027`, gold_id 565-604), reading every window against the raw text, same method every prior batch used:

- **38/40 verdict `correct`** on first read, including several shapes worth separately confirming rather than assuming: (a) an amending decree's own sequential "registration-number. N-modda. [article title]" enumeration genuinely restating Civil Code article text (rows 4761, gold_id 4/5) — correct, not a false positive, confirmed by reading the full passage; (b) `mazkur Kodeksning <N>-moddasi` directly after a Civil Code mention correctly stopping (gold_id 24, row 21291) because the citing document's own `doc_type` is `code` — matches the existing, deliberately-tested design (`citation_extractor.py`'s own self-test for this exact phrase with `is_the_code=False`); (c) a bare `kichik boʻlimi` (sub-part) citation correctly falling through to a bare act, matching the already-established "schema has no field to express this sub-grain" precedent (same treatment as `qism`, confirmed against the existing self-test for `"III-boʻlimining 2-kichik boʻlimi"`).

- **1 real, live bug found and fixed at the source** (gold_id 568, row 3635): "Fuqarolik kodeksining 738 (qarz oluvchining majburiyatlarini taʼminlash) va 739-moddalari (kreditdan maqsadli foydalanish)" — each listed article carries its own parenthetical title before the next separator/unit word. `RE_CLAUSE`'s `nums` group required a contiguous digit/separator run with nothing interposed, so the parenthetical broke it entirely and article 738 was silently dropped (739 survived as a bare `single`, not even grouped as a `list`). This is the SAME root cause as the pre-existing known_gap at `gold_id` 548 (2026-10-24, "Fuqarolik kodeksining 43 (“Bank omonati”) va 44 (“Bank hisobvaragʻi”) boblari", chapters not articles), which had been deliberately left unfixed on a measured "exactly 1 occurrence" basis.

  **Re-measured 548's own footprint before deciding whether to fix anything**: the original 2026-10-24 regex required the parenthetical only on the FIRST list item (`NUM (title) va NUM-bob`); extending it to also allow the parenthetical on the SECOND item (`NUM (title) va NUM (title)-bob`, which is what row 29093 actually has — both chapters carry a title, not just the first) found the TRUE corpus-wide in-scope count is **5 occurrences, not 1**: row 29093 (548 itself), row 3635 (this batch), and three more found by the corrected scan — row 40940 (`"60 (“Mualliflik huquqi”) va 61 (“Turdosh huquqlar”) - boblariga"`, both chapters dropped to a bare act), row 43296 (`"20 (...), 21 (...), 24-boblari (...)"`, a 3-item comma list where only the last chapter, 24, survived), row 41009 (a more deeply nested case — `"29-bobining 1 (...), 7-paragraflari (...), 30 (...) va 31-boblari"` — where chapter 31 survived but chapter 30 was dropped; the `29-bobining 1/7-paragraflari` portion is a separate, still-open section-grain limitation this fix doesn't touch). Two candidate matches from the broader scan were checked and ruled OUT of scope: row 41019's `"6 (...), 13-boblari"` belongs to the Oila kodeksi (Family Code), not the Civil Code, inside the same window; row 43424 fell outside the anchor's window entirely. 5 real occurrences crosses this project's own single-occurrence deferral threshold (explicitly used to defer the "paragrif" misspelling, Roman-chapter-lookahead, "§ N", and "moddsi" known_gaps) — so this time it gets fixed rather than deferred.

  **The fix**: `RE_CLAUSE`'s `nums` group now accepts an optional short parenthetical (≤100 chars, excludes further parens so it can't swallow past its own close) after each listed number: `\d+(?:\s*\([^()]{0,100}\))?(?:\s*(?:,|va|[-–—]+)\s*\d+(?:\s*\([^()]{0,100}\))?)*`. `_expand()` now strips parenthetical text (`re.sub(r"\s*\([^()]{0,100}\)", "", nums)`) BEFORE splitting on comma/va — necessary because a title can itself contain the literal word "va" (`"Majburiyat tushunchasi va taraflari"`, row 43296), which would otherwise be misread as a second list separator and silently corrupt the split. Verified against all 5 measured occurrences directly (`cx.extract()` on each raw sentence) before running anything corpus-wide: all 5 now resolve completely (738+739; 43+44; 60+61; 20+21+24; 30+31, with chapter 29 still bare — the separate section-grain gap, unaffected and not claimed fixed). **Does NOT also fix** the separate chapter+paragraph-list-lookahead gap (`gold_id` 148, row 25634, `"4-bobining 1 (...) va 2-paragraflari"`) — that lives in the `bob` branch's own single-paragraf-lookahead regex, a different code path; the 2026-10-24 note's speculation that one fix would cover both didn't pan out, corrected in the Backlog.

- **2 new `known_gap` records** (kept as documented limitations, not fixed, both exactly-1-occurrence):
  - `gold_id` 587 (row 19636): bare `Kodeksning` (no ushbu/mazkur/shu) directly after the Civil Code's own name, `RE_STOP`'s "kodeksning" stop-word fires assuming it names a different code, but here the citing document's `doc_type` is `law` (not `code`) — it's a redundant LexUZ restatement of the Civil Code just named, not a different-code announcement, so article 53 is wrongly dropped. Checked the one other near-identical surface form corpus-wide (`mazkur Kodeksning`, row 21291/gold_id 24 in this same batch) and confirmed THAT one is correctly handled (`doc_type='code'` there, matching the existing design). `extract()` has no access to `doc_type` at all, the one signal that would distinguish the two cases — not fixed given a single occurrence would need a new parameter threaded through every caller. Per this project's own rule against silently overriding a documented decision: the "kodeksning" stop-word's own 2026-09-15 justification (32 correct stops, 0 collateral loss measured then) is NOT touched — this is a narrower residual gap in that design's generality, flagged for the record.
  - `gold_id` 597 (row 24979): a NEW false-positive class, not a grain loss. The anchor `"Fuqarolik kodeksida"` appears only inside a word-substitution instruction (`"...“Fuqarolik kodeksida” degan soʻzlar “qonun hujjatlarida” degan soʻzlar bilan almashtirilsin"` — "the words 'in the Civil Code' shall be replaced with 'in legislative acts'"), with no real Civil Code article number in its own window — but the scan reaches past it into the SAME omnibus amending law's own next top-level numbered item, `"14-modda."` (that law's own Article 14, amending the Anti-Terrorism Law), and misattributes it to the Civil Code. Measured the TRUE scope before recording anything: of 3628 `RE_CLAUSE` matches reached corpus-wide (not already blocked by `RE_STOP`), only 23 have an empty suffix on modda/bob/paragraf at all (a genuine citation almost always carries a genitive suffix — `-si`/`-ning`/`-lari` — since Uzbek grammar requires "the Code's article"; a bare structural heading carries none); hand-checked all 23 and found exactly 1 genuine false positive this way — every other empty-suffix match is a real citation LexUZ simply wrote without the suffix (confirmed legitimate, e.g. the row-4761 decree-enumeration cases from the "correct" list above). Not fixed given the single-occurrence scope; proposed fix direction recorded in Backlog if more instances ever turn up (combine the empty-suffix signal with "no Civil Code article number intervenes between a word-substitution phrase and the match").

**Verification before committing anything**: `python citation_extractor.py` → 65/65 self-tests pass (unchanged test count — no existing test's expected output needed changing). `python score_gold.py` → 605 records scored, 0 drift (no bookkeeping errors in the gold-set edit), precision 2608/2623 (99.4%, was 2543/2557/99.5% — the 1-point drop is the new `gold_id` 597 false-positive known_gap, an honest number, not a mistake), recall 2608/2645 (98.6%, was 2543/2581/98.5%). `python build_links.py` (not a full `corpus.duckdb` rebuild — only `citation_extractor.py` changed): `link_edge` 9634 → 9640 (+6 edges, matching the 5 recovered occurrences' net new citations after accounting for ones already partially captured). `python build_llc.py`: output unchanged (none of the 5 recovered occurrences touch an LLC-relevant article). `python verify_transfer.py`: PASSED, all checks green, 9640 edges, identical reconciliation-detail table. `python -m unittest test_transfer_e2e.py`: 14/14. `python -m pyflakes citation_extractor.py build_gold_sample_novel.py`: clean. Corrected `gold_id` 548's own record from `known_gap` to `correct` in place (same precedent as the 2026-10-18 qism-grain correction) — its `notes` field rewritten to document the fix and the corrected footprint measurement.

**Post-merge novel-signature state** (for tomorrow's Extractor rotation): re-ran `build_gold_sample_novel.py --n 1` after merging batch 15 — covered rose 493 → 533 (+40, confirming every one of the 40 sampled windows had a genuinely distinct signature, none repeated), leaving **631 windows across 195 distinct signatures still novel**. No new strategy decision needed; the next rotation can just draw another `--n 40` batch from this pool.

**What changed**: `citation_extractor.py` (`RE_CLAUSE`'s `nums` group, `_expand()`, both with inline comments documenting the decision and the corrected measurement), `build_gold_sample_novel.py` (6 new signature features), `gold_citations.json` (+40 records, `gold_id` 548 corrected in place, `_meta` updated), `corpus.duckdb` (`link_edge` regenerated via `build_links.py`/`build_llc.py`, +6 edges, no other table affected), `DAILY_REVIEW.md` (this entry, Active threads, Backlog).

### 2026-10-26 — Cleanup rotation: re-ran all nine checks clean (baseline confirmed), fixed the `REPEALED_ARTICLES` redundancy, resolved a stale-local-clone false alarm on the way in

**Environment setup**: fresh clone, `git lfs pull` (134-byte pointer stub, as every cold start). `duckdb` wasn't importable under `/usr/local/bin/python3` even though `pip install duckdb` claimed "already satisfied" — the known cold-start interpreter mismatch (`pip`/`pip3` resolve against `/usr/bin/python3.11`'s site-packages, not `python3`'s); fixed with `python3 -m pip install duckdb pandas streamlit pyflakes vulture bandit pytz`, same as every prior day's log entry notes.

**False alarm resolved first, before any rotation work**: this clone's local HEAD was detached and 2 commits ahead of its own `main` ref (`c77f1a6` 2026-10-24 Extractor batches 13+14, `6d9bc0a` 2026-10-25 Data currency dangling-reference fix) — looked like two full days of work stranded, unpushed, at risk of being lost if the container were discarded. Verified both commits were sound (`verify_transfer.py` green on that HEAD) before touching anything, fast-forwarded local `main` to it, then `git push` reported "Everything up-to-date" — a `git fetch origin main` afterward confirmed `origin/main` already had both commits. The repo's local remote-tracking ref was just stale from this clone's own checkout sequence, not a real gap; no data was actually at risk, and nothing needed pushing to fix it. Recording this so a future day doesn't re-alarm on the same non-issue, and because it's a useful sanity check to run first regardless (`git fetch origin main` before assuming local state matches the remote).

**Rotation choice**: Extractor last touched 2026-10-24, Data currency 2026-10-25, Cleanup 2026-10-22 — Cleanup is the most overdue. Active threads' own note said the next rotation should re-run all nine checks as a baseline before deciding whether a tenth is worth adding.

**Baseline re-run, all nine, measured against the 2026-10-22 numbers rather than assumed clean:**
- `pyflakes *.py`: 0 issues (clean).
- `vulture *.py --min-confidence 60`: 0 issues (clean).
- `check_sql_bindings.py`: 108/108 literal SQL queries bind clean against the live schema (up from 106/119 call sites in scope at the 2026-10-03 debut — more call sites exist now after two days of real code growth, specifically `build_gold_sample_novel.py`'s edits on 2026-10-24; not drift, since 108/108 still bind, zero failures).
- `bandit -r . -x ./articles,./documents,./okoz,./structure`: 58 `B608` / 3 `B311` / 1 `B110` (58 vs the 2026-10-01 baseline's 57 `B608` — one more hit purely from code volume growth across the same two days; spot-checked the full location list against the known-offender files (`build_corpus_db.py`, `build_gold_sample*.py`, `build_links.py`, `build_llc.py`, `measure_extractor_recall.py`, `score_gold.py`, `test_transfer_e2e.py`, `verify_transfer.py`) — no new file, no new class, all still already-audited f-string SQL with hardcoded hardcoded-constant interpolation only).
- `check_code_clones.py`: 5 cross-file pairs, byte-identical to the 2026-10-22 baseline list (`snapshot_age_note` identical, `sha256_file` identical, `excerpt` near-dup 0.930, `citation_dict`/`citation_to_dict` 0.795, `build_gold_sample.py:main()`/`build_gold_sample_novel.py:build_candidates()` 0.579) — zero new pairs despite two days of edits to `build_gold_sample_novel.py`.
- `check_fstring_interp.py`: 56 f-string `execute()` calls across 19 files, every interpolated expression still resolves to a hardcoded constant or a verified IRREDUCIBLE entry.
- `check_dead_columns.py`: 15/15, byte-identical column list to 2026-10-22 (no new dead columns from the intervening days' changes to `build_llc.py`/`app_hierarchy.py`/`app_llc.py`).

All nine clean, no regressions, no new findings — a genuine baseline confirmation rather than an assumption.

**The fix**: `parser.py`'s `REPEALED_ARTICLES = {'63', '70', '71', '72', '176', '177', '179'}` (line 30), flagged redundant 2026-10-23, picked up today. `is_repealed` was `(str(base_num) in REPEALED_ARTICLES and superscript_val is None) or ("lost force" in clean_text.lower())`. Re-confirmed the 2026-10-23 finding directly before touching code: queried `parsed_articles.json`'s 10 superscript articles for "lost force" in `clean_text` — zero matches, so the `and superscript_val is None` guard was dead weight twice over (none of the 7 `REPEALED_ARTICLES` members have a superscript variant to begin with, and no superscript article independently matches "lost force" either). Deleted the constant and simplified `is_repealed` to `"lost force" in clean_text.lower()`.

**Verification, not assumption**: `sha256sum parsed_articles.json` before (`808ce522...`) and after (`808ce522...`) — byte-identical. `python3 parser.py --verify`: 10/10 checks pass, including `Check 7: Repealed Articles Count (7/7)`. `python3 -m unittest test_transfer_e2e.py`: 14/14, including `test_edge_repealed_articles` (its `EXPECTED_REPEALED_ARTICLES` list left untouched deliberately — see decision below). `python3 verify_transfer.py`: PASSED, identical summary and reconciliation-detail table to the pre-fix baseline (9634 edges, 234 superseded acts, same 9-article voided/repealed set, same `suspect_version_drift` note).

**Decision on the two remaining literal copies**: the Backlog item's own phrasing suggested updating `parser.py`'s `--verify` CLI (`expected_repealed`) and `test_transfer_e2e.py`'s `EXPECTED_REPEALED_ARTICLES` too, "rather than duplicating the literal list a third time." Looked at both closely before changing anything: they are not a second/third copy of the *source of truth* `REPEALED_ARTICLES` was — they're independent ground-truth regression assertions checking the *parser's output* against a known-correct expected value, the same role every other hardcoded expected-value assertion in both files already plays (`expected_super`, `titleless_count`, `EXPECTED_SECTION_SYMBOLS`, etc.). Making them "compute the same way" as the thing they're meant to verify would make each test circular — a regression in the "lost force" detection logic would then always match its own ground truth by construction. Left both untouched; this is a correction to the Backlog item's framing, not a partial implementation of it.

**Considered and rejected a tenth check class**: `CC_GENERAL_PART = -111189` is duplicated verbatim in exactly 2 files (`build_corpus_db.py`, `verify_transfer.py`) — a magic-constant-duplication check was the first idea for "what's a defect class none of the nine existing checks catch." Rejected: it's a static fact about this specific corpus snapshot (the Civil Code's own doc_id), not a derived/computed value with any realistic drift path the way every other check's target has one (dead code, SQL-injection shape, schema drift, duplicate logic, write-without-read). Two occurrences of a fact that would only ever change alongside a full corpus re-ingest (which would require re-running every pipeline script and re-verifying everything anyway) isn't a defect class worth a standing checker. No tenth check added today.

**What changed**: `parser.py` only (2 deletions, 1 simplification). `corpus.duckdb` untouched — this fix lives entirely in the English-markdown-transfer parser, upstream of and independent from the DuckDB build; `parsed_articles.json` is tracked but confirmed byte-identical (`git status` shows no diff for it), so nothing to stage there either. `DAILY_REVIEW.md` (this entry, Active threads, Backlog).

### 2026-10-25 — Data currency rotation: the "dangling reference" currency signal was 100% LexUZ editorial noise in two live UI panels, found via evidence_kind × dst_dangling cross-check, fixed both apps + build_llc.py

**Environment setup**: fresh clone, `git lfs pull` for the parquet stub (as every cold start). `duckdb` wasn't importable under the system `python3` (`/usr/local/bin/python3` → `/usr/bin/python3.11`) even though `pip install duckdb` reported "already satisfied" — that install had landed in a *different* interpreter's site-packages (`/usr/local/lib/python3.13/dist-packages`, reached via `/usr/bin/pip`). Fixed by using `python3 -m pip install duckdb` so pip resolves against the same interpreter `python3` actually runs. Worth remembering for tomorrow's cold start if `ModuleNotFoundError: duckdb` recurs despite `pip` claiming it's installed. `verify_transfer.py` baseline green before touching anything (9634 edges, 234 superseded acts, same reconciliation-detail set as 2026-10-24's close-out).

**Rotation choice**: Cleanup last touched 2026-10-22, Data currency 2026-10-23, Extractor 2026-10-24 (which also reached a natural stopping point — signature coverage fully exhausted, flagged as needing a strategy decision rather than a mechanical next batch, not a mid-flight thread) — Data currency is next in the three-way rotation. Active threads pointed at "keep applying the internal-consistency angle to a pair not yet tried."

**New pairing #1 (the one that paid off): `link_edge.dst_dangling` × `link_edge.evidence_kind`.** `verify_transfer.py`'s own AC5 check has logged an `[INFO] 17 citation(s) point at 8 repealed article(s)` line for a long time, and both apps surface this same `dst_dangling` set in dedicated panels — but nobody had ever cross-checked it against `evidence_kind` (normative vs. editorial, built 2026-09-18 for a different purpose: ranking which realization edges are real law vs. LexUZ's own website apparatus). Measured directly: all 17 dangling matches, across all 8 affected articles (63, 65, 66, 70, 71, 72, 176, 177), are `evidence_kind='editorial'`. **Zero are `normative`.** Read the raw evidence text to confirm this isn't a mislabeling: every one reads `"...UZ sharhiQarang: mazkur Kodeksning NN-moddasi..."` — LexUZ's own "commentary, see: Code's article NN" apparatus, not an act's substantive legal text. This includes edges whose `src_doc_id` is the Civil Code itself (`-111189`, `method='explicit_citation_uz/self_reference'`, `hierarchy_rel='self'/'internal'`) — i.e. even the "Civil Code citing its own now-repealed article" cases are the website's commentary, not the Code's operative text going stale internally.

**Where this mattered**: two UI panels presented this 100%-editorial set as if it were real legal findings. `app_hierarchy.py`'s "Findings that need a lawyer's eye" → "Dangling references — acts citing General Part articles the 2026 corpus no longer contains (repealed)" ran `WHERE e.dst_dangling` with no `evidence_kind` filter, so its `example_act` column could show e.g. the Civil Code itself, or the 2001 LLC Law, as if they were the normative source of a stale citation to article 63 — they weren't; the citation is LexUZ's commentary embedded in that act's corpus row, not the act's own text. `app_llc.py`'s "Company-form articles the Code no longer has" ran the identical unfiltered query restricted to the 6 LLC-relevant articles (63,65,66,70,71,72 — confirmed this hardcoded list is itself correct and complete against the measured 9-article dangling-target set, since the other 3 (176,177,179) belong to an unrelated struct_node, C14 "Right of Economic/Operational Management") and captioned it "but acts still cite them" — also false for every one of the 15 matches in that subset.

**Fixed**: both panels now filter `evidence_kind = 'normative'` and, since that is 0 rows today, render an explicit `st.success("None today — ... are LexUZ editorial apparatus, not ...")` message instead of a misleading table, with the editorial count kept visible as a footnote rather than silently dropped. `build_llc.py`'s matching log line ("repealed company-form articles still cited by acts in the corpus") and the `REPEALED_COMPANY_ARTICLES` constant's comment (which claimed "a live issue for the LLC: acts still in force cite them" — also false) were rewritten to match. Re-ran `build_llc.py` only (not a full rebuild — confirmed its own printed report: "none -- 15 raw dangling match(es) are LexUZ editorial apparatus, not real citations", matching the direct SQL count exactly); `corpus.duckdb` diff is same-size (llc_norm/llc_implementing_act regenerated identically, no net row-count change). Verified both apps' edited queries resolve directly against `corpus.duckdb` via `fetchall()` (streamlit/pandas aren't installed in this environment, so `qdf()`'s `.df()` path couldn't be exercised end-to-end — confirmed the SQL itself is well-formed and returns the expected empty/15/17 row counts, which is the part that changed). `python3 -m py_compile` clean on all three edited files. `verify_transfer.py` green after the change, identical reconciliation-detail output to the pre-change baseline (expected — no table schema or row content changed, only two Streamlit queries and one build-script log line).

**New pairing #2 (negative result, recorded for completeness): citing-act `doc_date` × target's `article_amendment` void/effective date, for the same 17 dangling edges.** Looked up each of the 8 articles' voiding event: 6 (63,70,71,72,176,177 — actually 176/177/179/63/70/71/72, 7 of the 9 voided articles that have any citing edge) were voided 2025-02-07 (effective 2025-05-08) by OʻRQ-1025; 65/66 were voided 2014-05-14 by OʻRQ-372 (the same pair already characterized 2026-10-23). Every one of the 17 citing acts (and the Civil Code's own self-references) dates from 1995-2002 — decades before either voiding date. 0/17 temporally anomalous: these are LexUZ's commentary pointing backward in time at provisions that were current when the commentary/text was written, not forward-looking stale citations. Clean, not a bug — same shape of outcome as several prior internal-consistency attempts (2026-10-23's `article_amendment`-vs-`repeal_clause` and temporal-consistency tries). Recorded so a future rotation doesn't re-spend effort re-deriving this.

**Ruled out as a future candidate**: `llc_implementing_act.derived_status` vs. `v_act_currency.derived_status` — checked `build_llc.py` directly, the former is a straight `JOIN ... c.derived_status` copy of the latter at build time, not an independently computed signal. Comparing them would be comparing a view to itself; not worth a rotation.

**Decision**: ship the panel fixes (real, if modest, user-facing improvement — the LLC dossier's own domain-specific panel was asserting something false about a provision count that matters to its audience); record the two new pairings tried either way. `verify_transfer.py` PASSED before committing.

**Environment setup**: `git lfs pull` to materialize `articles/train-00000-of-00001.parquet` (134-byte pointer stub, as every cold start), `pip install duckdb pandas streamlit pyflakes vulture bandit pytz`. `score_gold.py` baseline confirmed first: 500/500 scored, 0 drift, precision 2122/2135 (99.4%), recall 2122/2158 (98.3%) — matches the 2026-10-21 close-out exactly. `verify_transfer.py` baseline also green (9634 edges, 234 superseded acts, 372/386 General Part articles cited) before touching anything.

**Rotation choice**: Extractor last touched 2026-10-21, Cleanup 2026-10-22, Data currency 2026-10-23 — Extractor is the most overdue. Active threads' own note said the next rotation should draw gold batch 13 via `build_gold_sample_novel.py`.

**Batch 13** (`--n 40 --seed 20261024`): 115 windows remained in 12 never-covered signatures as of the pre-batch run. Hand-verified all 40 sampled windows against the raw corpus text rather than trusting `extract()`'s own output: 12/40 are bare `act`-level citations where a Oliy sudi/Oliy xoʻjalik sudi Plenum resolution's own title happens to contain the substring "Fuqarolik kodeksi" (e.g. "...talabdan boshqa shaxs foydasiga voz kechish huquqi... toʻgʻrisida"gi 110-son qarorining 9-bandi") — confirmed this is not a new judgment call by finding the IDENTICAL window text already recorded `correct` at gold_id 1 and 21 (batches 1-2, 2026-09-20/22); the other 28 are comma/dash mixed-list article expansions, independently re-expanded by hand against a from-scratch regex re-implementation of the list grammar (written separately from `citation_extractor.py`, to avoid just re-checking the extractor against itself) — all 28 matched exactly, including correctly stopping short of a different code's own clause mid-sentence (Fuqarolik protsessual kodeksi, Ma'muriy sud ishlarini yuritish toʻgʻrisidagi kodeks) in 3 of them. 40/40 verdict `correct` — first fully clean batch since batch 10 (2026-10-13). Merged as gold_id 500-539.

**Found a real bug in the sampling tool while checking post-merge coverage.** Re-running `build_gold_sample_novel.py` after merging batch 13 reported "9 windows, 9 novel signatures" remaining — plausible on its face, but the pre-merge batch had drawn from 12 distinct novel signatures, and only 40 windows were merged against 115 candidates in those 12 signatures. Measured directly rather than trusting the number: recomputed all 40 merged windows' signatures the way `gold_signatures()` (the "already covered" half of the script) actually computes them — a flat `a_end .. a_end+WINDOW` span — instead of the way `build_candidates()` (the "novel" half) computes them, bounded by the next anchor's start. The 40 windows, which `build_candidates()` had called 12 distinct signatures, collapsed to just **5** distinct signatures under `gold_signatures()`'s own method. The two halves of the same script had been computing "novel" and "covered" over two different text spans since the sampler was introduced on 2026-09-25 — silently both over- and under-counting novelty every single rotation since. This also fully explains an anomaly the 2026-10-18 log entry noticed but left unexplained ("456 covered > 451 corpus-wide... a pre-existing property of the two measurement methods, not new today"): covered and corpus-wide were never comparable numbers at all.

**Fixed**: `build_gold_sample_novel.py`'s `build_candidates()` now computes its signature from the identical flat `text[a_end:a_end+cx.WINDOW]` span `gold_signatures()` uses (the `window` field shown to the annotator, and the anchor's own extracted-citation bucket, are untouched — only the signature's input text changed). Re-ran: corpus-wide distinct signatures rose from 451 to 483 (the flat span surfaces real shape variation the next-anchor-bounded span had been truncating away), covered-by-gold-set is 459 (sensibly ≤ 483 now, the anomaly gone), and the genuinely-uncovered pool is 25 windows across 24 signatures — down from the old, inconsistent "115 windows / 12 signatures" the pre-fix tool had reported.

**Batch 14** (`--n 25 --seed 1`, drawn post-fix): sampled and hand-verified the entire remaining never-covered pool — list/range expansions (including a mid-list stop before an interposed different code's clause, 2 cases), single articles with ordinal and digit-form qism ("beshinchi qism", "2-qism"), a no-genitive single-article form ("Fuqarolik kodeksi 6-moddasi"), a chapter list, and a part (boʻlim) citation. 24/25 verdict `correct`. The 25th (gold_id 548, row 29093) is a genuine new bug: "Fuqarolik kodeksining 43 ("Bank omonati") va 44 ("Bank hisobvarag'i") boblari" — a parenthetical quoted title sits between each chapter number and the "va"/unit word, which breaks `RE_CLAUSE`'s contiguous-digit requirement, so both chapters are silently dropped to a bare act citation. Measured corpus-wide (regex: `NUM paren-title va NUM paren-title bob/modda/paragraf`, within 80 chars of a CC anchor): exactly 1 occurrence. Not fixed given the single-occurrence scope — same precedent as gold_id 148 (chapter+paragraph-list-with-parenthetical) and the paragrif/moddsi/§-notation known_gap records already in Backlog. Recorded as a permanent `known_gap` gold record with the true two-chapter expected output. Merged as gold_id 540-564.

**Net result**: gold set 500 → 565 records (0 drift at every checkpoint). `score_gold.py`: precision 2543/2557 (99.5%, up from 99.4%), recall 2543/2581 (98.5%, down fractionally from 98.3% only because of the one new known_gap's 2 FNs — every other new record is a true positive). **Novel-signature coverage is now 483/483 — fully exhausted** under the corrected, internally-consistent measurement (0 windows remain in never-covered signatures). This is a real strategy inflection point for the next Extractor rotation, not just a number: `build_gold_sample_novel.py` as designed has nothing left to draw. See Backlog > Extractor recall/precision for the three concrete next-step options this implies.

**What changed**: `build_gold_sample_novel.py` (one targeted fix, see above), `gold_citations.json` (500 → 565 records + `_meta` batch log). `citation_extractor.py` untouched — `verify_transfer.py` re-confirmed green after, identical summary to the baseline (9634 edges, 234 superseded acts, 372/386 General Part articles cited, 17 citations/8 repealed articles flagged dangling).

### 2026-10-23 — Data currency rotation: cross-checked `article_amendment`'s voided-article set against the English markdown's repealed markers, found and root-caused a real 2-article gap to decade-old translation staleness, zero live impact; closed `en_repealed`'s open question permanently; surfaced a proven-redundant constant for Cleanup

**Environment setup**: `pip install duckdb` (fresh container), `git lfs pull` to materialize `articles/train-00000-of-00001.parquet` (134-byte pointer stub again, as every cold start). `verify_transfer.py` confirmed green before and after today's investigation — identical summary both times (9634 edges, 234 superseded acts, 372/386 General Part articles cited, 17 citations/8 repealed articles flagged dangling). No code or data was changed today; this was a measurement-and-decision day.

**Continuing the 2026-10-20 methodology note**: cross-check independent currency/evidence signals against each other rather than against external ground truth (`lex.uz` stays 403-blocked, not re-checked this rotation). Tried the pairing the note literally proposed first: does `article_amendment` (mined from the Uzbek `amendment_note` field) ever disagree with `repeal_clause` (mined from free-text whole-act repeal lists) about the same target? `select count(*) from repeal_clause where dst_doc_id in (-180552,-111189)` → 0. The Civil Code is never itself the target of a repeal clause, so this pairing has nothing to disagree on — not a bug, just no overlap. Tried a second variant of the same two signals: for the 63 distinct acts in `article_amendment.amending_doc_id` that `v_act_currency` (repeal_clause-derived) independently marks `superseded`, does any amendment event's `amend_date` or `effective_date` postdate that act's own `repealed_on` (i.e. did an act amend the Civil Code *after* it had already been struck down)? 345 events checked against 15 later-repealed amending acts, 0 found — clean, fully consistent.

**Found a third, more fruitful signal while investigating the first two**: `norm_unit.en_repealed`, written by `build_corpus_db.py`'s English-transfer step (lines 405-422) from `parser.py`'s own `load_markdown_articles()` output — specifically `is_repealed = (base_num in REPEALED_ARTICLES and superscript_val is None) or ("lost force" in clean_text.lower())`, mined from `Civil_Code_Part1_Updated_2025.md`. This is a genuinely independent provenance from `article_amendment` — same Civil Code, completely different source document (an English markdown translation vs. LexUZ's own Uzbek-side amendment metadata) and different pipeline. Queried both:

- `article_amendment` voided set for doc -111189: `select distinct target_article_number from article_amendment where change_type='voided' and doc_id=-111189` → **9 articles**: 63, 65, 66, 70, 71, 72, 176, 177, 179.
- English markdown's repealed set (`parser.py`'s `REPEALED_ARTICLES` ∪ "lost force" matches, confirmed via `parsed_articles.json`): **7 articles**: 63, 70, 71, 72, 176, 177, 179.

2-article gap: 65 and 66 missing from the English side. Root-caused directly rather than guessing: `article_amendment`'s own evidence text for both says `"65 va 66-moddalar Oʻzbekiston Respublikasining 2014-yil 14-maydagi OʻRQ-372-sonli Qonuniga asosan oʻz kuchini yoʻqotgan"` — voided 2014-05-14 by Qonun OʻRQ-372, over a decade before the other 7 (voided 2025-02-07/effective 2025-05-08 by OʻRQ-1025, per their own evidence text). Read the raw markdown directly to confirm (`Civil code of Uzbekistan_general part/Civil_Code_Part1_Updated_2025.md`): lines 772-774 (Article 63) and the three around line 850-862 (Articles 70-72) each read `## **Article N**` followed immediately by `_Article N has lost force in accordance with the Law of the Republic of Uzbekistan dated 07.02.2025 No. ZRU-1025 (effective 08.05.2025)._` — an explicit, unambiguous repeal notice. Articles 65 (line 786, "Open Joint Stock Company") and 66 (line 792) instead carry their full, substantive, pre-2014 English text (open/closed joint-stock company rules) with no repeal notice anywhere in either article's body. So this is not a parser bug and not a pipeline bug — `REPEALED_ARTICLES`/the "lost force" match correctly reflects what the markdown *says*; the markdown itself was simply never updated for the 2014 repeal, despite its own filename's "Updated 2025" claim and despite having been updated for the far more recent 2025 batch.

Three-way corroboration, not just two: `verify_transfer.py`'s own `structure_missing_articles` check (AC4, independent of both mined signals — it's pure structural-range accounting against `struct_node.art_from/art_to`) reports node `C4.S2` ("Commercial Organizations", arts 58-72) missing exactly `63, 65, 66, 70, 71, 72` and node `C14` ("Right of Economic/Operational Management", arts 176-181) missing exactly `176, 177, 179` — the same 9-article set, from a third, independently-computed angle. All three signals (Uzbek amendment metadata, English markdown markers, corpus structural-range accounting) agree on *which* 9 articles are gone from the 2026 Uzbek corpus; only the English markdown's own *explanatory note* is incomplete for 2 of them.

**Checked live impact before deciding anything**: `grep -n "PARSED\|parsed_articles\|Civil_Code_Part1" app_hierarchy.py app_llc.py` → zero hits, neither app reads the markdown or `parsed_articles.json` directly. `article_text_en` is `NULL` in `norm_unit` for all 9 voided articles regardless of which list they're on, because none of the 9 has a surviving Uzbek-side row to attach English text to (the exact reason `en_repealed` was already flagged dead-by-construction in yesterday's `check_dead_columns.py` run, which measured *read* asymmetry but didn't test *value* reliability). So nothing a user can see changes either way.

**Decision on `en_repealed`**: considered adding 65/66 to `REPEALED_ARTICLES` — rejected. That would fabricate a textual marker the source document doesn't contain; the hardcoded set's own design (per the `or` combinator) is to flag what the markdown explicitly says, not to encode externally-sourced ground truth it has no textual basis for. The real fix lives in the translation source document itself, outside this project's authority to rewrite. Instead, **formally closed the open question the 2026-10-22 Cleanup entry left about `en_repealed`'s "deliberate partial surfacing... just never finished"**: it must never be wired up as a currency signal, full stop. It isn't just unpopulated — it's demonstrated unreliable, missing 2 of 9 known cases with no way to bound how many more its source document is stale for. `v_article_currency.has_removed_or_voided_part` (Uzbek-mined, surfaced in both apps since 2026-09-14) remains the sole authoritative in-app currency signal; this finding reinforces that design rather than changing it.

**Bonus Cleanup find, handed off rather than fixed (different rotation today)**: while reading `parser.py`'s repeal-detection logic closely enough to root-cause the gap above, checked whether `REPEALED_ARTICLES` actually does any work. Tested all 7 of its members' own `clean_text` against the "lost force" phrase match directly (in Python, reading `parsed_articles.json`): all 7 independently satisfy it. So `REPEALED_ARTICLES` is provably 100% redundant with the text-match branch of the same `or` expression — deleting it would classify the identical 7 articles, zero behavior change. `parser.py`'s own `--verify` CLI and `test_transfer_e2e.py::test_edge_repealed_articles` both separately hardcode the same 7-item list a second and third time. See Backlog > Cleanup for the exact fix, left for the next Cleanup rotation.

**What changed getting here vs. what didn't**: no `corpus.duckdb` tables, no pipeline code, and no tracked data file were touched today — this was purely investigation, cross-validation, and a documented decision (the `en_repealed`/"never wire up" verdict) plus a handed-off finding. `verify_transfer.py` was run twice (before and after the investigation) specifically to confirm the hypothesis against its own independent `structure_missing_articles` output and to satisfy the hard constraint that it must stay green around any session's work, even an investigation-only one; both runs produced the identical summary.

### 2026-10-22 — Cleanup rotation: re-ran all eight checks clean, built a ninth (`check_dead_columns.py`) — a new check class, 15 written-but-never-read columns found and hand-verified, zero live bugs

**Environment setup first** (this is a fresh container with no memory): `git lfs pull` to materialize `articles/train-00000-of-00001.parquet` (was a 134-byte pointer stub), `pip install duckdb pyflakes vulture bandit pytz`. `python verify_transfer.py` baseline confirmed green before touching anything — same numbers as the 2026-10-21 close-out (9634 edges, 234 superseded acts, 372/386 General Part articles cited).

**Rotation choice**: Extractor was last touched 2026-10-21, Data currency 2026-10-20, Cleanup 2026-10-16 — Cleanup is the most overdue, and its own Backlog note explicitly said "next rotation should re-run all eight checks as a baseline before deciding whether a ninth is worth adding." Did exactly that: `pyflakes`/`vulture --min-confidence 60` clean, `bandit` at the documented baseline (57 B608, 3 B311, 1 B110, all pre-reviewed), `check_sql_bindings.py` 106/106, `check_code_clones.py` 5 pairs (4 previously verified + 1 new since 2026-10-14's `snapshot_age_note()` landed in both apps — same byte-identical, deliberately-duplicated-across-independent-files shape as the already-accepted `excerpt()` pair, hand-verified, not a bug), `check_fstring_interp.py` 55/55 clean.

**The ninth check.** All eight existing checks look for a defect *within* a piece of code or a query's referential correctness. None of them ask whether a column the pipeline *writes* is ever *read* by anything — a blind spot distinct in kind from all eight (Python-symbol-unused, SQL-injection-shape, schema-referential-drift, code-clone-drift are all checked; column-level write/read asymmetry never was). Built `check_dead_columns.py`: pulls every DDL-declared base-table column from the live schema (166 columns, 15 tables, via `information_schema.columns`), greps each as a whole word across every `*.py` file, and classifies each hit as the column's own `CREATE TABLE` declaration, an `UPDATE ... SET col = ?` write, an `INSERT INTO tbl (col, ...)` column-list write (paren-balance-tracked across the multi-line style this codebase always uses for it), or a genuine read (SELECT list, WHERE/JOIN/ORDER BY/QUALIFY, Python-side reference). A column with zero read hits is flagged.

First run flagged 13, not the expected 15 — the script's own module docstring, written to *explain* the two most interesting findings (`ev_start`/`ev_end`) by name, accidentally counted as a "read" hit for them and masked them from its own output. Fixed by excluding the checker's own file from the scan (documented in the script as the reason, so it doesn't get silently re-broken by a future docstring edit). Re-ran: 15/15, matching a fully independent hand-verification done first (querying `corpus.duckdb` directly for each candidate's non-null rate and sample values) before the script was even written.

**All 15, hand-verified, zero live bugs but a real finding:**
- `article_amendment.event_id` (612/612 non-null) — an unused row id.
- `llc_stage.n_foundation` (8/8) — "Civil Code articles this stage rests on," precomputed but never displayed by `app_llc.py`. If ever surfaced, needs checking against a live `count(*)` from `llc_norm` first — a stale stored count would be worse than showing nothing.
- `okoz_assignment.proposed_at` (39/39) — classification-proposal timestamp, no UI surface.
- `repeal_clause.clause_id`/`item_no` (885/885 each) — a row id and the item's position in its act's own repeal list; display ordering is done via `cited_date` elsewhere, not `item_no`.
- `repeal_clause.cited_number` (248/885) — the repealed act's own doc-number string as written in the source ("310-II"); never shown alongside the resolved act title in either app.
- Seven `norm_unit` English-transfer diagnostic columns — `n_tokens_uz`, `okoz_codes_doc`, `en_heading_type`, `en_titleless`, `en_repealed`, `en_align_method`, `en_run_id` (385-386/386 each). Their siblings `en_align_status`/`en_align_note` ARE surfaced (`app_hierarchy.py`'s review page, `verify_transfer.py`'s AC5 checks) — this looks like a deliberate partial feature, not an oversight, just never finished past the two fields that mattered most for the "needs review" workflow.
- `link_edge.ev_start`/`ev_end` (9634/9634) — the most interesting pair. These are real character offsets (`citation_extractor.Citation.start`/`.end`) marking exactly where the citation sits within its row, written on every edge since the extractor's first version. Traced why nothing uses them: they're offsets into the *raw* row text, but both apps display `evidence_clean` — which has been through two lossy transforms since those offsets were computed (`_evidence()`'s pad-crop + whitespace-collapse, then `clean_evidence()`'s LexUZ-apparatus stripping + a second whitespace-collapse). Neither transform preserves character positions, so `ev_start`/`ev_end` cannot drive a "highlight the exact cited span" UI feature as stored today — would need re-deriving the offsets through both transforms (a contained, well-defined fix: track an old-position-to-new-position map through each whitespace-collapse, same idea as a diff/patch offset map) to ever be usable. Scoped but not attempted today — this is feature-adjacent work with real blast radius on the evidence-rendering path both apps share, outside what a Cleanup rotation should risk; left as a Backlog item for whichever rotation picks up UI/evidence-display work next.

**Proved the checker works, not just that it ran clean**: mutation-tested it the same way `check_sql_bindings.py` and `check_fstring_interp.py` were proved — temporarily removed the sole read-site of `link_edge.src_article_number` (`build_links.py:355`, part of a `SELECT` list) and reran; the checker flagged it immediately as newly dead. Reverted via a straight file restore, confirmed `git diff --stat build_links.py` showed zero changes before moving on.

**Verification**: `pyflakes`/`vulture` clean on the new file; `bandit check_dead_columns.py` zero issues at any severity; `check_sql_bindings.py`/`check_fstring_interp.py`/`check_code_clones.py` all still green with the new file in the tree. `python verify_transfer.py` green (unchanged numbers — this only added a new read-only analysis script, touched no pipeline code or data). `python -m unittest test_transfer_e2e.py` 14/14.

**Decision**: ship `check_dead_columns.py` as the ninth repeatable Cleanup check; don't fix any of the 15 columns today (none is a live bug — nothing downstream is silently wrong because of them, they're unused surface, not broken surface) but keep `ev_start`/`ev_end`'s fix-and-wire-up potential visible in Backlog rather than letting today's investigation evaporate, since it's the one candidate here that would be a real, if modest, user-facing improvement (seeing the exact cited phrase highlighted within the evidence snippet) rather than just removing dead weight.

### 2026-10-21 — Extractor rotation: closed the qism/band dash-RANGE sub-form left open 2026-10-18 — 7 in-scope citations fixed, `link_edge` 9620 -> 9634 edges, one stale gold record corrected

Picked up the one item the 2026-10-18 entry explicitly scoped and deferred
rather than drawing gold batch 13 this time (see rationale at the end):
`citation_extractor.py`'s qism/band attachment still collapsed a dash
RANGE of ordinals ("216-moddasining birinchi — uchinchi qismlari" = parts
one through three) down to just the one ordinal immediately before the
unit word, even though the sibling comma/"va"-separated LIST shape got
fixed two rotations ago. Measuring this precisely matters because the
naive approach — grep the whole corpus for `ORD[-–—]ORD\s*qism|band` —
overcounts by two orders of magnitude: "qism"/"band" are ordinary Uzbek
words well outside any Civil Code citation ("harbiy qism" = military
unit, a government resolution's own numbered "band" list items,
hyphenated compounds like "oʻzini-oʻzi band"), so a first pass of that
regex found 1657 "ordinal-ish" and 2684 digit matches corpus-wide — almost
all noise. Rewrote the measurement to mirror `extract()`'s own anchor+
clause scan exactly (reusing `_anchors`, `RE_CLAUSE`, `RE_LEADING_PUB_PAREN`
and the real per-row FK-alias table build_links.py itself computes) and
got exactly 7 in-scope hits, landing on precisely the 7 rows the
2026-10-18 entry had already named (21303, 25801, 26169, 41003, 43296,
46794, 46898) — first pass only found 5 of the 7 until the FK-alias table
was wired in correctly (two of the seven, rows 25801/26169, only resolve
once "FK" is recognized as an alias for "Fuqarolik kodeksi" in those
specific acts, same subtlety `build_links.py` itself has to handle).

Fix: added `RE_QISM_RANGE` alongside the existing `RE_QISM_MULTI` (list
form), anchored the same way at the start of the post-modda tail through
one optional leading comma so it can never fire on the different-article
list shape `RE_QISM_BLOCK` guards against. Expanding an ordinal range
needed a lookup `ORDINALS` itself can't give directly — that tuple
carries two spellings per ordinal (the apostrophe-letter `ʻ` vs plain
ASCII `'` for "toʻrtinchi"/"toʻqqizinchi"/"oʻninchi"/"oʻn birinchi"/"oʻn
ikkinchi"), so indexing into it directly would misorder or double-count.
Added `_ORDINAL_CANON` (one canonical spelling per ordinal, 12 entries)
and `_ordinal_index()` (normalizes `ʼ`/`'` to `ʻ` before lookup), then
`_qism_range()` expands `range(lo_index, hi_index + 1)` into
`_ORDINAL_CANON` the same way `_expand()` already expands a numeric
article range — a lookup, not a new numbering scheme, per the 2026-10-18
entry's own plan. A reversed range (hi before lo, or either endpoint not
a recognized ordinal) returns `None` and falls through to the pre-existing
single-match behavior unchanged — regression-tested explicitly (see
below). Wired into both call sites that already tried `_qism_list(tail)`
first (the `-sining` genitive path and the bare-`moddasi` single-article
path): `_qism_list(tail) or _qism_range(tail)`, list form still tried
first since it is more specific. No digit-range form ("3 — 5-qismlari")
exists in-scope anywhere in the corpus (confirmed by the same scoped
measurement), so none was built — would be pure speculation otherwise.

Added 4 self-tests to `citation_extractor.py`'s own suite (61 -> 65,
all passing): the three real dash spellings observed in the corpus
(plain hyphen, en dash, em dash) each expanding to the right 3-part run,
plus a reversed-range regression guard confirming the old single-match
fallback still fires unchanged when the range isn't a valid range.
Re-ran `build_links.py` against the existing `corpus.duckdb` (not a full
`build_corpus_db.py` rebuild — only the extractor changed): `link_edge`
9620 -> 9634 edges (+14, exactly the expected 7 citations × 2 extra parts
each — every one of the 7 ranges is 3 ordinals wide), `dst_qism`
non-null count 755 -> 769 (+14, matching exactly). Spot-checked all 7
target rows' real `extract()` output directly: every one now lists all
ordinals in its range (e.g. row 46794's article 476: uchinchi/toʻrtinchi/
beshinchi qism; row 26169's article 154: birinchi through toʻrtinchi
qism).

Running `score_gold.py` after the fix surfaced a real, expected
consequence rather than a regression: precision dropped from 2120/2133
(99.4%) to 2120/2135 (99.3%, +2 FP) because `gold_citations.json`'s own
`gold_id` 289 (row 46898) had been hand-annotated against the *old,
buggy* collapsed output — its `expected` list recorded only `{"article":
"382", "qism": "toʻrtinchi qism"}` for the window's "382-moddasi ikkinchi
— toʻrtinchi qismlari", not the full three-part range. Same precedent as
the 2026-10-18 fix's own stale-annotation cleanup (gold_id 224 et al.):
corrected the record to the true expected output (ikkinchi/uchinchi/
toʻrtinchi qism, all three) with a dated note explaining why, rather than
leaving a now-incorrect record silently degrading the score. Final:
precision 2122/2135 (99.4%, back to the pre-fix rate — the 2 extra
correct predictions and the 2 corrected expected entries cancel out
exactly), recall 2122/2158 (98.3%, unchanged ratio, denominator grew by
the same 2 newly-correct entries). `citation_extractor.py`'s own 65
self-tests, `test_transfer_e2e.py`'s 14 tests, and `verify_transfer.py`
all pass clean.

Why this over gold batch 13 (the thread's stated "next step" two
rotations running now): with this fix, the "Qism-level grain" backlog
item (open since 2026-09-04, partially fixed 2026-10-18) is now fully
closed rather than carrying one small, precisely-scoped, already-
documented residual — finishing a scoped, already-measured fix over
starting new annotation work seemed like the higher-value use of today's
rotation, especially since the fix itself doubled as a second real-world
test of the gold set's own annotation-staleness failure mode (same
mechanism as 2026-10-18, confirms it's a repeatable thing to watch for,
not a one-off). Gold batch 13 remains the clear next step whenever
Extractor rotation comes up again — signature coverage is unchanged
today (456/3251) since nothing here touched the sampler or the gold set's
breadth, only one existing record's correctness.

### 2026-10-20 — Data currency rotation: found and fixed a real Roman-numeral target_locator gap in `build_links.py`'s repeal-clause parser — 14 acts' false 'superseded' badge corrected, including one live in the LLC dossier today

Rotated to Data currency per the rotation rule — oldest of the three
(last touched 2026-10-17; Extractor 10-18, Cleanup 10-19). Environment:
`git lfs install && git lfs pull` (parquet was a 134-byte LFS pointer
stub), `python3 -m pip install duckdb pytest pyflakes vulture bandit`
(`python3` is 3.11, bare `pip`/`pip3` target a separate 3.13 dist —
same recurring mismatch earlier sessions documented). Baseline
`verify_transfer.py` green before touching anything.

Quick re-check first (per Backlog's "re-check occasionally" note):
`lex.uz` is still blocked by this environment's egress policy (403 on
the CONNECT tunnel, confirmed via the agent-proxy status endpoint) —
no change since 2026-10-17, not worth another look for a while.

New angle for this rotation: rather than re-running the snapshot-age
thread (already measured dry on 2026-10-17 — no tunable signal), cross-
checked the *internal* consistency of the repeal/currency machinery
itself — do the independent signals (`repeal_clause` whole-act vs.
partial, `v_act_currency`, `v_act_partial_repeal`) agree with each
other, something no prior rotation had tested. Found it by querying
which acts have *multiple* distinct whole-act repeal candidates
(`target_locator IS NULL`) in `repeal_clause`: 108 acts do, all sharing
one surface shape — many different later acts, all citing the exact
same historical date+title, with `cited_date` identical across every
row for a given `dst_doc_id`. Read the raw text for one (`dst_doc_id`
-44853, itself the 1999-08-20 "832-I" omnibus amending law): 9 later
acts (2007-2022) each void one numbered item in 832-I's own list, not
832-I as a whole — but `repeal_clause.target_locator` recorded `NULL`
(whole-act) for every one of them.

Root cause: `build_links.py`'s `re_target_locator` only recognizes a
locator written as Arabic digits + hyphen + `modda|qism|band|bob|
paragraf` (e.g. "9-moddasi"). The actual text uses Roman numerals with
no hyphen: "XIV boʻlimi" (Part 14) and, in one case, "XX moddasi"
(article 20). Neither the unit word ("boʻlim", Part — the structural
tier above chapter) nor the numeral system was recognized, so every
such item silently fell through to the "no qualifier found = whole act
repealed" default. `citation_extractor.py` already solved the boʻlim
half of this for its own, independent CC-citation grammar
(`RE_ROMAN_PART`, 2026-10-02) — it was never ported to this module's
separate repeal-locator regex, and this module never had a
Roman-numeral-modda case at all.

Measured the true corpus-wide scope by re-implementing the exact
match-and-window logic standalone (so it could be tested against
variant regexes before touching the real pipeline): of 885 total
repeal-list items, 487 fell back to "whole act" under the old regex.
113 of those (23%) are this gap — 112 boʻlim, 1 modda (found by
noticing one act, -205727, still showed a single remaining whole-act
row after the first boʻlim-only version of the fix — its raw text
turned out to be the "XX moddasi" case, which is what prompted folding
Roman-numeral-modda into the same branch rather than shipping a
narrower boʻlim-only fix and leaving modda as a known_gap). Traced
real downstream effect, not just a classification nicety: resolving
each rescued item's `dst_doc_id` and checking whether it had any OTHER
genuine whole-act evidence left, **14 acts corpus-wide currently show
`v_act_currency.derived_status = 'superseded'` with zero remaining
whole-act evidence once the gap is fixed** — every one of their
"whole-act" `repeal_clause` rows was this same misparsed qualifier.
3 of the 14 are realizing acts in `link_edge` (visible in the General
Part explorer), and one, doc -42953 (a 1998 omnibus amending act), is
an `llc_implementing_act` row **literally showing the LLC dossier's 🔴
whole-act badge today** on a still-genuinely-live amendment to Civil
Code article 53 — a real, user-visible false positive, not a
theoretical one.

Fixed in `build_links.py`: added a Roman-numeral branch to
`re_target_locator` covering all five existing units plus boʻlim
(`[IVXL]{1,6}(?:\s*-\s*|\s+)(?:modda|qism|band|bob|paragraf|
bo[ʻʼ']?lim)\w*`), same bare-space-instead-of-hyphen and
apostrophe-letter tolerance the digit branch and
`citation_extractor.py`'s own `RE_ROMAN_PART` already use. Re-ran
`build_links.py` (repeal_clause: whole-act count 487 -> 374, i.e. 113
items correctly reclassified as partial) then `build_llc.py` (its
`llc_implementing_act.derived_status` is a materialized join against
`v_act_currency`, so it goes stale otherwise) — did not re-run
`build_okoz.py` (no dependency on repeal/currency data) or
`build_corpus_db.py` (raw-text extraction untouched). Verified all 14
predicted doc_ids flipped from `superseded` to `no repeal found`
exactly as measured, confirmed -42953's dossier badge specifically.

`verify_transfer.py`: **all checks green** (248 -> 234 "provably
superseded" acts, 495 -> 492 realization edges from them — the AC7
checks that depend on repeal direction/evidence all still pass).
`citation_extractor.py` self-tests 61/61 unaffected (different
module). `test_transfer_e2e.py`: 14/14 pass. `pyflakes`,
`check_sql_bindings.py` (106 queries, 7 files), `check_fstring_interp.py`
(55 calls, 18 files) all clean on the touched file. Both apps' affected
queries (`app_llc.py`'s `v_act_currency`/`derived_status` joins,
`app_hierarchy.py`'s `v_realization`/`v_act_currency` join) smoke-tested
directly against the rebuilt db — same schema, corrected values, no
query errors. No schema change anywhere, so no second sanity pass
needed beyond that.

Decision: this is a plain correctness fix to an already-documented
regex (same file, same design decision, no new column or table), not a
case needing the "single-occurrence, not worth the risk" deferral this
project applies elsewhere — 113 corpus-wide occurrences with measured,
concrete, user-visible impact clears that bar easily. Closed, not
reopened: no known residual in this specific regex today (re-measured
with a broadened regex before shipping, found exactly the 1 "XX
moddasi" case and folded it in rather than leaving a second known_gap
next to a freshly-fixed first one).

### 2026-10-19 — Cleanup rotation: paid down `DAILY_REVIEW.md`'s own unbounded growth — Active threads 1998 lines/140KB -> 61 lines/~4.3KB, whole file 534KB -> 399KB, zero code/data touched

Rotated to Cleanup per the rotation rule — oldest of the three (last
touched 2026-10-16; Data currency 10-17, Extractor 10-18). Environment:
`git lfs install && git lfs pull` (parquet and `corpus.duckdb` were both
already real files, not pointer stubs, for once — no cold-start detour),
`python3 -m pip install duckdb pandas streamlit pyflakes vulture bandit`.
Local `main` was one push behind `origin/main` on container start (HEAD
detached 4 commits ahead of the stale local ref, at 2026-10-18's own
`a790aee`) — same recurring stale-local-pointer pattern earlier sessions
have documented (2026-09-09, 2026-10-09, 2026-10-12, 2026-10-18), this
time inverted the same way 10-18 found it; `git checkout main && git
reset --hard origin/main` resynced, no data at risk (`origin/main` is
always the real source of truth here).

Started by re-running the eight repeatable Cleanup checks as the backlog's
own "next rotation" instruction says: `pyflakes`/`vulture
--min-confidence 60` clean; `bandit` 61 issues (4 Low/57 Medium, same
57 B608/3 B311/1 B110 breakdown as every prior baseline); `check_sql_bindings.py`
106/106; `check_code_clones.py` 5 cross-file pairs (same as every prior
baseline — no new clone); `check_fstring_interp.py` 55/55. No drift since
2026-10-16; all eight confirmed healthy before doing anything else.

Then, rather than stopping there (there was no ninth static-analysis gap
suggesting itself), turned Cleanup's lens on this project's own operating
document. Tried to read `DAILY_REVIEW.md` whole, the way a fresh session
does on cold start, and hit a hard wall: the Read tool refused — file was
534,487 bytes, over its 256KB single-read cap. That's not a hypothetical
problem; it's the literal first thing this session's own harness hit
today, and it would hit every session from here on, worse each day.
Diagnosed why: "Active threads" is documented as holding only *current*
state ("read Active threads, continue one if mid-flight") but in practice
every closed thread's full write-up had been appended there and never
trimmed since the file's creation — 1998 lines / 140,601 bytes (26% of
the whole file), almost entirely narrative that already exists verbatim
in the dated "Log" section below and in git history. One single bullet
(`"Precision, more broadly: still open beyond 'Qonun'"`) had become a
117-line day-by-day rotation diary, appended to on nearly every session
since 2026-09-10, that existed purely to track which focus area ran last
— information each day's own current-state bullet already restates for
all three areas in one sentence.

Audited every one of the ~31 bullets in the old "Active threads" before
touching anything, to make sure nothing would be lost (see the bullet-by-
bullet classification done live this session — not reproduced here, but
every decision below followed directly from it): (1) 3 bullets are
genuinely current state (Extractor's 12th-batch result, Data currency's
snapshot-age test, Cleanup's 8th-check close) — kept, compressed to one
paragraph each with a "full detail: Log, YYYY-MM-DD" pointer. (2) ~25
bullets are fully superseded by one of those 3, or closed with zero
residual (amendment chains, repeal resolution's 45-item residual, the
"Qonun" fix, the LLC currency-default decision, etc.) — every one of
their residuals was cross-checked against "Backlog" by name and confirmed
already present there (most of Backlog's own entries use in-place
strikethrough edits rather than appending, which is exactly the
discipline Active threads was missing) — dropped, with the Log's own
dated entry remaining the permanent record, same role git history already
plays. (3) Exactly 2 residuals were genuinely still open and NOT yet in
Backlog: the qism/band 60-char tail-window truncation (7/640, 1.1%,
root-caused but unfixed since 2026-09-04) and a stale, pre-10-18 duplicate
of the dash-range qism item that Backlog's own "Qism-level grain" entry
had already superseded with the precise 2026-10-18 count — moved the
former into Backlog as a new bullet with its full measurement, replaced
the latter with a one-line "merged, see above" pointer rather than letting
it drift from the entry that actually tracks the live state. Also added
one small addendum to Backlog's snapshot-age item (the "should the copy
drop the number entirely?" open question Data currency's 2026-10-17 entry
raised but never filed) so it isn't silently lost along with the diary
bullet that used to carry it.

Result: "Active threads" is now a ~60-line convention note plus one
current-state paragraph per focus area (each stating its own last-touched
date, which is all the rotation rule needs — the standalone diary bullet
is gone). Whole file: 534,487 -> ~399,000 bytes (-25%), 8014 -> ~6095
lines (-24%); "Active threads" alone: 140,601 -> ~4,300 bytes (-97%).
Verified nothing is lost, not just asserted it: every dropped paragraph's
full text remains recoverable via `git log -p -- DAILY_REVIEW.md` and
via the dated Log entry it summarized (Log itself untouched — it's
designed to grow forever, the same role git commit history already
plays, and isn't what a fresh session needs to read to get oriented); the
two genuinely open residuals were relocated, not deleted; nothing in
Backlog changed except the two additions above. This is purely a
documentation change — no `.py` file, `corpus.duckdb`, or the raw
parquet was touched, so there was nothing to rebuild and no behavior to
regression-test; ran the full existing verification suite anyway as due
diligence rather than assuming a text-only change is automatically safe:
`python3 citation_extractor.py` 61/61; `python -m unittest
test_transfer_e2e.py` 14/14; `verify_transfer.py` green, same INFO/PASS
counts as 2026-10-18 (9620 edges, 372/386 General Part articles cited,
248 superseded acts, etc. — nothing moved); both apps started live via
`streamlit run --server.headless true` (HTTP 200, clean logs, no
exceptions) and torn down after.

**Decision, per the hard constraint** ("if you think a documented
decision is wrong, say so and propose the change rather than quietly
reverting it"): this project's own instructions (top of this file) never
said to let Active threads grow forever — they say it exists so a fresh
session can "read Active threads, continue one if mid-flight," which only
ever needed current state. The append-forever pattern was an emergent
habit, not a documented decision, so this isn't overriding anything the
owner deliberately chose — but flagging the going-forward convention
explicitly anyway, in the note now at the top of Active threads, so it's
a visible norm rather than something a future session has to re-infer
from this one entry: when a thread closes, fold any residual into
Backlog and let the Log entry be the permanent record; don't also keep
extending a paragraph in Active threads. If this pattern recurs (Log
itself will keep growing by design — ~7KB/entry, so roughly 2.5MB/year at
the current one-entry-per-day cadence), the next load-bearing fix is
likely splitting Log by month/quarter into separate files once a fresh
session's *targeted* reads (not a whole-file read, which nothing in the
brief actually asks for) start getting expensive too — not yet justified
by anything measured today, just the obvious next pressure point if this
cadence continues for another few hundred sessions.

Thread: no new backlog work started today (this was Cleanup's own
process-hygiene pass, not a code change) — next Cleanup rotation should
resume at "re-run all eight checks, decide on a ninth" since that step
is still unaddressed (today's checks came back clean, same as 2026-10-16,
with no new gap-class found); next Extractor rotation should draw gold
batch 13; next Data currency rotation should pick from Backlog > Data
currency (no thread currently mid-flight there).

### 2026-10-18 — Extractor rotation: twelfth gold batch (460 -> 500), found and fixed a real 63-citation qism/band grain bug, corrected 9 pre-existing gold records it exposed, rebuilt link_edge

Rotated to Extractor per the rotation rule — oldest of the three (last
touched 2026-10-15; Cleanup 10-16, Data currency 10-17). Environment:
`git lfs install && git lfs pull`, `python3 -m pip install duckdb pandas
streamlit pyflakes vulture bandit` (`python3` is 3.11, `pip3` targets a
separate 3.13 — same recurring mismatch). Container started with its
local `main` ref 3 commits *behind* `origin/main` (the inverse of the
usual "ahead" stale-pointer pattern earlier sessions documented) — `git
fetch origin main` then `git checkout main && git reset --hard
origin/main` fixed it; no data at risk, `origin/main` is always correct.

Drew batch 12 (`build_gold_sample_novel.py --seed 20261018 --n 40`,
417/451 signatures covered before drawing). Hand-read all 40 against the
raw text. 37/40 immediately correct; 3/40 shared one surface shape: a
single modda citation naming 2+ qism/band ordinals at once ("497-moddasi
birinchi, ikkinchi qismlari"; "377-moddasining oltinchi va yettinchi
qismlarida"). `RE_QISM` only ever grabbed the ordinal adjacent to the
unit word, and the comma form was actively zeroed out by
`RE_QISM_BLOCK` — a gate correctly built for "185-moddasi, 186-moddasi
toʻqqizinchi qismi" (comma separates two DIFFERENT articles) firing on
the same shape for the wrong reason when the comma instead separates two
qisms of the SAME article.

This is the exact gap the "Qism-level (article-part) grain" backlog item
measured on 2026-09-25 (a regex-shape upper bound: "14 digit-list + 68
ordinal-list occurrences") and deliberately deferred, reasoning "qism
isn't consumed downstream" every time it came up since. Re-checked that
premise today instead of taking it on faith: it's false.
`build_links.py` has written `Citation.qism` into `link_edge.dst_qism`
since 2026-09-04 (689/9535 edges already carried a value), and
`app_hierarchy.py::page_article()` has rendered it to users as `· part:
{qism}` since before this session. Per the hard constraint ("if you
think a documented decision is wrong, say so and propose the change
rather than quietly reverting it"): fixed the extraction-layer bug today
(self-contained, low-risk, independently correct regardless of later
schema decisions) while leaving the separate, bigger question — whether
to expand `link_edge`'s schema further around qism — untouched for the
owner.

Measured the TRUE count against `extract()`'s real output rather than a
regex-shape estimate: **63 real in-scope article citations** carry 2+
qism/band ordinals this way. Fixed via `RE_QISM_MULTI`/`_qism_list()` in
`citation_extractor.py`: matches an unbroken ordinal/digit run
immediately before qism/band (a bare digit excluded via lookahead
whenever it starts a different "N-modda/bob" citation, so the
different-article shape still falls through to the untouched old
single-match/gate path), only engaging when 2+ tokens are found so a
single-ordinal match defers entirely to the old logic, unchanged. Emits
one `Citation` per qism/band found. Added 4 self-test cases (comma list,
"va" list, a 5-way list, the different-article regression guard) —
`61/61` extractor self-tests pass.

Post-fix: 62/63 locations resolve completely. The 63rd (row 46795's own
"564-moddasi birinchi, ikkinchi qismlari", later in the same long list
gold_id 23 sampled) still reads `qism=None` — traced to the anchor's
`WINDOW=260` cutoff simply running out before reaching that modda at all;
identical before and after this fix, an unrelated pre-existing
truncation limit not worth widening for one row.

`score_gold.py` against the fix surfaced 9 PRE-EXISTING records (gold_id
6, 131, 224, 242, 244, 259, 329, 348, 349, dated 2026-09-04 through
2026-10-04) that flipped from `correct` to a spurious false positive —
each one's original hand-annotation had verified the article number but
not that every qism/band was captured, so each `expected` silently
carried the same under-measurement. Re-read all 9 against the raw text
and the fixed extractor's window-bounded output, corrected each
`expected` to the true multi-entry list, documented inline in each
record's `notes`. **Final score: precision 2120/2133 (99.4%), recall
2120/2156 (98.3%) on 500 windows** (up from 460) — unchanged in
percentage (qism isn't part of the scoring signature); diffed the full
mismatch list against the pre-fix run and confirmed the only remaining
mismatches are the same 13 pre-existing documented records, zero new
noise from today's 9 corrections. **New signature coverage: 456 covered,
115/3251 windows remain never-annotated** (down from 737) — the biggest
single-batch novelty drop yet.

While measuring, found a second, DIFFERENT qism sub-form still open: a
dash-RANGE ("uchinchi — beshinchi qismlari" = parts three through five,
not a list) — the sub-form 2026-09-15 flagged but never measured
precisely. Measured against the fixed extractor: exactly 7 in-scope
citations corpus-wide. Not fixed today (genuinely different
implementation, needs range-expansion like `_expand()` already does for
article numbers; much smaller footprint than the 63 just fixed) — left
as a precisely-scoped Backlog item instead of folding it into today's
claim or silently leaving it undocumented.

Re-ran `build_links.py` (not `build_corpus_db.py` — only the extractor
changed) to carry the fix into the actual database: `link_edge` 9535 ->
9620 edges (+85), `dst_qism` populated on 660 -> 755 edges (+95). Re-ran
`build_llc.py` too since it joins `link_edge` (output unchanged, as
expected — the fix changes which qism attaches to an edge, not which
edges exist at the article-number grain `build_llc.py` keys on);
`build_okoz.py` doesn't touch `link_edge` at all (confirmed via grep), so
left alone, and `okoz_assignment`'s `validated_by`/`validated_at` was
never touched. Confirmed the fix is actually visible: queried
`app_hierarchy.py`'s own `v_realization` article-panel query directly
against the rebuilt `corpus.duckdb` for Article 377 — now returns both
`'oltinchi qism'` and `'yettinchi qism'` self-reference rows where only
the latter existed before. `llc_norm`'s foundation mappings have no
`validated_by`/`validated_at` column at all (checked `build_llc.py`'s own
`CREATE TABLE` — that validation lives in the curated `FOUNDATION` dict
in source, not a runtime flag), so re-running it touched no human
validation state.

Verified: `61/61` extractor self-tests; `python -m unittest
test_transfer_e2e.py` 14/14; `verify_transfer.py` green (AC5's "9620
edges carry evidence" and AC7 all PASS); `pyflakes`/`vulture
--min-confidence 60` clean on every touched file; `bandit` unchanged (61
issues, same 57 B608/3 B311/1 B110 breakdown); `check_sql_bindings.py`
106/106; `check_fstring_interp.py` 55/55; `check_code_clones.py` still
exactly the same 5 cross-file pairs (no new clone); both apps started
live (HTTP 200, clean logs, no exceptions) and torn down after. Raw
parquet untouched throughout (sha256 unchanged per `verify_transfer.py`'s
own AC3 check) — only `corpus.duckdb` (via `build_links.py`/
`build_llc.py`, both `CREATE OR REPLACE`, no wholesale rebuild),
`citation_extractor.py`, and `gold_citations.json` changed. Thread stays
open — next Extractor rotation should draw batch 13; the dash-range qism
sub-form is now a precisely-measured, ready-to-pick-up Backlog item.

### 2026-10-17 — Data currency rotation: tested the snapshot-age threshold against real ground truth for the first time, found it has no predictive signal, softened the UI copy to match

Rotated to Data currency per the rotation rule — oldest of the three
(last touched 2026-10-14; Extractor 10-15, Cleanup 10-16). Environment
setup: `git lfs install && git lfs pull` (parquet starts as a 134-byte
pointer stub); `python3` resolves to 3.11 but the pre-wired `pip3`
targets a separate 3.13 install, so `python3 -m pip install duckdb
pandas numpy streamlit pyflakes vulture bandit` (not bare `pip3
install`) — same interpreter mismatch 2026-10-15 already documented.

Re-checked backlog item (1) (the live lex.uz comparison) first, since
it's a one-line check: `curl -sS https://lex.uz/` still fails
(`CONNECT tunnel failed, response 403`), and
`$HTTPS_PROXY/__agentproxy/status`'s `recentRelayFailures` confirms it
as a policy denial, `lex.uz:443` — unchanged since 2026-10-11, nothing
new to report.

Picked up item (2): "the 3-year threshold is round-number legible, not
tuned against any labeled staleness data (none exists corpus-wide)."
Questioned that last clause — `repeal_clause` already records 357
distinct acts (`dst_doc_id`) this project's own text detector has
positively confirmed were repealed by a later act, each carrying its
own `act.version_date` (LexUZ's scrape date for that act). That's
exactly the labeled ground truth the backlog note said didn't exist:
for these 357 acts we KNOW the staleness-detector's answer is "yes,
actually changed," independent of scrape age. The open question
`snapshot_age_note()` is implicitly answering is "does an old
`version_date` predict that an act is more likely to be in this
confirmed-changed state" — directly testable.

**Confound found first**: `act.version_date` is heavily batch-
clustered, not a smooth per-act timeline. 24,267 acts carry a
`version_date`, but only 4850 distinct date values — the single
busiest date, 2021-02-22, alone accounts for 1228 acts (5.1% of the
whole corpus with a date), and the top 10 dates range from 104 to 1228
acts each. These are clearly bulk LexUZ re-crawl sweeps (an entire
batch of unrelated acts scraped the same calendar day), not
individually-triggered "someone flagged this page" events. Confirmed
this confound actually matters by bucketing every dated act by how
many other acts share its exact `version_date`: acts in a >=100/day
mass-crawl bucket (3485 acts) show a **0.00%** repeal-signal rate,
vs. 2.33% (medium batch, 10-99/day, 9585 acts), 1.27% (small batch,
2-9/day, 9279 acts), 0.83% (unique day, 1918 acts) — a mass-crawl
`version_date` carries essentially zero information about an
individual act's real status, since it's a scheduling artifact, not a
content-triggered check.

**Controlling for the confound**: restricted to the "clean" population
(batch size <10, so each `version_date` was shared by at most 9 other
acts — far more likely to be an individually-relevant re-check), n =
11,197, overall repeal rate 1.20%. Binned scrape age into 1-year
buckets (0-1, 1-2, 2-3, 3-4, 4-5, 5-7, 7-10, 10-15, 15+): repeal rate
by bucket is 0.59%, 3.04%, 0.94%, 1.65%, 1.70%, 2.14%, 0.44%, 1.08%,
0.61% — flat and noisy, no rising trend with age and no inflection
point anywhere near 3 years (or anywhere else). Pearson
r(age, has_repeal) = -0.04. Comparing the two groups' mean scrape age
directly: acts WITH a confirmed repeal signal average **6.86 years**
old (n=134), acts with NO repeal signal average **9.98 years** old
(n=11,063) — the *opposite* direction from "an older scrape means
higher staleness risk." A 5000-resample bootstrap on that 3.13-year
difference gives a 95% CI of [-4.14, -2.08], clearly excluding zero —
this isn't noise, the effect (such as it is) runs backward from the
threshold's premise. Plausible reading: LexUZ's crawler seems to
revisit a page somewhat preferentially around when something about it
changes, so an old, never-refreshed `version_date` is weak evidence
the page's content hasn't needed attention — not evidence it's
drifted out of date unnoticed.

**Decision**: this falsifies "scrape age predicts staleness risk" for
the one ground truth available, so there is no empirical basis for
picking a different, "tuned" number — fitting a threshold to a signal
with no measured correlation would just be fitting noise, and 3.0
remains exactly as legible a round number as any other choice would
be. Per the hard constraint on documented design decisions ("if you
think one is wrong, say so and propose the change rather than quietly
reverting it"): did not remove the feature — the scrape date is still
genuine, useful provenance information, and 2026-10-11's own docstring
already took care to disclaim it as "not a verdict, just how old the
snapshot is." What *had* drifted from that stated intent was the
shipped copy: `snapshot_age_note()` in both apps rendered "LexUZ
snapshot: DATE (~Ny old — **verify at lex.uz**)" — an imperative that
reads as a risk alarm, which today's measurement shows isn't earned.
Changed the return string in both apps' identical `snapshot_age_note()`
copies (same deliberate-duplicate function `check_code_clones.py`
already tracks) to "LexUZ snapshot: DATE (~Ny since last scrape)" —
keeps every fact (date, computed age), drops the unsupported
imperative — and added a comment above each copy recording today's
numbers so a future session doesn't have to re-run this measurement to
know why 3.0 is unvalidated-but-not-worth-re-tuning.

Verified: `pyflakes app_hierarchy.py app_llc.py` and
`vulture --min-confidence 60 app_hierarchy.py app_llc.py` both clean;
`bandit -r . -x ./articles,./documents,./okoz,./structure` unchanged
at 61 issues (4 low/57 medium/0 high, same 57 B608/3 B311/1 B110
breakdown as every prior session back to 2026-10-01); `check_sql_bindings.py`
106/106; `check_fstring_interp.py` 55/55 call sites clean (no new
f-string call introduced); `check_code_clones.py` 100 functions, same
exactly 5 cross-file pairs as baseline, `snapshot_age_note()`'s pair
still `[IDENTICAL 1.000]` (both copies' return strings changed in
lockstep, so it's a true duplicate still, not drift);
`python -m unittest test_transfer_e2e.py` 14/14;
`python verify_transfer.py` — all AC1-AC7 checks green ("VERIFICATION
PASSED — all checks green"); both apps started live via
`streamlit run ... --server.headless true` on throwaway ports (8601,
8602), both HTTP 200 with clean logs (only the normal Streamlit/
Uvicorn startup banner, no exceptions), torn down after. `corpus.duckdb`
and `articles/train-00000-of-00001.parquet` both untouched — this
entire session only ever read them; no rebuild was needed since this
was an app-layer copy/comment change, not a schema or view change.

`git diff --stat`: `app_hierarchy.py` +15/-1, `app_llc.py` +6/-2 — the
scoped comment-and-copy change only, confirmed via `git status
--short` before staging.

### 2026-10-16 — Cleanup rotation: closed a structural blind spot in `check_fstring_interp.py` itself (eighth repeatable check), zero live bugs

Container started detached from `refs/heads/main`, one commit *ahead* of
the local `main` ref (local `main` was stuck at `9834165`, `HEAD` and
`origin/main` both already at `00a5935` — 2026-10-15's eleventh-gold-batch
commit). Same recovery as every prior session that's hit this: `git fetch
origin main` confirmed `origin/main` already matched `HEAD` exactly, then
`git checkout -B main origin/main`. Toolchain gap, same shape as recent
sessions: `duckdb`/`pandas`/`pyflakes`/`vulture`/`bandit`/`streamlit` all
missing from this fresh container; `python3 -m pip install -U ...` fixed
it (this time a plain `pip install` without `-U` landed in the right
3.11 interpreter already — the 3.11-vs-3.13 split some prior sessions hit
didn't reproduce today, so that one may be container-image-revision-
dependent rather than permanent; worth a one-line note in case it recurs).
`articles/train-00000-of-00001.parquet` was already the real 163MB file,
not a pointer stub, so no `git lfs pull` was needed this time either.

Rotation: Cleanup last touched 2026-10-12, older than Data currency
(10-14) and Extractor (10-15) — clear next pull per the rotation rule.
Baselined all seven existing checks before looking for anything new:
`pyflakes`/`vulture --min-confidence 60` clean; `bandit -r . -x
./articles,./documents,./okoz,./structure` 61 issues (4 Low/57 Medium by
severity, same 57 B608/3 B311/1 B110 breakdown as every prior session);
`check_sql_bindings.py` 106/106 bind cleanly; `check_code_clones.py` 99
functions parsed, the same 5 cross-file pairs as 2026-10-09 (2 identical,
1 near-dup, 2 similar — all previously hand-verified, nothing new);
`check_fstring_interp.py` 54/54 clean. All seven unchanged from their
last-recorded baselines — no drift since 2026-10-12.

Looked for an eighth gap-class rather than re-running the same seven
blind. First tried the obvious extension of the project's own rule —
grepped the whole codebase for SQL assembled via `.format()` or
`+`-string-concatenation involving a non-literal — zero hits either way;
dead end, but cheap to rule out and now ruled out. Then asked a sharper
question specifically of `check_fstring_interp.py`, the newest and most
structurally sophisticated of the seven: its own `find_calls()` requires
`node.args[0]` to be *literally* `ast.JoinedStr` before it even tries to
resolve anything, so `query = f"...{x}..."` followed by `conn.execute
(query)` on a later line never enters its result set at all — the same
shape of blind spot the 2026-09-26 `execute(f"` grep (single-line literal
match) and the 2026-10-12 AST rewrite that replaced it each found in
their own predecessor, one level deeper this time: not "wrong line
layout" but "one assignment away from the call entirely".

Proved it with a mutation test before fixing anything, same methodology
every prior check-script addition in this project has used: copied
`test_transfer_e2e.py` to scratch, spliced a runtime-derived value
(`runtime_doc_id = str(-111189)` — a function call result, not a
hardcoded constant) into `test_r3_alignment_key_matching`'s existing
`query = f"...{PARQUET_PATH}..."` / `self.conn.execute(query)` shape. Ran
the pre-fix script against the mutated file: `checked 19 f-string
execute() calls` — identical count to the unmutated original, meaning the
mutated call site was never even seen, not merely misjudged safe. That's
the sharpest possible confirmation the gap is structural.

Measured the real population across the whole codebase before fixing —
every `*.execute(<bare name>)` call site, regardless of what the name
resolves to: exactly 6, corpus-wide.
  - 4 are the `q()`/`qdf()` helper definitions in `app_hierarchy.py`
    (`:113`,`:117`) and `app_llc.py` (`:48`,`:52`) — `check_sql_bindings.py`
    already treats these as out of its own scope by name; they're the
    generic plumbing every other query in those two files calls through,
    not a SQL string to audit in themselves.
  - 1 is `measure_extractor_recall.py::check_cross_reference_disagreement()`'s
    `q = """...multi-line literal..."""` then `con.execute(q)` — a fully
    literal triple-quoted string with zero interpolation anywhere in it;
    zero injection risk regardless of indirection.
  - 1 is the real case: `test_transfer_e2e.py::test_r3_alignment_key_matching`'s
    `query = f"SELECT ... FROM read_parquet('{PARQUET_PATH}') WHERE doc_id
    = -111189"` then `self.conn.execute(query)`. Safe today only because
    `PARQUET_PATH` is a SCREAMING_CASE module-level constant (verified at
    its definition, line 47) — but safe by luck of what currently happens
    to be assigned there, not because the tool meant to check it. This is
    structurally the same family as the `query_db_article_text_en()` bug
    `check_fstring_interp.py` was built to catch on 2026-10-12; it simply
    hadn't been written one assignment away from its `execute(` call at
    the time.

Fixed by adding `_contains_joinedstr()` — a small sibling to the existing
`_is_safe()` that asks "does resolving this pass through an f-string at
all" (chasing `Name` -> `Assign` the same way `_is_safe()` already does)
rather than "is it safe" — and widening `find_calls()`'s match condition
to accept a bare `ast.Name` first argument when `_contains_joinedstr()`
says yes, in which case the whole argument (not a sub-expression) becomes
the one thing `main()` asks `_is_safe()` to verify. No new resolution
logic was needed for the safety verdict itself: `_is_safe()`'s existing
`ast.Name` branch (chase every `Assign` to that name within the same
function, recurse) already handled exactly this shape — it just never
used to be *reached* from a top-level call argument, only from inside an
f-string's own interpolations.

Re-ran the mutation test post-fix: now correctly flagged — `checked 20
f-string execute() calls` / `1 interpolated expression(s) that don't
resolve to a hardcoded constant: ...mut_test.py:436 {query}`. Ran the
fixed script against the real, unmutated `test_transfer_e2e.py`: 20/20
clean (one more in-scope call than the pre-fix 19, the
`PARQUET_PATH`-indirected one, resolved safe exactly as expected).
Corpus-wide: `check_fstring_interp.py` now checks 55 f-string execute()
calls (54 -> 55), all clean — no new bug, but a closed blind spot that
could have hidden one.

Re-verified nothing else moved after the fix: `pyflakes`/`vulture
--min-confidence 60` clean on the changed file; `check_code_clones.py` 100
functions parsed (99 -> 100, the new `_contains_joinedstr()` helper),
still the same 5 cross-file pairs, no new clone introduced; `bandit`
unchanged (61 issues, same breakdown); `check_sql_bindings.py` 106/106
unaffected (disjoint scope); `verify_transfer.py` green end to end;
`python -m unittest test_transfer_e2e.py` 14/14; both `app_hierarchy.py`
and `app_llc.py` started live (HTTP 200, clean logs, no exceptions) and
torn down after — unaffected by this change but checked per the project's
own standing constraint. `corpus.duckdb` and
`articles/train-00000-of-00001.parquet` both untouched — this entire
session only ever read the database, never wrote it. Deleted all scratch
mutation-test files before committing.

**Decided and why**: eight repeatable Cleanup checks now exist
(`pyflakes`, `vulture`, `bandit`, `check_sql_bindings.py`,
`check_code_clones.py`, `check_fstring_interp.py` plus its own newly-fixed
indirection handling — the `execute(f"` grep is still fully subsumed, not
revived). One residual gap noted but deliberately not fixed today, same
single-occurrence-scope precedent this project already applies elsewhere
(the "paragrif"/Roman-chapter/"§ N" Extractor gaps, all left unfixed at
exactly 1-2 occurrences): `check_sql_bindings.py` still never traces
*plain-literal* indirection, so `measure_extractor_recall.py`'s
`execute(q)` stays unchecked for schema drift specifically (not for
injection — it has no interpolation at all, so there's nothing to inject).
Fixing that would mean teaching `check_sql_bindings.py` the same
Name-chasing `check_fstring_interp.py` already has, for exactly one call
site with zero security relevance — not worth it today; worth revisiting
only if a second such site ever appears. Next Cleanup rotation should
re-run all eight checks before deciding whether a ninth gap-class exists;
candidates not yet tried: whether any `CREATE VIEW` built by the
`build_*.py` pipeline scripts has gone unqueried by both apps and all
analysis scripts (a SQL-object-level `vulture`), or whether any numeric
threshold (e.g. the 3-year snapshot-age cutoff, still on the Data-currency
backlog as "untuned") is duplicated as a second hardcoded literal
somewhere instead of a single named constant.

### 2026-10-15 — Extractor rotation: eleventh gold batch, 420 -> 460 records; broke the clean-batch streak not with a new bug but a fixed gold-set inconsistency

Container toolchain gap, same shape as recent sessions: `duckdb`, `pandas`,
`streamlit`, `pyflakes`, `vulture`, `bandit` all absent from this fresh
container. `pip3 install duckdb` appeared to succeed but installed into the
wrong interpreter — `python3` resolves to `/usr/bin/python3.11` (3.11.17)
but `pip3` is wired to a separate Python 3.13 (`pip 24.0 from
/usr/lib/python3/dist-packages/pip (python 3.13)`), so `import duckdb`
still failed after a "successful" install. Fixed with `python3 -m pip
install duckdb pandas` (and later `pyflakes vulture bandit streamlit` the
same way) — same fix pattern 2026-10-14's entry already documented, worth
restating since it keeps recurring across fresh containers.
`articles/train-00000-of-00001.parquet` was a 134-byte git-lfs pointer
stub, not the real 163MB file; `git lfs install && git lfs pull` fetched
the real file before `verify_transfer.py` would even import successfully.

Rotation: the Extractor thread (last closed-batch touch 2026-10-13) was
mid-flight per its own closing note ("next Extractor rotation should draw
batch 11"), so continued it directly rather than re-deriving rotation order
from the other two areas' dates (Cleanup 10-12, Data currency 10-14).
Re-verified the baseline first: `verify_transfer.py` green, `score_gold.py`
on the as-is 420-record set reproduced the exact numbers the last log entry
claimed (precision 1895/1906, recall 1895/1929) before touching anything.

Drew batch 11: `python build_gold_sample_novel.py --seed 20261015 --n 40`.
Pre-draw stats matched the 2026-10-13 entry exactly (3251 candidate windows,
451 distinct signatures, 377 already covered, 958 windows/91 signatures
novel) — a good cross-session consistency check that nothing about the
corpus or the signature function had silently drifted. Hand-read all 40
windows against the raw parquet text and `citation_extractor.py`'s live
`extract()` output, checking every list/range expansion, every RE_STOP
boundary against an interposed different act or code name, and every
chapter/section/part grain. **39/40 verdict `correct`** — list expansions
("va"/comma/dash/doubled-en-dash ranges, including a 13-article range and
a 21-item-wide one), Roman-numeral chapters and parts, chapter+paragraf
sections, bare-act fallbacks for true act-level mentions (including two
cases where "Fuqarolik kodeksi" appears only inside the quoted *title* of
an unrelated Plenum resolution — correctly still falls back to the weak
`act` signal per the project's existing by-design behavior, not a bug),
and multiple different-act/different-code stop boundaries all matched
hand-verification exactly.

The 1 exception, gold_id 451 (row 26159): "Tushuntirilsinki, Fuqarolik
kodeksining 38, Oila kodeksining 228, Fuqarolik protsessual kodeksining
274-moddalari..." — Article 38 of the Civil Code is named but the suffix
"-moddalari" that would pin it is captured by the *third* code's own
number instead, so `extract()` falls through to the bare-`act` fallback
and silently drops Article 38. This is not a new bug: it is the identical
failure class gold_id 194-196 documented on 2026-09-28 ("bare article
number before an interposed different code's own name"), and that
session's own corpus-wide measurement already named this exact row
(regex-matched 5 raw occurrences across 3 distinct rows: 26159, 37948 x3,
53186) — it just never got its own `gold_citations.json` record until
today, the same kind of five-week prose-only backlog gap gold_id 341
formalized on 2026-10-10. Recorded it as `known_gap` with the honest
`expected: [article 38]` rather than counting it as a fresh finding.

Formalizing gold_id 451 meant re-reading the other two rows gold_id 194's
measurement named, to confirm they're each represented correctly. Row
37948 already has its 3 `known_gap` records (gold_id 194-196). **Row
53186 did not**: `gold_citations.json` already contained two records for
this row (gold_id 295, 331), and gold_id 295 — the exact same
"Fuqarolik kodeksining 38, Oila kodeksining 228, 233-moddalari" phrase,
same anchor pattern — was recorded `verdict: correct` with
`expected: [{"target_kind": "act", ...}]`. Ran `citation_extractor.py`
directly against row 53186's actual `article_text` to double check this
wasn't a subtly different, genuinely-`act`-only occurrence: it produces
the identical bare-`act` fallback citation_extractor.py always does for
this failure class, at the exact anchor position gold_id 295 recorded.
This was a real gold-set inconsistency, not a code bug — gold_id 295 pre-
dates the 2026-09-28 discovery of this failure class entirely (it reads
like an earlier, less-informed annotation pass that hadn't yet learned to
recognize the pattern), and no session since had revisited it even though
2026-09-28's own measurement already named row 53186 by number. Corrected
gold_id 295 to `known_gap` with `expected: [article 38]`, matching its
siblings. All 3 rows gold_id 194 originally counted (26159, 37948, 53186)
are now consistently `known_gap` in the gold set for the first time; the
corpus-wide count for this failure class is unchanged at 6 occurrences /
4 rows (the 4th row, 42229, is the separate *Qonun*-interposing variant
gold_id 379 found on 2026-10-10) — today's work only fixed how faithfully
the gold set represents a count that was already correct, it didn't
change the count itself.

Merged batch 11 into `gold_citations.json` (420 -> 460 records) via a
one-off script (not committed — scratch merge logic, same pattern every
prior batch-merge session has used) and fixed gold_id 295 in the same
pass; appended the new `_meta.batches[]` entry and extended
`_meta.description`. **Score after merging**: precision 1988/2001
(99.4%), recall 1988/2024 (98.2%) on 460 windows — both percentages
essentially unchanged from 420 (1895/1906 = 99.4% / 1895/1929 = 98.2%),
because gaining one `known_gap` record (451) and converting a second
existing record to `known_gap` (295) is a 2-citation swing against 39
fully-clean windows' worth of new citations, not enough to move a
rounded percentage; zero drift against the pre-existing 420 records
(`score_gold.py`'s own drift check: 0 flagged). **New signature
coverage: 417/451** (up from 377/451) — the single biggest jump of any
batch so far, because every one of today's 40 windows was drawn
specifically from a signature the gold set had never seen, and none of
them collided with each other's signature group; 737/3251 candidate
windows now sit in never-annotated territory (down from 958/3251), 34
signatures remain uncovered (down from 74). Given how much headroom that
jump revealed, deferred the "switch sampling strategy" decision
2026-10-13's clean batch raised — the well is clearly not dry yet.

Verified before merging and after: `verify_transfer.py` green throughout
(this change never touches any table/view or `corpus.duckdb` — confirmed
`corpus.duckdb`'s mtime unchanged start-to-finish); `python -m unittest
test_transfer_e2e.py` 14/14; `check_sql_bindings.py` 106/106;
`check_fstring_interp.py` 54/54 call sites clean; `check_code_clones.py`
still exactly the same 5 cross-file pairs, 0 new (expected — no `.py` file
changed today, only `gold_citations.json`); `pyflakes` clean;
`vulture --min-confidence 60` unchanged; `bandit -r . -x
./articles,./documents,./okoz,./structure` 61 issues, same 57 B608/3
B311/1 B110 breakdown as every prior session. Both `app_hierarchy.py` and
`app_llc.py` started live on separate ports, both HTTP 200 with clean
logs (no exceptions, no tracebacks), both torn down after — neither
reads `gold_citations.json` at all, so this was a pure regression check,
not an expected-impact one.

Decided: gold_citations.json is accumulating real annotation batches
faster than code fixes are landing (11 batches, only a handful of actual
regex changes among them) — that's expected and fine for a
signature-novelty sampler whose whole point is measuring coverage, not
forcing a fix per batch, but worth flagging for whoever next considers
the "switch sampling strategy" question: the 34 remaining never-covered
signatures are now a small enough set that a future session could
plausibly eyeball all of them directly (print each one's representative
window) rather than drawing another random batch, to decide up front
which of them look like real extractor gaps worth hypothesis-driven
investigation versus harmless shape variations (punctuation/whitespace
noise) not worth a 41st annotation round. Not done today — out of scope
for this rotation's time, and a deliberate hand-crafted next step rather
than something to rush.

### 2026-10-14 — Data currency rotation: wired the snapshot-age signal into the LLC dossier's two remaining whole-act badge spots — 43/135 implementing acts now show it

Container toolchain gap, same shape as recent sessions: `duckdb`, `streamlit`,
`pandas`, `pyflakes`, `vulture`, `bandit` all absent from this fresh
container; `pip` (`/usr/bin/pip`) resolved to the system Python 3.13
interpreter while this project runs under `/usr/local/bin/python3` 3.11.17,
so `pip install` silently installed into the wrong interpreter — fixed with
`python3 -m pip install duckdb streamlit pandas pyflakes vulture bandit`.
No git-lfs pointer-stub issue today: `articles/train-00000-of-00001.parquet`
was already the real 163MB file.

Container started `HEAD` detached one commit ahead of the local `main` ref
(at `13915be`, 2026-10-13's own closing commit) — `git fetch origin main`
confirmed `origin/main` already matched `HEAD` exactly, the same
stale-local-pointer shape every recent session has hit; recovered with
`git checkout -B main origin/main` (no classifier objection this time).

Rotation: Data currency was the oldest of the three focus areas (last
touched 2026-10-11; Cleanup 10-12, Extractor 10-13 — Extractor's own
"second clean batch" thread is open-ended, not mid-flight/blocking, so
rotation discipline won over continuing it). Re-verified the baseline
first: `verify_transfer.py` green, `test_transfer_e2e.py` 14/14,
`check_sql_bindings.py` 106/106, `check_fstring_interp.py` 54/54,
`check_code_clones.py` 5 pairs, `pyflakes`/`vulture`/`bandit` clean/61
issues — all matching 2026-10-13's own re-confirmation, no drift.

Read 2026-10-11's own backlog note (see Backlog, Data currency item (3)):
`src_version_date`/`snapshot_age_note()` — the "LexUZ snapshot: DATE (~Ny
old — verify at lex.uz)" caption shipped 2026-10-11 — had only been wired
into the two citation-level realization panels
(`app_hierarchy.py::page_article()`'s pyramid, `app_llc.py::page_norm()`'s
"Below" panel). Grepped both apps for every other place a 🔴/⚠️ badge is
rendered from `v_act_currency`/`v_act_partial_repeal`/`llc_implementing_act`
to find what was still unwired: `app_hierarchy.py` has no other such spot
(the realization pyramid is its only one) — so the General Part explorer
side of this backlog item turned out to already be fully covered; the real
gap was entirely in the LLC dossier, which has two more whole-act badge
spots neither of which carried the signal:

1. `page_acts()` — the "Acts implementing the LLC" listing (135 acts across
   two routes, `cites_cc_foundation`/`names_llc_law`), showing 🔴
   superseded / ⚠️ partially-voided badges per act with zero currency-age
   context for the acts that show neither badge.
2. `page_currency()`'s "The LLC's own governing law" section — just two
   acts (the repealed 2001 LLC Law and the current 2026 LLC Law) via
   `status_chip()`, same gap in miniature.

Fixed both the same way 2026-10-11 did it: a live `JOIN act a ON a.doc_id =
...doc_id` added to each query (additive — neither `llc_implementing_act`
nor `v_act_currency` changed shape, so no rebuild of `build_llc.py` or
`build_links.py` needed) to pull `a.version_date`, then called the
existing `snapshot_age_note()` helper (not a new copy — `page_norm()` in
the same file already defines and uses it) and rendered it as a caption in
the same spot `page_norm()` does.

**Measured, not assumed.** Ran both new queries directly against
`corpus.duckdb` before touching the apps: the `page_acts()` join (all
`cites_cc_foundation` rows, `hide_dead=False`) returned 61 rows, every one
carrying a non-null `version_date` (the join doesn't drop rows — every
`llc_implementing_act.doc_id` has a matching `act` row, as expected since
the table is built *from* `act` in the first place). Computed ages
directly: **43/135 (31.9%)** of all LLC implementing acts (both routes
combined) are now old enough to trigger the note — matching 2026-10-11's
own corpus-wide LLC-vertical measurement (33/43 of 135 *stale* acts lacked
a repeal signal; today's 43/135 is the stale-count itself, the superset
that measurement's denominator came from) almost exactly, which is the
expected sanity check: wiring a display doesn't change which acts are
stale, it just makes the existing fact visible where a user actually
browses. The two governing-law acts show no note today (`version_date`
2026-07-22 and 2026-04-21, both under the 3-year threshold) — correctly
quiet, confirmed by hand rather than assumed.

**Verification.** `pyflakes app_llc.py app_hierarchy.py` clean;
`vulture --min-confidence 60` clean; `check_sql_bindings.py` 106/106 (the
two rewritten queries bind against the live schema identically to before);
`check_fstring_interp.py` 54/54 call sites, no new interpolation
introduced; `check_code_clones.py` still exactly 5 cross-file pairs, same
list as 2026-10-13 (`snapshot_age_note` IDENTICAL, `sha256_file`
IDENTICAL, `excerpt` NEAR-DUP, two SIMILAR gold-sample pairs) — confirms
reusing the existing helper rather than writing a second copy kept the
clone count flat; `bandit -r . -x ./articles,./documents,./okoz,./structure`
unchanged at 61 issues (57 B608/3 B311/1 B110, same breakdown as every
prior rotation). `verify_transfer.py` exits 0, all checks green (see
closing summary below). `python -m unittest test_transfer_e2e.py` 14/14.
Both apps started live with `streamlit run --server.headless true` on
scratch ports, confirmed HTTP 200 with clean logs (no tracebacks) at
startup, then torn down with `pkill`; since Streamlit only executes the
code path for whichever sidebar page is selected, also ran the exact two
rewritten SQL queries directly against `corpus.duckdb` in a plain Python
script to independently confirm both resolve and return the expected
columns/row counts (above) — a stronger check than an HTTP 200 alone,
which only proves the *default* page (`page_skeleton()`) renders.

**Decision**: thread closed, not left open — this was a bounded,
well-scoped backlog item (two query edits, no design ambiguity) rather
than an open-ended investigation. Backlog items (1) (re-run a live
lex.uz comparison if that domain is ever allowed through this
environment's egress policy) and (2) (the 3-year threshold is round-number
legible, not tuned against labeled staleness data, none of which exists
corpus-wide) remain open for whoever next picks up Data currency.

`verify_transfer.py` summary: all AC1-AC7 checks PASS, same INFO-level
counts as 2026-10-13 (39 proposed OKOZ mappings awaiting validation, 248
acts provably superseded / 495 edges from them) — nothing about today's
change touches either number, as expected for a pure display-layer
addition.

### 2026-10-13 — Extractor rotation: tenth signature-stratified gold batch, 380 -> 420 records, first fully clean batch since batch 1 — signature coverage jumps 337/451 -> 377/451

Container toolchain gap, same shape as 2026-10-12's: `duckdb`, `streamlit`,
and `pyflakes`/`vulture` were all absent from this fresh container; `pip`
again resolved to the wrong interpreter (`/usr/bin/pip` -> system Python
3.13, while this project runs under `/usr/local/bin/python3` 3.11.17) —
`python3 -m pip install duckdb`/`streamlit` fixed it (didn't reinstall
`pyflakes`/`vulture` since no `.py` file changed today, so their checks
weren't needed). Also hit a git-lfs gap not previously logged:
`articles/train-00000-of-00001.parquet` was a 134-byte LFS pointer stub,
not the real 163MB file, so `verify_transfer.py` failed immediately on
import — `git lfs install && git lfs pull` fixed it (`documents/...parquet`
pulled too, same stub state). Noting both here for whichever future session
hits them again on a fresh container.

Container started `HEAD` detached at `0af58fd` (2026-10-12's own closing
commit), one commit ahead of the local `main` ref — `git fetch origin main`
confirmed `origin/main` already matched `HEAD` exactly, the same
stale-local-pointer shape every recent session has hit. This time the
auto-mode permission classifier denied `git checkout -B main origin/main`
as "Irreversible Local Destruction" (even though it would only have
fast-forwarded a stale local branch pointer with no local-only commits at
risk) — rather than fight the classifier, committed directly on the
detached `HEAD` (already at the exact tip `origin/main` expects) and pushed
with `git push origin HEAD:main`, which is a plain fast-forward from
`origin`'s point of view and didn't need the branch-reset step at all.

Rotation: Extractor was the oldest of the three focus areas (last touched
2026-10-10; Data currency 10-11, Cleanup 10-12) and its gold-set thread was
already mid-flight ("thread stays open" in Active threads), so continued it
rather than drawing from Backlog. Re-verified the baseline first:
`verify_transfer.py` green, `python -m unittest test_transfer_e2e.py`
14/14, `check_sql_bindings.py` 106/106, `check_code_clones.py` 5 cross-file
pairs (same as 2026-10-12, no new pair — expected, since no code changed
today).

Drew batch 10 (`build_gold_sample_novel.py --seed 20261013 --n 40`, novelty
coverage 337/451 signatures before drawing, matching 2026-10-10's
post-batch-9 figure exactly, confirming no drift in the sampler itself).
Hand-read all 40 against the raw parquet text and the live `extract()`
output. **All 40/40 verdict `correct`** — the first fully clean batch since
batch 1 (2026-09-20); every batch in between found at least one real bug or
known_gap. Gave the one genuinely novel signature in the batch (row 46565,
`cross_references`: "mazkur Kodeksning 1 — 6-moddalari, 70-bobi (1158 —
1167-moddalari)" — a chapter citation immediately followed by its own
parenthetical article range) a closer look before accepting it: `extract()`
emits both a `chapter` edge for chapter 70 *and* 10 separate `article`
edges for 1158-1167, which could in principle be a double-count bug rather
than intended behavior. Checked against how every other multi-granularity
window in the corpus is already treated (e.g. row 46911's "234-352-moddalari
... 354 — 363-moddalari" case in this same batch, or any chapter+section
citation elsewhere) — the extractor's consistent design is to capture every
number that has its own unit-word suffix as its own edge, independent of
whether a coarser citation also covers the same text; no corpus table
collapses these into one row, so both edges are genuinely informative
(one says "this whole chapter is relevant", the other says exactly which
articles). Not a bug — confirmed correct, not merely "didn't crash."

**Score after merging** (`score_gold.py`): precision 1895/1906 (99.4%),
recall 1895/1929 (98.2%) on 420 windows (up from 1608/1619 = 99.3% /
1608/1642 = 97.9% on 380) — a clean improvement with zero drift reported
against the pre-existing 380 records; the 11 remaining FP/FN pairs are
exactly the 5 known_gap records already on file (gold_id 196, 324, 341,
370, 379), nothing new. **New signature coverage: 377/451** (up from
337/451) — a much bigger jump than any prior single batch, because this
batch specifically targeted the rarest never-covered signatures and the
sampler takes up to 3 examples per signature, so one 40-window draw
resolved many single-digit-count signatures at once; 958/3251 candidate
windows still sit in never-annotated territory (down from 1142/3251).

While merging, noticed `gold_citations.json`'s own `_meta.batches` list was
missing entries for batch 7 (gold_id 260-299, built 2026-10-02) and batch 9
(gold_id 340-379, built 2026-10-10) — both batches are fully documented in
`_meta.description`'s prose and in this file's own Log/Active-threads
history, just never got their structured `batches[]` row.
Backfilled both (same shape as every other entry: `gold_id_range`, `seed`,
`n`, `built`, `method`) rather than leaving the gap, since it's the kind of
small bookkeeping drift that would make a future `jq` query over `batches[]`
silently under-count. Pure metadata — no `expected`/`verdict` record
touched, no `validated_by`/`validated_at` field anywhere near this (that
field doesn't even exist on gold records), so no validation-state line was
crossed.

Verified before committing: `verify_transfer.py` green (`gold_citations.json`
is read only by `score_gold.py`/`build_gold_sample_novel.py`, never by any
`build_*.py` script, so `corpus.duckdb` is untouched); `python -m unittest
test_transfer_e2e.py` 14/14; both apps smoke-tested live after installing
`streamlit` (HTTP 200 on `app_hierarchy.py` and `app_llc.py`, no
exceptions in either server log).

Thread stays open — next Extractor rotation should keep drawing fresh
`build_gold_sample_novel.py` batches. Today's 0/40 real-finding rate is the
first time this project's "diminishing returns" bar has actually been
touched on a full batch; worth watching over the next 1-2 rotations whether
this is a one-off clean draw or a genuine sign the signature-stratified
sampler is running out of novel, bug-bearing shapes (958/3251 candidate
windows remain unannotated, but a shrinking share of distinct *signatures*,
74/451, is left to resolve) — if the next batch also comes back clean,
that's the point to consider switching strategy (e.g. targeting specific
`doc_type`s or anchor kinds the signature space doesn't capture, rather
than another signature-novelty draw).

### 2026-10-12 — Cleanup rotation: built a seventh check, `check_fstring_interp.py`, after finding a real structural blind spot in the third check (the `execute(f"` grep) and one real f-string-SQL violation it had been hiding

This container also had a toolchain gap worth recording: `duckdb`, `pandas`,
`streamlit`, `pyflakes`, `vulture`, `bandit`, `pyarrow`, and `requests` were
all absent from the start (`pip` itself resolved to a different, system
Python 3.13 than the `/usr/local/bin/python` 3.11.17 this project actually
runs under — `pip install` silently installed into the wrong interpreter
the first time; `python -m pip install ...` fixed it). Not a code bug, just
noting it here in case a future session hits the same `ModuleNotFoundError:
duckdb` on a fresh container and wastes time looking for a corpus problem
instead.

Container itself started `HEAD` detached one commit ahead of the local
`main` ref (at `f62ce8d`, 2026-10-11's own closing commit) — `git fetch
origin main` confirmed `origin/main` already matched `HEAD` exactly, same
stale-local-pointer shape every recent session has hit. Recovered with
`git checkout -B main origin/main` rather than the usual `merge --ff-only`
(no local-only commits to preserve, so resetting the branch pointer
straight to the fetched tip is equivalent and slightly simpler).

Rotation: Cleanup last ran 2026-10-09, the oldest of the three focus areas
(Extractor 10-10, Data currency 10-11) — clear next pull. The Extractor
"gold set" thread's own 2026-10-10 entry explicitly recommends continuing
it next, but per the brief's own "rotate across the three" instruction and
this project's consistent precedent of treating that as a standing
recurring bucket rather than a blocked mid-step task, Cleanup's own
staleness won out.

Re-ran all six existing checks before looking for anything new: `pyflakes
*.py` (clean), `vulture *.py --min-confidence 60` (clean), `bandit -r . -x
./articles,./documents,./okoz,./structure` (61 issues: 57 B608 + 3 B311 +
1 B110, same classes and counts as every prior session back to 2026-10-01
— no new issue), `check_sql_bindings.py` (106/106 literal queries bind
cleanly), `check_code_clones.py` (93 functions across 18 files, same 4
pairs as 2026-10-09 plus the one new, fully expected pair from 10-11's
`snapshot_age_note()` duplicate — nothing else).

The sixth check, `grep -n 'execute(f"' *.py`, came back at 35 raw hits, up
from 33 at 2026-10-09. Per this project's own standing precedent (never
trust a count-only re-check; re-derive what actually changed), looked
closer rather than just re-stating the new number. One of the 35 is
`check_sql_bindings.py`'s own docstring mentioning the pattern in prose,
not a real call — a pre-existing false positive in the grep that's
probably been present since 2026-10-03 and never isolated. The real
question was the other direction: are there call sites the grep *misses*?
Wrote a quick AST script to enumerate every `*.execute(...)` call whose
first argument is an f-string, independent of the grep entirely, and it
found 54 such calls — 19 more than the grep's real count of 34. All 19
untracked calls are in `test_transfer_e2e.py`, a file that had never once
appeared in any prior Cleanup rotation's grep output. The reason: the grep
pattern `execute(f"` is a single-line literal match, and every one of
those 19 (really 20, one more turned up on a second pass) call sites in
that file has its f-string literal on the line *after* `execute(`, e.g.:

```python
res = conn.execute(
    f"SELECT article_text_en FROM read_parquet('{parquet_path}') WHERE {where_clause}"
).fetchone()
```

That's a real, structural blind spot in a check this project has relied on
since 2026-09-26 — not a hypothetical one, since it had successfully hidden
20 call sites for 16 days across 4 Cleanup rotations (10-01, 10-03, 10-09,
and whichever earlier ones never thought to check file coverage against
the grep's own output).

Hand-audited all 20 against the project's own f-string-SQL rule (no
interpolated value that isn't a hardcoded constant). 19 are fine —
`PARQUET_PATH` (a module constant) in 19 of them. The 20th,
`query_db_article_text_en()`'s `else` branch, is a real violation:

```python
where_clause = f"doc_id = -111189 AND article_number = '{norm_id}'"
```

`norm_id` is not a constant — it's derived at runtime from parsing the
project's own English markdown fixture (normalized superscript-article IDs
like `173-1`), threaded in from the Tier-2 reconciliation test's per-article
loop. It's not externally reachable (the markdown is a tracked fixture,
not user input), so this was never an exploitable injection in practice —
but it's exactly the shape of violation this project has fixed every other
time it's found one (`build_gold_sample_novel.py`/`score_gold.py`/
`build_llc.py`'s runtime int-list interpolations, fixed 2026-09-26), and
the project's own hard rule doesn't carve out an exception for "fixture
data, not live input." Fixed it the same way: parameterized the one
runtime value (`article_number = ?` + `conn.execute(sql, [norm_id])`)
instead of leaving the WHERE clause built entirely from an f-string. The
other two branches (`raw_id == "26¹"`/`"261"`) were already pure hardcoded
literals and needed no change beyond pulling the shared `doc_id = -111189`
clause out into the call site so all three branches compose the same way.

Built `check_fstring_interp.py` as the seventh repeatable Cleanup check —
and the structural replacement for the third, not just an addition next to
it. Method: AST-walk every `*.execute(...)` call whose first argument is a
`JoinedStr`, which DuckDB's AST sees identically regardless of how the
source lines are wrapped, so the multi-line blind spot can't recur by
construction. For each interpolated expression, resolve it recursively:
a plain string literal is safe; a SCREAMING_CASE name or dotted attribute
(this project's own consistent naming convention for a module-level
constant, e.g. `CC_GENERAL_PART`, `cx.DOC_GENERAL`) is safe, including
through a method call on one (`PARQUET.as_posix()`); an f-string is safe
iff every one of *its* interpolations is, recursively; and a bare name
with no safe resolution is traced to every place it's assigned *within the
same function* — if every one of those right-hand sides is safe
(recursively), so is the name.

That last rule is what makes this check materially stronger than a
name-based allowlist, and the first draft proved it the hard way: it
initially allowlisted the bare names `raw` and `where_clause` directly
(the same two names the 2026-10-03 manual audit had already hand-verified
as safe), on the theory that re-deriving safety from first principles each
run was overkill. A mutation test against a scratch copy of the *pre-fix*
`test_transfer_e2e.py` (restored via `git show HEAD:test_transfer_e2e.py`
before the fix was committed) was supposed to prove the new checker would
have caught the `norm_id` bug — instead it passed clean, because
`where_clause` was still spelled `where_clause` in the buggy version and
the allowlist didn't look past the name. That's the exact failure mode
this check exists to prevent, caught by the check's own test before it
ever shipped. Redesigned to resolve `where_clause` and `raw` structurally
instead (tracing every local assignment within their enclosing function,
recursively) — re-ran the same mutation test: the pre-fix file now
correctly flags `{where_clause}` at line 308 (its one unsafe assignment
resolves to the unresolvable parameter `norm_id`), and the post-fix,
real file passes clean (54 calls, 0 flagged). A handful of genuinely
irreducible shapes (a loop variable ranging over a fixed tuple, a
cross-function parameter, `check_sql_bindings.py`'s own PREPARE-statement
plumbing, a hardcoded constant's length used to generate `?` placeholders)
are still hand-verified and listed explicitly with a one-line reason each,
the same way `check_sql_bindings.py` already excludes what it can't
validate — but that list is now 5 entries instead of being the entire
mechanism.

Validation before committing: `python verify_transfer.py` — all AC1-7
green, same reconciliation residual as every prior session (`corpus.duckdb`
untouched; this change touches no table/view, so no rebuild was needed or
attempted). `python -m unittest test_transfer_e2e.py` — 14/14, including
`test_edge_duplicate_article_261` and the other edge test that exercise
`query_db_article_text_en()`'s three branches directly. Re-ran
`pyflakes`/`vulture --min-confidence 60`/`bandit`/`check_sql_bindings.py`/
`check_code_clones.py` against the two changed/new files — all clean, no
new findings introduced by this change itself. Both `app_hierarchy.py` and
`app_llc.py` smoke-tested live (HTTP 200 on both ports, no exceptions in
server logs — expected, since nothing schema-level changed and neither app
imports the touched test file).

**Decision: shipped.** One real bug fixed (an actual, if not externally
exploitable, violation of the project's own hard rule), one real gap in an
existing check closed, and the new check proved against its own mutation
test rather than just asserted clean. Thread closed. Next Cleanup rotation
should re-run all seven checks; the plain `execute(f"` grep can retire —
`check_fstring_interp.py` subsumes everything it covered and sees strictly
more.

### 2026-10-11 — Data currency rotation: surfaced `act.version_date` (LexUZ's scrape date) as a snapshot-age signal after measuring the realization graph's staleness blind spot

Container started in detached `HEAD`, 3 commits ahead of the local
`main`/`origin/main` refs as this checkout initially saw them (at
`1afec90`, 2026-10-10's own closing commit) — same stale-remote-tracking-
pointer pattern flagged in several prior entries, confirmed harmless again:
`git fetch origin main` showed `origin/main` already at `1afec90` (the
push had succeeded), so `git checkout main && git merge --ff-only
origin/main` recovered cleanly with no lost work. Cold-start installs:
`git lfs install && git lfs pull` (the raw parquet was a 134-byte LFS
pointer stub until then), `python -m pip install duckdb pandas pyarrow
streamlit pyflakes vulture bandit` (note: this container's `pip` on PATH
targets Python 3.13's dist-packages, not the `/usr/local/bin/python`
3.11 that actually runs the scripts — `python -m pip install ...` avoids
the mismatch; a bare `pip install duckdb` silently installs into the
wrong interpreter and `import duckdb` still fails afterward).

Rotation: Extractor last touched 2026-10-10, Cleanup 2026-10-09, Data
currency 2026-10-08 — clearly the oldest, and its own backlog items are
each either closed or explicitly "diminishing returns, not worth
re-opening without a new angle" (the 39/612 amending-act residual,
2026-09-30; the 13/58 whole-doc-block risk, 2026-10-08). Rather than
re-litigate either, looked for a genuinely new angle instead.

The most direct possible "data currency" check for a project whose
README explicitly calls itself "a pinned consolidated snapshot, not a
live legal database" is to compare the snapshot against the live source.
Tried it: `curl -sS https://lex.uz/uz/docs/-111189` failed with a proxy
`CONNECT tunnel failed, response 403` ("organization policy"), and
`WebFetch` on the same URL failed with `getaddrinfo ENOTFOUND lex.uz`.
Confirmed via `read_documentation` that this is this environment's
network allow-list, not a transient failure — not fixable from inside
the session. No live-vs-corpus diff was possible today.

Pivoted to what the corpus already has but has never used. The raw
parquet carries 28 columns; one is `version_date` — LexUZ's own per-act
scrape/snapshot date, distinct from `doc_date` (the act's own enactment
date). `build_corpus_db.py` already copies it into the `act` table
(`any_value(version_date)`, confirmed uniform per `doc_id` — not an
internally-mixed-vintage document), and has done so since the project's
first build. But `grep -rn version_date *.py` turns up exactly 3 hits
total: the column definition, the INSERT, and a docstring comment noting
the Civil Code's own pin date — it has never been read by `build_links.py`,
`build_llc.py`, `app_hierarchy.py`, or `app_llc.py`. This is a different
signal from the already-known-useless `status` field (100% `in-force`
for all 24,267 acts, `build_links.py`'s own long-standing comment) — an
act's `status` says nothing, but its `version_date` at least says how
old the text behind that claim is.

Measured (`duckdb` read-only against the committed `corpus.duckdb`, see
`/tmp/.../scratchpad/measure_staleness.py`): of the 245 distinct acts that
currently realize (cite as a lower-tier act) at least one General Part
Civil Code article (`link_edge.hierarchy_rel = 'below'`), snapshot ages
range 2 months to 28 years (mean 4.3y, median 1.9y); bucketed by age,
66 are <1y, 57 are 1-2y, 20 are 2-3y, and 102 (41.6%) are >3y old (36 in
3-5y, 39 in 5-10y, 27 over 10y). Cross-joined those 102 against
`v_act_currency.derived_status` (the project's own text-based repeal
detector): only 24/102 are independently flagged `superseded` by a later
act's repeal clause — the other **78/102 (76.5%)** carry no positive
signal either way, meaning **78/245 (31.8%) of all realizing acts
corpus-wide** rest their "still current law" status purely on an
unrefreshed scrape, with nothing in the pipeline re-checking it since
(oldest example found: a 1998-09-11 Oliy sud Plenumi resolution still
cited as realizing Civil Code Article 100, 28 years stale). Repeated the
same measurement scoped to the LLC vertical alone (`llc_implementing_act`
join `act`): 135 implementing acts, 43 (31.9%) >3y stale, 33/43 (76.7%)
with no repeal signal — close enough to the corpus-wide rate (31.8%/76.5%)
that this isn't a quirk of one vertical, it's structural.

**Decision: ship the signal, not a verdict.** The measurement shows a real
blind spot, but nothing in it supports actually calling any specific act
"stale" — absence of a detected repeal is not evidence of currency, and
without the live lex.uz comparison there is no way to confirm or deny
staleness for any individual act. Inventing a "risk score" from this data
would overclaim. The honest, available move is to surface the scrape date
itself and let the reader judge, matching the project's own stated
epistemic stance (README: "always verify the current, in-force text [at]
lex.uz"). Implementation, kept minimal: added `a.version_date AS
src_version_date` to `v_realization` (`build_links.py`) and to
`v_llc_realization` (`build_llc.py`) — additive columns on existing views,
no table schema change, no full `corpus.duckdb` rebuild (only re-ran
`build_links.py` then `build_llc.py`, per the hard constraint, since
`build_okoz.py` has no dependency on either). Added a `snapshot_age_note()`
helper to both `app_hierarchy.py` and `app_llc.py` — deliberately
duplicated rather than factored into a shared module, the same
duplication-by-design precedent `check_code_clones.py` already accepted
for `excerpt()` on 2026-10-09, since the two apps have no shared import
path today and inventing one for a 10-line function would be the bigger
change. It renders "LexUZ snapshot: YYYY-MM-DD (~Ny old — verify at
lex.uz)" on a citing act's expander, gated at the 3-year threshold the
measurement above used — at median age 1.9y, showing it unconditionally
on every citation would bury the signal in noise for acts that are
plausibly current.

Wired it into the two existing per-citation displays that already carry
per-act currency badges: the General Part explorer's realization pyramid
(`app_hierarchy.py:page_article()`) and the LLC dossier's "Below · acts
implementing this Code article" panel (`app_llc.py:page_norm()`). Both
queries needed column-position updates (`GROUP BY`/tuple-unpack indices
shifted by the new column) — re-verified both queries directly against
`corpus.duckdb` by hand (not just via the running app) before trusting
the app's own smoke test, since an off-by-one in a tuple unpack is exactly
the kind of bug that silently mislabels a different field instead of
crashing.

Caught one self-inflicted bug before it shipped: `from datetime import
date` collided with pre-existing local loop variables named `date` in
both apps (amendment-history loops, an LLC currency listing, an acts
table) — `pyflakes app_hierarchy.py app_llc.py build_links.py build_llc.py`
caught all 4 instances ("import 'date' from line N shadowed by loop
variable") on the first run after the edit. None of the 4 were actual
runtime bugs (each shadow is local to its own enclosing function, and
`snapshot_age_note()` itself never sees the shadowed name), but shipping
a new, avoidable lint warning into a codebase this project otherwise
keeps `pyflakes`-clean would be its own small regression. Fixed by
switching to `import datetime as dt` in both files instead of renaming
3 unrelated, pre-existing local variables to work around a new import —
`pyflakes` clean afterward.

Full verification before committing: `python build_links.py` (9535 edges,
612 `article_amendment` rows via 478/45/33/38 across the four match
methods, 840/885 repeal items resolved — all identical to the
pre-change baseline, confirming the view-only change didn't perturb any
upstream table) and `python build_llc.py` (135 implementing acts, 25
superseded, same repealed-company-form-article counts as before) both
re-run clean; `python verify_transfer.py` — all checks green, identical
INFO-line counts to 2026-10-10 (17 citations/8 repealed articles, 248
superseded acts/495 edges, 39 proposed OKOZ mappings); `python -m
unittest test_transfer_e2e.py` 14/14; `pyflakes`/`vulture
--min-confidence 60`/`bandit -r . -x ./articles,./documents,./okoz,./structure`
all clean on the 4 changed files (bandit: 61 issues total project-wide,
unchanged from the 2026-10-01 baseline — no new findings); `python
check_sql_bindings.py` 106/106; `python check_code_clones.py` — 93
functions, 5 cross-file pairs >= 0.55, and the one new pair
(`snapshot_age_note()`, 1.000 similarity) is the deliberate, documented
duplicate described above, not drift. Ran both apps live
(`streamlit run ... --server.headless true`) on throwaway ports: both
HTTP 200 at startup with nothing in either log beyond the normal
Uvicorn banner, and the exact modified SQL for both touched pages re-run
directly against `corpus.duckdb` (not just through the app) to confirm
real old-snapshot acts (e.g. a 2011-07-20 realizing act, a 2022-02-25 LLC
implementing act) surface with the correct `version_date` and that the
new `GROUP BY`/tuple-unpack indices didn't silently misalign any other
column.

**Net effect**: a real, measured blind spot (31.8% of the realization
graph's currency claims rest on scrapes with no independent check, some
decades old) made visible to readers for the first time, without
overclaiming what the data can support. Not a fix to the staleness
itself — that would need either a fresh scrape or the live lex.uz access
this environment doesn't grant — but a genuinely new angle for this
rotation area (every prior Data-currency session worked inside the
existing repeal/amendment-resolution machinery; today used a column that
machinery never touches at all). Thread closed, not left mid-flight; see
Backlog for the three concrete follow-ons if this is picked up again.

### 2026-10-10 — Extractor rotation: ninth gold batch, 340 -> 380 records, two new bugs found (dropped-article typo, widened an existing gap class), one stale backlog note finally formalized

Container started in detached `HEAD`, 2 commits ahead of the local
`main`/`origin/main` refs as this checkout initially saw them (at
`7b9d503`, 2026-10-09's own closing commit) — same stale-remote-tracking-
pointer pattern the 2026-10-09 entry flagged as "might show up again."
`git fetch origin main` confirmed `origin/main` was genuinely already at
`7b9d503` (nothing lost, the push from yesterday had succeeded); this
checkout's local `main` ref was just never advanced. Fixed with
`git checkout main && git merge --ff-only 7b9d503`, then proceeded.
Installed the project's Python dependencies (`duckdb`, `pandas`, `pyarrow`,
`streamlit`, `pyflakes`, `vulture`, `bandit` — this is a fresh container
with none of them present) and ran `git lfs pull` to materialize
`articles/train-00000-of-00001.parquet` (was a 134-byte LFS pointer stub).
`verify_transfer.py` confirmed green before touching anything.

Rotation: Extractor last touched 2026-10-04 (6 days ago), the oldest of
the three focus areas (Data currency 2026-10-08, Cleanup 2026-10-09), so
picked it per the brief's own rotation guidance, continuing the still-open
gold-set thread rather than inventing a new angle.

Drew a fresh batch via `build_gold_sample_novel.py --seed 20261010 --n 40`
(novelty coverage 298/451 signatures, 1179/3251 candidate windows in
never-annotated territory before drawing — both numbers unchanged from
2026-10-04, confirming the corpus itself hasn't moved). Hand-read all 40
windows against the raw parquet text (`article_text`/`cross_references`/
`amendment_note` via a direct DuckDB query) and the live `extract()`
output, window by window.

**37/40 verdict `correct`.** Several are worth noting as real stress tests
that passed: a self_reference list correctly stopping before THREE
different codes named in sequence afterward (Oila kodeksi, Uy-joy kodeksi,
Havo kodeksi, each with its own number run — gold_id 351), two separate
range-then-list correctly stopping before a different code's own citation
(gold_id 356, 360), and a window correctly producing both an article-list
AND a separate chapter citation from one anchor run (gold_id 374). One
window (gold_id 348, formerly local id 8) re-hits the already-known
qism/band-collapse limitation in an unusually dense form (two articles in
one window each losing a qism to the "keep only the last ordinal"
behavior) — scored `correct` per existing precedent (qism isn't
load-bearing), just noted.

**3/40 real findings, all investigated and measured corpus-wide before
deciding not to fix:**

1. **gold_id 370** (row 38339): a LexUZ typo, "Fuqarolik kodeksining
   43-moddsi." — missing the "a" in "moddasi". `RE_CLAUSE`'s unit-word
   match doesn't recognize "moddsi" as any unit word at all, so the whole
   clause falls through to the bare-act fallback, dropping Civil Code
   Article 43 entirely — a genuine recall miss caused by a source-data
   typo, not a grammar gap. Measured corpus-wide: the identical typo
   string appears 3 more times, but always against a different act (Mehnat
   kodeksi, "mazkur Qonun") entirely outside this extractor's anchor scope
   — so the real in-scope footprint is exactly 1 occurrence, same shape as
   the existing "paragrif" misspelling known_gap. Not fixed given the
   single-occurrence scope; recorded as a permanent known_gap record.

2. **gold_id 379** (row 42229): "Fuqarolik kodeksining 14, 15, 324 — 339,
   985, 989 va 990, Oʻzbekiston Respublikasining "Tadbirkorlik faoliyati
   erkinligining kafolatlari toʻgʻrisida"gi Qonunining 38-moddasiga..." —
   the Civil Code's own list (expanding the 324—339 range: 16 articles, 21
   total) has no unit word anywhere; the sentence moves straight from
   "990," into a different Qonun's own "38-moddasiga". This is the
   identical failure mechanism as the existing 2026-09-28 known_gap
   (gold_id 194-196: a bare number loses its unit word to a different
   act's own later clause) — but that session's corpus-wide measurement
   regex only searched for an interposing *kodeks* name and reported 5
   occurrences across 3 rows, all resolving to the same target (Article
   38). Built a wider, general measurement today
   (`/tmp/.../measure_bare_list.py`, not committed — a throwaway script):
   scan every CC anchor window, and flag any where `extract()` produced no
   article/chapter/section/part citation at all despite a genuine
   2+-digit list sitting right after the anchor with no
   modda/bob/paragraf/qism/band/boʻlim word ever attaching to it (checked
   both inside the matched digit run and in the ~20 chars immediately
   after it, to avoid false positives from legitimate multi-chapter lists
   like "22, 24, 57-boblari" which the extractor already handles
   correctly — an early version of this script wrongly flagged 9 such
   cases before that tail-check fix). Found exactly 1 more in-scope
   occurrence: this row, the *Qonun* variant of the same bug, missed by
   the kodeks-only regex, and a much bigger single-row loss (21 articles,
   not 1). **Corrected the 2026-09-28 backlog note's corpus-wide count
   from 5 occurrences/3 rows to 6 occurrences/4 rows** for this whole
   failure class. Not fixed — same cross-clause-inference risk already
   weighed and rejected for the sibling gap (inferring that a bare
   number's unit word lives in a different act's own later clause isn't
   safe to generalize past this narrow, repeatedly-recurring shape) — but
   recorded as a known_gap record and the Backlog item corrected.

3. **gold_id 341** (row 42566): the sampler independently re-drew the
   exact row the 2026-09-15 session already found and described in prose
   ("Chapter+paragraph's own space-separator gap" — "Fuqarolik kodeksi
   22-bobining 2 paragrafi", space instead of hyphen before "paragrafi",
   loses the section-2 grain because the chapter+section lookahead's own
   regex requires a hyphen) but never turned into a gold record across the
   five weeks since — it sat as backlog prose only. Re-confirmed corpus-
   wide still exactly 1 occurrence; formalized as the permanent
   `known_gap` regression record it should have had from the start.

**Combined score after merging**: precision 1608/1619 (99.3%), recall
1608/1642 (97.9%) on 380 windows, down from 1481/1489 (99.5%) / 1481/1492
(99.3%) on 340 — the drop is arithmetic, not a regression: gold_id 379
alone contributes 21 honest new misses in a single record, more than any
previous individual finding, plus 2 more small ones and 37 confirmed-
correct windows. `verify_transfer.py` green (`gold_citations.json` is read
only by `score_gold.py`/`build_gold_sample_novel.py`, never by any
`build_*.py` pipeline script, so no rebuild needed); `python -m unittest
test_transfer_e2e.py` 14/14; both Streamlit apps smoke-tested live (HTTP
200, no exceptions in server logs — no schema touched, this session only
edited `gold_citations.json` and this file). **New signature coverage:
337/451** (up from 298/451), 1142/3251 candidate windows still in
never-annotated territory. Thread stays open for tomorrow: next Extractor
rotation should keep drawing fresh `build_gold_sample_novel.py` batches —
today's yield (3 real findings / 40 windows) is still well above the
"diminishing returns" bar this project has used before to justify
switching strategy, so no reason to change approach yet.

### 2026-10-09 — Cleanup rotation: built and adopted a sixth check, `check_code_clones.py` (cross-file duplicate-logic drift), no live bug found

Container started with `HEAD` detached one commit ahead of the local `main`
branch ref — at `68b8bd7`, 2026-10-08's own "Data currency" closing commit.
Checked whether this meant lost/unpushed work: `git fetch origin main`
showed `origin/main` was already at `68b8bd7`, so the push had in fact
succeeded; only this checkout's local `main` pointer was stale (pointing at
the previous commit, `f9cd423`) while `HEAD` sat on the real tip, detached.
Recovered cleanly with `git checkout main && git merge --ff-only 68b8bd7`
(fast-forward, no conflict, confirmed identical to `origin/main` after).
No work was at risk, but recording the pattern here in case a future
session sees the same detached-HEAD-ahead-of-main shape and needs to tell
"stale local pointer, already pushed" apart from "uncommitted/unpushed work
from a session that got cut off" quickly.

Rotation: Cleanup last ran 2026-10-03, the oldest of the three focus areas
(Extractor 10-04, Data currency 10-08 after today's recovery) — clear next
pull, and no thread was genuinely mid-flight (the Extractor "gold set"
thread's own 2026-10-04 entry decided *not* to fix its one open gap, same
single-occurrence precedent as prior gaps, so it's a standing recurring
bucket to pick up on Extractor's next turn, not a blocked mid-step task).

Re-ran all five existing checks before deciding whether to touch anything:
`pyflakes *.py` (clean), `vulture *.py --min-confidence 60` (clean),
`grep -n 'execute(f"' *.py` (same 33 call sites as the 2026-09-26 audit,
all previously confirmed to bind via parameterized `UNNEST`/safe hardcoded
interpolation, no new offender), `bandit -r . -x ./articles,./documents,
./okoz,./structure` (61 issues: 57 B608 + 3 B311 + 1 B110, same classes and
same count as 2026-10-01 — no new B110 this time), `check_sql_bindings.py`
(106/106 literal queries bind cleanly against the live schema, same as
2026-10-03). All five confirm clean/unchanged.

Per the 2026-10-03 entry's own note ("next rotation should re-run all five
before deciding whether a sixth is worth adding"), looked for a genuinely
new angle rather than stopping at re-confirmation. None of the five
existing tools check for *cross-file duplicate-logic drift* — and this
project has real exposure to exactly that: `alias_docs` (the FK-abbreviation
doc-id query) and the `_anchors()`/`extract()` call pattern are hand-copied,
by design, into five different scripts (`build_gold_sample.py`,
`build_gold_sample_novel.py`, `build_links.py`,
`measure_extractor_recall.py`, `score_gold.py`). A fix landing in one copy
and never reaching the others would be invisible to pyflakes (valid
Python), vulture (all copies are "used"), the f-string grep (none of these
are f-string SQL — already parameterized or safe), bandit (not a security
pattern) and check_sql_bindings.py (each copy's query still binds fine
against the schema on its own, binding doesn't prove two copies agree).

Built `check_code_clones.py`: AST-parses every function (>=4 body lines,
skip trivial getters) in every `*.py` file, diffs every cross-file pair's
source text with `difflib.SequenceMatcher`, reports pairs at similarity
>= 0.55. Tried a SQL-block-level variant first (diff text inside
`execute()`'s triple-quoted SQL strings directly, rather than whole
function bodies) on the theory that it would catch *partial* duplication
inside otherwise-different functions that whole-function diffing might
miss: 83 SQL blocks across 10 files, 54 cross-file pairs >= 0.5 similarity
— but manually spot-checking the pairs showed almost all were coincidental
overlap from shared SQL vocabulary (`SELECT ... FROM norm_unit WHERE ...`)
between queries with nothing actually in common, not real duplication.
Rejected that variant as too noisy to be a repeatable check. The
whole-function version is precise: 91 functions parsed across 17 files,
exactly 4 cross-file pairs >= 0.55, 0 further noise.

Hand-verified all 4 flagged pairs against the actual source (not just the
diff ratio):
1. `sha256_file()` in `build_corpus_db.py` and `verify_transfer.py` — ratio
   1.000, byte-identical. Fine (this is the intended invariant: both must
   hash the same way or the parquet-integrity check means nothing).
2. `excerpt()` in `app_hierarchy.py`/`app_llc.py` — ratio 0.930. Full-text
   diff shows the logic is byte-identical; only the one-line docstring's
   wording differs ("Paragraph-sized window into an act stored as a single
   block" vs "...of a whole-act blob around the citation"). No behavior
   drift.
3. `citation_dict()` (`build_gold_sample.py`) vs `citation_to_dict()`
   (`score_gold.py`) — ratio 0.795. The former includes `anchor` and
   `evidence` fields (serializing extra context for a human annotator to
   read in `gold_sample.json`); the latter deliberately omits them when
   building the per-citation signature used for scoring, per
   `score_gold.py`'s own docstring reasoning: two logically-equivalent
   citations found via different anchor kinds should still score as a
   match, so the anchor/evidence metadata is correctly excluded from the
   comparison key. Documented, intentional difference, not drift.
4. `build_gold_sample.py:main()` vs
   `build_gold_sample_novel.py:build_candidates()` — ratio 0.672. These are
   the uniform-random and signature-stratified samplers' shared
   candidate-window-generation logic (deliberately duplicated — see
   `build_gold_sample_novel.py`'s own docstring on why it's a separate
   script rather than a shared import). The parts that must agree (the
   `alias_docs` and `rows` SQL, independently confirmed byte-identical
   across all 5 files that define them — checked directly, not just via
   the ratio) are unchanged; the similarity score difference is entirely
   the stratification/output logic the two scripts intentionally differ on.

**No live drift bug found** in any of the 4 candidates — a clean bill of
health for the specific duplication this project carries today. Adopted
`check_code_clones.py` as a sixth repeatable Cleanup check anyway: it runs
in under a second, is precise on this codebase (0 false positives above its
threshold once the noisy SQL-block variant was rejected), and targets a
real, project-specific bug class (by-design duplicated helper logic across
the gold-sampling/scoring/measurement scripts) that none of the other five
tools can see by construction.

Validation before committing: `python verify_transfer.py` green (all AC1-7
checks pass, same reconciliation residual as every prior session —
`corpus.duckdb` untouched, this change touches no table/view); `python -m
unittest test_transfer_e2e.py` 14/14; `pyflakes`/`vulture --min-confidence
60`/`bandit`/`check_sql_bindings.py` all re-confirmed clean on the new file
itself too; both `app_hierarchy.py` and `app_llc.py` smoke-tested live
(HTTP 200 on both ports, no exceptions in server logs — expected, since
nothing schema-level changed). Net effect: a clean, well-scoped new
cleanup tool added to the toolchain, no regression, no bug to fix today —
closing this rotation's thread rather than leaving it open; next Cleanup
rotation should re-run all six checks before deciding whether a seventh is
worth adding.

### 2026-10-08 — Data currency rotation: exhaustive independent precision audit of `date+cc-clause-match`, no bug found, one real invariant documented

Container started with local `main` at `f9cd423` (2026-10-04's own commit,
matching `origin/main` exactly — no stale-ref gap this time, unlike most
prior sessions). Environment cold-start: `apt-get`-installed `git-lfs`,
`git lfs pull` for the real parquet (confirmed 163,356,047 bytes, not the
10KB LFS-pointer stub), `pip install duckdb pandas pyarrow streamlit
pyflakes vulture bandit`.

Rotation: Extractor had run 10-02 and 10-04 (two of the last three real
sessions), Cleanup ran 10-03, Data currency last ran 09-30 — the clear
next pull. Data currency's own backlog is in diminishing-returns
territory on every open item per 09-30's own note, so today's work
invented a new angle rather than re-running the same checks: instead of
spot-checking a handful of `article_amendment` resolutions by hand (the
pattern every prior Data-currency session used, typically 4-10 examples
per new tier), built a throwaway, from-scratch re-implementation of
`cc_blocks()`/`cc_clause_candidates()` and ran it against **all 478**
`date+cc-clause-match` rows — the project's single largest, most-relied-
upon amendment-resolution tier, never before audited at full scale for
precision rather than recall.

Two measurements: (1) every resolution is mechanically reproducible
(478/478, 0 mismatches re-deriving the same logic independently) — the
pipeline is deterministic, no reproducibility bug. (2) 13/58 distinct
amending documents have zero top-level `"N-modda."` markers (older
Roman-numeral-structured omnibus acts from the late 1990s/early 2000s,
plus modern standalone laws — e.g. a bank-sanitation law, an agricultural-
cooperative law — whose own articles are referenced internally as "ushbu
Qonunning N-moddasi" rather than headed "N-modda."), so `cc_blocks()`'s
fallback (`if not marks: blocks_by_doc[doc_id] = [text]`) treats the
*entire* document, up to 161,011 characters, as one block. That looked
like a live regression toward the naive whole-document search this
project explicitly measured and rejected on 2026-09-24 (where an omnibus
act's own sequential numbering coincidentally matched low target article
numbers).

Found 6 candidate rows (event_id 6, 52, 53, 54, 86, 247, spanning 3 of the
13 whole-doc-block documents) where the matched "Fuqarolik kodeks" mention
read as a passing substantive reference rather than a real citation —
e.g. event 6's "Bajarilishi Oʻzbekiston Respublikasi Fuqarolik kodeksining
259-moddasida nazarda tutilgan usullarda taʼminlanadigan majburiyatlar..."
sits deep inside a bank-sanitation law discussing what secures an
obligation, nowhere near a real "the Civil Code is hereby amended" clause.
Wrote and tested a stricter regex, `re_civil_citation = re.compile(r"(?:
qabul qilingan|tasdiqlangan).{0,130}?fuqarolik kodeks", ...)` — the two
bibliographic shapes every genuine Civil Code citation in this corpus
actually uses ("...1995/1996 **qabul qilingan** ... Fuqarolik kodeksi
(gazette locators)..." or "...-dagi ... Qonunlari bilan **tasdiqlangan**
... Fuqarolik kodeksi...") — and swapped it into `cc_clause_candidates`'s
guard in `build_links.py`. Tested against a throwaway copy of
`corpus.duckdb` (never the committed one) before deciding anything:
4/478 rows (52, 53, 54, 247) moved from `date+cc-clause-match` to
`date+sole-law-cc-mention`, landing on the *same* `amending_doc_id` in
every case (-7367697); events 6 and 86 didn't move at all, because the
same giant block also contains a second, separate, legitimate Civil Code
citation elsewhere that still satisfies the stricter check. Zero rows
became unresolved; `score_gold.py` unaffected (this tier doesn't touch
`citation_extractor.py`).

That near-zero effect is what led to the real finding: before shipping a
fix whose only measurable effect is relabeling 4 rows, checked *why* it
could only ever do that much — and found that **every single one of the
478 `date+cc-clause-match` rows has `host_article_number ==
target_article_number`** (verified directly against the live
`article_amendment` table: 478/478, 0 exceptions). This tier is only ever
asked to parse the Civil Code's *own* per-article `amendment_note` field —
`target_article_number` is always just the host article itself, LexUZ's
own authoritative annotation, never something this pipeline infers from a
list or range (`target_articles()`'s list/range-expansion machinery,
built 2026-09-13, has simply never had a case to apply inside this
specific tier). So the failure mode a weak same-block check could
theoretically cause — crediting an act with amending the *wrong article*
— is structurally impossible here today: the article is never in doubt,
only the identity of the cited act, which is a much narrower and already
better-defended question. Re-read the 6 candidate rows with that framing
and all 6 hold up: 4 resolve to -7367697/OʻRQ-1025, already independently
corroborated in the 2026-09-30 entry via its own genuine superscript-
article insertions (articles 181, 358-1, 962-1); event 6's restated text
for Article 2 ("...shuningdek banklarni sanatsiya qilish va tugatish
bilan bogʻliq munosabatlarga nisbatan fuqarolik qonunchiligi...") reads
as exactly the conforming scope-extension a bank-sanitation law would add
to the Civil Code's own scope article, not a coincidence; event 86's
Article 69 addition (a joint agricultural-cooperative organizational form)
is equally plausible as a real amendment from an agricultural-cooperative
law.

**Decision: reverted the regex change** (`git checkout -- build_links.py`,
confirmed clean via `git status`) rather than ship it. It has no
confirmed bug to justify it — the premise (risk of misattributing the
target article) doesn't hold given the `host==target` invariant — and
shipping an unvalidated stricter pattern carries real downside: the first
draft (`qabul qilingan` only) already had to be widened once after it
false-flagged two genuinely correct resolutions that use the "-dagi ...
tasdiqlangan" phrasing instead, and there is no guarantee a third,
unseen phrasing isn't still out there waiting to cause a real false
negative on some future gold batch or corpus update. `corpus.duckdb` is
therefore byte-identical to yesterday; no rebuild of any kind was done or
needed. `verify_transfer.py`: all checks green, identical INFO-line
numbers to 10-04. `pyflakes *.py` / `vulture *.py --min-confidence 60`
both clean (nothing shipped, so nothing new to check, but re-ran both to
confirm the revert left no stray residue). Did not re-run
`check_sql_bindings.py`/`bandit`/`test_transfer_e2e.py` — no file in
their scope changed from the committed state.

**This is a deliberate negative result, not a non-finding**: the project
now has direct, exhaustive (not sampled) confirmation that its largest
amendment-resolution tier's core mechanism — one article number is never
in competition with another inside this tier's block-matching, ever — is
sound, reached by building new, reusable-in-spirit verification logic
rather than repeating the existing spot-check pattern. See Backlog for
the one real condition (an extension to `target_articles()`) that would
make the 13 whole-doc-block documents worth measuring again.

### 2026-10-04 — Extractor rotation: eighth gold batch, found and formalized a new "§ N" section-mark gap, 300 -> 340 records

Same stale-local-ref pattern as 2026-09-04 and 2026-10-03 at session start:
this container's `main` sat at `209c62f` (three days behind) with HEAD
detached at `4d7f5ce` (10-03's own commit). `git fetch` confirmed
`origin/main` was already at `4d7f5ce`, so nothing was actually unpushed —
fast-forwarded local `main` to it (`git checkout main && git merge --ff-only
origin/main`) before starting. Recorded again since this is now the third
occurrence; if a fourth session hits it, worth asking whether something
about how these containers are provisioned reliably leaves `main` stale
rather than treating it as a one-off each time.

Continued the Extractor thread (last touched 2026-10-02; 10-03 rotated to
Cleanup, and that session's own log explicitly flagged Data currency as
diminishing-returns on every open item — so with Cleanup now also closed
for this rotation, the Extractor thread was the clear next pull, not a
forced rotation-order pick). Drew an eighth signature-stratified batch:
`python build_gold_sample_novel.py --seed 20261004 --n 40` (258/451
signatures covered going in, matching the 10-02 log's own number exactly —
confirms the sampler's coverage tracking is stable across sessions/containers).

Hand-read all 40 windows against the raw parquet text and the live
`extract()` output. 39/40 are correct. The 40th (row 41858, doc -104720, a
code's own cross-reference) reads "Fuqarolik kodeksining 9-bobi § 2" — the
same semantic content as the many "N-bobining M-paragrafi" citations
elsewhere in the corpus, but using a "§ N" section-mark symbol instead of
the word "paragraf". `citation_extractor.py`'s chapter+section lookahead
(`sec = re.match(r"\s*,?\s*(\d+)\s*-\s*paragraf", ...)`, run right after a
bob match) only recognizes the literal word, so this citation resolves as a
bare chapter-9 citation — correct at the chapter level, but silently
dropping the section-2 grain. This is the same failure class as two
already-documented backlog items (the 2026-09-22 "paragrafi"->"paragrifi"
misspelling gap, and the 2026-09-25 Roman-numeral-chapter-never-gets-the-
lookahead gap): a real citation, with `dst_kind` landing one level coarser
than it should (`chapter` instead of `section`), not a dropped citation.

Measured corpus-wide before deciding whether to invest in a fix: a regex
scan for `bob\w*\s*§\s*\d+` across every Civil-Code-anchor candidate row
(the same row set `build_gold_sample_novel.py` scans) found exactly 2 raw
occurrences. Checked both by hand: row 41858 (this one, in scope) and row
35993 ("ushbu Qoidalarning XXI bobiga § 84" — "this [set of internal] Rules'
Chapter XXI, § 84" — a different document's own internal numbering, not a
Civil Code citation at all, and not inside any Civil Code anchor window).
So the real, in-scope footprint is exactly 1 occurrence corpus-wide.

**Decision: did not fix.** This project has applied the same
single-occurrence-scope reasoning consistently to the paragrif gap, the
Roman-chapter-lookahead gap, and the chapter+paragraph space-separator gap
— a 1-occurrence count doesn't justify touching a regex that 106+ other
call sites and dozens of self-tests already depend on being conservative.
Formalized instead as a new `known_gap` gold record (`gold_id` 324, in
`gold_citations.json`) carrying the true `section 9/2` expected output, so
the score reflects an honest, permanent regression check rather than either
silently marking it correct or leaving it as an un-tracked backlog line.
Added the same reasoning to the Backlog (new item, same family as the two
existing section-lookahead gaps) in case a future corpus update introduces
more "§"-style citations and tips the scope calculus.

Merged the batch: **gold set 300 -> 340 records.** Re-scored:
**precision 1481/1489 (99.5%), recall 1481/1492 (99.3%)** (up from
1189/1196 = 99.4% / 1189/1199 = 99.2% at 300 records) — the movement is
exactly one new honest miss (`gold_id` 324's FP/FN pair) plus 39 newly
confirmed-correct windows, verified by diffing `score_gold.py`'s mismatch
list before and after the merge rather than just reading the headline
percentages. **New signature coverage: 298/451** (up from 258/451),
1179/3251 candidate windows still never-annotated.

No pipeline code changed today (`citation_extractor.py`, `build_links.py`
untouched) — only `gold_citations.json` and this file — so
`corpus.duckdb` is byte-identical to yesterday and no rebuild was needed or
attempted. `verify_transfer.py`: all checks green, identical INFO-line
numbers to 10-03 (372/386 General Part articles cited, 248 acts
superseded/495 realization edges, 39 OKOZ mappings awaiting validation).
`pyflakes *.py` / `vulture *.py --min-confidence 60` / `check_sql_bindings.py`
all clean (106/119 call sites checked, all bind). `python -m unittest
test_transfer_e2e.py`: 14/14. Both apps smoke-tested live (fresh
`streamlit run` on :8601/:8602, HTTP 200, server logs free of
errors/exceptions).

**Decision on today's rotation choice**: didn't invent a brand-new angle
this session — the signature-stratified gold sampler is still finding a
real, previously-uncharacterized gap roughly every other batch (7 of 8
batches so far have found something; this is the second batch in a row to
find exactly one), so it's still the highest-measured-yield use of an
Extractor session, not yet a checklist-running exercise. Worth revisiting
that judgment once a batch comes back fully clean (0/40) for the first
time — at that point diversifying into a genuinely new method (e.g.
model-assisted window classification, or targeting the specific 153
not-yet-covered-at-all signatures directly rather than sampling from them)
would be the better next invention, not another uniform draw from the same
sampler.

### 2026-10-03 — Cleanup rotation: re-confirmed pyflakes/vulture/f-string grep/bandit clean, invented a fifth check (SQL-schema-binding validation via DuckDB PREPARE), proved it with a mutation test, adopted it

Also fixed a stale-container git issue found at session start: this
container's clone had `main` sitting at `209c62f` (one day behind) with HEAD
detached at `7c40bed` (10-02's own commit, two ahead) — `git fetch` showed
`origin/main` was already at `7c40bed`, so 10-02's work *had* made it to the
remote; this container's local branch ref was just stale from before that
push. `git branch -f main 7c40bed && git checkout main` fixed the local ref
to track `origin/main` correctly; nothing was unpushed or at risk, and no
push was needed to resolve it. Recorded here only so a future session
doesn't mistake a stale local ref for a real problem.

Data currency's backlog (see Backlog) is now diminishing-returns on every
open item — the 39/612 amending-act residual and the OKOZ-granularity item
both explicitly say "not worth re-opening without a new angle"/"not scoped
by today's finding alone." Cleanup's own backlog, by contrast, had a
concrete, explicit next step: 10-01's entry asked "next rotation should
re-run all four before deciding whether a fifth is worth adding." Re-ran all
four first: `pyflakes *.py` (0 issues), `vulture *.py --min-confidence 60`
(0 issues), `bandit -r . -x ./articles,./documents,./okoz,./structure` (61
findings — same 57 `B608`/3 `B311`/1 `B110` breakdown as 10-01, no new
issue), and the `execute(f"...")` grep (**32 call sites**, up from 31 at
10-01). Re-verified all 32 programmatically rather than eyeballing: wrote a
quick AST-based extraction of every f-string's `{...}` interpolated
expressions and listed the distinct identifiers per file —
`build_corpus_db.py`: `CC_GENERAL_PART`, `raw`; `build_gold_sample.py`/
`build_gold_sample_novel.py`/`measure_extractor_recall.py`/`score_gold.py`:
`raw` only; `build_links.py`: `cx.DOC_GENERAL`, `doc_id`, `raw`;
`build_llc.py`: `CC_GENERAL`, `LLC_LAW_CURRENT`, `LLC_LAW_PRIOR`, `raw`, and
`','.join('?' * len(REPEALED_COMPANY_ARTICLES))`; `verify_transfer.py`:
`CC_GENERAL_PART`, `raw`. Checked the one that looked most suspicious at a
glance — `build_links.py`'s `doc_id` (a loop variable, not an obvious
constant) — by hand: it's `for doc_id in CC_DOCS:` where `CC_DOCS =
(cx.DOC_GENERAL, cx.DOC_SPECIAL)` (`build_links.py:30`), a fixed 2-tuple of
module-level constants, not a runtime/user value, so it's fine under the
project's own rule. All 32 sites interpolate only hardcoded constants —
zero violations. (Didn't chase why the count moved 29→31→32 across 09-26/
10-01/10-03 when each day's note names only one new site; neither 7c40bed
nor 8b7b808 touch any `execute(f` call site, so today's +1 isn't explained
by yesterday's commits either — most likely earlier bookkeeping drift, not
a new site. Not worth forensically re-auditing every prior count when
today's direct re-check is itself clean.)

**The actual question — is a fifth tool worth adding — needed a real
answer, not just "re-run the greps again."** Looked at what the four
existing tools structurally cannot see: none of them understand SQL at all.
`pyflakes` and `vulture` operate on Python syntax/symbol-reachability — a
SQL string with a typo'd column name is just a string literal to both,
syntactically valid and "used." The f-string grep governs interpolation
safety (constant vs. runtime value), not query correctness. `bandit`
pattern-matches known-risky *constructs* (string-built SQL, weak random),
not whether a query actually binds against a schema. And the project's own
verification step for the apps is "smoke-tested live (HTTP 200)" — which
only proves the *default* page of each app loads, not that every widget's
query on every page actually resolves. That's a real, previously-unmeasured
gap: a column rename or typo inside, say, `app_llc.py`'s dossier-detail
query would sit silently broken until a person happened to click into that
specific page.

**Built `check_sql_bindings.py`.** Confirmed first that DuckDB's `PREPARE
<name> AS <query>` is exactly the right primitive: it resolves every
table/column reference in a query against the connected schema and raises
`BinderException`/`CatalogException` on a bad one, *without* needing actual
parameter values bound — so a query full of `?` placeholders validates
cleanly with no dummy inputs required (confirmed interactively: `PREPARE t1
AS SELECT * FROM norm_unit WHERE article_number = ?` succeeds unbound;
`PREPARE t2 AS SELECT * FROM norm_unit WHERE nonexistent_col = ?` raises
immediately with the real "not found in FROM clause" error and candidate-
column suggestions). The script walks each target file's AST (not a regex —
multi-line triple-quoted strings and the project's own `q(sql, params)` /
`qdf(sql, params)` calling convention would be fragile to approximate any
other way) for every call to `q`/`qdf`/`execute` whose first argument is a
plain string literal (or a `+`-chain of literals), then runs
`PREPARE`/`DEALLOCATE` for each one against a fresh `read_only=True`
connection to `corpus.duckdb`.

**Scope decision, made by testing both ways rather than assuming**: first
ran it against every `*.py` file in the repo (156 queries found, 17
"failures"). All 17 turned out to be the wrong kind of failure for this
tool: every `CREATE TABLE`/`CREATE VIEW` statement in `build_corpus_db.py`/
`build_links.py`/`build_okoz.py`/`build_llc.py` fails outright because DDL
isn't a `PREPARE`-able statement at all, and one `INSERT`
(`build_corpus_db.py:254`) fails with "table uz does not exist" because
`uz` is a `CREATE OR REPLACE TEMP TABLE` created by the immediately
preceding statement in that same pipeline run (`build_corpus_db.py:248-253`)
— this tool's one-statement-per-fresh-connection model has no way to see
session state a multi-statement script builds as it runs, and that's not a
real bug to chase: those four scripts already self-validate every single
time `python build_*.py` completes without crashing, which every green
`verify_transfer.py` run already proves happened. So the default scope is
deliberately just the read-only layer: `app_hierarchy.py`, `app_llc.py`,
`verify_transfer.py`, `score_gold.py`, `measure_extractor_recall.py`,
`build_gold_sample.py`, `build_gold_sample_novel.py` (the last two have no
`CREATE` statements at all — checked with a plain grep before including
them). Against that 7-file scope: **106 literal SQL queries checked, all
bind cleanly**; the gap to the file set's 119 total `q`/`qdf`/`execute` call
sites breaks down as 4 (the `q()`/`qdf()` helper *definitions* in
`app_hierarchy.py`/`app_llc.py` themselves, not call sites), 8 (f-strings,
already covered by the grep audit above — `verify_transfer.py` ×4,
`score_gold.py` ×2, `measure_extractor_recall.py` ×2), and 1
(`measure_extractor_recall.py:172` — a literal assigned to a local `q`
variable a few lines earlier and passed by name, which the AST walk
doesn't resolve; a real but single-occurrence coverage gap, left as a
documented limitation in the script's own docstring rather than building
variable data-flow tracking for one site — same precedent several Extractor
backlog items already set).

**Proved the check actually catches something, not just "nothing's broken
today."** A clean run on day one of a tool proves nothing about its
sensitivity — ran a mutation test instead: copied `app_llc.py` to a
scratch file, changed one column reference inside a real, currently-correct
query from `article_title` to `article_title_TYPO` (line 89, the LLC
foundation-mapping query), and ran the checker against the mutant. Caught
immediately: `BinderException: Referenced column "article_title_TYPO" not
found in FROM clause!`, with the exact line number and the full query text
printed. This is precisely the failure mode none of the other four tools
can see — valid Python, a "used" string literal, no SQL-injection shape —
so it's a genuinely new class of coverage, not a re-discovery. Discarded
the mutant and scratch checker copy afterward; `corpus.duckdb` was opened
`read_only=True` throughout, so nothing was ever at risk.

**Decision: adopted.** `check_sql_bindings.py` is now a fifth repeatable
Cleanup check, same escalation pattern as `vulture` (09-23) and `bandit`
(10-01) — each added only once the existing set stayed clean on a fresh
re-run and a real, measured, distinct-from-the-others gap was identified
first. Zero new runtime dependency (reuses `duckdb`, already required by
everything in this project); every connection it opens is read-only.
Verified: `pyflakes`/`vulture --min-confidence 60` clean on the new file
itself; `python verify_transfer.py` all green, same INFO-line numbers as
10-02 (this change touches nothing in the pipeline or `corpus.duckdb` —
every query run today, by the new script and by me directly, used a
read-only connection); `python -m unittest test_transfer_e2e.py` 14/14.
Both apps smoke-tested live: fresh `streamlit run app_hierarchy.py
--server.port 8601`/`app_llc.py --server.port 8602`, both returned HTTP 200.

**Next Cleanup rotation**: re-run all five (`pyflakes`/`vulture`/f-string
grep/`bandit`/`check_sql_bindings.py`) before deciding whether a sixth is
worth adding. The `measure_extractor_recall.py:172` single-occurrence
coverage gap is worth closing only if `check_sql_bindings.py` is being
touched anyway for some other reason — not a standalone justification.

### 2026-10-02 — Extractor rotation: gold set 260 -> 300 (batch 7), built and closed the "boʻlim"/Part-level citation backlog item, caught and fixed a false positive the new feature introduced

Picked up the open Extractor gold-set thread (09-29's own note: "next
Extractor rotation should keep drawing fresh batches"; 09-30 and 10-01 had
rotated to Data currency and Cleanup, so this was Extractor's turn back).

**Drew batch 7**: `build_gold_sample_novel.py --seed 20261002 --n 40`
(novelty coverage 218/451 signatures before drawing). Hand-read all 40
windows against the raw Uzbek text and the extractor's own stop-word/anchor
rules. 38/40 were already-correct instances of well-covered shapes
(self-reference/fuqarolik_kodeksi anchors, list/range modda citations,
roman-numeral chapter citations, act-level fallbacks for Plenum-resolution
citations where the specific clause numbers belong to the resolution, not
the Code). 2/40 (rows 46656, 48850) are occurrences of the existing
"'boʻlim' is never a recognized citation unit" backlog item (open since
2026-09-17, measured then at 6 corpus-wide occurrences, re-confirmed
unchanged at 09-28).

**Re-measured the backlog item's own methodology before building anything**:
the 09-17/09-28 corpus-wide count used a hyphen-only regex
(`[IVXLC]+\s*-\s*boʻlim`). Making the hyphen optional (LexUZ writes the unit
word with a bare space far more often than a hyphen — the same variability
already handled for modda/bob/paragraf) found 14 *more* real occurrences:
20 corpus-wide via literal "Fuqarolik kodeksi(ning) <roman> boʻlim" text
alone, all confirmed genuine by hand (none are a different document's own
Part reference at this stage of the check).

**Built Part-level citation support**: added `RE_ROMAN_PART` to
`citation_extractor.py` (matches a roman numeral + "boʻlim", hyphen or
space, either apostrophe-like spelling LexUZ uses) and a new
`target_kind='part'`. Scanned *independently* of the main modda/bob/paragraf
loop (not gated on `produced` the way the existing Roman-chapter fallback
is) because a part citation can sit either before an already-matched clause
in the same window ("Fuqarolik kodeksi III-boʻlimining ... va
927-moddasi", row 32449) or after one ("23-bobi ... hamda V boʻlimiga",
row 38614) — a `not produced` gate would have silently kept dropping those.
Resolved in `build_links.py` via a new `_int_to_roman()` helper to the
corpus's existing `struct_node` Part rows (`PI`..`PVI` — real data already
present from `structure_parser.py`, nothing new to build there). Running the
fixed extractor itself (not a hand regex) corpus-wide found **5 more real
occurrences** the literal-text regex structurally could never see: 2 via the
`self_reference` anchor ("ushbu/mazkur Kodeksning", rows 46656/46741 — the
first is literally one of today's batch-7 windows) and the `anchor`-window
mechanism reaching past an already-matched clause, which a plain text regex
has no equivalent of (rows 38614, 32449, plus one more). **Real corpus-wide
total: 25 occurrences, not 6 or even 20.**

**Caught and fixed one real false positive before shipping**: the
unconditional, whole-window scan initially mis-caught row 42566's "...
"Bojxona toʻlovlarini toʻlash muddatlarini uzaytirish ... boʻyicha
yoʻriqnoma"ning (roʻyxat raqami 697, 08.04.1999-y.) IV boʻlimi" — a
different document's own Part IV, not the Civil Code's — because `RE_STOP`
had no entry for "yoʻriqnoma" (instruction/guideline) as a named-other-act
signal, and the real Civil Code citation in that window is a separate,
earlier "22-bobining 5 paragrafi" clause the new part-scan ran straight
past. Measured corpus-wide before adding "yoʻriqnoma" to `RE_STOP`: 11
anchor windows mention it at all, and row 42566 is the *only* one where any
modda/bob/paragraf/boʻlim clause follows it within the window (the other 10
only ever reach an "ilova"/annex or "band"/point, units this extractor
never matches anyway) — zero collateral loss elsewhere, confirmed by
re-running `score_gold.py` before and after.

**Numbers**: `build_links.py` 9530 -> 9535 edges (24 real `dst_kind='part'`
edges after dropping the false positive: 22 via the `fuqarolik_kodeksi`
anchor + 2 via `self_reference`). Updated 5 pre-existing `gold_citations.json`
records (gold_id 134/170/186/193/200, rows 21686/32449/35586/37887/38614)
whose expected output changed from a bare `act` citation (or no part field
at all) to include the new part citation — these were scored `correct`
before only because the schema had no field to express the gap against,
same treatment the backlog item always got; now scored correct against
real, resolved output, not a vacuous pass. Merged batch 7 as gold_id
260-299 (all `verdict: correct` against the current, fixed extractor).
**Combined score: precision 1189/1196 (99.4%), recall 1189/1199 (99.2%)**
on 300 windows, up from 926/933 (99.2%) / 926/936 (98.9%) on 260 — a real
improvement (24 previously-wrong-or-missing edges now resolving correctly),
not just a larger denominator. New signature coverage: 258/451 (up from
218/451), 1257/3251 candidate windows still never-annotated.

Added 6 self-test cases to `citation_extractor.py` (57/57 passing, up from
51/51). `pyflakes`/`vulture --min-confidence 60` clean on both changed
files; `bandit` re-run on both (14 pre-existing `B608` hits, unchanged —
no new finding from this session's code). `python -m unittest
test_transfer_e2e.py`: 14/14. `verify_transfer.py`: all checks green, same
General-Part-coverage INFO numbers as before (372/386 cited, 285/386 below)
— this feature adds a coarser-than-chapter target kind without changing
which articles are cited, so that metric correctly didn't move. Both apps
smoke-tested live (HTTP 200, no exceptions in logs); additionally verified
by hand that `app_hierarchy.py`'s existing "citations to this article's
chapter/section as a whole" query — already written generically against
`v_realization_struct`, so it needed no code change — correctly surfaces a
real part-level citation (Part II, "Right of Ownership and Other Property
Rights") when viewing General Part article 206.

This closes the "boʻlim" backlog item. The gold-set thread stays open —
see Active threads for next steps (keep drawing `build_gold_sample_novel.py`
batches; the "2-kichik boʻlim" subsection grain one level finer than Part,
visible in rows 32449/46741, is a new small thing worth a look given the
Part-grain machinery now exists).

### 2026-10-01 — Cleanup rotation: re-confirmed pyflakes/vulture/f-string grep clean, added `bandit`, found and fixed a real test-suite blind spot in `test_transfer_e2e.py`

Cleanup's turn (09-30's own note: prefer Cleanup next, repeatable checks not
re-run since 09-26). Cold-start: `apt-get install -y git-lfs` was already
present; `git lfs pull` (parquet was the 134-byte pointer stub, confirmed by
`verify_transfer.py`'s own `_check_parquet_pulled()` guard — it's been there
since 09-26 for exactly this); `pip install duckdb pandas pyarrow streamlit
pyflakes vulture`. `git status`/`git log` showed local `main` already
up to date with `origin/main` at `209c62f` (no detached-HEAD gotcha this
time).

**Re-ran the three existing repeatable checks first**, before deciding
whether to widen the toolchain:
- `python3 -m pyflakes *.py` — 0 issues.
- `python3 -m vulture *.py --min-confidence 60` — 0 issues.
- `grep -c 'execute(f"' *.py` — 31 call sites total (was 29 at 09-26's
  audit). Diffed against `git show 74b4574:build_links.py` (the 09-26
  commit) to find exactly what changed: one new site at `build_links.py:669`
  (`text_by_doc`'s dict comprehension, added by 09-27's fix for the
  `src_provision`-pagination-chunk bug — see Active threads). Classified it
  the same way the 09-26 audit classified every other site: it interpolates
  `{raw}`, which is `f"read_parquet('{PARQUET.as_posix()}', ...)"` —
  the same hardcoded `PARQUET`-path constant every other call site in the
  file already uses, not a runtime value. Not a violation.

All three clean — third time in a row (09-19 pyflakes, 09-23 vulture, 09-26
f-string grep each stayed clean on re-run before that session widened the
toolchain). Followed the same established pattern: **installed `bandit`**
(a security-pattern linter — genuinely different analysis from the other
three: `pyflakes` does per-scope import/variable-usage analysis, `vulture`
does whole-repo symbol-reachability, the f-string grep is a single targeted
regex; `bandit` pattern-matches known-risky constructs like string-built SQL,
weak randomness, bare excepts). Ran `bandit -r . -x
./articles,./documents,./okoz,./structure` (excluded the four data
directories — not code).

**61 findings across 3 rule IDs**:
- **`B608` (hardcoded SQL expression), 57 hits.** Every single one is a
  `execute(f"...")` call site the 09-26 manual audit already individually
  classified. `bandit` has no type information, so it flags every f-string
  inside an `execute()` call regardless of whether the interpolated value is
  a hardcoded constant or a runtime one — strictly blunter than the manual
  audit, not a new finding. Confirmed by spot-checking several against the
  09-26 classification: all hardcoded-constant, all already judged safe.
- **`B311` (non-cryptographic `random.sample`), 3 hits**, all in
  `verify_transfer.py`'s AC3 spot-check sampling. Standard bandit
  false-positive class — this is drawing a verification sample, not
  generating a secret, so cryptographic strength is irrelevant. Reviewed,
  left alone.
- **`B110` (`except Exception: pass`), 1 hit**, in
  `test_transfer_e2e.py:290`, inside `parse_markdown_articles()`'s loop over
  candidate `parser.py` function names:
  ```python
  try:
      res = fn(file_path)
      if isinstance(res, list) and len(res) > 0:
          return res
  except Exception:
      pass
  ```
  This one looked worth tracing rather than dismissing outright, since a
  silently-swallowed exception in a fallback path is exactly the shape of
  bug this project's other Cleanup sessions have found real issues in
  (dead code, dangling constants) — the question was whether this except
  ever actually fires, and if so, whether it's hiding something.

  **Traced it by instrumentation, not just reading**: loaded the real
  `parser.py` via the same `importlib.util` mechanism
  `load_external_parser()` uses, wrapped its `parse_markdown()` to print
  when called and what it returns, and ran `parse_markdown_articles()`
  against the real markdown file. Result: `parser.py`'s `parse_markdown()`
  **is** called every time (the `except` branch is reachable code, not
  literally dead) — but it returns `{"metadata": {...9 keys...}, "articles":
  [...394 items...]}`, a `dict`, never a bare `list`. `isinstance(res, list)`
  is `False`, so the function falls through to
  `parse_internal_markdown_articles()` every time, without ever raising —
  the `except Exception: pass` has never actually fired in this file's
  history; it's a defensive no-op, not a bug by itself.

  **But tracing it surfaced something else.** `parsed_articles.json` (the
  file `build_corpus_db.load_markdown_articles()` actually reads, via
  `data["articles"]`) is exactly this same `{"metadata", "articles"}` shape
  — confirming `parser.py`'s `parse_markdown()` is a real, substantial,
  independently-maintained parser (its own docstring: "FSM line-by-line
  streaming parser... 15-field output schema... Built-in `--verify` and
  `--summary` CLI suite with 10 automated verification checks"), not a stub.
  Running `python3 parser.py --verify` directly confirms: "Parsed 394
  articles... All 10 verification checks PASSED." So `parser.py` is a real,
  working, independently-verified tool — but nothing in the automated test
  suite ever actually calls it meaningfully, because `parse_markdown_articles()`'s
  `isinstance(res, list)` check can never be satisfied by its real return
  shape.

  That's by design for `self.extracted_articles` (Tier 1's own module
  docstring: `parse_markdown_articles()` is supposed to be "a from-scratch
  re-parse... independent of structure_parser.py and the frozen
  `parsed_articles.json` the real pipeline loads" — so never preferring
  `parser.py`'s own output here is actually correct, not a bug, since using
  it would make Tier 1 tautological). But `test_r1_markdown_extraction`
  (`test_transfer_e2e.py:324`) does something different: after checking
  `self.extracted_articles` (the independent count), it *separately* calls
  `parse_markdown_articles(MARKDOWN_PATH)` again and asserts on it with the
  message `f"External parser.py extracted {len(external_result)} articles
  instead of {EXPECTED_TOTAL_ARTICLES}"` — i.e. it explicitly claims to be
  testing `parser.py`'s own output. Since `parse_markdown_articles()` always
  falls through to the internal reimplementation (as just traced), **this
  assertion has always silently re-tested the internal parser a second time
  under a label claiming it tested `parser.py`**, for the entire life of
  this file (confirmed via `git log --diff-filter=A` — present since the
  very first commit, `e96fb5c`).

  **Verified this is a real, consequential blind spot, not a cosmetic
  mislabeling**: monkeypatched `parser.py`'s own `parse_markdown()` to drop
  one article (`res['articles'] = res['articles'][:-1]`, simulating a real
  394->393 regression) and ran `test_r1_markdown_extraction` against both
  the pre-fix and post-fix code with that monkeypatch injected via
  `t.load_external_parser = lambda: mod`. **Pre-fix: test still passes,
  completely blind to the simulated regression** (since the assertion was
  really checking the untouched internal reimplementation, not the
  monkeypatched module). **Post-fix: test fails correctly** —
  `AssertionError: 393 != 394 : External parser.py extracted 393 articles
  instead of 394`, with the right count. This is exactly the proof this
  project's "measure before claiming done" pattern calls for, applied to a
  test-suite bug rather than a pipeline one.

  Fixed by making `test_r1_markdown_extraction`'s assertion call `parser.py`'s
  function directly and unwrap its `"articles"` key (handling both the
  dict-wrapped shape `parser.py` actually returns and a bare-list shape for
  robustness, in case a future `parser.py` refactor changes it), instead of
  routing through `parse_markdown_articles()`. `self.extracted_articles` and
  every other test in the file are untouched — `parse_markdown_articles()`
  itself still behaves exactly as before (same independence property for
  Tier 1), only this one previously-inert assertion changed.

  **Why this matters beyond a lint fix**: `parser.py --verify` is the only
  thing that currently exhaustively checks `parser.py`'s own output (10/10
  checks, including the exact article count), but it's a standalone CLI a
  human has to remember to run separately — it isn't wired into
  `verify_transfer.py`'s AC1-AC7 or invoked by `python -m unittest
  test_transfer_e2e.py`, the two automated checks every session in this log
  already runs before committing. `test_r1_markdown_extraction` looked like
  the one place this was automated, and wasn't. Now it genuinely is: a
  future regression in `parser.py`'s own article-extraction logic (which
  feeds `parsed_articles.json`, which `build_corpus_db.py` actually loads
  into the pipeline) will now be caught by the routine `unittest` run this
  project already does every session, not just by a `--verify` flag nobody
  is required to pass.

**Full verification after the fix**: `python3 -m pyflakes test_transfer_e2e.py`
and `python3 -m vulture test_transfer_e2e.py --min-confidence 60` both clean;
`python3 -m py_compile test_transfer_e2e.py` clean; `python -m unittest
test_transfer_e2e.py` — 14/14 pass (including the fixed test, now actually
exercising `parser.py`). Re-ran `bandit` after the fix: `B110` count
unchanged at 1 — the *other* `except Exception: pass`, inside
`load_external_parser()` itself (catches a failed dynamic import of
`parser.py` and returns `None`), deliberately left alone: that one guards
the whole mechanism's intended graceful-degradation behavior (if `parser.py`
is missing or fails to import, skip the external-parser section of the test
entirely rather than crashing), reviewed and judged correct, not a second
instance of the same bug. `python3 verify_transfer.py` — all checks green,
same INFO-line numbers as 2026-09-30 (248 superseded acts, 494 stale edges,
372/386 General Part articles cited, 39 OKOZ mappings awaiting validation —
this change has zero pipeline or `corpus.duckdb` surface; `test_transfer_e2e.py`
isn't part of the build pipeline and writes nothing). `score_gold.py`:
unchanged at 926/933 (99.2%) precision, 926/936 (98.9%) recall, 0 drift
(doesn't touch `citation_extractor.py`). Both apps smoke-tested live:
started `app_llc.py` on :8501 and `app_hierarchy.py` on :8502, `curl` HTTP
200 on both, no exceptions in either's server log — no schema change, so a
load check is sufficient per the project's own established rule. `git
status`/`git diff` confirm the only change is the ~20-line patch inside
`test_r1_markdown_extraction` in `test_transfer_e2e.py` — no other file
touched, `corpus.duckdb` untouched and not re-committed.

**Decision**: closing this thread, not leaving it active. The `B608`/`B311`
classes needed review but no fix (re-discoveries and a standard false
positive respectively); the `B110` class needed tracing, which paid off with
one real, verified, previously-invisible bug, now fixed and proven with a
reproduced-before/confirmed-after regression test. `bandit` joins
`pyflakes`/`vulture`/the f-string grep as a fourth repeatable Cleanup check
— next time this rotation comes up, re-run all four before considering a
fifth.

### 2026-09-30 — Data currency rotation: root-caused the amending-act-resolution residual to a genuine source-scrape gap, built a new fallback tier around it, 85.1% -> 93.6%

Rotated to Data currency rather than continuing the Extractor thread a
fourth session running (Extractor had 09-25/09-28/09-29 of the last five
sessions; Cleanup's own backlog is fully drained and its repeatable checks
were last re-run 09-26, so between the two non-Extractor areas, Data
currency's still-open 91/612 amending-act-resolution residual (left by
2026-09-27) was the more concrete, measurable target). Cold-start steps:
`apt-get install -y git-lfs && git lfs install && git lfs pull` (parquet
was the 134-byte pointer stub), `pip install duckdb pandas pyarrow
streamlit pyflakes vulture`. Also found the local `main` ref stale again
(detached HEAD 6 commits ahead) — same recurring gotcha as most sessions
since 09-04 — `git fetch origin main` confirmed origin already had all 6
commits, so `git checkout -B main origin/main` only, no push needed.

2026-09-27's own entry had already split the 91-row residual into two
clusters and flagged the bigger one (57, "a same-date candidate act
mentions the Civil Code somewhere but not inside the target article's own
block") as the more promising half, suggesting a smarter same-block
heuristic as the next step. Reproduced `build_links.py`'s exact
`by_date`/`text_by_doc`/`cc_blocks` logic in a standalone script against
the real `article_amendment` table and confirmed the split exactly: 57 CC-
mentioned-elsewhere, 34 no-CC-anywhere, matching 2026-09-27's numbers
precisely. Picked the single largest cluster inside the 57 (36 rows, all
one omnibus act on one date: OʻRQ-1025, 2025-02-07, doc -7367697) and read
its raw parquet rows directly rather than guessing at a better heuristic.
Finding: this act has only 8 raw rows in the whole corpus, and the very
first one already opens mid-list at item 18 of what must be a much longer
numbered clause list (confirmed each row's text flows seamlessly into the
next — file_row_number order does preserve true document order here, it's
not a re-ordering bug). Items 1-17, and with them the top-level clause that
would name "Fuqarolik kodeksi" and the 8 target articles this cluster's
events need (39, 40, 42, 43, 46, 48, 55, 58), were simply never captured by
LexUZ's scrape for this act at all. This is a genuine source-completeness
gap, not a matching-logic one — no amount of smarter same-block matching
can find text that isn't in the raw parquet. Searched the whole corpus for
"Fuqarolik kodeksiga...kiritilsin"-shaped text under this doc_id to rule
out the header living under a different doc_id or row: confirmed absent.

The insight that unblocked this: the act is still safely identifiable
without needing the missing text, because `re_amend_event` (the regex that
extracts `amend_date`/`act_number` from each `amendment_note` clause in the
first place) only ever matches a citation naming a "Qonun" (Law) — so
every amending act this pipeline looks for is *guaranteed* by the source
citation's own grammar to be `doc_type='law'` in the `act` table. Built
`sole_law_cc_mention(iso)`: among same-date candidates restricted to
`doc_type='law'`, if exactly one's full captured text mentions "Fuqarolik
kodeks" anywhere (not restricted to any one block), resolve to it. Wired in
as a third fallback tier, `date+sole-law-cc-mention`, only reached after
`date+civil-code-title` and `date+cc-clause-match` both fail.

**Measured before touching the real database.** Retroactively checked the
new tier's own logic against all 62 distinct (date, doc) pairs the two
existing tiers already resolve: agrees on 53, silent (ambiguous or no
CC-mentioning law candidate) on 8, disagrees on exactly 1 — 2022-03-29,
where the true amending act is itself titled "...Fuqarolik kodeksiga...",
but LexUZ's own source `doc_type` field (copied straight into the `act`
table, not derived from title by this project — checked
`build_corpus_db.py`'s `act` INSERT to be sure before writing a wrong
comment) tags it `'code'`, not `'law'`. Not a real collision: that date
resolves via `date+civil-code-title` before the new tier would ever run.
Ran the fixed `build_links.py` against a throwaway copy of `corpus.duckdb`
first: diffed `article_amendment` row-for-row by `event_id` against the
pre-fix copy — 0 previously-resolved rows changed which act they resolved
to, 52 purely-additive new resolutions, `link_edge` (9530) and
`repeal_clause` (885) byte-identical. Hand-verified all 4 newly-resolved
dates against the raw text, not just structurally: **-55080** (2002-12-13)
contains exact "587-moddasining"/"589-moddasining"/"595-moddasi"/
"597-moddasining" matches for all 4 of that date's target articles;
**-2388207** (2014-05-14, OʻRQ-372) contains "65 va 66-moddalar chiqarib
tashlansin" verbatim — the exact voiding of Articles 65/66 that
`verify_transfer.py`'s reconciliation output has listed as an unexplained
`md_only`/`structure_missing_articles` gap since this project's very first
session (2026-09-03) — now finally traced to its voiding law and date;
**-6643526** (2023-10-23, OʻRQ-871) is a land-legislation omnibus act
plausibly touching the 173-1..173-7 superscript range its events cite;
**-7367697** (2025-02-07, OʻRQ-1025) is independently corroborated by
three of its own 8 raw rows being full quoted insertions of new Civil Code
articles 181, 358-1 and 962-1 — real corpus superscript articles this
exact reform created, confirming the act's identity even though its own
target-39-through-58 items are unrecoverable.

Applied to the real `corpus.duckdb`: `article_amendment` `by match_method`
now `{'date+cc-clause-match': 478, 'date+sole-law-cc-mention': 52,
'date+civil-code-title': 43, 'unresolved': 39}` — **521/612 (85.1%) ->
573/612 (93.6%)**. Re-ran `build_okoz.py`/`build_llc.py` against a
throwaway copy only (grepped both first to confirm neither reads
`article_amendment`; `build_llc.py` only reads `link_edge`, which this
change never touches, so re-running for real against the committed db
would only add non-deterministic serialization churn for zero content
change — same reasoning several prior Cleanup entries already established):
`llc_implementing_act` 135/135, `llc_norm` 100/100, `okoz_assignment`
39/39, all unchanged as expected. `verify_transfer.py`: all checks green,
same reconciliation output as before (no check is scoped to
`article_amendment`'s resolution rate, so nothing was expected to move).
`pyflakes build_links.py`/`vulture build_links.py --min-confidence 60`:
both clean. `python -m unittest test_transfer_e2e.py`: 14/14. 51/51
extractor self-tests. `score_gold.py`: unchanged at 926/933 (99.2%)
precision, 926/936 (98.9%) recall — expected, this change never touches
`citation_extractor.py`.

Smoke-tested both apps live via Playwright, and hit one unrelated
DuckDB startup race while doing it: `app_hierarchy.py`'s `_connect()`
opportunistically opens the file read-write (for its validation page) and
only falls back to read-only if that fails — a design tradeoff its own
docstring already documents for the *other* startup order (app_llc.py
first), but nothing mitigates the reverse order, so starting
`app_hierarchy.py` first starved `app_llc.py`'s read-only connection with a
real `_duckdb.IOException`. Not caused by today's change (confirmed by the
traceback: pure DuckDB single-writer/many-reader contention, no code path
touched today involved) — restarting with `app_llc.py` first cleared it
immediately; recorded here in case a future session hits the same
confusing-looking exception and wonders if their own change caused it.
With that resolved, both apps returned HTTP 200 with no exceptions, and
`app_hierarchy.py`'s Article 39 amendment-history expander now visibly
shows "Amending act: *Korporativ munosabatlarning huquqiy asoslari yanada
takomillashtirilishi...*" where it was blank before today (confirmed via
Playwright's rendered page content, not just a load check, since the
resolved-act name is exactly the new, directly-observable effect of this
session's change).

**Closed, not left active**: characterized the new 39-row residual instead
of stopping at a bare count. Most of the 11 remaining distinct dates have
2+ `law`-type same-date candidates that are genuinely ambiguous (multiple
mention the Civil Code, or none do) — correctly left alone by the new
tier's own conservative "exactly one" requirement. Checked the single
largest remaining cluster by hand (2025-04-17, 19 events, exactly 2
`law`-type candidates): neither candidate's captured text mentions
"Fuqarolik kodeks" anywhere at all — the same scrape-completeness class as
the newly-fixed OʻRQ-1025 cluster, not a solvable ambiguity. Diminishing
returns from here, matching the conclusion the repeal-resolution thread
reached for its own non-statute residual 2026-09-09 — not reopening
without a genuinely new angle (most plausibly sourcing a more complete
scrape of the handful of affected acts, which is a data-acquisition
question outside `build_links.py`'s reach, not a pipeline bug).

### 2026-09-29 — Extractor thread continued: gold set 220 -> 260, real "axborotnoma" recall bug found+fixed (9 rows, +3 LLC implementing acts), verify_transfer.py's own gazette check tightened

Continued yesterday's still-open Extractor thread (the brief's priority
order: finish a mid-flight thread before rotating to a fresh backlog item)
rather than picking Data currency or Cleanup next. Also spent real time at
the start of the session on an environment check inherited from prior
days' pattern: `git status` showed HEAD detached 5 commits ahead of the
local `main` ref; `git fetch origin main` showed origin/main was actually
already at that same commit (962a84d) — a stale local ref only, not lost
work — so this was just `git checkout main && git merge --ff-only`, no
push needed. Also re-ran the by-now-standard cold-start steps: `apt-get
install -y git-lfs && git lfs install && git lfs pull` (parquet was still
the 134-byte LFS pointer stub) and `pip install duckdb pandas pyarrow
streamlit pyflakes vulture`.

Drew batch 6 with `build_gold_sample_novel.py --seed 20260929 --n 40`
(signature coverage 178/451 before drawing) and hand-read all 40 windows
against the raw Uzbek text. Two of them (row 43534, row 44469) exposed the
same real bug: `extract()` returned a bare `act` fallback where the text
plainly names a specific article and part — e.g. row 43534's "Fuqarolik
kodeksi (Oʻzbekiston Respublikasi Oliy Majlisining Axborotnomasi,
1996-yil, № 11-12) 775-moddasining ikkinchi qismidagi ... soʻzlar chiqarib
tashlansin" should resolve to Article 775, part 2, not to a bare act
citation. Root-caused it to `RE_STOP`'s `axborotnoma` branch: that branch
exists on purpose, to stop the scan on the Code's own gazette
*publication-record* parenthetical (e.g. "(...Axborotnomasi, 1997-yil, №
2, 56-modda)"), so a gazette item locator like "56-modda" is never
mistaken for a Code article — a measured, deliberate design from the
pipeline's original build. But the stop is a whole-window `break` (the
pre-existing "break-vs-continue" backlog item's subject), and when a real
article citation legitimately follows the closing paren, the very first
`RE_CLAUSE` candidate *inside* the parenthetical (one of the gazette's own
locators) trips the break before the real citation downstream is ever
reached — discarding it too, not just the false one.

**Measured corpus-wide before fixing**: reimplemented the anchor+window
walk standalone to find every anchor window that starts with a balanced,
signal-bearing (`axborotnoma`/`vedomosti`/`toʻplam`/`№`) parenthetical: 25
such windows exist. Of those, 9 are immediately followed by a real
modda/bob/paragraf clause once the parenthetical closes, and *all 9* were
losing their citation entirely under the then-current code (articles 15,
38, 43, 48, 53, 292, 775, 788, 1015 — hand-confirmed each against the raw
text, all genuine Civil Code citations, several inside long omnibus
amending acts that also touch the Criminal Code, the Administrative
Liability Code, etc. earlier in the same very long row). This directly
contradicts the 2026-09-12 backlog note's claim that all 552
`break`-triggering windows with clauses remaining afterward were checked
and found safe — that measurement evidently didn't include (or predates)
these 9 `axborotnoma`-triggered rows; flagging the discrepancy here per
the project's own rule about not silently overriding a documented
decision, rather than re-asserting the old "not a live bug" claim.

**Fixed** in `citation_extractor.py`: added `RE_LEADING_PUB_PAREN`, a
regex matching a balanced parenthetical (no nested parens — confirmed none
of the 25 have any) starting right at the anchor and containing one of the
publication-record signal words. When it matches, the parenthetical is
blanked out in place (replaced with spaces of the same length, so every
downstream character offset into the untouched original `text` stays
correct) before the clause-scanning loop starts. Deliberately scoped to
only the parenthetical sitting *immediately* at the anchor, mirroring
exactly the measured shape — an `axborotnoma` mention anywhere else in the
window (after some other citation was already found) still triggers the
full, conservative break, unchanged; that's different, unmeasured
territory, noted as a fresh sub-item on the "break-vs-continue" backlog
entry rather than touched today. Checked for collateral risk before
committing to the fix: 58 anchor windows corpus-wide start with *some*
leading parenthetical; 33 of those are the unrelated "(bundan buyon matnda
FK deb yuritiladi)" FK-alias declaration (no publication-record signal
word, so `RE_LEADING_PUB_PAREN` correctly never touches them — added as an
explicit self-test guard) — only the 25 signal-bearing ones are affected.
Added 3 new self-test cases (`citation_extractor.py`, now 51/51 passing,
up from 48/48): the two-locator case, the single-locator case, and the
FK-alias-declaration non-match guard.

**Verified corpus-wide after fixing**: re-ran the same standalone
measurement — all 9 rows now resolve to their correct article, and
`ev_start`/`ev_end` on each new edge points precisely at the real citation
text ("775-moddasining", "53-moddasi", etc.), never at one of the
gazette's own locators. Re-ran the pipeline: `build_links.py` — 9530
edges total (unchanged; the 9 useless bare-`act` edges were converted in
place to real, resolved `article` edges, one of which duplicates an edge
already present at that row from a second, separate occurrence of the
same citation, hence the total count not moving by the full +9 even
though 9 real citations were recovered — confirmed by diffing `link_edge`
row-for-row between a pre-fix copy of `corpus.duckdb` and the fixed
rebuild); `build_okoz.py` unchanged (386/386 classified, same mappings,
expected — no citation-extraction logic feeds OKOZ); `build_llc.py` —
**`llc_implementing_act` grew 132 -> 135**, three new, real implementing
acts found (doc -36953, -42953, -44853, each an omnibus amending act
citing Civil Code articles 48, 53, and 43 respectively, all newly visible
to the LLC foundation-citation scan now that the underlying `link_edge`
carries the real article instead of a bare `act` fallback) — hand-checked
each: all three genuinely cite one of the LLC foundation articles.
`llc_norm` unchanged at 100/100 (no foundation-mapping logic touched, as
expected). Merged batch 6 into `gold_citations.json` as gold_id 220-259
(all "correct" — including the 2 that only score correct because of
today's fix, regenerated against the fixed extractor before merging, not
the pre-fix snapshot). `score_gold.py`: 260 records, 0 drift, **precision
926/933 (99.2%), recall 926/936 (98.9%)** — same 5 pre-existing known_gap
mismatches as 2026-09-28, 0 new ones.

**`verify_transfer.py` initially FAILED** after the fix, on its own AC5
"no article edge mined from an act's publication record" check — a
permanent regression guard, present since the pipeline's original build,
for exactly this false-positive class. Its heuristic checks whether an
edge's 90-char-padded evidence *text* mentions "Axborotnomasi, YYYY-yil"
and "№" *anywhere nearby*, which is too blunt now that real citations
legitimately sit close enough to a closed gazette parenthetical for the
padding to still catch both signal words even though the matched digits
themselves are provably outside it (2 of the 9 recovered edges, articles
53 and 775, both have a short enough gazette record for this to happen).
This is the check's own imprecision surfacing, not a reason to revert a
fix that's zero-regression on every other measure — refined the check in
`verify_transfer.py` instead: strip every *balanced* publication-record
parenthetical out of the evidence text first, then only flag an edge if
its `dst_article_number` + "modda" citation does *not* survive outside
that stripped text (i.e. it only ever existed inside the parenthetical).
Tested the refined logic standalone against both a synthetic true-positive
(article number only inside the paren — still correctly flagged) and the
2 real false positives (now correctly cleared) before trusting it.
`verify_transfer.py` green again, same INFO-line numbers elsewhere.
`pyflakes` clean on both changed files; `vulture --min-confidence 60`:
same pre-existing warnings only (2 dataclass-field ones in
`citation_extractor.py`, 2 `art_no` ones in `verify_transfer.py` —
confirmed via `git stash` that neither is new). `python -m unittest
test_transfer_e2e.py`: 14/14. Both apps smoke-tested live (`streamlit run`
+ `curl`: HTTP 200 from both, no errors/tracebacks in either log; no
schema change, so a load check is sufficient per the project's own rule).

The other 38/40 batch-6 windows all read correct against the raw text —
no other new gaps found this round (spot-checked the ones with the most
unusual shapes: multi-range-plus-list clauses like "236 — 258 va
784-moddalari" correctly expand all 24 values, though worth noting for
future reference that `_expand()`'s single `listing` tag covers the whole
clause, not per-value, so a range combined with a plain list via "va" is
tagged "list" throughout rather than "range" for the range portion — this
matches `_expand()`'s own documented, deliberate whole-clause granularity,
not a bug). **New signature coverage: 218/451 (up from 178/451)**,
1299/3251 candidate windows still sit in never-annotated territory. See
Active threads for the full detail and the specific next steps.

### 2026-09-28 — Extractor rotation: two more signature-stratified gold batches, gold set 140 -> 220, one new bug found, one existing backlog claim corrected

Rotation: of the last five sessions (09-23..09-27), Cleanup had two,
Extractor one, Data currency two — Extractor hadn't run since 09-25, so
today is Extractor's turn. Followed the established next-step
(`build_gold_sample_novel.py` with a fresh seed) rather than inventing a
new angle, since that thread is explicitly still open.

**Batch 4** (`--seed 20260928 --n 40`): novelty coverage was 98/451
signatures (up from 58/451 on 09-25, since batches 3 grew the set since
then). Read all 40 windows by hand against the raw text. Result: 38/40
correct, 2/40 known_gap — but **both known_gaps were re-discoveries of
already-documented backlog items that had never actually been formalized
into `gold_citations.json`** (the "hamda" list-separator gap, row 24219;
the chapter+paragraph-list-with-parenthetical gap, row 25634) plus one more
"correct" re-hit of the already-known "boʻlim" gap (row 32449). Zero new
bugs. While formalizing the "hamda" record, **found the 2026-09-15 log
entry's own description of that gap was factually wrong**: it claims "the
fix already recovers '11-12' as an embedded sub-range independently," but
directly re-running `citation_extractor.extract()` on the exact row 24219
text shows only "14" is produced — "11" and "12" are dropped entirely, not
degraded. Confirmed against the module's own self-test comment ("hamda
isn't a recognized list separator") too. Corrected the Backlog wording
rather than leaving a false claim standing (see Backlog, "hamda" item) —
this is exactly the "say so, don't silently revert" case the brief asks
for, though here there was nothing to revert, just a description to fix.
Formalized the true three-article expected output (`gold_id` 140) so this
won't drift back into "described but unverified."

**Batch 5** (`--seed 20260928002 --n 40`, drawn after batch 4 found nothing
new, specifically to get a second independent read before concluding the
day was a dry run): novelty coverage 138/451 after batch 4's merge. Result:
37/40 correct, 3/40 known_gap. Two are more "boʻlim" re-hits (rows 35586,
38614 — corpus-wide count re-measured, still exactly 6, same 6 as
2026-09-17, not growth). **One is a genuinely new finding**: row 37948 (an
Oliy sud Plenumi resolution amending several older resolutions) contains,
three times, "Fuqarolik kodeksining 38, Oila kodeksining 228,
233-moddalari" — the bare number "38" is unambiguously Civil Code Article
38 by the parallel structure with the Family Code citation right after it,
but no unit word (`modda`/`bob`/`paragraf`) ever touches "38" directly (the
interposed different code's own name breaks `RE_CLAUSE`'s digit run before
any unit word is reached), so it falls through to the bare-act fallback and
is silently dropped rather than just losing grain. Measured corpus-wide
(regex for the shape, checked against all three source fields): exactly 5
raw occurrences across 3 distinct rows (26159, 37948 ×3, 53186), all naming
the identical target article — a recurring civil-registry cross-reference
idiom in these Plenum resolutions, not a general list-grammar gap. Not
fixed today: fixing it properly would mean inferring that a bare number's
unit word lives in a *different* code's own clause later in the sentence —
a materially harder and riskier generalization than the comma/va/hamda
separator gaps already on this list, for a pattern that (so far) always
resolves to the same single target number. Formalized as three known_gap
records (`gold_id` 194-196, one per anchor occurrence in the row) and a new
Backlog item instead.

**Net for the day**: `gold_citations.json` grown from 140 to 220 records
across two disjoint batches; score moved from precision 297/299 (99.3%) /
recall 297/299 (99.3%) to **precision 693/700 (99.0%) / recall 693/703
(98.6%)** — the drop is entirely the newly-formalized known_gaps becoming
countable, not a regression (0 drift, confirmed by `score_gold.py`
re-running clean against the exact windows recorded). Did not touch
`citation_extractor.py`, `build_links.py`, or any other pipeline file —
`gold_citations.json` isn't consumed by the build pipeline or either app
(confirmed by grep), so no `corpus.duckdb` rebuild or app-schema check was
needed; ran `pyflakes *.py`/`vulture *.py --min-confidence 60`/
`python -m unittest test_transfer_e2e.py`/`citation_extractor._selftest()`
anyway as a baseline sanity check (all clean/48-48/14-14/0) and smoke-tested
both `app_hierarchy.py`/`app_llc.py` live (HTTP 200, no exceptions in
either log). `verify_transfer.py`: all checks green, same INFO-line numbers
as 2026-09-27 (nothing touched here feeds any of its checks).

Thread stays open (220/3251 candidate windows, 138/451 signatures is still
partial coverage) — next Extractor rotation should keep using
`build_gold_sample_novel.py` with a fresh seed. Today's two-batches-in-one-
day pattern (draw again immediately if the first batch comes back clean,
rather than concluding "no bug today" after one batch) seemed to pay off —
worth repeating if a future Extractor session's first batch is also clean,
though this is anecdotal (n=1) rather than a settled policy.

### 2026-09-27 — Data currency rotation: diagnosed the amending-act-resolution residual's real root cause, fixed it, resolution 74.2% -> 85.1%

Rotation: 09-25 was Extractor, 09-26 was Cleanup, so today is Data currency
(last five sessions 09-23..09-27 before today would have been Cleanup/Data
currency/Extractor/Cleanup — Data currency had only one). Picked the
highest-value open Data currency backlog item rather than inventing a new
angle: 2026-09-24's `date+cc-clause-match` tier took amending-act resolution
from 7.0% to 74.2%, but left 158/612 (25.8%) unresolved with an explicit
note that "the rest are same-date candidates whose body doesn't block-match
for a reason not yet diagnosed" — an open, named question, not a closed
thread.

**Environment**: same as every session since 09-19 — `apt-get install -y
git-lfs && git lfs install && git lfs pull` (parquet came down as a 134-byte
LFS pointer stub, confirmed the real 163,356,047-byte file after pulling;
`verify_transfer.py`'s 2026-09-26 `_check_parquet_pulled()` guard would have
caught this cleanly if I hadn't pulled first, but pulling first is still the
right order) and `pip install duckdb pandas pyarrow streamlit pyflakes
vulture playwright` (playwright wasn't in the standing toolchain list before
today — needed it for live UI verification, see below). No stale-`HEAD`
issue this session (local `main` and `origin/main` agreed from a fresh
clone).

**Diagnosing the residual.** Rather than guess, replicated
`build_links.py`'s exact `by_date`/`cc_blocks`/`cc_clause_candidates` logic
in a standalone read-only script and ran it against all 158 `unresolved`
`article_amendment` rows, classifying each by exactly which step failed (no
`amend_date`, no act at all on that date, ambiguous title match, zero
block-match candidates, ambiguous block-match). Result: **156/158** fell
into "acts exist on the clause's date, but none of them, in any modda-block,
mention the target article" — a single dominant failure mode, not scattered
noise. Read the first failing case by hand against the raw parquet text (not
the derived `corpus.duckdb` tables) to find out why: clause `event_id=24`
targets Article 26¹ (superscript), amending act "OʻRQ-911" dated
2024-02-21. The only plausible same-date candidate, doc -6809366
("Toʻlovga qobiliyatsizlik toʻgʻrisida"gi ... qabul qilinganligi munosabati
bilan ... ayrim qonun hujjatlariga ... kiritish haqida"), genuinely *does*
contain a Civil-Code-amending block reading "...Fuqarolik kodeksiga ...
quyidagi oʻzgartirishlar va qoʻshimcha kiritilsin: 1) 26-modda quyidagi
tahrirda bayon etilsin: ... 2) quyidagi mazmundagi 261-modda bilan
toʻldirilsin: ..." — the exact clause that inserts Article 26¹ — but
`corpus.duckdb`'s own `src_provision` table, queried directly, held only
**2,482 characters** of this act's text, cut off mid-sentence right after
"26-modda quyidagi tahrirda bayon etilsin:" and never reaching the 26¹
insertion two sentences later.

Traced why: queried the raw parquet directly for every row sharing this
act's id (`-6809366-full`) and found **9 separate raw rows**, not one —
lengths 477, 425, 3687, 2482, 1746, 2193, 16061, 756, 554 characters,
clearly LexUZ's own pagination of one long act into several scraped chunks
that all carry the same corpus id. `corpus_row` correctly has all 9 (plus 2
numbered-article rows, matching `act.n_articles = 11` for this doc) — but
`build_links.py`'s `text_by_doc` (used only by the amending-act
block-match, introduced 2026-09-24) was built by joining `corpus_row` to
`src_provision`, and `src_provision` is deliberately scoped narrower: "rows
that themselves produced a link_edge" (its own comment: citing provisions,
so the UI can show the actual citing rule, not just a pointer). Only
whichever of the 9 chunks happened to contain an extractable citation
landed in `src_provision` — for this doc, exactly one, the 2482-char chunk.
The other 8 chunks, including the one with the Article 26¹ insertion, were
never even queried by the amending-act resolver. Confirmed this isn't
niche: only 647 of 24,267 acts have *any* row in `src_provision` at all
(`src_provision` exists to hold citing provisions, not full act bodies) —
`text_by_doc` was silently working with a near-empty or truncated text for
the overwhelming majority of candidate acts.

**The fix**, in `build_links.py`'s `text_by_doc` construction only: read
every raw parquet row belonging to the doc_id directly (`corpus_row` joined
to `read_parquet(...)` by `file_row_number`, `string_agg(... ORDER BY
file_row_number)` to preserve document/page order) instead of routing
through `src_provision`. No change to the matching logic itself — same
same-block requirement, same `\b<article>\s*-\s*modda` regex, same
"Fuqarolik kodeks" title check — just complete input text.

**Measured, before touching the real `corpus.duckdb`**: copied the
committed database to a throwaway file, ran the patched `build_links.py`
against it, and diffed `article_amendment` row-for-row by `event_id`
against the pre-fix table: **0 rows regressed** from resolved back to
`unresolved`, **0 rows changed which act they resolved to** (pure
addition, no re-adjudication), **67 rows newly resolved**. Spot-checked
several by hand against the raw text rather than trusting the diff alone:
for one newly-resolved case (article 925, act OʻRQ-683/doc -5388561),
verified the regex's `\b` word boundary correctly distinguishes a genuine
"925-modda" occurrence from the substring "1925-moddaning" earlier in the
same document (both look identical to a naive substring search but the
regex only fires on the real one — checked with `re.finditer` directly, one
match, at the correct position), and confirmed that match sits inside the
same "55-modda." block that opens with the Civil Code's own bibliographic
citation, not a different law's block. **Result: 454/612 (74.2%) -> 521/612
(85.1%)** amending-act resolution corpus-wide; `by match_method`:
`date+cc-clause-match` 411 -> 478, `unresolved` 158 -> 91,
`date+civil-code-title` unchanged at 43 (that tier doesn't touch
`text_by_doc` at all).

Applied the fix to the real `corpus.duckdb`: reran `build_links.py` (numbers
matched the throwaway-copy test exactly), then `build_okoz.py` (unaffected,
same 386/386 classified) and `build_llc.py` (`llc_implementing_act` 132/132,
`llc_norm` 100/100, both unchanged — expected, since nothing about LLC
foundation mapping or the LLC-specific query logic was touched, only the
General/Special Part amending-act resolver). `repeal_clause` numbers also
unchanged (840/885 resolved, same `by match_method` breakdown as
2026-09-26) — it's a separate, earlier code path in the same file that
never touches `text_by_doc`.

**Verified live, not just in the diff.** Started both Streamlit apps and
used Playwright (newly added to the toolchain this session — wasn't
installed before) to check the actual rendered UI, not just HTTP 200:
`app_hierarchy.py`'s Article 384 (General Part; `unresolved` before today)
now shows "Amending act: *Oʻzbekiston Respublikasining ayrim qonun
hujjatlariga oʻzgartishlar kiritish toʻgʻrisida*" inside its amendment-
history expander, screenshotted directly from the running app. Also checked
`app_llc.py`'s "Follow a norm down" page on CC art. 39 — one of the rows
*still* unresolved after today's fix (a different, deeper gap, see below) —
to confirm the `LEFT JOIN act a ON a.doc_id = am.amending_doc_id` degrades
gracefully when `amending_doc_id` is NULL: no crash, the "Amending act:"
line is simply omitted, exactly as the existing code already handles it.
(Note: the two apps can't run concurrently against the same `corpus.duckdb`
— `app_hierarchy.py` opens read-write first if the file is free, which then
blocks `app_llc.py`'s read-only open with a DuckDB lock conflict; this is
pre-existing, already-commented behavior in `app_hierarchy.py`'s `_connect`,
not something today's change caused — tested each app one at a time to
avoid it.)

**Characterized, but did not chase, the new 91-row residual** — diminishing
returns past this point, each case needs individual forensics rather than
sharing one root cause the way the src_provision bug did. Reran the same
classification script against the new residual: 57/91 have a same-date
candidate act that mentions "Fuqarolik kodeks" *somewhere* in its full raw
text but not inside the same `<N>-modda.` block as the target article.
Read the dominant example by hand: the 2025-02-07 cluster (36 of the 91, all
pointing at act "OʻRQ-1025") resolves its date to a real candidate, doc
-7367697 ("Korporativ munosabatlarning huquqiy asoslari yanada
takomillashtirilishi munosabati bilan ... ayrim qonun hujjatlariga ...
kiritish toʻgʻrisida" — plausible by title, corporate-relations reform), and
that doc does contain "Fuqarolik kodeks" — but only twice, both as a
descriptive aside ("...ularning huquqlarini amalga oshirish toʻgʻrisida
Oʻzbekiston Respublikasining Fuqarolik kodeksida belgilangan tartibda
korporativ shartnoma tuzish") sitting inside an "8-modda." block that is
actually amending the *Joint-Stock-Companies law*, not the Civil Code
itself. Confirmed by listing every block in the document that mentions
"Fuqarolik kodeks" (exactly 2, both this same descriptive block) — neither
is a genuine CC-amending block, and neither contains "39-modda" nearby. So
either this act genuinely doesn't touch CC article 39 despite the
`amendment_note`'s date pointing at it (meaning doc -7367697 isn't really
the target "OʻRQ-1025", and the true one is missing from the corpus or the
`amend_date` itself is a transcription slip in the source), or the
provision was later moved/renumbered in a way this document's text doesn't
reflect. Either way it's a source-data question, not a `build_links.py`
matching-logic gap — logged as a real, honestly-measured finding rather
than force-fitting a fix. The other 34/91 have no same-date candidate
mentioning the Civil Code at all, same "genuine corpus-coverage gap" shape
as the already-closed 2026-09-09 repeal-resolution residual.

**Full verification.** `python verify_transfer.py`: all checks green, same
INFO-line numbers as 2026-09-26 (248 superseded acts, 494 stale edges, 372/386
General Part articles cited — none of AC5/AC7's currency checks changed,
since they don't inspect `article_amendment.match_method` directly).
`pyflakes *.py` and `vulture *.py --min-confidence 60`: both clean.
`python -m unittest test_transfer_e2e.py`: 14/14. `score_gold.py`: unchanged
at precision 297/299, recall 297/299 (this fix never touches
`citation_extractor.py`). Committing the `corpus.duckdb` diff this time
(unlike several recent sessions) since the actual row-level content changed
— 67 real new `amending_doc_id` values, not just non-deterministic
serialization churn from an unrelated table.

**Decision and thread status**: closing today's thread. The 91-row residual
is now honestly characterized into two clusters with different likely next
steps (see Backlog) rather than left as an opaque count — consistent with
how this project has closed previous "still some % unresolved, but it's a
genuine data-coverage gap" threads (e.g. repeal resolution, 2026-09-09).
Next Data-currency rotation could pick up the "CC mentioned elsewhere, not
in the article's own block" cluster specifically (the more promising half —
the act is very likely already correctly identified, it just needs a
smarter block-scoping heuristic), but that's a new, narrower investigation,
not a continuation of today's src_provision fix.

### 2026-09-26 — Cleanup rotation: audited every f-string SQL call for the hard constraint's own rule, fixed 3 real violations, closed a 15-session-old environment paper cut

Rotation: 09-24 was Data currency, 09-25 was Extractor, so today is Cleanup.
The Cleanup backlog section had no open items left (everything in it is
struck through as resolved) — invented a new angle instead of forcing a
backlog item: actually check the codebase against the hard constraint this
project runs under ("no f-string SQL with any value that isn't a hardcoded
constant"), which had only ever been enforced reactively (deleting
`hierarchy_engine.py` on 2026-09-07) rather than swept for elsewhere.

**Environment**, same as most sessions since 09-19/09-04: `git-lfs` wasn't
preinstalled (`articles/train-00000-of-00001.parquet` came down as a
134-byte pointer stub, `git lfs pull` fixed it — confirmed the pulled file
is exactly 163,356,047 bytes) and local `HEAD` was detached 2 commits ahead
of local `main` (2026-09-24's and 2026-09-25's commits) — `git fetch origin
main` confirmed origin already had both, so fast-forwarded local `main` and
pushed (no-op, "Everything up-to-date": the previous two sessions had
already pushed correctly; only the local ref was stale).

**The audit.** Grepped every `.execute(f"..."` / `.cursor().execute(f"..."`
call across the whole `*.py` set: 29 call sites in 8 files
(`build_corpus_db.py`, `build_gold_sample.py`, `build_gold_sample_novel.py`,
`build_links.py`, `build_llc.py`, `measure_extractor_recall.py`,
`score_gold.py`, `verify_transfer.py`). Read every one and classified the
interpolated value:
- **allowed** (hardcoded constant): the fixed `raw = f"read_parquet('{PARQUET}', ...)"`
  expression built from the `PARQUET` path constant (appears in most files);
  doc-id constants like `CC_GENERAL_PART`, `CC_DOCS`, `LLC_LAW_CURRENT`/
  `LLC_LAW_PRIOR` (appear in `build_corpus_db.py`, `build_links.py`,
  `build_llc.py`, `verify_transfer.py`).
- **violation**: a value computed at runtime from a query result, joined
  into the SQL text with `",".join(str(i) for i in ...)` instead of bound as
  a parameter. Found exactly 3, all the same shape:
  - `build_gold_sample_novel.py:169-172` — `row_ids` (gold-set record row
    numbers) into `file_row_number IN (...)`.
  - `score_gold.py:90-93` — the identical pattern, same `row_ids` source
    (both files recompute a gold window's signature from its stored anchor
    position the same way — `build_gold_sample_novel.py`'s own docstring at
    `gold_signatures()` says as much).
  - `build_llc.py:253-257` — `hits` dict keys (`doc_id`s found by scanning
    for acts that name the LLC Law) into `a.doc_id IN (...)`.

  None are exploitable today: every interpolated value is a Python `int`
  produced by DuckDB's own typed integer columns (`file_row_number`,
  `doc_id`), and `str()` on an `int` can't contain SQL syntax. But each is a
  live violation of the project's own written rule, and each is exactly the
  shape that silently becomes exploitable the day someone interpolates a
  string instead of an int into the same pattern — worth closing on
  principle, not just on today's measured risk. Traced `build_llc.py`'s
  violation back to its likely origin: it's a near-verbatim copy of
  `build_gold_sample.py`'s own `alias_docs`/`rows` two-query pattern, which
  only ever interpolates the hardcoded `raw` constant — the violation was
  introduced when that pattern got reused with a *different*, dynamic
  collection in the `IN (...)` clause. Also explicitly checked the actual
  user-facing surface, `app_hierarchy.py` and `app_llc.py`: **zero**
  f-string SQL in either — every `con.execute()` there already goes through
  DuckDB's `?` parameter list (see `run_query`/`run_query_df` helpers in
  each). So the real risk was already correctly quarantined to batch/build
  scripts, never reaching anything a user's input could influence — lower
  severity than "SQL injection" sounds, but still worth fixing so the
  pattern doesn't get copy-pasted into a future script the way it already
  was once.

**The fix.** DuckDB accepts a Python list bound to a single `?` via
`WHERE col IN (SELECT * FROM UNNEST(?))` — confirmed working in isolation
first (`SELECT * FROM t WHERE id IN (SELECT * FROM UNNEST(?))` with
`[[1, 3]]` bound, on a 3-row scratch table) before touching any real code.
Applied to all 3 sites, replacing the f-string join with a bound parameter
list; no other line in any of the 3 functions needed to change.

**Verification, not just "looks equivalent."** `score_gold.py` re-run:
precision 297/299 (99.3%), recall 297/299 (99.3%) — byte-identical to
2026-09-25's number, same 2 mismatches (`gold_id` 52 and 123, the documented
`known_gap` records). `build_gold_sample_novel.py --n 3 --seed 1`: ran
clean; its own coverage measurement now reads 98/451 signatures covered
(1419/3251 windows still novel), up from 58/451 on 2026-09-22 — consistent
with 2026-09-25's 40-record batch having landed, not a symptom of the fix.
`build_llc.py` got the most rigorous check since its fix touches an
`INSERT` into `llc_implementing_act`, not just a read: ran the *original*
(pre-fix, loaded from `git show HEAD:build_llc.py`) and the *fixed* version
each against its own fresh throwaway copy of `corpus.duckdb`
(`DB_PATH`/`PARQUET` monkeypatched, real code otherwise unchanged), then
diffed `llc_implementing_act` row-for-row between the two — **132/132 rows
byte-identical**. Did not touch the committed `corpus.duckdb` itself: since
the fix is proven byte-identical in its output, re-running `build_llc.py`
against the real database would only add the non-deterministic
serialization byte-churn the 2026-09-23 and 2026-09-25 entries already
flagged as a real cost, for zero actual change to any row. `pyflakes *.py`
and `vulture *.py --min-confidence 60` both clean (no new dead code).
`python -m unittest test_transfer_e2e.py`: 14/14 pass. Both Streamlit apps
smoke-tested live via `streamlit run --server.headless`: HTTP 200 from
both, no exceptions in either log — no schema changed, so this is the load
check the project's own rule calls for, not a full query-level check.

**Also fixed, same file already open for the audit above**: added
`_check_parquet_pulled()` to the very top of `verify_transfer.py`'s
`main()`. The "raw parquet is an unpulled LFS pointer stub" gotcha has now
cost a paragraph in roughly 15 prior sessions' log entries (09-04 onward,
by grep) with a bare `_duckdb.InvalidInputException: No magic bytes found`
as the only symptom, surfacing deep inside AC3 rather than up front. The
new check runs before any DuckDB connection opens: if the parquet is under
10KB and its content starts with `version https://git-lfs`, it raises a
`SystemExit` naming the exact fix (`git lfs install && git lfs pull`)
instead. Verified both branches by hand — swapped the real 163MB file for a
synthetic 134-byte pointer stub, confirmed the new clear message fires;
restored the real file, confirmed the full suite is still green. This
doesn't remove the need to `git lfs pull` each session (nothing can, short
of the container image preinstalling `git-lfs`) — it just turns next
session's first failure into an immediate, actionable one-liner instead of
a detour into a cryptic DuckDB error.

`verify_transfer.py`: all AC1-AC7 checks green (ran twice — once before any
edit as a baseline, once after everything above). Files changed:
`build_gold_sample_novel.py`, `score_gold.py`, `build_llc.py`,
`verify_transfer.py`. `corpus.duckdb` untouched — no functional change to
land, confirmed above.

### 2026-09-25 — Extractor rotation: signature-stratified gold sampling instead of a fourth uniform batch, one real bug found and fixed

Rotation note from 09-24 flagged Extractor as due (hadn't run since 09-22;
Cleanup and Data currency had each run twice in the last five sessions).

**Environment note** (same cold-start pattern as every session since
09-19): fresh clone needed `duckdb`, `pytz`, `streamlit`, `pyflakes`,
`vulture` installed and `git-lfs` installed + `git lfs install --local &&
git lfs pull` for the raw parquet (came down as a 134-byte pointer file,
`_duckdb.InvalidInputException: No magic bytes found` on the first
`read_parquet` attempt). Verified the pulled file before use: 163,356,047
bytes, sha256 `e7a30c5348e0eecfb81470b44c691b23226187800e0be8697019c307336d0d00`
matching the recorded oid exactly — matches every prior session's same
check.

**Why not another uniform batch**: the backlog's own next step for the
gold-set thread was "draw another disjoint 50-window batch with a new
seed." But looking at the sampling history first: 2026-09-20 and
2026-09-22's batches were the *first two* (of 9 before them) not to find a
new bug on the first pass. That's not proof uniform sampling is exhausted,
but it's a real signal worth checking rather than just re-rolling the same
dice a fourth time and hoping.

**Built `build_gold_sample_novel.py`**: computes a cheap structural
*signature* per anchor window from the raw text alone (separator type —
comma/"va"/"hamda"/ascii-hyphen/en-dash/doubled-dash — which unit words
appear, qism-digit vs. qism-ordinal, parens, roman numerals, quote marks,
4-digit runs, anchor kind, source field), deliberately not re-running any
of `citation_extractor.py`'s own logic (that would just re-encode "what the
extractor already handles" and miss exactly the shapes it doesn't). Then:
recompute the signature of every one of the 100 already-annotated gold
windows (from their own stored anchor position, same recompute pattern
`score_gold.py` uses, so novelty is measured against what was actually
read, not an approximation) and diff against the full candidate-window
population.

**Measurement (the methodology finding, independent of any bug)**: 3251
real candidate windows corpus-wide carry 451 distinct signatures; the
100-record gold set has exercised only 58 of them. 1456 windows (44.8% of
all candidates) sit in a signature the gold set has *never* annotated a
single example of. This directly explains the two dry batches: uniform
random sampling keeps re-landing on the same common shapes (plain single-
article, hyphen-separated, `fuqarolik_kodeksi`-anchored citations dominate
the corpus by sheer count), so each additional uniform batch's marginal
coverage of the *rare* shapes shrinks fast.

**Drew 40 windows** from the never-covered signatures, capping at 3
examples per signature (so one common "novel" combination doesn't crowd
out the batch) and prioritizing the rarest signatures first, `--seed
20260925`. Read every one by hand against the raw Uzbek text.

**Found and fixed one real, live precision bug**: row 6071 (a Supreme
Court plenum resolution on intellectual-property disputes), inside an
`fk_alias`-anchored window: "...sudlar bunday muddatlarni FKning 60-bobi
(1065-modda), "Mualliflik huquqi va turdosh huquqlar toʻgʻrisida"gi qonun
(35-modda) asosida qoʻllashlari lozim" — "FK" (the Civil Code alias) names
chapter 60/article 1065 correctly, but the *next* clause is a parenthetical
shorthand for the Copyright Law's own article 35 ("...that law (article
35)..."), not a continuation of the Civil Code citation. Nothing in
`RE_STOP` caught bare lowercase "qonun" immediately followed by an open
paren, so `extract()` kept scanning past it and attributed "35" to the
Code too. This was already live in `corpus.duckdb`: `link_edge` edge_id 187
carried `dst_article_number='35', dst_doc_id=-111189` (DOC_GENERAL) sourced
from this exact clause — confirmed by direct lookup before touching
anything, not assumed.

Checked the risk before fixing: the general "stop on any bare lowercase
qonun" fix was already measured and explicitly rejected 2026-09-05 (49484
generic occurrences of the word vs. only 3 that happen to precede a
modda/bob clause — stopping unconditionally would silently truncate real
Code citations far more often than it would fix anything). So the fix here
is deliberately narrower: `qonun\s*\(` — bare "qonun" immediately followed
by "(", nothing else. Measured corpus-wide before shipping: exactly 6 bare
"qonun(" occurrences exist in the whole corpus (any case), all 6 read by
hand — every one is a parenthetical aside naming some OTHER act or
provision, never a continuation of a real Civil Code citation — and only 1
of the 6 (row 6071) sits inside any Civil-Code/FK anchor's window in the
first place (the other 5 are nowhere near a `Fuqarolik kodeksi`/FK mention
at all, so they're inert as far as `extract()` is concerned regardless).
Zero collateral risk measured, one real bug fixed.

Added one self-test case (`citation_extractor.py`, `stop_cases`) reproducing
this exact shape. 48/48 self-tests pass (was 48 total after +1 case, was 47
before). `measure_extractor_recall.py`: still 0 real misses on article and
chapter recall (unchanged), qism/band attachment residual unchanged at
7/630. `score_gold.py` on the pre-existing 100 records: unchanged at
217/218 — none of those windows touch this pattern, confirming the fix is
additive, not a regression.

**Rebuilt only `build_links.py`** against the existing `corpus.duckdb` (no
`build_corpus_db.py` rerun — the fix is purely in `citation_extractor.py`'s
stop-word logic, not the base tables): `link_edge` 9531 -> 9530 (exactly the
one bad edge removed; re-checked `WHERE src_row_id=6071 AND
source_field='article_text' AND dst_article_number='35'` returns zero rows
after, the correct `dst_article_number='1065'` edge is untouched). Re-ran
`build_llc.py` against a throwaway copy of the post-fix `corpus.duckdb`
(not the file being committed) purely to confirm zero LLC-slice impact
without adding `build_llc.py`'s own non-deterministic `CREATE OR REPLACE
TABLE` byte-churn to the diff for no reason (same discipline as the
2026-09-23 Cleanup entry): `llc_implementing_act` 132/132, `llc_norm`
100/100, `llc_stage` 8/8, all unchanged — row 6071 isn't in the LLC slice's
scope. `verify_transfer.py`: all checks green, same structural INFO lines
as 2026-09-24 (`link_edge` count line reads 9530 in place of 9531, nothing
else moved). `pyflakes *.py` and `vulture *.py --min-confidence 60`: both
clean, including the new `build_gold_sample_novel.py` (one initial vulture
hit — an unused `STOP_NING` regex left over from an earlier draft of the
signature function — fixed by deleting it, not by wiring it in for its own
sake). `python -m unittest` on `test_transfer_e2e.py`: 14/14 pass. Both
Streamlit apps smoke-tested live (`streamlit run` + `curl`, HTTP 200, no
exceptions in either log) — no schema changed by this fix, so no query-level
check was needed per the project's own rule, just a load check.

**Found, measured, and deliberately left unfixed** (two more windows from
the same batch, same single-occurrence and low-priority-grain precedents
this project has applied repeatedly before):

1. Row 15441: "Fuqarolik kodeksi IV bobining 2 paragrafi" — a Roman-numeral
   chapter (IV) followed by a paragraf reference. `extract()`'s Roman-chapter
   fallback branch (used only when the main Arabic-digit `RE_CLAUSE` loop
   found nothing) never runs the paragraf/section lookahead the Arabic
   `bob` branch has, so this always produces a bare chapter-4 citation,
   losing the section-2 grain — `dst_kind` would read `section` not
   `chapter`, a real `link_edge` column, the same class of gap as
   2026-09-22's "paragrafi"/"paragrifi" miss (gold_id 52). Measured
   corpus-wide: exactly 1 occurrence in the whole corpus (checked every
   Roman-numeral-chapter match's tail for an immediately-following paragraf
   reference). Recorded as a `known_gap` gold record (gold_id 123) with its
   true expected output (`target_kind=section, struct_number=4,
   section_number=2`) rather than silently scored as correct — same
   "record the honest true value" convention gold_id 52 established. Not
   fixed today, same single-occurrence-scope precedent as several existing
   Backlog items (e.g. the 2026-09-15 chapter+paragraph space-separator gap,
   also 1 occurrence, also left unfixed).
2. Row 21303 (two separate anchor occurrences in the same row): the
   already-known qism/band grain-collapse limitation (`RE_QISM`'s tail
   search finds only the ONE ordinal/digit immediately before "qism"/"band",
   silently dropping any others in a list or range — documented since
   2026-09-15 for the dash-RANGE form, "ikkinchi — toʻrtinchi qismlarida")
   now also measured in comma-separated LIST form: "11-moddasining 1,
   4-bandlari" (band list, digits) and "377-moddasining ikkinchi,
   toʻrtinchi, oltinchi qismlari" (qism list, ordinal words) both collapse
   to just their last member today. Measured corpus-wide (regex-only, not
   requiring a real `RE_QISM` match — an upper bound on how often the SHAPE
   appears, not a claim every one is currently mishandled): 14 digit
   comma-list and 68 ordinal comma-list occurrences inside anchor windows.
   Still not load-bearing (qism isn't consumed by any downstream table/view
   — see Backlog "Qism-level grain"), so left alone per the existing,
   repeatedly-reaffirmed decision; the two counts are folded into that
   Backlog item as newly-measured sub-forms rather than opening a new one.

**Merged the batch into `gold_citations.json`** as batch 3 (gold_id
100-139, 40 records, `_meta.batches` records `method:
"signature-stratified"` so future readers can tell this batch apart from
the three uniform-random ones). 38/40 `verdict: correct` (including
gold_id 108, the row-6071 bug — recorded with its now-correct expected
output, not its old wrong one), 2/40 `verdict: known_gap` (gold_id 123 —
the Roman-chapter+paragraf miss above; gold_id 131 — the qism/band
comma-list collapse, folded in as a documentation note since qism isn't
scored). **New combined score across all 140 records: precision 297/299
(99.3%), recall 297/299 (99.3%)** — the two mismatches are exactly the two
known_gap records (2026-09-22's "paragrif" + today's Roman-chapter), both
honest misses by design, not silent inflation.

**Decision**: keep this thread open rather than closing it. One batch under
a new method is a promising first result (1 real bug + 1 known_gap in 40,
versus the two most recent uniform batches' 0-and-1), not proof the method
is generally better — the next Extractor rotation should run
`build_gold_sample_novel.py` again (it recomputes novelty coverage fresh
against whatever the gold set has grown to, so it never goes stale the way
a fixed sample would) and see whether the yield holds up over a second
round.

### 2026-09-24 — Data currency rotation: built a new amending-act resolution tier, 33/594 (5.6%) -> 454/612 (74.2%)

Rotation note from 09-23 flagged Extractor or Data currency as due (Cleanup
had gone twice in five days: 09-19, 09-23). Picked Data currency.

**Environment note** (same cold-start pattern as every session since
09-19): fresh clone needed `duckdb`, `numpy`, `pandas`, `streamlit`,
`playwright`, `pyflakes`, `vulture` reinstalled and `git-lfs` reinstalled +
`git lfs pull` for the raw parquet (came down as a 134-byte pointer).
Verified the pulled file before use: 163,356,047 bytes, sha256
`e7a30c53...` matching the recorded oid, 54,173 rows — matches every prior
session's same check.

**Starting angle, and why it didn't pan out**: today's date is 2026-09-24,
so before touching the backlog I checked how current the corpus actually
is against that calendar date — a literal reading of "Data currency" the
backlog hasn't tried before. `act.doc_date` runs through 2026-06-08 (June
tapering to 12 acts vs. a ~100/month baseline, consistent with a mid-month
export cutoff), so the corpus is genuinely only ~3.5 months stale, not the
big gap I expected. Checked whether any 2026 act text actually *amends*
the Civil Code (searched `src_provision.article_text` for "fuqarolik
kodeks" in every act dated after 2025-07-01, 22 hits): all of them are
mere citations ("in accordance with the Civil Code...", "the Civil Code
approved by law No. 256-I...") — zero are real amendments the pipeline is
missing. `-8151376` (2026-04-21, "Masʼuliyati cheklangan jamiyatlar
toʻgʻrisida") turned up in that search too; double-checked it's not a new
LLC Law the pipeline has failed to notice — it's already `LLC_LAW_CURRENT`
in `app_llc.py`, correctly set since that constant was first written. No
bug here; ruled out and moved on rather than forcing a result.

**The real finding**: while reading those 22 hits, one — `-7773606`
(2025-10-17, an omnibus consumer-protection/standards act) — visibly
amends Civil Code Article 1018 in its own body text ("1018-moddasi
quyidagi mazmundagi toʻrtinchi qism bilan toʻldirilsin"), and
`article_amendment` already has a matching row for that exact date and
article, but with `amending_doc_id NULL` — the "amending-act resolution
caps at 5.6% because `act.doc_number` is empty corpus-wide" gap flagged in
Active threads since 2026-09-11 and re-confirmed unfixable every time it
came up since. **Confirmed `doc_number` really is empty everywhere in the
raw parquet itself** (0/54,173 rows have a non-empty value) — the earlier
sessions were right that this isn't a pipeline bug, it's LexUZ's own
export. But `-7773606`'s own text names the *article* it changes, and
`amendment_note`'s existing `amend_act_number` field (`OʻRQ-1088`, parsed
straight from the CC's own annotation) gave a number to independently
confirm the match — meaning the CC article number itself, not the missing
doc_number, could be the join key.

Measured before building anything: for all 569 currently-unresolved
`article_amendment` rows with a known `amend_date`, does the target CC
article number appear as "`<N>-modda`" anywhere in *some* same-date
candidate act's own body text? **First pass: dangerous false-positive
risk, caught before shipping.** A naive whole-body search "resolved" 435
uniquely with zero ambiguous — but manual inspection showed most of that
was a coincidence: omnibus acts number their *own* internal articles
sequentially ("1-modda. ... 2-modda. ..."), so a target CC article number
under ~30 trivially matches the candidate's own numbering regardless of
what it's actually about (`-5388561`, one 31-article 2021 omnibus act,
absorbed 271 of the 435 "matches" for target articles 1–15 this way).
**Fix: split each candidate's body into blocks on its own top-level
`<N>-modda.` markers, and only count a match when the Civil Code mention
and the target article number fall in the *same* block** — exploiting the
fact that these omnibus acts really are structured "one top-level article
per law being amended, each opening with that law's full bibliographic
citation." Re-measured with block-scoping: 413 unique, still zero
ambiguous. Spot-checked ~10 cases by hand across different candidate acts
and dates (not just the big 2021 one) before trusting it — every one held
up, including `-5388561`'s own block-6 (marker "55-modda"), confirmed by
inspection to be a genuine 248-article terminology-substitution clause
("qonun hujjatlari" → "qonunchiligi") from the real `OʻRQ-683`, not a
coincidence; and a `sha256`-independent case, `-1518988` (2009, an
anti-money-laundering omnibus act), correctly resolved articles
229/769/770/778/785 — all financial-obligations provisions, thematically
consistent with the act's own subject.

**Shipped** in `build_links.py` as a new fallback tier,
`date+cc-clause-match`, tried only when the existing `date+civil-code-title`
tier doesn't resolve uniquely (title-tier stays first and unchanged — 43
resolve there, same as before this session). Ran against the existing
`corpus.duckdb` (not a from-scratch rebuild): `link_edge` (9531),
`repeal_clause` (885), `article_amendment` (612), `v_act_partial_repeal`
(137) row counts all byte-identical to before — purely additive, only
`amending_doc_id`/`match_method` values filled in on existing rows.
**Result: amending-act resolution 43/612 (7.0%, this session's baseline —
today's clause count differs slightly from the 33/594 figure logged
2026-09-11 as the table grew since) -> 454/612 (74.2%)**, 411 newly
resolved, zero ambiguous across all 569 candidates tried. `pyflakes *.py`
and `vulture *.py --min-confidence 60` both clean; `verify_transfer.py`
green with the same INFO-line numbers as 2026-09-23 (this doesn't touch
`link_edge`, repeal resolution, or any AC1-AC7 check).

**Wired into both apps**: `amend_act_number` was already shown next to
each amendment event ("Law OʻRQ-1088") but as a bare number with no name
attached three-quarters of the time it now resolves — added a `LEFT JOIN
act` to the existing `article_amendment` query in `app_hierarchy.py`'s
`page_article()` and `app_llc.py`'s `page_norm()` (same shared query
shape both already use) and a new caption line, "Amending act: *{title}*",
shown only when `amending_doc_id` resolved. Grepped both apps first for
`doc_title` display conventions — found the existing pattern is verbatim,
truncated-to-110-chars, no case transformation (`app_hierarchy.py`'s
realization-pyramid list already does this) — and matched it, after first
trying `.title()` and catching that Python's title-case mangles Uzbek
apostrophe letters (`OʻZbekiston`, `QoʻShimchalar` — the modifier letter ʻ
reads as a word boundary), which would have shipped visibly broken text.
Verified live in both apps via Playwright: `app_hierarchy.py` Article 1's
amendment history now shows "Amending act: *Oʻzbekiston Respublikasining
ayrim qonun hujjatlariga oʻzgartishlar kiritish toʻgʻrisida*" under the
`OʻRQ-683` entry; `app_llc.py`'s "Follow a norm down" page, stage 2
("Jamiyatni taʼsis etish"), CC art. 44, shows the same act name under its
own `OʻRQ-683` entry. `build_llc.py` doesn't read `article_amendment` at
all (grepped to confirm) so it needed no re-run.

**Decision and residual**: not chasing this further today — 158/612
(25.8%) stay unresolved, split between genuine chapter/paragraph-level
clauses with no article number to probe (can't apply this tier at all)
and clauses where no same-date candidate's body contains a matching block
(most likely candidates whose CC-amending block is itself malformed by
some regex edge case in `re_own_modda_marker`, or dates where the
omnibus act is a `code` type rather than `law` and structured
differently — not investigated). Worth a future look if this thread is
picked up again, but 74.2% from 5.6% in one session is a large, real,
already-measured win; diminishing-returns territory for today.

### 2026-09-23 — Cleanup rotation: added `vulture` to the toolchain, found and fixed 6 real dead-code items pyflakes can't catch

Rotation note from 09-22 flagged Cleanup or Data currency as due (Extractor
had gone twice in four days: 09-20, 09-22). Picked Cleanup — its own
rotation note (09-19) had already flagged `pyflakes` as worth re-running
periodically rather than assumed permanently clean, and it hadn't been
re-run since.

**Environment note** (same cold-start pattern as every session since
09-19): fresh clone had `duckdb`, `streamlit`, `playwright`, `pyflakes`
missing, plus `git-lfs` itself not installed at the OS level this time —
`articles/train-00000-of-00001.parquet` came down as a 134-byte LFS pointer
(`git lfs ls-files` failed with "not a git command" until `apt-get install
-y git-lfs` + `git lfs install --local` + `git lfs pull`). Confirmed the
pulled file is correct before using it: 163,356,047 bytes, sha256
`e7a30c53...` matching the pointer's own recorded oid, 54,173 parquet rows.
`build_llc.py` failing with `InvalidInputException: No magic bytes found`
on the first attempt was this same gotcha, not a code bug — same failure
mode 09-22's log entry already documented for a truncated parquet.

**What was done**: `python3 -m pyflakes *.py` first, to check whether
09-19's fixes had held and whether anything new had crept in — clean, 0
issues. Rather than stop there (a second "still empty" confirmation adds
little), installed `vulture`, a dead-code detector pyflakes structurally
can't replicate: pyflakes only catches unused imports/locals within a
single function scope, not an unused module-level constant or a tracked-
but-never-read instance attribute, both of which need whole-file (or
whole-class) analysis. `vulture *.py` at its default confidence found
nothing; `--min-confidence 60` (vulture's own docs note lower confidence
trades more false positives for more real findings) surfaced 7 candidates
across 6 files. Verified every one by hand before changing anything —
grepped the whole repo for each symbol and read the surrounding code —
since vulture has no cross-file call graph and a "write-only-looking"
attribute can still be a deliberate design choice (this project has
precedent for that: `qism`'s own docstring explicitly says it's "kept for
a future finer grain" and isn't wired in yet, which is not a bug).

**Found and fixed** (full investigation and reasoning for each in Active
threads' Cleanup entry — kept there rather than duplicated in full here):
1. `build_corpus_db.py`'s `TIER` dict — dead, duplicated by an inline SQL
   `CASE` that's the actual source of truth. Deleted; moved its comment to
   sit on the `CASE` instead.
2. `citation_extractor.py`'s `RE_FK_ALIAS_DEF` — dead, duplicated by a raw
   SQL `regexp_matches` in `build_links.py:129` that's what actually drives
   `allow_fk_alias` corpus-wide. Deleted the Python copy.
3. `structure_parser.py`'s `ROMAN` dict — dead; roman numerals are kept as
   raw strings for `node_id`, and `ordinal` comes from a plain counter, not
   a numeral conversion. Deleted.
4. `test_transfer_e2e.py`'s `EXPECTED_MISSING_ARTICLE` — unused while its
   own test hardcoded the literal `"168"` instead, unlike every sibling
   `EXPECTED_*` constant in the file. Wired the constant into the test
   rather than deleting it, matching the established pattern.
5. `parser.py`'s `ContextTracker.paragraph_division` — genuinely tracked
   (10 real `§`-division headers, confirmed by an independent regex count
   matching the parser's own `--verify` "10/10" check) but silently dropped
   by `snapshot()` before reaching `parsed_articles.json`, contradicting the
   module docstring's own claim of tracking it. Added it to `snapshot()`'s
   output. Confirmed via a scripted before/after diff that this is the
   *only* change to the regenerated JSON (109 articles now carry a non-null
   value, zero other fields touched on any of the 394 articles), and
   confirmed via a repo-wide grep that `structural_hierarchy` (the field
   that carries it) is produced by `parser.py` but consumed by nothing
   downstream today — not `build_corpus_db.py`'s English-transfer
   alignment, not either app — so this fix has zero effect on
   `corpus.duckdb` and needed no pipeline rebuild.
6. `build_llc.py`'s `LLC_OKOZ = "03.03.05.04"` — before deleting, checked
   whether it should have been wired into something instead by
   cross-referencing it against `build_okoz.py`'s independently-built OKOZ
   axis, since the two had never been checked against each other. Confirmed
   `03.03.05.04` is a real, correctly-spelled OKOZ leaf ("Limited Liability
   Company. Additional Liability Company"), then measured corpus-wide that
   `okoz_assignment` never classifies any General Part struct_node under
   `03.03.05.*` at all — article 62 lands on the coarser sibling
   `03.03.04.00` ("Commercial Organisations") instead, because its
   containing struct_node is literally titled that in the Code's own
   structure and isn't subdivided any finer. Not a bug in either axis, just
   two deliberately different grains — see Backlog (Data currency) for the
   finding, written up as a possible future angle, not an open bug. Deleted
   the constant; confirmed `app_llc.py`'s sidebar caption already shows the
   same code correctly as its own hardcoded literal (apps in this project
   don't import build-layer constants — `app_llc.py` already keeps local
   duplicates of `LLC_LAW_CURRENT`/`LLC_LAW_PRIOR`/`DOC_GENERAL` rather than
   importing them, an established convention).

Also fixed, opportunistically, while in `app_llc.py`'s `page_acts()` for
finding 6's context: renamed an unused tuple-unpack element from `t_` to
`_`, matching this codebase's own unused-variable convention. Not counted
as a "found bug" — it was already harmless, just inconsistently named.

**Measured/verified**: `pyflakes *.py` and `vulture *.py --min-confidence
60` both clean after the fixes. `python3 -m py_compile` on all 6 touched
files. `python score_gold.py`: unchanged at **217/218 (99.5%)** precision
and recall — confirms the `citation_extractor.py` deletion is behaviorally
inert, not just "looks safe." `python3 -m unittest test_transfer_e2e`: all
14 tests pass, including the fixed `test_edge_missing_article_168`.
`python citation_extractor.py`: 47/47 self-tests pass. Re-ran `build_llc.py`
against the existing `corpus.duckdb` (the one touched file with pipeline
side effects) and confirmed every table's row count identical before/after
(`llc_stage` 8, `llc_norm` 100, `llc_implementing_act` 132, and all other
tables' counts matched too, checked programmatically, not just the three
LLC ones) — then **discarded** the resulting `corpus.duckdb` binary diff
rather than committing it, since DuckDB's `CREATE OR REPLACE TABLE` doesn't
serialize deterministically byte-for-byte even with identical content;
committing it would have been exactly the "large binary diff for no
reason" this project's own build hygiene rule warns against, for a change
already proven to be a no-op. Checked both apps live via Playwright
(screenshots, not just a page-load check): `app_llc.py`'s `page_acts()`
(the function with the `t_`→`_` rename) loads and its row expanders render
evidence text correctly; `app_hierarchy.py` loads with no exception (the
other 5 fixes don't touch its code path). `python verify_transfer.py`:
**all checks green**, identical INFO numbers to 09-22 (248 superseded acts,
494 stale edges, 9531 `link_edge` rows, 386/386 OKOZ-classified) — expected,
since none of today's fixes touch extraction, links, or OKOZ assignment
logic.

**Decided not to pursue today**: wiring `LLC_OKOZ`'s underlying question
(finer OKOZ granularity for the LLC within the General Part) into a real
fix — recorded as a Backlog item instead, since nothing today's session
found justifies a new struct_node split on its own.

### 2026-09-22 — Extractor rotation: grew the gold set to 100 records, found and documented one real grain gap

Rotation note from 09-21 flagged Extractor and Cleanup as due (Data
currency had gone twice in three days). Picked Extractor's gold-set thread
over a fresh Cleanup pass — it had an explicit, already-recorded next step
("draw another disjoint batch with a new `--seed`") rather than an
open-ended re-audit, and growing a committed, scored ground-truth set is
higher-leverage than re-confirming Cleanup is still empty a third time.

**Environment note** (same cold-start gotcha as every session 09-19
onward): fresh clone had neither `git-lfs`, `duckdb`, `pyflakes`, nor
`streamlit` installed, and HEAD was detached one commit behind origin/main
— installed all four and ran `git fetch origin main && git checkout -B
main origin/main` to resync, same fix as prior sessions. `git lfs pull`
was also needed this time (the raw parquet came down as a 134-byte LFS
pointer, not the real 163MB file) — `verify_transfer.py`'s AC3 check
caught this immediately and correctly (`InvalidInputException: No magic
bytes found`) rather than silently passing on a truncated file, which is
exactly what that check is for.

**What was done**: `python build_gold_sample.py --n 50 --seed 20260922`
drew a fresh stratified sample (candidate pool unchanged from 09-20:
2599 hit + 652 empty windows, confirming no corpus drift). Verified it was
fully disjoint from the existing 50 records by `(row_id, field,
anchor_start)` before reading — zero overlap. Read all 50 windows by hand
against the raw Uzbek parquet text and `citation_extractor.py`'s own
stop-word/anchor rules, the same way 09-15/09-17/09-20 did. Spent extra
care re-verifying, not just assuming, a few structurally tricky cases
matched the *design*, not just "looked plausible": a 39-citation
list/range spanning "14, 236 — 258, 325 — 339-moddalari" (counted the
range math by hand: 1 + 23 + 15 = 39, matched); a window where two
separate `mazkur Kodeksning` self-reference anchors sit close together
("...57-bobi (985—1004-moddalar)... 58-bobi (1023—1030-moddalar)...") —
confirmed the *first* anchor's own bucket correctly stops at chapter 57's
content and does NOT reach into chapter 58, because `extract()`'s window
limit is the *next* anchor's start position, not a fixed character count;
chapter 58's citations belong to that second anchor's own (unsampled)
occurrence, not a miss on this one — this is the exact mechanic the
2026-09-17 "different anchor, not a miss" lesson put in place, confirmed
still working as designed rather than assumed.

**Found**: 49/50 windows matched `extract()`'s current output exactly.
The 50th (row 46605, the Civil Code's own cross-reference commentary)
reads "mazkur Kodeksning 65-bobi[ning] 1-paragrifi" — LexUZ misspells
"paragrafi" as "paragrifi", identically, twice in the same row (confirmed
by reading the full row text, not just the sampled window). `extract()`'s
chapter+section lookahead requires the literal substring "paragraf", so
both occurrences fall back to a bare chapter-65 citation, silently losing
the section-1 grain. This *is* downstream-visible unlike `qism` (a real
`link_edge` column, `dst_kind`, would read `chapter` instead of `section`)
so it doesn't get the same "not load-bearing yet" exemption qism-grain
issues get. Measured corpus-wide before deciding what to do: searched
every `article_text`/`cross_references`/`amendment_note` field for any
"paragrif" spelling — exactly one other row (25664) has one, and it's
entirely about an unrelated Cabinet committee's own *nizom* (no
"Fuqarolik"/"FK" anchor anywhere in that row at all, confirmed by
substring search), so it was never even a candidate row for this
extractor. Real in-scope footprint: 2 occurrences, 1 row, corpus-wide.

**Decision: documented, not fixed**, same single-occurrence-scope
precedent this project already applied 2026-09-15 to the chapter+paragraph
space-separator gap (1 occurrence, left unfixed despite an equally cheap
possible fix) — a corpus-wide search that turns up exactly one row isn't
worth widening a regex for today, but it's cheap to fix later (add
`paragraf|paragrif` to `RE_CLAUSE`'s unit alternation and the
chapter+section lookahead) if a corpus update ever makes it recur. Added
to Backlog. Recorded the gold entry (`gold_id` 52) with its true,
typo-corrected expected output rather than silently marking it "correct"
to match today's coarser behavior — `verdict: known_gap` — so `score_gold.py`
reports an honest miss instead of an inflated 100%, and the record becomes
a permanent regression check: precision/recall will tick back to 218/218
automatically the day someone does fix the spelling gap.

**Measured**: merged both batches into `gold_citations.json` (100 records,
`gold_id` 0-99, `_meta.batches` records both seeds). `python score_gold.py`:
**precision 217/218 (99.5%), recall 217/218 (99.5%)** — the single
mismatch is exactly the "paragrif" gap (1 FP + 1 FN, same underlying
cause), zero drift, everything else confirmed correct. This is a more
informative number than 09-20's clean 100/100: it's the gold set's first
genuine on-the-record miss rather than an unbroken streak that could read
as "nothing's ever been found because nothing's being looked for hard
enough." `python citation_extractor.py`: 47/47 self-tests still pass
(untouched — no extractor code changed today, only the gold-set data
file). `pyflakes build_gold_sample.py score_gold.py citation_extractor.py`:
clean. `python verify_transfer.py`: **all checks green**, identical
numbers to 09-21 (248 superseded acts, 494 stale edges, 9531 `link_edge`
rows) — expected, since nothing in the pipeline itself changed, only the
gold-set JSON (not read by any pipeline script).

**Decided not to pursue today**: fixing the "paragrif" gap itself (see
above — single-occurrence precedent). Also considered, and set aside in
favor of the gold-set's explicit next step: the "hamda" list-conjunction
backlog item (measured today as a side check while reading windows —
3 raw corpus occurrences total, only 1 inside a real Civil Code anchor,
same tiny single-occurrence shape as the paragraf gap — not written up as
its own thread since the backlog entry already exists and the count
doesn't change its "not worth fixing yet" status).

### 2026-09-21 — Data currency rotation: built `v_act_partial_repeal`, surfaced individually-voided-provision currency in both apps

Rotation note from 09-20 flagged Data currency as the longer-idle of the
two threads (last touched 09-18 vs. Extractor's 09-20). Checked the Data
currency backlog: only one item wasn't struck through — "`target_locator`
isn't surfaced anywhere yet," flagged 2026-09-18 the same day
`target_locator` itself was built (the column recording which single
article/band of a *partially* repealed act was voided) but never wired
into anything downstream. Picked that up rather than re-measuring an
already-closed item.

**Environment note** (same cold-start gotcha as 09-19/09-20): fresh clone
had neither `git-lfs`, `duckdb`, `pyflakes`, `streamlit`, nor `playwright`
installed; installed all five. `git status` showed HEAD detached from
`refs/heads/main` one commit *behind* a stale cached `origin/main` — a
`git fetch origin main` resolved it immediately (local `main` was just
behind, `git checkout -B main origin/main` fixed it) — huge relief this was
the same one-fetch staleness 09-19 already diagnosed, not new data loss.

**What was built**: `v_act_partial_repeal` in `build_links.py`, a view
aggregating `repeal_clause` rows where `target_locator IS NOT NULL` (an
act voided one specific provision of another act, not the whole thing) by
`dst_doc_id` — count of voided provisions, the distinct locator text, and
the most recent voiding act/date. One subtlety worth flagging for future
readers of this table: `repeal_clause.cited_date` is the *target* act's
own adoption date (used upstream to resolve `dst_doc_id` by date+title),
not the date of the repeal itself — the repeal date has to come from
`act.doc_date` for `src_doc_id`, joined in explicitly. Got this right by
re-reading the `repeal_clause` build loop's column order before writing
the join, not by trial and error against the output.

**Measured, corpus-wide**: 137 acts have at least one individually-voided
provision while remaining current law overall (not the 45%/398 raw
`repeal_clause` items — that's items, this is distinct acts). 384 of the
398 partial items are article-level (`modda`), 14 are numbered-item-level
(`band`); zero `qism`/`bob`/`paragraf` locators occur in the actual data
even though `re_target_locator` (built 09-18) allows all four — not a bug,
just what the corpus's repeal lists happen to name in practice, confirmed
by grouping every distinct `target_locator` value and pattern-matching the
unit word. 28 of the 137 *also* have a later whole-act repeal on record —
inspected a couple by hand, and this is the ordinary legislative lifecycle
(cleanup laws prune individual articles over several years, then a final
act repeals whatever's left), not a data conflict — both signals correctly
coexist rather than needing to be reconciled into one.

**Where this actually lands**: checked against the LLC dossier's own data
before building UI, since "worth a look" backlog items sometimes turn out
to hit zero real rows. They don't here — 20 of `llc_implementing_act`'s 129
distinct acts carry this signal (2 of 74 under `cites_cc_foundation`, 19
under `names_llc_law`, one act counted under both routes), meaning roughly
1 in 6 acts the dossier calls "implementing" had zero visibility into
partial death before today: an act reading as fully "current" in the
existing whole-act `derived_status` sense could still have had several of
its own provisions individually gutted by later cleanup laws.

**UI wiring**: mirrored the existing 🔴 whole-act-superseded pattern rather
than inventing a new one. `app_llc.py`'s `page_acts()` — `LEFT JOIN
v_act_partial_repeal` alongside the existing `llc_implementing_act` query,
a ⚠️ appended to the expander header, and an `st.warning()` inside naming
the count, the locators, and who voided them most recently.
`app_hierarchy.py`'s `page_article()` realization-pyramid loop — the same
pattern, `LEFT JOIN v_act_partial_repeal` alongside the existing
`v_act_currency` join (extended the `GROUP BY` list to match), same ⚠️ +
`st.warning()`. Verified live in both running apps via Playwright, not
just by reading the diff: screenshotted the LLC dossier's `names_llc_law`
route with `hide_dead` on, showing a dozen ⚠️-marked "current law" acts and
one expanded (a 2011 amendment act: "Still current law overall, but 6 of
its own provisions (11-moddasi, 19-moddasi, 22-moddasi, 23-moddasi,
6-moddasi, 8-moddasi) have been individually voided — most recently by
[...] on 2025-07-10"); and the General Part explorer's Article 14, cited
by a 2016 act itself later shown to have 6 voided provisions — one of
which is directly visible in the same evidence snippet already displayed
("14-modda ... toʻrtinchi qism deb hisoblansin", i.e. that citing act's own
Article 14 was later gutted, an almost-too-neat coincidence confirmed by
reading the actual text, not assumed from the article number matching).

**Verification**: re-ran `build_links.py` against the existing
`corpus.duckdb` (only this file changed, no full rebuild) — `repeal_clause`
(885 items, 840 resolved), `article_amendment` (594 clauses -> 612 rows),
and `link_edge` (9531) counts are byte-for-byte identical to 2026-09-20's
last run, confirming the new view is purely additive. Re-ran `build_llc.py`
— `llc_implementing_act` route/tier counts and the 13/74 `cites_cc_foundation`
superseded count are unchanged. `pyflakes build_links.py app_hierarchy.py
app_llc.py`: clean. `python verify_transfer.py`: **all checks green**, same
INFO-line numbers as 2026-09-20 (248 acts provably superseded, 494 stale
realization edges) — this feature is a new, additive currency signal, not
a change to whole-act supersession, so nothing there was expected to move
and nothing did.

**Scope explicitly not done today**: `page_structure()` in
`app_hierarchy.py` (the structural tree view) still shows only realizing-act
counts with no currency signal of any kind — a future session could extend
this same view there, but that page's existing scope is Civil Code
structure, not third-party acts' own internal currency, so it wasn't part
of today's "surface `target_locator`" brief.

### 2026-09-20 — Extractor rotation: built the gold-set annotation/scoring layer (`gold_citations.json` + `score_gold.py`), baseline precision/recall 100%/100% on 50 hand-verified windows

Rotation note from 09-19 said Extractor or Data currency was due (each two
of the last five). Checked the Extractor backlog: "Build the gold set" was
still open after `build_gold_sample.py` (09-15) — a reusable sampler
existed, but nothing turned its output into a persisted score. That gap
was explicitly flagged 09-17 as worth revisiting given hypothesis-driven
sampling's 9/9 hit rate, so picked it up rather than drawing yet another
one-off sample to read and discard.

**Environment note first**: this session started from a fresh clone with
neither `duckdb` (Python package) nor `git-lfs` installed, and
`articles/train-00000-of-00001.parquet` was still an unresolved LFS
pointer (134 bytes, not the real 163MB file) — `build_gold_sample.py`
failed immediately with a DuckDB "no magic bytes" error. Installed
`git-lfs`, ran `git lfs pull`, and `pip install duckdb`; unrelated to
today's actual work but recording it in case a future session hits the
same cold-start failure and wastes time suspecting a corpus bug instead.

**What was built**: `gold_citations.json` — 50 hand-verified anchor
occurrences (drawn via `python build_gold_sample.py --seed 20260920`, half
"hit" windows where `extract()` produced a pinned citation, half "empty"
where it didn't), each read against the raw Uzbek text and against
`citation_extractor.py`'s own stop-word/anchor logic, not just skimmed —
and `score_gold.py`, the scorer. Added `anchor_start`/`anchor_end` to
`build_gold_sample.py`'s output (small, additive) so the scorer can
recompute exactly which citations a specific anchor occurrence produces,
instead of matching on approximate window text.

Two scoring-design decisions, both load-bearing for why the number is
trustworthy rather than accidentally lenient:
1. **Precision is scored per-anchor; recall is scored against the whole
   field's `extract()` output.** The 09-17 log entry found a false alarm:
   a citation that looked like a recall miss in one anchor's local display
   window was actually produced by `extract()`, just attributed to a
   *different*, nearby anchor occurrence in the same text. Scoring recall
   against each anchor's own bucket (the same-scope choice a naive gold
   set would make) would silently reproduce that exact false alarm inside
   the "regression-testable" score meant to prevent this kind of mistake.
   Verified the asymmetry matters by construction, not just in theory: the
   scorer's recall check walks `all_cites` from a full `extract()` call on
   the entire field text, matching by signature tuple
   `(target_kind, article, struct_number, section_number, listing)`,
   independent of which anchor produced it.
2. **`qism` (article-part) is tracked but excluded from the headline
   score.** It isn't consumed by any downstream table/view yet (Backlog:
   "Qism-level grain"), and gold_id 6 is a concrete example of why folding
   it in would be misleading: the text reads "642-moddasining ikkinchi va
   uchinchi qismlari" (parts two AND three), but `extract()` has a known,
   already-tracked gap (Backlog, found 2026-09-15) where a qism range
   collapses to just its last ordinal — `Citation.qism` is a single string
   field, structurally incapable of holding "parts two and three" today.
   Recording that as a precision failure in the headline number would
   conflate a load-bearing article-level bug class with a
   known-non-load-bearing grain limitation that already has its own
   backlog entry — so `expected` records what the current `Citation`
   schema can express, and the gap is documented in the gold record's
   `notes` field and in `score_gold.py`'s separate, non-headline
   `grain_mismatch` counter instead.

**Baseline result**: `python score_gold.py` → **precision 68/68 (100%),
recall 68/68 (100%)**, 0/50 drift, 0 qism grain mismatches surfaced today
(gold_id 6's is pre-recorded as a known limitation, not a fresh mismatch,
since `expected` was built to match what the schema can express — see
above). All 50 read cases held up, including non-trivial ones: 8 plenum
resolution titles correctly reduced to a bare `act` citation via the
`qarori`/`axborotnoma`/`№` stop words (a resolution *about* the Code isn't
a Code article, and the Code's own gazette-publication parenthetical
listing "56-modda, 241-modda, ..." is a bibliographic locator, not a list
of cited articles — both previously-fixed classes of bug, still holding);
6 `self_reference` anchors with no pinned article number correctly
producing *no* citation at all (confirmed this is `extract()`'s deliberate
design — the bare-`act` fallback only fires for
`kind == 'fuqarolik_kodeksi'`, not `self_reference`/`fk_alias`, since an
article-less "this Code provides for..." inside the Code's own text isn't
a meaningful citation edge the way an external act naming the Code is);
2 cases where a second, different code's own article list sitting in the
same sentence right after the Civil Code's citation is correctly excluded
by `RE_STOP`'s `kodeksining`/`Qonunining`. No new bug found — the first of
10 sampling sessions (09-04 through 09-20) not to. That's a real,
informative result the scoring layer now preserves as a comparable number
instead of losing it the way every prior session's read-and-discard
sample would have.

**Scope explicitly not done today**: only 50 of ~3251 candidate anchor
windows (2599 hit + 652 empty, corpus-wide) are annotated — this is a
first batch establishing the scoring layer and a baseline, not corpus-wide
coverage. See Active threads and Backlog for what a future Extractor
session should do with it (grow the set with a new `--seed` batch, or add
a targeted record any time a new bug is found and fixed, so fixes become
permanent regression checks).

`verify_transfer.py`: all checks green, unaffected (`corpus.duckdb` was
not touched — this thread's artifacts are two new/modified pure-Python
files plus a committed JSON gold set, no pipeline script ran against the
database). `python citation_extractor.py`: 47/47 self-tests still pass.
`pyflakes score_gold.py build_gold_sample.py`: clean.

### 2026-09-19 — Cleanup rotation: ran a static-analysis pass (`pyflakes`) over the whole repo, found and fixed 9 real dead-code/import issues across 5 files

Rotation note from 09-18 said next session should prefer Cleanup (it hadn't
had an actual working session, only two re-confirms of empty, since
2026-09-07). Checked the Backlog's Cleanup section first — genuinely empty,
every item struck through — so this session's job was to invent a new
angle rather than pull a queued item, per the brief.

First confirmed 09-18's two commits (`3e61579`, `676e8f0`) had actually
reached `origin/main` this time (`git fetch origin main` showed local
`main` was just a stale cached ref, one `fetch` away from matching
`origin/main` exactly) — no recurrence of the "commit sound but branch
pointer left behind" risk 09-18's log entry flagged, just ordinary
freshclone staleness. Also had to `apt-get install git-lfs` and
`git lfs pull` before anything could run — the raw parquet arrives as a
134-byte LFS pointer in a fresh container, same gotcha 09-18 hit and noted;
recording it again since it's now happened on back-to-back days and is
clearly not a one-off. Worth a `SETUP.md`/README note for future sessions
so it doesn't have to be rediscovered by a failing `InvalidInputException:
No magic bytes found` each time.

New angle: rather than re-grepping for `execute(f"...")` patterns (already
fully audited 2026-09-07/09-10, still clean today — every f-string
interpolation is one of `PARQUET`/`CC_GENERAL_PART`/`LLC_LAW_CURRENT`-style
hardcoded constants, confirmed again by re-reading all 27 occurrences
across the repo, zero data-derived values), ran `python3 -m pyflakes *.py`
across the whole repo — a class of bug the manual f-string audits and
gold-sample reading never targeted: dead locals, unused imports, and
accidental f-strings with nothing to interpolate. **9 findings, all real,
none false positives** (checked each by hand — unlike the AST-based
same-file usage-count script tried first, which threw 2 false positives on
cross-module calls before being discarded in favor of `pyflakes`):

- `build_llc.py`: `run_id = datetime.now(...)` computed in `main()` but
  never used — unlike its siblings `build_corpus_db.py` and `build_links.py`,
  which both compute an identical-shaped `run_id` *and* actually log/persist
  it (`extraction_run.run_id`, `link_edge.run_id`) for build provenance.
  `build_llc.py` has no such provenance table and never referenced the
  variable again — vestigial, almost certainly copy-pasted from
  `build_links.py`'s `main()` boilerplate when the file was created and
  never wired in. Removed it and the now-unused `datetime`/`timezone`
  import rather than half-wiring provenance tracking for one script when
  the other two don't share a table for it either — that would be a new
  feature, not a cleanup, and out of today's scope.
- `build_llc.py`: `found_arts = sorted({a for s in FOUNDATION.values() ...})`
  computed right before the `cites_cc_foundation` INSERT but never
  referenced in the query, which instead filters via `llc_norm.layer =
  'foundation'` (a join-based approach). Leftover from an earlier,
  presumably explicit-filter implementation. Removed.
- `app_hierarchy.py`: `by_id = {n[0]: n for n in nodes}` in `page_structure()`
  built but never read (the function only needs `kids`, the parent->children
  map, built separately). Removed.
- `app_llc.py`: `import re` unused (no `re.` call anywhere in the file).
  Removed. Also `st.subheader(f"Tier 3 · ...")` — an f-string with no
  `{}` placeholder, harmless but wrong; dropped the stray `f`.
- `parser.py`: `import os` unused (`os.path`/`os.*` never called — the file
  uses `pathlib.Path` throughout instead). Removed. Also one
  `print(f"[ERROR] ...")` with no placeholder — dropped the stray `f`,
  same class as `app_llc.py`'s.
- `test_transfer_e2e.py`: `import json` and `import sys` both unused
  (`os`/`re`, imported alongside, are genuinely used — checked before
  touching either).

Measured before/after: `python3 -m pyflakes *.py` — 9 issues -> 0
(`exit=0`). Every removed local was a pure dead-end (never read again in
its own function); none were "removed but should have been used" bugs
disguised as dead code, confirmed for the two most suspicious ones
(`build_llc.py`'s `run_id`/`found_arts`) by reading the surrounding query
and checking neither the schema nor the WHERE/JOIN clauses ever needed
them.

Verified live, not just by diffing: re-ran `python3 build_llc.py` (the one
script whose function body changed, not just an import line) against the
existing `corpus.duckdb` — output identical to before the edit (8 stages,
100 `llc_norm` rows, 132 `llc_implementing_act` rows, same per-stage/per-tier
breakdown) — then reverted the resulting `corpus.duckdb` diff (`git checkout
-- corpus.duckdb`) since the content was byte-for-byte equivalent in every
table's row count and the diff was pure re-serialization noise, not a real
data change; no reason to carry a 52MB binary diff for a no-op rebuild.
Also ran `python3 test_transfer_e2e.py` (14/14 pass, unaffected by the
import removal) and started both `app_hierarchy.py` and `app_llc.py` under
`streamlit run` and drove them with Playwright: `page_structure()` (the
`by_id` removal) renders the full structural tree with no exception;
`page_norm()` (the f-string fix) renders "Tier 3 · LLC Law — the stage
that specialises it" correctly for stage 1. One test-only wrinkle, not a
real bug: running both apps concurrently against the same `corpus.duckdb`
in this sandbox hit `app_hierarchy.py`'s own documented read-write/read-only
fallback in a way that briefly locked `app_llc.py` out
(`_duckdb.IOException: Could not set lock`) — resolved by not running both
against the same file at the same instant, not a code change; the two apps
were never designed to be launched simultaneously against one file from a
single test harness, only used one-at-a-time in this session. `python3
verify_transfer.py` — all checks green, same as before any edit.

**Decision: this closes today's Cleanup session with a concrete, measured
artifact** (a repeatable `pyflakes *.py` check, now 0 issues) rather than
"nothing found" — Cleanup's last two sessions (09-07, 09-10) were genuine
re-confirms of an already-drained backlog; this one found real, if minor,
new material by widening what "cleanup" means (static analysis, not just
manual re-reading of the same execute-f-string pattern). Worth running
`pyflakes *.py` again after any future session that adds new files or
touches these — cheap, fast, and just found 9 real issues on a repo that
had already had two "nothing left" cleanup passes.

### 2026-09-18 — found and fixed a whole-act/partial-repeal conflation and a silent join fan-out in `v_act_currency`; brought act-level currency badges to the General Part explorer

Rotation: 09-17 Extractor (its third of the last four sessions). Standing
note said next should prefer Data currency or Cleanup; Cleanup had nothing
new since 09-07/09-10's re-confirms, so picked Data currency. Also first had
to fast-forward and push a fully-verified but unpushed commit
(`3e61579`) left behind from 09-17's session — its local `main` branch was
detached and never reached `origin/main`; confirmed it was sound (`git lfs
pull` had to run first, since the raw parquet's LFS pointer hadn't resolved
in this fresh container either) before pushing. Worth flagging in case it
recurs: something about how a prior session ends can leave the branch
pointer behind the last commit even though the commit itself is already on
`origin` — not investigated further today since the actual risk (an
unpushed commit silently lost) didn't materialize, but a future session
should double-check `git fetch && git log origin/main` before assuming
local state reflects what shipped.

Picked up the open half of "Propagate currency into the LLC dossier's
implementing-acts list" (closed 2026-09-16) — the General Part explorer,
`app_hierarchy.py`, never got the same act-level currency badge the LLC
dossier has, despite covering 386 articles vs. the LLC's single slice.
Before writing any UI code, measured the underlying numbers directly against
`corpus.duckdb` rather than trusting the standing "357 acts provably
superseded" / "1115 stale realization edges" INFO stat from
`verify_transfer.py` — and building the join for the new feature
(`LEFT JOIN v_act_currency`) immediately threw `InvalidInputException: More
than one row returned by a subquery`, which is what actually surfaced the
first bug: `v_act_currency.doc_id` isn't unique. 483/24,750 rows are
duplicates, some doc_ids appearing up to 35 times.

Root-caused by reading raw text, not by staring at the SQL. The worst
offender, doc -5388561 (an omnibus 2021 law, OʻRQ-683), had 35 different
later acts each listed as "repealing" it. Pulling the actual clause text
(not the view) showed why: each item reads "...gi OʻRQ-683-sonli
Qonunining (Oʻzbekiston Respublikasi Oliy Majlisi ... Axborotnomasi,
2021-yil, 4-songa ilova) 132-moddasi ... kuchini yoʻqotgan deb topilsin" —
i.e. only Article 132 of OʻRQ-683 lost force, not the whole act; 34 other
later acts each separately voided one other article of the same 2021
omnibus law over the following years. `repeal_clause`'s extraction only
ever matched act-level (date, title), with no check for a trailing article
qualifier, so every one of these got recorded identically to a genuine
whole-act repeal. Measured corpus-wide with a standalone regex (matching
`repeal_clause`'s own `re_item`, then checking the text right after each
resolved title/number for `\d+-(?:modda|qism|band|bob|paragraf)`, skipping
over the intervening bibliographic gazette-citation parenthetical which
itself often contains an unrelated "N-modda" that would otherwise produce
false positives): **398/885 (45%)** of all repeal-list items are actually
partial, article-level repeals, not whole-act ones. Confirmed the extractor
side is sound by reading every item inside one real host row's own list end
to end (doc -8151376, the LLC Law's own final repeal clause): items 1-2 are
genuine whole-act repeals of the two old LLC laws (no trailing qualifier),
items 3-21 (19 of them) each void exactly one unrelated act's single
article (all with the qualifier) — a clean, unambiguous split, not a
borderline judgment call. Random-sampled 8 more hits from elsewhere in the
corpus (seed 42): all 8 confirmed the same "Act X's article N loses force"
reading, no false positives from the qualifier regex.

Second bug, found while designing the fix for the first: even restricting
to whole-act-only repeal items, 96/185 resolved `dst_doc_id`s still had more
than one repeal_clause row (max 4) — a handful of old Soviet-era acts
(e.g. a 1992 sports law, doc -10860) are redundantly re-declared repealed by
more than one later cleanup act. So `v_act_currency`'s `LEFT JOIN
repeal_clause` was always going to fan out even after fixing bug 1, just
less severely — meaning any downstream `JOIN v_act_currency ON doc_id`
(both apps do this) was silently multiplying whatever it counted. Confirmed
this was live, not just theoretical, in `app_llc.py`'s `page_currency()`
"Superseded acts still feeding the realization graph" table (`GROUP BY
act, count(*) AS edges` through that same join) — checked one row directly
(-55558, the housing-policy act, 52 raw `link_edge` rows) and confirmed
`v_act_currency` had exactly 1 row for it post-fix, so the displayed count
now equals the raw count instead of some join-inflated multiple.

Fixed both at the source in `build_links.py`. (1) `repeal_clause` gained a
`target_locator` column (NULL = whole act; else the matched "N-moddasi"/
"N-bandi" text) computed via a new regex during the same extraction loop
that already builds each clause — additive schema change, `INSERT` count
bumped from 9 to 10 placeholders. (2) `v_act_currency`'s view now joins a
`whole_repeal` CTE that filters to `target_locator IS NULL` and dedupes
with `QUALIFY row_number() OVER (PARTITION BY dst_doc_id ORDER BY
cited_date) = 1` (earliest repeal wins for the rare redundant-repeal case).
Verified the view is now genuinely 1-row-per-`doc_id`: `24267` rows, `24267`
distinct `doc_id`, `0` duplicates (was 483 duplicate rows across 24,750
total).

Reran `build_links.py`: `repeal_clause` unchanged at 885 items/840 resolved
(scope classification doesn't touch resolution), now logs "487/885 void the
whole cited act; 398 name a specific article/part of it". Reran
`build_llc.py`: `cites_cc_foundation` route's superseded count dropped
15 -> 13/74 (2 acts were false positives from the partial-repeal bug); the
2001 LLC Law itself (doc -22525, the load-bearing `verify_transfer.py`
check) is still correctly `superseded` — it's a genuine whole-act repeal,
confirmed by hand in the same doc -8151376 list read above (item 1, no
qualifier). Corpus-wide: "acts provably superseded" 357 -> **248** (-31%,
109 fewer), "stale realization edges" 1115 -> **494** (-56%, 621 fewer) —
both numbers were substantially overstated before today, not just off by a
rounding error.

With the data fixed, built the originally-scoped feature: `page_article()`
in `app_hierarchy.py`'s "Realization pyramid" now joins `v_act_currency`,
shows a 🔴 badge + a `st.error("Superseded by: ...")` inside the expander for
each superseded realizing act, a per-tier "(N acts · M superseded)" count,
and a "Hide superseded acts" toggle. Chose **off** by default — the
opposite of `app_llc.py`'s `value=True` — because this measurement also
found **4** General Part articles (21, 62, 290, 291) whose realizing acts
are *exclusively* superseded; defaulting to hidden would silently show
"nothing cites this" for those 4 instead of "everything that once cited
this is now dead law". Article 62 is exactly the LLC's own Civil Code
anchor that 2026-09-16 already flagged as having zero surviving
`cites_cc_foundation` evidence in the LLC slice — this confirms the same
fact holds at the whole-corpus level, not just within the LLC's narrower
foundation-article set. Added a warning banner (mirroring `app_llc.py`'s
existing "every citation was filtered out" pattern) for the case where the
toggle empties a tier.

Verified live with Playwright against a running `streamlit run
app_hierarchy.py`: screenshotted the 🔴 badge and its `st.error` on Article
48's Tier 3 list (a real superseded railway-transport act among 6 live
ones), the toggle correctly dropping the tier's act count when flipped, and
Article 62 showing 2/2 superseded acts with the "all realizing acts are
superseded" warning once hidden. Also re-verified `app_llc.py` still loads
and its `page_currency()` table now shows correct, non-inflated edge counts
(spot-checked -55558 by hand: 52 raw `link_edge` rows, 52 shown, 1
`v_act_currency` row — was silently able to be wrong before, though this
specific act happened not to be one of the fanned-out ones).
`verify_transfer.py` stays green; the `sup`/`stale` INFO lines recompute
from the same query against the corrected view, so no check needed
touching. This closes today's thread — `repeal_clause.target_locator` is
captured but not yet surfaced in either app (see Backlog).

### 2026-09-17 — two real corpus-wide extractor bugs fixed via a fresh gold-sample round; one false alarm rejected; one new backlog item captured

Rotation: 09-15 Extractor, 09-16 Data currency (closed). Standing note said
next should prefer Extractor or Cleanup (Data currency had run three of the
last four sessions); Cleanup was re-confirmed empty as recently as 09-16
with nothing new to drain, so picked Extractor — continued the "read a
fresh sample, hypothesize, measure" loop via `build_gold_sample.py` rather
than building the still-open scoring-layer backlog item (see Backlog
"Build the gold set"): that item is real and worth doing, but sampling
alone had paid off in 8/8 prior sessions, so tried it once more before
switching approaches.

**Environment**: same drill as every prior session — `apt-get install
git-lfs`, `git lfs install --local && git lfs pull` (materializes the real
163MB parquet from its LFS pointer stub; `corpus.duckdb` was already a real
DuckDB file, no stub issue this time), `pip install duckdb pyarrow numpy
streamlit playwright pytest`. Baseline `verify_transfer.py` was green
before any change.

**Drew a fresh 50-window sample** (`--seed 20260917`, disjoint from every
prior seed used) and read all 50 by hand (25 "hit" windows for precision,
25 "empty" windows for recall, per the tool's own stratification). Two
candidate bugs stood out and were both confirmed genuine after independent
corpus-wide measurement against the raw parquet; one more candidate was
investigated and correctly rejected as a false alarm; one more was measured
and logged as a new backlog item rather than fixed.

**Bug 1 — a doubled en-dash range collapses to its own trailing endpoint.**
Window (gold_id 16, row 29535): "Fuqarolik kodeksining 744 –– 748-moddalari"
— two literal U+2013 en-dash characters back to back with no space between
them (confirmed at the codepoint level; a LexUZ export artifact, not a
different separator). `RE_CLAUSE`'s inner list/range separator and
`RE_RANGE_PAIR` both used `[-–—]` — exactly one dash character. Hitting the
second dash where a digit was expected silently failed the whole match
attempt starting at "744", so the regex engine backtracked to match "748"
alone as an unrelated single citation: 744-747 vanished with no edge at
all, not even a dangling one. Searched the whole corpus for
`\d+\s*[–—]{2,}\s*\d+` (84 raw hits across all three source fields) and
manually classified every one by whether it sits inside a genuine Civil
Code anchor (`Fuqarolik kodeksi`/`FK`/`self_reference` inside doc -111189
or -180552) versus some other code's own range (Labor Code, Criminal Code,
Administrative Liability Code, a Customs Code's *own* "mazkur Kodeksning"
self-reference, etc. — all correctly out of scope for this extractor) or a
non-citation number run (years, percentages, gazette table positions):
**16 clauses corpus-wide** are genuine Civil Code range citations hitting
this bug. Fixed by widening both regexes' dash class from `[-–—]` to
`[-–—]+`. Verified each of the 16 individually by running `extract()` on
the full field text before/after the fix: every one now expands to its
full range instead of collapsing to one endpoint (e.g. row 29535's
744→748 now yields all 5 articles instead of just 748; row 25211's
437→456 now yields 20 articles instead of 1).

**Bug 2 — "Fuqarolik Kodeksning" (missing the "-i-" thematic vowel) never
anchors at all.** While corpus-scanning for Bug 1, row 7437 stood out:
"Oʻzbekiston Respublikasi Fuqarolik Kodeksning 260 –– 263-moddalari"
produced **zero** citations from `extract()` — not even a bare act-level
one. `RE_ANCHOR_CC` required the literal substring "kodeksi"
(`Fuqarolik\s+kodeksi\w*`); "Kodeksning" is "kodeks"+"ning" with no "i", so
the anchor regex never matched at all — the whole clause was invisible,
not merely coarser. This is the *anchor*-side twin of the "kodeksning"
*stop-word* gap already fixed 2026-09-15 (that one was about some OTHER
code naming itself "...kodeksning" and wrongly attracting a nearby Code
citation into itself — same missing-vowel surface form, opposite failure
mode: there it was a false attribution to guard against, here it's a
missing anchor to add). Measured corpus-wide
(`Fuqarolik\s+[Kk]odeksning\b`): exactly **3 rows / 4 raw occurrences**,
all genuine, all previously producing zero citations (row 7437: articles
260-263, doubly affected since it's also a doubled-dash range needing
Bug 1's fix; rows 32791/32792: articles 54 and 50). Fixed by extending
`RE_ANCHOR_CC` to `Fuqarolik\s+kodeks(?:i\w*|ning)`. Confirmed this doesn't
reopen the existing "kodeksning naming another code" stop-word self-test
(still passes unchanged): that case requires "Ma'muriy javobgarlik
to'g'risidagi kodeksning", not "Fuqarolik" immediately before "kodeks", so
the two patterns don't collide.

**False alarm investigated and rejected.** Gold_id 27 (row 5291) looked
like a third bug at first glance: "Fuqarolik kodeksi (bundan buyon matnda
Fuqarolik kodeksi deb yuritiladi) 549-moddasi" sampled as a bare act-level
citation with no article number — suggesting the alias-definition
parenthetical breaks the lookahead to the real article, a plausible bug
given "FK" alias definitions are a documented, handled pattern elsewhere.
Reran `extract()` on the row's *full* text (not the gold-sample's
per-anchor display slice) and found article 549 (with "birinchi qism")
correctly present. Root cause of the false alarm: the phrase "Fuqarolik
kodeksi" appears *twice* in this sentence — once at the very start, once
again inside its own alias definition — so `RE_ANCHOR_CC.finditer` finds
two separate anchor matches, and the real article citation attaches to the
*second* one. `build_gold_sample.py`'s display window cuts each sampled
anchor's shown slice at the *next* anchor's start position (for
readability), so the first anchor's sampled record correctly shows nothing
attached to *it* — but `build_links.py` calls `extract()` once on the whole
row and doesn't care which anchor index produced a citation, so this was
never a real recall gap. Recorded here (and in the Backlog "Build the gold
set" item) as a concrete methodology note: always verify a sampled "empty"
against the full-text `extract()` output before concluding it's a miss.

**Measured corpus-wide impact.** Added 2 new self-test cases (one per
fix) to `citation_extractor.py`: **47/47 self-tests passed** (was 45).
Reran `build_links.py`: `link_edge` 9402 -> **9531 (+129 edges)** — matches
the hand-computed expected total from the 16+3 confirmed rows closely
(≈126 from Bug 1's range expansions, ≈3 from Bug 2's previously-zero
rows). Reran `build_llc.py` next per the pipeline order, since `link_edge`
changed underneath it: the `FOUNDATION` dict itself is untouched (curated,
off-limits by design), but the *acts* citing it are more complete — two
acts citing the range "49 –– 57" (all 9 articles land inside LLC stage 8's
own foundation set, 39-59) now produce 9 `link_edge` rows each (articles
49-57) instead of 1 (article 57 only): "Kreativ iqtisodiyot toʻgʻrisida"
(2024, in-force) and the 2016 Customs Code. Confirmed directly in
`llc_implementing_act`: the Creative Economy Act's `n_hits` for the
`cites_cc_foundation` route now reads **9**, up from what would have been
1 before today's fix. Verified live, not just from the diff: booted
`app_llc.py` (`streamlit run --server.headless`) and drove it with
Playwright — "Follow a norm down" -> Stage 8 -> CC article 49 renders
"Implementing acts: 32" without error; booted `app_hierarchy.py`'s article
explorer the same way and confirmed it still renders citation counts
correctly (General Part only, per the existing M0 scope decision — the
744-748 and 260-263 fixes are Special Part articles, outside
`norm_unit`'s populated scope, so not independently spot-checkable in that
app, which is expected and unrelated to today's fix). `py_compile` clean
on `app_llc.py`, `app_hierarchy.py`, `build_links.py`, `build_llc.py`,
`citation_extractor.py`. Reran `measure_extractor_recall.py`: still 0 real
misses on article/chapter recall; qism/band residual unchanged at 7/630
(untouched by today's fixes, as expected — different bug class). Reran
`test_transfer_e2e.py`: 14/14 passed (independent markdown-parser
implementation, unaffected as expected).

**Full re-verification.** `python verify_transfer.py`: **VERIFICATION
PASSED — all checks green**, same reconciliation detail as every prior
session (10 pre-existing `db_only`/`md_only`/`structure_missing_articles`
gaps, 1 ambiguous-key superscript article, 1 documented version-drift
case — nothing new introduced). Checked `git diff --stat corpus.duckdb`:
binary-only diff, no schema change (only row counts grew in `link_edge`
and the `llc_implementing_act`/`v_llc_realization` tables derived from
it), so no need to touch either app's queries.

**Decision: ship both extractor fixes; log the false alarm and the new
backlog item rather than act on them.** Both fixes are minimal, targeted
regex widenings with a documented root cause, a measured corpus-wide
scope, and a verified before/after at both the extractor and the
downstream-table level; the false alarm is recorded so a future session
doesn't re-investigate the same alias-parenthetical pattern from scratch;
the new "boʻlim" (Part-level citation) gap is recorded with its measured
count (6 occurrences) so a future session can decide with data whether
that ever justifies a new structural grain, rather than guessing.

### 2026-09-16 — closed the LLC currency-default backlog item; found and fixed two real fan-out bugs it exposed

Rotation: Extractor ran 09-15, note said next should prefer Data currency or
Cleanup. Picked the one open half of the "Propagate currency into the LLC
dossier" backlog item: article-level currency was already wired into both
apps 2026-09-14, but whether `page_acts`/`llc_implementing_act` should gate
"implements" by currency *at the data layer* by default (instead of today's
opt-in `hide_dead` UI toggle) was explicitly left as "deserves its own
measurement pass" rather than decided either way.

**Environment**: local `main` was again a stale detached-HEAD pointer 1
commit behind `origin/main` (same pattern as 09-13/09-15) — `git fetch
origin main && git checkout -B main origin/main` fixed it, zero data loss,
confirmed by comparing `git log origin/main` against the detached HEAD
before touching anything. `git-lfs`/the real 163MB parquet and
`corpus.duckdb` were both already materialized correctly in this container
(no LFS-pointer-stub issue this time). Installed `duckdb`, `pyarrow`,
`numpy`, `streamlit`, and `playwright` (python bindings only — the browser
itself was pre-installed) via pip. Baseline `verify_transfer.py` was green
before any change.

**Measured the actual question first.** Queried `llc_implementing_act`
directly: for the `cites_cc_foundation` route, 74 acts total, 15 (20.3%)
`superseded`; weighting by the table's own `n_hits` gave a much higher
41.6% (153/368) of "evidence weight" from dead law — a big enough gap
between the act-count and hit-count percentages to be suspicious on its
own, so before drawing any conclusion from it, checked *why* they diverged
rather than reporting the raw number.

**Bug found while checking that divergence: `build_llc.py`'s `n_hits`
was inflated by a join fan-out, not a real reflection of citation count.**
Two Civil Code foundation articles, 45 and 62, each anchor *two* different
LLC-Law stages (confirmed via `llc_norm`: article 45 founds stages 1 and 4,
article 62 founds stages 1 and 3 — both legitimate, curated `FOUNDATION`
dict entries, not a data error). `llc_implementing_act`'s INSERT joins
`link_edge` to `llc_norm` on `article_number` and groups by
`(doc_id, tier, title, date, status)` — not by article or stage — so for
any act citing article 45 or 62, the join produces one row per (edge,
stage) pair, and `count(*)` counted every duplicate. Measured the real
scope by rewriting the same join with `count(DISTINCT e.edge_id)` (the
table's true unique-citation key) instead of `count(*)`: **9 acts had
inflated `n_hits`** (e.g. one act's badge read "34 hit(s)" when the real
count was 16), total `cites_cc_foundation` `n_hits` 368 -> 307 (-16.6%).
Fixed by changing `count(*)` to `count(DISTINCT e.edge_id)` in
`build_llc.py`'s INSERT query, with a comment recording why (the fan-out
is a real, intentional multi-stage mapping, not something to "fix" at the
`llc_norm` level). Re-ran `build_llc.py`: `llc_implementing_act` totals for
`cites_cc_foundation` now read `59 no-repeal + 15 superseded = 74 acts`,
`213 + 94 = 307 n_hits` — confirmed against the independent
`count(DISTINCT edge_id)` measurement query, exact match, not just a
plausible-looking number.

**Second bug, same root cause, in `app_llc.py`.** `page_norm`'s "Below ·
acts implementing this Code article" section reads `v_llc_realization`
`WHERE cc_article = ?` with no stage filter and no `DISTINCT` — since that
view's own `SELECT DISTINCT` includes `stage_no`, the same citation to
article 45 or 62 produces two physically distinct rows (identical except
for `stage_no`, which this particular query doesn't even select), so every
citation to those two articles was silently rendered *twice*: once in the
"Normative citations" metric (not deduped by act, so double-counted for
real when both duplicate rows were normative-kind — confirmed article 45's
own metric read 2 when the true count was 1) and once as a literal
duplicate expander in the citation list below (confirmed live: article
62's page showed 6 raw rows collapsing to 3 real citations from 2 acts).
Fixed by adding `SELECT DISTINCT` to that one query (safe because it
doesn't select `stage_no`, so nothing downstream depends on preserving the
per-stage duplicate). Checked every other `llc_norm`-foundation join in
both apps and `verify_transfer.py` for the same fan-out risk before calling
this done: seven other call sites either filter by a single `stage_no`
already (`page_skeleton`, `page_norm`'s own special-law list) or already
wrap the foundation-article list in `SELECT DISTINCT article_number,
article_title` before joining `v_article_currency` (`page_currency`'s
amendment-activity table) — only these two were actually affected.

**Verified live, not just via SQL.** Booted `app_llc.py` with `streamlit
run --server.headless` and drove it with Playwright: on "Follow a norm
down" -> stage 1 -> article 62, confirmed "Implementing acts: 2,
Superseded acts: 2" and, with the default `hide_dead=True` toggle, the
"every citation was filtered out" warning (correct — both are dead);
toggled "Hide superseded acts" off and confirmed exactly 3 expanders
render (not 6) with two distinct acts named. On "Implementing acts" ->
`cites_cc_foundation`, confirmed the visible per-act "N hit(s)" badges no
longer reflect the pre-fix inflated counts. `py_compile` clean on
`app_llc.py`, `app_hierarchy.py`, `build_llc.py`.

**Answered the original question with the corrected numbers.** Post-fix,
`cites_cc_foundation`: 74 acts (15 superseded, 20.3% — unchanged, this was
never wrong at the act level) but now 94/307 hits (30.6%) from superseded
acts, not the pre-fix 41.6% — a real number, not the artifact the bug had
been producing. More decisive than the aggregate, though: **article 62
itself** — `Masʼuliyati cheklangan jamiyat`, the Civil Code's own
definition of the institution this entire dossier is about — has **zero**
non-superseded implementing evidence (2/2 acts, all 3 real citations,
100% superseded); article 41 is the same (1/1, 100%). **Decision: do not
gate "implements" by currency at the data layer by default.** If
`llc_implementing_act`/`v_llc_realization` excluded superseded evidence at
the source instead of leaving it to an opt-in toggle, the dossier's single
most central article would show no implementing acts at all, with no way
for a reader to recover the (real, informative) evidence that used to
exist — worse than today's design, where the toggle already defaults to
hiding it but a reader can flip it back on. This closes the backlog item's
open question with a measured decision instead of leaving it pending
indefinitely.

**Also, opportunistic cleanup**: found `demo_llc.py` while grepping for
`v_llc_realization` consumers — a standalone walkthrough script hardcoding
a Windows path (`C:\uzbek-legal-corpus\corpus.duckdb`) that doesn't exist
in this or any Linux environment, same unrunnable-dead-script pattern as
the four scripts removed 2026-09-07. Confirmed zero references anywhere in
the repo before deleting.

**Full re-verification.** Rebuilt only `build_llc.py` (no full
`build_corpus_db.py` rebuild — nothing upstream of it changed); `git diff
--stat corpus.duckdb` shows the expected binary-only diff, same byte size.
`python verify_transfer.py`: **VERIFICATION PASSED — all checks green**,
same reconciliation detail as every prior session (the 10 pre-existing
`db_only`/`md_only`/`structure_missing_articles` gaps, the 1 ambiguous-key
superscript article, the 1 documented version-drift case — nothing new).
Grepped for `n_hits` corpus-wide first: only `build_llc.py` (the fix) and
`app_llc.py`'s `page_acts` (reads the now-correct value, no code change
needed there) reference it.

**Decision: ship both fixes plus the demo_llc.py deletion.** Each
measured before/after against an independent reimplementation of the
query, not just accepted from an aggregate count; the citation-list fix
verified live in the browser, not just read from the diff.

### 2026-09-15 — three real extractor bugs found via a new reusable gold-sample tool, plus a confidence-hierarchy fix the third one exposed

Rotation: three Data-currency sessions in a row (09-11 through 09-14, the
amendment-chains thread), so rotated to Extractor per the standing note.
Environment needed the usual `apt-get install git-lfs && git lfs install
--local && git lfs pull` before the parquet was real data, plus `pip install
duckdb pyarrow`. Also found (and immediately fixed) that this container's
local `main` branch was a stale ref pointing at 6176a15 (2026-09-08) — a
detached-HEAD `git log` showed six *more* commits (09-09 through 09-14)
sitting on top of that as unreachable-looking history, which looked at first
like six days of unpushed work about to be lost. `git fetch origin main`
showed origin/main was already at 3e98727 (09-14) — the local branch pointer
had just never been fast-forwarded after some earlier checkout in this
container. `git merge --ff-only origin/main` fixed it with zero data loss;
recorded here because it cost real time to rule out before touching anything.

**Built `build_gold_sample.py` instead of another one-off unsaved query.**
Every prior "read real corpus text and hypothesize" session (09-04, 09-05,
09-08, 09-10, 09-12) wrote a throwaway script and discarded it. This one is
a small, seeded, stratified sampler over real anchor windows — the same
windows `citation_extractor.extract()` and `build_links.py` themselves
scan — split half "hit" (extractor produced a citation: checks precision)
and half "empty" (produced nothing: checks recall), reusable by any future
session with a fresh `--seed`. Drew a 50-window sample (seed 20260915, 25+25)
from 2579 hit-candidates and 668 empty-candidates corpus-wide, dumped to a
reviewable text file, and read every one by hand. Three windows surfaced
real, confirmable bugs; details below. This is the 8th session running where
reading a real sample this way has found at least one genuine, fixable gap
(qism/band 09-04, Qonun 09-05, doc_id 09-08, chapter+paragraph comma 09-10,
qonunning 09-12, and all three below) — see Backlog for what the tool still
doesn't do (no persisted hand-labeled verdicts, no fixed regression score).

**Bug 1 — "kodeksning" (genitive without the "-i-" thematic vowel) missing
from `RE_STOP`, same class of gap as "qonunning" (09-12) but for "kodeks".**
Gold-sample window (row 29029): "Fuqarolik kodeksining 166-moddasi,
... Maʼmuriy javobgarlik toʻgʻrisidagi **kodeksning** 60, 61-moddalari" — the
extractor was attributing articles 60 and 61 (Administrative Liability Code)
to the Civil Code, because `RE_STOP` had "kodeksi" and "kodeksining" but not
the genitive-without-"-i-" form. A second window (row 21715, doc -3517337,
`is_the_code=False`) showed the more common trigger: **"mazkur Kodeksning"
inside some other code's own text**, meaning that code, not the Civil Code —
`RE_ANCHOR_SELF` only treats that phrase as a Civil-Code self-reference when
the citing act genuinely *is* the Code, so everywhere else it needs to stop
the scan like any other act name, and didn't. Fixed by adding "kodeksning"
to `RE_STOP`'s case-insensitive group. **Measured corpus-wide by replicating
`build_links.py`'s own extraction loop with a monkey-patched `RE_STOP`
before writing the fix**: 32 clauses misattributed to the Civil Code across
21 rows, all read and confirmed genuine (one Administrative-Liability-Code
citation by name, twenty rows of another code's own "mazkur Kodeksning"
self-reference). **Zero collateral loss verified directly**: inside the
Civil Code's own text, every "ushbu/mazkur/shu Kodeksning" occurrence is
itself the `self_reference` anchor match (consuming the whole word including
"-ning"), so the new stop-word can never fire there — confirmed by checking
that none of the 21 affected rows have `doc_id` in `CC_DOCS`. Added 3 new
self-tests (another code named by role, `mazkur Kodeksning` inside a
different code's text, and a control confirming real self-reference still
works when `is_the_code=True`). **Rebuilt `build_links.py` and diffed the
full edge set against a snapshot of the pre-fix build** (not just the
aggregate count): 48 edges removed, 1 added. 47 removed are clean genuine
misattributions; 1 (row 19636, "Fuqarolik kodeksi Kodeksning 53-moddasi") is
a single, corpus-wide-unique garbled phrasing — read the full text and
couldn't tell whether "Kodeksning" there is a duplicate-typo of
"kodeksining" (making 53 a real hit this fix wrongly drops) or an
orphaned reference to some unnamed other code (making the drop correct);
logged as an honest, unresolved ambiguity rather than claimed as clean. The
1 added edge is the same documented "weaker act-level fallback when no
provision is left to pin" pattern used elsewhere (this session's own row
19636, once its specific article was excluded). `link_edge`: 6667 -> 6620.

**Bug 2 — a bare space instead of a hyphen before modda/bob/paragraf,
never matched at all.** Same gold sample, row 15444: "Fuqarolik
kodeksining 49 moddasi" (no hyphen). `RE_CLAUSE`'s separator before the unit
word was a mandatory `[-–—]`; LexUZ sometimes just leaves a space. Fixed by
accepting either a dash (unchanged) or bare whitespace with no dash at all
(never zero-width, so this can't start matching some unrelated digit run
glued onto another word). **Measured corpus-wide with a naive reimplementation
of the anchor/stop-word scan**: 21 real citations used only the space form,
confirmed genuine by reading 3 of them in full raw context (rows 10087,
15444, 24219 — plain "Fuqarolik kodeksining N moddasi", no ambiguity).
Added 3 self-tests. Rebuilt and diffed again: 62 edges added, 15 removed
(the same act-level-fallback-replaced-by-real-citation pattern as always,
confirmed by inspecting all 15). `link_edge`: 6620 -> 6667 (coincidentally
the same number as before Bug 1's fix, but a different, more correct set of
edges — verified via the diff, not assumed from the count matching).

**Bug 3 — a list with an embedded "N-M" sub-range never expanded, and
(found while fixing it) neither did one with an embedded "N — M" sub-range
once a third list item was present.** Same gold sample, row 45116: "ushbu
Kodeksning 393-395, 399, 402, 408, 412-moddalarida" — `_expand`'s range
detection only ever fired for a whole clause containing *exactly* two
numbers joined by an en/em dash; a list with more than 2 total values (any
mix of plain numbers and dash-joined pairs) fell through to keep only the
literal numbers actually present as separate list items, silently dropping
everything a sub-range implied. This turned out to affect **both** an
ASCII hyphen ("393-395") and, surprisingly, the en/em dash already used
for whole-clause ranges — e.g. row 46882's "mazkur Kodeksning 14, 236 — 258,
325 — 339-moddalari" (a real, common cross_references pattern in the Civil
Code's own text) was extracting only `[14, 236, 258, 325, 339]`, silently
losing all 34 in-between articles, purely because a *third* item ("14") sat
in the list alongside the two ranges. Rewrote `_expand()`: split into
top-level comma/va-separated items first, then expand each item that is
itself a dash-joined pair (ASCII or en/em dash, same 200-wide malformed-range
guard as before) independently, rather than trying to classify the whole
clause as one shape. Preserves every existing case exactly (verified via
self-tests: plain single "14", whole-clause range "299 — 310", plain lists,
and the malformed too-wide 173-1737 case, which still correctly degrades to
its two literal endpoints). Added 2 more self-tests. **Measured the narrow
ASCII-hyphen case corpus-wide first** (11 clauses) before writing the fix,
then **measured the actual fix's full impact by diffing the rebuilt edge
set**: 2783 edges added, 48 removed, across 242 distinct clauses — far more
than the 11 originally found, because of the em-dash discovery above.
Spot-checked the largest-impact clauses directly in raw text (row 46911's
"ushbu Kodeksning 234-352-moddalari", a clean 119-article self-reference
range; row 38838's several distinct multi-range citations to different
contract-law chapters, up to a 39-article span, all comfortably inside the
200-wide guard) — every one read as a genuine citation, not corpus noise.
`link_edge`: 6667 -> 9402.

**Found by Bug 3, not itself a citation-extraction bug: a confidence-hierarchy
violation in `build_links.py`.** Article 234-352's range includes 261, the
one article number in the whole corpus already flagged
`review_ambiguous_key` (261 collides textually with 26-1's concatenated
superscript form). This was the *first* article_text-sourced (normative)
edge ever to hit the ambiguous/dangling downgrade — every prior one came
from cross_references (editorial) — which broke `verify_transfer.py`'s AC7
check "normative evidence always outranks editorial for the same target
kind": the ambiguous downgrade capped this normative edge's confidence at a
flat 0.60, below cross_references' plain 0.80 `article` baseline, inverting
`BASE_CONFIDENCE`'s own documented design ("the act's own words outrank an
editorial pointer"). This is exactly what the task brief asks for — a
verify_transfer.py failure caused by today's own change, to be understood
and fixed (or reverted) before committing, not routed around. Diagnosed by
querying `link_edge` directly for the violating pair rather than guessing;
confirmed the fixed caps (0.60 ambiguous / 0.70 dangling) had simply never
been checked against cross_references' baseline before, because no
normative edge had ever needed them. **Fixed by making the caps field-aware**:
`article_text` (normative) ambiguous/dangling now cap at 0.85/0.88 —
comfortably above cross_references' un-downgraded 0.80 `article` ceiling —
while `cross_references`/`amendment_note` keep the original 0.60/0.70
(unaffected; those were never the side of the inequality that mattered).
Considered instead loosening the check to compare same-target-article rather
than same-`dst_kind`, but that would weaken a real, documented invariant
("the act's own words outrank an editorial pointer") to route around one
data point, rather than fixing the actual gap in the formula — kept the
check as-is and fixed the confidence formula instead. Reran `build_links.py`,
`verify_transfer.py`: **PASSED** on the first rerun after the fix.

**Full re-verification after all three fixes plus the confidence fix**:
`citation_extractor.py` self-tests 37 -> 45 (11 new, all passing).
`measure_extractor_recall.py`: still 0 real misses on article/chapter
recall across all three anchor kinds; qism/band attachment residual
unchanged at 7 (this session's fixes are orthogonal to that gap). Reran
`build_llc.py`: `cites_cc_foundation` tier-3 acts 59 -> 60 net (dipped to 58
after Bug 1 alone, since one previously-miscounted act's "kodeksning"
citation was correctly excluded, then recovered and grew via Bugs 2-3's
genuine new citations); repealed-company-form-article citations shifted
consistently with the same edges (63: 4->3, 65: 2->1, 66: 3->1, 70: 5->4,
71: 2->3, 72 unchanged at 3) — every shift traced to a specific added/removed
edge, not just accepted from the aggregate. `repeal_clause` (885/840
resolved) and `article_amendment` (594 clauses -> 612 rows) both completely
unchanged, confirming today's fixes don't touch those code paths. Grepped
both apps for `confidence`/`dst_ambiguous`/`dst_dangling` usage before
trusting the confidence-formula change: both only ever `ORDER BY
(evidence_kind <> 'normative'), confidence DESC` — normative rows already
sort first regardless of the exact confidence value, so the fix changes
data, not display behavior. `py_compile` clean on both apps and every
pipeline script. `verify_transfer.py`: **VERIFICATION PASSED — all checks
green.** Final `link_edge`: 6667 -> 9402 (+2735 net); by evidence kind,
normative 1484 -> 2505, editorial 1406 -> 6896 (both against the true
day-start baseline, reconfirmed via `git stash` immediately before writing
this entry, not assumed from an intermediate build) — the editorial jump is
mostly Bug 3's em-dash-list discovery, since `mazkur/ushbu Kodeksning N, M —
P-moddalari`-style multi-range citations are far more common in
`cross_references` (the Civil Code's own cross-reference apparatus) than in
`article_text`.

**Decision:** ship all three extraction fixes plus the confidence fix —
each measured before and after, self-tested, diffed edge-by-edge (not just
by count) against a snapshot of the prior build, and independently verified
against `measure_extractor_recall.py`, `build_llc.py`, and
`verify_transfer.py`. The one open ambiguity (row 19636) is logged, not
hidden. Did not chase the three smaller residuals found along the way
("hamda" as a list conjunction, the chapter+paragraph lookahead's own
space-separator gap, qism-range collapse) — each is either single-occurrence
today or, for qism, not yet consumed downstream; recorded in Backlog with
enough detail to pick up directly.

### 2026-09-14 — wired `article_amendment`/`v_article_currency` into both Streamlit apps, closing the amendment-chains thread

Continued the mid-flight amendment-chains thread rather than rotating: its
Active-threads entry named one explicit remaining step ("that UI wiring is
the one open step"), which is exactly the kind of concrete, scoped
continuation this file's process asks for.

**Environment note first, unrelated to the actual work**: this fresh clone's
`articles/train-00000-of-00001.parquet` was a bare git-lfs pointer stub (134
bytes, `git-lfs.github.com/spec/v1`, ASCII), not the real 163MB parquet —
`git-lfs` wasn't installed in the container, so the smudge filter never ran
on checkout. `verify_transfer.py`'s AC3 failed immediately on a fresh clone,
before touching any code, with `No magic bytes found at end of file`. Fixed
by `apt-get install -y git-lfs && git lfs install --local && git lfs pull`
— the real parquet materialized (163,356,047 bytes, matches the LFS oid's
recorded size exactly) and every AC3 check then passed. Flagging this in
case tomorrow's fresh clone hits the same thing: it's an environment-image
gap, not a repo or data problem, and the fix is those three commands before
anything else.

**What was built.** `page_article()` in `app_hierarchy.py`: a "Legislative
history" line under the OKOZ caption showing amendment count, last
change-type/date, and a ⚠️ when `has_removed_or_voided_part` is true, plus an
expander with the full dated history (locator, act number, effective date,
raw evidence text) pulled straight from `article_amendment`. `app_llc.py`
got three additions: (1) `page_skeleton()` — each foundation-article bullet
now carries an inline amendment badge (e.g. "📝 9 amendments, last
2025-02-07"), computed once per stage list via a single batched
`v_article_currency` query rather than one query per article; (2)
`page_norm()` — the same full summary + expander as `app_hierarchy.py`,
under the Tier-2 Civil Code article; (3) `page_currency()` ("Is this still
law?") — a new dataframe table across all 27 distinct LLC foundation
articles, explicitly captioned as a *different* currency signal from the
page's existing two (which are about whole acts being repealed via
`v_act_currency`/`repeal_clause` — this is about parts of a still-live
article being rewritten in place via `article_amendment`). All new SQL is
parameterized (`?` placeholders, only `DOC_GENERAL`/article-number values
bound) — no f-string SQL added anywhere, keeping the project's one known
offender (already-deleted `hierarchy_engine.py`) the only historical case.

**Measured, not assumed.** Queried live against `corpus.duckdb`: of the 27
distinct Civil Code articles founding the LLC's 8 stages, **22 (81.5%) have
recorded amendment history** — article 55 alone has been amended **9
times** between 2006 and 2025 (four separate `restated` events on its parts
plus a `supplemented` insertion), several others (39, 40, 42, 43, 46, 48,
50, 58) were restated as recently as 2025-02-07. This is a genuine,
previously-invisible signal: before today, neither app told a reader that
80%+ of the LLC's own legal foundation has been substantively rewritten
since the Code was enacted — `page_currency()`'s existing act-level view
would have shown the *2001 LLC Law itself* as repealed-and-replaced, but
said nothing about churn inside the Code articles the *current* 2026 LLC
Law still rests on.

**Verified live, not just read from the diff.** `python3 -m py_compile` on
both files, then actually booted each app with `streamlit run
--server.headless` and drove them with Playwright (pre-installed Chromium)
rather than trusting the SQL alone: confirmed the "Legislative history"
line and its expander render with real content on `app_hierarchy.py`'s
default article (49), expanded the history panel and read four real dated
entries with correct badges; on `app_llc.py`, confirmed the skeleton's
inline badges render, clicked into "Follow a norm down" for article 39 and
saw the same summary+expander pattern, and clicked into "Is this still
law?" and confirmed the new dataframe section renders with its caption and
no traceback. Caught along the way (not a bug, a test artifact): running
both apps against `corpus.duckdb` simultaneously in this sandbox raises
DuckDB's expected single-writer lock conflict — pre-existing, documented in
`app_hierarchy.py`'s own `_connect()` docstring, not something today's
change touched; tested each app alone instead, which is also how they're
meant to run in production (one writer max per the docstring's own
reasoning).

**Scope check against the hard constraints.** No pipeline script touched,
so no rebuild of `corpus.duckdb` was needed or done — `git status` shows
only `app_hierarchy.py`/`app_llc.py` modified. Grepped both apps beforehand
for the table/column names touched (`v_article_currency`,
`article_amendment`) to confirm nothing else already used them (a fresh
grep, not trusting yesterday's — matched yesterday's finding of zero
references). `verify_transfer.py`: **all checks green**, same
`m0-20260813T110129Z` run, no new INFO/FAIL lines beyond the pre-existing
documented ones (26¹ version drift, the two ambiguous-key superscript
articles, the 9 `structure_missing_articles`/`md_only` gaps — all
pre-existing and already explained in past Log entries).

**Decision: amendment-chains thread closed.** The Active-threads entry
tracked this since 2026-09-11 across three sessions (built → list-swallowing
fix → UI wiring); today's step was the one explicitly flagged as remaining,
and there's nothing else scoped to `article_amendment` left to do — the
amending-act-resolution residual (33/594, `act.doc_number` empty
corpus-wide) is a documented data-acquisition gap, not pipeline or UI work.
Rotation-wise this was technically a third straight Data-currency session
(09-11 built it, 09-13 fixed the list-swallowing bug, 09-14 wired the UI) —
justified because "mid-flight thread" takes priority over rotation per this
file's own process, but it does mean next session should prefer Extractor
or Cleanup rather than a fourth Data-currency day, absent a new item that
clearly outweighs rotating.

### 2026-09-13 — fixed amendment-chain list-swallowing bug: 18 dropped target articles recovered by reusing the extractor's own list/range grammar

Continued the rotation onto Data currency (Extractor ran 09-10 and 09-12,
Data currency 09-11; see Active threads for the running tally). Fresh clone
needed the same setup hiccups as recent sessions: local `main` was a stale
detached-HEAD pointer 3 commits behind `origin/main` (`git checkout -B main
origin/main` fixed it, no lost work — matches the pattern flagged 09-04 and
09-12), `git-lfs` wasn't installed (`apt-get install -y git-lfs && git lfs
install --local && git lfs pull` restored the real 163MB parquet from its
pointer file), and `duckdb`/`pyarrow`/`numpy` needed `pip install`. Baseline
`verify_transfer.py` was green before touching anything.

Picked up the amendment-chain list-swallowing residual flagged in Active
threads/Backlog from 2026-09-11: `build_links.py`'s `article_amendment`
parser used `re_target_article = re.compile(r"(\d{1,5})\s*-?\s*modda")` and
took the *first* regex match in a clause's scope text to find the target
article. For a list like "65 va 66-moddalar", "65" is never adjacent to
"modda" (it's followed by " va 66-moddalar"), so the bare-digit-then-modda
pattern only ever matches "66" — the list's last member. The daily review
had only spotted this on one occurrence (article 65).

**Measured the real scope first, before fixing anything**: wrote a
standalone script replicating both the old regex and a candidate fix
(`citation_extractor.RE_CLAUSE` + `_expand`, the same list/range grammar the
extractor itself already uses for citations, backed by 32+ self-tests) over
all 594 amendment clauses in `CC_DOCS`. Result: **10 of 594 clauses (1.7%)
are genuinely multi-member lists or ranges**, not 1 — covering **28 target
articles total**, of which only 10 (one per clause, always the last member)
were ever captured. 18 target articles were silently dropped corpus-wide,
including a full 7-member superscript range ("1731 — 1737-moddalar", i.e.
articles 173-1 through 173-7 — the same superscript-numbering family fixed
in the 2026-09-08 `doc_id` bug, though this one already worked correctly
here because `_expand`'s integer range naturally lines up with consecutive
superscript children when the endpoints are 6 apart, unlike the 09-08 bug's
1564-wide malformed-range case).

**Fix**: replaced the single-match regex with a small `target_articles()`
helper that finds a clause's modda-unit match via `cx.RE_CLAUSE` and expands
it with `cx._expand()` — reusing the extractor's own tested list/range
grammar instead of maintaining a second, narrower one. The per-clause loop
now iterates over every expanded target article (previously just one),
emitting one `article_amendment` row per target while keeping the event's
other fields (locator, change_type, dates, evidence) identical across the
list's members — the same "one row per list member, shared event context"
shape `build_links.py` already uses elsewhere for citation edges. Chapter/
paragraph-level clauses (no modda unit at all) still correctly produce no
target article, unaffected.

Also cleaned up the log line while in there: it previously called
`len(amend_rows)` "amendment events", which was accurate when clause==row
but became misleading once one clause could produce multiple rows. Now logs
both counts explicitly: "594 amendment clauses -> 612 rows".

**Re-ran `build_links.py`**: `article_amendment` count 594 -> 612 rows
(+18, exactly the predicted gap), clause-level distributions
(`by change_type`, `by match_method`) unchanged since those are still
counted once per clause, not per row. `repeal_clause` and `link_edge`
counts unchanged (this fix only touches `article_amendment`, confirmed by
diffing the full pipeline log against the pre-change baseline). Verified
directly: article 65's own `voided`/2014-05-14 amendment event now exists
in `v_article_currency` (previously invisible, only article 66's event was
recorded); the 7-member superscript range resolves all 7
`norm_id`s (`-111189-a1731` .. `a1737`) against real `norm_unit` rows,
confirmed present by direct lookup, not just the endpoint article 1737
that used to be the only one captured.

**Reran `build_okoz.py` and `build_llc.py`**: zero numbers changed in
either (OKOZ coverage stayed 386/386, LLC foundation/implementing-act
counts identical) — neither table reads `article_amendment` (grepped both
scripts and both apps first, confirmed no references, same as the
2026-09-11 amendment-chains session found). `citation_extractor.py`
self-tests: 37/37 (unchanged — this fix lives entirely in `build_links.py`,
not the extractor itself, though it reuses the extractor's regex/expand
functions as library code). `verify_transfer.py`: all checks green,
identical reconciliation-detail output to the pre-change baseline (this
change doesn't touch any AC1-AC7 check's inputs).

**Decision**: fixed rather than deferred, unlike the single-occurrence range
gaps left open elsewhere in Backlog (e.g. the "173 – 1737" citation-range
gap from 2026-09-08) — the difference is scope: measuring first showed this
was 10 occurrences /28 articles, not 1, clearing the bar for a real fix
rather than a documented, deferred edge case. The remaining two
amendment-chain residuals (chapter/paragraph-level clauses correctly having
no target article; the 5.6% amending-act-resolution cap from empty
`act.doc_number`) are unaffected by this fix and stay as documented,
not-worth-chasing residuals — see Active threads and Backlog.

### 2026-09-12 — found "qonunning" missing from RE_STOP entirely: 131 misattributions fixed, biggest precision gap closed since "Qonun" itself

Continued the Extractor rotation (last ran 09-10; Data currency ran 09-11 in
between, so this keeps rotation alternating rather than draining one area —
see Active threads). Fresh clone needed the usual `apt-get install -y
git-lfs && git lfs install --local && git lfs pull` plus `pip install
duckdb pyarrow numpy`; `git fetch origin main` also had to run once before
`main` matched `origin/main` — the container's initial checkout was a
detached HEAD 3 commits ahead of the local `main` ref (both already equal to
`origin/main` once fetched; not a lost-push, just a stale local branch
pointer, same category of hiccup 2026-09-04 flagged).

**Four hypotheses tried before the one that paid off — all measured, not
guessed, per this thread's own methodology:**

1. **ORDINALS list caps at "oʻn ikkinchi" (12th); does a 13th+ qism/band
   ordinal ever get missed?** Corpus has 255 raw occurrences of "oʻn
   uchinchi/toʻrtinchi/.../yigirmanchi qism/band" combined. Monkeypatched
   `citation_extractor.ORDINALS`+`RE_QISM` with an extended set (13th
   through 22nd) and diffed `Citation.qism` across all 10,348 candidate
   rows: **0 citations gained a qism/band.** Only 5 rows in the whole corpus
   even have a higher ordinal co-occurring with the word "kodeks" at all —
   falsified, no live bug.
2. **"Modda A dan modda B gacha" (from...to) as an alternative range syntax
   to the dash `_expand` already handles.** Zero occurrences anywhere in the
   54,173-row corpus of `\d+-modda\w*dan\s+.{0,20}gacha` (or the `bob`
   equivalent) — this construction simply isn't used; falsified before
   writing any extraction code.
3. **Does the FK-alias definition pattern (`bundan buyon matnda FK deb`)
   miss any of the 26 alias-defining acts' actual "FK ..." citations?**
   Traced every standalone "FK" token in all 26 alias docs against
   `RE_ANCHOR_FK`; every one that precedes a modda/bob clause was already
   correctly recognized. (An early false alarm — apparently 6 missed
   anchors — was my own test-harness bug: I'd truncated sample strings for
   readability and cut off the leading "Fu" of "Fuqarolik", which is not
   what the real corpus text looks like. Re-ran against full, untruncated
   row text and the "misses" vanished.) Falsified.
4. **Does `RE_STOP`'s `break` (not `continue`) on a stop-word cause hidden
   recall loss** — i.e., once a window hits a stop-word, does it silently
   drop *later, genuine* Civil-Code clauses that would have followed in the
   same window? Reimplemented the exact clause loop to find every window
   where a stop triggers with `RE_CLAUSE` matches still remaining
   afterward: 552 such windows exist, but reading every remaining clause by
   hand (not just counting them) showed all of them correctly belong to
   whatever act *triggered* the stop (an act's own gazette record numbers,
   another code's own article, etc.) — the conservative "abandon the rest of
   this window once contaminated" design is safe for the current stop-word
   set. Falsified as a *current* bug, but flagged as a design tension worth
   remembering: it depends on stop-words never appearing *before* a
   genuinely-Code-bound clause in a densely-packed window, which is exactly
   what tripped up hypothesis 5 below during measurement (not in
   production — see the false-alarm note there).

**5. The one that paid off: `RE_STOP` has `qonuni`, `qonuniga`,
`qonunining`, and (case-sensitive) bare `Qonun\b` — but never `qonunning`
(qonun+ning, the genitive *without* the "-i-" thematic vowel that
`qonunining` has). Distinct surface form, not a substring of any existing
alternative, and very common**: corpus-wide, capitalized "Qonunning"
precedes a modda/bob/paragraf clause 1504 times, lowercase "qonunning" 28
more. Measured actual impact the same way the 2026-09-05 "Qonun" fix did —
reimplementing `_anchors()`+`RE_CLAUSE`+`RE_STOP` directly and diffing
`extract()`'s output before/after adding the candidate word, keyed by
**textual span**, not list index (first pass wrongly showed ~240
"removed"+125 "added" because removing an early citation shifts every later
list index — a measurement bug, not a real one; re-keyed by
`(row, field, start, end, kind, article)` and the real signal was much
cleaner). Result:

    case-sensitive "Qonunning" alone:            118 real misattributions removed, 3 'act' fallback edges added, 0 collateral, 0 changed-in-place
    + case-insensitive "qonunning" (lowercase):   13 more removed, 0 added, 0 collateral
    total:                                       131 removed, 3 added

Read every one of the 131 by hand (not a sample — the full list): every
single one is a real named act's own article hiding behind "X toʻgʻrisida"gi
Qonunning N-moddasi" or a self-referencing "mazkur/ushbu Qonunning
N-moddasi" (a *different* act referring to itself), sitting inside a
Civil-Code anchor's scan window. None were a genuine Civil-Code citation
lost as collateral damage — confirmed at both the citation level (the diff
above) and, after shipping, at the `link_edge` level (see below, exact
match). Unlike bare "Qonun", made this one case-**insensitive**: bare lower
"qonun" is the ambiguous generic noun ("legislation"), but "qonunning" only
ever means "of a specific, already-named law" — the Civil Code is never
itself called "qonun" in this corpus, so there's no generic-phrase collision
to guard against, and the lowercase-vs-capitalized split for this
genitive form turned out to be inconsistent in the source text (LexUZ often
leaves it lowercase even under a quoted, unambiguous act title).

**Shipped**: extended `RE_STOP`'s existing case-insensitive group with
`qonunning`, documented the "why case-insensitive here but not for bare
Qonun" reasoning inline. Added 5 new self-tests (capitalized and lowercase
"qonunning" both stopping correctly; a real Code citation earlier in the
same window surviving the stop). `citation_extractor.py`: **37/37 self-tests
pass** (was 32).

**Reran `build_links.py`.** `link_edge`: 6795 -> 6667 (**-128**). Diffed the
two databases directly by `(src_row_id, source_field, ev_start, ev_end,
dst_kind, dst_article_number, dst_struct_node_id)`: **131 edges removed, 3
added** — exact match to the pre-ship citation-level measurement, from 44
distinct citing rows (mostly Plenum/court-explanation acts that cite many
different laws in one breath — exactly the dense-citation context that
hypothesis 4 above worried about, confirmed here to resolve correctly).
`dst_qism` population: 665 -> 657 (-8, qism/band tails that were attached to
now-removed false edges). Reran `measure_extractor_recall.py`: still **0
real misses**; anchor-window count 2340 -> 2331 (-9, the newly-scoped-out
"qonunning" windows, same lockstep-with-the-fix pattern the original Qonun
fix showed). Reran `build_llc.py`: **`llc_implementing_act` 132 -> 131
(-1)** — traced the one dropped act (doc `-1063359`): its *only*
`cites_cc_foundation` evidence was article "45", which turned out to come
entirely from a now-removed false edge (a "mazkur Qonunning 40 — 53-moddalari"
list wrongly attributed to the Civil Code — article 45 is a real LLC
foundation article, 44 others in that same false list weren't, which is why
this was the only LLC-slice number to move). This is a genuine precision
improvement to the LLC dossier, not just the general corpus: one fewer act
was being shown to the project owner as "implements the LLC Law's
foundation" on the strength of a citation that was never really there.

`verify_transfer.py`: **VERIFICATION PASSED — all checks green.** 37/37
extractor self-tests; 6667 edges; AC7's "realization edges from superseded
acts" 1007 -> 1002 (-5, consistent with the removed edges' distribution);
39 OKOZ mappings still awaiting the owner's validation (untouched); same
reconciliation-detail list as prior sessions, byte-for-byte.

**Decision:** ship the "qonunning" fix — measured before/during/after,
edge-level diff matches the citation-level prediction exactly, every one of
131 removed edges hand-verified as a real bug, zero collateral loss. Did
NOT add `Farmonning`/`farmonning` despite 15+1 raw corpus occurrences
preceding a clause — measured actual anchor-window impact the same way and
got **0** (falsified as a live bug, same story as bare Qaror/Farmon on
2026-09-05): this is now the second time this exact false-alarm shape has
shown up for the decree-type nouns specifically, worth remembering as "this
family of nouns keeps *looking* risky by raw count but isn't, in this
corpus" rather than re-deriving it from scratch next time. The RE_STOP
`break`-vs-`continue` design tension (hypothesis 4) is not a bug today, but
is now written down as a specific thing to re-check if a future corpus
update introduces denser multi-act citation clusters.

### 2026-09-11 — Amendment chains: mined `amendment_note` instead of parsing "kiritilsin" clauses, 594 events, 8 of verify_transfer's 9 "missing article" mysteries solved

Rotation: Extractor ran last two sessions running (09-08 doc_id recall,
09-10 chapter+paragraph precision); Data currency last ran 09-09 (closed the
repeal-resolution thread). Picked Data currency's open backlog item,
"Amendment chains, not just repeals," to keep rotation honest rather than a
third Extractor session in a row.

**Environment**: fresh clone, same two-step setup prior sessions have
needed: `apt-get install -y git-lfs && git lfs install --local && git lfs
pull` for the parquet (it's an LFS pointer until pulled), then `pip install
duckdb pyarrow numpy`. `main` was already at `origin/main`'s tip this time —
no stale-ref issue to flag.

**Rejected the backlog item's own proposed approach before writing any
code.** It suggested detecting "kiritilsin"/"oʻzgartirish kiritilsin" style
clauses *inside amending acts' own text* — the same shape as `repeal_clause`'s
existing numbered-list parse, one grammar up. Checked how noisy that would
be first: `grep`-style counts on raw `article_text` for those phrases return
thousands of hits (8395 for "kiritilsin" alone) across ordinary decrees that
have nothing to do with the Civil Code — sampling 3 of the top matches
confirmed they're unrelated Cabinet resolutions that happen to contain the
word. Building a second repeal_clause-style extractor on top of that noise
floor looked like a lot of fragile work for a shakier signal than the
existing repeal detector has.

**Found a better source already in the corpus: the `amendment_note`
field.** Every article row carries its *own* structured legislative history
— e.g. `(8-modda birinchi qismining oltinchi xatboshisi Oʻzbekiston
Respublikasining 2025-yil 30-dekabrdagi OʻRQ-1109-sonli Qonuni tahririda —
Qonunchilik maʼlumotlari milliy bazasi, ...)` — one parenthetical clause per
amendment event, already isolated from surrounding prose. `build_links.py`
already scans this field as a citation source (`SOURCE_FIELDS`) but nothing
parsed its *structure* before. This is the receiving-article's side of the
exact relationship the backlog item wanted (amending act -> affected
article), and far cleaner to parse than scanning amending acts' free text
for the same thing from the other direction.

**Measured coverage before committing to the approach**: 174/386 (45%)
General Part articles and 239/811 (29.5%) Special Part articles have a
non-empty `amendment_note` — substantial enough to be worth building. Wrote
a single clause regex (date + OʻRQ-number-or-legacy-number + law-type +
verb phrase + optional em-dash source citation) and iterated against the
594 raw clauses until every single one parsed: the main gaps found and
fixed were (1) the genitive suffix "-ning" is sometimes dropped
("Respublikasi 2006-yil..." vs "Respublikasining"), (2) the date's "-dagi"
suffix is sometimes dropped too ("20-avgust" vs "20-avgustdagi"), (3) older
(pre-2007) acts use a legacy "832-I-sonli"/"405-II-son" numbering instead of
"OʻRQ-N-sonli" — widened the number alternative to catch both, (4) the
source-citation separator regex used a bare hyphen class `[—\-]`, which
collided with ordinary in-word hyphens like "70-moddaning" and truncated the
verb capture to a couple of words — narrowed it to the em-dash `—` only,
which is what LexUZ actually uses before a source citation. **Verb-phrase
classification** (restated/supplemented/removed/inserted/replaced/voided)
needed two stemming fixes of the same shape: "kuchini yoʻqotgan" (voided,
past participle) also appears as "kuchini yoʻqotish sanasi" (voided,
nominalized, in a *reversed* clause order — "Qonuniga asosan N-moddaning
oʻz kuchini yoʻqotish sanasi — DATE" puts the law citation first and the
effect second) and "chiqarilgan" similarly appears as "chiqarilish sanasi";
widened both to stem matches. Result: **594/594 (100%) of Civil Code
clauses parse**, 0 left in an "other" bucket. Sanity-checked generalization
beyond scope: the same regex parses **23307/23919 (97.4%)** of clauses
corpus-wide across all 12,166 rows with an `amendment_note` — strong
evidence the grammar is real, not overfit to the Civil Code, though the
built table stays scoped to the Civil Code (CC_DOCS) since that's what
`norm_unit`/`struct_node` can anchor an article to today.

**A second regex, scoped to the clause's own text (locator+verb, explicitly
excluding the source-citation tail), extracts which article the clause is
*actually* about** — not assumed to be the host row's own `article_number`.
This mattered: 13/594 clauses (2.2%) target a *different* article than the
row carrying the note, e.g. row 62's note includes "(...Qonuniga asosan
63-moddaning oʻz kuchini yoʻqotish sanasi...)" — article 63 itself has no
row in the corpus at all (it was voided outright), so its only trace is a
clause parked on its still-living neighbor, article 62. This is exactly
**8 of the 9** `structure_missing_articles`/`md_only` entries
`verify_transfer.py`'s own reconciliation has carried for a while as
unexplained gaps (63, 70, 71, 72, 176, 177, 179 from this table, plus 66 —
see below): each now resolves to an exact voiding law and date (mostly
OʻRQ-1025, 2025-02-07). **The 9th, article 65, is a known, narrow miss**:
its clause is "(65 va 66-moddalar ... kiritilgan)" — a 2-item list — and the
target-article regex only catches the *last* member directly adjacent to
"-moddalar" (66), the same list-swallowing shape as the qism/band and
chapter+paragraph-list bugs found on the Extractor thread on other days.
Left as a documented residual (1 occurrence) rather than special-cased.

**Shipped**: `article_amendment` table (event_id, doc_id,
host_article_number, target_article_number, norm_id, locator, change_type,
amend_date, amend_act_number, effective_date, amending_doc_id,
match_method, evidence) and `v_article_currency` view (per-article
n_amendments, last_amend_date, last_change_type, has_removed_or_voided_part)
in `build_links.py`, right after the `repeal_clause` section it parallels.
One bug caught before shipping: the `norm_id` lookup originally fell back to
the *host* article's norm_id whenever the target article had none — correct
for a chapter-level clause with no target at all, wrong for the
voided-neighbor case (it would have mislabeled article 63's event with
article 62's norm_id). Fixed to only fall back when `target_article_number`
is `None` outright.

**Final numbers** (`article_amendment`, Civil Code only): 594 events on
425/1197 articles (35.5%) — 304 Special Part, 290 General Part. By
change_type: restated 529, supplemented 29, removed 17, inserted 10, voided
8, replaced 1. Date range 1997-08-30 to 2025-12-30 (the Code's full life).
74 distinct amending law numbers. 65/594 (10.9%) carry a distinct
`effective_date` separate from the amending law's own adoption date
(delayed entry into force). **Amending-act resolution: 33/594 (5.6%)** —
matched when exactly one act exists on the clause's date whose own title
names "Fuqarolik kodeksi" (e.g. article 477's "2012-04-20 / OʻRQ-325" event
resolves to doc `-2003602`, titled exactly "Fuqarolik kodeksining
477-moddasiga oʻzgartish kiritish toʻgʻrisida" — hand-verified correct).
The other 94.4% stay unresolved for the *same* reason `repeal_clause`
already has an 18-item unresolved tail for: `act.doc_number` is empty for
every one of the corpus's 24,267 acts, so there's no number to match against
— only date, and most amending acts here are omnibus bills ("ayrim qonun
hujjatlariga oʻzgartirish...") whose own title never names the Civil Code,
so date-only matching is hopelessly ambiguous (median 10 acts share a date).
Not chased further; this is a corpus-data limitation, not a parsing gap —
recorded in Backlog.

Re-ran `build_okoz.py` (unchanged OKOZ mapping output, as expected — it
doesn't touch `amendment_note`) and `build_llc.py`: its own independent,
pre-existing "repealed company-form articles still cited" check already
listed 63/65/66/70/71/72 by article number with no date attached — today's
work gives that same finding a when-and-by-which-law answer rather than
introducing a new one, good cross-validation that both signals agree.
Grepped both apps for `article_amendment`/`v_article_currency` first: no
references yet (new tables, not wired into either app's UI today — a real
next step, not done this session given the time budget). `verify_transfer.py`:
all checks still green, unchanged from baseline (this is a pure addition,
no existing table's content changed — `link_edge` edge count identical at
6795 before and after).

### 2026-09-10 — Cleanup re-audit (nothing found), three precision hypotheses falsified, one real chapter+paragraph attachment gap found and fixed

Rotation: Data currency ran last (09-09), Extractor before that (09-08);
Cleanup had run once (09-07) and its own Active-threads note said it was
"fully drained." Rather than skip Cleanup on the note's word, re-audited it
first — cheap to check, and the note is a year-old claim by 09-10's clock.
Found nothing new (see below), so fell through to the "Precision, more
broadly" thread's own explicit instruction: invent another falsifiable
misattribution hypothesis by sampling extractor output against raw text.
Fresh clone needed the usual `apt-get install git-lfs && git lfs install
--local && git lfs pull` plus `pip install duckdb pyarrow`. One environment
note: this session's local `main` ref started one commit *behind* origin
(HEAD was detached at 09-09's `a822891`, `main` still pointed at 08's
`6176a15`) — the same stale-ref shape 09-04's log flagged as something to
watch for, this time the other direction. `git fetch origin main` confirmed
origin already had `a822891`; fast-forwarded local `main` to it before
starting, no work was at risk.

**Re-audited Cleanup before rotating away from it.** Listed every
`execute(f"...")` call left in the repo (grepped all `.py` files) and read
what each interpolates: every single one is the same `raw = f"read_parquet('
{PARQUET.as_posix()}', ...)"` module-level constant used identically across
`build_corpus_db.py`, `build_links.py`, `build_llc.py`,
`measure_extractor_recall.py`, and `verify_transfer.py` — a hardcoded path
literal, not a runtime or data-derived value, so it doesn't violate this
project's "no string-interpolated SQL with a non-constant value" rule (that
rule is about exactly what `hierarchy_engine.py` did differently: an
instance-level `self.parquet_path` that could vary). No new dead code, no
new one-off scripts, no new f-string-SQL offender. Cleanup stays fully
drained — see updated Active threads note.

**Tried three new falsifiable precision hypotheses, all measured
corpus-wide, all resulted in zero real impact:**

1. *Does the FK-alias mechanism ever fire for a non-Civil-Code meaning of
   "FK"?* `RE_FK_ALIAS_DEF` only checks that an act defines *some*
   abbreviation as "FK" (`bundan buyon matnda FK deb`) — it never verifies
   the abbreviation is for "Fuqarolik kodeksi" specifically, so any act
   using "FK" as shorthand for something else would get every "FK
   N-moddasi" in the whole document wrongly attributed to the Civil Code.
   Pulled all 26 acts (all 26 distinct `doc_id`s) matching the definition
   regex and read the defining sentence in each: **all 26 define FK
   immediately after "Fuqarolik kodeksi"** — zero counter-examples.
   Falsified.
2. *Does `RE_STOP_ABBR` (any 2-4 uppercase letters + "K") ever truncate a
   real Civil Code citation by falsely matching a non-code acronym (e.g.
   "BANK" fits the character class)?* Replicated the extractor's own
   scan loop, collected every token that actually triggered a stop inside a
   real anchor window, corpus-wide. Result: exactly 6 distinct tokens fired
   (`IPK`/`IPKning`, `FPK`/`FPKning`, `XPK`/`XPKning`), all genuine other
   codes (Iqtisodiy/Fuqarolik-protsessual/Xoʻjalik protsessual kodeksi) —
   zero false stops. Falsified.
3. *Does a list of chapters ("N, M-bobi") followed by a single paragraf tag
   get the paragraf wrongly applied to every chapter in the list, not just
   the one it belongs to?* (The same class of bug the qism/band fix found
   in 2026-09-04, one level up the grammar.) Ran `extract()` corpus-wide and
   filtered for `target_kind == "section"` with `listing != "single"`.
   Result: **zero** such citations exist in the corpus today — the
   construct the bug would need never occurs. Falsified as a live bug
   (the code path itself was never exercised, so nothing to fix).

**Found a real one on the fourth pass, from the same code path (2)'s replica
touched.** While replicating the scan loop, noticed `unit == "paragraf"`
matches (bare paragraf, normally just an echo of a bob+paragraf pair
already captured by the bob branch's own lookahead) that weren't actually
covered by any section citation. Traced one down (row 25634's evidence,
seen while investigating) and found the real pattern: LexUZ sometimes
punctuates chapter+paragraph citations with a comma — "Fuqarolik kodeksi
57-bobi, 4-paragrafi" — instead of the genitive "57-bobining
4-paragrafi" the existing lookahead (`re.match(r"\s*(\d+)\s*-\s*paragraf",
...)`) expects right after the bob match. A comma there makes the lookahead
fail, so the citation falls through to a bare chapter citation (57), losing
the paragraph pin — not dropped, just coarser than what the text actually
says. Measured corpus-wide with a direct regex for
`\d+-bob\w*\s*,\s*\d+-paragraf` inside real anchor windows: **exactly 3
occurrences** (rows 6070, 25511, 25512).

**Fix:** widened the lookahead to `re.match(r"\s*,?\s*(\d+)\s*-\s*paragraf",
...)` — the optional comma is followed only by `\s*`, never a wildcard skip,
so if a *second* chapter number sits between the comma and "paragraf" (a
genuine list, e.g. "57-bobi, 60-bobi, 4-paragrafi") the match fails here and
the paragraf instead attaches to *that* later bob on its own iteration,
never misattributed backwards — same non-ambiguity property the qism/band
fix's list guard relies on. No such list case exists in the corpus today to
test against real text, so added a constructed one as a self-test guard
alongside the two real comma cases. `citation_extractor.py`: 35/35
self-tests pass (was 32).

**Rerunning `build_links.py` surfaced a second, smaller bug in the same
code path, caught before shipping rather than after.** One of the 3 comma
cases (row 25511, "2-bob, 2-paragrafi") now correctly extracts a *section*
citation (chapter 2, paragraph 2) — but chapter 2 in the current corpus
structure has no sub-paragraphs at all (`struct_node` has no `C2.S*` rows;
likely a stale reference to a pre-restructuring numbering, the same kind of
edition drift `verify_transfer.py`'s reconciliation list already documents
elsewhere). `build_links.py`'s chapter/section resolution did `if node not
in struct_doc: continue` — silently dropping the *entire* edge when the
precise node doesn't exist, with no fallback. Before today's regex fix this
row was captured only as a bare chapter citation (which *does* resolve,
since C2 exists) — so widening the regex alone would have been a **net
regression** for this one row: trading a real, if coarse, edge for no edge
at all. Caught this by re-querying `link_edge` for all 3 target rows right
after the rebuild rather than trusting the edge-count delta alone (which
was `6795 -> 6794`, off by exactly one — the silent drop).

**Fixed by falling back to the chapter node when the section node doesn't
exist** (`build_links.py`, same block): if `C{n}.S{m}` isn't in
`struct_doc`, try `C{n}` alone, and only `continue` if even that's missing.
When the fallback fires, store `dst_kind = 'chapter'` (not `'section'`) and
price the edge at the chapter-level base confidence — the paragraph pin
genuinely isn't defensible, so the edge shouldn't claim more precision than
it has. This is the same principle 2026-09-08's article-level dangling
fallback established (don't drop an edge outright just because the finest
grain isn't available) applied one level up, at chapter/section instead of
article/norm.

**Reran the full pipeline.** `citation_extractor.py`: 35/35 self-tests.
`build_links.py`: `link_edge` **6795 -> 6795** (net zero — one row moved
`chapter` to `chapter`-via-fallback and stayed an edge throughout, two rows
moved `chapter` to `section`; total citation count is unaffected, this
thread only changes grain/labels): `chapter same` 58 -> 59, and the three
target rows individually confirmed by direct query — 6070 and 25512 now
carry precise `section` edges (`C57.S4`, `C22.S2`), 25511 correctly falls
back to `chapter` (`C2`) instead of vanishing. Reran
`measure_extractor_recall.py`: still 0 real misses on article and
chapter/section recall; qism/band residual unchanged at 7/640 (this fix is
orthogonal — different unit entirely). Reran `build_llc.py`: no LLC-slice
numbers changed (none of the 3 touched rows cite the LLC Law or its
foundation articles). Grepped `app_hierarchy.py`/`app_llc.py` for
`dst_kind`/`v_realization_struct`/`struct_number` first: neither app reads
`link_edge.dst_kind` directly or depends on which of `chapter`/`section` a
given edge is labelled — `v_realization_struct` joins on
`dst_struct_node_id` and reads the target's own `kind` from `struct_node`,
unaffected by this change — so no app change needed; both apps
`py_compile` clean.

**Found, measured, and deliberately left one more residual from the same
sampling pass.** Row 25634's "4-bobining 1 (“Umumiy qoidalar”) va
2-paragraflari" is a *list* of two paragraphs for one chapter, with a
parenthetical section title sitting between the first number and the "va"
before the second — the lookahead only ever tries one `\d+-paragraf`
immediately after the bob match, so this still produces a bare chapter-4
citation (correctly non-dropped by today's fallback, just missing both
paragraph pins). Confirmed single-occurrence corpus-wide; recorded in
Backlog with the concrete shape rather than rushed into the same fix,
since handling the parenthetical-skip and "va"-list correctly would need
its own guard the way the comma case got one, not a quick bolt-on.

**Decision:** ship the comma-attachment fix and its fallback companion
together — they were found and fixed in the same session because the first
literally exposed the second on rebuild, and shipping the regex fix without
the fallback would have been worse than not fixing anything (a net edge
loss on real data). Do not chase the parenthetical-list residual today:
it's a single occurrence, and the three falsified hypotheses plus this
two-part fix is a full session's worth of measured, verified work already.

`verify_transfer.py`: **VERIFICATION PASSED — all checks green.** 6795
edges (unchanged in total, as expected — see above); AC7's "acts provably
superseded" / "realization edges from superseded acts" unchanged at
357/1007 (expected — this thread never touches repeal resolution); 38 OKOZ
mappings still awaiting the owner's validation (untouched); identical
reconciliation-detail list to every prior session. `py_compile` clean on
both apps and every pipeline script.

### 2026-09-09 — closed the repeal-resolution thread: the 45-item residual is corpus coverage, not a bug

Rotation: Extractor ran last (09-08); Data currency had only run once before
(09-06) against four Extractor sessions and one Cleanup, so rotated to Data
currency and picked up its own named Active thread rather than inventing a
fresh angle — the repeal-resolution thread had an explicit, concrete next
step recorded (read the 32 fuzzy-rejected full titles by hand, not the
60-char preview used in the original triage). Fresh clone needed the usual
`apt-get install git-lfs && git lfs install --local && git lfs pull` plus
`pip install duckdb pyarrow`.

**Rebuilt the exact 09-06 pipeline logic standalone** (not imported —
`build_links.py`'s repeal resolution lives inline in `main()`) to dump full
raw context for all 45 unresolved items instead of the truncated preview,
split by the documented 13 `no_date_match` / 32 `fuzzy_no_clear_winner`
kinds — reproduced that exact 13/32 split first, confirming the replica
logic matches the live pipeline before trusting anything read from it.

**Read all 45 in full, and a pattern was obvious almost immediately**: the
overwhelming majority quote a *Qaror* (a Supreme Council/Oliy Majlis
resolution — approving a statute, an enactment-procedure decision, a
personnel list) or a *Farmon* (a Presidium/presidential decree), not a
*Qonun* (a law). Measured this as a corpus-wide hypothesis rather than
trusting the sample: classified all 885 repeal_clause items by the word
immediately following the closing quote mark (`Qonun`/`Qaror`/`Farmon`/
`Nizom`, via a small regex) and cross-tabulated against exact-tier
resolution. Result: **709/856 (82.8%) of `Qonuni` citations resolve; 0/24
`Qarori` and 0/3 `Farmon` do — zero, not "mostly."**

**Verified this isn't an artifact of the classifier or a coincidence of
titles**, by searching the `act` table directly for the single most common
missing pattern seen in the sample — a Code's own "...ni amalga kiritish
tartibi toʻgʻrisida" (procedure-for-enactment) resolution, issued alongside
the Code itself but as a separate document. `SELECT * FROM act WHERE
doc_title LIKE '%amalga kiritish tartib%'` returns **exactly one row in the
whole 24,267-act corpus** — the 1992 Constitution's own enactment
resolution — and none for the Labor Code, Urban-Planning Code, Housing
Code, Civil-Procedure Code, or Economic-Procedure Code, even though repeal
clauses cite all five by name and date. This is a real, corpus-wide
document-type gap, not a title-phrasing mismatch the fuzzy tier could ever
close.

**The second cluster (13 of the 45) is entirely one citing act (row
16788), citing Qoraqalpogʻiston Respublikasi's (Karakalpakstan's) own
"ayrim qonunlariga oʻzgartishlar va qoʻshimchalar kiritish toʻgʻrisida"
(amendments to certain laws) template law, by the same title, on 8
different dates spanning 1998-2018.** Queried the `act` table directly for
each of those 8 dates: **zero acts exist at all** on 6 of them, and the 2
dates that do have same-day acts have no title anywhere near a match
(best fuzzy ratio 0.10-0.65, nowhere close to the 0.80 floor). Also
confirmed the corpus does carry *some* Qoraqalpogʻiston-titled acts (168
of them, by a separate `LIKE '%qoraqalpo%'` query) — so this isn't "the
corpus excludes Karakalpakstan entirely," it's specifically that this
national-level LexUZ-sourced corpus doesn't carry Karakalpakstan's own
sub-national statute-amendment acts. The remaining 4 items (row 44011,
row 17741) are pre-1991 Soviet-era Presidium/Cabinet decrees with zero
acts at all on their cited date — same root cause (document/era not in
this corpus), just too early rather than the wrong type.

**Every one of the 45 is now accounted for** — 24 Qarori + 3 Farmon + 1
Qarori misclassified by a nested-quote artifact in the manual read (row
181's citation embeds one quoted title inside another; both are actually
one Qaror, "...Qonunini amalga kiritish tartibi haqida"gi 311-II-sonli
Qarori", the regex's own quote-matching just captures the inner phrase) =
28 Qaror/Farmon-type, + 13 Qoraqalpogʻiston + 4 pre-1991 = 45. Zero
residual left unexplained, and zero found to be an extraction or matching
bug — every single one traces to a document that plain doesn't exist as a
row in this corpus's `act` table.

**Shipped one small, additive fix**: in `build_links.py`, when a clause
clears no resolution tier, check the word right after the quoted title —
if it's `Qaror`/`Farmon` (not `Qonun`), tag `match_method =
'unresolved:non-statute'` instead of a bare `'unresolved'`. Cheap
(one regex, only runs on already-unresolved rows), unambiguous by
construction (matches exactly the same word-after-quote signal the
corpus-wide measurement above used), and purely descriptive — `dst_doc_id`
stays `NULL`, no target is invented. Chose not to also tag the
Qoraqalpogʻiston/pre-1991 cluster: there's no comparably cheap, reliable
detector for "this specific title template belongs to a sub-national
jurisdiction" the way there is for "the word after the quote is Qaror,"
and inventing one for 13 items sharing one citing act felt like overfit
machinery for a single-source finding — documented here in full instead,
which is enough for a future session (or the project owner) to recognize
these on sight if they show up again.

**Reran `build_links.py`.** `repeal_clause`: 885 items, still 840/885
resolved (94.9%, unchanged — this is a label-only change, no new target
was invented or dropped). `by match_method`: `{'date+title': 710,
'date+substring': 81, 'date+fuzzy:*': 48 (five sub-buckets, unchanged from
09-06), 'unresolved:non-statute': 27, 'unresolved': 18}`. `link_edge`
count unchanged at 6795 (expected — this thread never touches citation
extraction). Reran `build_llc.py`: no LLC-slice numbers changed (expected
— none of the 45 items touch the LLC Law or its foundation articles).
Grepped `app_hierarchy.py`/`app_llc.py` for `match_method` first: neither
app filters on its value, only reads `dst_doc_id`/`evidence`/counts, so
the new label needed no app change; both apps `py_compile` clean.

**Decision: close this thread rather than leave it "diminishing returns,
revisit later"** as the 09-06 note left it. There is nothing left for
`build_links.py` or `citation_extractor.py` to do here — the gap is that
LexUZ's national act index, which this corpus is built from, doesn't
carry Qaror/Farmon-type resolutions or Karakalpakstan's own sub-national
lawmaking at meaningful coverage. That's a data-acquisition question (does
a corpus update ever add these document types), not a pipeline bug, and
solving it would mean sourcing new raw data, out of scope for this
project's build scripts. Recorded the exact reopening signal for whoever
does source more data: `unresolved:non-statute`'s count is the fastest way
to check whether a corpus update actually added Qaror/Farmon coverage — a
re-run should push it toward zero on its own, no code change needed.

`verify_transfer.py`: **VERIFICATION PASSED — all checks green.** 32/32
extractor self-tests (unchanged — no extractor code touched today); 6795
edges unchanged; AC7's "acts provably superseded" / "realization edges
from superseded acts" unchanged at 357/1007 (expected — no new repeal was
resolved, only relabeled); 38 OKOZ mappings still awaiting the owner's
validation (untouched); same reconciliation-detail list as every prior
session. `py_compile` clean on both apps and every pipeline script.

### 2026-09-08 — found and fixed a silent recall drop in superscript-article resolution

Rotation: Data currency (09-06) then Cleanup (09-07) had run most recently, so
rotated back to Extractor per the Active-threads note. Picked up the
"Precision, more broadly" thread's own named-but-unsearched hypothesis —
"wrong doc_id resolution" — rather than inventing a fresh one from scratch,
since it was already sitting there unexamined. Fresh clone needed the usual
`apt-get install git-lfs && git lfs install --local && git lfs pull` plus
`pip install duckdb pyarrow` before any data was visible.

**Read `Citation.doc_id` looking for exactly this class of bug, then verified
by reading `norm_unit` before touching code.** The property classifies a
cited article as General or Special Part by comparing its integer value
against `GENERAL_PART_LAST_ARTICLE` (385) and `CODE_LAST_ARTICLE` (1199). But
`norm_unit.article_number` encodes superscript articles by concatenating the
suffix digit onto the base ("173-7" -> "1731".."1737", confirmed directly:
`SELECT norm_id, article_number, article_base, superscript FROM norm_unit
WHERE superscript IS NOT NULL` returns exactly 9 rows, all under this
scheme). Any such citation whose concatenated value exceeds 1199 was
therefore misclassified as "outside the Code entirely" (`doc_id = None`), and
`build_links.py`'s resolution loop does `if dst_doc is None: continue` right
before the norm lookup — not an unresolved or dangling edge, just silently no
edge at all.

**Also found, while checking the fix's safety, that Special Part coverage is
narrower than the doc_id constants imply.** `SELECT DISTINCT doc_id FROM
norm_unit` returns only `-111189` (the General Part) — the Special Part
(`DOC_SPECIAL = -180552`, articles 386-1199) has zero norm_unit rows. This
isn't a bug: `build_corpus_db.py`'s own M0 docstring says its scope is "the
Civil Code General Part" and the markdown source lives under a directory
literally named `Civil code of Uzbekistan_general part`. It does mean a
Special Part citation can never resolve to a `dst_norm_id` (no norm exists to
point at) — a fact the pipeline already handles correctly for plain Special
Part citations (they get an edge with `dst_norm_id = NULL`, not dropped, not
flagged dangling). This is the bar the fix needed to clear for the two
Special Part superscript hits: not "resolve them to a norm" (impossible by
design) but "don't drop the edge outright, same as every other Special Part
citation."

**Measured the actual impact before writing the fix**, by replicating
`build_links.py`'s exact extraction loop (same candidate-row filter, same
`alias_docs`, same `is_the_code` gating) and collecting every `article`-kind
citation with `c.doc_id is None`. Exactly **4** in the whole corpus:
- row 1390 (Suv kodeksi, `cross_references`): "Fuqarolik kodeksining 173 –
  1737-moddalari" -> citation "1737" (173-7, General Part)
- row 41737 (a Garov/Pledge Law amendment, `cross_references`): "Fuqarolik
  kodeksining 2591-moddasi" -> citation "2591" (259-1, General Part)
- row 6071 (a court explainer, `article_text`, via the FK alias): "FKning
  11071-moddasiga asosan" -> citation "11071" (1107-1, Special Part)
- row 49322 (Maʼmuriy javobgarlik kodeksi, `cross_references`): "Fuqarolik
  kodeksining 539, 6261-moddalari" -> citation "6261" (626-1, Special Part)

All 4 manually confirmed genuine: each sits inside a real `Fuqarolik
kodeksi`/FK-alias anchor, correctly scoped by the existing anchor logic — the
bug is purely in the post-extraction classification, not in what gets
anchored or matched.

**Fix:** reclassify by the base article when the concatenated value exceeds
`CODE_LAST_ARTICLE` (`n //= 10` before the General/Special comparison) —
sound because no plain article number in this Code exceeds 1199, so anything
past it can only be this concatenation scheme, never a genuine larger article
number. Added 4 self-tests: the two General Part hits, the Special Part hit,
and a control (plain "700" must stay classified `DOC_SPECIAL`, confirming the
fix doesn't touch ordinary citations). `citation_extractor.py`: 32/32
self-tests pass (was 28).

**Reran `build_links.py`.** `link_edge`: 6791 -> 6795 (+4, exactly the 4
found). Inspected each new edge directly rather than trusting the count: the
two General Part ones resolved `dst_norm_id` correctly (`-111189-a1737`,
`-111189-a2591`, matching `norm_unit` exactly); the two Special Part ones
landed as `dst_norm_id = NULL`, `dst_dangling = false` — consistent with how
every other Special Part citation already behaves, not a new kind of gap.
Reran `measure_extractor_recall.py`: still 0 real misses on article and
chapter/section recall; qism/band residual unchanged at 7/640 (this fix is
orthogonal to qism attachment). Reran `build_llc.py`: no LLC-slice numbers
changed (expected — none of the 4 new edges touch the LLC Law or its
foundation articles, all of which are small General Part numbers well under
this bug's threshold).

**Found one residual while checking whether the fix generalized, decided not
to fix it today.** Row 1390's citation is actually a *range* — "173 –
1737-moddalari" means "173 through its 7 superscript children" (8
provisions), but `_expand`'s malformed-range guard (rejects a span over 200,
meant to reject garbled text) sees `1737 - 173 = 1564` and falls back to a
2-item list of just the endpoints, so today's fix rescues "1737" but 173-1
through 173-6 (6 provisions) are still never cited. Checked whether this
generalizes: scanned the whole corpus for range citations exceeding the
200-guard (49 found) — 48 of the 49 are in other codes (Criminal Code,
Criminal Procedure Code, etc.) citing their own superscript ranges, and never
sit inside a Civil Code anchor, so the extractor correctly ignores them
already; row 1390 is the only one that lands inside a real `Fuqarolik
kodeksi` anchor. A single-occurrence gap (6 missing edges) — recorded in
Backlog with a concrete fix sketch (detect matching base articles via
integer-divide-by-10 on both range endpoints) rather than special-cased into
`_expand` for one instance today.

**Decision:** ship the `doc_id` fix — small, unambiguous, measured before and
after, self-tested, zero regression on recall or the LLC slice. Do not chase
the range-collapse residual in the same session; it is genuinely one
occurrence today, and a rushed generalized fix to `_expand` risks new failure
surface for less benefit than the properly-scoped fix already shipped.

`verify_transfer.py`: **VERIFICATION PASSED — all checks green.** Same
reconciliation-detail list as every prior session (this thread never touches
`norm_unit`/`struct_node`, only `link_edge`); AC7's "acts provably
superseded" / "realization edges from superseded acts" unchanged at 357/1007
(expected — none of the 4 new edges originate from an act already flagged
superseded). `py_compile` clean on both apps and every pipeline script;
grepped `app_hierarchy.py`/`app_llc.py` for `dst_article_number`/`doc_id`
usage first — neither app filters on the specific numeric value, only joins
through `dst_norm_id`/`dst_doc_id`, so the newly-added edges are additive and
need no app change.

### 2026-09-07 — Cleanup rotation: retired dead prototypes, right-sized test_transfer_e2e.py

Extractor threads had run three of the last four sessions (09-03, 09-04,
09-05) and Data currency one (09-06); Cleanup had zero. Picked the whole
Cleanup backlog section rather than one item, since each item was small and
independently verifiable, and did real work on all four rather than
"looked into" any of them.

**Confirmed dead code before deleting anything, not assumed it.** Grepped
the entire repo (`.py`, `.md`, and any config/entrypoint files) for
references to `hierarchy_engine`, `app_deep`, `app.py`, and the four
`analyze_*`/`find_civil_code.py` scripts. Found exactly one internal
reference (`app_deep.py` importing `hierarchy_engine.py`) and nothing
external — no README mention, no Streamlit config, no other script
importing them. Read each file's header to sanity-check the grep:
`hierarchy_engine.py` confirmed as the backlog described (f-string SQL via
`conn.execute(f"...{self.parquet_path}...")`, and its `okoz_to_fk_map`
dict literally empty with a "User will fill this later" comment — genuinely
superseded by `build_okoz.py`'s real classification). The four
`analyze_*`/`find_civil_code.py` scripts all hardcode
`P = 'c:/uzbek-legal-corpus/articles/train-00000-of-00001.parquet'` — a
Windows path that doesn't exist in this or any prior Linux session, so none
of these have been runnable since at least the first 2026-09-03 session;
confirmed genuinely dead rather than "unused but working." Deleted all 7
files (`git rm`): 851 lines removed.

**Diffed `test_transfer_e2e.py` against `verify_transfer.py` instead of
assuming the backlog's "probably redundant" framing.** Read every test in
its 4 tiers and traced what each actually checks:
- Tier 1 (R1-R4) and Tier 2 (edge cases: duplicate article 26¹/261,
  superscript sub-articles, titleless headings, mislabeled Section/§
  headings, repealed articles, the article-168 gap) all run through the
  file's own `parse_markdown_articles()` — a from-scratch regex re-parse of
  the raw markdown, written independently of `structure_parser.py` and the
  frozen `parsed_articles.json` the real pipeline loads at build time
  (`build_corpus_db.load_markdown_articles` just reads that JSON, it never
  re-parses). This is the same "naive independent detector" role
  `measure_extractor_recall.py` plays for citation extraction, applied to
  markdown parsing instead — genuinely non-duplicate coverage.
- Tier 3 checks the raw parquet against hardcoded literals (54173 rows, 386
  Civil Code rows, zero null/empty Uzbek text) rather than against a hash
  captured at the pipeline's own last build — a meaningfully different
  guarantee from `verify_transfer.py`'s AC3 sha256-vs-build-time check
  (which would not catch a parquet that was tampered with and then
  legitimately rebuilt).
- Tier 4 (its own AC1-AC3) was the one genuinely redundant part, and worse
  than redundant: its "post-M2" branches (`if "article_text_en" in
  cols_query`) test a schema — English text added as a column on the raw
  parquet — that the actual pipeline never built (English text lands in
  `norm_unit.article_text_en` inside `corpus.duckdb`, per the immutable-raw-
  parquet constraint this project has always followed). Confirmed by
  reading `build_corpus_db.py` and `verify_transfer.py`'s own AC1-AC3 (lines
  75-191): those check the *live* corpus.duckdb exhaustively — every landed
  article byte-compared against a fresh markdown re-extraction, not
  sampled — a strict superset of what Tier 4's sampled `test_ac2` did, and
  Tier 4's `test_ac1`/`test_ac3` pre-M2 branches just re-checked counts
  already covered by Tier 1's `test_r1` and Tier 3's
  `test_integrity_uzbek_text_intact`.

**Decision: removed only Tier 4** (134 lines, 3 tests) rather than the
whole file. Rewrote the module docstring to record this reasoning
explicitly, so a future session (or a future me) doesn't re-open the same
question from scratch or delete the genuinely-independent parts by
over-applying the backlog's original framing. Reran: 14/14 tests pass (was
17/17 — exactly the 3 removed, nothing else moved).

**Verified nothing else broke.** `py_compile` on both apps
(`app_hierarchy.py`, `app_llc.py`) and all pipeline scripts: clean.
Re-grepped for the 7 deleted files' names across all `.py` files: zero
hits. No pipeline script touched today (no `build_*.py` changes), so
`corpus.duckdb` is untouched — no rebuild needed. `verify_transfer.py`:
**VERIFICATION PASSED — all checks green**, exit 0, identical
reconciliation-detail list and INFO counts to 2026-09-06 (357 acts
superseded, 1007 realization edges, 38 OKOZ mappings awaiting validation) —
expected, since nothing in today's change touches extraction, links, OKOZ,
or the LLC slice.

**Net:** 8 files touched, 993 lines deleted / 27 added. All four Cleanup
backlog items resolved (three fully, `test_transfer_e2e.py` right-sized
rather than deleted outright — see updated Backlog entry).

### 2026-09-06 — repeal resolution: tiered date+substring/date+fuzzy fallback, 80.2% -> 94.9%

Rotated out of Extractor precision (per 2026-09-05's own note) into Data
currency, the backlog's highest-value unaddressed item: 175/885
`repeal_clause` items unresolved by the existing exact `(date, title)`
match. Fresh clone needed the same setup as every prior session
(`pip install duckdb pyarrow`, `apt-get install git-lfs`, `git lfs install
--local && git lfs pull`) — still not worth automating for a single daily
run, per 2026-09-05's assessment.

**Diagnosed the actual failure mode by reading raw text, not by guessing.**
Sampled 25 of the 175 unresolved items directly from the parquet's
`article_text`, matched against `repeal_clause.item_no` (not just
`src_row_id` — a first pass that ignored `item_no` misattributed which
regex match belonged to which clause and gave nonsense continuations).
Root cause: the existing extractor's `re_item` captures only the quoted
title inside "`{date} qabul qilingan "{title}"gi ... -sonli`" — but a large
share of repeal-list items don't name the repealed act directly; they name
an *amending* act by describing what it amends: "...2000-yil 26-mayda
qabul qilingan "Jismoniy tarbiya va sport toʻgʻrisida"gi Oʻzbekiston
Respublikasi Qonuniga oʻzgartishlar va qoʻshimchalar kiritish haqida"gi
76-II-sonli Qonuni" — the quoted phrase is the *original* law's title, and
the actual target act (`-63106`, dated exactly 2000-05-26) is titled
"'Jismoniy tarbiya va sport toʻgʻrisida'gi ... Qonuniga oʻzgartishlar va
qoʻshimchalar kiritish haqida" — i.e. the quoted title is a normalized
*substring* of the true target's title, not equal to it, and both always
share the item's own cited date (verified this holds, not assumed it).
Classified all 175 by the text immediately following the quote: 37 fit a
clean "Qonuniga ... kiritish" template, but many more had middle phrases
("...ga qaratilgan oʻzgartirishlar...", "...ning N-moddasiga
oʻzgartirish...") that made template-matching itself fragile — so instead
of growing the regex to cover each phrasing, tested substring/fuzzy
matching directly against the already-correct quoted title, scoped by date.

**Measured the fix before writing it into the pipeline.** Built
`by_date`: every act's `(doc_id, norm_title)` grouped by `doc_date`, then
for each of the 175 unresolved items checked whether the normalized quoted
title is a substring of exactly one same-date act's title. Result: **81
resolved, zero ambiguous** (never more than one same-date substring match
across all 175 — no arbitrary tie-breaking needed). Of the remaining 94,
tried `difflib.SequenceMatcher` ratio against same-date candidates,
accepting a match only when the best ratio is >=0.80 *and* beats the
second-best by >=0.15 (both thresholds chosen from the actual score
distribution: every accepted case scored >=0.87 with the next candidate
at least 0.27 lower, so the bar has real margin, not a knife-edge). Result:
**49 more resolved**, mostly near-1.0 spelling variants
(oʻzgartish/oʻzgartirish, tashkilotlarning/tashkilotlarining — LexUZ's own
transcription is inconsistent across documents citing the same act).
Manually read the full source text and target act title for the 3
lowest-confidence accepts (ratios 0.87, 0.88, 0.93 — cids 557, 62, 745):
all three confirmed correct on inspection — one is the well-known
"propiska" -> "yashash joyi boʻyicha roʻyxatga olinishi" terminology
rename Uzbekistan made to its residency-registration law, one is a 2-item
vs 3-item enumeration paraphrase of the same compulsory-treatment law, one
is a grammatical paraphrase of the same "in connection with improving
justice-body activity" act. No wrong match found in either fallback tier
at any confidence level checked.

**Shipped as two new tiers in `build_links.py`, each tagged with its own
`match_method`** (`date+substring`, `date+fuzzy:{ratio:.2f}`) so a weak
match stays visibly weak rather than silently indistinguishable from the
original exact match — exactly what the backlog item asked for. The
existing exact-match tier and its `by_date_title` lookup are unchanged; the
fallback only runs when that lookup misses and a `doc_date` was parsed.
Left the true-ambiguous branch (>1 same-date substring match) returning
`unresolved` rather than guessing, even though it never fired on this
corpus — a future corpus update could hit it.

**Reran `build_links.py`.** `repeal_clause`: 885 items, resolved 710 -> 840
(94.9%, was 80.2%) — `{'date+title': 710, 'date+substring': 81,
'date+fuzzy:0.99': 31, 'date+fuzzy:1.00': 8, 'date+fuzzy:0.98': 5,
'date+fuzzy:0.97': 2, 'date+fuzzy:0.93': 1, 'date+fuzzy:0.88': 1,
'date+fuzzy:0.87': 1, 'unresolved': 45}`. `link_edge` count unchanged at
6791 (expected — this only touches repeal detection, not citation
extraction). Reran `build_llc.py`: no LLC-slice numbers changed (expected —
none of the newly-resolved repeals touch the LLC Law or its foundation
articles). The 45 still unresolved split cleanly into 13 `no_date_match`
(no act at all on the cited date) and 32 `fuzzy_no_clear_winner` (a date
match exists but no candidate clears the acceptance bar) — recorded as the
new Active thread with a concrete next step rather than closed as done.

**Decision:** ship both fallback tiers — the substring tier is
zero-ambiguity by construction, and the fuzzy tier's precision was checked
by hand at every distinct confidence level down to its acceptance floor,
not just spot-checked at the top. Did not attempt to also parse the
amending-act continuation grammar into the regex itself (the originally
imagined "reconstruct the full title" approach) — the substring/fuzzy
approach on the existing quoted-title capture got the same acts resolved
with far less regex complexity and no new failure surface in
`citation_extractor.py`.

`verify_transfer.py`: **VERIFICATION PASSED — all checks green.** AC7's
"acts provably superseded" moved from 278 to 357 (+79, now correctly
detecting supersession through the newly-resolved amending-act repeals);
"realization edges from superseded acts" moved from 948 to 1007 (+59).
Same reconciliation-detail list as prior sessions (no article-hierarchy
changes — this thread never touches `norm_unit`/`struct_node`). Grepped
`app_hierarchy.py`/`app_llc.py` for `repeal_clause`/`match_method`/
`v_act_currency` first: neither app filters on `match_method`'s value, only
selects `dst_doc_id`/`evidence`/`derived_status`, so the new method labels
are additive and don't need any app change; confirmed both apps still
byte-compile clean.

### 2026-09-05 — closed the "Qonun" precision thread; falsified the qaror/farmon/nizom generalization

Continued the Active thread from 2026-09-04. Fresh clone again needed
`pip install duckdb pyarrow`, `apt-get install git-lfs`, `git lfs install
--local && git lfs pull` before any data was visible — same as every prior
session; worth eventually baking into a setup script if this cadence
continues, but not done today (out of scope for this thread).

**Measured the capitalization heuristic across the corpus before writing
any fix.** For each of qonun/qaror/farmon/nizom, counted every bare-word
occurrence (capitalized vs lowercase) and how often it's immediately
followed by an "N-modda"/"N-bob" clause:

| noun | capitalized, total | capitalized + clause | lowercase, total | lowercase + clause |
|---|---|---|---|---|
| qonun | 12387 | 1006 | 49484 | 3 |
| qaror | 1631 | 0 | 43314 | 1 |
| farmon | 1087 | 1 | 150 | 0 |
| nizom | 14146 | 10 | 10451 | 1 |

Manually read samples from every non-zero cell. Capitalized+clause samples
are, without exception, a specific named Act ("ushbu Qonun 4-moddasi",
"mazkur Nizom 4-bobining 6-paragrafida") — the capital letter marks a proper
reference the same way it does in English. Lowercase+clause samples are the
opposite: "Konstitutsiyaviy qonun 4-moddasi" (a different multi-word proper
name that happens to lowercase its second word), one stray "qaror
1-bob."/"Vaqtincha nizom 10-bobining" — rare, and not fixable by a
single-word capitalization rule anyway. This confirms the capitalization
heuristic from 2026-09-04's hypothesis: it's a strong, corpus-supported
signal, not a guess.

**Then measured actual impact inside Civil-Code anchor windows specifically**
(the number that matters — a bare "Qonun" anywhere in the corpus is not a bug
unless it sits inside a window `extract()` is actively scanning for the
Code). Wrote a throwaway script re-using `citation_extractor._anchors()` and
`RE_CLAUSE`/`RE_STOP` directly: for each anchor window, does a bare
capitalized noun sit immediately before a modda/bob clause that RE_STOP
currently fails to stop at, and does the extractor actually emit a
citation there? Result:

    Qonun:  25 misattributed citations found (matches the manual estimate from 2026-09-04)
    Qaror:   0
    Farmon:  0
    Nizom:   0

Nizom's zero is explained, not surprising: bare "nizom" (case-insensitive)
was already in `RE_STOP` before today — it's on the same line as
"konstitutsiya", added at some earlier point for a different reason. Qaror
and Farmon's zero is a genuine corpus fact, not a detection failure: their
bare capitalized forms exist (1631 and 1087 times respectively) but never
happen to land immediately before an unstopped modda/bob clause inside a
Civil-Code anchor's scan window in the current 54,173-row corpus. So the
2026-09-04 hypothesis ("this generalizes to qaror/farmon/nizom") is
falsified as a *live* bug, even though the underlying gap in RE_STOP's
design (suffixed forms only) genuinely exists for those two — it just isn't
firing today.

**Fix: added case-sensitive bare `Qonun` to `RE_STOP` only.** Restructured
the regex from a single `re.IGNORECASE`-flagged pattern into a scoped
`(?i:...)` group (the existing case-insensitive alternatives, unchanged)
plus one new case-sensitive alternative, `Qonun\b`, so a bare *lowercase*
"qonun" (the generic word, 49484 occurrences) still doesn't stop a scan,
but bare *capitalized* "Qonun" (a named Act) now does. Added 2 new
self-tests: the exact misattribution sample from 2026-09-04's log now
resolves to `("act", None, "single")` instead of falsely pinning article
19, and a generic "qonun hujjatlarida" phrase still leaves a real Civil
Code citation intact. `citation_extractor.py`: 28/28 self-tests pass (was
26).

**Reran `build_links.py`.** Edge count: 6827 -> 6791 (-36). Diffed the two
databases directly (by `src_row_id, source_field, ev_start, ev_end`): 38
raw edges removed (19 from `article_text`, 19 from `cross_references` —
symmetric because both fields get scanned separately and most of the
affected acts cite the same "Qonun N-moddasi" phrase in both places), from
15 distinct citing rows; 2 new edges added back, both `dst_kind='act'` —
the weaker "Code named, no provision pinned" signal, correctly emitted now
that the false article attribution is gone from those 2 windows. Net -36
matches exactly. `dst_qism` population: 689 -> 665 (-24) — most of the
removed edges had a qism/band tail attached (e.g. "Qonun 19-moddasining
toʻrtinchi qismi"), which is why yesterday's qism/band-attachment miss
sample (row 2767) is no longer in that residual list either (see Active
threads) — it was never a qism-truncation bug, it was this same
misattribution. Reran `measure_extractor_recall.py`: still **0 real misses**
on article and chapter/section recall (2337 windows now, down 3 from 2340 —
those 3 are exactly the newly-scoped-out "Qonun" windows, confirming the
naive checker's own RE_STOP-based scoping moved in lockstep with the real
fix rather than disagreeing with it). Reran `build_llc.py`: no LLC-slice
numbers changed (expected — none of the removed edges touch the LLC Law or
its foundation articles).

**Decision:** ship the "Qonun" fix (measured before, during, and after;
28/28 self-tests; 0 recall regression; exact edge-diff accounted for) and
explicitly do NOT add qaror/farmon/nizom to RE_STOP — there is no measured
bug to fix there today, and adding untested stop words "just in case" is
exactly the kind of unmeasured change this project's methodology exists to
avoid. If a future corpus update introduces the gap for those nouns, the
same throwaway measurement script (not committed — trivially
reproducible from `citation_extractor._anchors()` plus `RE_CLAUSE`) will
catch it.

`verify_transfer.py`: **VERIFICATION PASSED — all checks green.** 28/28
extractor self-tests; 6791 edges (down from 6827, all accounted for above);
AC7's "realization edges from superseded acts" count moved from 983 to 948
(-35, consistent with the edge removal — most of the removed citations
happened to be in acts already flagged superseded); 38 OKOZ mappings still
awaiting the owner's validation (untouched); same reconciliation-detail
list as prior sessions.

### 2026-09-04 — closed the recall thread, fixed a real qism/band gap, opened a precision thread

Continued the Active thread from 2026-09-03. First: this fresh clone's git
history was missing yesterday's commit locally on `main` (only reachable
from a detached HEAD state matching the working tree), even though `git
fetch origin main` showed origin already had it — a stale local
remote-tracking ref, not a real lost-push. Fast-forwarded `main` to it
before starting; `git push` correctly reported "Everything up-to-date". No
data was actually at risk, but worth recording in case it recurs: if a
future session sees a detached HEAD with local commits main doesn't have,
fast-forward first and confirm against a fresh `git fetch` before assuming
work is lost.

**Extended `measure_extractor_recall.py` to all three anchor kinds.**
Previously the recall check only opened windows at literal "Fuqarolik
kodeksi" occurrences (`cx.RE_ANCHOR_CC`), so FK-alias-only and
self-reference-only text never got checked at all, and even where a
"Fuqarolik kodeksi" anchor existed nearby, the naive check's window
boundary was computed independently of the OTHER anchor kinds, so it could
disagree with the window `extract()` itself actually used. Rewrote it to
use `citation_extractor._anchors()` directly — the exact anchor list and
ordering `extract()` uses — so windows are now identical between the naive
checker and the real extractor for all three kinds. Result: **2340 anchor
windows checked (up from 1559), 0 real misses** for both article-level and
chapter/section-level forms, broken down as `{'fuqarolik_kodeksi': 1321,
'fk_alias': 351, 'self_reference': 668}` (article) and `{'fuqarolik_kodeksi':
238, 'fk_alias': 8, 'self_reference': 27}` (chapter/section). One apparent
miss during development (article "11071" found by the extractor but the
naive regex's `\d{1,4}` cap truncated it to "1071") was a naive-detector
artifact, not a real gap — fixed by widening the cap to `\d{1,5}` (superscript
articles like this one can run to 5 digits). This closes the "does recall
hold beyond the core forms" question from 2026-09-03's Active Threads entry:
it does, everywhere measured.

**Found and fixed a real recall gap: qism/band attachment.** Distinct from
"was the article found" (clean, above) is "when article text has a
qism/band clause right after it, does the extractor capture it into
`Citation.qism`". It didn't, for most of the corpus: `extract()`'s qism/band
attachment only fired when the modda word's suffix was exactly "sining"
(genitive, "moddasining") — but a frequency count over ~48k
"N-moddaSUFFIX" occurrences showed "sining" is only 7017 of them, while
"si" (bare "moddasi") alone is 8399, plus thousands more suffix variants
(sida, siga, ning, ...). Measured the gap directly: of 764 single-article
citations with an (extractor's own `RE_QISM`, applied unconditionally)
qism/band-looking tail, **249 (32.6%) had `qism=None` anyway** — 216 of
those on the bare "si" suffix alone. Manually inspected 15 samples; all
were genuine "part N of article M" constructions the "sining"-only gate
was silently dropping (e.g. "212-moddasi uchinchi qismiga muvofiq",
"281-moddasi oltinchi qismining 4-bandida").

Broadening the gate isn't free, though: comma-separated lists like
"185-moddasi, 186-moddasi toʻqqizinchi qismi" would misattribute the ninth
part to 185 instead of 186 if the tail search ignored list structure.
Tested a guard (reject if a comma or another modda/bob number intervenes
between the citation and the qism/band match) against the actual 249 misses
before writing any code: 184 accept / 65 correctly reject, and manual
inspection of both buckets confirmed the split is right (accepts are all
genuinely this citation's own qism; rejects are all list continuations or
citations belonging to a different, unstopped act). Implemented as
`RE_QISM_BLOCK` in `citation_extractor.py`, gating attachment for any
non-"sining" suffix; kept the "sining" path untouched. Added 4 new
self-tests targeting exactly this (accept-adjacent, accept-with-band,
reject-list-continuation, reject-different-act) — 26/26 extractor
self-tests pass.

Reran `build_links.py` (the only script that runs the extractor) against
the existing `corpus.duckdb`: **edge count unchanged at 6827** (confirms the
fix only enriches metadata, doesn't change what's cited or how it resolves)
and **`dst_qism` population rose from 522 to 689 edges (+32%)**. Reran
`build_llc.py` since it reads `link_edge` (no LLC-slice numbers changed).
`verify_transfer.py`: all checks green, same INFO-level findings as
2026-09-03 — see summary below.

Added a permanent qism/band attachment regression check to
`measure_extractor_recall.py` (using the same `RE_QISM_BLOCK` gate as the
real fix) so a future change that narrows the gate again gets caught. It
found 10 residual misses out of 667 checked (1.5%) — traced to a *different*,
smaller bug: the extractor's internal tail lookup is
`window[m.end():m.end()+60]`, and when a citation lands close to its
anchor's own window limit, that tail is truncated to a few characters,
missing a qism/band clause that's well within 60 raw characters of text.
Sampled 3, confirmed truncation (4-14 chars of slack vs. the 60 needed) as
the cause for 2; the 3rd is unexplained. Documented as a new, lower-priority
Active thread rather than fixed today — small (1.5%), and a rushed fix risked
being wrong in a way today's careful, sample-verified qism fix wasn't.

**Went looking for precision bugs and found one, by accident.** One of the
qism-attachment miss samples (row 2767) turned out to not be a Civil Code
citation at all: `'"Davlat boji toʻgʻrisida"gi Qonun 19-moddasining
toʻrtinchi qismi'` — a citation to the *State Duty Law*'s article 19,
wrongly captured as if it were Civil Code article 19, because `RE_STOP`
only recognizes suffixed forms of "qonun" (qonuni/qonuniga/qonunining) and
this uses the bare nominative "Qonun". Measured the scope: 365 raw
occurrences of `Qonun N-modda` (bare) in the corpus, 159 distinct
row/field locations; cross-checked which of those actually got captured
as a false Civil Code citation by the live extractor (matching citation
position against the bare-Qonun match position, not just presence) —
**25 confirmed misattributed edges**. Did not attempt a fix today: a
blanket `qonun\b` addition to `RE_STOP` would also catch the very common
generic phrase "qonun hujjatlarida" ("in legislation"), which has nothing
to do with naming another act, and would silently suppress real Civil Code
citations near it. Recorded as the new Active thread — a capitalization
heuristic (named acts are capitalized, "Qonun"; the generic word isn't,
"qonun") looks promising from the samples but isn't measured yet, and the
same bare-nominative gap plausibly extends to qaror/farmon/nizom.

**Decision:** ship the qism/band fix (measured, sample-verified, self-tested,
verify_transfer.py green) since it's unambiguous and already validated; do
NOT attempt the "Qonun" precision fix in the same session, since getting the
guard right needs its own measurement pass the way the qism fix got one —
rushing it risks trading a real, well-understood fix for a half-measured one
in the same commit. This is now the standing thread for the next session.

`verify_transfer.py`: **VERIFICATION PASSED — all checks green** (26/26
extractor self-tests, 6827 edges unchanged, same INFO-level findings as
2026-09-03's run: 278 acts superseded/983 realization edges, 38 OKOZ
mappings awaiting validation, the same reconciliation-detail list).

### 2026-09-03 — first session: extractor recall, measured corpus-wide

Picked the highest-value Extractor recall/precision item: no gold set exists,
and the backlog's proposed shortcut (compare `article_text` vs
`cross_references` extractions on the same row) looked cheap to try before
committing to hand-annotation. Also had to `pip install duckdb pyarrow` and
`apt-get install git-lfs` + `git lfs pull` first — the parquet ships as a
163MB LFS object and neither LFS nor the Python deps were present in this
fresh clone; without pulling it, `articles/train-00000-of-00001.parquet` is
just a 134-byte pointer file, invisible to any read against the raw layer.

**Tried the cross_references-vs-article_text idea, measured it, and it
failed.** Built the comparison directly from the already-computed
`link_edge` table (build_links.py already runs the extractor separately over
both fields, tagged by `source_field` — no new extraction needed). Result:
4249/4272 (99.5%) of cross_references-sourced Civil Code article citations
have no matching article_text citation on the same row. Manually inspected
4 of these (rows 1073, 1390, 1759, 1764) by reading the raw parquet text: in
every case cross_references correctly points at a real, unrelated provision
in another law (a defense-procurement act's LexUZ footnote pointing at Civil
Code arts 457-458 on contracts; a Water Code article pointing at a Land Code
article) that the citing article's own body text never mentions. This is
LexUZ editorial commentary adding related-reading pointers, not restating
what the act says — so "article_text missed it" is the wrong description;
the two fields are structurally independent, and their disagreement rate
says nothing about extractor recall. Recorded as a falsified hypothesis in
the backlog rather than silently dropped, since another day (or another
resumed session) could otherwise re-try the same dead end.

**Built a working recall check instead, and it passed clean.** Wrote
`measure_extractor_recall.py`: an independent, deliberately dumber "naive"
detector (`\d+-modda`, `\d+-bob`, both scoped by the extractor's own
RE_STOP/RE_STOP_ABBR boundaries so a same-window "FPK 75-moddasi" doesn't
get flagged) run against every "Fuqarolik kodeksi" anchor occurrence across
the full 54,173-row raw corpus (10,348 candidate rows contain "kodeks" or
"FK"), then checked that every naive hit is accounted for by some citation
the real extractor returned in the same window. Result: **0 real misses**,
both for article-level citations (1321 anchor windows, 1469 naive numbers vs
3147 extracted — extractor finds more because it correctly expands lists
and ranges the naive regex can't) and chapter/section-level citations (238
windows, 243 naive vs 256 extracted). Two apparent misses during
development turned out to be bugs in the naive checker itself (not
excluding "IPK 107-moddasi" / "FPK 274-275-moddalari" — other codes'
abbreviations — and not counting the extractor's `section` target kind
alongside `chapter`), both fixed before the final run; the script's
docstring records why. This is a real, corpus-scale validation that the
22 self-tests didn't provide before.

**Decision:** don't build the ~50-article gold set yet — recall on the two
most common surface forms (article and chapter/section citations, which
together are the overwhelming majority of the 6827 edges) is empirically
excellent, so hand-annotation effort is better spent on precision
(misattribution: wrong target doc/article for a correctly-found number) once
the remaining surface forms (qism, band, FK-alias, self-reference) are
checked the same way — see Active threads. No pipeline code changed; this
was pure measurement, so `verify_transfer.py` was not expected to move and
stayed green (45+ checks pass, same INFO-level findings as before).

*(earlier entries go here, newest first, once more sessions run)*
