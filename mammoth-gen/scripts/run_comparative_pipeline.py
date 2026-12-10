#!/usr/bin/env python3
"""Accession-driven protein comparison. All results are conditional on curated input accessions."""
import argparse, csv, json, os, re, subprocess, sys
from pathlib import Path
from collections import defaultdict
from Bio import Entrez, SeqIO
from Bio.SeqRecord import SeqRecord
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def read_tsv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def run(cmd, **kwargs):
    subprocess.run(cmd, check=True, text=True, **kwargs)

def fetch_records(rows, outdir, email):
    Entrez.email=email
    seqdir=outdir/"sequences"; seqdir.mkdir(parents=True,exist_ok=True)
    records=[]; provenance=[]
    for row in rows:
        acc=row["protein_accession"].strip()
        if not acc or "REPLACE_" in acc:
            continue
        handle=Entrez.efetch(db="protein",id=acc,rettype="fasta",retmode="text")
        rec=SeqIO.read(handle,"fasta"); handle.close()
        if len(rec.seq)==0: raise ValueError(f"Empty sequence for {acc}")
        species=row["species"].strip()
        gene=row["gene_name"].strip()
        safe="__".join(re.sub(r"[^A-Za-z0-9_.-]","_",x) for x in (species,gene,acc))
        rec.id=safe; rec.name=safe; rec.description=f"{species} {gene} {acc}"
        records.append((species,gene,rec))
        provenance.append({"species":species,"gene_name":gene,"protein_accession":acc,
                           "database":row.get("database",""),"evidence_source":row.get("evidence_source",""),
                           "sequence_length_aa":len(rec.seq),"retrieval_method":"NCBI Entrez protein efetch"})
    if not records:
        raise ValueError("No verified accessions were supplied. Curate data/accessions.template.tsv into data/accessions.tsv.")
    for species in sorted({x[0] for x in records}):
        safe=re.sub(r"[^A-Za-z0-9_.-]","_",species)
        SeqIO.write([r for s,g,r in records if s==species],seqdir/f"{safe}.faa","fasta")
    pd.DataFrame(provenance).to_csv(outdir/"sequence_provenance.tsv",sep="\t",index=False)
    return records

def blast_reciprocal(records,outdir):
    species=sorted({x[0] for x in records})
    if len(species)!=2: raise ValueError(f"Exactly two species are required; found {species}")
    seqdir=outdir/"sequences"
    fasta={s:seqdir/(re.sub(r"[^A-Za-z0-9_.-]","_",s)+".faa") for s in species}
    dbdir=outdir/"blastdb"; dbdir.mkdir(exist_ok=True)
    for s in species:
        run(["makeblastdb","-parse_seqids","-in",str(fasta[s]),"-dbtype","prot","-out",str(dbdir/safe_name(s))],stdout=subprocess.DEVNULL)
    hits={}
    for q,t in [(species[0],species[1]),(species[1],species[0])]:
        out=outdir/f"blast_{safe_name(q)}_vs_{safe_name(t)}.tsv"
        run(["blastp","-query",str(fasta[q]),"-db",str(dbdir/safe_name(t)),
             "-outfmt","6 qseqid sseqid pident length evalue bitscore","-max_target_seqs","20",
             "-out",str(out)])
        best={}
        if out.exists():
            for line in out.read_text().splitlines():
                c=line.split("\t")
                if len(c)<6: continue
                qid,sid=c[0],c[1]; score=float(c[5])
                if qid not in best or score>best[qid][1]: best[qid]=(sid,score,float(c[2]))
        hits[(q,t)]=best
    reciprocal=[]
    for qid,(sid,score,pident) in hits[(species[0],species[1])].items():
        back=hits[(species[1],species[0])].get(sid)
        if back and back[0]==qid:
            reciprocal.append({"species_a":species[0],"protein_a":qid,
                               "species_b":species[1],"protein_b":sid,
                               "blast_percent_identity":pident,"bitscore":score,
                               "orthology_method":"reciprocal best BLASTP hit"})
    pd.DataFrame(reciprocal).to_csv(outdir/"ortholog_pairs.tsv",sep="\t",index=False)
    return reciprocal

