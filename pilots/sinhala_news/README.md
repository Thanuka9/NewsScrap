# Sinhala financial news pilot

This manual pilot collects Sinhala financial news and builds a bilingual review copy. It writes artifacts under `pilots/sinhala_news/runs/` and reads the existing English edition and event files as inputs. The scope includes Sinhala relevance, cross-language event review and original-language excerpts. The pilot runs independently of the daily ETL, scheduler, source registry, English FinBERT and publication ledger. Run collection and model experiments after the morning English edition to keep publisher and machine load away from the daily collection window.

## Daily shadow operation

The shadow run is the production-standard path. It runs after the English edition is sent, reads that edition as a comparator, and writes only under `runs/`. The English scheduler, registry, models and ledger are not involved.

```powershell
& .\.venv\Scripts\python.exe -B -m pilots.sinhala_news daily --direct-http
# or, with the lock check and below-normal priority used for scheduling:
powershell -NoProfile -ExecutionPolicy Bypass -File pilots\sinhala_news\run_shadow.ps1
```

1. **Collect** the English brief's window: the previous weekday through today, and Friday through Monday on Mondays.
2. **Check coverage.** A section whose deepest page does not reach the window start, a failed listing, a capped article list or a fetch error makes the day `partial` (exit code 2). The stories collected are kept, and the gap is recorded.
3. **Apply the frozen review policy** (`active_policy.json`). A story enters the review queue when a Sinhala term matches or the TF-IDF second look scores it at or above the policy cutoff. The policy decides what an editor reads; it publishes nothing.
4. **Prepare the duplicate review.** When `sent_events.json` exists for the date and its attachment matches the recorded hash, the queued stories get a bilingual review packet against that sent edition.
5. **Log the day** in `runs/shadow_log.jsonl`.

The editor labels the day's `policy_review.csv` (queued stories first, then the rest by TF-IDF score). Each labelled row needs `label` (`KEEP`, `NOISE` or `UNSURE`) and `reviewer`; add `critical=yes` for KEEP stories a brief must not miss, and a shared `event_group` for reports on the same development. Reading the unqueued stories is how misses are found.

`readiness` checks the release targets against the shadow log and the editor's labels:

```powershell
& .\.venv\Scripts\python.exe -B -m pilots.sinhala_news readiness
```

| Target | Value |
| --- | --- |
| Shadow days | at least 10 (about two working weeks) |
| Days with complete source coverage | at least 90% |
| Editor-labelled articles | at least 300, including at least 40 KEEP |
| Frozen-policy recall on editor-labelled shadow days | at least 95% |
| Critical stories missed by the policy | 0 |
| Largest daily review queue | at most 30 |
| Days with English/Sinhala duplicate decisions | at least 5 |

Recall is prospective: each day's policy decision is recorded before the editor labels that day, so it measures the frozen policy on news it never saw. `READY_FOR_ROLLOUT_DECISION` permits a separate decision to wire Sinhala into the English ETL. It changes nothing by itself.

### Refit the policy

`fit-policy` fits the TF-IDF model on the `train` days, chooses the cutoff on the `calibration` days and reports the `test` days. The cutoff recovers the most calibration KEEP stories the terms missed, within eight extra reads per calibration day (the English second look adds about ten). Among equal outcomes it takes the middle of the range. The model is stored as JSON with its hash, and `--activate` makes it the daily policy.

```powershell
& .\.venv\Scripts\python.exe -B -m pilots.sinhala_news fit-policy --run collection-A --run collection-B --labels labels.csv --activate
```

Calibration days must not be used to write term rules. On 8 December, adding terms for the calibration misses left the rules missing nothing there, so the cutoff had nothing to learn from and the second look would have switched off. Fitting now stops in that case. These terms caught calibration misses with at most one extra NOISE story on the training and calibration days. Test them on fresh editor-labelled days before adding them: `බදු ආදායම`, `රජයේ ආදායම`, `උද්ධමන`, `ආර්ථික වර්ධන`, `මූල්‍ය වංචා`, `සයිබර් අපරාධ`, `පරිගණක අපරාධ`, `කොටස් වෙළඳපොළ`, `විදේශ ආයෝජන`.

### Term changes during the shadow trial

Each shadow day records `terms_sha256`, so a change to the term rules shows in the log and recall can be read per term version.

- **11 Dec 2026:** an `insurance` group was added. Six of the first seven misses were insurance stories.
- **12 Dec 2026:** `fintech` and `cyber` groups were added at the editor's request ("capture news on fintech and cyber events as well"). A cyber term counts only with a financial link: another group, or a payment, finance, fraud, account, card or bank word. This matches the English rule that government cyber projects stay out.
  - On the labelled 8–11 Dec days the change adds two stories to the queue, both labelled NOISE under the earlier scope. The other ten fintech or cyber stories were already queued.
  - The TF-IDF policy and its cutoff are unchanged.

