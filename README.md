# Lebsak 3andena

An AI-powered fashion intelligence platform combining Computer Vision, NLP, multimodal learning, demand forecasting, and inventory optimization for fashion brands.

**Private team handover. Research prototype; scientific production approval remains FALSE.** Internal artifact names retain the original TrendPilot identity. This repository contains source; separately authorized runtime assets are required for real inference. No model is retrained during setup.

![Approved animated Home — private project-design preview](docs/screenshots/homepage-private-preview.png)

This screenshot contains project-generated design assets, not historical dataset photographs or user uploads. It is included for private collaboration; public design clearance remains unresolved. See [sharing boundaries](LICENSE_STATUS.md).

## Problem and implemented features

New fashion products have little sales history. Lebsak combines a supplied product photograph and description with historical analogs to estimate the first four weeks of sales and explore uncertain inventory decisions.

The application provides an animated Home; independent Discover catalog; Add Product studio; visual feature intelligence; actual-stage processing; interactive weekly/cumulative forecasts; three experimental inventory strategies; product-specific Insights; standalone and forecast-linked Similar Products; personal Collection; immutable Analyses archive; and separate Research & Scientific Insights. Twelve routes run in one Streamlit process, without a required REST server. Personal workspace persistence is local and unauthenticated.

## Scientific architecture

- **Computer Vision:** local EfficientNet-B0, 1,280-dimensional normalized image features; Linear SVM with 118 learned category labels and user confirmation. Recorded independent test: top-1 approximately 70.19%, top-3 88.34%, macro F1 36.67%. These are historical evaluations, not fresh external validation. SVM decision scores are not probabilities.
- **Interpretable appearance:** image-level dominant-color clustering, GLCM and LBP texture descriptors, gradients/orientations and exploratory repetition/complexity. No validated fabric-material or semantic-pattern classifier is claimed.
- **NLP:** locally saved Sentence-BERT all-MiniLM-L6-v2 with 384-dimensional embeddings and the preserved product text template. Standalone free-text queries are explicitly distinct from forecasting text construction.
- **Multimodal learning:** original fitted image PCA (256) and text PCA (128); aligned modality masks. Retrieval averages available raw image/text cosine similarities; PCA fusion supplies forecast features.
- **Demand forecasting:** historical temporal eligibility and mature sales profiles, calendar/analog features, 437 raw / 594 transformed inputs, final LightGBM total model and four reconciled weekly LightGBM models.
- **Uncertainty and inventory:** original residual interval/stock policy remains unchanged; optional Grouped Scaled empirical distribution drives Economic Optimization, Availability Priority and What-if Simulation with budget/existing-stock constraints. Retrospective diagnostics passed only 2/6 checks; risk may be substantially underestimated. Simulated proceeds are not actual profit.

Original schemas, training artifacts and temporal evidence must remain frozen. See [backend](BACKEND_ARCHITECTURE.md), [application architecture](APPLICATION_ARCHITECTURE.md), and [CV handover](docs/CV_HANDOVER.md).

## Windows installation

Verified reference: **64-bit Python 3.13.17**, CPU PyTorch 2.11.0+cpu / torchvision 0.26.0+cpu, scikit-learn 1.6.1, LightGBM 4.6.0 and Streamlit 1.68.0. Use `requirements-local-lock.txt`; the unpinned requirements.txt remains the legacy portability list, not an equivalent reproducible environment.

```powershell
.\setup.ps1
```

New installations create `.venv` and install the exact locked dependencies. Existing environments are preserved by default; `-InstallDependencies` is an explicit repair/install action. `-CheckOnly` makes no environment changes. No restricted assets are downloaded automatically. Full instructions, artifact provenance, integrity checks and troubleshooting: [SETUP_GUIDE.md](SETUP_GUIDE.md).

## Runtime assets

The source package excludes the scientific artifact directory, research data, Section 7 export, private workspace and H&M photographs. [Runtime manifest](docs/handover/runtime_manifest.json) records exact paths, sizes, hashes, purposes and sharing status. The Section 7 verifier requires **all** manifest-listed files, including its scientific evidence, not just the candidate NPZ.

Install the original authorized exports at their exact relative paths; do not regenerate PCA, embeddings or forecasting models. The separate Apache-declared Sentence-BERT ZIP is only one licensed component and cannot run the whole application alone. Remaining redistribution rights need owner/source review. Historical photographs must come from the authorized optimized package; preserve ten-character IDs and its internal structure. See [runtime handover](docs/RUNTIME_ASSETS.md).

## Run and use

```powershell
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
# or, after the runtime file check:
.\run_app.bat
```

Add Product → Visual Feature Intelligence → Product Analysis → Forecast Results → Inventory Studio → Product Insights → Similar Products. Discover works independently. Standalone similarity is separate from the exact immutable historical neighbors used for a forecast. Save products/analyses/scenarios locally; editing a product does not rewrite previous analyses. Removal from Collection is confirmed soft deletion, retaining saved history and referenced images.

`api.py` remains optional; the Streamlit host calls shared Python services directly. `app.py` is preserved as legacy. Never run untrusted serialized model files: hashes establish identity to this baseline, not safety or permission for arbitrary pickles.

## Project structure

```text
streamlit_app.py       Streamlit host
views/                Twelve explicitly registered pages
application/          Session/workspace/job and persistence orchestration
components/           Reusable UI and supported component event handlers
frontend/             HTML/CSS/JavaScript, local project-design assets and OFL fonts
src/                  Shared scientific services and lazy resource management
scripts/              Environment/runtime checks and safe handover packaging
notebooks/            Notebook export instructions and proposed Section 9
artifacts/            Authorized local models/encoders/catalog/embeddings (not Git)
research_insights/    Authorized scientific evidence/schema dependency (not Git)
updates/              Authorized Section 7 package and thumbnail ZIP (not Git)
assets/historical_catalog/  Exact-ID photographs (not Git)
workspace_data/       Private local uploads and SQLite (not Git)
.project_memory/      Persistent implementation checkpoints
```

## Verification and collaboration

Latest completed implementation: Phase 05 resumed after Phases 06–09, **108 tests passed** with real models and exhaustive thumbnail checks. No Phase 10.1 completion evidence was found locally; it must not be claimed complete. See [TEAM_HANDOVER.md](TEAM_HANDOVER.md) for what was actually rechecked during packaging.

After installing authorized fixtures and runtime assets:

```powershell
.venv\Scripts\python.exe scripts/check_runtime.py --hashes
.venv\Scripts\python.exe -m unittest discover -s tests -p "test*.py" -v
```

Some tests require the separately authorized demo image, saved evaluation fixtures and historical package. A source-only clone cannot honestly pass real inference tests without them. Do not replace missing assets with mock production predictions. See [notebook export instructions](notebooks/README.md): no local Kaggle notebook was found; Sections 1–8 must be exported from the existing notebook by its owner.

## Limits and data restrictions

Historical sales are not necessarily unconstrained demand; first observed sales week is a launch proxy. Original residual intervals have no formal coverage guarantee. Category/keyword consistency can misread complementary garments or negation. Inventory simulations depend on business assumptions and omit lead-time/multi-product optimization and existing-stock acquisition costs. No production approval or external validation is claimed.

H&M data/photos and derived artifacts require rights review even for a private repository. Do not commit archives, extracted photographs, raw/derived datasets, private uploads, SQLite databases or credential files. Local persistence is not authenticated multi-user storage or durable cloud storage. Windows inference has reached approximately 1.5 GiB working set; Linux/Streamlit Cloud provisioning and memory remain unresolved. No deployment or publication has been performed.
