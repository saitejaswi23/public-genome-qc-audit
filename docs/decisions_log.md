# Decisions log

## 2026-11-29
- Chose a public genome quality audit of a neglected pathogen as my main project.
- Will pick the organism by data availability, using a feasibility worksheet.
- Candidate organisms: Burkholderia pseudomallei, Elizabethkingia.

- Rule: at least 50 usable assemblies for core QC. Reason: enough for basic statistics and a QC audit; fewer would make percentages unreliable.
- Rule: at least 70% of records must have a stated collection country. Reason: below this, a regional (India/South Asia) analysis is not reliable.
- ML rule: train a model only if usable assemblies reach 100 or more. Otherwise do a statistical analysis instead.
- 2026-11-30: Pathogen Detection CSV for B. pseudomallei: 8,221 isolates, 3,662 with assembly, 80.2% with location. South Asia 159 isolates / 64 assemblies; India 122 / 49. Provisional pass on audit rule, but 64 is not yet deduplicated.
- 2026-11-30: Data is dominated by Thailand and Australia. ML only on the full set (3,662 assemblies), not South Asia alone (64 < 100).

2026-12-03: E. anophelis counted: 1124 isolates, 984 assemblies, South Asia 34 (33 with assembly).
2026-12-03: By my own rule (50 South Asia assemblies), E. anophelis is below the rule, B. pseudomallei meets it (64, provisional, not yet deduplicated).
2026-12-03: Decision: B. pseudomallei is the main organism. Full set is the audit/ML base, South Asia is the focus group. E. anophelis is an optional second dataset later.
2026-12-03: Deduplication done on B. pseudomallei South Asia set: 64 assemblies, 64 unique BioSamples, 0 duplicates. Usable = 64 (India 49, Sri Lanka 9, Pakistan 3, Bangladesh 3). Audit rule (50) is met.
2026-12-03: Limitation: South Asia groups are small, so only India vs rest of South Asia can be compared. 95 South Asia isolates have no assembly, to be checked for raw reads.
2026-12-03: SRA check: all 95 South Asia isolates without an assembly have at least 1 SRA record (10 have 2). Platform and read type not yet checked, so usability is still unknown.
2026-12-03: RunInfo for the 95 no-assembly South Asia isolates: 105 runs, 95 BioSamples. 95 Illumina paired-end, 10 Nanopore single (extra runs), 104 WGS, 1 WGA. 37.8 GB total. Raw-read route is feasible: up to 64 + 95 = 159 South Asia isolates.
2026-12-03: Illumina-only reads: 35.3 GB, mixed platforms (NextSeq 500 x51, NovaSeq 6000 x16, MiSeq x11, iSeq x8, NovaSeq X x4, HiSeq 2500 x3, unspecified x2). Disk free: 934 GB. Nanopore runs ignored (all 10 samples also have Illumina). Run SRR8953458 (SAMN11494160) is WGA, flag in QC.
2026-12-03: FINAL SCOPE: B. pseudomallei. South Asia focus set = 64 assemblies + 95 read-based isolates (159). ML/statistics on the full assembly set, South Asia as the highlighted group. Split ML by platform/project to avoid leakage.
2026-12-05: Pilot run ERR9146399 (SAMEA13321374, 2x100 bp): fastp passed 98.0% of read pairs, Q30 93.6% -> 94.5%, adapters 0.2%, duplication 0.26%, ~41x rough coverage, 7 s. QC step is cheap; download speed (~0.4 MB/s) is the bottleneck.
2026-12-05: Pilot assembly ERR9146399 (SPAdes --isolate): 7,254,571 bp, GC 67.98%, 220 contigs >=500 bp, N50 61,161, largest 218,481, 0 N's. SPAdes 1m34s with 7 GB limit. Size/GC fit B. pseudomallei; taxonomy and contamination check (skani, CheckM2) still to do.
2026-12-05: Downloaded 64 South Asia assemblies with NCBI datasets CLI (4 batches of 16 after one invalid-zip error on the single big download). QUAST run on all 64 (min contig 500): results/quast_64.
2026-12-05: QUAST on 64 South Asia assemblies: size 6.92-7.47 Mb, GC 67.6-68.5%. Two groups: ~25% near-complete (2-3 contigs, N50 3.8-4.2 Mb) vs draft assemblies (median 136 contigs, N50 ~100 kb). Need to check if this follows sequencing technology (batch effect risk for ML).
2026-12-05: Merged QUAST + NCBI metadata for 64 South Asia assemblies. Complete Genome (19): median 2 contigs, N50 3.9 Mb; Contig-level (45): median 148 contigs, N50 102 kb. All 10 assemblies with recorded long-read tech are Complete; 9 Complete genomes have no long-read tech recorded (metadata gap). NCBI ANI/CheckM: all 64 pass. Consequence: QC-fail label is empty, ML should target assembly level / contiguity, not QC failure.
2026-12-05: Source concentration: of 64 South Asia assemblies, 47 (73%) are from Christian Medical College (38 draft in one BioProject PRJNA713980, 9 complete in separate projects); 9 complete from Kotelawala Defence University (all Sri Lanka); 18 of 19 complete genomes come from two institutions. Country is confounded with submitting lab, so no country-level quality conclusions. ML must split by submitter/BioProject and should use the full set.
2026-12-05: Lab x technology check: at CMC, Complete = hybrid Illumina HiSeq + Nanopore MinION (9/9), Contig = Illumina HiSeq only (38/38). The 9 Complete genomes from Kotelawala Defence University (Sri Lanka) are recorded as Illumina MiSeq only, which is unusual for a complete B. pseudomallei genome; reason unknown (metadata gap or a different closing method). Open question, do not guess in the report. ML caution: assembly level is determined by sequencing tech within CMC, so do not use sequencing tech as a feature when predicting assembly level.
2026-12-05: Kotelawala 9 genomes: all recorded as Illumina MiSeq + SPAdes v3.10.1 yet 2 contigs, N50 ~3.85 Mb. Our own short-read SPAdes pilot gave 220 contigs, N50 61 kb, and CMC short-read assemblies have median 148 contigs, so the record does not explain the contiguity. Treat as "claimed complete, not independently verified". Plan: report stats with and without these 9 (sensitivity analysis).
2026-12-05: Infrastructure incident: C: drive had 2.9 GB free, WSL virtual disk (ext4.vhdx) had grown to 36 GB (failed fasterq-dump temp files) and caused I/O errors. Fixed by deleting caches/partial downloads and compacting the vhdx (C: free now 19.3 GB). Decision: Phase 1 uses the 64 assemblies only; the 95 read-only isolates (35 GB) are Phase 2 and optional. Use ENA FASTQ downloads (about 1 MB/s) instead of fasterq-dump, and delete temporary files after each run.