def safe_name(s): return re.sub(r"[^A-Za-z0-9_.-]","_",s)

def align_and_call(records,pairs,outdir):
    byid={r.id:(s,g,r) for s,g,r in records}
    adir=outdir/"alignments"; adir.mkdir(exist_ok=True)
    variants=[]; alignstats=[]
    for i,pair in enumerate(pairs,1):
        a,b=pair["protein_a"],pair["protein_b"]
        if a not in byid or b not in byid: continue
        fa=adir/f"pair_{i}.input.faa"; aln=adir/f"pair_{i}.aligned.faa"
        SeqIO.write([byid[a][2],byid[b][2]],fa,"fasta")
        run(["mafft","--auto","--quiet",str(fa)],stdout=open(aln,"w",encoding="utf-8"))
        ar=list(SeqIO.parse(aln,"fasta"))
        if len(ar)!=2: continue
        seq1,seq2=str(ar[0].seq),str(ar[1].seq); pos1=pos2=0; diffs=0; comparable=0
        for col,(x,y) in enumerate(zip(seq1,seq2),1):
            if x!="-": pos1+=1
            if y!="-": pos2+=1
            if x!="-" and y!="-":
                comparable+=1
                if x!=y:
                    diffs+=1
                    variants.append({"gene_name":byid[a][1],"protein_a":a,"protein_b":b,
                                     "alignment_column":col,"position_species_a":pos1,
                                     "position_species_b":pos2,"residue_species_a":x,
                                     "residue_species_b":y,"change":f"{x}{pos1}{y}"})
        alignstats.append({"protein_a":a,"protein_b":b,"comparable_sites":comparable,
                           "amino_acid_differences":diffs,
                           "pairwise_identity":(comparable-diffs)/comparable if comparable else None,
                           "alignment_file":str(aln.relative_to(outdir))})
    pd.DataFrame(variants,columns=["gene_name","protein_a","protein_b","alignment_column","position_species_a","position_species_b","residue_species_a","residue_species_b","change"]).to_csv(outdir/"amino_acid_substitutions.tsv",sep="\t",index=False)
    pd.DataFrame(alignstats).to_csv(outdir/"alignment_summary.tsv",sep="\t",index=False)
    return variants,alignstats

def rank_candidates(pairs,alignstats,traits,outdir):
    pair_by_gene={}
    # Pair records are mapped to gene symbols using the sequence ID format species|gene|accession.
    for p in pairs:
        parts=p["protein_a"].split("__")
        gene=parts[1] if len(parts)>1 else p["protein_a"]
        pair_by_gene[gene]=p
    align_by_pair={(x["protein_a"],x["protein_b"]):x for x in alignstats}
    output=[]
    for t in traits:
        gene=t["gene_name"]
        pair=pair_by_gene.get(gene)
        aln=align_by_pair.get((pair["protein_a"],pair["protein_b"])) if pair else None
        identity=aln.get("pairwise_identity") if aln else None
        orthology=1.0 if pair else None
        trait_support=parse_optional(t.get("trait_support",""))
        quality=parse_optional(t.get("evidence_quality",""))
        fields={"rbh_support":orthology,"sequence_identity":identity,
                "trait_support":trait_support,"evidence_quality":quality}
        weights={"rbh_support":0.30,"sequence_identity":0.20,
                 "trait_support":0.30,"evidence_quality":0.20}
        den=sum(weights[k] for k,v in fields.items() if v is not None)
        score=sum(weights[k]*v for k,v in fields.items() if v is not None)/den if den else None
        output.append({"gene_name":gene,"trait":t.get("trait",""),**fields,
                       "evidence_score":score,
                       "missing_evidence":";".join(k for k,v in fields.items() if v is None),
                       "evidence_source":t.get("evidence_source",""),
                       "interpretation":"heuristic evidence ranking; not a probability or causal effect"})
    df=pd.DataFrame(output).sort_values("evidence_score",ascending=False,na_position="last")
    df.to_csv(outdir/"candidate_rankings.tsv",sep="\t",index=False)
    return df

