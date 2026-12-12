import csv
import subprocess
import sys

import httpx
import pytest

from pilots.sinhala_news import collect as collection
from pilots.sinhala_news.benchmark import evaluate, reviewed_rows
from pilots.sinhala_news.models import select_threshold
from pilots.sinhala_news.relevance import matched_terms, script_language
from pilots.sinhala_news.sources import SECTIONS, extract_article, listing_links, parse_lankadeepa_date


SAMPLE = "ශ්‍රී ලංකා මහ බැංකුව නව මුදල් ප්‍රතිපත්ති තීරණයක් පිළිබඳ නිල නිවේදනය නිකුත් කළ බව වාර්තා වේ."
ADA_HTML = f"""
<meta property="og:title" content="ශ්‍රී ලංකා මහ බැංකුව">
<script type="application/ld+json">{{"@type":"NewsArticle","datePublished":"2026-12-06T21:30:01.123Z"}}</script>
<article><time datetime="2026-12-07T03:00:01+05:30"></time>
<div class="ck-content"><p>{SAMPLE}</p><p>අවසාන ඡේදය.</p></div></article>
<aside><time datetime="2026-12-08T00:00:00+05:30"></time><p>Other story</p></aside>
"""


def test_lankadeepa_extracts_visible_publication_date_and_inline_text():
    html = f"""
    <header>2026 දෙසැම්බර් 08</header><section class="article-pages">
    <h1 class="article-title">නිල නිවේදනය</h1>
    <div class="article-meta">2026 දෙසැම්බර් 07 | ප.ව. 12:04</div>
    <div class="article-body">{SAMPLE} රු.<strong>බි.</strong> 2.9<br>අවසාන ඡේදය.
    <script>ads()</script></div></section>
    """
    row = extract_article("https://www.lankadeepa.lk/business/story/9-11", html)
    assert row["published_at"] == "2026-12-07T12:04:00+05:30"
    assert row["published_raw"] == "2026 දෙසැම්බර් 07 | ප.ව. 12:04"
    assert row["date_precision"] == "minute"
    assert row["body"].endswith("රු.බි. 2.9\nඅවසාන ඡේදය.")
    assert parse_lankadeepa_date("2026 දෙසැම්බර් 07 | පෙ.ව. 12:00")[0].endswith("00:00:00+05:30")
    assert parse_lankadeepa_date("2026 අප්‍රේල් 03") == ("2026-04-03", "date")
    with pytest.raises(ValueError):
        parse_lankadeepa_date("2026 දෙසැම්බර් 07 | ප.ව. 00:03")


def test_ada_uses_original_publication_timezone_and_bounded_body():
    row = extract_article("https://sinhala.adaderana.lk/news/1", ADA_HTML)
    assert row["published_raw"] == "2026-12-06T21:30:01.123Z"
    assert row["published_at"] == "2026-12-07T03:00:01.123000+05:30"
    assert row["body"] == f"{SAMPLE}\nඅවසාන ඡේදය."


def test_listing_pagers_and_url_identity():
    ada, lk = SECTIONS[0], SECTIONS[5]
    assert ada.page_url(3).endswith("/page/3")
    assert lk.page_url(3).endswith("/business/9/60")
    html = """<section class="category-page"><article>
    <a href="/business/first/9-15?utm_source=feed">one</a>
    <a href="https://lankadeepa.lk/business/another/9-15#part">duplicate</a>
    <a href="https://biz.adaderana.lk/news/15">other publisher</a>
    <a href="/latest_news/latest/1-13">other section</a>
    </article></section><a href="/business/sidebar/9-16">sidebar</a>"""
    assert listing_links(lk, lk.url, html) == ["https://www.lankadeepa.lk/business/first/9-15"]


def test_fetch_disallows_redirect_to_english_publisher():
    seen = []

    def respond(request):
        seen.append(request.url.host)
        return httpx.Response(301, headers={"location": "https://www.adaderana.lk/news/1"})

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        with pytest.raises(ValueError, match="outside"):
            collection.fetch(client, "https://sinhala.adaderana.lk/news/1")
    assert seen == ["sinhala.adaderana.lk"]


