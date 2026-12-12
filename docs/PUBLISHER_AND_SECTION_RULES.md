# Publisher and section rules — 29 October 2026

EconomyNext (`economynext.com`) and EconomyNews (`economynews.lk`) are production
publishers from the 29 October edition. Collection, Stage 1 ingestion, source
identity, coverage worksheets, governed decisions, report rendering and release
checks recognise both. Earlier editions retain their seven-publisher coverage
requirements. A publisher label paired with another publisher's URL is rejected.

Both new sources use the publisher's public WordPress posts API for full content,
headline and publication time. Dates are converted from GMT to Asia/Colombo before
window filtering. Queries include a date margin for site timezone differences.
All production pages are read; diagnostic limits never truncate production.
Missing totals, changing totals, repeated records, HTTP errors, page caps or a
unique-record count below the declared total leave coverage incomplete. Invalid
articles retain their URLs and errors for review. A verified empty result is a
healthy collection with no new articles, not a failed source.

The Island uses full official RSS content when available. It stops searching feeds
as soon as it finds a usable article, uses the normal browser headers, and caches
failed feed pages for that adapter's run. A fresh collection/recovery run retries
them. Network errors allow one retry of the HTTP/browser flow; the elapsed-time
check prevents starting another attempt but is not a hard wall-clock deadline.
Short or missing full content is never replaced by a feed summary. Unresolved
coverage gaps still reach the release checks.

## Editorial placement

Rules live in `src/bank_intel/publication/decisions.py`; source evidence and
material-context rules take precedence over generic headline matches.

| Development | Section and treatment |
| --- | --- |
| Bank earnings, capital, Basel/Tier 2 or subordinated debt, ratings, fraud and governance | CBSL & Bank Supervisory Developments |
| Routine bank products, deposit-rate offers, customer services | Banking Sector Developments & Risk Context |
| Payment systems, QR adoption, gateways, wallets and fintech | Banking Sector Developments & Risk Context |
| Registered finance companies, financial groups and insurers | Other Financial-Sector Developments; legal disputes and routine branch expansion require review |
| Cross-sector CERT alerts, vulnerabilities, ransomware and data breaches | Supervisory review to establish financial-sector impact |
| Inflation, treasury/market statistics, tourism foreign-exchange earnings and material export statistics | Monetary, Markets & External Sector |
| Material fiscal indicators, sovereign external financing and broader systemic context | Macro & Systemic Context; advocacy and uncertain materiality require review |

A court-ordered payment does not count as payment infrastructure. “Rates” alone
does not turn a bank product announcement into a credit-rating event. Generic
promotional awards and sponsorships remain excluded. Category assignment does not
override evidence checks, duplicate/sent-history controls or editorial review.

## Validation

Regression coverage is in `tests/test_publisher_expansion.py` and the Island RSS
tests. It includes both publishers reaching the governed HTML report and release
being held when their coverage evidence is missing, historical publisher scope,
complete/partial/empty API pagination, malformed dates, Colombo midnight boundaries,
production limits, recorded extraction failures and editorial boundary cases.

Live checks on 29 October staged 13 EconomyNext and 8 EconomyNews articles from
28–29 October in an isolated validation folder, with no extraction failures and
complete API enumeration. A 310-word Island article was recovered from its first
business feed in 0.42 seconds. These checks establish the tested paths, not complete
coverage of the live daily edition. Results are in
`.tmp/publisher_validation_2026-10-29/summary.json`.
