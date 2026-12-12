import csv
from datetime import date
from hashlib import sha256
import json

import pytest

from pilots.sinhala_news import __main__ as cli
from pilots.sinhala_news.policy import ReviewPolicy, choose_cutoff, fit_policy
from pilots.sinhala_news.shadow import collection_window, coverage_gaps, editor_labels, readiness, sent_english


KEEP_TEXT = "ශ්‍රී ලංකා මහ බැංකුව පොලී අනුපාත තීරණය නිවේදනය කරයි"
QUIET_KEEP = "රජයේ බදු ආදායම මාස දහයේ ඉලක්කය ඉක්මවා ඉහළ යයි"
NOISE_TEXT = "ක්‍රිකට් කණ්ඩායම තරගයේ ජය ගනී සහ සමරු උත්සවය පැවැත්වේ"


def article(key, text, day, label="NOISE", critical=False):
    return {"id": key, "title": text, "body": text, "published_at": f"{day}T10:00:00+05:30", "label": label,
            "critical": critical, "event_group": key, "publisher": "sample", "url": f"https://www.lankadeepa.lk/x/1-{key}",
            "sections": ["latest"]}


def dataset():
    train = [article(f"t{i}", text, "2026-12-01", label) for i, (text, label) in enumerate(
        [(KEEP_TEXT, "KEEP"), (QUIET_KEEP, "KEEP"), (QUIET_KEEP + " වාර්තාව", "KEEP"), (NOISE_TEXT, "NOISE"), (NOISE_TEXT + " දිනය", "NOISE")])]
    calibration = [article("c1", QUIET_KEEP + " නැවතත්", "2026-12-02", "KEEP"), article("c2", NOISE_TEXT + " නැවතත්", "2026-12-02")]
    test = [article("x1", QUIET_KEEP + " අද", "2026-12-03", "KEEP", True), article("x2", NOISE_TEXT + " අද", "2026-12-03")]
    return train, calibration, test


def test_policy_round_trip_recovers_rule_misses_and_detects_tampering(tmp_path):
    train, calibration, test = dataset()
    labels = tmp_path / "labels.csv"
    labels.write_text("id\n", encoding="utf-8")
    policy = fit_policy(train, calibration, test, labels, ["editor"] * 9)
    decision = policy.assess(test)
    assert decision[0]["review"] and decision[0]["reasons"] == ["tfidf_second_look"]
    assert not decision[1]["review"]
    assert policy.manifest["results"]["test"]["policy"]["critical_misses"] == 0
    policy.save(tmp_path / "policy")
    loaded = ReviewPolicy.load(tmp_path / "policy")
    assert loaded.cutoff == policy.cutoff
    assert loaded.probabilities(test) == pytest.approx(policy.probabilities(test))
    model = tmp_path / "policy" / "tfidf_model.json"
    model.write_bytes(model.read_bytes().replace(b'"intercept": ', b'"intercept": 1'))
    with pytest.raises(ValueError, match="hash"):
        ReviewPolicy.load(tmp_path / "policy")


def test_cutoff_refuses_calibration_without_rule_misses():
    rows = [article("a", KEEP_TEXT, "2026-12-02", "KEEP"), article("b", NOISE_TEXT, "2026-12-02")]
    with pytest.raises(ValueError, match="miss no calibration"):
        choose_cutoff(rows, [True, False], [0.9, 0.1])
    chosen = choose_cutoff(rows, [False, False], [0.9, 0.1])
    assert chosen["equivalent_cutoffs"] == [0.125, 0.9] and chosen["cutoff"] == 0.525
    assert (chosen["recovered_keep"], chosen["extra_reads"], chosen["capacity"]) == (1, 1, 8)


def test_weekday_windows_match_the_english_brief():
    assert collection_window(date(2026, 12, 7)) == (date(2026, 12, 4), date(2026, 12, 7))
    assert collection_window(date(2026, 12, 8)) == (date(2026, 12, 7), date(2026, 12, 8))


def test_coverage_gaps_flag_short_pagination_and_failed_listings():
    listings = [
        {"publisher": "Lankadeepa", "section": "latest", "page": 1, "status": "ok", "earliest_date": "2026-12-08"},
        {"publisher": "Lankadeepa", "section": "latest", "page": 2, "status": "ok", "earliest_date": "2026-12-08"},
        {"publisher": "Lankadeepa", "section": "business", "page": 1, "status": "ok", "earliest_date": "2026-12-05"},
        {"publisher": "Lankadeepa", "section": "home", "page": 1, "status": "ok", "earliest_date": "2026-12-08"},
        {"publisher": "Ada Derana Sinhala", "section": "hot_news", "page": 1, "status": "error", "earliest_date": None},
    ]
    gaps = coverage_gaps({"listings": listings}, "2026-12-07")
    assert {(gap["section"], "error" in gap) for gap in gaps} == {("latest", False), ("hot_news", True)}


