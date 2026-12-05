"""Join QUAST stats with NCBI metadata for the South Asia assemblies.
Usage:  python3 scripts/merge_tables.py
"""
import pandas as pd

q = pd.read_csv("results/quast_64/transposed_report.tsv", sep="\t")
q["accession"] = q["Assembly"].str.extract(r"(GC[AF]_\d+\.\d+)")
m = pd.read_csv("results/ncbi_metadata.csv")
j = q.merge(m, on="accession", how="left")
j["long_reads"] = j["sequencing_tech"].fillna("").str.contains("Nanopore|PacBio")
j.to_csv("results/south_asia_assemblies_merged.csv", index=False)
print(len(j), "rows; unmatched:", j["assembly_level"].isna().sum())