def test_collection_records_repeat_and_keeps_discovery_provenance(monkeypatch):
    monkeypatch.setattr(collection, "SECTIONS", SECTIONS[:1] + SECTIONS[2:3])

    def fake_fetch(client, url):
        if url.endswith("/news/1"):
            return url, ADA_HTML
        return url, '<article><a href="/news/1">article</a></article>'

    monkeypatch.setattr(collection, "fetch", fake_fetch)
    rows, report = collection.collect("2026-12-07", "2026-12-07", 2, 10, False)
    assert len(rows) == report["articles_fetched"] == 1
    assert rows[0]["sections"] == ["biz_top", "biz_home"]
    assert rows[0]["language"] == "sinhala"
    assert report["status"] == "partial"
    assert len(report["issues"]) == 1


def test_relevance_uses_unicode_and_safe_acronym_boundaries():
    assert "monetary_policy" in matched_terms("මුදල් ප්‍රතිපත්ති", "")
    assert "supervision" in matched_terms("මුදල් විශුද්ධිකරණය", "")
    assert not matched_terms("cohnblabs", "an unrelated body")


def test_insurance_stories_are_flagged_but_security_is_not():
    # 11 Dec 2026: insurance stories were most of the shadow misses.
    assert "insurance" in matched_terms("කරවල සහ උම්බලකඩ නිෂ්පාදන සඳහා නව රක්ෂණාවරණයක්", "")
    assert "insurance" in matched_terms("", "කෘෂිකාර්මික හා ගොවිජන රක්ෂණ මණ්ඩලය වන්දි ගෙවයි")
    assert "insurance" in matched_terms("Janashakthi Life Insurance award", "")
    # "ආරක්ෂණ" (security) ends with the same letters and must not count.
    assert "insurance" not in matched_terms("ජාතික සයිබර් ආරක්ෂණ මෙහෙයුම් මධ්‍යස්ථානය", "")
    assert script_language("CBSL reports a rate change today") == "latin_or_unknown"
    assert script_language("CBSL reports a rate change today බැංකුවේ නව ප්‍රතිපත්තිය") == "mixed"


def test_fintech_and_cyber_events_are_flagged_but_cyber_needs_a_financial_link():
    # Editor, 12 Dec 2026: capture fintech and cyber events as well.
    assert "fintech" in matched_terms("LankaQR හරහා QR ගෙවීම් වර්ධනය වේ", "")
    assert "fintech" in matched_terms("ෆින්ටෙක් සමාගම් සඳහා නව රාමුවක්", "")
    assert "cyber" in matched_terms("ව්‍යාජ වෙබ් අඩවි හරහා OTP අංක ලබාගෙන වංචා", "")
    assert "cyber" in matched_terms("සයිබර් ප්‍රහාරයකින් ගිණුම් දත්ත කාන්දු වේ", "")
    # Editor, 9 Dec 2026: a government cyber project without a financial link stays out.
    assert matched_terms("ජාතික සයිබර් ආරක්ෂණ උපාය මාර්ගය යටතේ නව ව්‍යාපෘති හතක්", "") == {}
    assert matched_terms("CERT warns about ransomware", "") == {}
    assert "cyber" in matched_terms("CERT warns banks about ransomware", "")


def write_labels(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "label", "event_group", "split", "critical"])
        writer.writerows(rows)


def test_local_benchmark_scores_both_baselines_and_blocks_event_leakage(tmp_path):
    rows = [
        ("a", "බැංකුවේ මුදල් ප්‍රතිපත්ති නිවේදනය", "2026-12-05"),
        ("b", "ක්‍රිකට් කණ්ඩායම තරගයේ ජය ගනී", "2026-12-05"),
        ("c", "බැංකු පොලී අනුපාත අඩු කරයි", "2026-12-07"),
        ("d", "ක්‍රිකට් තරග කාලසටහන නිකුත් කරයි", "2026-12-07"),
    ]
    articles = [{"id": key, "title": text, "body": text, "published_at": day, "publisher": "sample", "url": key, "sections": ["test"]} for key, text, day in rows]
    labels = tmp_path / "labels.csv"
    gold = [("a", "KEEP", "policy", "train", ""), ("b", "NOISE", "cricket", "train", ""),
            ("c", "KEEP", "cut", "test", "yes"), ("d", "NOISE", "schedule", "test", "")]
    write_labels(labels, gold)
    value = evaluate(articles, labels)
    assert set(value["models"]) == {"sinhala_terms", "char_tfidf"}
    assert value["models"]["sinhala_terms"]["overall"]["critical_misses"] == 0
    gold[2] = ("c", "KEEP", "policy", "test", "yes")
    write_labels(labels, gold)
    with pytest.raises(ValueError, match="event group"):
        reviewed_rows(articles, labels)


