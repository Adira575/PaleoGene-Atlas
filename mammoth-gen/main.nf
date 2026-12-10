nextflow.enable.dsl=2

// MVP: reproducible evidence ranking on a curated TSV.
// This is not yet a raw-read or full comparative-sequence pipeline.
params.candidates = params.candidates ?: "${projectDir}/data/candidate_evidence.example.tsv"
params.outdir = params.outdir ?: "${projectDir}/results"

process RANK_CANDIDATES {
    tag "candidate evidence ranking"
    container 'python:3.12-slim'
    publishDir "${params.outdir}", mode: 'copy'

    input:
    path candidates
    path rank_script

    output:
    path 'ranked_candidates.tsv'
    path 'ranking_audit.json'

    script:
    """
    python ${rank_script} --input ${candidates} --output ranked_candidates.tsv --audit ranking_audit.json
    """
}

workflow {
    candidates_ch = Channel.fromPath(params.candidates, checkIfExists: true)
    rank_script_ch = Channel.value(file("${projectDir}/scripts/rank_candidates.py"))
    RANK_CANDIDATES(candidates_ch, rank_script_ch)
}
