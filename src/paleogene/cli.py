import argparse, json
from .io import read_candidates, write_ranked
from .scoring import score_candidate

def main():
    parser = argparse.ArgumentParser(prog="paleogene")
    sub = parser.add_subparsers(dest="cmd", required=True)
    rank = sub.add_parser("rank"); rank.add_argument("--input", required=True); rank.add_argument("--output", required=True)
    args = parser.parse_args()
    rows = []
    for item in read_candidates(args.input):
        result = score_candidate(item)
        rows.append({"gene_id": item["gene_id"], "gene_name": item["gene_name"], "score": result["score"],
            "components": json.dumps(result["components"]), "missing_evidence": ";".join(result["missing_evidence"]),
            "evidence_source": result["evidence_source"]})
    rows.sort(key=lambda x: x["score"], reverse=True)
    write_ranked(args.output, rows)
    print(f"Ranked {len(rows)} candidates -> {args.output}")
if __name__ == "__main__": main()
