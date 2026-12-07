-- Q1: genomes per submitting lab and share of Complete Genomes
SELECT submitter, COUNT(*) AS genomes,
       SUM(assembly_level='Complete Genome') AS complete_genomes,
       ROUND(100.0*SUM(assembly_level='Complete Genome')/COUNT(*),0) AS pct_complete
FROM assemblies GROUP BY submitter ORDER BY genomes DESC;

-- Q2: contiguity by assembly level and long-read use
SELECT assembly_level, long_reads, COUNT(*) AS genomes,
       ROUND(AVG(contigs),1) AS avg_contigs, ROUND(AVG(n50)) AS avg_n50
FROM assemblies GROUP BY assembly_level, long_reads ORDER BY assembly_level, long_reads;

-- Q3: five genomes with the highest CheckM2 contamination
SELECT accession, submitter, assembly_level,
       ROUND(checkm2_contamination,2) AS checkm2_contam,
       ROUND(ncbi_checkm_contamination,2) AS ncbi_contam
FROM assemblies ORDER BY checkm2_contamination DESC LIMIT 5;
