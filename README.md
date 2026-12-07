# B. pseudomallei South Asia: public genome QC audit

**Question:** Are the public *Burkholderia pseudomallei* genomes from South Asia good quality, and what explains the differences between them?

**Short answer:** all 64 assemblies pass standard QC (species, completeness, contamination), but contiguity varies a lot and follows the submitting lab and sequencing method, not the country.

## Data
- NCBI Pathogen Detection: 8,221 *B. pseudomallei* isolates, 3,662 with an assembly (counted 2026-11-30).
- South Asia (taken from the Location field only): 159 isolates, 64 with an assembly (India 49, Sri Lanka 9, Pakistan 3, Bangladesh 3), 0 duplicate BioSamples.
- 95 more South Asian isolates have only raw reads (all Illumina paired-end, 35 GB). Not used yet.
- Rules I set before starting (see `docs/decisions_log.md`): at least 50 usable assemblies, at least 70% of isolates with a location, ML only with at least 100 assemblies.

## What I ran
| Question | Tool | Output |
|---|---|---|
| How contiguous is each genome? | QUAST | `results/quast_64/` |
| Is it really *B. pseudomallei*? | skani (ANI vs K96243) | `results/skani_vs_k96243.tsv` |
| Is it complete and uncontaminated? | CheckM2 (own run) vs NCBI CheckM | `results/checkm2_vs_ncbi.csv` |
| Who submitted it and how was it sequenced? | NCBI Datasets metadata | `results/ncbi_metadata.csv` |
| Questions across all of this | SQLite + SQL | `sql/queries.sql` |
| Overview | Streamlit dashboard | `app/dashboard.py` |

I also tested the raw-read route on one sample (ERR9146399): fastp kept 98.0% of read pairs, SPAdes gave 7.25 Mb in 220 contigs, N50 61 kb.

## Findings
1. **All 64 pass.** ANI vs K96243 is 99.32 to 99.62%. CheckM2 completeness is 99.98 to 100% and contamination 0.74 to 2.50%. NCBI CheckM gives 96.3 to 99.3% and 0.76 to 3.38%. Zero genomes fail (completeness below 90 or contamination above 5).
2. **Two groups by contiguity.** 19 Complete Genomes (median 2 contigs, N50 3.9 Mb) and 45 Contig-level genomes (median 148 contigs, N50 102 kb). Total size is the same (about 7.14 Mb).
3. **Source concentration.** 47 of 64 genomes (73%) come from one institution (Christian Medical College). Country and submitting lab are confounded, for example all 9 Sri Lanka genomes come from one university. So I draw no country-level quality conclusions.
4. **Method explains contiguity at CMC.** All 9 complete CMC genomes are Illumina plus Nanopore; all 38 draft CMC genomes are Illumina only.
5. **An unexplained case.** The 9 Kotelawala genomes are recorded as Illumina MiSeq + SPAdes v3.10.1 yet have 2 contigs and N50 about 3.85 Mb. My own short-read SPAdes assembly of another sample gave 220 contigs. I treat these 9 as "claimed complete, not independently verified".
6. **CheckM2 vs NCBI.** Both agree every genome passes. The exact values differ: CheckM2 completeness saturates near 100% and the two tools do not rank genomes the same way (correlation 0.40 for completeness, 0.02 for contamination). Because all genomes are high quality the range is narrow, so I do not use these numbers to rank genomes.

## Limitations
- Country comes only from the Location field; 19.8% of all isolates have no location.
- Metadata gaps: one genome has no sequencing technology recorded; the submitter name has a typo ("Uinversity"); India is written 5 different ways.
- Only 64 genomes, 8 submitting labs, and most from one lab.
- CheckM2 was run with scikit-learn pinned to 1.6.1 (the version its models were trained with), in batches of 8 because 64 at once ran out of memory.

## Not done yet
- ML or statistics on the full set of 3,662 assemblies (must split by submitting lab, and must not use sequencing technology as a feature when predicting assembly level).
- Raw-read route for the 95 read-only isolates.
- Re-assembling a Kotelawala sample from its raw reads to test finding 5.

## Reproduce
```
conda env create -f environment.yml
python3 scripts/count_isolates.py data/isolates.csv # data/isolates.csv: Pathogen Detection CSV download
python3 scripts/dedup_south_asia.py data/isolates.csv
datasets download genome accession --inputfile data/assembly_accessions.txt --include genome --filename data/assemblies.zip
quast.py $(find data/assemblies -name "*.fna" | sort) -o results/quast_64 -t 4 --min-contig 500 --no-icarus --no-html --no-plots
skani dist -r <K96243 .fna> --ql data/query_list.txt -t 4 -o results/skani_vs_k96243.tsv
bash scripts/run_checkm2_batches.sh
python3 scripts/ncbi_metadata.py data/ncbi_summary.jsonl results/ncbi_metadata.csv
python3 scripts/merge_tables.py
python3 scripts/compare_checkm.py
python3 scripts/build_db.py
python3 scripts/run_queries.py
streamlit run app/dashboard.py
```

The full decision history is in `docs/decisions_log.md`.
