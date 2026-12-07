#!/usr/bin/env bash
# Run CheckM2 in batches of 8 genomes (DIAMOND was killed by out-of-memory on all 64 at once).
# Resumable: batches that already have a quality_report.tsv are skipped.
DB=~/checkm2_db/CheckM2_database/uniref100.KO.1.dmnd
mkdir -p data/checkm2_batches
split -l 8 -d data/query_list.txt data/checkm2_batches/list_
for f in data/checkm2_batches/list_??; do
  b=$(basename $f)
  if [ -f data/checkm2_batches/out_$b/quality_report.tsv ]; then echo "skip $b"; continue; fi
  rm -rf data/checkm2_batches/out_$b
  checkm2 predict --threads 4 --lowmem -x fna --input $(cat $f) \
    --output-directory data/checkm2_batches/out_$b --database_path $DB \
    > data/checkm2_batches/log_$b.txt 2>&1 && echo "done $b" || echo "FAILED $b"
done
echo "ALL BATCHES FINISHED"
