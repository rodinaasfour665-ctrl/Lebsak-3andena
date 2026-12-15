# New team member setup — Windows CPU

1. Obtain the reviewed private source package or authorized repository. Keep its folder structure intact. Recommended location: `C:\Projects\Lebsak-3andena`.
2. Install **64-bit CPython 3.13**, preferably the verified patch **3.13.17**. The existing model lock was validated on this version. Other Python minors or GPU wheels are not silently substituted. `py -3.13 --version` checks the launcher.
3. Read `setup.ps1` and the sharing notices, then run it from the project root. If a local execution policy blocks that reviewed script, use a process-scoped invocation: `powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1`. This does not change machine-wide execution policy.
4. On a new installation the script creates `.venv`, installs pinned CPU torch/torchvision from the official CPU wheel index, then `requirements-local-lock.txt`, verifies installed versions, and runs pip check. Exact index availability on a different/new machine has not been tested here; a resolver failure is a blocker, not permission to upgrade model dependencies. The old deployment_environment.json describes a Kaggle/Linux CUDA environment and is not this Windows lock.
5. Existing environments are left alone by default. Use `setup.ps1 -CheckOnly` for checks only. `-InstallDependencies` explicitly permits dependency installation/repair; it is not needed in the already verified original workspace. An incomplete existing `.venv` is never deleted or recreated automatically.
6. Install only authorized original runtime assets. A source clone intentionally lacks them, so setup will list missing paths and exit nonzero after dependency installation. This is expected until assets are installed. `-SkipArtifacts` allows environment-only setup; it does not make inference ready.

## Authorized runtime installation

Read [RUNTIME_ASSETS.md](docs/RUNTIME_ASSETS.md) and `docs/handover/runtime_manifest.json` first. Obtain the unchanged project exports through the project owner/Kaggle access you are authorized to use; no script downloads the restricted data or retrains anything.

The reviewed Sentence-BERT-only ZIP can be installed using:

```powershell
.venv\Scripts\python.exe scripts/install_runtime.py C:\AuthorizedPackages\Lebsak-SentenceBERT-Apache2-runtime.zip --confirm-rights
```

The flag confirms your authorization; it does not grant dataset rights. The installer accepts only manifest-listed paths (plus the already bundled Apache license), checks CRC/size/SHA before writing, and refuses different existing files. Existing matching files are preserved. If installation is interrupted, inspect any newly created incomplete file before retrying; do not overwrite a trained artifact blindly.

For the complete project, preserve these locations:

- `artifacts/` — original 44 scientific files, encoders/tokenizer, SVM, PCA, regression/weekly models, configs, aligned embeddings, catalog and profiles.
- `research_insights/person4_regression_outputs/final_model/transformed_feature_names.json` — required for feature verification, not optional documentation.
- Required Research page CSVs listed in the runtime manifest.
- `updates/TrendPilot_Section7_Update/TrendPilot_Section7_Update/` — keep all 78 SHA-manifest members plus SHA256_MANIFEST.json. The live experimental verifier checks the whole package.
- Authorized test fixtures at their documented original paths for the full real-model suite.
- Optional photograph package at `assets/historical_catalog/`, and its ZIP under `updates/` for archive tests. Do not redownload full-resolution H&M data.

Validate the listed runtime files without deserializing models:

```powershell
.venv\Scripts\python.exe scripts/check_runtime.py --profile all --hashes
.\setup.ps1 -CheckOnly
```

`all` covers the main manifest's core/research/experimental/preservation/test entries. Historical photographs use the separate child image manifest and authorized installation procedure in RUNTIME_ASSETS.md; source-only tests cannot fake their presence.

## Launch

```powershell
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
# equivalent launcher with core file preflight:
.\run_app.bat
```

No Uvicorn/FastAPI server is required. Browser sessions share immutable model resources; their input/result state remains session-local. Persisted collection data belongs to the shared unauthenticated installation, not a secure account system.

## Troubleshooting

- Wrong Python/architecture: install the verified 3.13 x64 runtime; the script will not replace an existing environment.
- Missing runtime files: read the reported exact paths, obtain authorized exports, then rerun integrity checks. Do not download weights again into the original working project or substitute new training outputs.
- Hash mismatch: stop and compare provenance to the recorded original; do not suppress checks or overwrite the file automatically.
- Pip cannot resolve a locked version: preserve the failure output and ask the maintainer for an authorized wheelhouse/compatible verified environment. This handover did not validate internet installation on a fresh machine.
- Missing historical images: metadata and labeled fallback states remain; install the authorized thumbnail package before claiming full Discover/Similar Products visual coverage.
- Full tests fail at collection because fixtures are missing: install the separately reviewed scientific fixture package. Tests are not self-contained mock demonstrations.
- High memory/cold start: use CPU, retain mmap/lazy caches and existing inference synchronization. Cloud deployment remains unverified.
