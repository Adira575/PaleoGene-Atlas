# Mammoth-GEN
**Integrated paleogenomics and de-extinction evidence workflow**

A reproducible research scaffold for comparing published woolly mammoth (*Mammuthus primigenius*) genomic evidence with Asian elephant (*Elephas maximus*) reference data. It does not reconstruct an extinct genome or establish that a trait can be recreated.

## Research question
Which mammoth-associated sequence differences have sufficient orthology, sequence, evolutionary and functional evidence to merit further experimental investigation as candidate cold-adaptation variants?

## MVP
This first version runs a transparent evidence-ranking workflow on a curated TSV. It is not yet a raw-read or complete comparative-sequence pipeline. The example input is synthetic and must never be reported as biological evidence.

## Quick start
Requires Java, Nextflow and Docker (or a supported container runtime).

```bash
nextflow run main.nf -profile docker
```

Use a curated evidence table:
```bash
nextflow run main.nf -profile docker --candidates data/candidate_evidence.tsv
```

## Input schema
TSV columns: `gene_id`, `gene_name`, `orthology_confidence`, `sequence_identity`, `trait_support`, `evidence_quality`, `evidence_source`. Numeric values are 0–1; sequence identity may be 0–100. Missing evidence is flagged.

## Planned extensions
1. Verified accession-based sequence retrieval and provenance manifest.
2. Orthologue-aware protein alignment and substitution extraction.
3. Reference-coordinate-aware variant annotation.
4. Version-pinned ancient-read processing using nf-core/eager.
5. Conservation and functional annotation with source/version tracking.
6. Quarto manuscript rendering from actual results.
7. Automated tests, CI and reproducibility report.

## Scientific safeguards
The score is an explainable heuristic, not a probability or proof of adaptive function. Orthology does not establish identical function; sequence similarity does not establish phenotype equivalence. Ancient-DNA damage, contamination, coverage and mapping quality must be considered. Every Results claim must be generated from verified data.

## Publication ethics
This repository can prepare manuscript drafts and submission materials, but cannot certify validity, invent results, guarantee acceptance or submit without author review.
