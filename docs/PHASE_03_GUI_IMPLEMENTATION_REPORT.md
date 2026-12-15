# Phase 03 — Lebsak 3andena visual implementation

The approved reference has been implemented as a layered, responsive Streamlit homepage with independent garments, typography and controls. Public branding is **Lebsak 3andena**. Internal scientific artifact names and historical TrendPilot records remain unchanged. This is a reconstruction from a flattened source, not a claim of lossless or pixel-identical recovery. Original hidden garment geometry and the exact original font/ribbon layers were not available; those limits are stated below.

## Reference and asset preparation

Reference: the user-supplied `Lebsak 3andena_ Floating Fashion Intelligence.png` (1448 × 1086). It was visually inspected before editing. Existing affected source, frontend, configuration and documentation files were backed up to `backups/phase03_before_visual/` before modification. Original model artifacts and TrendPilot_V4.html were not edited.

Eight local optimized WebP assets live in frontend/assets/phase03/: hoodie, sweater, trousers, jacket, bag, ribbon, background and podium. The five garments, ribbon and podium have independent alpha channels. The assets were individually reconstructed by the built-in image-generation tool using the approved image as the identity/pose reference. This repaired regions hidden by lettering or other objects and removed the large typography from the garment images. Pillow was used only to trim transparent margins, downsize and encode the generated assets as WebP. Asset source paths, sizes and byte counts are in design_evidence/phase03/assets.json. Total raster payload is approximately 1.18 MiB; originals are retained in the generated-image directory.

The collection tag is a separate animated HTML paper layer with a vector cord; its text remains actual interface text. Featured previews and thumbnails reuse the same local garment assets. Background is a clean generated studio plate; it contains no garments, text, navigation or product panel. The supplied flattened image is **not** the homepage background and no fake controls are overlaid on it.

