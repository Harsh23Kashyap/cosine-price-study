#!/bin/bash
# Builds the released Cosine models (pristine and dump-instrumented private copies) and the analysis venv.
set -u
L=./private/notes
for d in cosine_models cosine_dump; do
  cd ./private/upstream/$d && make clean > /dev/null && make > $L/build-$d.log 2>&1
  echo "$d make exit=$?" | tee -a $L/build-$d.log
done
cd ./environment && uv sync --frozen > $L/uv-sync.log 2>&1; echo "uv sync exit=$?" | tee -a $L/uv-sync.log
