# Streamlit application architecture — Phase 02

Launch from the project root using the existing environment:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

The eight-page application calls src.services directly. No separately running FastAPI/Uvicorn process, Node build or frontend package installation is required. Streamlit's own internal server implementation is independent of the optional REST adapter. app.py remains the unchanged legacy application; api.py remains the optional REST adapter.

## Files and responsibilities

- streamlit_app.py configures the page, creates the per-session workspace, renders the common shell and runs st.navigation's selected page.
- components/navigation.py explicitly registers eight st.Page file routes under views/. st.switch_page performs internal navigation; no anchor scrolling, iframe navigation or private query parameters are used.
- application/state.py owns typed Analysis, immutable AnalysisJob, and Workspace structures. application/workflow.py handles validation, job preparation, claiming and result commitment through Phase 01 services. Neither file reimplements scientific model logic.
- components/common.py provides the shell, escaped headers, current-result guard and shared result actions; forms.py bridges ephemeral widget keys to analysis fields; feedback.py renders uncertainty; launch.py registers the supported Components v2 action.
- frontend/css contains centralized tokens, typography/layout, reusable component styles, motion/reduced-motion and responsive rules. frontend/js/interactions.js is the live component renderer. animations.js reserves a small reduced-motion helper for the next visual phase. assets/README.md records missing fonts and historical photos.
- .streamlit/config.toml provides the selected palette, 10 MiB upload limit and disabled usage telemetry. .gitignore excludes the existing virtual environment, caches, secrets and local model artifacts from accidental source staging; no artifact was removed.

## Routes

| Route | Page | Access and behavior |
| --- | --- | --- |
| / | Home | Always available, model-free; custom Start Analysis action and native fallback |
| /studio | Product Analysis Studio | Real upload/preview, image-only recognition, canonical category confirmation, text/date, consistency check and forecast submission |
| /processing | AI Processing | Runs only a pending validated job; accurate indeterminate loading; explicit recovery |
| /results | Forecast Results | Requires a current completed result; actual weekly values, interval, policy stock, product summary and navigation |
| /explorer | Historical Product Explorer | Requires current result; three retrieval tabs, actual IDs/similarities/sales and matching metadata; missing-photo placeholder |
| /inventory | Inventory Planning | Requires current result; unchanged recommendation and explicit policy limitations |
| /research | AI Research Center | Always available; file inventory and recorded classifier report, no model loads |
| /history | Prediction History | Always available; latest ten session-local completed snapshots and restore action |

All eight pages remain registered so direct access is handled predictably. Guarded pages show an empty state with Start Analysis rather than starting inference or displaying stale output. The processing route is similarly safe when no job is pending. A fresh browser/server session starts with an empty workspace; it does not recover private data from URLs or globally cached results.

## State lifecycle

`st.session_state.tp_workspace` is the only application workspace owner. It is created with a factory for each session, never through st.cache_data or st.cache_resource. Shared model-resource caches and synchronization stay in src.runtime/src.resources/encoder_adapter. New frontends introduce no model caches.

The normal lifecycle is EMPTY → DRAFT → VALIDATED → PROCESSING → SUCCESS. Additional statuses are CONFIRMATION_REQUIRED, REVIEW_REQUIRED, FAILED and OUTDATED. NO_PENDING_JOB and INTERRUPTED are route/execution outcomes rather than successful analyses.

Analysis keeps durable image bytes/filename/SHA-256 fingerprint, product inputs, recognition and its image fingerprint, category confirmation, validation and its input fingerprint, explicit review, completed service envelope, identifiers and error state. Temporary `tp_input_<analysis_id>_<field>` widgets copy defaults from this object and write changes back through callbacks. Streamlit can remove widget state on page changes without losing the underlying product. File-uploader callbacks store bytes before navigation. A newly empty uploader on returning to the page does not clear the stored image; explicit removal does.

Image-content changes clear recognition, category and confirmation. Relevant input changes clear validation/review and invalidate the active forecast. Category changes require a new confirmation. Names and descriptions keep the original backend preprocessing. The input fingerprint covers image content, exact product fields/date and confirmation/review flags; filenames do not alter predictions. A result is current only when its analysis ID/fingerprint match the active analysis and its status is SUCCESS. Outdated results remain available only as detached historical snapshots, not as the current forecast.

