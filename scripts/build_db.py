"""Build a SQLite database (results/genomeqc.db) from QUAST, NCBI and isolate metadata.
Usage:  python3 scripts/build_db.py
"""
import re, sqlite3
import pandas as pd

def snake(c):
    return re.sub(r"\W+", "_", c.strip().lower()).strip("_")

a = pd.read_csv("results/south_asia_assemblies_merged.csv")
a.columns = [snake(c) for c in a.columns]

u = pd.read_csv("results/south_asia_usable_assemblies.csv")
u = u.rename(columns={"Assembly": "accession"})
keep = [c for c in ["accession", "BioSample", "Location", "country", "Isolation source",
                    "Isolation type", "Create date", "SNP cluster"] if c in u.columns]
u = u[keep]
u.columns = [snake(c) for c in u.columns]

df = a.merge(u, on="accession", how="left")
c = pd.read_csv("results/checkm2_vs_ncbi.csv").drop(columns=["ncbi_checkm_completeness", "ncbi_checkm_contamination"])
df = df.merge(c, on="accession", how="left")
con = sqlite3.connect("results/genomeqc.db")
df.to_sql("assemblies", con, if_exists="replace", index=False)

queries = {
 "By assembly level": """SELECT assembly_level, COUNT(*) AS n,
        ROUND(AVG(contigs),1) AS avg_contigs, ROUND(AVG(n50)) AS avg_n50
        FROM assemblies GROUP BY assembly_level""",
 "By country": """SELECT country, COUNT(*) AS n,
        SUM(assembly_level='Complete Genome') AS complete_genomes
        FROM assemblies GROUP BY country ORDER BY n DESC""",
 "By year": """SELECT substr(create_date,1,4) AS year, COUNT(*) AS n,
        SUM(assembly_level='Complete Genome') AS complete_genomes
        FROM assemblies GROUP BY year ORDER BY year""",
}
print(len(df), "rows,", len(df.columns), "columns saved to results/genomeqc.db")
for name, q in queries.items():
    try:
        print("\n--", name)
        print(pd.read_sql_query(q, con).to_string(index=False))
    except Exception as e:
        print("query failed:", e)
con.close()
