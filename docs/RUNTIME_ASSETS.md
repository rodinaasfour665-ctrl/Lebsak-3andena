# Runtime assets and authorized local installation

`docs/handover/runtime_manifest.json` is a path/size/SHA/purpose/profile/sharing inventory. `docs/handover/local_audit/file_inventory.csv` additionally lists every local file and sharing classification, including environments, backups and photographs; it is intentionally excluded from Git.

Core: offline EfficientNet and Sentence-BERT weights/tokenizer, canonical SVM category configuration/weights, both fitted PCAs, verified regression preprocessor/main/four-weekly models, original feature/temporal/uncertainty/inventory configs, aligned image/text arrays, historical catalog and sales profiles. The transformed-feature-name JSON under research_insights is a real runtime dependency. Research: the PCA/model-comparison evidence read by the Research view. Experimental: ALL Section 7 SHA256_MANIFEST entries, not just candidate NPZ/config, because verify_manifest checks every one of them. Tests/preservation: real fixture files and retained exports required by the existing suite.

All 44 originals remain unchanged locally. The source package contains hashes, not binary model/data files. The local Sentence-BERT card and upstream declare Apache-2.0; its separate partial runtime ZIP preserves the exact original folder tree, model card and Apache license. It contains no H&M-derived embeddings/data or learned project models. Other redistribution rights remain unverified, so a complete runtime ZIP is NOT automatically created. Obtain the original authorized private exports from the maintainer/Kaggle access process; do not retrain/reconstruct them from reports. Hashes establish baseline identity, not licensing or safe deserialization of arbitrary pickles.

## Historical photographs — separate child manifest

Authorized source: `updates/Lebsak_Historical_Thumbnails.zip`.

Expected SHA-256: `eb50038b9d359cd2e6369de8ab155557dd99cadf68c2e7820f89635e2080ccb4`.

Install only with authorization and original dataset terms reviewed. Copy the existing authorized ZIP locally; do not download full-size images. Preserve the original 105105-entry structure when extracting once to `assets/historical_catalog/`: catalog_images/, image_manifest.csv, missing_image_ids.csv, thumbnail_config.json, IMAGE_EXPORT_REPORT.json and README.md. The image_manifest is the authoritative child manifest for individual photograph sizes/hashes; preserve all ten-character IDs including leading zeros. 105100 photographs are available; 442 originals are missing. No photography or ZIP enters Git, even if the remote is private.

The existing `tests/phase05_package.py` verifies the supplied archive digest, CRCs, allowed paths, duplicate destinations, catalog IDs and thumbnail hashes/headers before activating its dedicated extraction directory. Use it only after authorized assets are present; it is not a downloader. Existing validated thumbnails should not be re-extracted or duplicated merely to prepare a repository. The embedded export report archive_verified=false was preserved; independent prior verification lives in local Phase 05 evidence.

Maintain a single extracted collection. The shared resolver is src/historical_images.py; historical views use components/historical_image.py. Standalone queries use original mmap representations for historical articles, not re-encoded thumbnails. Photographs do not alter temporal forecast evidence or automatically populate My Collection.

## Access and reproduction boundary

Owner-provided exports are the only verified route to the exact trained baseline. Kaggle notebook source (Sections1–8) is currently missing locally and must be exported by its owner. No promise is made that missing trained artifacts can be reproduced exactly without that source/environment; no reconstruction or training was performed. Future team members need their own authorized dataset access and license review before sharing derived data/models. No automatic cloud bucket, release upload, Git LFS transfer or external artifact hosting has been configured.
