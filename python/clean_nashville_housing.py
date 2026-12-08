"""
Nashville Housing Data Cleaning in Python (pandas)

The same cleaning I did in SQL Server, rebuilt in Python:
  1. Standardize the sale date
  2. Fill missing property addresses using ParcelID
  3. Split addresses into street, city and state columns
  4. Change "Y"/"N" to "Yes"/"No" in SoldAsVacant
  5. Remove duplicate sales
  6. Drop columns that are no longer needed
Then it prints a before/after data quality report and saves the clean file.

How to run:
    pip install pandas openpyxl matplotlib
    python clean_nashville_housing.py
(It reads "../Nashville Housing Data for Data Cleaning.xlsx" by default,
or you can pass another file path.)
"""

import sys
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")  # save charts to files without opening a window
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------------
# 1. Load
# ---------------------------------------------------------------------------
def load_data(path):
    """Read the raw file. Works with the original .xlsx or a .csv export."""
    path = Path(path)
    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    else:
        df = pd.read_excel(path)
    # Remove stray spaces from column names (e.g. "SaleDate ")
    df.columns = df.columns.str.strip()
    return df


def quality_report(df, label):
    """Summarize rows, duplicates and missing values, so I can compare before vs after."""
    return {
        "stage": label,
        "rows": len(df),
        "columns": df.shape[1],
        "missing_property_address": int(df["PropertyAddress"].isna().sum())
        if "PropertyAddress" in df else int(df["PropertyStreet"].isna().sum()),
        "sold_as_vacant_values": sorted(df["SoldAsVacant"].dropna().unique().tolist()),
    }


# ---------------------------------------------------------------------------
# 2. Cleaning steps (one function per step)
# ---------------------------------------------------------------------------
def standardize_sale_date(df):
    """SQL version: CONVERT(Date, SaleDate). Here: keep the date, drop the time."""
    df["SaleDate"] = pd.to_datetime(df["SaleDate"], errors="coerce").dt.normalize()
    return df


def fill_missing_property_address(df):
    """
    SQL version: self-join on ParcelID where UniqueID is different, then ISNULL().
    Here: rows with the same ParcelID are the same property, so take the first
    known address for each ParcelID and use it to fill the blanks.
    """
    known = (
        df.dropna(subset=["PropertyAddress"])
        .groupby("ParcelID")["PropertyAddress"]
        .first()
    )
    df["PropertyAddress"] = df["PropertyAddress"].fillna(df["ParcelID"].map(known))
    return df


def split_addresses(df):
    """
    SQL version: SUBSTRING/CHARINDEX for PropertyAddress, PARSENAME for OwnerAddress.
    Here: str.split on the comma.
      PropertyAddress = "1808  FOX CHASE DR, GOODLETTSVILLE"
      OwnerAddress    = "1808  FOX CHASE DR, GOODLETTSVILLE, TN"
    """
    prop = df["PropertyAddress"].str.split(",", n=1, expand=True)
    df["PropertyStreet"] = prop[0].str.strip()
    df["PropertyCity"] = prop[1].str.strip()

    owner = df["OwnerAddress"].str.split(",", n=2, expand=True)
    df["OwnerStreet"] = owner[0].str.strip()
    df["OwnerCity"] = owner[1].str.strip()
    df["OwnerState"] = owner[2].str.strip()

    # Collapse double spaces inside street names ("1808  FOX CHASE DR")
    for col in ["PropertyStreet", "OwnerStreet"]:
        df[col] = df[col].str.replace(r"\s+", " ", regex=True)
    return df


def standardize_sold_as_vacant(df):
    """SQL version: CASE WHEN 'Y' THEN 'Yes' WHEN 'N' THEN 'No' ELSE value END."""
    df["SoldAsVacant"] = df["SoldAsVacant"].replace({"Y": "Yes", "N": "No"})
    return df


def clean_sale_price(df):
    """Some versions store prices as text like "$120,000". Make them numbers."""
    df["SalePrice"] = pd.to_numeric(
        df["SalePrice"].astype(str).str.replace(r"[$,]", "", regex=True),
        errors="coerce",
    )
    return df


def remove_duplicates(df):
    """
    SQL version: ROW_NUMBER() OVER (PARTITION BY ParcelID, PropertyAddress,
    SalePrice, SaleDate, LegalReference) and delete where row_num > 1.
    Here: drop_duplicates on the same five columns, keeping the first row.
    """
    key = ["ParcelID", "PropertyAddress", "SalePrice", "SaleDate", "LegalReference"]
    before = len(df)
    df = df.drop_duplicates(subset=key, keep="first")
    print(f"Removed {before - len(df):,} duplicate rows")
    return df


def drop_unused_columns(df):
    """SQL version: ALTER TABLE ... DROP COLUMN. The split columns replace these."""
    return df.drop(columns=["PropertyAddress", "OwnerAddress", "TaxDistrict"], errors="ignore")


# ---------------------------------------------------------------------------
# 3. A quick look at the clean data
# ---------------------------------------------------------------------------
def summarize(df, out_dir):
    """Median sale price by year, saved as a table and a chart."""
    yearly = (
        df.dropna(subset=["SaleDate", "SalePrice"])
        .groupby(df["SaleDate"].dt.year)["SalePrice"]
        .agg(sales="count", median_price="median")
    )
    yearly.index.name = "SaleYear"
    yearly.to_csv(out_dir / "median_price_by_year.csv")

    # Years with very few sales (e.g. 2 sales dated 2019, likely date errors)
    # would give a misleading median, so the chart only shows years with 100+ sales.
    small = yearly[yearly["sales"] < 100]
    if not small.empty:
        print(f"Left out of the chart (under 100 sales): {', '.join(map(str, small.index))}")
    chart = yearly[yearly["sales"] >= 100]

    ax = chart["median_price"].plot(kind="bar", color="#2a6f97", figsize=(7, 4), rot=0)
    ax.set_title("Median sale price by year, Nashville")
    ax.set_xlabel("Sale year")
    ax.set_ylabel("Median sale price (USD)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("${x:,.0f}"))
    plt.tight_layout()
    plt.savefig(out_dir / "median_price_by_year.png", dpi=150)
    plt.close()
    return yearly


# ---------------------------------------------------------------------------
# Run everything in order
# ---------------------------------------------------------------------------
def main(path):
    out_dir = Path("output")
    out_dir.mkdir(exist_ok=True)

    df = load_data(path)
    before = quality_report(df, "before")

    df = standardize_sale_date(df)
    df = fill_missing_property_address(df)
    df = clean_sale_price(df)
    df = standardize_sold_as_vacant(df)
    df = remove_duplicates(df)
    df = split_addresses(df)
    df = drop_unused_columns(df)

    after = quality_report(df, "after")
    report = pd.DataFrame([before, after]).set_index("stage")
    print("\nData quality report")
    print(report.to_string())

    df.to_csv(out_dir / "nashville_housing_clean.csv", index=False)
    yearly = summarize(df, out_dir)
    print("\nMedian sale price by year")
    print(yearly.to_string())
    print(f"\nSaved clean data and chart to the '{out_dir}' folder")


if __name__ == "__main__":
    default = Path(__file__).resolve().parent.parent / "Nashville Housing Data for Data Cleaning.xlsx"
    main(sys.argv[1] if len(sys.argv) > 1 else default)
