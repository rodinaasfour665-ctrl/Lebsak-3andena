# Shared backend contract — Phase 01

Phase 02.5 adds src.weekly_metadata (correct active label/stable ID, accepting legacy values), src.experimental_distribution and src.inventory_simulation. Original artifacts and default formulas are unchanged. Public experimental simulations require explicit opt-in; read docs/PHASE_02_5_SCIENTIFIC_INTEGRATION_REPORT.md for contracts, risks and verification. The older label-mismatch discussion below describes the historical pre-correction state; runtime metadata is now normalized to Reconciled LightGBM.

The application interface is `src.services`. Importing it does not load Torch, pandas, Sentence-BERT, LightGBM or any trained model. FastAPI is an optional adapter; Streamlit calls Python directly. Existing `validated_inference.predict_validated_product` re-exports the same service. `app_inference.predict_new_product` remains a compatibility entrypoint for **low-level forecasting without confirmation/review gates** and must not be used by application hosts.

## Interfaces

| Interface in src.services | Contract |
| --- | --- |
| supported_categories() | Cached canonical configuration labels as a tuple |
| normalize_category(value) | Canonical label or CategoryError; no HTTP dependency |
| load_image(image_bytes_or_PIL) | RGB image; rejects invalid content, >10 MiB encoded uploads, >25 million pixels |
| validate_product_inputs(name, category, description, launch_date=None) | Validate text/date and return canonical category; does not rewrite name/description |
| recognize_product(image, top_k=3) | Real SVM suggestions and uncalibrated decision scores; confirmation required |
| check_product_consistency(image, name, category, description) | Real recognition plus original category keyword checks |
| predict_validated_product(image, name, category, description, launch_date, category_confirmed=False, review_acknowledged=False) | Gated actual forecast; SUCCESS, CONFIRMATION_REQUIRED or REVIEW_REQUIRED |
| historical_results(completed_analysis) | Detached copy of actual image/text/multimodal neighbors; no rerun |
| historical_metadata(article_ids) | On-demand parquet predicate read of matching IDs/name/category/description, no global request cache |
| inventory_results(completed_analysis) | Detached copy of unchanged policy recommendation; no rerun |

Arguments above named `name`/`category` in the table are named `product_name`/`product_type` in function signatures. Launch date is an ISO calendar date string or datetime.date. Service confirmation/review flags must be booleans, preventing truthy strings from bypassing gates. Nonempty unknown categories are rejected even before confirmation. Empty/whitespace/None category or false confirmation produces CONFIRMATION_REQUIRED with real recognition and no forecast. On confirmed requests missing name/description/invalid date is rejected. No eligible historical analogs produces an actionable input error.

UnknownCategoryError and AmbiguousCategoryError extend ValueError and carry original input and possible matches. The normalizer reads classification_config.json, uses NFKC/casefold, trims whitespace, and ignores unambiguous separator variants including Unicode dashes. It preserves exact canonical labels when normalized keys collide and rejects ambiguous alternate spellings. Text keyword aliases are separate; taxonomy matching never turns “evening dress”, “tee”, or “Jeans” into a guessed model category.

InputValidationError covers invalid confirmed text/date; InvalidImageError and ImageLimitError distinguish unsupported uploads and size limits. FastAPI maps category/input errors to 422, invalid image content to 400, and image limits to 413. Status gates remain normal 200 responses with forecast=null, preserving the existing endpoint contract. Health means the adapter is running, not that all artifacts are loaded.

## Single forecasting path

src/forecasting.py contains the original app_inference.py computations moved behind resource loading. It keeps the original raw feature construction, cutoff, normalized image/text PCA fusion, target inverse transform, weekly clipping/reconciliation, residual quantiles and policy factors. src/inventory.py extracts the same formula: ceil(total) + ceil(factor × max(upper-total,0)), with Conservative/Balanced/High Availability factors 0/0.5/1. No cap, retraining, approximate search or precision change was introduced.

src/inference_functions.py is labeled as notebook-era research code requiring injected globals and using a different PCA path. It remains for provenance and is not used by either host. New callers must not wire it into a second pipeline.

## Verified model input mapping

src/prediction_inputs.py verifies all 437 raw names/order against the fitted preprocessor and all 594 generated transformed names/order against the saved research transformed_feature_names.json. Every main/weekly model must expect the same count and either exactly those semantic names or the complete original generic Column_0…Column_593 list. Unexpected mappings fail; no fitted metadata is changed.

For dense transformed data, a DataFrame view uses the **actual persisted model names**, retaining every numeric value/position, and LightGBM predict validates those names. For sparse input, schema checks retain the original sparse matrix and the shared adapter invokes the model's native booster with the stored n_jobs setting. This avoids both sklearn's unnamed-sparse warning and pandas/LightGBM sparse-to-dense conversion. Exact raw-model prediction parity was verified for all five models, both dense and CSR input, on both captured inputs. This sparse adapter is for these regression artifacts, not a generic classifier wrapper.

The semantic-to-generic positional mapping is supported by the saved preprocessor feature order and complete generic order. Generic booster names themselves do not encode semantic provenance. Additional historical training replay would require the training feature matrices, which are not bundled here.

