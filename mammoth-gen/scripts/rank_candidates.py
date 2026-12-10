#!/usr/bin/env python3
"""Rank curated candidate-gene evidence; scores are heuristics, not probabilities."""
import argparse, csv, json
from pathlib import Path

WEIGHTS = {"orthology_confidence": 0.30, "sequence_identity": 0.20,
           "trait_support": 0.30, "evidence_quality": 0.20}
REQUIRED = ["gene_id", "gene_name", *WEIGHTS, "evidence_source"]

def parse_score(value, field, row_number):
    if value is None or value.strip() == "":
        return None
    try:
        score = float(value)
    except ValueError as exc:
        raise ValueError(f"Row {row_number}: {field} must be numeric") from exc
    if field == "sequence_identity" and 1 < score <= 100:
        score /= 100.0
    if not 0 <= score <= 1:
        raise ValueError(f"Row {row_number}: {field} must be 0–1 (or percent for identity)")
    return score

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True); p.add_argument("--output", required=True)
    p.add_argument("--audit", required=True); a = p.parse_args()
    rows = []
    with open(a.input, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing: raise SystemExit("Missing columns: " + ", ".join(missing))
        for n, row in enumerate(reader, 2):
            vals = {k: parse_score(row.get(k, ""), k, n) for k in WEIGHTS}
            missing_vals = [k for k, v in vals.items() if v is None]
            denom = sum(WEIGHTS[k] for k, v in vals.items() if v is not None)
            score = sum(WEIGHTS[k]*v for k, v in vals.items() if v is not None)/denom if denom else None
            row.update({k+"_normalised": "" if v is None else f"{v:.6f}" for k,v in vals.items()})
            row["evidence_score"] = "" if score is None else f"{score:.6f}"
            row["missing_evidence_fields"] = ";".join(missing_vals)
            row["score_is_complete"] = str(not missing_vals).lower()
            rows.append(row)
    rows.sort(key=lambda r: float(r["evidence_score"]) if r["evidence_score"] else -1, reverse=True)
    for i, row in enumerate(rows, 1): row["rank"] = i
    fields = list(rows[0]) if rows else REQUIRED + [k+"_normalised" for k in WEIGHTS] + ["evidence_score","missing_evidence_fields","score_is_complete","rank"]
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    with open(a.output, "w", newline="", encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=fields, delimiter="\t"); w.writeheader(); w.writerows(rows)
    audit = {"n_candidates":len(rows), "weights":WEIGHTS,
             "method":"weighted mean over available evidence; missing fields are flagged",
             "interpretation":"Heuristic evidence-organising score, not a probability or proof of adaptive function.",
             "synthetic_data_warning":any("SYNTHETIC_TEST_ONLY" in r.get("evidence_source","") for r in rows)}
    Path(a.audit).write_text(json.dumps(audit, indent=2)+"\n", encoding="utf-8")

if __name__ == "__main__": main()
