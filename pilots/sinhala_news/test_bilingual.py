import csv
from hashlib import sha256
import json

from bs4 import BeautifulSoup
import pytest

from pilots.sinhala_news.bilingual import DECISION_FIELDS, approved_stories, make_packet, render
from pilots.sinhala_news.matching import rank


EXCERPT = "මහ බැංකුව නව මුදල් ප්‍රතිපත්ති තීරණයක් නිවේදනය කළේය."
HTML = b'<!doctype html><html lang="en"><head><meta charset="utf-8"></head><body><main><p>Signed English text</p></main></body></html>'


def review_packet(tmp_path):
    english = tmp_path / "sent.json"
    english.write_text(json.dumps({"attachment_sha256": sha256(HTML).hexdigest(), "events": [
        {"headline": "CBSL holds interest rates", "summary": "Policy rate remains at 8.75%.", "publication_date": "2026-12-07"},
    ]}), encoding="utf-8")
    articles = [{
        "id": key, "url": f"https://sinhala.adaderana.lk/news/{key}", "title": "මහ බැංකුව <සටහන>",
        "body": EXCERPT, "excerpt": "", "language": "sinhala", "published_at": "2026-12-07",
        "publisher": "Ada Derana Sinhala",
    } for key in ("1", "2", "3")]
    return make_packet("review-sample", articles, HTML, [english]), english


