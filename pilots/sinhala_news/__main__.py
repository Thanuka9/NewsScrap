"""Manual entry point. All generated files go under this pilot's runs directory."""

import argparse
import csv
from datetime import date, datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
from uuid import uuid4

from .collect import collect
from .sources import COLOMBO


PILOT_DIR = Path(__file__).resolve().parent
RUNS = PILOT_DIR / "runs"


def new_run(prefix: str) -> Path:
    if RUNS.resolve() != RUNS:
        raise ValueError("pilot runs directory must be inside the pilot")
    name = f"{prefix}-{datetime.now(COLOMBO):%Y%m%d-%H%M%S}-{uuid4().hex[:8]}"
    path = RUNS / name
    path.mkdir(parents=True, exist_ok=False)
    return path


def write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_review_queue(path: Path, articles: list[dict]) -> None:
    fields = ["id", "publisher", "published_at", "url", "title", "sections", "language", "signals", "label", "event_group", "split", "critical", "notes"]
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in articles:
            output = {key: row[key] for key in fields if key in row}
            output["sections"] = ", ".join(row["sections"])
            output["signals"] = ", ".join(row["signals"])
            if output["title"].startswith(("=", "+", "-", "@")):
                output["title"] = "'" + output["title"]
            writer.writerow(output)


def run_collection(args) -> int:
    today = datetime.now(COLOMBO).date()
    end = args.end or today
    days = 3 if end.weekday() == 0 else 0 if end.weekday() >= 5 else 1
    start = args.start or end - timedelta(days=days)
    if start > end or end > today:
        raise ValueError("collection requires start <= end <= today in Colombo")
    run = new_run("collection")
    print(f"Collecting {start} through {end} in {run.relative_to(PILOT_DIR)}", flush=True)
    articles, coverage = collect(start.isoformat(), end.isoformat(), args.pages, args.article_limit, args.direct_http)
    write_json(run / "articles.json", articles)
    write_review_queue(run / "review.csv", articles)
    write_json(run / "coverage.json", coverage)
    print(f"{coverage['status']}: {len(articles)} articles, {coverage['articles_with_signals']} with financial signals, {len(coverage['issues'])} issues")
    return 2 if coverage["status"] == "partial" else 0


def existing_run(name: str, prefix: str) -> Path:
    if Path(name).name != name or not name.startswith(f"{prefix}-"):
        raise ValueError(f"provide the {prefix} run directory name")
    path = RUNS / name
    if path.resolve() != path or RUNS.resolve() != RUNS:
        raise ValueError(f"{prefix} run must be inside the pilot")
    return path


def read_articles(run_names) -> list[dict]:
    articles = {}
    for name in sorted(set(run_names)):
        source = existing_run(name, "collection")
        for row in json.loads((source / "articles.json").read_text(encoding="utf-8")):
            articles[row["id"]] = row
    return list(articles.values())


def run_benchmark(args) -> int:
    from .benchmark import evaluate

    if len(args.run) > 1 and not args.labels:
        raise ValueError("provide a combined --labels CSV when using multiple collection runs")
    articles = read_articles(args.run)
    labels = args.labels or existing_run(args.run[0], "collection") / "review.csv"
    run = new_run("benchmark") if args.sinbert_base else None
    results = evaluate(
        articles, labels, args.nsina_model, args.nsina_business_id,
        sinbert=args.sinbert_base, epochs=args.epochs, destination=run / "sinbert" if run else None,
        trainable_layers=args.trainable_layers, body_chunks=args.max_body_chunks, threads=args.threads,
    )
    run = run or new_run("benchmark")
    write_json(run / "metrics.json", {"collection_runs": args.run, **results})
    print(f"Scored {results['test_articles']} reviewed test articles in {run.relative_to(PILOT_DIR)}")
    return 0


