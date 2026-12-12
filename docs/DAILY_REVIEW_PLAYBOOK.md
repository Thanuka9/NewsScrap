# Daily review playbook

What Claude does after the 08:00 run, whether asked in chat or from the run panel
(`scripts/daily_run_panel.pyw`, button "Send to Claude for review"). The run panel
starts Claude with this file as the instructions.

## Rules (the editor's standing decisions)

- Review inclusively. Cut only duplicates (the same story from another paper: link it with
  `same_event_as`) and repeats of sent editions. Ask before any other cut.
- A later report of already-sent results with **new figures** (a profit drop, a tax credit, a
  trading loss) is a follow-up to include, not a repeat. Compare figures before cutting.
- Budget stories only when the headline is in the financial domain: no previews, forums,
  reactions, debate remarks or general commentary.
- Bank results, bank board changes and bank/NBFI ratings go in CBSL & Bank Supervisory.
- Fintech and cyber events are in scope (editor, 12 Dec 2026: "capture news on fintech and cyber
  events as well"): digital payments, QR and payment systems, digital banking, wallets, CBDC and
  crypto, fintech firms and funding for payment infrastructure; cyber attacks, data breaches,
  CERT alerts, phishing, OTP and fake-website scams.
- Cyber stories only with a bank, payment, financial fraud/scam or financial-sector link.
  General government cyber projects stay out (editor, 9 Dec 2026: Cabinet's seven CERT projects).
- Every summary, English and Sinhala, has at least 80 words; when the extracted text falls short,
  read the article and write one (editor, 9 Dec 2026). Only a shorter article keeps a shorter summary.
- Never mark an edition sent. The operator registers it from the panel after sending.
- Make every fix permanent: a code change with a regression test, then the full test suite.

## Steps

1. `python scripts/review_tools/day_list.py <date>`: read **every** article, not only the queue.
   Queue items with reason `SECOND_LOOK_TFIDF_REVIEW` were dropped by the rules or FinBERT but
   the word model (trained weekly on sent editions) thinks the editor keeps them: read each one;
   include it if it belongs, exclude it with a reason otherwise (3 Dec 2026).
2. Check repeats against the last sent editions (`data/processed/reports/<day>/window_1d/sent_events.json`)
   and `python scripts/review_tools/repeat_check.py <date>` for repeats carrying new figures.
3. Read borderline bodies: `python scripts/review_tools/bodies.py <date> "key1|key2" 120`.
4. Write the signed decisions from the latest example in `scripts/review_tools/examples/sign_*.py`
   (INCLUDE with section and `same_event_as` lead, EXCLUDE with a reason, coverage ACCEPT for
   each publisher issue). Run it; it asserts every queued article is decided. Daily News's daily
   cartoon, CSE statistics and coconut price tables are accepted automatically (11 Dec 2026);
   a coverage ACCEPT is needed only when other pages fail.
5. `python scripts/resume_final_edition.py --date <date> --review-decisions data/processed/reports/<date>/window_1d/news_material_editorial_decisions.csv`
6. `python scripts/review_tools/summaries.py <date>`: read every summary in the final brief; fix
   cut-offs, captions and stray quotes with a `fix_summaries` script (example in `examples/`), and
   fix the cause in code where possible. **Every summary has at least 80 words** (editor, 9 Dec
   2026); the tool lists those under 80. For each, read the article and write one of 80 words or
   more from its facts, including every summary you write yourself. Only an article shorter than
   80 words keeps a shorter summary, and it carries all of the article's facts.
7. `python scripts/build_interactive_brief.py --report "<final>.html" --output "<final> Interactive.html"`
8. Write `data/delivery/<date>/CLAUDE_REVIEW.md`: story count by section, files, what was left
   out and why, and anything the operator must decide. The panel shows this note.

## Sinhala pilot review (after the 10:30 Sinhala shadow run, weekdays)

Claude reviews the Sinhala pilot for now (editor, 9 Dec 2026). The pilot stays out of the
English brief until the editor says otherwise.

1. Label every row of the latest `pilots/sinhala_news/runs/collection-*/policy_review.csv` for the
   day: KEEP (financial domain, same rules as above, fintech and cyber included) or NOISE, with an `event_group` shared by
   same-story reports, `critical` for must-not-miss stories, reviewer `Claude (reviewing for thanuka)`.
   From 14 Dec 2026, rows labelled in an earlier window arrive pre-filled (reviewer
   "… (carried from <run>)") and are left out of the queue and the bilingual packet: label only
   the empty rows, and correct a carried label only if it was wrong.
2. Fill `decisions.csv` in that day's `bilingual-review-*` run. **A Sinhala story stays in even
   when the English edition has the same story**: the two serve different readers (editor,
   9 Dec 2026). Note the English match in the reason. Hold only repeats inside the Sinhala section
   (keep one report per event). Each include needs a Sinhala summary of 80 to 130 words: whole lead sentences copied
   from the body, or, when copying cannot reach 80 words, a summary written from the article with
   `summary_by` set to the reviewer (its figures must all be in the article).
   `lead_excerpt(body, start)` in `pilots/sinhala_news/bilingual.py` copies the lead and skips
   the byline and deck lines; pass `start` only for photo captions or an unusual layout.
3. Record both in scripts (examples: `label_sinhala_2026-12-11.py`, `bilingual_sinhala_2026-12-11.py`),
   then `python -m pilots.sinhala_news readiness` and put the result in `CLAUDE_REVIEW.md`.

## Registering the send (operator, from the panel)

`python scripts/news_release_gate.py register-sent --date <date> --file <the file sent> --operator <name> --sent-at <time> --confirm-sent`
The file is the one actually sent (Downloads first, otherwise the built brief); the time is
when it went out, entered by the operator.
