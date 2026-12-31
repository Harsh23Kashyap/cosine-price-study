#!/bin/bash
# Build both locally supplied Cosine models, then sync the analysis environment.
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
logs="$root/private/notes"

for model in cosine_models cosine_dump; do
  if [[ ! -d "$root/private/upstream/$model" ]]; then
    printf 'Missing local Cosine source directory: private/upstream/%s\n' "$model" >&2
    exit 2
  fi
done
mkdir -p -- "$logs"

for model in cosine_models cosine_dump; do
  log="$logs/build-$model.log"
  if (cd -- "$root/private/upstream/$model" && make clean && make) > "$log" 2>&1; then
    printf '%s make exit=0\n' "$model" | tee -a "$log"
  else
    status=$?
    printf '%s make exit=%s (see %s)\n' "$model" "$status" "$log" | tee -a "$log" >&2
    exit "$status"
  fi
done

log="$logs/uv-sync.log"
if (cd -- "$root/environment" && uv sync --frozen) > "$log" 2>&1; then
  printf 'uv sync exit=0\n' | tee -a "$log"
else
  status=$?
  printf 'uv sync exit=%s (see %s)\n' "$status" "$log" | tee -a "$log" >&2
  exit "$status"
fi
