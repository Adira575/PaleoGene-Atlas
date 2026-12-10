#!/usr/bin/env python3
"""Local Streamlit interface for the Mammoth-GEN comparative protein workflow."""
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / "scripts" / "run_comparative_pipeline.py"
RESULTS = ROOT / "results"
ACCESSION_COLUMNS = ["species", "gene_name", "protein_accession", "database", "evidence_source"]

st.set_page_config(page_title="Mammoth-GEN", page_icon="🦣", layout="wide")
st.title("🦣 Mammoth-GEN")
st.caption("Local comparative paleogenomics workspace · research outputs require scientific review")

with st.sidebar:
    st.header("Run configuration")
    email = st.text_input("NCBI contact email", help="Required by NCBI Entrez. Used for sequence retrieval.")
    st.info("The analysis uses the accession manifest you provide. It does not discover or validate biological claims automatically.")

st.subheader("1. Prepare input data")
st.markdown("Upload a curator-reviewed tab-separated accession manifest. It must contain exactly two species and valid **protein** accessions.")
template = ROOT / "data" / "accessions.template.tsv"
if template.exists():
    st.download_button("Download accession template", template.read_bytes(), "accessions.template.tsv", "text/tab-separated-values")

uploaded = st.file_uploader("Accession manifest (.tsv)", type=["tsv"])
traits_upload = st.file_uploader("Optional candidate trait evidence (.tsv)", type=["tsv"])
if uploaded:
    try:
        accessions = pd.read_csv(uploaded, sep="\t", dtype=str).fillna("")
        missing = [c for c in ACCESSION_COLUMNS if c not in accessions.columns]
        if missing:
            st.error("Missing required columns: " + ", ".join(missing))
        else:
            st.dataframe(accessions, use_container_width=True)
            st.write(f"{len(accessions)} manifest rows · {accessions['species'].nunique()} distinct species")
    except Exception as exc:
        st.error(f"Could not read accession manifest: {exc}")

st.subheader("2. Check local analysis tools")
checks = {
    "BLASTP": ["blastp", "-version"],
    "makeblastdb": ["makeblastdb", "-version"],
    "MAFFT": ["mafft", "--version"],
}
cols = st.columns(3)
tools_ready = True
for col, (name, command) in zip(cols, checks.items()):
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=15)
        ok = proc.returncode == 0
        tools_ready = tools_ready and ok
        col.metric(name, "Available" if ok else "Not available")
    except (FileNotFoundError, subprocess.TimeoutExpired):
        tools_ready = False
        col.metric(name, "Not installed")

st.subheader("3. Run comparative analysis")
st.warning("Only run this with reviewed accessions from the correct taxa. A successful computation does not establish orthology, adaptation, or de-extinction feasibility.")
if st.button("Run Mammoth-GEN", type="primary", disabled=not (uploaded and email.strip() and tools_ready)):
    try:
        accessions = pd.read_csv(uploaded, sep="\t", dtype=str).fillna("")
        missing = [c for c in ACCESSION_COLUMNS if c not in accessions.columns]
        if missing:
            st.error("Missing required columns: " + ", ".join(missing))
            st.stop()
        if accessions["species"].nunique() != 2:
            st.error("The current workflow requires exactly two species in the manifest.")
            st.stop()
        RESULTS.mkdir(exist_ok=True)
        accessions.to_csv(RESULTS / "accessions.input.tsv", sep="\t", index=False)
        trait_path = ROOT / "data" / "candidate_traits.tsv"
        if traits_upload is not None:
            traits = pd.read_csv(traits_upload, sep="\t", dtype=str).fillna("")
            traits.to_csv(RESULTS / "candidate_traits.input.tsv", sep="\t", index=False)
            trait_path = RESULTS / "candidate_traits.input.tsv"
        command = [
            sys.executable, str(SCRIPT),
            "--accessions", str(RESULTS / "accessions.input.tsv"),
            "--traits", str(trait_path),
            "--email", email.strip(),
            "--outdir", str(RESULTS),
        ]
        with st.spinner("Retrieving sequences and running BLASTP, MAFFT and downstream summaries..."):
            proc = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        if proc.returncode != 0:
            st.error("Analysis failed. Review the diagnostic output below.")
            st.code((proc.stderr or proc.stdout)[-12000:])
        else:
            st.success("Pipeline completed. Review the outputs and scientific caveats.")
            st.code(proc.stdout)
            st.rerun()
    except Exception as exc:
        st.exception(exc)

st.subheader("4. Results")
if RESULTS.exists():
    for filename, label in [
        ("analysis_audit.json", "Run audit"),
        ("sequence_provenance.tsv", "Sequence provenance"),
        ("ortholog_pairs.tsv", "Reciprocal-best-hit pairs"),
        ("alignment_summary.tsv", "Alignment summary"),
        ("amino_acid_substitutions.tsv", "Amino-acid substitutions"),
        ("candidate_rankings.tsv", "Candidate evidence rankings"),
    ]:
        path = RESULTS / filename
        if path.exists():
            with st.expander(label, expanded=(filename == "analysis_audit.json")):
                if path.suffix == ".tsv":
                    try:
                        st.dataframe(pd.read_csv(path, sep="\t"), use_container_width=True)
                    except pd.errors.EmptyDataError:
                        st.info("This output is empty for the current run.")
                else:
                    st.code(path.read_text(encoding="utf-8"), language="json")
    figures = RESULTS / "figures"
    if figures.exists():
        for path in sorted(figures.glob("*.png")):
            st.image(str(path), caption=path.stem.replace("_", " ").title(), use_container_width=True)
    if any(RESULTS.iterdir()):
        archive = RESULTS / "mammoth_gen_results.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in RESULTS.rglob("*"):
                if path.is_file() and path != archive:
                    zf.write(path, path.relative_to(RESULTS))
        st.download_button("Download all results (.zip)", archive.read_bytes(), "mammoth_gen_results.zip", "application/zip")

st.divider()
st.caption("Research software, not clinical or conservation decision support. Verify accession provenance, taxonomic identity, alignments, and interpretations independently before publication.")
