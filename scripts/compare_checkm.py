"""Merge CheckM2 batch results and compare them with NCBI's CheckM values.
Usage:  python3 scripts/compare_checkm.py
"""
import glob
import pandas as pd

files = sorted(glob.glob("data/checkm2_batches/out_list_*/quality_report.tsv"))
c = pd.concat([pd.read_csv(f, sep="\t") for f in files], ignore_index=True)
c["accession"] = c["Name"].str.extract(r"(GC[AF]_\d+\.\d+)")
c = c[["accession", "Completeness", "Contamination"]].rename(columns={
    "Completeness": "checkm2_completeness", "Contamination": "checkm2_contamination"})

n = pd.read_csv("results/ncbi_metadata.csv")[
    ["accession", "ncbi_checkm_completeness", "ncbi_checkm_contamination"]]
j = n.merge(c, on="accession", how="left")
j["diff_completeness"] = j["checkm2_completeness"] - j["ncbi_checkm_completeness"]
j["diff_contamination"] = j["checkm2_contamination"] - j["ncbi_checkm_contamination"]
j.to_csv("results/checkm2_vs_ncbi.csv", index=False)

print(c["accession"].nunique(), "of", len(n), "genomes have a CheckM2 result")
cols = ["ncbi_checkm_completeness", "checkm2_completeness",
        "ncbi_checkm_contamination", "checkm2_contamination"]
print(j[cols].describe().round(2).to_string())
print("\nMean difference (CheckM2 minus NCBI):")
print("  completeness :", round(j["diff_completeness"].mean(), 2))
print("  contamination:", round(j["diff_contamination"].mean(), 2))
print("Correlation (1.0 = move together):")
print("  completeness :", round(j["checkm2_completeness"].corr(j["ncbi_checkm_completeness"]), 2))
print("  contamination:", round(j["checkm2_contamination"].corr(j["ncbi_checkm_contamination"]), 2))
bad = j[(j["checkm2_completeness"] < 90) | (j["checkm2_contamination"] > 5)]
print("\nGenomes failing CheckM2 (completeness < 90 or contamination > 5):", len(bad))
if len(bad):
    print(bad[["accession"] + cols].to_string(index=False))
