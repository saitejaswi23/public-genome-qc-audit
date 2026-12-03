"""Download SRA RunInfo (platform, layout, size) for every BioSample in a CSV.
Usage:  python3 scripts/fetch_sra_runinfo.py results/south_asia_no_assembly_candidates.csv
"""
import sys, io, json, time, urllib.request, urllib.parse
import pandas as pd

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

def post(endpoint, params):
    data = urllib.parse.urlencode(params).encode()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(BASE + endpoint, data=data, timeout=120) as r:
                return r.read().decode()
        except Exception:
            time.sleep(3)
    return None

def main(path):
    accs = pd.read_csv(path)["BioSample"].astype(str).tolist()
    frames = []
    for i in range(0, len(accs), 20):
        batch = accs[i:i + 20]
        term = " OR ".join(f"{a}[BioSample]" for a in batch)
        js = post("esearch.fcgi", {"db": "sra", "term": term,
                                   "retmode": "json", "retmax": 200})
        ids = json.loads(js)["esearchresult"]["idlist"] if js else []
        time.sleep(0.4)
        if not ids:
            print(f"batch {i // 20 + 1}: nothing returned")
            continue
        txt = post("efetch.fcgi", {"db": "sra", "id": ",".join(ids),
                                   "rettype": "runinfo", "retmode": "text"})
        time.sleep(0.4)
        if txt:
            frames.append(pd.read_csv(io.StringIO(txt)))
            print(f"batch {i // 20 + 1}: {len(ids)} records", flush=True)
    d = pd.concat(frames, ignore_index=True)
    d = d[d["Run"].notna()]
    d.to_csv("data/SraRunInfo.csv", index=False)
    print("\n--- Summary ---")
    print(len(d), "runs,", d["BioSample"].nunique(), "BioSamples")
    print(d["Platform"].value_counts().to_string())
    print(d["LibraryLayout"].value_counts().to_string())
    print(d["LibraryStrategy"].value_counts().to_string())
    print(round(d["size_MB"].sum() / 1024, 1), "GB total")

if __name__ == "__main__":
    main(sys.argv[1])
