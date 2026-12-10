# PaleoGene Atlas
**Comparative-genomics evidence workspace for candidate-gene prioritisation**

PaleoGene Atlas is an evidence-first research prototype. It organises orthology and trait evidence to investigate genes potentially relevant to extinct-species biology. It does not identify a definitive "de-extinction gene", reconstruct an extinct genome, or establish that a trait can be recreated.

## MVP
- Import candidate gene evidence from TSV.
- Calculate a configurable, explainable evidence score from orthology confidence, sequence conservation, trait association and evidence quality.
- Preserve evidence fields and provide a per-candidate score breakdown.
- Export ranked candidates as CSV.
- Synthetic example dataset for testing.

## Install
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
paleogene rank --input data/example_candidates.tsv --output outputs/ranked_candidates.csv
pytest
```

## Input schema
TSV columns: `gene_id`, `gene_name`, `orthology_confidence`, `sequence_identity`, `trait_support`, `evidence_quality`, `evidence_source`.

Scores are normalised to [0,1]. Sequence identity accepts 0–1 or 0–100. The score is a transparent heuristic, not a calibrated probability. Missing numeric evidence is treated as zero and flagged.

## Future data connectors
- Ensembl Compara: orthology and comparative genomics
- NCBI Datasets: genome and gene records
- UCSC Genome Browser: comparative genome tracks
- Zoonomia Project: mammalian comparative genomics

Orthology is not proof of identical function. Sequence similarity is not phenotype equivalence. Trait associations may be indirect, lineage-specific or confounded. Candidate rankings require expert review, primary-source verification and functional experiments. Example records are synthetic, not biological findings.

## Mammoth-GEN: comparative paleogenomics workflow

The `mammoth-gen/` directory contains the accession-driven woolly mammoth–Asian elephant comparative-protein workflow, including NCBI retrieval, reciprocal-best-hit BLASTP, MAFFT alignments, amino-acid substitution reporting, candidate evidence ranking, figures, a generated Quarto manuscript draft, and optional ancient-read helper scripts.

Start here: [Mammoth-GEN README](mammoth-gen/README.md).