def run_prepare_preview(args) -> int:
    from .bilingual import make_packet, write_decision_template

    articles = read_articles(args.run)
    html = args.english_html.read_bytes()
    run = new_run("bilingual-review")
    packet = make_packet(run.name, articles, html, args.english_events, args.labse_model, args.sinbert_relevance)
    packet["collection_runs"] = args.run
    (run / "english.html").write_bytes(html)
    write_decision_template(run / "decisions.csv", packet)
    write_json(run / "packet.json", packet)
    print(f"Review packet for {len(packet['articles'])} Sinhala articles in {run.relative_to(PILOT_DIR)}")
    return 0


def run_preview(args) -> int:
    from .bilingual import approved_stories, render

    review = existing_run(args.review, "bilingual-review")
    raw = (review / "packet.json").read_bytes()
    packet = json.loads(raw)
    if packet["packet_id"] != review.name:
        raise ValueError("review packet does not match its run directory")
    included, decisions = approved_stories(packet, args.decisions or review / "decisions.csv")
    output = render((review / "english.html").read_bytes(), packet, included)
    run = new_run("bilingual-preview")
    (run / "brief.html").write_text(output, encoding="utf-8", newline="")
    write_json(run / "review.json", {
        "packet_id": review.name, "packet_sha256": sha256(raw).hexdigest(), "comparators": packet["comparators"],
        "english_html_sha256": packet["english_html_sha256"], "included_article_ids": [row["id"] for row in included],
        "decisions": decisions,
    })
    print(f"Bilingual preview with {len(included)} reviewed Sinhala stories in {run.relative_to(PILOT_DIR)}")
    return 0


POLICIES = PILOT_DIR / "policies"
ACTIVE_POLICY = PILOT_DIR / "active_policy.json"
REPORTS = PILOT_DIR.parents[1] / "data" / "processed" / "reports"


def label_provenance(labels: Path, ids: set[str]) -> list[str]:
    with labels.open(encoding="utf-8-sig", newline="") as handle:
        return [(row.get("provenance") or "unrecorded").strip() for row in csv.DictReader(handle) if row["id"] in ids]


def run_fit_policy(args) -> int:
    from .benchmark import reviewed_rows
    from .policy import fit_policy

    train, calibration, test = reviewed_rows(read_articles(args.run), args.labels)
    if not calibration:
        raise ValueError("the review policy needs a calibration split to choose its cutoff")
    used = {row["id"] for row in train + calibration + test}
    policy = fit_policy(train, calibration, test, args.labels, label_provenance(args.labels, used))
    policy.manifest["collection_runs"] = args.run
    name = f"policy-{datetime.now(COLOMBO):%Y%m%d-%H%M%S}-{uuid4().hex[:8]}"
    manifest = policy.save(POLICIES / name)
    for split, result in manifest["results"].items():
        print(split, {key: result["policy"][key] for key in ("found_keep", "keep", "flagged_noise", "review_queue", "critical_misses")})
    if args.activate:
        write_json(ACTIVE_POLICY, {"policy": name, "policy_sha256": sha256((POLICIES / name / "policy.json").read_bytes()).hexdigest(),
                                   "activated_at": datetime.now(COLOMBO).isoformat(timespec="seconds")})
    print(f"Saved {name}{' and made it the active policy' if args.activate else ''}")
    return 0


def active_policy():
    from .policy import ReviewPolicy

    if not ACTIVE_POLICY.is_file():
        raise ValueError("no active review policy; run fit-policy --activate first")
    pointer = json.loads(ACTIVE_POLICY.read_text(encoding="utf-8"))
    directory = POLICIES / pointer["policy"]
    if Path(pointer["policy"]).name != pointer["policy"] or sha256((directory / "policy.json").read_bytes()).hexdigest() != pointer["policy_sha256"]:
        raise ValueError("the active policy pointer does not match the policy files")
    return pointer["policy"], ReviewPolicy.load(directory)


