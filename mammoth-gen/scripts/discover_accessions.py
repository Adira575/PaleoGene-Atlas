#!/usr/bin/env python3
"""Find candidate NCBI protein records for manual curation; never auto-selects accessions."""
import argparse, csv, time
from Bio import Entrez

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--genes",default="TRPV3")
    p.add_argument("--email",required=True,help="NCBI requires a contact email")
    p.add_argument("--output",default="accession_candidates.tsv")
    p.add_argument("--retmax",type=int,default=20)
    a=p.parse_args()
    Entrez.email=a.email
    species=["Mammuthus primigenius","Elephas maximus"]
    rows=[]
    for organism in species:
        for gene in [x.strip() for x in a.genes.split(",") if x.strip()]:
            term=f'"{gene}"[Gene Name] AND "{organism}"[Organism]'
            try:
                h=Entrez.esearch(db="protein",term=term,retmax=a.retmax)
                ids=Entrez.read(h)["IdList"]; h.close()
                if ids:
                    h=Entrez.esummary(db="protein",id=",".join(ids),retmode="xml")
                    records=Entrez.read(h); h.close()
                    for rec in records:
                        rows.append({"organism":organism,"gene_query":gene,
                                     "accession":rec.get("AccessionVersion",""),
                                     "title":rec.get("Title",""),
                                     "manual_review_required":"YES"})
                else:
                    rows.append({"organism":organism,"gene_query":gene,"accession":"",
                                 "title":"No protein record returned by this query",
                                 "manual_review_required":"YES"})
            except Exception as e:
                rows.append({"organism":organism,"gene_query":gene,"accession":"",
                             "title":f"NCBI query error: {e}","manual_review_required":"YES"})
            time.sleep(0.4)
    with open(a.output,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["organism","gene_query","accession","title","manual_review_required"],delimiter="\t")
        w.writeheader(); w.writerows(rows)
    print(f"Wrote {len(rows)} candidate records to {a.output}. Curate and verify each record before analysis.")

if __name__=="__main__": main()
