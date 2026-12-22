# SiteSense AI — Website Quality Evaluator

A runnable portfolio MVP that crawls a small sample of public pages and produces an evidence-based audit for SEO, accessibility signals, content, and UX signals.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Open the local URL shown by Streamlit (usually http://localhost:8501).

## Tests
```bash
pytest
```

## What it checks
- SEO: page title, title length, meta description, H1 structure, canonical tag.
- Accessibility heuristics: missing image alt attributes and potentially unlabeled form controls.
- UX signals: viewport declaration and links with no accessible text.
- Content: very low visible word count.
- Reports: prioritized findings with page URL, evidence, recommendation; JSON and CSV export.

## Scoring
Each category starts at 100 and receives deterministic deductions for detected issues. The overall score is the unweighted mean of category scores. The score is a diagnostic heuristic, not a ranking prediction or compliance certification.

## Current limitations
This first release is a deterministic baseline, not yet a generative-AI evaluator. It does not run Lighthouse, measure Core Web Vitals, render JavaScript-heavy pages, or perform a full WCAG audit. The roadmap is to add Playwright, Lighthouse, axe-core, and screenshot-based AI UX review with evidence.

Only audit sites you own or have permission to test. Respect robots.txt, terms, rate limits, and applicable law. The crawler blocks local/private destinations as a basic SSRF safeguard; production use requires stronger isolation and DNS-rebinding protection.

## Roadmap
- [ ] Playwright rendering
- [ ] Lighthouse and Core Web Vitals
- [ ] axe-core accessibility checks
- [ ] AI screenshot-based UX review with evidence
- [ ] Sitemap support and PDF reports

## License
MIT
