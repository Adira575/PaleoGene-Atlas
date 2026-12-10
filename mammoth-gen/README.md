# Mammoth-GEN
**Integrated paleogenomics and de-extinction evidence workflow**

Mammoth-GEN is an accession-driven comparative-protein workflow for evaluating selected woolly mammoth (*Mammuthus primigenius*) protein records against Asian elephant (*Elephas maximus*) records. It automates NCBI protein retrieval, reciprocal-best-hit BLASTP, MAFFT alignment, amino-acid substitution extraction, evidence ranking, figures, audit metadata and a first-pass Quarto manuscript draft.

## Important data reality
NCBI BioProject **PRJNA31119** and **PRJDB4697** are sequencing projects, not nuclear reference-assembly accessions. The Asian elephant project **PRJDB9017** reports assembly **GCA_036984225.1**. A BioProject accession must not be passed as though it were a protein or assembly accession. This workflow deliberately requires explicit curator-reviewed protein accessions and does not invent mammoth nuclear protein records.

Verify records at NCBI: [PRJNA31119](https://www.ncbi.nlm.nih.gov/bioproject/31119), [PRJDB4697](https://www.ncbi.nlm.nih.gov/bioproject/527385), [PRJDB9017](https://www.ncbi.nlm.nih.gov/bioproject/PRJDB9017). NCBI Datasets documentation: [genome downloads](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/reference-docs/command-line/datasets/download/genome/) and [gene downloads](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/reference-docs/command-line/datasets/download/gene/).

## 1. Build the analysis container
From this directory:

```bash
docker build -t mammoth-gen:local .
```

## 2. Discover candidate protein records
NCBI search is a discovery aid, not automatic curation:

```bash
python scripts/discover_accessions.py --genes TRPV3 --email YOUR_EMAIL --output accession_candidates.tsv
```

Check every result's organism, gene, sequence, accession.version, source publication and record page. Copy verified accessions into `data/accessions.tsv` following `data/accessions.template.tsv`. The current `data/accessions.tsv` is intentionally header-only until verified accessions are supplied. Do not enter PRJNA/PRJDB project IDs in the protein accession field.

Complete `data/candidate_traits.tsv` with evidence values on a 0–1 scale and primary-source citations. Leave unknown values blank rather than guessing.

## 3. Run the comparative analysis
Set an NCBI contact email, then run:

```bash
export NCBI_EMAIL="you@example.org"
nextflow run main.nf -profile docker
```

Or pass `--email YOUR_EMAIL`. The container image must first be built locally. Results are published under `results/` and include:
- Retrieved FASTA records and sequence provenance
- BLASTP reciprocal-best-hit candidate pairs
- MAFFT alignments and alignment summaries
- Amino-acid substitutions with alignment and ungapped positions
- Candidate evidence rankings with missing-evidence flags
- PNG figures and an analysis audit JSON
- `manuscript_draft.qmd`, populated with the actual run counts and candidate table

Render the generated draft after installing Quarto:

```bash
quarto render results/manuscript_draft.qmd --to docx
quarto render results/manuscript_draft.qmd --to html
```

## 4. Optional ancient raw-read workflow
A separate helper downloads selected SRA run accessions using SRA Toolkit:

```bash
cp data/sra_runs.template.txt data/sra_runs.txt
# Add one verified SRR run accession per line after reviewing sample metadata.
bash scripts/download_sra_runs.sh data/sra_runs.txt
```

Raw-read analysis is deliberately separate from the protein comparison. Prepare and validate an nf-core/eager samplesheet, choose a biologically justified reference, then set a reviewed pipeline release:

```bash
export EAGER_REVISION="REVIEWED_RELEASE_TAG"
bash scripts/run_eager.sh samplesheet.csv reference.fa eager_results
```

Ancient-DNA damage, contamination, coverage, duplicate handling, mapping bias and reference choice must be assessed. Mapping mammoth reads to an elephant reference does not automatically produce unbiased mammoth genotypes.

## Analysis logic and limitations
1. Fetch exact protein accessions from NCBI Entrez.
2. Run BLASTP in both directions and retain reciprocal best hits (RBHs).
3. Align RBH pairs using MAFFT.
4. Enumerate amino-acid differences at alignment columns and ungapped positions.
5. Combine orthology-candidate status, sequence identity and curator-provided trait/evidence values using a transparent weighted heuristic.

An RBH is a candidate orthology relationship, not proof of one-to-one orthology. Gene-family duplication, missing taxa and sequence divergence can confound it. Protein substitutions are not proof of adaptive function. The ranking is not a probability, causal effect or genome-engineering prescription.

The current pipeline does not perform raw-read authentication, de novo mammoth assembly, population-genetic inference, structural impact prediction or experimental validation. Those require separate, explicitly documented analyses.

## Publication package
- Manuscript draft generated from real pipeline outputs: `results/manuscript_draft.qmd`
- Human-editable article template: `manuscript/manuscript.qmd`
- Cover letter starter: `manuscript/cover_letter_template.md`
- Submission checklist: `manuscript/submission_checklist.md`

The manuscript is a draft, not an automatically validated paper. Check every accession, result, citation, figure, author statement and journal policy. No automated system can guarantee peer-review acceptance or submit on the authors' behalf without their approval.

## Reproducibility
Record the repository commit, input manifests, exact accession versions, retrieval date, primary source, container build, tool versions and parameters. The CI workflow checks Python syntax and unit tests; it does not validate biological conclusions.
