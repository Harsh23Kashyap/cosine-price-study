# data

- `prices-2026.csv`: 94 rows of on-demand hourly prices fetched on 2026-12-09 from the public AWS price list files (4 US regions, r5d family) and the Azure Retail Prices API (10 US regions, E v3 family). No account was used.
- `prices-2026.manifest.json`: the source URLs and the sha256 of each raw file and of the CSV. Prices change over time, so a refetch will not match these hashes.