def write_review(path, rows):
    fields = ["id", "policy_review", "label", "event_group", "critical", "reviewer", "notes"]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(dict(zip(fields, row)) for row in rows)


def test_editor_labels_need_a_reviewer(tmp_path):
    path = tmp_path / "policy_review.csv"
    write_review(path, [("a", "yes", "KEEP", "", "", "", "")])
    with pytest.raises(ValueError, match="reviewer"):
        editor_labels(path)
    write_review(path, [("a", "yes", "keep", "", "yes", "Editor", ""), ("b", "no", "", "", "", "", "")])
    assert editor_labels(path) == [{"id": "a", "label": "KEEP", "critical": True, "policy_review": True, "event_group": "a"}]


def test_readiness_measures_frozen_policy_on_labelled_shadow_days(tmp_path):
    entries = []
    for day in ("2026-12-09", "2026-12-10"):
        run = tmp_path / f"collection-{day}"
        run.mkdir()
        write_review(run / "policy_review.csv", [
            (f"{day}-a", "yes", "KEEP", "", "yes", "Editor", ""),
            (f"{day}-b", "no", "KEEP" if day.endswith("10") else "NOISE", "", "yes" if day.endswith("10") else "", "Editor", ""),
        ])
        entries.append({"date": day, "collection_run": run.name, "review_queue": 4, "coverage_complete": True, "status": "complete"})
    (tmp_path / "shadow_log.jsonl").write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")
    report = readiness(tmp_path)
    assert report["status"] == "NOT_READY"
    assert report["checks"]["prospective_recall"]["measured"] == pytest.approx(2 / 3)
    assert report["checks"]["prospective_critical_misses"] == {"target": 0, "measured": 1, "pass": False}
    assert report["missed_keep"] == [{"date": "2026-12-10", "id": "2026-12-10-b", "critical": True}]
    assert report["checks"]["complete_coverage_share"]["pass"]


def test_sent_english_requires_matching_attachment_hash(tmp_path):
    folder = tmp_path / "2026-12-08" / "window_1d"
    folder.mkdir(parents=True)
    html = tmp_path / "brief.html"
    html.write_bytes(b"<html></html>")
    events = folder / "sent_events.json"
    events.write_text(json.dumps({"attachment": str(html), "attachment_sha256": sha256(b"<html></html>").hexdigest(), "events": []}), encoding="utf-8")
    assert sent_english(tmp_path, date(2026, 12, 8)) == (html, events)
    assert sent_english(tmp_path, date(2026, 12, 7)) is None
    html.write_bytes(b"<html>changed</html>")
    with pytest.raises(ValueError, match="hash"):
        sent_english(tmp_path, date(2026, 12, 8))


def test_daily_shadow_run_writes_only_pilot_outputs(tmp_path, monkeypatch):
    runs, policies = tmp_path / "runs", tmp_path / "policies"
    runs.mkdir()
    train, calibration, test = dataset()
    labels = tmp_path / "labels.csv"
    labels.write_text("id\n", encoding="utf-8")
    fit_policy(train, calibration, test, labels, []).save(policies / "policy-x")
    pointer = {"policy": "policy-x", "policy_sha256": sha256((policies / "policy-x" / "policy.json").read_bytes()).hexdigest()}
    (tmp_path / "active.json").write_text(json.dumps(pointer), encoding="utf-8")
    monkeypatch.setattr(cli, "RUNS", runs)
    monkeypatch.setattr(cli, "POLICIES", policies)
    monkeypatch.setattr(cli, "ACTIVE_POLICY", tmp_path / "active.json")
    stories = [{**row, "language": "sinhala", "signals": {}} for row in test]
    for row in stories:
        row.pop("label"), row.pop("critical"), row.pop("event_group")
    listing = {"publisher": "Lankadeepa", "section": "latest", "page": 2, "status": "ok", "earliest_date": "2026-12-02"}
    coverage = {"listings": [listing], "issues": [], "discovered": 2, "articles_fetched": 2, "status": "sample_collected"}
    monkeypatch.setattr(cli, "collect", lambda *args: ([dict(row) for row in stories], dict(coverage)))
    args = type("Args", (), {"date": date(2026, 12, 3), "pages": 3, "article_limit": 10, "direct_http": False, "reports": tmp_path / "none"})
    assert cli.run_daily(args) == 0
    entry = json.loads((runs / "shadow_log.jsonl").read_text(encoding="utf-8"))
    assert entry["review_queue"] == 1 and entry["coverage_complete"] and entry["english_edition"] == "not_sent_yet"
    with (runs / entry["collection_run"] / "policy_review.csv").open(encoding="utf-8-sig") as handle:
        first = next(csv.DictReader(handle))
    assert first["id"] == "x1" and first["policy_review"] == "yes" and first["label"] == ""
    assert sorted(path.name for path in runs.iterdir()) == sorted([entry["collection_run"], "shadow_log.jsonl"])


