"""Turn NCBI Datasets JSON-lines assembly summaries into a flat CSV.
Usage:  python3 scripts/ncbi_metadata.py data/ncbi_summary.jsonl results/ncbi_metadata.csv
"""
import sys, json
import pandas as pd

rows = []
for line in open(sys.argv[1]):
    r = json.loads(line)
    ai = r.get("assembly_info", {})
    ck = r.get("checkm_info", {})
    ani = r.get("average_nucleotide_identity", {})
    st = r.get("assembly_stats", {})
    best = ani.get("best_ani_match", {})
    rows.append({
        "accession": r.get("accession"),
        "assembly_level": ai.get("assembly_level"),
        "sequencing_tech": ai.get("sequencing_tech"),
        "assembly_method": ai.get("assembly_method"),
        "bioproject": ai.get("bioproject_accession"),
        "submitter": ai.get("submitter"),
        "ncbi_checkm_completeness": ck.get("completeness"),
        "ncbi_checkm_contamination": ck.get("contamination"),
        "ani_status": ani.get("taxonomy_check_status"),
        "best_ani": best.get("ani"),
        "best_ani_species": best.get("organism_name"),
        "ncbi_contig_n50": st.get("contig_n50"),
        "ncbi_contigs": st.get("number_of_contigs"),
    })
df = pd.DataFrame(rows)
df.to_csv(sys.argv[2], index=False)
print(len(df), "assemblies")
print(df["assembly_level"].value_counts(dropna=False).to_string())
print(df["sequencing_tech"].value_counts(dropna=False).head(8).to_string())
print(df["ani_status"].value_counts(dropna=False).to_string())
print(df[["ncbi_checkm_completeness", "ncbi_checkm_contamination", "best_ani"]].describe().round(2).to_string())