The old Phase 00 diagnostic still deliberately calls the unnamed model once to compare inputs, so its recheck warning list contains the old feature-name warning. Production paths use the new adapter and emit none. No warning filters were added to production code.

## Resource lifecycle and offline execution

src/runtime.py owns one process-wide reentrant lock. Cached-resource getters lock before their lru_cache lookup, preventing concurrent first calls from constructing duplicate objects. Full forecast/recognition/validation operations share the lock across API, direct Python and Streamlit. This serializes work within one process; separate server processes still load separate copies. Do not add worker processes without measuring memory.

Recognition loads only the cached image encoder and SVM; it does not load the text encoder or forecasting bundle. Forecasting loads cached PCA/preprocessor/regressors/profiles and read-only mmap embeddings when first needed; text encoding loads the cached local Sentence-BERT model. The validated forecast reuses one image embedding for classification and forecasting. Image and text encoder configuration/preprocessing and CPU outputs remain unchanged. Legacy bare encoder/recognition imports resolve to canonical src modules to prevent duplicate caches.

Image weights are loaded explicitly from the original local torchvision checkpoint with weights_only=True, then the same head is removed. Text loading uses the local directory with local_files_only=True. Offline environment flags are applied by the shared runtime, not just the HTTP adapter. Missing weights fail clearly; no download/save fallback exists. Integration loading and inference were tested with socket connections denied. Original artifact and HTML SHA-256 digests remain unchanged.

Catalog metadata uses filtered, selected-column reads rather than eager catalog caching. Historical embedding arrays keep their original float32 precision and mmap backing. Existing exact retrieval still advanced-indexes eligible embedding rows into temporary copies; peak inference memory therefore remains substantial. Chunked/approximate retrieval, dataset truncation and precision changes were not introduced.

## Uncertainty and known limitations

The original nominal 90% asymmetric residual interval is retained. Result `uncertainty` includes its source method, nominal level, formal_coverage_guarantee=false, inventory_economically_optimized=false, width-to-demand ratio and an explicit `interval_width_exceeds_point_estimate` diagnostic. That comparison is a UI warning heuristic, **not a calibrated per-product risk classifier**. No new probabilities or guaranteed coverage claims are made.

Stored uncertainty evaluation reports nominal-90% coverage 89.9934% on validation and 92.6787% on 7567 test products, with test average interval width 308.4117 units. Calibration reused validation also used for model selection; there is no formal guarantee or new-product/year-2026 coverage validation. These are read artifact metrics, not freshly re-evaluated historical predictions.

Stored inventory evaluation reports Balanced policy stockout rate 12.3166% and overstock rate 87.5380%. These policy tradeoffs do not establish cost optimality. Available stock, lead time, supplier constraints and costs are absent from the original formula; they must not be implied as optimized inputs. The reference 5.6854-unit estimate with safety stock 137 remains high uncertainty.

Keyword checking covers only the existing explicit aliases, not all 118 classes. A description such as “Dress styled with a jacket” triggers multiple-category review even when the jacket is complementary. Negation, styling context and semantics are not understood. Missing keywords produce an explicit note, not proof of consistency. Explicit review can override genuine category conflicts while retaining warnings and the confirmed correction.

The weekly configuration still contains the legacy `Reconciled Random Forest` label although the four actual artifacts are LGBMRegressor. The result now exposes both via model_provenance so a future UI need not mislabel them. Original metadata/artifacts remain untouched pending research provenance clarification.

## UI boundary and future navigation

app.py remains the legacy development screen, now using validated services, image limits, explicit confirmation/review controls, real suggestions and an uncertainty warning. It is not the final multipage application. No streamlit_app.py or new page layouts were implemented in Phase 01.

Phase 02 will keep uploaded bytes, inputs, recognition/confirmation, analysis ID and completed result in per-session Streamlit state. Call prediction only for a new validated submission; use result accessors for navigation, invalidate after edits, and guard result-dependent pages. Never place private inputs/results in model-resource caches. Preserve the eight separate screens, Runway Minimalism palette and animated Home documented in DESIGN_SYSTEM.md. The eventual startup command remains `python -m streamlit run streamlit_app.py`.

## Verification and reproduction

Use the existing environment:

```powershell
.\.venv\Scripts\python.exe tests\test_phase01_backend.py
$env:TRENDPILOT_AUDIT_OUTPUT = 'tests/phase01/phase00_recheck'
.\.venv\Scripts\python.exe tests\phase00_audit.py
.\.venv\Scripts\python.exe tests\phase01_performance.py
.\.venv\Scripts\python.exe -m pip check
```

The baseline capture script was run **before** production edits, records original per-model outputs/raw/transformed features and SHA-256 hashes, and refuses to overwrite baseline.json. Do not recapture it from the corrected code. tests/phase00 evidence remains intact; rechecks go to Phase 01's separate directory. Original 19/19 CSV test reports are preserved historical evidence; their runnable source was not available and they are not counted as freshly executed tests.

Optional API dependencies now have requirements-api.txt; installed packages were not changed. Linux dependency resolution, artifact delivery and Streamlit Cloud remain unvalidated. See performance_report.json for measured import/first-inference/warm-inference times and memory; first inference includes deferred loading, and process/OS caches affect comparisons.