def write_decisions(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(DECISION_FIELDS)
        writer.writerows(rows)


def test_preview_preserves_english_and_renders_only_distinct_approved_sinhala(tmp_path):
    packet, _ = review_packet(tmp_path)
    csv_path = tmp_path / "decisions.csv"
    write_decisions(csv_path, [
        (packet["packet_id"], "1", "include", "distinct", "", EXCERPT, "Different reviewed event."),
        (packet["packet_id"], "2", "duplicate", "rate-policy", "1:1", "", "Same institution and policy decision."),
        (packet["packet_id"], "3", "new_fact", "rate-policy", "1:1", "", "Related article with a separate figure."),
    ])
    included, reviewed = approved_stories(packet, csv_path)
    rendered = render(HTML, packet, included)
    assert '<p>Signed English text</p>' in rendered
    assert "<සටහන>" not in rendered
    parsed = BeautifulSoup(rendered, "html.parser")
    assert parsed.select_one('section[lang="si"] h3').get_text() == "මහ බැංකුව <සටහන>"
    assert parsed.select_one('section[lang="si"] p').get_text() == EXCERPT
    assert parsed.select_one('section[lang="si"] a')["href"].endswith("/news/1")
    assert [row["decision"] for row in reviewed] == ["include", "duplicate", "new_fact"]
    assert "/news/2" not in rendered and "/news/3" not in rendered


@pytest.mark.parametrize(("first", "second", "error"), [
    (("old-packet", "1", "include", "one", "", EXCERPT, "Review"), None, "invalid or repeated"),
    (("review-sample", "1", "include", "one", "", "මහ බැංකුව නව බදු ප්‍රතිපත්ති තීරණයක් නිවේදනය කළේය.", "Review"), None, "copied"),
    (("review-sample", "1", "include", "one", "", EXCERPT, "Review"),
     ("review-sample", "2", "include", "ONE", "", EXCERPT, "Review"), "unique event"),
    (("review-sample", "1", "duplicate", "one", "unknown", "", "Review"), None, "invalid or missing English"),
    (("review-sample", "1", "include", "one", "", EXCERPT, "Review"),
     ("review-sample", "2", "new_fact", "ONE", "1:1", "", "Review"), "included event group"),
])
def test_preview_rejects_inconsistent_decisions(tmp_path, first, second, error):
    packet, _ = review_packet(tmp_path)
    csv_path = tmp_path / "decisions.csv"
    write_decisions(csv_path, [first, second] if second else [first])
    with pytest.raises(ValueError, match=error):
        approved_stories(packet, csv_path)


def test_preview_checks_english_snapshot_hash(tmp_path):
    packet, comparator = review_packet(tmp_path)
    with pytest.raises(ValueError, match="changed"):
        render(HTML + b" ", packet, [])
    with pytest.raises(ValueError, match="attachment hash"):
        make_packet("other", packet["articles"], HTML + b" ", [comparator])


def test_matching_hints_and_embedding_ranking_are_review_evidence():
    import numpy as np

    articles = [{"id": "s", "title": "මහ බැංකුවේ පොලී", "body": "8.75%", "published_at": "2026-12-07"}]
    events = [
        {"id": "one", "headline": "CBSL decision", "summary": "8.75% policy rate", "date": "2026-12-06"},
        {"id": "two", "headline": "Another event", "summary": "Nothing shared", "date": "2026-12-07"},
    ]
    first = rank(articles, events)["s"][0]
    assert first == {"english_id": "one", "shared_institutions": ["CBSL"], "shared_number_tokens": ["8.75"], "publication_days_apart": 1}
    encoded = rank(articles, events, lambda _: np.array([[0, 1], [1, 0], [1, 0]]))["s"]
    assert [event["english_id"] for event in encoded] == ["two", "one"]


def test_summary_has_eighty_words_unless_the_article_is_shorter():
    # Editor, 9 Dec 2026: Sinhala summaries are as long as the English ones (80 words or more).
    from pilots.sinhala_news.bilingual import EXCERPT_MAX_WORDS, EXCERPT_MIN_WORDS, checked_excerpt

    sentence = "මහ බැංකුව 2026 නොවැම්බරයේදී ඩොලර් මිලියන 336ක් මිලට ගත් බව නිවේදනය කළේය."
    words = " ".join([sentence] * 30).split()
    body = " ".join(words)
    for size in (EXCERPT_MIN_WORDS, EXCERPT_MAX_WORDS):
        assert checked_excerpt(body, " ".join(words[:size])) == " ".join(words[:size])
    for size in (EXCERPT_MIN_WORDS - 1, EXCERPT_MAX_WORDS + 1):
        with pytest.raises(ValueError, match="80 to 130 words"):
            checked_excerpt(body, " ".join(words[:size]))
    # A short article: the whole article is the summary.
    assert checked_excerpt(sentence, sentence) == sentence
    with pytest.raises(ValueError, match="80 to 130 words"):
        checked_excerpt(sentence, " ".join(sentence.split()[:5]))


def test_written_summary_needs_a_reviewer_and_only_the_articles_figures():
    from pilots.sinhala_news.bilingual import checked_excerpt

    body = " ".join(["මහ බැංකුව 2026 නොවැම්බරයේදී ඩොලර් මිලියන 336ක් මිලට ගත් බව නිවේදනය කළේය."] * 30)
    written = " ".join(["නොවැම්බර් මාසයේදී මහ බැංකුව ඩොලර් මිලියන 336ක් මිලදී ගත්තේය."] * 12)
    with pytest.raises(ValueError, match="summary_by"):
        checked_excerpt(body, written)
    assert checked_excerpt(body, written, "Claude (reviewing for thanuka)") == written
    with pytest.raises(ValueError, match="446"):
        checked_excerpt(body, written.replace("336", "446", 1), "Claude (reviewing for thanuka)")


def test_lead_excerpt_skips_byline_and_deck_lines():
    # 11 Dec 2026: deck lines and bylines above the lead were removed by hand every day.
    from pilots.sinhala_news.bilingual import lead_excerpt, story_text
    lead = ("ශ්‍රී ලංකා මහ බැංකුව අද නිකුත් කළ වාර්තාවට අනුව රට තුළ මුදල් සැපයුම සියයට 11.1කින් ඉහළ ගොස් ඇත. "
            "වාණිජ බැංකු මගින් පෞද්ගලික අංශයට ලබාදෙන ණය ඉහළ යාම ඊට ප්‍රධාන හේතුව බව වාර්තාවේ සඳහන් වේ. ") * 3
    body = "(සුජිත් හේවාජුලිගේ)\nSenFin Securities පවසයි\n-මුදල් සැපයුම රු.ට්‍රි. 17.19ක් දක්වා ඉහළට\n" + lead
    assert story_text(body).startswith("ශ්‍රී ලංකා මහ බැංකුව අද")
    excerpt = lead_excerpt(body)
    assert excerpt.startswith("ශ්‍රී ලංකා මහ බැංකුව") and 80 <= len(excerpt.split()) <= 130
    assert excerpt in " ".join(body.split())
    # The full stop of රු. does not end a sentence.
    assert lead_excerpt(body, start="වාණිජ බැංකු මගින්").startswith("වාණිජ බැංකු මගින්")
    # A body shorter than 80 words is used whole.
    assert lead_excerpt("කෙටි පුවතක් පමණි.") == "කෙටි පුවතක් පමණි."
