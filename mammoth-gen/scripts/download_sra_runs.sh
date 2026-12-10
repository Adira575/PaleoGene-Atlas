#!/usr/bin/env bash
set -euo pipefail
RUN_LIST="${1:-data/sra_runs.txt}"
OUTDIR="${2:-data/raw_reads}"
mkdir -p "$OUTDIR"
command -v prefetch >/dev/null || { echo "Install SRA Toolkit (prefetch, fasterq-dump) first." >&2; exit 2; }
command -v fasterq-dump >/dev/null || { echo "Install SRA Toolkit (prefetch, fasterq-dump) first." >&2; exit 2; }
while IFS= read -r run || [[ -n "$run" ]]; do
  [[ -z "$run" || "$run" =~ ^# ]] && continue
  echo "Downloading $run"
  prefetch "$run" --output-directory "$OUTDIR"
  fasterq-dump "$OUTDIR/$run/$run.sra" --outdir "$OUTDIR" --split-files --threads 4
  gzip -f "$OUTDIR/$run"_*.fastq 2>/dev/null || true
done < "$RUN_LIST"
echo "Raw reads saved under $OUTDIR. Create and validate an nf-core/eager samplesheet before mapping."
