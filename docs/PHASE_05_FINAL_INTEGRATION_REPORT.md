# Phase 05 — Final Historical Image Integration and Dynamic Similar Products

The historical package is integrated locally into the existing application. Discover is active again. Standalone image, free-text and multimodal retrieval are implemented without demand forecasting. A separate forecast-evidence context displays the exact saved neighbors for the active or reopened analysis. Completed Phases 03, 04 and 06–09 remain in place; Phase 10 has not begun.

## Independently verified image package

Source: `updates/Lebsak_Historical_Thumbnails.zip` (454,966,083 bytes).

- SHA-256: `eb50038b9d359cd2e6369de8ab155557dd99cadf68c2e7820f89635e2080ccb4`, exactly matching the supplied expected digest.
- 105,105 ZIP entries read with CRC verification; safe relative paths, no duplicate case-insensitive destinations, symlinks or file/directory conflicts.
- Manifest article IDs match all **105,542** aligned catalog identities exactly. IDs are retained as ten-character strings; integers/short IDs are not silently padded.
- **105,100** available thumbnails verified against manifest file size, SHA-256, WebP format and dimensions (maximum 320 pixels). **442** original missing photographs are identified explicitly. Coverage: **99.58120937636201%**.
- Thumbnail bytes: **420,756,360** (401.264534 MiB). The supplied config records quality 78 and aspect-ratio preservation; quality was not reverse-engineered from pixels.
- Extracted once to `assets/historical_catalog/`, preserving `catalog_images/` and all five metadata files. A staging directory was renamed into place after validation, without making a second thumbnail collection. The archive remains the original supplied ZIP.
- The embedded report's `archive_verified: false` value was preserved verbatim. Independent downloaded-archive verification is recorded separately in `archive_verification.json`; the export report was neither changed nor treated as verification proof.

Initial verification/extraction took **328.555 seconds**. An independent subsequent filesystem test resolved and rehashed every available photograph and verified every missing entry; its actual measurements are in `all_thumbnail_test.json`. The archive source and extracted package are excluded in `.gitignore`. **Redistribution rights remain unverified: local integration only, no commit, push, external upload or full-resolution dataset download.**

## Discover and historical details

Discover uses the genuine 105,542-product catalog, with literal name/category search, actual category and color filters, supported article-ID/name/category sorting, Available Images Only, and pagination (12 visible articles per page). It loads no AI encoders or forecasting resources. Missing photographs have compact explicit placeholders; no prices, popularity, materials or market trends are invented.

Article details show the matched photograph, real name, category, color, graphical appearance, description, article ID and recorded introduction week. Available four-week observed-sales profiles are plotted as an interactive weekly chart. Missing profiles remain unavailable rather than showing zero or an invented forecast. Find Similar Products opens unrestricted standalone retrieval with the historical article excluded. Existing historical articles are not passed off as unseen cold-start forecast products.

The warm ivory/blush surfaces, editorial serif headings, olive controls and responsive photograph cards extend the approved design. The Home HTML composition and garment assets were not modified. Native accessible controls are retained; decorative card transitions honor reduced-motion preferences.

## Three standalone retrieval modes

**Visual:** an uploaded photograph, current product, saved user product or historical article can be the query. Uploaded/current product images use the existing local EfficientNet-B0 and reusable session-owned 1,280-dimensional vectors. Historical queries use their original aligned vectors, never a re-encoded low-resolution thumbnail. Descriptions and category confirmation are not prerequisites for standalone visual retrieval.

**Text:** a free semantic description is cleaned by the existing text-cleaning rules and encoded directly with the same local Sentence-BERT encoder. It does not require an image and does not inject the structured product/category forecasting template. Historical queries may explicitly use their original aligned catalog-text representation instead.

**Multimodal:** requires both query modalities and averages available raw image/text cosine scores, respecting original modality masks and aligned row indices. This is the existing compatible retrieval methodology, distinct from the PCA fusion used as regression features. A candidate with no image representation can therefore be scored from text only; cards explicitly identify this fallback. Available Images Only can exclude those missing photographs from standalone searches.

All modes use shared read-only memory maps and bounded vector-scoring blocks. Category/color/image-availability filters apply to the standalone candidate population before top matches are selected. Results are paginated; only the visible photographs are encoded into the page. Cosine scores are not probabilities or calibrated confidence.

New standalone equal-score ties use ascending aligned catalog position for deterministic ordering. The historical test fixture has identical text vectors across some color variants; the original `argpartition` arbitrary tie order is not a scientific distinction. Numeric text scores and non-tied ranking parity are verified; image and multimodal rankings matched the original retrieval function for the checked historical query. **This new standalone tie policy is never applied to saved forecast neighbors.**

## Exact forecast evidence and session isolation

The two contexts are explicit: **Explore Similar Products** and **Evidence Used in Your Forecast**. Forecast evidence reads `forecast_result.similar_products` from the current completed analysis. It never reruns unrestricted retrieval, alters temporal eligibility or maturity rules, sorts the saved scores, substitutes new candidates, or reruns forecasting. The original method-specific order is retained and shown with saved ranks. Gallery DOM and mobile ordering are row-major.

Opening evidence from Results/Insights or a saved analysis selects the evidence context. Discover selects the standalone context. A newly completed Product B analysis reads B's saved neighbors; reopening A restores A's exact snapshot. Two actual matching-product analyses with distinct text inputs were tested, including different text-neighbor evidence and reopening under a guard that forbids forecasting or standalone retrieval.

Standalone inputs, vectors, fingerprints and results are private to each Workspace's `SearchState`. Image changes invalidate the image vector; text changes invalidate the text vector; changed queries/filters hide mismatched results until a new search. Compatible vectors are reused across modes. Private query results are not globally cached. Historical catalog searches never populate My Collection. SQLite product, analysis and scenario data are preserved; the integration requires no schema migration.

