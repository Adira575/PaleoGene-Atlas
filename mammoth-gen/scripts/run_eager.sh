#!/usr/bin/env bash
set -euo pipefail
SAMPLESHEET="${1:?Usage: run_eager.sh samplesheet.csv reference.fa output_dir}"
REFERENCE="${2:?Usage: run_eager.sh samplesheet.csv reference.fa output_dir}"
OUTDIR="${3:?Usage: run_eager.sh samplesheet.csv reference.fa output_dir}"
: "${EAGER_REVISION:?Set EAGER_REVISION to a reviewed nf-core/eager release/tag}"
nextflow run nf-core/eager -r "$EAGER_REVISION" -profile docker \
  --input "$SAMPLESHEET" --fasta "$REFERENCE" --outdir "$OUTDIR"