def test_cli_starts_without_loading_production_runtime():
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pilots.sinhala_news", "--help"],
        capture_output=True, text=True, check=True,
    )
    assert "collect" in result.stdout and "benchmark" in result.stdout


def test_calibration_cutoff_preserves_critical_stories_even_when_they_score_lower():
    rows = [
        {"label": "KEEP", "critical": True}, {"label": "KEEP", "critical": False},
        {"label": "NOISE", "critical": False}, {"label": "NOISE", "critical": False},
    ]
    metrics = select_threshold(rows, [0.36, 0.91, 0.38, 0.13], min_recall=0.5)
    assert metrics["threshold"] == 0.35
    assert metrics["critical_misses"] == 0
    assert metrics["recall"] == 1.0
    assert metrics["flagged"] == 3


def test_calibration_dates_and_groups_are_separate_from_the_test(tmp_path):
    articles = []
    gold = []
    for index, split in enumerate(("train", "calibration", "test"), 1):
        for label in ("KEEP", "NOISE"):
            key = split + label
            articles.append({"id": key, "body": key, "published_at": f"2026-12-0{index}"})
            gold.append((key, label, key, split, ""))
    labels = tmp_path / "calibration.csv"
    write_labels(labels, gold)
    train, calibration, test = reviewed_rows(articles, labels)
    assert [rows[0]["id"] for rows in (train, calibration, test)] == ["trainKEEP", "calibrationKEEP", "testKEEP"]
    articles[2]["published_at"] = "2026-12-03"
    with pytest.raises(ValueError, match="strictly increasing"):
        reviewed_rows(articles, labels)


class WordTokenizer:
    """Splits on spaces; windows overlap by `stride` words, like a fast tokenizer's overflow."""

    def __call__(self, text, max_length, stride, **_):
        words = text.split()
        step = max_length - stride
        starts = range(0, max(len(words) - stride, 1), step)
        windows = [[len(word) for word in words[start:start + max_length]] for start in starts]
        return {"input_ids": windows, "attention_mask": [[1] * len(window) for window in windows]}

    def pad(self, windows, padding, return_tensors):
        import torch

        width = max(len(window["input_ids"]) for window in windows)
        ids = [window["input_ids"] + [0] * (width - len(window["input_ids"])) for window in windows]
        mask = [window["attention_mask"] + [0] * (width - len(window["attention_mask"])) for window in windows]
        return {"input_ids": torch.tensor(ids), "attention_mask": torch.tensor(mask)}


class LengthModel:
    """KEEP logit is the window's first token value, so each window's contribution is visible."""

    def __call__(self, input_ids, attention_mask):
        from types import SimpleNamespace

        import torch

        first = input_ids[:, 0].float()
        return SimpleNamespace(logits=torch.stack([torch.zeros_like(first), first], dim=-1))


def test_spaced_windows_cover_beginning_middle_and_end():
    from pilots.sinhala_news.models import spaced_indices

    assert spaced_indices(3, 5) == [0, 1, 2]
    assert spaced_indices(9, 3) == [0, 4, 8]
    assert spaced_indices(9, 1) == [0]


def test_full_text_logits_weight_headline_and_token_counts():
    import torch

    from pilots.sinhala_news.models import article_logits

    scoring = {"max_length": 4, "stride": 1, "headline_weight": 0.25, "body_weight": 0.75}
    # Body windows: "aa bbbb cc d" (4 tokens, first=2) and "d eee" (2 tokens, first=1).
    row = {"id": "x", "title": "headline", "body": "aa bbbb cc d eee"}
    logits = article_logits(LengthModel(), WordTokenizer(), [row], torch, body_chunks=5, scoring=scoring)
    body = (2 * 4 + 1 * 2) / 6
    assert logits.shape == (1, 2)
    assert abs(logits[0, 1].item() - (0.25 * 8 + 0.75 * body)) < 1e-6
    only_first = article_logits(LengthModel(), WordTokenizer(), [row], torch, body_chunks=1, scoring=scoring)
    assert abs(only_first[0, 1].item() - (0.25 * 8 + 0.75 * 2)) < 1e-6
    no_title = article_logits(LengthModel(), WordTokenizer(), [{**row, "title": ""}], torch, 5, scoring)
    assert abs(no_title[0, 1].item() - body) < 1e-6
    with pytest.raises(ValueError, match="no usable text"):
        article_logits(LengthModel(), WordTokenizer(), [{"id": "y", "title": " ", "body": ""}], torch, 5, scoring)