def run_daily(args) -> int:
    from .bilingual import make_packet, write_decision_template
    from .shadow import (POLICY_REVIEW, SHADOW_LOG, collection_window, coverage_gaps, earlier_labels, sent_english,
                         write_policy_review)
    from .relevance import terms_sha256

    today = datetime.now(COLOMBO).date()
    end = args.date or today
    if end > today:
        raise ValueError("the shadow run date cannot be in the future")
    start, end = collection_window(end)
    policy_id, policy = active_policy()
    english = sent_english(args.reports, end)
    run = new_run("collection")
    print(f"Sinhala shadow run for {start} through {end} in runs/{run.name}", flush=True)
    articles, coverage = collect(start.isoformat(), end.isoformat(), args.pages, args.article_limit, args.direct_http)
    gaps = coverage_gaps(coverage, start.isoformat())
    coverage["window_gaps"] = gaps
    decisions = policy.assess(articles)
    for row, decision in zip(articles, decisions, strict=True):
        row["policy"] = {"id": policy_id, **decision}
    write_json(run / "articles.json", articles)
    write_review_queue(run / "review.csv", articles)
    write_json(run / "coverage.json", coverage)
    carried = earlier_labels(RUNS, run.name)
    write_policy_review(run / POLICY_REVIEW, articles, decisions, policy_id, carried)
    # Articles labelled in an earlier window are not reviewed again (11 Dec 2026).
    queue = [row for row in articles if row["policy"]["review"] and row["id"] not in carried]
    review_run = None
    if english and queue:
        html_path, events_path = english
        review = new_run("bilingual-review")
        html = html_path.read_bytes()
        packet = make_packet(review.name, queue, html, [events_path])
        packet["collection_runs"] = [run.name]
        (review / "english.html").write_bytes(html)
        write_decision_template(review / "decisions.csv", packet)
        write_json(review / "packet.json", packet)
        review_run = review.name
    complete = not gaps and not coverage["issues"] and coverage["articles_fetched"] == coverage["discovered"]
    entry = {
        "date": end.isoformat(), "window": [start.isoformat(), end.isoformat()], "run_at": datetime.now(COLOMBO).isoformat(timespec="seconds"),
        "collection_run": run.name, "bilingual_review_run": review_run, "policy": policy_id, "terms_sha256": terms_sha256(),
        "carried_over": sum(row["id"] in carried for row in articles),
        "articles": len(articles), "review_queue": len(queue), "coverage_complete": complete,
        "issues": len(coverage["issues"]), "window_gaps": gaps,
        "english_edition": "sent" if english else "not_sent_yet", "status": "complete" if complete else "partial",
    }
    with (RUNS / SHADOW_LOG).open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"{entry['status']}: {len(articles)} articles, {len(queue)} in the review queue, "
          f"{len(coverage['issues'])} fetch issues, {len(gaps)} coverage gaps; English edition {entry['english_edition']}")
    if review_run:
        print(f"Duplicate review packet: {review_run}")
    return 0 if complete else 2


def run_readiness(args) -> int:
    from .shadow import readiness

    report = readiness(RUNS)
    write_json(RUNS / "readiness.json", report)
    for name, check in report["checks"].items():
        print(f"{'PASS' if check['pass'] else 'FAIL'}  {name}: {check['measured']} (target {check['target']})")
    print(report["status"])
    return 0 if report["status"] == "READY_FOR_ROLLOUT_DECISION" else 3


