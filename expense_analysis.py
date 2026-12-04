"""Task 01: Expense data cleaning and exploratory analysis."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

REQUIRED_COLUMNS = ["date", "category", "description", "amount"]

def clean_expenses(data: pd.DataFrame) -> pd.DataFrame:
    """Return cleaned expenses using documented, deterministic rules."""
    missing = set(REQUIRED_COLUMNS) - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    cleaned = data[REQUIRED_COLUMNS].copy()
    cleaned["date"] = pd.to_datetime(cleaned["date"], errors="coerce")
    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")
    # NumPy identifies NaN and infinite values before aggregation.
    cleaned.loc[~np.isfinite(cleaned["amount"].astype(float)), "amount"] = np.nan

    # Remove rows that cannot contribute to a valid dated, non-negative expense.
    cleaned = cleaned.dropna(subset=["date", "amount"])
    cleaned = cleaned[cleaned["amount"] >= 0]

    # Normalize text; use a clear label when category is missing.
    for col in ["category", "description"]:
        cleaned[col] = cleaned[col].astype("string").str.strip()
        cleaned[col] = cleaned[col].replace("", pd.NA)
    cleaned["category"] = cleaned["category"].fillna("Uncategorized")
    cleaned["description"] = cleaned["description"].fillna("No description")

    # Remove exact duplicate records after normalization.
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    cleaned["date"] = cleaned["date"].dt.strftime("%Y-%m-%d")
    cleaned["amount"] = cleaned["amount"].astype(float)
    return cleaned

def analyze_and_save(input_path: Path, output_dir: Path) -> pd.DataFrame:
    output_dir.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(input_path)
    cleaned = clean_expenses(raw)
    cleaned.to_csv(output_dir / "clean.csv", index=False)

    totals = (cleaned.groupby("category", as_index=False)["amount"]
              .sum().sort_values("amount", ascending=False))
    totals.to_csv(output_dir / "category_totals.csv", index=False)

    plt.figure(figsize=(9, 5))
    plt.bar(totals["category"], totals["amount"])
    plt.title("Category-wise Expense Totals")
    plt.xlabel("Expense Category")
    plt.ylabel("Total Expense")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / "category_expenses.png", dpi=150)
    plt.close()

    print(f"Input records: {len(raw)}")
    print(f"Clean records: {len(cleaned)}")
    print(f"Exact duplicates removed: {len(raw) - len(cleaned) - int(raw['amount'].isna().sum())}")
    print("\nCategory-wise totals:")
    print(totals.to_string(index=False))
    return cleaned

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="expenses.csv", help="Path to original CSV")
    parser.add_argument("--output-dir", default=".", help="Directory for output files")
    args = parser.parse_args()
    analyze_and_save(Path(args.input), Path(args.output_dir))