def test_readiness_judges_an_article_once_across_overlapping_windows(tmp_path):
    # 11 Dec 2026: the two-day window shows most articles twice; a miss was counted twice.
    entries = []
    for day in ("2026-12-09", "2026-12-10"):
        run = tmp_path / f"collection-{day}"
        run.mkdir()
        write_review(run / "policy_review.csv", [("same", "no", "KEEP", "", "", "Editor", ""),
                                                 (f"{day}-new", "yes", "KEEP", "", "", "Editor", "")])
        entries.append({"date": day, "collection_run": run.name, "review_queue": 1, "coverage_complete": True, "status": "complete"})
    (tmp_path / "shadow_log.jsonl").write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")
    report = readiness(tmp_path)
    assert report["checks"]["editor_labelled_keep"]["measured"] == 3
    assert report["missed_keep"] == [{"date": "2026-12-09", "id": "same", "critical": False}]


def test_second_window_carries_labels_and_queues_only_new_articles(tmp_path, monkeypatch):
    runs, policies = tmp_path / "runs", tmp_path / "policies"
    runs.mkdir()
    train, calibration, test = dataset()
    labels = tmp_path / "labels.csv"
    labels.write_text("id\n", encoding="utf-8")
    fit_policy(train, calibration, test, labels, []).save(policies / "policy-x")
    pointer = {"policy": "policy-x", "policy_sha256": sha256((policies / "policy-x" / "policy.json").read_bytes()).hexdigest()}
    (tmp_path / "active.json").write_text(json.dumps(pointer), encoding="utf-8")
    monkeypatch.setattr(cli, "RUNS", runs)
    monkeypatch.setattr(cli, "POLICIES", policies)
    monkeypatch.setattr(cli, "ACTIVE_POLICY", tmp_path / "active.json")
    stories = [{**row, "language": "sinhala", "signals": {}} for row in test]
    for row in stories:
        row.pop("label"), row.pop("critical"), row.pop("event_group")
    listing = {"publisher": "Lankadeepa", "section": "latest", "page": 2, "status": "ok", "earliest_date": "2026-12-02"}
    coverage = {"listings": [listing], "issues": [], "discovered": 2, "articles_fetched": 2, "status": "sample_collected"}
    monkeypatch.setattr(cli, "collect", lambda *args: ([dict(row) for row in stories], dict(coverage)))
    args = type("Args", (), {"date": date(2026, 12, 3), "pages": 3, "article_limit": 10, "direct_http": False, "reports": tmp_path / "none"})
    assert cli.run_daily(args) == 0
    first = json.loads((runs / "shadow_log.jsonl").read_text(encoding="utf-8").splitlines()[0])
    review = runs / first["collection_run"] / "policy_review.csv"
    with review.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields, rows = reader.fieldnames, list(reader)
    for row in rows:
        row.update(label="KEEP" if row["id"] == "x1" else "NOISE", event_group=row["id"], reviewer="Editor")
    with review.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    assert cli.run_daily(args) == 0
    second = json.loads((runs / "shadow_log.jsonl").read_text(encoding="utf-8").splitlines()[1])
    assert second["review_queue"] == 0 and second["carried_over"] == 2 and second["terms_sha256"]
    with (runs / second["collection_run"] / "policy_review.csv").open(encoding="utf-8-sig") as handle:
        carried = {row["id"]: row for row in csv.DictReader(handle)}
    assert carried["x1"]["label"] == "KEEP" and carried["x1"]["reviewer"] == f"Editor (carried from {first['collection_run']})"
