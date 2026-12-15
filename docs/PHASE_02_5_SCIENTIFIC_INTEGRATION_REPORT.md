# Phase 02.5 — Scientific integration report

Technical integration is implemented; final completion is recorded in `.project_memory/CHECKPOINT.json` and `tests/phase02_5/final_verification.json`. Scientific production approval remains **FALSE**. No original model was retrained, replaced or refitted; no dependencies were reinstalled; no files were uploaded or deployed. Phase 03 has not started.

## Audit, integrity and backups

The actual package is nested at `updates/TrendPilot_Section7_Update/TrendPilot_Section7_Update/`. It has 79 files including its own manifest. All 78 manifest entries passed both SHA-256 and byte-size checks. The manifest itself is not self-hashed, so this verifies package consistency, not publisher authenticity. No missing artifacts were recreated.

Existing source, documentation, requirements and memory files were copied before changes to `backups/phase02_5_before_integration/`, preserving their relative paths. New files require no pre-existing backup. All 44 original files in artifacts/ have a pre-integration SHA-256 inventory under tests/phase02_5/ and are checked again at finalization. The original default uncertainty/inventory configurations and binary model artifacts remain untouched. TrendPilot_V4.html remains unchanged.

The local `regression_model.booster_.model_to_string().encode('utf-8')` SHA-256 is `d7dac11818a39818e66e19e0ea29c227c35d0d827407dbdb7a73c4fcb5369bd4`, exactly matching the candidate configuration. This is a booster-text hash, not the pickle hash. Configuration validation requires LGBM_01, LGBMRegressor, Log target and 594 features, together with the exported scaling, grouping and quantile specification.

## Active implementation

- `src/weekly_metadata.py` supplies stable `reconciled_lightgbm` and corrected display label Reconciled LightGBM; it accepts the former Reconciled Random Forest label. Resources normalize a runtime configuration copy, and both active and legacy research helper branches accept the stable identifier. Forecast/API provenance now uses the corrected label. No artifact JSON was edited, preserving all original file hashes. Original historical records retain the former label with correction notes in the application.
- `src/experimental_distribution.py` validates package/config/model compatibility and lazy-loads safe NPZ arrays with allow_pickle=False. Arrays must be nonempty, finite, numeric, one-dimensional and sorted, and match configured sample counts. Public calibration resources are cached read-only; no private input/distribution is globally cached. Missing or undersized groups use the exported global fallback key.
- Group assignment uses searchsorted(side='left') at 10, 30 and 100. Scale is max(point forecast, 10); demand samples are clipped at zero then rounded with floor(x+0.5). Empirical quantiles use inverted_cdf. The nominal experimental interval is q05–q95 and is not artificially expanded to include the point estimate.
- `src/inventory_simulation.py` implements Economic Optimization, Availability Priority and What-if Simulation over the same empirical distribution. Decimal budget/cost arithmetic determines affordable units and investment. Budgets apply to new orders of one product over four weeks. None denotes an explicitly unconstrained budget. Prices must exceed positive cost, salvage must be in [0,cost), quantities must be nonnegative integers and inputs must be finite. Invalid inputs are rejected.
- Economic target uses the empirical quantile at (price−cost)/(price−salvage), subtracts existing stock and applies affordability. Availability uses a requested cycle service quantile, reports achieved empirical service, feasibility and additional required budget. What-if quantities are not silently reduced: over-budget scenarios are marked infeasible. Comparisons include zero/custom orders and the economic/availability solutions.
- Risks use strict D>stock for stockout and D<stock for overstock; equality belongs to neither. Cycle service uses D≤stock. Fill rate uses E[min(D,stock)]/E[D], with 1.0 documented for zero empirical demand. Simulated loss is underage×expected shortage + overage×expected excess. Simulated net proceeds include sales revenue and salvage minus new-purchase investment; prior acquisition cost of existing inventory is excluded. These are not actual business profits.

The validated point forecast, all four weekly regressors, feature ordering, fixed-history retrieval, encoders/preprocessing, PCA/fusion, category normalization/confirmation/review gates and original policy arithmetic remain unchanged. No alternate forecast specification, corrected retransformation or additional calibration fit was introduced.

## Application and API integration

The existing eight pages and Runway Minimalism styles are retained. `components/experimental.py` provides a visibly warned, false-by-default opt-in shared by Results and Inventory. Original outputs stay visible. Experimental intervals are separately identified and available only after opt-in. The business engine also enforces literal True opt-in at its public simulate/distribution boundary.

Inventory offers all three strategy controls, costs/budget/current-stock inputs and what-if comparisons. Inputs and last results stay in session state, keyed by analysis ID. Changed business inputs visibly invalidate displayed simulation results until Run is selected; they do not invalidate or rerun the image/text forecast. Permanent session keys bridge Streamlit's page-specific widget cleanup. An initial test found opt-in lost on navigation; that implementation bug was corrected and retested. No global cache holds business inputs or per-user results.

