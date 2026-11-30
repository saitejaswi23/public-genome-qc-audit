"""Count isolates, assemblies and locations in a Pathogen Detection Isolates Browser CSV.

Usage:  python3 scripts/count_isolates.py data/isolates.csv

Input: the CSV downloaded from https://www.ncbi.nlm.nih.gov/pathogens/isolates/
Columns used: Location, Assembly, BioSample.
Nothing is guessed: an empty Location counts as missing.
"""
import sys
import pandas as pd

SOUTH_ASIA = ["India", "Pakistan", "Bangladesh", "Sri Lanka",
              "Nepal", "Bhutan", "Maldives", "Afghanistan"]
PLACEHOLDERS = {"", "not applicable", "missing", "not collected",
                "not provided", "unknown", "na", "n/a", "not available"}


def main(path):
    df = pd.read_csv(path, low_memory=False)
    n = len(df)
    loc = df["Location"].fillna("").str.strip()
    missing = loc.str.lower().isin(PLACEHOLDERS)
    country = loc.str.split(":").str[0].str.strip().where(~missing, "(missing)")
    has_asm = df["Assembly"].notna()

    print(f"File: {path}")
    print(f"Total isolates:                 {n}")
    print(f"Unique BioSample IDs:           {df['BioSample'].nunique()}")
    print(f"Unique assembly accessions:     {df['Assembly'].nunique()}")
    print(f"With an assembly:               {has_asm.sum()} ({has_asm.mean():.1%})")
    print(f"With a location stated:         {(~missing).sum()} ({(~missing).mean():.1%})")
    print(f"Location missing:               {missing.sum()} ({missing.mean():.1%})")

    print("\nTop 15 countries (isolates):")
    print(country.value_counts().head(15).to_string())

    print("\nSouth Asia:")
    total_iso = total_asm = 0
    for c in SOUTH_ASIA:
        m = country.str.lower() == c.lower()
        iso, asm = int(m.sum()), int((m & has_asm).sum())
        total_iso += iso
        total_asm += asm
        print(f"  {c:12s} isolates={iso:4d}  with_assembly={asm:4d}")
    print(f"  {'TOTAL':12s} isolates={total_iso:4d}  with_assembly={total_asm:4d}")

    india_formats = loc[country.str.lower() == "india"].value_counts()
    print(f"\nDifferent spellings of India in the Location field: {len(india_formats)}")
    print(india_formats.to_string())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 scripts/count_isolates.py data/isolates.csv")
    main(sys.argv[1])
