"""For each BioSample in a CSV, ask NCBI SRA how many sequencing records exist.
Usage:  python3 scripts/check_sra_reads.py results/south_asia_no_assembly_candidates.csv
"""
import sys, time, json, urllib.request, urllib.parse
import pandas as pd

URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"

def sra_count(biosample):
    q = urllib.parse.urlencode({"db": "sra", "term": f"{biosample}[BioSample]",
                                "retmode": "json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(f"{URL}?{q}", timeout=30) as r:
                return int(json.load(r)["esearchresult"]["count"])
        except Exception as e:
            time.sleep(2)
    return None  # failed after 3 tries

def main(path):
    df = pd.read_csv(path)
    counts = []
    for i, acc in enumerate(df["BioSample"], 1):
        counts.append(sra_count(acc))
        print(f"{i}/{len(df)} {acc}: {counts[-1]}", flush=True)
        time.sleep(0.4)   # stay under NCBI's 3 requests/second
    df["sra_records"] = counts
    out = "results/south_asia_sra_check.csv"
    df.to_csv(out, index=False)

    ok = df["sra_records"].fillna(-1)
    print("\n--- Summary ---")
    print(f"BioSamples checked: {len(df)}")
    print(f"With at least 1 SRA record: {(ok >= 1).sum()}")
    print(f"With no SRA record: {(ok == 0).sum()}")
    print(f"Lookup failed: {(ok < 0).sum()}")
    print(f"Saved {out}")

if __name__ == "__main__":
    main(sys.argv[1])
