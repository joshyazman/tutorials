import argparse
from pathlib import Path
import pandas as pd

KEY_COLS = ["locality", "precinct"]


def load_election(path: Path, dem_col: str, rep_col: str, label: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in KEY_COLS + [dem_col, rep_col] if c not in df.columns]
    if missing:
        raise ValueError(f"{label}: missing required columns {missing}")
    out = df[KEY_COLS + [dem_col, rep_col]].copy()
    out = out.rename(columns={dem_col: f"dem_votes_{label}", rep_col: f"rep_votes_{label}"})
    denom = out[f"dem_votes_{label}"] + out[f"rep_votes_{label}"]
    out[f"dem_2way_support_{label}"] = out[f"dem_votes_{label}"] / denom
    return out


def load_early(path: Path, early_col: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in KEY_COLS + [early_col] if c not in df.columns]
    if missing:
        raise ValueError(f"early turnout: missing required columns {missing}")
    return df[KEY_COLS + [early_col]].rename(columns={early_col: "early_votes"})


def quintile_report(df: pd.DataFrame, metric_col: str) -> pd.DataFrame:
    work = df[[metric_col, "early_votes"]].dropna().copy()
    work["quintile"] = pd.qcut(work[metric_col], 5, labels=["Q1", "Q2", "Q3", "Q4", "Q5"], duplicates="drop")
    rpt = (
        work.groupby("quintile", observed=False)
        .agg(precincts=("early_votes", "size"), early_votes=("early_votes", "sum"), avg_early_votes=("early_votes", "mean"))
        .reset_index()
    )
    rpt.insert(0, "metric", metric_col)
    return rpt


def main() -> None:
    ap = argparse.ArgumentParser(description="Merge VA precinct election results with referendum early vote turnout and report quintiles")
    ap.add_argument("--pres-2024", type=Path, required=True)
    ap.add_argument("--gov-2021", type=Path, required=True)
    ap.add_argument("--gov-2005", type=Path, required=True)
    ap.add_argument("--referendum-early", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("analysis/output"))
    args = ap.parse_args()

    pres = load_election(args.pres_2024, "dem_votes", "rep_votes", "pres2024")
    gov21 = load_election(args.gov_2021, "dem_votes", "rep_votes", "gov2021")
    gov05 = load_election(args.gov_2005, "dem_votes", "rep_votes", "gov2005")
    early = load_early(args.referendum_early, "early_votes")

    merged = early.merge(pres, on=KEY_COLS, how="left").merge(gov21, on=KEY_COLS, how="left").merge(gov05, on=KEY_COLS, how="left")

    reports = []
    for metric in ["dem_2way_support_pres2024", "dem_2way_support_gov2021", "dem_2way_support_gov2005"]:
        reports.append(quintile_report(merged, metric))
    report = pd.concat(reports, ignore_index=True)

    args.out.mkdir(parents=True, exist_ok=True)
    merged.to_csv(args.out / "va_precinct_merged.csv", index=False)
    report.to_csv(args.out / "va_early_votes_by_quintile.csv", index=False)

    print("Saved:")
    print(args.out / "va_precinct_merged.csv")
    print(args.out / "va_early_votes_by_quintile.csv")


if __name__ == "__main__":
    main()
