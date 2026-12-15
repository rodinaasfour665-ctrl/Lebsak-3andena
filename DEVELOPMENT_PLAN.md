# TrendPilot development roadmap

Phase 03 now implements the explicitly approved Lebsak 3andena layered homepage, local transparent reconstructed assets, independent float/parallax/fabric motion, real navigation/thumbnail interactions, below-hero editorial content and five-width browser verification. Consult docs/PHASE_03_GUI_IMPLEMENTATION_REPORT.md and the current checkpoint for final test status and asset-fidelity limitations. Do not proceed to Phase 04 without its scoped request. Earlier phase descriptions below are historical/planned context.

Phases 00, 01 and 02 completed 2026-12-13. Phase 03 and later remain planned. Preserve the validated baseline and follow AGENTS.md. All phases inspect relevant code, implement within scope, run meaningful checks, compare baseline behavior, list changed files, record unresolved issues and update PROJECT_STATUS.md.

## Phase 02.5 — Explicitly authorized scientific integration

Implemented the verified scientific package as an opt-in experimental distribution and three-strategy inventory simulator. Corrected active weekly metadata without editing the original artifact configuration; preserved legacy labels as accepted inputs. Kept original forecasting/default uncertainty/inventory behavior. Verification, backups, scientific failures and completion checkpoint are documented in docs/PHASE_02_5_SCIENTIFIC_INTEGRATION_REPORT.md and .project_memory/. Production approval remains FALSE. Phase 03 must await its dedicated creative prompt.

## Phase 01 — Shared inference correctness and resource lifecycle

Completed: shared canonical normalization, framework-independent gated service, lazy serialized resource caches, explicit local-only encoders, one image encoding per validated forecast, artifact-verified dense/sparse model inputs, unchanged policy arithmetic and UI uncertainty metadata. Real-model regression tests and Phase 00 recheck pass; see PROJECT_STATUS.md and tests/phase01/. Keyword semantics, legacy weekly metadata mismatch, retrieval copies and Linux/cloud validation remain documented limits. No full GUI was implemented.

Extract API normalization into a framework-independent module with typed unknown/ambiguous errors and API adapters. Apply it to shared validated inference and both hosts. Test Dress casing/whitespace and T-shirt separator variants, unknown inputs, synthetic ambiguity, exact canonical preservation, real conflicts and review override. Keep keyword aliases distinct from canonical matching.

Create one lazy process-wide resource bundle and shared inference lock; reuse cached encoders, classifier, PCA, preprocessor and regressors. Explicitly fail when local weights are missing; prevent network fallback. Keep native business logic callable without FastAPI. Preserve offline reference output and temporal alignment. Resolve LightGBM ndarray warning using verified persisted model feature names/order; test numerical parity, not warning suppression. Audit asserts used for production validation. Retire or clearly isolate the unbound-global legacy src/inference_functions.py implementation without deleting original artifacts.

Exit: same reference demand/weeks/interval/stock, consistent validation across hosts, no duplicate model loads, meaningful feature-schema tests and no concealed warning.

## Phase 02 — Navigation, state and design foundations

Completed: streamlit_app.py, eight views/ pages, supported navigation, centralized typed session state, fingerprinted/claimed jobs, real upload/recognition/validation/forecast flow, separate guarded results, Explorer/Inventory/Research/History foundations, actual v2 JS→Python action, reusable Runway Minimalism CSS and retained legacy app. Verified with automated state/AppTest tests, existing backend regression tests and a real headless-browser workflow with screenshots. See APPLICATION_ARCHITECTURE.md and tests/phase02/. Advanced visuals, charts, scenarios, research visualization and durable reports remain future work.

Implemented streamlit_app.py as entrypoint, views/ and reusable components/, frontend/css and frontend/js structure in DESIGN_SYSTEM.md. Used installed Streamlit 1.68.0 APIs and official docs. Eight registered separate pages are Home, Product Analysis Studio, AI Processing, Forecast Results, Historical Product Explorer, Inventory Planning, AI Research Center, Prediction History.

