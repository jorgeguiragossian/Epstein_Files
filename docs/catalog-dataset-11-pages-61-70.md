# Dataset 11 catalog observation — December 20, 2026

The bounded read-only normal-browser pass observed **zero-based listing pages 61–70**, following actual Next links. All ten pages loaded with fifty file links each: **500 distinct PDF URLs**, all new relative to the frozen November catalog and none among the 250 published source URLs. Filename ordering does not establish size, topic, dates, content equivalence or availability of the files themselves.

The separate checkpoint `data/catalog/2026-12-20-dataset-11-pages-61-70/` contains ten browser-link DOM projections, `files.csv` and `catalog-pass.json`. Each projection records source page/title, file-observation timestamp, exact href/label pairs and observed Next URL. Ordered filenames and hrefs were compared against retained browser observations for all ten pages. On page70 the Next link was checked again after the initial DOM read omitted it; file links were unchanged. The observed Next target is page71, which was not visited. No last-page or pagination-completeness inference.

Projections and hashes pin the saved link representation, not raw HTML, HTTP responses or successful downloads. Previously authorized age verification used the normal page control. No PDF links were opened and no file GET/HEAD/download/ingestion occurred. The ten-page cap was respected.

The November catalog and earlier dataset9/10passes remain immutable. Their manifests/CSV hashes are pinned in this pass. The union now contains **25,947 observed dataset/URL pairs: 25,479 PDFs and 468 other formats**, leaving **25,229 observed PDF pairs outside the viewer**. These are historical/new observations at different times, not a current complete release or unique-content count. All three datasets9/10/11next resume at zero-based page71; pages0–60 were not refreshed.

Validation checks snapshot/CSV hashes, exact ordered links, HTTPS source scope, sequential Next targets, formats/counts, historical/published overlap, prior-pass pins and cumulative totals. All three passes validate. Public bundle hash remains `e2dbfb974482fbde5d53aeceae0d2640e3de6fd347f524a6cae1d62d4604444e`; live remains **250 PDFs / 3,272 pages;106dated /84uncertain /60unreviewed**. Metadata-only GitHub save; no Pages rebuild, new R2 source snapshot or changes to originals/Downloads.

## Three-pass checkpoint

| Dataset | Newly observed pages | New PDF URLs | New other formats | Next unobserved page |
|---|---|---:|---|---:|
| 9 | 61–70 | 499 | 1 M4A | 71 |
| 10 | 61–70 | 500 | none | 71 |
| 11 | 61–70 | 500 | none | 71 |

The thirty-page checkpoint adds **1,500 distinct observed URLs:1,499PDFs and1M4A**. It improves catalog provenance without increasing the local source-PDF cache or published corpus. No observed URL was silently converted into an acquired or reviewed document.

Next: review the three fresh pools and freeze a bounded next acquisition selection, excluding all250published sources. A fifteen-PDF plan (five per newly observed dataset) can retain five-file waves and existing byte/cache/time limits. Choose deterministic observed positions with source-page provenance; no guessed URLs or predictions of file size/topic. Keep the M4A in the separate format-specific backlog. Availability remains a normal-browser acquisition check, and all source/quality/correspondence/date review remains required before publication.
