# Data provenance

Do not commit large FASTQ files or reference genomes here. Record exact accessions and checksums in a manifest.

For every sequence, record species, database, accession.version, assembly accession/version, gene/transcript/protein identifier, sequence type and length, retrieval date, source URL, publication and SHA-256 checksum.

For ancient reads, also record library preparation, platform, read length, coverage, mapping reference and parameters, duplicate handling, damage treatment and contamination assessment.

A BioProject accession is not itself a specific FASTA record: resolve it to actual sample/run and assembly records before analysis.

The example candidate table is synthetic and only tests the software. Replace it with fully sourced evidence before biological interpretation or manuscript Results.
