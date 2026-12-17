# Mammoth-GEN replication audit

Date: 2026-12-17
Base branch: mammoth-deextinction
Replication branch: mammoth-gen-replication

## Scope recovered from the project history

Mammoth-GEN is an accession-driven comparative-protein workflow for selected woolly mammoth (Mammuthus primigenius) and Asian elephant (Elephas maximus) records. The intended stages are:

1. Curator-led NCBI protein accession discovery and validation.
2. Exact protein sequence retrieval with provenance.
3. Bidirectional BLASTP and reciprocal-best-hit candidate pairing.
4. MAFFT pairwise alignments.
5. Amino-acid substitution and alignment summary tables.
6. Evidence integration and transparent candidate ranking.
7. Figures, audit metadata and a Quarto manuscript draft.
8. Docker/Conda environment and Nextflow orchestration.
9. Optional SRA retrieval and separately configured nf-core/eager processing.
10. Local Streamlit interface and automated tests.

## Current repository state observed

- `mammoth-gen/main.nf`, `nextflow.config`, and `Dockerfile` exist.
- `scripts/run_comparative_pipeline.py` implements Entrez retrieval, reciprocal BLASTP, MAFFT, substitution reporting, ranking, figures, audit JSON and manuscript generation.
- `scripts/discover_accessions.py` produces candidate records for manual curation.
- `app.py` implements a local Streamlit interface.
- Ancient-read helper scripts and Quarto manuscript templates exist.
- `data/accessions.tsv` is header-only.
- `data/candidate_traits.tsv` contains a TRPV3 placeholder with no scored evidence or verified citation.
- The accession template contains placeholders, not verified biological accessions.
- No complete real-data execution can be claimed from the currently committed input manifest.

## Scientific and engineering risks requiring resolution

1. Retrieval currently trusts the manifest's species and gene labels. Validate returned NCBI organism, gene/product metadata, accession.version and sequence before accepting a record.
2. Require unique and complete manifest keys, valid two-taxon design, and at most one unambiguous record per species/gene unless a multi-copy analysis is explicitly selected.
3. Reciprocal best hits are candidate orthology evidence, not proof of one-to-one orthology. Report ties, competing hits, coverage, identity and e-value; do not overstate RBH.
4. Add alignment quality controls for gaps, ambiguous residues, low-complexity regions and comparable-site coverage. Preserve exact tool parameters.
5. Ensure gene-to-pair mapping is robust to identifier parsing and multiple records.
6. Ranking must expose weights, missingness, sensitivity analysis and evidence provenance. It is not a probability or causal effect.
7. Add deterministic synthetic fixtures and unit/integration tests. Synthetic fixtures must be labelled and must never be reported as mammoth findings.
8. Record input hashes, retrieval date, accession versions, command parameters, software versions and container identity in each run.
9. Validate Nextflow and container execution in CI or a reproducible test environment; configuration files alone do not prove execution.
10. Review Streamlit input validation, output isolation and failure handling before production use.

## Required validation gates

- **Gate A — manifest:** all accessions are curator-reviewed and resolve to the claimed taxa and proteins.
- **Gate B — retrieval:** sequences and metadata are reproducible and provenance is recorded.
- **Gate C — analysis:** BLASTP, RBH, MAFFT and substitution outputs pass unit and quality checks.
- **Gate D — ranking:** evidence weights and missing-data behaviour are tested; sensitivity is reported.
- **Gate E — workflow:** clean-environment Nextflow/container run succeeds from documented commands.
- **Gate F — publication:** manuscript tables and figures match run outputs; all claims and citations are reviewed.

## Reproduction status

The software workflow is present in the base branch and has been inspected. This branch records the replication baseline and the validation work still required. A real biological run remains blocked until verified mammoth and Asian elephant protein accessions and cited trait evidence are supplied.

Do not substitute BioProject or SRA run identifiers for protein accessions. Do not invent missing sequence records, trait scores, results or citations.
