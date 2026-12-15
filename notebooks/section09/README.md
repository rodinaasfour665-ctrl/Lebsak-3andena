# Section 9 — Advanced Computer Vision (proposed)

Keep Sections 1–8 intact. Append future authorized experiments as Section 9 in the real exported notebook, or in a separate versioned notebook referencing its exact baseline.

Proposals: garment segmentation; background-aware palettes/features; attribute recognition; improved category classification; explainability; visual retrieval evaluation.

Use the frozen EfficientNet-B0/SVM baseline and article-ID aligned historical arrays for comparison. Evaluate classification with product-family-disjoint splits and macro/per-class metrics; evaluate retrieval with labeled relevance queries, modality/missing-image strata and self-exclusion. Report segmentation/background failure cases and latency/memory. SVM scores are not probabilities.

Segmentation changes the input distribution even if the embedding stays 1,280-dimensional. A new encoder is not a drop-in replacement for the existing fitted SVM, 256-dimensional image PCA or 437/594-feature forecaster. Keep experiments parallel and versioned; do not overwrite artifacts, embeddings or temporal evidence. Any new forecasting integration needs separate authorization and parity/evaluation approval. Nothing in this document authorizes training in the current packaging task.
