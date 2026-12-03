import csv
REQUIRED = {"gene_id","gene_name","orthology_confidence","sequence_identity","trait_support","evidence_quality","evidence_source"}

def read_candidates(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing: raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
        return list(reader)

def write_ranked(path, rows):
    fields = ["rank","gene_id","gene_name","score","components","missing_evidence","evidence_source"]
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader()
        for rank, row in enumerate(rows,1): writer.writerow({**row,"rank":rank})