## Shared image resolution and resource management

`src/historical_images.py` is the single exact-ID resolver, backed by a bounded immutable public-manifest cache. Paths are contained inside the package root, checked for local availability and never guessed. The existing legacy small-manifest test contract remains supported. `components/historical_image.py` uses a bounded public-thumbnail cache (128 entries), actual image bytes, `loading="lazy"` and asynchronous decoding. No full catalog of photographs is sent to the browser.

Discover, details, standalone matches, recorded forecast evidence, the Forecast Results historical-photo disclosure, Product Insights and reopened evidence use this resolver. Personal Collection/Analyses continue to use their own managed upload files.

`src/retrieval_resources.py` supplies one shared read-only mmap pair to standalone search and the existing forecast-resource bundle. Standalone retrieval does not initialize the regression preprocessor, PCA transforms, main/weekly regressors or uncertainty/inventory models. Discover does not initialize encoders. No original artifact was rewritten, no precision changed, no approximate retrieval introduced, and no dependency installed.

## Actual performance

Fresh Python process with an OS filesystem cache already warmed by integrity tests:

| Operation | Measured time |
|---|---:|
| Imports | 0.689 s |
| First gallery query, including manifest | 1.027 s |
| Resolve 12 visible photograph paths | 0.0117 s |
| Filtered gallery query | 0.154 s |
| Historical visual retrieval | 0.150 s |
| Historical text retrieval | 0.064 s |
| Historical multimodal retrieval | 0.082 s |
| First image resource loading + encoding | 4.225 s |
| First text resource loading + encoding | 6.100 s |
| Uploaded-query multimodal search, vectors ready | 0.070 s |

The first visible gallery page references 12 photographs totaling **34,670 bytes**. Historical browsing/retrieval loaded neither torch nor transformers; forecast-resource cache misses remained **zero**, including after uploaded image/text searches. Peak working set after touching both historical maps was approximately **885.8 MiB**; after both encoders it reached approximately **1,371.9 MiB**. These are actual Windows process measurements, not a Cloud memory guarantee. Exact counters, cache assumptions and operation boundaries are in `performance_report.json`.

## Executed verification and browser evidence

The recovered **98/98 baseline passed in 37.942 seconds**. The same existing regressions passed after integration in **45.841 seconds**, including original forecast/weekly-feature parity, inventory reference, all 44 original artifact hashes and previous workspace/state behavior.

Focused coverage adds downloaded archive integrity, unsafe/duplicate paths, every available thumbnail's path/size/hash, missing IDs, leading zeros, image-only/text-only/multimodal search, original scoring, modality masks, historical self-exclusion, vector reuse, query isolation, shared mmap identity, no-model browsing, and actual Product A/B/reopened evidence isolation. The final combined-suite count and duration are generated from actual execution in `test_summary.json` and `final_test_suite.log`.

Initial focused checks exposed three issues: a fixture description mentioning a complementary skirt correctly triggered the preserved consistency safeguard; Windows `ZipInfo` can normalize raw backslashes before exposing `filename`; and identical text vectors have arbitrary legacy tie order. The fixture was made unambiguously matching, raw original archive names are now also checked, and standalone tie behavior was explicitly defined/tested. Forecast consistency rules and saved rankings were not weakened. Browser selector/scroll races were corrected in the test harness without adding artificial application delays.

Actual isolated Chrome checks exercise native query uploads, historical self-exclusion, free text without an image, multimodal search, saved analysis reopening and Product Insights photographs. Desktop and 390px mobile screenshots exist for Discover, details, visual/text/multimodal matches, forecast-linked matches, updated Insights and reopened evidence. Additional captures show mobile photograph galleries and an actual historical observed-sales chart. Screenshots were visually inspected; Python/AppTest results are not used as proof of browser rendering.

## Files, checkpoints and remaining boundaries

Backup: `backups/phase05_before_integration/` (affected source, docs/memory and a consistent SQLite snapshot; the thumbnail collection was not duplicated). Source/evidence changes are listed in `file_changes.json` under `docs/design_evidence/phase05/`.

New core modules: `src/similarity.py`, `src/retrieval_resources.py`, `application/similarity_state.py`, `application/similarity_workflow.py`, `components/product_cards.py`, and `frontend/css/catalog.css`. Existing resolver/image component, catalog, shared service facade, forecast resource acquisition, Workspace state, navigation, Discover/Explorer and Results photograph disclosure are integrated with the established architecture. Tests and reports are stored alongside existing phase evidence.

Remaining limitations: 442 original photographs unavailable; some articles have no mature four-week sales profile; standalone modality-fallback scores are not calibrated across availability patterns; old forecast uncertainty and experimental risk limitations remain; redistribution rights, authenticated multi-user isolation, Cloud disk provisioning and Cloud memory are unverified. Scientific production approval remains **FALSE**. The empirical reference interval `[0, 19]` and economic order `3` under the original business scenario remain regression-tested, not hardcoded into the UI.

The package is local-only. No GitHub commit/push, deployment or external upload was performed. **Phase 05 is the completion boundary; stop before Phase 10.**

Launch from the existing project:

```powershell
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```


Final actual result: **108/108 tests passed in 223.340 seconds**. All browser checks passed, all 44 artifacts match and every existing workspace table matches the pre-integration SQLite backup.

The additional fresh-inference export helper initially compared the supplied weekly decimal literals bit-for-bit. One supplied decimal differs from the established baseline by 2.220446049250313e-16. The helper now verifies exact weekly equality to the pre-integration actual baseline, and separately verifies the supplied decimals within 1e-12. Exact baseline parity passed; no model output was changed. The initial helper failure log is retained as reference_initial_literal_check.log.