Use session-local input/image bytes, recognition, category confirmation, validation, analysis ID, immutable result and input fingerprint. Guard result pages; edits mark results outdated; new analysis resets all dependent state. Cache only shared resources. Test refresh/lost-session recovery, independent sessions, invalid direct navigation and no inference on result-page navigation.

## Phase 03 — Animated Home and Product Analysis Studio

Implement Runway Minimalism tokens and editorial navigation. Adapt original card motion without overwriting HTML. Resolve asset licenses, missing local fonts and hero images. Build real image upload/preview, top-three SVM scores labeled as uncalibrated, category confirmation, text/date inputs and actionable consistency review. Enforce upload size/pixel limits in the shared service. Home action navigates to Studio, not scrolling. Test keyboard, small screens, reduced motion and input preservation.

## Phase 04 — Processing and Forecast Results

Phase 02 already supplies functional processing/recovery and separate real forecast results. This phase enhances the visual processing experience, charts, comparisons and exports while preserving the state/job architecture and actual computation.

Validate first; navigate to processing only for valid inputs. Run shared real inference once under bounded concurrency. Use accurate indeterminate status unless real stage callbacks are added. Failures preserve input and permit retry. On completion navigate automatically to results. Show actual image, details, units, four-week estimate, reconciled weekly chart, nominal residual interval and prominent high-uncertainty explanation. Add report export without external transfer. Exit: real end-to-end flow and reference test, error/retry and stale-result tests.

## Phase 05 — Historical Product Explorer

Provide separate image/text/multimodal views backed by actual neighbors; join selected catalog metadata by string article ID without losing leading zeros. Load only needed parquet columns/rows. Never invent images or historical demand. Explain current multimodal retrieval is equal averaging of available raw image/text cosine similarities, while model fusion uses PCA-normalized concatenation. Preserve cutoff/filtering and rankings if retrieval is optimized in blocks. Test metadata joins, missing thumbnails and ranking parity.

## Phase 06 — Inventory Planning

Show unchanged existing policy: ceil(total) plus ceil(policy_factor × max(upper-total,0)), with factors 0/0.5/1. Add clearly labeled available-stock arithmetic/scenarios only where supported; preserve original recommendation. No claimed cost/lead-time/service optimization. Explain nominal interval, high uncertainty and unsupported economic assumptions. Test policy arithmetic, nonnegative inputs and navigation preserving forecast.

## Phase 07 — AI Research Center

Build a file-backed registry for actual CV/NLP config evaluations, fusion/PCA, retrieval, temporal leakage/coverage, SVM report/confusion matrix, regression comparisons, importance, ablation, weekly metrics, uncertainty and inventory. Differentiate recorded research from freshly executed tests; show unavailable evaluations honestly. Note NLP's eight-query evaluation sample and classifier class imbalance. Avoid loading entire catalogs/prediction tables to render summaries.

## Phase 08 — History and reports

Session-isolated history first. Add explicit opt-in local persistence with schema version and data-retention controls only within scope. Cloud local disk is not promised durable or private across users; durable storage requires an authorized external design. Export actual analysis IDs, inputs, model/config provenance, results, uncertainty and assumptions. Test privacy boundaries, empty states, reload behavior and export content.

## Phase 09 — CPU performance, Linux packaging and deployment validation

Measure cold/warm startup, peak RSS/commit, mapped data residency and simultaneous sessions. Replace advanced-index embedding copies with bounded retrieval blocks only after numerical/ranking parity tests. Establish tested worker/thread limits. Split runtime and optional API dependencies; preserve model-compatible versions and test Linux CPU wheels/Python 3.13, OpenMP/libgomp needs and a clean installer build. Exclude .venv, caches, uploads and secrets from source control.

