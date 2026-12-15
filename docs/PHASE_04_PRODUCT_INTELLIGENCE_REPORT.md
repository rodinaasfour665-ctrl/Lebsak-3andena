# Phase 04 — Product discovery and visual feature intelligence

Implemented in the existing Streamlit application. The approved Phase 03 Home composition and assets are preserved. Twelve routes are registered, retaining legacy route keys so existing forecast, processing, inventory, research and analysis-history links continue to work. Phase 05 standalone similarity implementation has not begun.

## Implemented functionality

- Discover Products independently searches the 105,542-row aligned catalog, filters genuine category/color metadata, sorts by article ID/name/category, and returns 12 articles per page. No forecasting or image/text encoders are called by browsing. Product selection opens real metadata and available four-week observed-sales profiles on the same route.
- Add Product accepts native drag-and-drop uploads, validates images, previews the actual image, recognizes real categories and preserves confirmation/review requirements. Optional color, price and cost remain business metadata, outside the trained forecasting schema. Continue saves the uploaded product and opens the separate Visual Feature Intelligence route.
- Visual Feature Intelligence shows actual crops, image palette/proportions, GLCM texture measurements, LBP histograms, edge density, orientation histograms, brightness entropy and offset correlations. It supports edit, save, similarity-route access and the existing validated full-analysis workflow. SVM scores remain uncalibrated decision scores.
- A session-owned, fingerprint-checked 1,280-dimensional representation is reused by recognition, consistency and forecasting. Metadata edits retain image measurements; image edits invalidate recognition, confirmation, descriptors and the representation. Private representations are never globally cached. Standard API callers still use the original service signatures/default behavior.
- Local SQLite separates uploaded products, descriptor records, immutable analysis snapshots (including actual neighbors inside forecast envelopes), and inventory scenarios. Content-addressed original upload files remain separate from the read-only historical catalog. Products reopen with their inputs; analyses reopen without inference. Product Insights is a separate guarded summary; My Collection contains saved uploads, and My Analyses shows session and persistent snapshots.
- Inventory keeps the existing three strategies, default/experimental uncertainty, explicit opt-in and warnings. Actual completed scenarios can be saved against their analysis. Existing analysis/results guards and explicit job-claim lifecycle remain intact.

## Catalog audit and image limitations

The aligned catalog has **131 distinct category labels** and **50 color labels**; this differs from the classifier's 118 learned supported categories. Browse labels are not silently mapped to unsupported forecasting labels. Available fields include article ID, product name/type, color group, graphical appearance, department, description and introduction week. Only name/category search, category/color filters and ID/name/category sorting are exposed; no fabricated price, season, material or popularity filters exist.

No article photographs are packaged. The historical `has_image` field records research modality availability and does not prove a photograph is deployable. The only PNG in artifacts is a classification confusion matrix. Article cards and details therefore explicitly label missing photographs. The decorative header garment is an editorial Phase 03 asset, never an article photograph. Original image-source redistribution rights have not been established; no images were downloaded. Catalog details show observed sales where available, never a fabricated new forecast. Historical-item standalone queries are reserved for Phase 05 with mandatory self-exclusion; new-launch analysis of existing historical items is deliberately unavailable until its scientific handling is verified.

## Methods and scientific limits

Deterministic RGB K-Means uses at most 8,000 sampled pixels after aspect-preserving downscaling to 160 pixels. Up to five clusters produce swatches and sampled pixel proportions. Transparent pixels are excluded from palette clustering; opaque images are explicitly image-level palettes including the background. No garment segmentation guarantee is made.

Texture uses 16-level symmetric GLCMs averaged over four neighbor directions, contrast, homogeneity, an eight-neighbor 256-bin LBP histogram and a fixed normalized-gradient edge threshold. Pattern observations use eight orientation bins, quantized brightness entropy and correlations at offsets 4/8/16/32 pixels. Texture/pattern observations describe the resized image, including background, folds, lighting and silhouette boundaries. They do not identify fabric materials or establish semantic pattern accuracy. Constant regions correctly report repetition unavailable. Synthetic-image tests verify numerical behavior and reproducibility, not labeled fashion recognition accuracy.

These descriptors do not enter the unchanged **437 raw / 594 transformed** forecasting features. Original models, fusion, retrieval cutoff, weekly reconciliation and uncertainty/inventory math are preserved. Scientific production approval remains **FALSE**. Keyword validation still has complementary-garment/negation limitations. Experimental uncertainty and economic simulations retain their assumptions; historical sales need not be unconstrained demand.

