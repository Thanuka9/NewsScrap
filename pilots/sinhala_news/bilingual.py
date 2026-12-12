"""Prepare a read-only comparison and render an editorially reviewed preview."""

import csv
from datetime import date
from hashlib import sha256
from html import escape
import json
import re
from urllib.parse import urlsplit

from .matching import labse_encoder, rank
from .models import classify_sinbert
from .relevance import script_language
from .sources import PUBLISHER_HOSTS


DECISION_FIELDS = ("packet_id", "id", "decision", "event_group", "english_id", "excerpt", "reason")
# Optional: who wrote the summary when it is not copied from the article (see checked_excerpt).
SUMMARY_BY = "summary_by"
DECISIONS = {"include", "duplicate", "new_fact", "hold"}


def event_snapshot(raw, index):
    data = json.loads(raw.decode("utf-8-sig"))
    events = data.get("events") if isinstance(data, dict) else None
    if not isinstance(events, list) or not events:
        raise ValueError("English comparator must contain a non-empty events list")
    snapshot = []
    for number, row in enumerate(events, 1):
        if not isinstance(row, dict) or not isinstance(row.get("headline"), str):
            raise ValueError("English comparator has a malformed event")
        try:
            published = date.fromisoformat(str(row.get("publication_date", ""))[:10]).isoformat()
        except ValueError:
            published = None
        snapshot.append({
            "id": f"{index}:{number}", "source_id": row.get("event_id") or row.get("event_key"),
            "headline": row["headline"], "summary": row.get("summary") or "", "date": published,
            "sources": row.get("sources", []),
        })
    return data, snapshot


def make_packet(packet_id, articles, english_html, comparator_paths, model=None, sinbert=None):
    html_digest = sha256(english_html).hexdigest()
    compare = []
    events = []
    for index, path in enumerate(comparator_paths, 1):
        raw = path.read_bytes()
        data, snapshot = event_snapshot(raw, index)
        if index == 1 and data.get("attachment_sha256") and data["attachment_sha256"].lower() != html_digest:
            raise ValueError("English HTML does not match the first comparator's attachment hash")
        compare.append({"index": index, "filename": path.name, "sha256": sha256(raw).hexdigest(), "date": data.get("date"), "state": data.get("state")})
        events.extend(snapshot)
    rows = [row for row in articles if row["language"] in {"sinhala", "mixed"}]
    if not rows or not events:
        raise ValueError("preview review requires Sinhala articles and English comparator events")
    encode, method = labse_encoder(model) if model else (None, {"method": "institution_number_date_hints"})
    scores, classifier = classify_sinbert(sinbert, rows) if sinbert else ({}, None)
    return {
        "packet_id": packet_id, "english_html_sha256": html_digest, "comparators": compare,
        "events": events, "articles": rows, "matching": method, "candidates": rank(rows, events, encode),
        "relevance_model": classifier, "sinbert_keep_scores": scores,
    }


def write_decision_template(path, packet):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=(*DECISION_FIELDS, SUMMARY_BY, "title", "url", "sinbert_keep_score", "candidate_english_ids"))
        writer.writeheader()
        for article in packet["articles"]:
            title = article["title"]
            writer.writerow({
                "packet_id": packet["packet_id"], "id": article["id"], "url": article["url"],
                "title": "'" + title if title.startswith(("=", "+", "-", "@")) else title,
                "sinbert_keep_score": packet["sinbert_keep_scores"].get(article["id"], ""),
                "candidate_english_ids": ", ".join(row["english_id"] for row in packet["candidates"][article["id"]]),
            })


# Editor, 9 Dec 2026: a summary has at least 80 words, as in the English brief, unless the
# article itself is shorter; at most 130 words.
EXCERPT_MIN_WORDS = 80
EXCERPT_MAX_WORDS = 130
FIGURE = re.compile(r"\d[\d,.]*\d|\d")