Each validated submission receives a new immutable job snapshot and job ID. A per-session lock claims the job before model execution and records the attempted ID. Reruns, result-page navigation and repeated visits to Processing cannot execute that job again. Forecast calls remain serialized by the original process-wide backend lock. A late result is discarded if the active analysis, fingerprint or pending-job identity changed during execution.

The call is synchronous; there is no private-data background service or durable queue. If navigation/script interruption prevents a claimed job from completing, it is not automatically replayed. Processing explains the interrupted state and offers an explicit retry (new job ID) or return to Studio. Backend CONFIRMATION_REQUIRED/REVIEW_REQUIRED outcomes never become results. Errors preserve image/text/date and offer recovery. Losing the session can lose both the job and result; this foundation does not promise resumable cloud jobs.

History holds at most ten deep-copied successful snapshots in the same workspace, deduplicated by completed job ID. Restoring history copies its snapshot into the active workspace without inference. Bytes are immutable, but uploads and history still consume per-session memory. History is not a database, permanent cloud storage or a cross-user/global cache. Advanced persistence/export/retention controls remain planned.

## Supported frontend communication

Installed Streamlit 1.68.0 signatures were inspected. The [official Components v2 API](https://docs.streamlit.io/develop/api-reference/custom-components/st.components.v2.component), [mounting guide](https://docs.streamlit.io/develop/concepts/custom-components/components-v2/mount) and [navigation API](https://docs.streamlit.io/develop/api-reference/navigation/st.navigation) informed the implementation.

The Home component renders trusted static HTML/CSS in a v2 shadow root. Its JavaScript uses parentElement, adds a native button click listener, updates a live status message and calls setTriggerValue('action', 'start_analysis'). Python mounts it with on_action_change and consumes the trigger through an allowlisted handle_launch function, updates the session-local event count and calls st.switch_page to Studio. Cleanup removes the listener. No private inputs are passed into this component, no arbitrary event becomes a route, and no user text is inserted into unsafe HTML. Common header text uses html.escape; native Streamlit widgets render user values.

Typography uses the preferred family names with Georgia/Segoe UI/Consolas fallbacks; no licensed font assets have been downloaded. Native upload/form/check controls provide reliable state integration and accessibility. Baseline CSS respects reduced motion. The full rotating/perspective/floating fashion-card homepage remains Phase 03, with TrendPilot_V4.html unchanged. Detailed charts, inventory simulation, comprehensive research views and advanced reports are not claimed complete.

## Scientific limitations shown in the application

SVM suggestions are uncalibrated decision scores requiring human confirmation. Keyword consistency does not understand complementary garments, styling or negation. Weekly artifact types are correctly described as LightGBM despite the old Random Forest configuration label. Residual intervals have no guaranteed coverage; the interval-width comparison is a warning heuristic. Inventory is the original policy arithmetic, not economic optimization. Historical sales are not necessarily unconstrained demand, and missing article photos are labeled rather than substituted with unrelated images.

## Verification boundaries

Phase 02's unittest suite tests lifecycle/guards/recovery, all eight registrations and real-model AppTest workflow. Test doubles are limited to injected failures, concurrency and isolated state transitions; successful end-to-end prediction uses the trained local models. AppTest does not provide a supported file-uploader setter or run custom JavaScript: its upload workflow starts at the durable byte-state boundary, which is explicitly documented in the test.

Separate headless Chromium tests use a dedicated profile, Node's built-in WebSocket/fetch and the browser's CDP interface (no npm packages). They exercise actual native file selection, custom JS → Python navigation, recognition, confirmation, Processing → Results, other result pages, preserved inputs, stale-result guards, history restore and reset, and save real screenshots. The normal browser-control and computer-use runtimes failed to initialize kernel assets; isolated browser testing was used successfully as the fallback. Local tool sandbox loopback restrictions required running both test browser and server on the host side; no files were published or uploaded to external services.

Screenshots are 1440 × 1100 desktop captures. Keyboard/screen-reader audits, comprehensive responsive visual checks, cloud deployment, Linux package resolution and production concurrency/capacity validation remain future work. Initial browser-runner failures came from asserting controls before incremental page rendering finished; the runner now waits for those controls/content. The diagnostic browser_failure.png is retained separately from the successful screenshot list.

See tests/phase02/test_summary.json and the other machine-readable evidence. The new application is a functional architectural foundation, not the finished premium GUI. Local inference still has the Phase 01 ~1.5 GiB peak-memory risk; the lightweight Home measurement does not establish cloud inference capacity.