## Collect

From the News Scrap repository root with the existing Python environment:

```powershell
& .\.venv\Scripts\python.exe -B -m pilots.sinhala_news collect --start 2026-12-07 --end 2026-12-08 --pages 2
```

The pilot checks Ada Derana's Sinhala business and general-news sites and Lankadeepa's business, latest-news and home pages. Collection follows publisher article URLs and reads full text from article pages. `--pages` caps pagination and `--article-limit` caps story requests per publisher. In this workspace the proxy connection failed, so the live check used `--direct-http` for direct access to the publisher endpoints. [Ada Derana Biz](https://biz.adaderana.lk/) · [Ada Derana Sinhala hot news](https://sinhala.adaderana.lk/categories/hot-news) · [Lankadeepa business](https://www.lankadeepa.lk/business/9) · [Lankadeepa latest news](https://www.lankadeepa.lk/latest-news/1)

Each attempt creates a new local directory with three files.

- `articles.json` contains UTF-8 article text, publisher URLs, raw publication timestamps, Colombo dates and times, discovery sections, script detection and the terms that triggered each financial signal.
- `review.csv` lists every collected article, including those with zero signals, for editorial labelling.
- `coverage.json` records pages visited, article and date counts, and failures. A partial run returns exit code 2 and preserves available evidence. A successful run confirms the bounded sample was collected. Check each section's oldest observed date and pagination depth before drawing coverage conclusions.

## Benchmark relevance locally

Use `KEEP` for material banking, regulation, financial markets, financial crime involving the sector, or macroeconomic developments with clear financial relevance. Use `NOISE` for incidental mentions, routine promotions and unrelated stories. Mark disputed cases `UNSURE`. Use the same `event_group` for reports about the same development and a unique group for each standalone development. Use `critical=yes` for decisions, enforcement or exposure developments that a brief should be particularly unlikely to miss.

For a rules-only check, mark reviewed rows as `test`. To train and select an operating point, mark the earliest dates `train`, the following dates `calibration`, and the latest dates `test`. Each populated split needs both labels. The benchmark checks publication dates, event groups and identical article bodies for leakage between the splits. Also review similar headlines and article bodies across the splits for follow-up reporting on the same event. Use a combined labelled CSV with repeated `--run` options to benchmark across multiple collection runs. Review unflagged general and business news to measure missed stories.

```powershell
& .\.venv\Scripts\python.exe -B -m pilots.sinhala_news benchmark --run collection-YYYYMMDD-HHMMSS-ID
```

The report gives precision, recall, F1, event coverage, critical misses and the source links for errors. The first baseline uses Sinhala financial terms. When training rows are supplied, the benchmark also fits a local character n-gram classifier with the repository's existing scikit-learn installation. It accepts a reviewed, approved local NSINA SinBERT Small checkpoint through `--nsina-model` and `--nsina-business-id`. The checkpoint exposes numeric labels, so confirm the business class ID from the training mapping or a labelled calibration sample before scoring the held-out set. The adapter uses local safetensors weights and CPU inference with Transformers offline. NSINA predicts broad business categories, so its business label is one signal to benchmark against financial relevance. [NSINA checkpoint](https://huggingface.co/sinhala-nlp/NSINA-Category-sinbert-small) · [NSINA training code](https://github.com/Sinhala-NLP/Sinhala-News-Category-Prediction)

Use `--sinbert-base PATH` with a local Sinhala RoBERTa checkpoint in safetensors format to fine-tune the two-class financial relevance model. The NSINA SinBERT Small safetensors checkpoint can serve as the starting encoder. With a `calibration` split, the benchmark chooses the epoch and cutoff that maximize `KEEP` F1 while meeting the term rules' calibration recall and retaining every calibration example marked critical. It then scores the selected checkpoint at that cutoff and at `0.5` on the later test dates. Checkpoint files and the cutoff live under the benchmark run's `sinbert/` directory, and `metrics.json` includes article-level predictions for review. `--trainable-layers 2` updates the top two encoder layers and the relevance head. By default SinBERT reads the headline and the first 256 tokens, which covers the opening of most Sinhala articles only. `--max-body-chunks 5` reads full text the way English Stage A does: the headline is scored on its own, the body is split into overlapping 512-token windows spread across the article (up to three per article in training), and window logits are averaged by token count before a 0.35/0.65 headline/body mix. The saved checkpoint records the setting, so the preview scores the same way. The benchmark and preview use local model files and one CPU thread for model work; `--threads` raises the benchmark's thread count. Pass the saved checkpoint to `prepare-preview --sinbert-relevance PATH` to add review scores. [SinBERT Small](https://huggingface.co/NLPC-UOM/SinBERT-small) · [NSINA SinBERT Small files](https://huggingface.co/sinhala-nlp/NSINA-Category-sinbert-small/tree/main)

## Create a bilingual preview

Make a review packet against a copy of the English brief and any English event history relevant to the review. The first event file should describe the displayed English edition. For a sent edition the tool checks the HTML bytes against its recorded attachment hash.

```powershell
$english = 'data/processed/reports/2026-12-07/window_1d'
& .\.venv\Scripts\python.exe -B -m pilots.sinhala_news prepare-preview --run collection-20261208-091023-90b623f3 --english-html "$english/Daily Financial Sector News Brief 2026-12-07.html" --english-events "$english/sent_events.json"
```

The packet contains the complete English comparator events, original Sinhala text, and ranked candidate matches. Add `--labse-model PATH` to rank candidates with the approved local LaBSE safetensors checkpoint, including its pooling and dense projection files. The fallback shows shared institution aliases, number tokens and the gap between publication dates. An editor still checks the institution, underlying event, relevant dates and reporting period, and amounts and units in the original sources. [LaBSE checkpoint](https://huggingface.co/sentence-transformers/LaBSE)

Fill the decision columns in the packet's `decisions.csv`. Add a `reason` for each decision and use one `event_group` for all reports about the same development.

| Decision | What the preview does |
| --- | --- |
| `include` | Adds a distinct development under `සිංහල මූල්‍ය පුවත්`. Use a Sinhala summary of 80 to 130 words (the whole article when it is shorter), copied from the body as whole sentences, and confirm it represents the source fairly. When copying cannot reach 80 words, write the summary from the article and put the reviewer's name in `summary_by`; every figure in it must appear in the article. |
| `duplicate` | Records the matching `english_id`; the existing English story covers the development. |
| `new_fact` | Records a possible additional fact against the existing `english_id` for editorial follow-up. |
| `hold` | Records a question for further review. Blank decisions also stay outside the preview. |

```powershell
& .\.venv\Scripts\python.exe -B -m pilots.sinhala_news preview --review bilingual-review-YYYYMMDD-HHMMSS-ID
```

`brief.html` retains the original English content and adds the Sinhala section with original publisher links. `review.json` logs the decision evidence and the hashes of the inputs. The generated brief is a local editorial preview. The archived example pairs the December 7 English edition with two reviewed Sinhala examples. It also shows how repeated stories and possible new facts are kept in the review log.

## SinBERT results, 8 December 2026

Both runs fine-tuned the NSINA SinBERT Small encoder (top two layers plus head, three epochs) on 213 articles from 25 Nov to 3 Dec. They chose the epoch and cutoff on 112 articles from 4 to 6 Dec and scored 121 articles from 7 to 8 Dec (15 KEEP, 7 critical). Labels are assisted and provisional.

| Test days, 7–8 Dec | Relevant found | NOISE flagged | Critical missed | ROC AUC |
| --- | --- | --- | --- | --- |
| Active policy: terms + TF-IDF second look (cutoff 0.40) | 15/15 | 10 | 0 | — |
| SinBERT, title and first 256 tokens (cutoff 0.10) | 15/15 | 46 | 0 | 0.962 |
| SinBERT, full text in 512-token windows (cutoff 0.05) | 14/15 | 57 | 1 | 0.942 |

SinBERT ranks stories well, but with 58 training KEEP stories and 15 calibration KEEP stories its cutoff falls to the low end: protecting every calibration critical story leaves it reading half the day. Full-text input did not help at this data size. SinBERT stays a benchmark option outside the daily path. Retest it when editor labels reach the readiness target; more labelled KEEP stories, not a longer input, are the limiting factor.

## Pilot evidence and release criteria

The December 7–8, 2026 live pilot extracted 288 article pages across 13 listing pages. The date window retained 126 stories, 58 from Ada Derana and 68 from Lankadeepa. The financial terms flagged 21 articles. The run recorded zero fetch or extraction errors. The exploratory review scored 33 selected articles after excluding two uncertain labels. The rules found 13 of 15 provisional `KEEP` articles and flagged seven `NOISE` articles. The selections were purposive and labels are provisional, so these results describe that sample. The two misses illustrate the need to keep unflagged stories in review.

The local `shadow_comparison.md` in the sample run records a manual comparison with the December 7 sent edition and December 8 English draft. Six of 11 reviewed event groups were already covered. Two groups had possible additional facts and three had no clear match in those versions. Those five findings need editorial verification.

Before considering a release, review both sources across roughly two weeks and adjudicate an event-grouped Sinhala relevance set. Compare discoveries with copies of the sent English editions. Measure genuinely new developments, new material facts on existing events, duplicate misses and false merges. Check Sinhala excerpts for accurate attribution, figures, dates, reporting periods and negation. English production wiring requires a separate rollout decision after source coverage, classifier performance, event matching and editorial review are validated. Hiru and NewsFirst can join the pilot after their collection checks.

Run the isolated tests from the repository root:

```powershell
& .\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider pilots/sinhala_news
```
