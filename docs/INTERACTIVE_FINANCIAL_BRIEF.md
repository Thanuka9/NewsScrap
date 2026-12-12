# Interactive Financial Brief

This reading view is generated from a final HTML edition, keeping every article's text, editorial section and source URLs. It does not modify the source edition, sent archive, release decision, QA files or template locks.

The filters work in an HTML attachment opened in a browser. Email-body rendering remains the original static brief because email clients generally disable JavaScript.

Run from the News Scrap folder:

```powershell
py -3 scripts/build_interactive_brief.py --report "data/processed/reports/2026-11-09/window_1d/Daily Financial Sector News Brief 2026-11-09.html" --output "data/processed/reports/2026-11-09/window_1d/Daily Financial Sector News Brief 2026-11-09 Interactive.html"
```

`interactive_brief.html` must sit beside the builder. BeautifulSoup is already declared in the project requirements.

Bank filters use explicit names/abbreviations in the displayed article text. They do not claim entity resolution, exposure mapping or coverage of all banks. Only banks mentioned in an edition appear as choices. Stories without a detected named bank remain available under All banks and No named bank detected.

The generated `.validation.json` records story counts and the source hash. Presentation verification separately confirms article-text equality, URL equality, filters, mobile layout and preservation of source files.

Latest confirmed sent source inspected: 6 November 2026 (26 consolidated developments). Latest generated final source inspected: 9 November 2026 (44 developments; manifest QA_PASS_NOT_DELIVERED). This presentation change does not independently revalidate editorial or financial accuracy.
