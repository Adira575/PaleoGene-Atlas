#!/usr/bin/env bash
set -euo pipefail
QMD="${1:-results/manuscript_draft.qmd}"
command -v quarto >/dev/null || { echo "Install Quarto CLI first: https://quarto.org/docs/get-started/" >&2; exit 2; }
[[ -f "$QMD" ]] || { echo "Manuscript draft not found: $QMD. Run the comparative workflow first." >&2; exit 2; }
quarto render "$QMD" --to docx
quarto render "$QMD" --to html
