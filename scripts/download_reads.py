"""Download Illumina FASTQ files for every run in a SRA RunInfo CSV, from ENA.
Resumable: files already complete (size matches ENA) are skipped.
Usage:  python3 scripts/download_reads.py data/SraRunInfo.csv
"""
import os, sys, time, subprocess, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

API = "https://www.ebi.ac.uk/ena/portal/api/filereport"
OUT = "data/reads"

def urls_for(run):
    q = urllib.parse.urlencode({"accession": run, "result": "read_run",
                                "fields": "fastq_ftp,fastq_bytes"})
    for _ in range(3):
        try:
            txt = urllib.request.urlopen(f"{API}?{q}", timeout=60).read().decode().strip().split("\n")
            if len(txt) < 2:
                return []
            cols = txt[1].split("\t")
            if len(cols) < 3 or not cols[1]:
                return []
            return list(zip(cols[1].split(";"), [int(x) for x in cols[2].split(";")]))
        except Exception:
            time.sleep(3)
    return None

def fetch(task):
    run, url, size = task
    dest = os.path.join(OUT, url.split("/")[-1])
    if os.path.exists(dest) and os.path.getsize(dest) == size:
        return run, dest, "skipped"
    rc = subprocess.call(["curl", "-sS", "-f", "-C", "-", "--retry", "5",
                          "--retry-delay", "10", "-o", dest, "http://" + url])
    ok = os.path.exists(dest) and os.path.getsize(dest) == size
    status = "ok" if ok else f"FAILED rc={rc}"
    print(f"{status}: {dest}", flush=True)
    return run, dest, status

def main(path):
    os.makedirs(OUT, exist_ok=True)
    d = pd.read_csv(path)
    runs = d[d["Platform"] == "ILLUMINA"]["Run"].tolist()
    tasks, missing = [], []
    for r in runs:
        u = urls_for(r)
        print(f'link for {r}: {None if u is None else len(u)} files', flush=True)
        if not u:
            missing.append(r)
            continue
        tasks += [(r, url, size) for url, size in u]
    print(f"{len(runs)} runs, {len(tasks)} files to check, {len(missing)} runs without ENA files", flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(fetch, tasks))
    pd.DataFrame(res, columns=["run", "file", "status"]).to_csv("results/download_status.csv", index=False)
    bad = [r for r in res if r[2].startswith("FAILED")]
    print(f"DONE. failed files: {len(bad)}; runs missing at ENA: {missing}")

if __name__ == "__main__":
    main(sys.argv[1])
