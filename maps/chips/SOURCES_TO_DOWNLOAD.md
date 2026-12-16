# Sources to download

Save each file in `sources/pdf/` with the exact name shown, then re-run
`python3 scripts/build.py`. The script records a SHA-256 hash of each PDF in
`sources/manifest.json`, pinning the exact version that backs the map.

**2** of 64 missing.

- [ ] `fortune-2024-big-fund-iii.pdf` — China is doubling down on its 'Big Fund' to develop semiconductors despite US controls (Fortune (Bloomberg), 2024-05-28)
  - Open the page and Print → Save as PDF: https://fortune.com/asia/2024/05/28/more-confident-china-doubling-down-big-fund-iii-semiconductors-development-us-controls/
  - Note: Replaces the Reuters/AOL link, which returns 404. Expected to state: led by the Ministry of Finance; the fund has backed SMIC.
- [ ] `csis-2025-deepseek-deep-dive.pdf` — DeepSeek: A Deep Dive (testimony) (CSIS, 2025-04)
  - Open the page and Print → Save as PDF: https://www.csis.org/analysis/deepseek-deep-dive
  - Note: The House testimony PDF link returns 404; print the CSIS page to PDF instead.

Also, 11 sources of the shared glossary have no PDF yet. They are listed in
`learn/sources.json`; save their PDFs in `learn/sources/pdf/` so every map can verify their quotes.