def checked_excerpt(body, excerpt, written_by=""):
    """A Sinhala summary: copied from the article, or written from it by a named reviewer.

    A written summary is for when copying cannot reach 80 words (a deck of points, quotes or
    fragments); every figure in it must appear in the article.
    """
    text = " ".join(excerpt.split())
    source = " ".join(body.split())
    least = min(EXCERPT_MIN_WORDS, len(source.split()))
    if not text or not least <= len(text.split()) <= EXCERPT_MAX_WORDS or script_language(text) not in {"sinhala", "mixed"}:
        raise ValueError(f"use a Sinhala summary of {EXCERPT_MIN_WORDS} to {EXCERPT_MAX_WORDS} words "
                         f"(the whole article when it is shorter)")
    if written_by:
        missing = set(FIGURE.findall(text)) - set(FIGURE.findall(source))
        if missing:
            raise ValueError(f"the written summary has figures not in the article: {', '.join(sorted(missing))}")
    elif not re.search(rf"(?<!\S){re.escape(text)}(?!\S)", source):
        raise ValueError("the excerpt must be copied from the collected Sinhala article body, or name who wrote it in summary_by")
    return text


# Abbreviations whose full stop does not end a sentence (රු. = rupees, බි. = billion, ...).
ABBREVIATIONS = {"රු.", "රැ.", "බි.", "මි.", "ඩො.", "අ.", "ශ්‍රී."}
SENTENCE_END = (".", "?", "!", "”", '"', "’")


def sentence_end(word):
    """A full stop ends a sentence unless it closes an abbreviation such as රු. or පී.එල්.සී."""
    return word.endswith((".", "?", "!")) and "." not in word[:-1] and word not in ABBREVIATIONS


def sentences(text):
    current = []
    for word in text.split():
        current.append(word)
        if len(current) >= 6 and sentence_end(word):
            yield current
            current = []
    if current:
        yield current


def story_text(body, start=None):
    """The body from its lead sentence: no byline, deck lines or bullet points above it.

    Sinhala papers open many stories with a byline in brackets and a deck of short unpunctuated
    lines ("SenFin Securities පවසයි", "-මුදල් සැපයුම ..."). Reviewers removed them by hand each
    day until 11 Dec 2026. `start` names the lead's first words when the layout is unusual.
    """
    if start:
        text = " ".join(body.split())
        return text[text.index(" ".join(start.split())):]
    lines = [" ".join(line.split()) for line in body.splitlines() if line.strip()]
    if lines and lines[0].startswith("(") and ")" in lines[0]:
        rest = lines[0][lines[0].index(")") + 1:].strip()
        lines = ([rest] if rest else []) + lines[1:]
    for index, line in enumerate(lines):
        deck = line.startswith(("-", "•", "*")) or (len(line.split()) < 25 and not line.endswith(SENTENCE_END))
        if not deck:
            return " ".join(lines[index:])
    return " ".join(lines)


def lead_excerpt(body, start=None, least=EXCERPT_MIN_WORDS, most=EXCERPT_MAX_WORDS):
    """Whole lead sentences copied from the story, `least` to `most` words, or None.

    None means whole sentences cannot land in range (a very long sentence, say): write the
    summary from the article and name the writer in summary_by.
    """
    words = body.split()
    if len(words) < least:
        return " ".join(words)
    taken = []
    for sentence in sentences(story_text(body, start)):
        taken.extend(sentence)
        if len(taken) >= least:
            break
    return " ".join(taken) if least <= len(taken) <= most else None


def approved_stories(packet, decisions_path):
    articles = {row["id"]: row for row in packet["articles"]}
    english_ids = {row["id"] for row in packet["events"]}
    included = []
    reviewed = []
    seen = set()
    groups = set()
    held_groups = set()
    with decisions_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not set(DECISION_FIELDS).issubset(reader.fieldnames or ()):
            raise ValueError("use the review packet's decision CSV columns")
        for line, record in enumerate(reader, 2):
            row = {field: (record.get(field) or "").strip() for field in DECISION_FIELDS}
            decision, key = row["decision"].lower(), row["id"]
            if not decision:
                continue
            group = row["event_group"].casefold()
            english_id = row["english_id"]
            if row["packet_id"] != packet["packet_id"] or decision not in DECISIONS or key not in articles or key in seen or not row["reason"]:
                raise ValueError(f"invalid or repeated editorial decision on line {line}")
            if (english_id and english_id not in english_ids) or (decision in {"duplicate", "new_fact"} and not english_id):
                raise ValueError(f"invalid or missing English event on line {line}")
            if decision == "include":
                if english_id or not group or group in groups:
                    raise ValueError(f"include requires one distinct, unique event group on line {line}")
                article = articles[key]
                written_by = (record.get(SUMMARY_BY) or "").strip()
                excerpt = checked_excerpt(article["body"], row["excerpt"], written_by)
                included.append({**article, "excerpt": excerpt, SUMMARY_BY: written_by})
                groups.add(group)
            elif group:
                held_groups.add(group)
            seen.add(key)
            reviewed.append({**row, "decision": decision})
    if groups & held_groups:
        raise ValueError("an included event group also has a held or English-matched decision")
    return included, reviewed