def bounded_int(low, high):
    def convert(value):
        number = int(value)
        if not low <= number <= high:
            raise argparse.ArgumentTypeError(f"must be between {low} and {high}")
        return number

    return convert


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    collection = commands.add_parser("collect", help="collect articles for manual review")
    collection.add_argument("--start", type=date.fromisoformat)
    collection.add_argument("--end", type=date.fromisoformat)
    collection.add_argument("--pages", type=bounded_int(1, 8), default=3, help="pages per paginated section (default: 3)")
    collection.add_argument("--article-limit", type=bounded_int(1, 500), default=220, help="article requests per publisher (default: 220)")
    collection.add_argument("--direct-http", action="store_true", help="use direct publisher HTTP connections without proxy environment settings")
    collection.set_defaults(run_command=run_collection)
    benchmark = commands.add_parser("benchmark", help="score local classifiers against reviewed Sinhala labels")
    benchmark.add_argument("--run", required=True, action="append", help="collection run directory name, repeatable")
    benchmark.add_argument("--labels", type=Path, help="reviewed CSV, defaults to the collection's review.csv")
    benchmark.add_argument("--nsina-model", type=Path, help="approved local directory with NSINA model files")
    benchmark.add_argument("--nsina-business-id", type=int, choices=range(4), help="business class ID verified for the chosen NSINA checkpoint")
    benchmark.add_argument("--sinbert-base", type=Path, help="approved local SinBERT checkpoint for financial relevance fine-tuning")
    benchmark.add_argument("--epochs", type=bounded_int(1, 10), default=2, help="SinBERT fine-tuning epochs (default: 2)")
    benchmark.add_argument("--trainable-layers", type=bounded_int(0, 6), help="train only this many top SinBERT encoder layers plus the head (default: all layers)")
    benchmark.add_argument("--max-body-chunks", type=bounded_int(1, 8), help="score SinBERT on full text with up to this many 512-token body windows, as English Stage A does (training uses at most 3; default: title and first 256 tokens)")
    benchmark.add_argument("--threads", type=bounded_int(1, 8), default=1, help="CPU threads for SinBERT (default: 1)")
    benchmark.set_defaults(run_command=run_benchmark)
    prepare = commands.add_parser("prepare-preview", help="freeze a read-only English/Sinhala editorial review packet")
    prepare.add_argument("--run", required=True, action="append", help="Sinhala collection run directory name, repeatable")
    prepare.add_argument("--english-html", required=True, type=Path, help="existing English brief HTML to copy")
    prepare.add_argument("--english-events", required=True, action="append", type=Path, help="English event JSON, repeatable; first the displayed edition")
    prepare.add_argument("--labse-model", type=Path, help="approved local LaBSE checkpoint for candidate retrieval")
    prepare.add_argument("--sinbert-relevance", type=Path, help="locally fine-tuned SinBERT checkpoint for relevance hints")
    prepare.set_defaults(run_command=run_prepare_preview)
    preview = commands.add_parser("preview", help="render a bilingual brief from reviewed pilot decisions")
    preview.add_argument("--review", required=True, help="bilingual-review run directory name")
    preview.add_argument("--decisions", type=Path, help="reviewed decision CSV, defaults to the packet's decisions.csv")
    preview.set_defaults(run_command=run_preview)
    fit = commands.add_parser("fit-policy", help="fit and freeze the terms + TF-IDF review policy from reviewed labels")
    fit.add_argument("--run", required=True, action="append", help="collection run directory name, repeatable")
    fit.add_argument("--labels", required=True, type=Path, help="reviewed CSV with train, calibration and test splits")
    fit.add_argument("--activate", action="store_true", help="make the new policy the one daily runs use")
    fit.set_defaults(run_command=run_fit_policy)
    daily = commands.add_parser("daily", help="shadow run: collect, apply the frozen policy, prepare the duplicate review")
    daily.add_argument("--date", type=date.fromisoformat, help="English edition date (default: today in Colombo)")
    daily.add_argument("--pages", type=bounded_int(1, 8), default=3, help="pages per paginated section (default: 3)")
    daily.add_argument("--article-limit", type=bounded_int(1, 500), default=220, help="article requests per publisher (default: 220)")
    daily.add_argument("--direct-http", action="store_true", help="use direct publisher HTTP connections without proxy environment settings")
    daily.add_argument("--reports", type=Path, default=REPORTS, help=argparse.SUPPRESS)
    daily.set_defaults(run_command=run_daily)
    ready = commands.add_parser("readiness", help="check the release targets against the shadow log and editor labels")
    ready.set_defaults(run_command=run_readiness)
    args = parser.parse_args()
    try:
        return args.run_command(args)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Sinhala pilot: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