## Storage and ownership

Default location: `workspace_data/workspace.sqlite3` with managed `workspace_data/uploads/<sha256>` image files. `LEBSAK_WORKSPACE_DIR` can select another local directory. Stable UUIDs identify products; immutable execution identifiers key analysis snapshots containing the scientific analysis ID and image fingerprint. Editing a product updates its current record, while completed analysis snapshots and referenced image files remain unchanged. One product can have multiple analyses. SQLite connections are short-lived; no private records are shared through a global cache. The public read-only catalog metadata alone is cached.

This is an **unauthenticated local workspace**: people accessing the same installation can see its persisted records. It is not an authenticated multi-tenant system. Local restart persistence is tested; Streamlit Cloud disk durability, backups, access control, retention and full deletion/edit-management workflows are not validated. Complete workspace management belongs to Phase 09. No external upload or deployment was performed. Browser verification creates actual locally uploaded reference-product records; automated AppTest storage is isolated in temporary workspaces.

## Verification and performance

Evidence: `docs/design_evidence/phase04/`. The recovered baseline passed 74 tests in 33.052 seconds. Initial changed-suite checks found two obsolete UI assertions (new optional color field and changed history wording); both were corrected while retaining their behavior checks. Final counts and command outcomes are recorded in `test_summary.json`, `verified_tests.log` and `focused_tests.log`. Restricted child-process runs were interrupted after stalling; the full suite was rerun with local host execution. Interrupted runs are not passes.

Actual browser tests use an isolated headless Chrome profile and native file-upload protocol. `browser_results.json` records catalog/details, actual upload, mixed-case category confirmation, visual route, local save, mobile overflow check, and full inference/results navigation. Screenshots include Discover, Product Details, Add Product, Visual Feature Intelligence (desktop/mobile), and the resulting Forecast page. Screenshots were visually inspected; fully rendered captures replaced early partial-render captures. The storyboard's warmth/editorial composition is implemented with native reliable controls; it is not claimed pixel-identical, and absent catalog photography necessarily limits its gallery appearance.

Fresh-process measurements: imports **1.525 s**, first catalog query **0.192 s**, filtered query **0.051 s**, reference-image descriptors **0.142 s**. Current working set **269.68 MiB**, peak **287.77 MiB** for that metadata/descriptors process. Neither torch nor transformers was loaded. These are not full-inference memory measurements; previously measured approximately 1.5 GiB full inference remains a Cloud risk. Timing includes the stated operation only, not browser startup or total test duration. Raw memory counters and exact timings are saved in `catalog_performance_audit.json`.

## Files and backups

Backup: `backups/phase04_before_product_intelligence/` (affected preexisting source, tests, documentation and memory). A machine-readable created/modified-file inventory is in `file_changes.json`. Original 44 artifact SHA-256 hashes are saved and regression-checked; approved Home HTML, its CSS/JS/assets and original design reference remain unchanged except shared navigation menu additions.

New modules: `src/catalog.py`, `src/visual_descriptors.py`, `src/workspace_store.py`, `application/persistence.py`; new views: Discover, Visual, Collection and Product Insights; shared non-Home styling: `frontend/css/product_studio.css`; tests: Phase 04 unit/integration, browser and audit scripts. Existing services/state/workflow/forms-facing Studio, navigation, history, explorer, inventory and common shell are integrated without a second inference pipeline. Previous UI tests reflect the new twelve-page, mandatory visual-analysis journey.

Official navigation documentation consulted for installed Streamlit 1.68: [st.navigation](https://docs.streamlit.io/develop/api-reference/navigation/st.navigation). The existing supported Components v2 event bridge is reused; native controls handle uploads and forms. No separate API server or new dependencies are required.

## Launch and next phase

From the project directory:

```powershell
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Phase 04 is the implemented discovery/upload/visual/storage foundation. Phase 05 is standalone and analysis-linked similarity, including temporal-context separation and historical self-exclusion. No cloud readiness or scientific production approval is claimed.


Final executed result: **83/83 passed in 34.265 seconds**, 9 Phase 04 tests including persistent analysis/scenario reopening and full recognition-to-forecast single-encoding verification. Reference demand **5.685413180477759**, four weekly values unchanged; raw/transformed **437/594**, safety/recommended stock **137/143**. Actual completed output is saved in `reference_prediction.json`. All seven browser checks passed. The optional storage-error message handling was widened after this run; it changes only how storage exceptions are displayed.
