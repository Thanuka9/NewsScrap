"""Daily shadow run and release-readiness gate for the Sinhala pilot.

The shadow run reads the English edition after it is sent and writes only inside the pilot.
Readiness is measured prospectively: each day's frozen-policy decisions are recorded before
an editor labels that day, so the recall reported here is on days the policy never saw.
"""

import csv
from datetime import date, datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path

from .sources import COLOMBO, SECTIONS


PAGINATED = {section.name: section.paginated for section in SECTIONS}
SHADOW_LOG = "shadow_log.jsonl"
POLICY_REVIEW = "policy_review.csv"
EDITOR_FIELDS = ("label", "event_group", "critical", "reviewer", "notes")

# Release targets. They are deliberately stricter than the English Stage A model's held-out
# recall (0.84-0.89) because a Sinhala miss has no English collector behind it.
TARGETS = {
    "shadow_days": 10,                 # about two working weeks of daily shadow runs
    "complete_coverage_share": 0.9,    # days where every source and section reached the window start
    "editor_labelled_articles": 300,   # initial dataset target from the Sinhala plan
    "editor_labelled_keep": 40,
    "prospective_recall": 0.95,        # frozen policy on editor-labelled shadow days
    "prospective_critical_misses": 0,
    "max_review_queue_per_day": 30,
    "bilingual_review_days": 5,        # days with filled English/Sinhala duplicate decisions
}


def collection_window(end: date) -> tuple[date, date]:
    """Weekday windows as the English brief uses them: Monday covers Friday to Monday."""
    days = 3 if end.weekday() == 0 else 0 if end.weekday() >= 5 else 1
    return end - timedelta(days=days), end


def coverage_gaps(coverage: dict, start: str) -> list[dict]:
    """Sections whose deepest page did not reach the window start, so stories may be missing."""
    deepest = {}
    for row in coverage["listings"]:
        key = (row["publisher"], row["section"])
        if row["status"] == "ok" and (key not in deepest or row["page"] > deepest[key]["page"]):
            deepest[key] = row
    gaps = []
    for (publisher, section), row in sorted(deepest.items()):
        if PAGINATED.get(section, True) and (row["earliest_date"] is None or row["earliest_date"] > start):
            gaps.append({"publisher": publisher, "section": section, "pages": row["page"], "earliest_date": row["earliest_date"]})
    failed = {(row["publisher"], row["section"]) for row in coverage["listings"] if row["status"] != "ok"}
    gaps.extend({"publisher": p, "section": s, "error": "listing page failed"} for p, s in sorted(failed))
    return gaps


def earlier_labels(runs: Path, before: str) -> dict[str, dict]:
    """Editor labels from earlier collection runs, by article id (the first label wins).

    The window covers two days, so most articles come round twice (11 Dec 2026: 10 of 27 queued
    stories had been reviewed the day before). A labelled article is not queued again.
    """
    labels = {}
    started = before.rsplit("-", 1)[0]  # collection-YYYYMMDD-HHMMSS, without the random suffix
    for review in sorted(runs.glob("collection-*/" + POLICY_REVIEW)):
        if review.parent.name == before or review.parent.name.rsplit("-", 1)[0] > started:
            continue
        with review.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                if (row.get("label") or "").strip() and (row.get("reviewer") or "").strip() and row["id"] not in labels:
                    labels[row["id"]] = {**{field: row.get(field) or "" for field in EDITOR_FIELDS}, "run": review.parent.name}
    return labels


def write_policy_review(path: Path, articles: list[dict], decisions: list[dict], policy_id: str,
                        carried: dict[str, dict] | None = None) -> None:
    """One row per article; articles labelled in an earlier run carry that label, marked as carried."""
    carried = carried or {}
    fields = ["id", "publisher", "published_at", "url", "title", "sections", "policy_id", "policy_review", "policy_reasons",
              "tfidf_keep_score", "terms", *EDITOR_FIELDS]
    order = sorted(range(len(articles)), key=lambda i: (not decisions[i]["review"], -decisions[i]["tfidf_keep_score"], articles[i]["id"]))
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for i in order:
            row, decision = articles[i], decisions[i]
            title = row["title"]
            earlier = carried.get(row["id"])
            writer.writerow({
                "id": row["id"], "publisher": row["publisher"], "published_at": row["published_at"], "url": row["url"],
                "title": "'" + title if title.startswith(("=", "+", "-", "@")) else title,
                "sections": ", ".join(row["sections"]), "policy_id": policy_id,
                "policy_review": "yes" if decision["review"] else "no", "policy_reasons": ", ".join(decision["reasons"]),
                "tfidf_keep_score": decision["tfidf_keep_score"], "terms": ", ".join(decision["terms"]),
                **({field: earlier[field] for field in EDITOR_FIELDS if field != "reviewer"}
                   | {"reviewer": f"{earlier['reviewer']} (carried from {earlier['run']})"} if earlier else {}),
            })