Cormorant Garamond italic and Caveat signature fonts are bundled locally with their OFL licenses. Sources: [Cormorant Garamond](https://github.com/google/fonts/tree/main/ofl/cormorantgaramond) and [Caveat](https://github.com/google/fonts/tree/main/ofl/caveat). Manrope/IBM Plex Mono preferences retain clean system fallbacks where their local assets are absent. Browser FontFace loading explicitly registers the editorial/signature fonts because shadow-root @font-face alone initially fell back to the system serif.

## Composition and fidelity comparison

The scene uses a 1448:1086 desktop coordinate system: sweater upper left, dominant charcoal hoodie center-left, tag above its right shoulder, cargo trousers behind the wordmark at center-right, cream jacket upper right, bag over the lower-left hoodie, centered oversized ivory Lebsak lettering, spaced 3ANDENA beneath its right side, translucent fabric layers, vertical labels and a textured podium behind the featured panel.

Direct browser/reference inspection led to these refinements: editorial font registration, wordmark baseline/height and horizontal extent, podium elevation, signature font, layered upper fabric, mobile separation between garments and copy, a taller mobile featured panel, dropdown menu placement, and corrected UTF-8 arrow labels. The right-hand copy uses the requested scientifically accurate wording; the secondary action is Research rather than an unimplemented booking form. Login/search were omitted and a meaningful More menu exposes existing routes.

The reference comparison is available in design_evidence/phase03/reference_comparison.html alongside the actual desktop screenshot. It is a side-by-side inspection aid, not an automated similarity score. Garments are close reconstructed derivatives; cloth folds, occluded silhouettes, exact knit/limestone texture, ribbon trajectory and editorial glyph shapes differ from the flattened original. Mobile intentionally recomposes spacing to prevent overlap while preserving the visual hierarchy. The exact original isolated source layers and original font remain unavailable. No unrelated garments or human models were substituted.

## Motion, depth and interactions

Each garment has its own float cycle and phase: hoodie 9 s/18 px/2°, sweater 7 s/15 px/3°, cargo trousers 11 s/14 px/2°, jacket 8 s/20 px/3°, bag 6 s/10 px/4°, tag 5 s/6 px/5°. The configured rotation is a bounded gentle oscillation, not continuous spinning. Three transparent ribbon layers use distinct 13–18 second drift/rotation/scale cycles. The background, wordmark and podium stay anchored.

Separate `.parallax` and `.float` wrappers keep pointer transforms independent of the float animation. CSS perspective, rotateX/rotateY and translate3d provide lightweight depth; closer layers have stronger movement. Pointer interpolation uses requestAnimationFrame and stops when settled. No animation-frame event is sent to Python. Cleanup cancels the frame loop and removes listeners; visibility/offscreen handling pauses unnecessary work. Pause/Resume controls stop continuous decorative motion; prefers-reduced-motion disables float/parallax/ribbon animation.

The homepage and shared horizontal navigation use supported Streamlit Components v2 triggers, mapped through an allowlist to st.switch_page. The What-if action selects the existing simulation strategy but does not enable experimental opt-in. About scrolls to an actual homepage section; scrolling is not used to fake application route navigation. Historical Explorer and History are reachable from More. A native navigation fallback remains in a bottom expander, preserving keyboard/native integration and existing AppTest coverage.

Thumbnail buttons update preview image, title, category and pressed state entirely in JavaScript. They do not run inference. The panel explicitly identifies an illustrative collection, displays the actual four-week planning horizon and an opt-in simulation action, and contains decorative curves rather than fabricated analytical data. It does not claim +42% demand or a real RESTOCK SOON result.

Below the hero are editorial About, real workflow, platform links, scientific foundations, closing CTA and footer sections. Existing analytical pages receive the brand/navigation shell without duplicating the hero or replacing their verified functional layouts. Detailed analytical layout work remains for later phases.

## Visual and functional evidence

The real application was launched locally on port 8533 with the existing Python environment. An isolated headless Chromium profile, with the existing CDP test helper, captured actual browser output at **1440, 1280, 1024, 768 and 390 px**. No horizontal document overflow was detected at those widths. Files: homepage_1440.png, homepage_1280.png, homepage_1024.png, homepage_768.png and homepage_390.png.

Motion evidence is three real sequential browser frames (motion_0.png, motion_1.png, motion_2.png) plus recorded computed transforms/durations in browser_results.json. Each garment changed position between frames and all five garment durations were distinct. This is sequential screenshot evidence, not a rendered video or a synthetic image animation.

Browser checks cover pause/resume stability, reduced motion, pointer parallax, actual thumbnail preview changes, primary CTA to Studio, Insights, Inventory/What-if guards, About scroll, History and Explorer menu routes. Additional captures show thumbnail selection, reduced motion and below-hero content. Browser assertions wait for real font/image readiness. Early test-runner failures included a compositor-frame timing assumption after pausing and checking window.scrollY rather than Streamlit's scroll container; those checks were corrected. The retained failure.png is diagnostic, not the final accepted screenshot.

Executed commands:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8533 --server.headless true
node tests\phase03_browser.mjs
.\.venv\Scripts\python.exe tests\test_phase03_visual.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_phase0*_*.py -v
```

The original 71-test regression suite passed earlier in this phase. Discovery now includes the three new Home tests, so the final suite contains 74 methods; consult regression_tests.log/final_verification.json for its final status. The standalone three-test Home run passed. Its transparency test accepts near-opaque alpha 254 (as emitted by the image tool) rather than incorrectly requiring every asset to contain alpha 255. The combined-suite Home test checks that no new heavyweight module/resource is loaded; a fresh-process-only assertion was corrected after earlier scientific tests had legitimately imported Torch.

startup_performance.json records a separately executed fresh Home→empty Studio AppTest run, with zero forecasting loads and no Torch/Sentence-BERT/LightGBM import. This measures only the UI, not inference or cloud capacity. Browser/CDP and Node are testing tools; production requires no Node build, Three.js or external API server. Public asset/renderer caches hold no private user data.

## Scientific preservation and remaining limits

The shared model/backend source and all 44 original artifacts are verified against the Phase 02.5 checkpoint/baseline during finalization. Feature ordering, predictions, recognition/confirmation/review gates, retrieval, inventory arithmetic, API compatibility, session isolation and experimental opt-in remain protected by regression tests. The homepage scientific section explicitly retains failed retrospective diagnostics (2/6), uncertain risk estimates and production approval FALSE.

No trained weights were downloaded, no dependency environment was recreated and nothing was published. Font downloads were limited to the public licensed assets and their licenses. Linux/Streamlit Cloud, a full screen-reader audit, all possible viewport sizes and pixel-perfect source-layer identity are not claimed verified. Large-font/image reconstruction limits remain visible in this report. The higher Home asset/font payload is the cost of the layered composition; the existing ~1.5 GiB inference memory constraint is unchanged.

## Files

Created: components/fashion_home.py; frontend/home.html; frontend/navigation.html; frontend/css/home.css; frontend/js/home.js; eight frontend/assets/phase03/*.webp files; two local fonts and their licenses; tests/phase03_browser.mjs; tests/test_phase03_visual.py; this report and docs/design_evidence/phase03/.

Modified: streamlit_app.py (public brand/hidden native route chrome), components/common.py (shared horizontal shell/brand), views/home.py (layered page and native fallback), frontend/css/tokens.css (approved supporting colors), plus status/design/roadmap/README and project memory. Existing components/launch.py is retained for compatibility; it is no longer the main homepage renderer. Original app.py and TrendPilot_V4.html remain preserved.

Launch normally:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Phase 04 is not started. Final checkpoint is in .project_memory/CHECKPOINT.json; the exact completed checks and documented reconstruction limitations are in docs/design_evidence/phase03/final_verification.json.