Research exposes the actual scientific release report and selectable exported JSON/CSV evidence covering parity, weekly verification, bias investigations, rolling/fixed-origin experiments and retrospective diagnostics. Reports are labeled recorded research, not freshly repeated scientific evaluations.

Existing `/api/health`, `/api/categories`, `/api/recognize`, `/api/validate` and `/api/forecast` endpoints remain compatible and were covered by the regression suite. The corrected weekly display name and added stable method identifier appear in forecast provenance. No new REST simulation endpoint was added: the reusable engine is called directly by Streamlit and automated tests. A separate FastAPI process is not required by Streamlit.

## Reference verification

The supplied image and original product fields/date were run through actual validated inference. Original total: **5.685413180477759**. Weeks: **2.002981461101966, 1.0252063178716009, 1.404365477039723, 1.2528599244644683**. Raw/transformed features: **437/594**. Original safety/recommended stock remain **137/143**. Original interval remains **0–277.7169636097129**.

For cost 350, price 650, salvage 100, budget 17500 and existing stock 0, the computed experimental fixture matches the exported JSON: interval **[0,19]**, critical ratio **0.5454545454545454**, order/total stock **3**, investment **1050**, remaining budget **16450**, overstock risk **43.01717699775952%**, stockout risk **44.43614637789395%**. These values exist only as test fixtures/evidence, not production prediction constants.

## Actual verification

Commands run with the existing interpreter:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_phase0*_*.py -v
.\.venv\Scripts\python.exe tests\test_phase025_scientific.py
.\.venv\Scripts\python.exe -m pip check
```

The first discovery run before integration passed 57/57 tests in 64.408 seconds. The full post-integration run passed 71/71 tests (33 backend, 24 application, 14 scientific) in 37.329 seconds. Logs are baseline_tests.log and post_integration_tests.log. Scientific unit checks include synthetic brute-force economic optimum, exact boundaries, rounding, fallback, invalid arrays/configs, equality risks, Decimal affordability, zero/unconstrained budget, current stock, feasible/infeasible service, invalid inputs, real fixture and artifact preservation.

Streamlit AppTest actually launches the current app and verifies default-disabled opt-in, visible failed-diagnostic warnings, the real experimental fixture, persistence across pages and forecast reuse. Later focused verification exercises all three UI strategies and a marked budget violation; its final results are in scientific_tests.log/scientific_test_summary.json and ui_integration.json. Controlled exception patches fail the test if simulations call forecasting or image encoding. This phase does **not** claim a fresh browser/JavaScript screenshot run; Phase 02's existing browser evidence is retained as historical verification. No new JS communication mechanism was introduced.

pip check reports no broken requirements. Existing Torch Windows and AppTest bare-mode notices, plus the TestClient httpx deprecation, remain visible; they were not hidden. The only initially failed scientific integration test was cross-page opt-in persistence, corrected before the passing runs.

Performance probe: first standalone simulator use took 3.1961 seconds, including package/model compatibility checking and first shared-resource access. Mean of 100 cached simulations was 0.000773 seconds, with forecasting and image-encoding calls instrumented to fail if invoked. This is not a matched full-inference before/after benchmark or a cloud-capacity measurement. No new heavy dependency, embedding copy, approximation or duplicate trained model was added. Original ~1.5 GiB inference memory risk remains.

## Scientific limitations: unchanged production rejection

The supplied fixed-origin exploratory work reports 7/7 acceptance checks passed, but deployment-specification retrospective diagnostics pass only **2/6**. Retrospective coverage is **88.66129245407691%**, mean width **210.22941720629046**, mean normalized economic loss **1.003246200013796**, and mean loss reduction **−0.3246200013796052%**. Overall coverage, overall upper miss, group upper miss and economic checks failed. Standard-scenario estimated stockout was **43.4717%**, versus observed **64.7416%**, underestimating by about **21.27 percentage points**. These are package-reported research results, not new evaluation runs.

Production approval and independent external validation remain FALSE. Historical data does not establish current market conditions; first observed sales week is a launch proxy and observed sales are not necessarily unconstrained demand. No fitting or method selection used previously observed test data during integration. Risks, service levels and economics are empirical experimental estimates, not guaranteed probabilities or purchasing advice. No lead-time or multi-product allocation is implemented. Defaults are not replaced.

## Files and recovery

Created: src/weekly_metadata.py, src/experimental_distribution.py, src/inventory_simulation.py, components/experimental.py, tests/test_phase025_scientific.py, tests/phase02_5/ evidence, this report and missing persistent memory documents. Modified: src/resources.py, src/forecasting.py, src/inference_functions.py, views/results.py, views/inventory.py, views/research.py, root status/roadmap/backend documentation and persistent memory. The exact final registry is .project_memory/FILE_REGISTRY.md; backups are under backups/phase02_5_before_integration/.

Launch:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Linux/Streamlit Cloud have not been validated or deployed. Next stage after technical completion is Phase 03, waiting for its dedicated creative design prompt. Scientific production approval is a separate unresolved research decision.
