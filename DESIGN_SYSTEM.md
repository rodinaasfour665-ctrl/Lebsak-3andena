# TrendPilot design reference and implementation specification

## Phase 03 approved visual authority — Lebsak 3andena

The user-supplied `Lebsak 3andena_ Floating Fashion Intelligence.png` is the approved homepage composition, superseding earlier homepage concepts. Public branding is Lebsak 3andena. Preserve the warm garment/oversized italic ivory wordmark composition; do not reintroduce a homepage sidebar or generic dashboard grid. Add supporting blush #E8D2C8, beige #D5BFB1, cream #F5E8D6, taupe #AE988A and muted olive #85816A tokens. The scientific/backend identity and historical records remain TrendPilot internally.

The layered implementation uses frontend/home.html, navigation.html, css/home.css and js/home.js via components/fashion_home.py. Independent locally reconstructed garments/ribbons/podium and a clean background plate live under frontend/assets/phase03/. Cormorant Garamond italic and Caveat signature fonts are local with OFL licenses. Editorial wordmark/tag/text/buttons remain real elements. The flattened reference is not a runtime background. Float and pointer wrappers are separate; maintain pause/reduced-motion behavior and no frame-level Python callbacks. All analytical routes share the horizontal brand shell, without repeating the hero.

See docs/PHASE_03_GUI_IMPLEMENTATION_REPORT.md and actual five-size browser evidence under docs/design_evidence/phase03/. Reconstruction is not pixel-identical recovery of unavailable occluded source layers; do not erase that limitation or present illustrative panel content as an AI forecast. Earlier sections below preserve the preceding design history.

Recorded in Phase 00 on 2026-12-13 from the two user-supplied text attachments and palette image. These are design and journey references; Phase 00 implements documentation and audit only. The master request mentions the older navy/teal identity. The supplied newer design reference proposes Runway Minimalism as its replacement; the implementation roadmap adopts that palette while retaining the original animated composition. No GUI or original reference file was modified.

## Palette

| Token | Value | Use |
| --- | --- | --- |
| background | #FAF8F3 | Soft Ivory, main background |
| surface | #FFFFFF | Panels |
| surface-secondary | #DDD5C8 | Warm Sand |
| primary | #4B6051 | Olive Green, actions and charts |
| primary-dark / primary-light | #35463B / #708675 | Supporting olive shades |
| ink | #202421 | Charcoal, type and analytical sections |
| text-secondary | #626C63 | Supporting text |
| accent / accent-hover | #B59472 / #9B7B5C | Muted Bronze details |
| border | #D8D1C5 | Minimal separators |
| success / warning / error | #477653 / #A16D28 / #A64B4B | Genuine semantic states |

Use approximately 60% ivory/light neutrals, 30% charcoal/olive/sand, 10% bronze. Verify contrast before using bronze for text. Radii: 6/12/20px with restraint. Motion durations: 180/350/600ms.

## Typography and composition

Preferred families: Cormorant Garamond for editorial headings, Manrope for UI, IBM Plex Mono for numbers/IDs. These fonts are not bundled; obtain appropriately licensed local assets in a later authorized asset phase. Use serif, system sans-serif, and monospace fallbacks. Emphasize generous whitespace, asymmetric fashion composition, readable analytical bento grids, restrained borders and shadows. Avoid neon colors, unrelated gradients, excessive rounding/glass effects, and decorative clutter.

## Inspected reference and available assets

TrendPilot_V4.html is present and source-inspected: perspective 1100px, floating card transforms/rotation, requestAnimationFrame animation, hover/pause/replay, responsive breakpoints and reduced-motion detection. It contains three embedded PNG fashion illustrations labeled beige blazer, denim jacket and sage knit sweater, plus analytical SVG cards. Its local JavaScript switches three sections and assigns illustrative stock values (35/76/180). It does not integrate actual inference. Preserve the original file; reuse visual concepts only. Source inspection was performed; browser rendering and motion/accessibility acceptance remain future work.

demo/test_product.jpg is the single standalone product photograph found, used by the real regression test. research_insights and classification artifacts contain analytical PNG figures. No historical article image library or catalog image paths are bundled. The embedded hero illustrations have no verified historical article mapping or license provenance: review before production reuse and never present them as retrieval results. Missing thumbnails need labeled placeholders. The supplied palette screenshot is a reference, not a local production asset.

## Planned reusable assets

Phase 02 foundation now exists: frontend/css/{tokens,base,components,animations,responsive}.css, frontend/js/{interactions,animations}.js and frontend/assets/README.md, with reusable presentation helpers in components/. Tokens use the `--tp-*` prefix and preserve every primary palette value. The live v2 Start Analysis component uses the same tokens inside its shadow root, supports keyboard-native button semantics and sends a real trigger to Python. Preferred fonts use local system fallbacks; no fonts or images were downloaded.

The eight separate pages and baseline shell are implemented. Original HTML animation concepts are preserved untouched for Phase 03; the current Home explicitly identifies itself as a foundation. Actual desktop screenshots and component/browser test evidence are in tests/phase02/. Mobile/assistive-technology acceptance and the full premium animation are not claimed complete.

Create frontend/css/{tokens,base,components,animations,responsive}.css, frontend/js/{animations,interactions}.js, and frontend/assets/ in later phases. Scope styles, use centralized tokens and reusable metric/product/notice/navigation components. Use lightweight transforms, requestAnimationFrame cleanup and visibility handling; disable nonessential motion with prefers-reduced-motion. Keep focus order, keyboard controls, labels, and accessible chart legends.

## Dedicated screens and interactions

Home → Product Analysis Studio → AI Processing → Forecast Results. From results navigate independently to Historical Product Explorer and Inventory Planning, retaining the completed result. AI Research Center and Prediction History are separate pages. Use st.Page/st.navigation/st.switch_page and a session analysis identifier; custom component events call Python navigation rather than iframe/anchor hacks. Edits invalidate old results. Protect direct navigation to result-dependent screens.

Use real category suggestions with confirmation, actual forecast values, weekly charts and uncertainty. No fabricated progress percentages: indeterminate status until real callbacks exist. Keep exact model stages distinct from animated visual storytelling. Historical cards join article IDs to actual metadata and show matched images only. Scenarios disclose formulas and assumptions; research views cite source files; history explains storage lifetime.


Phase 04: approved storyboard extends the existing warm editorial shell. Shared non-Home styles live in frontend/css/product_studio.css. Historical article images are unavailable; labeled placeholders preserve scientific identity. Actual user images and genuine detail crops support the Visual Feature Intelligence layout. Home scene, animations and palette are preserved.


Phase 05: actual exact-article historical photography now supports Discover/details and standalone/forecast-linked similarity. frontend/css/catalog.css centralizes visible-page portrait galleries, ivory surfaces and reduced-motion-aware hover depth. Native controls and the approved warm palette remain; the animated Home composition is unchanged. Missing photos have compact labeled placeholders, never unrelated imagery.
