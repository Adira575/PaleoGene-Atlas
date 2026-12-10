nextflow.enable.dsl=2

params.accessions = params.accessions ?: "${projectDir}/data/accessions.tsv"
params.traits = params.traits ?: "${projectDir}/data/candidate_traits.tsv"
params.email = params.email ?: System.getenv('NCBI_EMAIL')
params.outdir = params.outdir ?: "${projectDir}"

process RUN_COMPARATIVE_PIPELINE {
    tag "NCBI accession retrieval, BLASTP, MAFFT and evidence reporting"
    container 'mammoth-gen:local'
    publishDir "${params.outdir}", mode: 'copy'

    input:
    path accessions
    path traits
    path pipeline_script

    output:
    path 'results'

    script:
    if (!params.email) {
        throw new IllegalArgumentException("Set --email YOUR_EMAIL or NCBI_EMAIL for NCBI Entrez.")
    }
    """
    python ${pipeline_script} \
      --accessions ${accessions} \
      --traits ${traits} \
      --email '${params.email}' \
      --outdir results
    """
}

workflow {
    accessions_ch = Channel.fromPath(params.accessions, checkIfExists: true)
    traits_ch = Channel.fromPath(params.traits, checkIfExists: true)
    script_ch = Channel.value(file("${projectDir}/scripts/run_comparative_pipeline.py"))
    RUN_COMPARATIVE_PIPELINE(accessions_ch, traits_ch, script_ch)
}