STYLE = """
.si-pilot-banner { border:1px solid #dce3e9; border-left:4px solid #98712b; background:#faf7ef;
  color:#324656; padding:12px 16px; margin:0 0 24px; font-size:14px; }
.si-pilot-banner a { margin-left:12px; }
.si-pilot-language { color:#0b3154; margin:12px 0 20px; font-size:24px; }
.si-pilot-stories { border-top:1px solid #d6e0e7; margin-top:36px; padding-top:22px;
  font-family:"Nirmala UI","Noto Sans Sinhala",Iskoola Pota,"Segoe UI",sans-serif; line-height:1.65; }
.si-pilot-story { border:1px solid #dfe5ea; padding:14px 18px; margin:0 0 12px; break-inside:avoid; }
.si-pilot-story h3 { color:#173a56; margin:0 0 6px; font-size:21px; line-height:1.45; }
.si-pilot-story p { color:#263642; margin:0 0 9px; }
.si-pilot-source { color:#415565; font-size:14px; }
"""


def render(english_html, packet, stories):
    if sha256(english_html).hexdigest() != packet["english_html_sha256"]:
        raise ValueError("English HTML changed since the review packet was created")
    html = english_html.decode("utf-8-sig")
    opening = list(re.finditer(r"<main\b[^>]*>", html, flags=re.I))
    closing = list(re.finditer(r"</main\s*>", html, flags=re.I))
    head = re.search(r"<head\s*>", html, flags=re.I)
    if not (len(opening) == len(closing) == 1 and head and head.end() < opening[0].end() < closing[0].start()):
        raise ValueError("use a standalone English brief with one main section")
    cards = []
    for story in stories:
        url = urlsplit(story["url"])
        if url.scheme != "https" or url.netloc not in PUBLISHER_HOSTS:
            raise ValueError("invalid original Sinhala publisher URL")
        heading, excerpt, publisher, published = (escape(story[key]) for key in ("title", "excerpt", "publisher", "published_at"))
        cards.append(f'<article class="si-pilot-story"><h3>{heading}</h3><p>{excerpt}</p>'
                     f'<div class="si-pilot-source"><a href="{escape(story["url"])}" target="_blank" rel="noopener noreferrer">'
                     f'<span lang="en">{publisher}</span></a> · <time datetime="{published}">{published[:10]}</time></div></article>')
    if not cards:
        cards.append('<p>සමාලෝචනයෙන් අනුමත වූ සිංහල පුවත් මෙම පෙරදසුනට ඇතුළත් වී නැත.</p>')
    banner = '<div class="si-pilot-banner"><strong>Bilingual pilot preview</strong> · Editorial review copy. <a href="#si-pilot" lang="si">සිංහල මූල්‍ය පුවත් වෙත</a></div>'
    header = '<h2 class="si-pilot-language" lang="en">English Financial News</h2>'
    section = '<section class="si-pilot-stories" id="si-pilot" lang="si" aria-labelledby="si-pilot-title">' \
              '<h2 class="si-pilot-language" id="si-pilot-title">සිංහල මූල්‍ය පුවත්</h2>' + "\n".join(cards) + "</section>"
    policy = "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'\">"
    before, end, start = head.end(), closing[0].start(), opening[0].end()
    return html[:before] + policy + f"<style>{STYLE}</style>" + html[before:start] + banner + header + html[start:end] + section + html[end:]