Choose a minimal inference artifact manifest; retain source originals. Two embedding files exceed GitHub's normal 100 MiB file limit. Compare authorized Git LFS/release/object storage options and hosting/download limits. External delivery would transfer the existing artifacts, not obtain replacement weights. Implement checksum-verified atomic provisioning, safe extraction, disk-space checks and fail-fast missing artifacts only after storage authorization. No upload in Phase 00.

Deploy only after Linux dependency resolution, artifact availability, measured memory headroom, cold-start/concurrency tests, session privacy and startup command pass. Then verify on Streamlit Community Cloud. Current local peak working set is about 1.54 GiB; Cloud resource availability is variable. Do not claim readiness based on compressed disk size or Windows execution alone.

## Final acceptance journey

Open Home → Start Analysis → separate Studio → upload real photo → real top-three recognition → confirm inputs/category → Generate Forecast → separate processing → actual inference → automatic Results. Explore Similar Products and Inventory without rerunning inference; return with inputs preserved; edit invalidates results; start new clears stale results. Test genuine conflicts, unsupported categories, upload errors, retry, direct-page guards, independent sessions, exports, reduced motion and mobile layouts. Record actual outcomes and remaining deployment limitations.


# Active master plan — Phase 04

03: Approved animated Home preserved, complete with documented asset reconstruction limits.
04: Discover / Details / Add Product / Visual Feature Intelligence / local storage (active).
05: Standalone and analysis-linked Similar Products; self-exclusion for historical queries; distinguish unrestricted standalone results from temporal forecast evidence; keep saved neighbors immutable.
06: Product Analysis processing and Forecast Results refinements.
07: Inventory Decision Studio refinements, preserve all three strategies and opt-in.
08: Product Insights and separate Research & Insights.
09: Complete My Collection, My Analyses and workspace management.
10: Motion, UX, responsive polish.
11: Full system testing.
12: Deployment (not authorized here; Cloud resource constraints unresolved).

Twelve registered pages. Current journey Add Product → Visual Feature Intelligence → Product Analysis → Forecast Results → Inventory → Product Insights → Similar Products. Existing results remain directly accessible with guards. Scientific production approval FALSE.


# Accelerated authorized execution order

Completed: 00, 01, 02, 02.5, 03, 04. Phase 05 postponed pending exact article-ID thumbnail package; preserve all existing implementations.

Active: Phase 06 → Phase 07 → Phase 08 → Phase 09 → Resume Phase 05 → Phase 10 → Phase 11 → Phase 12.

06: instrument actual inference stages, premium Forecast Results, actual charts and uncertainty.
07: coordinated Inventory Studio, existing three strategies, explicit experimental opt-in, saved scenarios.
08: separate product-specific Insights and evidence-based Research.
09: personal Collection and immutable Analyses archive, additive SQLite migration, safe confirmed deletion retaining analyses.

Do not begin 10–12. Preserve approved Home, all 44 artifacts, original feature schema and scientific safeguards. Discover Coming Soon until photos are supplied; preserve its catalog implementation. Scientific production approval FALSE.


# Phases 06–09 completed

Approved Home composition/assets preserved. Actual-stage Product Intelligence and interactive Forecast Results; three-strategy live Inventory Studio; separate Product Insights and sourced Research; Collection and immutable Analyses archive implemented. Discover temporarily Coming Soon; its implementation and all saved similarity evidence remain intact.

Final complete suite: 98/98 passed, 38.851 seconds. All 44 original artifact hashes match. Real browser evidence exists for every phase, including mobile, all inventory modes, local create/edit/confirmed removal, and actual application-process restart/reopened forecast without Processing. Reports docs/PHASE_06_FORECAST_EXPERIENCE_REPORT.md, PHASE_07_INVENTORY_STUDIO_REPORT.md, PHASE_08_INSIGHTS_REPORT.md and PHASE_09_WORKSPACE_REPORT.md. Consolidated evidence docs/design_evidence/phase09/consolidated_test_summary.json.

