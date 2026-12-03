"""Deduplicate the South Asia isolates in a Pathogen Detection CSV.
Usage:  python3 scripts/dedup_south_asia.py data/isolates.csv
"""
import sys
import pandas as pd

SOUTH_ASIA = ["India", "Pakistan", "Bangladesh", "Sri Lanka", "Nepal",
              "Bhutan", "Maldives", "Afghanistan"]

def main(path):
    df = pd.read_csv(path, low_memory=False)
    loc = df["Location"].fillna("").str.strip()
    country = loc.str.split(":").str[0].str.strip()
    sa = df[country.isin(SOUTH_ASIA)].copy()
    sa["country"] = country[sa.index]
    print(f"South Asia isolates (rows): {len(sa)}")

    with_asm = sa[sa["Assembly"].notna()]
    print(f"Rows with an assembly: {len(with_asm)}")
    print(f"Unique assembly accessions: {with_asm['Assembly'].nunique()}")
    print(f"Unique BioSamples among them: {with_asm['BioSample'].nunique()}")

    dups = with_asm[with_asm.duplicated("BioSample", keep=False)]
    print(f"\nRows sharing a BioSample with another row: {len(dups)}")
    if len(dups):
        print(dups[["BioSample", "Assembly", "Isolate identifiers", "country"]]
              .sort_values("BioSample").to_string(index=False))

    usable = with_asm.drop_duplicates("BioSample")
    print(f"\nUSABLE assemblies after removing duplicate BioSamples: {len(usable)}")
    print("Per country:")
    print(usable["country"].value_counts().to_string())

    no_asm = sa[sa["Assembly"].isna()]
    cand = no_asm[no_asm["BioSample"].notna()
                  & ~no_asm["BioSample"].isin(usable["BioSample"])]
    cand = cand.drop_duplicates("BioSample")
    print(f"\nSouth Asia rows with NO assembly: {len(no_asm)}")
    print(f"Of those, distinct BioSamples to check for raw reads: {len(cand)}")

    usable.to_csv("results/south_asia_usable_assemblies.csv", index=False)
    cand.to_csv("results/south_asia_no_assembly_candidates.csv", index=False)
    print("\nSaved two files in results/")

if __name__ == "__main__":
    main(sys.argv[1])
