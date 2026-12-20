# Dataset 10 catalog observation — December 20, 2026

The bounded read-only normal-browser pass observed **zero-based listing pages 61–70**, following each actual Next link. All ten loaded with fifty file links each: **500 distinct PDF URLs**. All are new relative to the frozen November catalog, with no overlap with the 250 published source URLs. No document size, page count, content, availability or uniqueness is inferred from filenames.

The separate checkpoint `data/catalog/2026-12-20-dataset-10-pages-61-70/` contains ten browser-link DOM projections, `files.csv` and `catalog-pass.json`. Projections record source URL/title, browser observation timestamp, exact href/label pairs and observed Next URL. All ordered names/hrefs were checked against retained browser observations before saving. Snapshot hashes pin these projections; they are not raw HTML or HTTP-response captures. Previously authorized age verification used the normal page control. No PDF links were opened or file GET/HEAD/download/ingestion performed.

The original November catalog and earlier dataset 9 pass remain unchanged. Their union with this pass now contains **25,447 observed dataset/URL pairs: 24,979 PDFs and 468 other formats**, leaving **24,729 observed PDF pairs outside the viewer**. Prior-pass manifest/CSV hashes are pinned. This is an expanded pool observed at different times, not a verified current total, full-release completeness or unique-content count. Old listing pages were not refreshed.

Dataset 10's next unobserved page is **71**. Its Next link was observed on page 70; page 71 was not visited because the ten-page cap was reached. Dataset 9 also resumes at71, while dataset 11 remains at61. No terminal/last-page claim.

Validation checks snapshot/CSV hashes, ordered links, HTTPS source scope, sequential pagination, formats/counts, historical/published overlap, prior-pass pins and union totals. `scripts/check-catalog-pass.py` also still validates the prior dataset 9 checkpoint. Public bundle SHA-256 remains `e2dbfb974482fbde5d53aeceae0d2640e3de6fd347f524a6cae1d62d4604444e`; the viewer is unchanged at **250 PDFs / 3,272 pages; 106 dated / 84 uncertain / 60 unreviewed**. Metadata-only GitHub save; no Pages rebuild, new R2 source snapshot or original-file changes.

Next: equivalent bounded read-only dataset 11 listing pass, starting at page61. Review combined fresh observations and all acquisition exclusions before choosing further downloads.