Storage schema v2 is additive. Existing creation dates remain unknown; new products receive creation timestamps. Removal is confirmed soft deletion, retaining analysis/scenario/image history. Reopening/resaving old analyses must not roll back current product edits. Storage remains local, unauthenticated and shared by the installation. Scientific production approval FALSE, 2/6 retrospective checks, no external validation or Cloud verification. Historical thumbnail package still absent. No retraining, dependency installation or external upload.

Backup backups/accelerated_06_09_before_changes/. Launch .venv\Scripts\python.exe -m streamlit run streamlit_app.py. Local verification server stopped after browser testing; use this command to launch.

Next authorized task: Resume Phase 05 and integrate the Kaggle historical thumbnail package into Discover Products and Similar Products.

Do not begin Phase 10, 11 or 12. Phase 05 integration requires the actual optimized article-ID thumbnail package; do not download or guess photographs. Continue from this checkpoint without repeating completed phases.


# Master plan — completed through Phase 09

Completed: Phase 00 audit; 01 backend; 02 architecture; 02.5 scientific integration; 03 approved Home; 04 product/visual intelligence; 06 forecast; 07 inventory; 08 product/research insights; 09 collection/archive; then resumed 05 historical photos and independent/linked Similar Products.

Phase 05 is now complete. Discover is active; the exact-ID thumbnail package is integrated locally and kept out of Git. Saved forecast evidence remains distinct from unrestricted standalone retrieval. Do not re-extract or duplicate the image collection. Scientific production approval FALSE.

Next planned: 10 motion/UX/responsiveness polish → 11 full system acceptance → 12 deployment. These phases were not started and require new authorization. Image redistribution rights and Linux/Cloud provisioning/memory remain unresolved.

# Phase 05 completed — historical image integration

Phases 00–09 (including 02.5) preserved/completed. ZIP SHA-256 exactly verified; 105105 CRC entries, all 105542 catalog IDs, 105100 thumbnail paths/sizes/hashes/WebP headers verified; 442 originals missing. Single extracted collection assets/historical_catalog/, no duplicate staging copy. Coverage 99.58120937636201%. Local-only; redistribution rights unverified. Export report archive_verified=false preserved; independent verification docs/design_evidence/phase05/archive_verification.json.

Discover/details active with actual photos and observed-sales charts. Standalone image-only/free-text/multimodal retrieval works without forecasting, with shared mmaps and session-private queries. Equal-score standalone ties use aligned catalog order. Separate exact saved forecast evidence preserves temporal/maturity restrictions, neighbor order and scores; product A/B and reopened snapshots verified. Shared image resolver used throughout historical views, Results and Insights. Home and existing SQLite rows preserved.

Final 108/108 tests passed in 223.340s. Actual desktop/mobile browser screenshots inspected, all checks passed. All 44 original artifact hashes match. Fresh reference forecast 5.685413180477759, weekly values, 437/594 features, experimental [0,19] and economic order3 under original scenario verified using real models. No model training, dependency installation, external upload or deployment.

Report docs/PHASE_05_FINAL_INTEGRATION_REPORT.md. Evidence docs/design_evidence/phase05/. Backup backups/phase05_before_integration/ (source/docs/checkpoints plus consistent SQLite copy, no duplicate thumbnails). Launch .venv\Scripts\python.exe -m streamlit run streamlit_app.py.

Remaining: missing 442 photos, some missing mature sales profiles, modality-fallback score calibration limits, image redistribution rights, authenticated multi-user/cloud persistence and Cloud resource constraints. Scientific production approval FALSE, experimental retrospective acceptance still 2/6. Current Windows encoder+retrieval peak was about 1.34 GiB; no Cloud memory validation.

STOP before Phase 10. Next planned phase: Phase 10 motion/UX/responsiveness polish, requiring a new user instruction. Do not repeat completed Phase 05 or re-extract the package on resume.