def parse_optional(x):
    if x is None or str(x).strip()=="": return None
    v=float(x)
    if not 0<=v<=1: raise ValueError(f"Evidence scores must be 0–1, got {x}")
    return v

def make_figures(variants,ranked,outdir):
    fdir=outdir/"figures"; fdir.mkdir(exist_ok=True)
    if len(ranked):
        d=ranked.dropna(subset=["evidence_score"])
        if len(d):
            fig,ax=plt.subplots(figsize=(8,max(3,0.45*len(d))))
            ax.barh(d["gene_name"],d["evidence_score"]); ax.set_xlim(0,1)
            ax.set_xlabel("Evidence integration score (heuristic)")
            ax.set_title("Candidate evidence ranking")
            fig.tight_layout(); fig.savefig(fdir/"candidate_ranking.png",dpi=220); plt.close(fig)
    if variants:
        df=pd.DataFrame(variants)
        counts=df.groupby("gene_name").size().sort_values()
        fig,ax=plt.subplots(figsize=(7,max(3,0.45*len(counts))))
        counts.plot(kind="barh",ax=ax); ax.set_xlabel("Amino-acid differences in aligned RBH pairs")
        ax.set_title("Observed substitutions in analysed protein pairs")
        fig.tight_layout(); fig.savefig(fdir/"substitution_counts.png",dpi=220); plt.close(fig)