def sent_english(reports: Path, day: date) -> tuple[Path, Path] | None:
    """The sent English edition for a day, verified against its recorded attachment hash."""
    events = reports / day.isoformat() / "window_1d" / "sent_events.json"
    if not events.is_file():
        return None
    data = json.loads(events.read_text(encoding="utf-8-sig"))
    attachment = Path(data.get("attachment") or "")
    if not attachment.is_file() or sha256(attachment.read_bytes()).hexdigest() != str(data.get("attachment_sha256", "")).lower():
        raise ValueError(f"the sent English edition for {day} does not match its recorded hash")
    return attachment, events


def read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def editor_labels(path: Path) -> list[dict]:
    """Rows of a daily policy_review.csv that an editor has labelled and signed."""
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            label = (row.get("label") or "").strip().upper()
            if not label:
                continue
            if label not in {"KEEP", "NOISE", "UNSURE"} or not (row.get("reviewer") or "").strip():
                raise ValueError(f"{path.parent.name} line {line}: use KEEP, NOISE or UNSURE with a reviewer name")
            critical = (row.get("critical") or "").strip().lower() == "yes"
            if critical and label != "KEEP":
                raise ValueError(f"{path.parent.name} line {line}: only KEEP rows can be critical")
            rows.append({"id": row["id"], "label": label, "critical": critical, "policy_review": row["policy_review"] == "yes",
                         "event_group": (row.get("event_group") or row["id"]).strip().casefold()})
    return rows


def readiness(runs: Path) -> dict:
    log = [entry for entry in read_jsonl(runs / SHADOW_LOG) if entry.get("status") != "failed"]
    by_day = {}
    for entry in log:
        by_day[entry["date"]] = entry  # the latest run of a day counts
    days = sorted(by_day)
    labelled, queues, bilingual_days, seen = [], [], 0, set()
    for day in days:
        entry = by_day[day]
        queues.append(entry["review_queue"])
        review = runs / entry["collection_run"] / POLICY_REVIEW
        if review.is_file():
            # An article in two daily windows is judged once, on the first day the policy saw it
            # (11 Dec 2026: a miss carried into the next window had been counted twice).
            for row in editor_labels(review):
                if row["id"] not in seen:
                    seen.add(row["id"])
                    labelled.append({**row, "date": day})
        decisions = runs / (entry.get("bilingual_review_run") or "-") / "decisions.csv"
        if decisions.is_file():
            with decisions.open(encoding="utf-8-sig", newline="") as handle:
                bilingual_days += any((row.get("decision") or "").strip() for row in csv.DictReader(handle))
    judged = [row for row in labelled if row["label"] in {"KEEP", "NOISE"}]
    keep = [row for row in judged if row["label"] == "KEEP"]
    found = [row for row in keep if row["policy_review"]]
    critical = [row for row in keep if row["critical"]]
    complete = sum(by_day[day]["coverage_complete"] for day in days)
    measured = {
        "shadow_days": len(days),
        "complete_coverage_share": complete / len(days) if days else 0.0,
        "editor_labelled_articles": len(judged),
        "editor_labelled_keep": len(keep),
        "prospective_recall": len(found) / len(keep) if keep else None,
        "prospective_critical_misses": sum(not row["policy_review"] for row in critical),
        "max_review_queue_per_day": max(queues, default=0),
        "bilingual_review_days": bilingual_days,
    }
    checks = {}
    for name, target in TARGETS.items():
        value = measured[name]
        if name.startswith("max_") or name.endswith("misses"):
            passed = value <= target and (name != "prospective_critical_misses" or bool(keep))
        else:
            passed = value is not None and value >= target
        checks[name] = {"target": target, "measured": value, "pass": passed}
    return {
        "status": "READY_FOR_ROLLOUT_DECISION" if all(c["pass"] for c in checks.values()) else "NOT_READY",
        "checked_at": datetime.now(COLOMBO).isoformat(timespec="seconds"),
        "shadow_dates": days, "checks": checks,
        "missed_keep": [{"date": row["date"], "id": row["id"], "critical": row["critical"]} for row in keep if not row["policy_review"]],
        "note": "Readiness permits a separate decision to wire Sinhala into the English ETL; it changes nothing by itself.",
    }
