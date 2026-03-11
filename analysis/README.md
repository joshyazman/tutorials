# VA precinct quintile pipeline

This repo environment cannot directly access Virginia's election reporting domain (`enr.elections.virginia.gov`) due HTTP CONNECT tunnel 403 responses, so I added a reproducible local pipeline that computes exactly the requested metrics once the four CSV extracts are available.

## Required input files

Each CSV must include `locality` and `precinct`, plus the listed columns:

- `2024_pres.csv`: `dem_votes`, `rep_votes`
- `2021_gov.csv`: `dem_votes`, `rep_votes`
- `2005_gov.csv`: `dem_votes`, `rep_votes`
- `referendum_early_votes.csv`: `early_votes`

## Run

```bash
python analysis/va_precinct_quintiles.py \
  --pres-2024 data/raw/2024_pres.csv \
  --gov-2021 data/raw/2021_gov.csv \
  --gov-2005 data/raw/2005_gov.csv \
  --referendum-early data/raw/referendum_early_votes.csv
```

Outputs:

- `analysis/output/va_precinct_merged.csv`
- `analysis/output/va_early_votes_by_quintile.csv`