def generate_manuscript(outdir, audit, variants, alignstats, ranked):
    """Create a factual draft populated only from this run's output artifacts."""
    lines = [
        "---",
        'title: "Comparative paleogenomic prioritization of mammoth-associated protein variants"',
        'subtitle: "Automatically generated draft; author review required"',
        "format:",
        "  docx: default",
        "  html: default",
        "---",
        "",
        "# Abstract",
        "",
        f"This analysis retrieved {audit['retrieved_protein_records']} curator-specified protein records and identified {audit['reciprocal_best_hit_pairs']} reciprocal-best-hit protein pairs across the two input taxa. MAFFT alignments yielded {audit['amino_acid_substitutions']} amino-acid differences across {audit['aligned_pairs']} aligned pairs. These are descriptive computational outputs conditional on the supplied accession manifest; they do not establish adaptive causality or de-extinction feasibility. Complete the abstract after expert review.",
        "",
        "# Introduction",
        "",
        "The woolly mammoth (*Mammuthus primigenius*) provides a model for investigating evolutionary adaptation using ancient genomic evidence. Comparative analysis with living elephant relatives can prioritize hypotheses for further functional study. This workflow evaluates selected protein accessions and does not reconstruct a complete extinct genome.",
        "",
        "# Materials and methods",
        "",
        "## Sequence acquisition",
        "",
        "Protein sequences were retrieved from NCBI Entrez using the exact accessions supplied in the curator-reviewed manifest. Accession, source and sequence length are recorded in sequence_provenance.tsv.",
        "",
        "## Orthology candidate identification",
        "",
        "Protein sequences were searched in both directions using BLASTP. Reciprocal best hits were retained as candidate orthologous pairs. Reciprocal best hits are a heuristic and do not by themselves prove one-to-one orthology.",
        "",
        "## Alignment and substitutions",
        "",
        "Candidate pairs were aligned using MAFFT. Amino-acid differences were enumerated at alignment columns and ungapped sequence positions. See alignment_summary.tsv and amino_acid_substitutions.tsv.",
        "",
        "## Evidence prioritization",
        "",
        "Candidate evidence scores combine reciprocal-best-hit (RBH) presence as a binary support indicator, pairwise sequence identity and curator-provided trait/evidence values using a transparent weighted mean over available fields. Missing fields are reported. Scores are heuristic summaries, not probabilities or estimates of causal effects.",
        "",
        "# Results",
        "",
        f"The run processed **{audit['retrieved_protein_records']}** protein accessions, retained **{audit['reciprocal_best_hit_pairs']}** reciprocal-best-hit pairs and reported **{audit['amino_acid_substitutions']}** amino-acid differences. {audit['aligned_pairs']} protein pairs were aligned.",
        "",
        "## Candidate evidence ranking",
        "",
        "| Gene | Trait | RBH support | Identity | Trait support | Evidence quality | Heuristic score |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for _, row in ranked.iterrows():
        def fmt(v):
            return "NA" if pd.isna(v) else f"{float(v):.3f}"
        lines.append("| " + " | ".join([
            str(row.get("gene_name","")), str(row.get("trait","")).replace("|","/"),
            fmt(row.get("rbh_support")), fmt(row.get("sequence_identity")),
            fmt(row.get("trait_support")), fmt(row.get("evidence_quality")),
            fmt(row.get("evidence_score"))
        ]) + " |")
    lines += [
        "",
        "## Figures",
        "",
        "![Candidate evidence ranking](figures/candidate_ranking.png)",
        "",
        "![Observed amino-acid differences](figures/substitution_counts.png)",
        "",
        "# Discussion",
        "",
        "These outputs describe sequence relationships within the supplied accession panel. A reciprocal best hit and an amino-acid substitution are not proof that a variant caused cold adaptation. Interpretation requires primary-source verification, broader taxon sampling, ancestral-state reconstruction where possible, domain/structure context, population-level evidence and functional validation.",
        "",
        "# Limitations",
        "",
        "The analysis is limited to the curated protein accessions supplied by the researcher. It does not authenticate ancient DNA, estimate contamination, call variants from raw reads, resolve paralogy comprehensively, or model phenotype. Accession selection and trait evidence require expert curation. Missing mammoth protein records cannot be replaced by treating SRA BioProject identifiers as protein accessions.",
        "",
        "# Data and code availability",
        "",
        "The workflow, parameters and generated tables should be archived with the exact repository commit. The input accession manifest and source records should accompany any publication.",
        "",
        "# Author review required",
        "",
        "Verify all accessions, citations, gene identities, alignments, scores, figures and interpretations before submission. This automatically generated draft is not a validated manuscript.",
        ""
    ]
    (outdir/"manuscript_draft.qmd").write_text("\n".join(lines), encoding="utf-8")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--accessions",default="data/accessions.tsv")
    p.add_argument("--traits",default="data/candidate_traits.tsv")
    p.add_argument("--email",required=True)
    p.add_argument("--outdir",default="results")
    a=p.parse_args(); out=Path(a.outdir); out.mkdir(parents=True,exist_ok=True)
    rows=read_tsv(a.accessions)
    traits=read_tsv(a.traits)
    records=fetch_records(rows,out,a.email)
    pairs=blast_reciprocal(records,out)
    variants,alignstats=align_and_call(records,pairs,out)
    ranked=rank_candidates(pairs,alignstats,traits,out)
    make_figures(variants,ranked,out)
    audit={"retrieved_protein_records":len(records),"reciprocal_best_hit_pairs":len(pairs),
           "amino_acid_substitutions":len(variants),"aligned_pairs":len(alignstats),
           "warning":"Outputs depend on manually curated accession records. No nuclear mammoth reference assembly is inferred from SRA BioProject accessions.",
           "ranking":"Heuristic evidence summary, not a calibrated probability or demonstration of adaptive causality."}
    (out/"analysis_audit.json").write_text(json.dumps(audit,indent=2)+"\n")
    generate_manuscript(out,audit,variants,alignstats,ranked)
    print(json.dumps(audit,indent=2))

if __name__=="__main__": main()
