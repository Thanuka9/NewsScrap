# Production readiness: 29 October 2026

**Assessment: 7/10 overall for supervised daily production. Unattended editorial
production is not yet demonstrated.** Scores below are engineering judgments,
not measured service levels or model accuracy. Passing release QA is distinct
from having a reliable, fully automatic editorial pipeline.

The 29 October edition is already recorded as sent to BSD at 13:13 Colombo time.
Its immutable attachment remains SHA-256
`3fb8ff04479034bb33f5fdc292aecd4c3a74a4616253b3f4903df62a9162ef96`.
No replacement edition was generated in the production report directory.

## Area assessment

| Area | Current assessment | Evidence and remaining requirement |
| --- | --- | --- |
| Collection and coverage | 8/10 | All nine source statuses pass the date/surface preflight. API completeness checks, preserved successful attempts and bounded collectors are in place. Full scheduled runs across multiple days must establish runtime and availability. |
| Extraction and provenance | 8/10 | Publisher identity, body/date checks, short-notice safeguards and extraction-failure lineage are tested. Publisher layout changes still need live monitoring. |
| Editorial relevance and sections | 6/10 | Shared courtesy-visit rules, board appointments and corroborated financial-market rules improve selection. The automatic replay still differs from the approved edition. |
| Duplicate and prior-day handling | 6/10 | Confirmed sent history is used, and signed material updates/omissions retain evidence requirements. Automatic alternatives and repeated events remain a substantial review burden. |
| Recovery and reruns | 8/10 | Final-only resume checks upstream manifests, article membership, source hashes/versions, freshness, embeddings, output files and the Phase-2 contract. Recovery from real process and machine interruptions still needs operational observation. |
| Visibility and diagnostics | 9/10 | Live output, per-stage logs, error tails, timeout records, current-stage metadata and a read-only status command are available. External alert delivery was not exercised in this pass. |
| Release and sent-file protection | 9/10 | Independent QA, review holds, hash checks and immutable sent records remain enforced. An actual sent-date resume was verified to return ALREADY_SENT. |
| Regression and reproducibility | 9/10 | 269 tests and 3 subtests pass. Signed replay reproduces all approved events and article decisions. This does not establish unseen editorial accuracy or clean-machine dependency/model reproducibility. |

## What changed

- Collection has an explicit 7,200-second master budget and per-source bounds.
  NewsFirst archive stopping ignores pinned current stories; successful source
  attempts survive later failures. EconomyNext and EconomyNews participate in
  the complete publication and coverage flow.
- Every master-run stage now prints its log path and streams child output.
  Failed-stage summaries retain the underlying error tail. Timeout and launch
  failures persist a stage record. Exit 2 from the release gate is a review hold.
- `--resume-final` reuses verified upstream work, runs final reporting and release
  checks, preserves previous unsent previews in separate snapshots, and removes
  interim attachments when approval fails. It cannot overwrite a sent edition.
- The legacy builder and publication authority share the courtesy-visit rule.
  Actual financing outcomes remain eligible. Bank board changes receive
  supervisory placement. SEC conduct guidance, government-security flows,
  reserve policy and CSE funding/access rules require corroborating source text.
- Release snapshots copy active publisher status files instead of recursively
  duplicating retry history. Missing evidence remains a coverage failure.
- The tested production freeze now covers 119 files, including recovery,
  status, replay and editorial helper scripts.

## Retrospective evidence

Replay uses the sent revision's frozen audit, inventory, source statuses and
signed decisions, together with current code and stored model outputs. It verifies
the frozen input and decision-ledger hashes first. All output goes under
`data/review/production_readiness_2026-10-29/`, outside production reports.

| Measure | Before this hardening pass | After |
| --- | ---: | ---: |
| Signed replay: approved events reproduced | 24/24 | 24/24 |
| Signed replay: article decisions reproduced | 325/325 | 325/325 |
| Automatic review candidates | 23 | 17 |
| Automatic decisions differing from signed decisions | 43 | 37 |
| Approved event groups represented by a shared source URL | 10/24 | 15/24 |
| Automatic extra event groups by source URL comparison | 14 | 14 |
| Section disagreements among source-matched events | 1 | 0 |

These are retrospective agreement measures. A story reported through a different
publisher can count as a missing group and an extra group in the URL comparison;
these counts are not semantic precision/recall or publisher coverage estimates.
Signed replay measures decision reproducibility, not byte-identical regenerated
HTML. The original sent attachment hash was checked separately.

Inspect `baseline/replay_summary.json` and `final/replay_summary.json` in that
review directory for individual differences and decision reasons.

## Commands

From the project directory, inspect the current edition and process:

```powershell
.\.venv\Scripts\python.exe scripts/pipeline_status.py --date 2026-10-29
```

It correctly reports ALREADY_SENT even though the older master-run summary says
FAILED. The summary describes the earlier attempt; the sent contract is the
edition's authority. Add `--json` for detailed preflight and freeze results.

For a future **unsent** date whose collection is complete, replace YYYY-MM-DD:

```powershell
.\.venv\Scripts\python.exe scripts/run_pipeline.py --date YYYY-MM-DD --skip-collection
```

If Stage 1, ML, corpus and taxonomy already completed and only final reporting
needs recovery, use:

```powershell
.\.venv\Scripts\python.exe scripts/run_pipeline.py --date YYYY-MM-DD --resume-final
```

Resume refuses incomplete or stale upstream evidence. It does not approve review
decisions or mark an edition sent. To supply an existing signed review CSV, use
`scripts/resume_final_edition.py --date YYYY-MM-DD --review-decisions PATH`.

## Requirements before calling every area 10/10

1. Establish editorial quality on independently reviewed, unseen editions. Resolve
   institution/alias coverage and duplicate-event errors without weakening the
   material-update and prior-omission approval requirements. Today's replay is
   development evidence, not that evaluation set.
2. Observe repeated complete scheduled runs within the agreed runtime budget,
   including a genuine partial-source failure and recovery without one-off fixes.
3. Exercise scheduler alert delivery, machine/process interruption, and restoration
   from backups; verify immutable sent hashes after restoration.
4. Reproduce the pipeline in a clean environment with pinned dependency versions
   and independently verified model artifacts.

These requirements remain open. They cannot be established by increasing a
timeout, passing unit tests, or replaying one approved edition.
