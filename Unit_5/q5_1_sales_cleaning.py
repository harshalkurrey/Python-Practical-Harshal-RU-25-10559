# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 5
# Question: Q 5.1 - End-to-End Sales Data Cleaning & Aggregation

"""End-to-end Pandas sales data cleaning, Series alignment, indexing, and aggregation."""

import importlib.util
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def ensure_dependencies(packages: tuple[str, ...]) -> None:
    """Install missing scientific Python dependencies automatically if absent."""
    missing = [pkg for pkg in packages if importlib.util.find_spec(pkg) is None]
    if missing:
        print(f"Installing missing packages: {', '.join(missing)}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])


ensure_dependencies(("numpy", "pandas"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent
RAW_CSV_PATH = BASE_DIR / "raw_sales.csv"
CLEANED_CSV_PATH = BASE_DIR / "cleaned_sales.csv"
SUMMARY_TXT_PATH = BASE_DIR / "sales_summary.txt"


def build_raw_sales_dataframe() -> pd.DataFrame:
    """Construct an 18-row DataFrame (16 unique + 2 duplicates) with intentional NaNs."""
    base_rows = [
        {"Order_ID": "ORD-1001", "Date": "2026-01-05", "Region": "North", "Category": "Electronics", "Product": "Laptop Pro", "Units_Sold": 2, "Unit_Price": 58000.0},
        {"Order_ID": "ORD-1002", "Date": "2026-01-08", "Region": "West", "Category": "Accessories", "Product": "Wireless Mouse", "Units_Sold": 8, "Unit_Price": 799.0},
        {"Order_ID": "ORD-1003", "Date": "2026-01-12", "Region": "South", "Category": "Electronics", "Product": "27-inch Monitor", "Units_Sold": np.nan, "Unit_Price": 18500.0},
        {"Order_ID": "ORD-1004", "Date": "2026-01-15", "Region": "East", "Category": "Furniture", "Product": "Ergonomic Chair", "Units_Sold": 3, "Unit_Price": 12500.0},
        {"Order_ID": "ORD-1005", "Date": "2026-01-19", "Region": "North", "Category": "Stationery", "Product": "Smart Notebook", "Units_Sold": 15, "Unit_Price": 450.0},
        {"Order_ID": "ORD-1006", "Date": "2026-01-23", "Region": "West", "Category": "Electronics", "Product": "Tablet Air", "Units_Sold": 4, "Unit_Price": np.nan},
        {"Order_ID": "ORD-1007", "Date": "2026-02-02", "Region": "South", "Category": "Accessories", "Product": "USB-C Hub", "Units_Sold": 6, "Unit_Price": 1499.0},
        {"Order_ID": "ORD-1008", "Date": "2026-02-06", "Region": np.nan, "Category": "Furniture", "Product": "Standing Desk", "Units_Sold": 2, "Unit_Price": 24000.0},
        {"Order_ID": "ORD-1009", "Date": "2026-02-10", "Region": "North", "Category": "Electronics", "Product": "Bluetooth Speaker", "Units_Sold": 5, "Unit_Price": 3200.0},
        {"Order_ID": "ORD-1010", "Date": "2026-02-14", "Region": "East", "Category": "Stationery", "Product": "Laser Toner", "Units_Sold": 7, "Unit_Price": 2200.0},
        {"Order_ID": "ORD-1011", "Date": "2026-02-18", "Region": "West", "Category": np.nan, "Product": "Mechanical Keyboard", "Units_Sold": 4, "Unit_Price": 3800.0},
        {"Order_ID": "ORD-1012", "Date": "2026-02-22", "Region": "South", "Category": "Electronics", "Product": "Noise-Cancel Headset", "Units_Sold": 3, "Unit_Price": 7500.0},
        {"Order_ID": "ORD-1013", "Date": "2026-03-01", "Region": "North", "Category": "Accessories", "Product": "Webcam HD", "Units_Sold": np.nan, "Unit_Price": 2900.0},
        {"Order_ID": "ORD-1014", "Date": "2026-03-05", "Region": "West", "Category": "Furniture", "Product": "Monitor Riser", "Units_Sold": 5, "Unit_Price": 1950.0},
        {"Order_ID": "ORD-1015", "Date": "2026-03-11", "Region": "East", "Category": "Electronics", "Product": "SSD 1TB", "Units_Sold": 6, "Unit_Price": np.nan},
        {"Order_ID": "ORD-1016", "Date": "2026-03-16", "Region": "South", "Category": "Stationery", "Product": "Planner Bundle", "Units_Sold": 10, "Unit_Price": 620.0},
    ]

    # Add 2 intentional exact duplicate rows to test deduplication (18 rows total).
    rows_with_duplicates = base_rows + [base_rows[1].copy(), base_rows[6].copy()]
    return pd.DataFrame(rows_with_duplicates)


def main() -> None:
    """Execute cleaning, imputation, Series alignment, indexing, and groupby aggregation."""
    report_buffer: list[str] = []

    def log(text: str = "") -> None:
        print(text)
        report_buffer.append(text)

    pd.set_option("display.max_columns", 12)
    pd.set_option("display.width", 110)

    raw_df = build_raw_sales_dataframe()
    raw_df.to_csv(RAW_CSV_PATH, index=False)

    log("=" * 84)
    log("            UNIT 5 (Q 5.1) - END-TO-END SALES DATA CLEANING & AGGREGATION")
    log("=" * 84)
    log(f"Raw Dataset Shape       : {raw_df.shape[0]} rows x {raw_df.shape[1]} columns")
    log(f"Intentional Duplicates  : {int(raw_df.duplicated().sum())}")
    log("\nMissing Values (Raw Data):")
    log(raw_df.isna().sum().to_string())

    # 1. Remove duplicate rows
    cleaned_df = raw_df.drop_duplicates().copy().reset_index(drop=True)
    log(f"\nAfter Deduplication     : {cleaned_df.shape[0]} unique transactions")

    # 2. Impute missing values: median for numeric, mode for categorical
    numeric_cols = ["Units_Sold", "Unit_Price"]
    categorical_cols = ["Region", "Category"]

    imputation_notes: list[str] = []
    for col in numeric_cols:
        median_val = float(cleaned_df[col].median())
        missing_count = int(cleaned_df[col].isna().sum())
        cleaned_df[col] = cleaned_df[col].fillna(median_val)
        imputation_notes.append(f"  - {col:<12}: filled {missing_count} NaN(s) with median = {median_val:,.2f}")

    for col in categorical_cols:
        mode_val = str(cleaned_df[col].mode().iloc[0])
        missing_count = int(cleaned_df[col].isna().sum())
        cleaned_df[col] = cleaned_df[col].fillna(mode_val)
        imputation_notes.append(f"  - {col:<12}: filled {missing_count} NaN(s) with mode   = '{mode_val}'")

    cleaned_df["Units_Sold"] = cleaned_df["Units_Sold"].round().astype(int)
    cleaned_df["Unit_Price"] = cleaned_df["Unit_Price"].round(2)

    log("\nImputation Summary:")
    for note in imputation_notes:
        log(note)

    # 3. Series arithmetic & Pandas automatic index alignment
    units_series = cleaned_df["Units_Sold"]
    price_series = cleaned_df["Unit_Price"]
    cleaned_df["Total_Sales"] = (units_series * price_series).round(2)

    # Demonstrate index alignment with a reordered Series keyed by Order_ID
    sales_by_order = cleaned_df.set_index("Order_ID")["Total_Sales"]
    promo_rebate = pd.Series(
        {"ORD-1003": 500.0, "ORD-1001": 1500.0, "ORD-1008": 1000.0},
        name="Promo_Rebate",
    )
    net_aligned = sales_by_order.sub(promo_rebate, fill_value=0.0)
    cleaned_df["Net_Sales_Aligned"] = cleaned_df["Order_ID"].map(net_aligned).round(2)

    log("\nCleaned Sales Table (Top 8 Rows):")
    log(cleaned_df.head(8).to_string(index=False))

    # 4. Indexing with .loc and .iloc
    loc_filtered = cleaned_df.loc[
        (cleaned_df["Total_Sales"] >= 15000.0) & (cleaned_df["Region"].isin(["North", "West"])),
        ["Order_ID", "Region", "Category", "Product", "Total_Sales"],
    ]
    log("\nFiltering with .loc (Total_Sales >= ₹15,000 in North/West):")
    log(loc_filtered.to_string(index=False))

    iloc_subset = cleaned_df.sort_values("Total_Sales", ascending=False).iloc[:5, [0, 2, 3, 4, 7]]
    log("\nPositional Slicing with .iloc (Top 5 Orders by Total_Sales):")
    log(iloc_subset.to_string(index=False))

    # 5. GroupBy + agg (sum, mean, count) by Region and Category
    region_summary = (
        cleaned_df.groupby("Region")["Total_Sales"]
        .agg(["sum", "mean", "count"])
        .round(2)
        .sort_values("sum", ascending=False)
    )
    category_summary = (
        cleaned_df.groupby("Category")["Total_Sales"]
        .agg(["sum", "mean", "count"])
        .round(2)
        .sort_values("sum", ascending=False)
    )

    log("\nGroupBy Summary by Region (Total_Sales in ₹):")
    log(region_summary.to_string())

    log("\nGroupBy Summary by Category (Total_Sales in ₹):")
    log(category_summary.to_string())

    # 6. Descriptive statistics
    log("\nDescriptive Statistics (.describe()):")
    log(cleaned_df[["Units_Sold", "Unit_Price", "Total_Sales", "Net_Sales_Aligned"]].describe().round(2).to_string())

    cleaned_df.to_csv(CLEANED_CSV_PATH, index=False)
    log("\n" + "=" * 84)
    log(f"Saved raw dataset     : {RAW_CSV_PATH.name}")
    log(f"Saved cleaned dataset : {CLEANED_CSV_PATH.name}")
    log(f"Saved text summary    : {SUMMARY_TXT_PATH.name}")
    log("=" * 84)

    SUMMARY_TXT_PATH.write_text("\n".join(report_buffer) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
