"""Public Sinhala publisher adapters for the manually run pilot."""

from dataclasses import dataclass
from datetime import datetime
import json
import re
from urllib.parse import urljoin, urlsplit
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup


COLOMBO = ZoneInfo("Asia/Colombo")
ADA_BIZ = "biz.adaderana.lk"
ADA_NEWS = "sinhala.adaderana.lk"
LANKADEEPA = "www.lankadeepa.lk"
PUBLISHER_HOSTS = {ADA_BIZ, ADA_NEWS, LANKADEEPA, "lankadeepa.lk"}


@dataclass(frozen=True)
class Section:
    publisher: str
    name: str
    url: str
    article_selector: str
    article_path: str
    page_step: int = 0

    def page_url(self, page: int) -> str:
        if page == 1:
            return self.url
        if self.page_step:
            return f"{self.url}/{(page - 1) * self.page_step}"
        return f"{self.url}/page/{page}"

    @property
    def paginated(self) -> bool:
        return urlsplit(self.url).path != "/"


ADA = "Ada Derana Sinhala"
LK = "Lankadeepa"
ADA_PATH = r"/news/[0-9]+"
LK_PATH = r"/(?:business|latest_news|latest-news|top_story|top-story)/[^/]+/[0-9]+-[0-9]+"
SECTIONS = (
    Section(ADA, "biz_top", f"https://{ADA_BIZ}/categories/top-news", "article a[href]", ADA_PATH),
    Section(ADA, "biz_corporate", f"https://{ADA_BIZ}/categories/corporate-news", "article a[href]", ADA_PATH),
    Section(ADA, "biz_home", f"https://{ADA_BIZ}/", "a[href]", ADA_PATH),
    Section(ADA, "hot_news", f"https://{ADA_NEWS}/categories/hot-news", "article a[href]", ADA_PATH),
    Section(ADA, "news_home", f"https://{ADA_NEWS}/", "a[href]", ADA_PATH),
    Section(LK, "business", f"https://{LANKADEEPA}/business/9", "section.category-page article a[href]", r"/business/[^/]+/9-[0-9]+", 30),
    Section(LK, "latest", f"https://{LANKADEEPA}/latest-news/1", "section.category-page article a[href]", r"/latest[_-]news/[^/]+/1-[0-9]+", 30),
    Section(LK, "home", f"https://{LANKADEEPA}/", "a[href]", LK_PATH),
)


def story_url(url: str) -> str:
    parts = urlsplit(url)
    host = LANKADEEPA if parts.hostname == "lankadeepa.lk" else parts.hostname
    return parts._replace(netloc=host, query="", fragment="", path=parts.path.rstrip("/")).geturl()


def story_key(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.hostname}/{parts.path.rsplit('/', 1)[-1].rsplit('-', 1)[-1]}"


def listing_links(section: Section, url: str, html: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    found = {}
    for tag in soup.select(section.article_selector):
        candidate = urljoin(url, tag["href"])
        parts = urlsplit(candidate)
        if parts.scheme != "https" or parts.netloc not in PUBLISHER_HOSTS:
            continue
        candidate = story_url(candidate)
        parts = urlsplit(candidate)
        if parts.hostname == urlsplit(section.url).hostname and re.fullmatch(section.article_path, parts.path):
            found.setdefault(story_key(candidate), candidate)
    return list(found.values())


SINHALA_MONTHS = (
    "ජනවාරි", "පෙබරවාරි", "මාර්තු", "අප්‍රේල්", "මැයි", "ජූනි",
    "ජූලි", "අගෝස්තු", "සැප්තැම්බර්", "ඔක්තෝබර්", "නොවැම්බර්", "දෙසැම්බර්",
)


def parse_lankadeepa_date(raw: str) -> tuple[str, str]:
    text = re.sub(r"[\u200c\u200d]", "", raw)
    match = re.fullmatch(r"(\d{4})\s+(\S+)\s+(\d{1,2})(?:\s*\|\s*(පෙ|ප)\.\s*ව\.\s*(\d{1,2}):(\d{2}))?", text)
    if not match:
        raise ValueError("unrecognized Lankadeepa publication date")
    year, month_name, day, meridiem, hour, minute = match.groups()
    months = [x.replace("\u200d", "") for x in SINHALA_MONTHS]
    month = months.index(month_name) + 1
    hour_value = int(hour) if hour else 0
    if hour and not 1 <= hour_value <= 12:
        raise ValueError("invalid Lankadeepa publication time")
    local = datetime(int(year), month, int(day), hour_value % 12 + (12 if meridiem == "ප" else 0), int(minute or 0), tzinfo=COLOMBO)
    return (local.isoformat(), "minute") if hour else (local.date().isoformat(), "date")


def ada_publication(soup: BeautifulSoup) -> tuple[str, str, str]:
    for tag in soup.select('script[type="application/ld+json"]'):
        try:
            entry = json.loads(tag.get_text())
        except json.JSONDecodeError:
            continue
        if isinstance(entry, dict) and entry.get("@type") == "NewsArticle" and isinstance(entry.get("datePublished"), str):
            raw = entry["datePublished"]
            break
    else:
        tag = soup.select_one("article time[datetime]")
        if tag is None:
            raise ValueError("missing Ada Derana publication time")
        raw = tag["datetime"]
    published = datetime.fromisoformat(raw)
    if published.tzinfo is None:
        raise ValueError("missing Ada Derana publication timezone")
    precision = "fractional_second" if published.microsecond else "second"
    return raw, published.astimezone(COLOMBO).isoformat(), precision


def extract_article(url: str, html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    host = urlsplit(url).hostname
    if host in {LANKADEEPA, "lankadeepa.lk"}:
        title_tag = soup.select_one(".article-pages .article-title")
        title = title_tag.get_text(" ", strip=True) if title_tag else ""
        date_tag = soup.select_one(".article-pages .article-meta")
        if date_tag is None:
            raise ValueError("missing Lankadeepa publication date")
        raw = date_tag.get_text(" ", strip=True)
        published, precision = parse_lankadeepa_date(raw)
        body = soup.select_one(".article-pages .article-body")
    else:
        title_tag = soup.select_one('meta[property="og:title"]')
        title = title_tag.get("content", "").strip() if title_tag else ""
        raw, published, precision = ada_publication(soup)
        body = soup.select_one("article .ck-content")
    if not title or body is None:
        raise ValueError("missing article headline or body")
    for tag in body.select("script, style, noscript, iframe, figure, .advertisement"):
        tag.decompose()
    for tag in body.select("br"):
        tag.replace_with("\n")
    for tag in body.select("p, div, li, blockquote, h2, h3, tr"):
        tag.append("\n")
    lines = (" ".join(line.split()) for line in body.get_text().splitlines())
    text = "\n".join(line for line in lines if line)
    if len(text.split()) < 12:
        raise ValueError("short or missing article body")
    return {"title": title, "body": text, "published_raw": raw, "published_at": published, "date_precision": precision}
