"""
Customer Churn Analysis
Run: python customer_churn_analysis.py
"""
from pathlib import Path
import sys

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "Telco-Customer-Churn.csv"
OUTPUT_DIR = ROOT / "outputs"

REQUIRED_COLUMNS = {"Churn", "Contract", "tenure", "MonthlyCharges"}


def load_dataset():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}\n"
            "Place Telco-Customer-Churn.csv inside the data folder."
        )

    data = pd.read_csv(DATA_FILE)
    missing = REQUIRED_COLUMNS.difference(data.columns)
    if missing:
        raise ValueError(
            "Incorrect CSV file. Missing required columns: "
            + ", ".join(sorted(missing))
        )

    for column in ("tenure", "MonthlyCharges", "TotalCharges"):
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    data["Churn"] = data["Churn"].astype("string").str.strip()
    data["Contract"] = data["Contract"].astype("string").str.strip()
    return data


def save_charts(data):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Customer churn distribution
    churn_counts = data["Churn"].value_counts().reindex(["No", "Yes"], fill_value=0)
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(churn_counts.index, churn_counts.values)
    ax.set_title("Customer Churn Distribution")
    ax.set_xlabel("Churn")
    ax.set_ylabel("Number of Customers")
    ax.bar_label(bars)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "01_churn_distribution.png", dpi=200)
    plt.close(fig)

    # 2. Churn rate by contract type
    contract_rate = (
        data.groupby("Contract")["Churn"]
        .apply(lambda values: values.eq("Yes").mean() * 100)
        .sort_values(ascending=False)
    )
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(contract_rate.index.astype(str), contract_rate.values)
    ax.set_title("Churn Rate by Contract Type")
    ax.set_xlabel("Contract Type")
    ax.set_ylabel("Churn Rate (%)")
    ax.tick_params(axis="x", rotation=15)
    ax.bar_label(bars, fmt="%.1f%%")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "02_contract_churn_rate.png", dpi=200)
    plt.close(fig)

    # 3. Tenure distribution and monthly charges
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for status in ("No", "Yes"):
        values = data.loc[data["Churn"] == status, "tenure"].dropna()
        axes[0].hist(values, bins=30, alpha=0.65, label=status)
    axes[0].set_title("Tenure Distribution by Churn")
    axes[0].set_xlabel("Tenure (months)")
    axes[0].set_ylabel("Number of Customers")
    axes[0].legend(title="Churn")

    charge_groups = [
        data.loc[data["Churn"] == status, "MonthlyCharges"].dropna()
        for status in ("No", "Yes")
    ]
    axes[1].boxplot(charge_groups)
    axes[1].set_xticks([1, 2], ["No", "Yes"])
    axes[1].set_title("Monthly Charges by Churn")
    axes[1].set_xlabel("Churn")
    axes[1].set_ylabel("Monthly Charges")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "03_tenure_and_monthly_charges.png", dpi=200)
    plt.close(fig)

    # 4. Correlation heatmap
    numeric = data.select_dtypes(include=np.number)
    correlation = numeric.corr()
    fig, ax = plt.subplots(figsize=(9, 7))
    image = ax.imshow(correlation, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(correlation.columns)))
    ax.set_yticks(range(len(correlation.columns)))
    ax.set_xticklabels(correlation.columns, rotation=45, ha="right")
    ax.set_yticklabels(correlation.columns)
    ax.set_title("Correlation Heatmap of Numeric Features")
    for row in range(len(correlation.columns)):
        for col in range(len(correlation.columns)):
            value = correlation.iloc[row, col]
            if pd.notna(value):
                ax.text(col, row, f"{value:.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(image, ax=ax, label="Correlation")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "04_correlation_heatmap.png", dpi=200)
    plt.close(fig)

    return contract_rate


def write_summary(data, contract_rate):
    churn_pct = data["Churn"].eq("Yes").mean() * 100
    averages = data.groupby("Churn")[["tenure", "MonthlyCharges"]].mean().round(2)

    lines = [
        "CUSTOMER CHURN ANALYSIS SUMMARY",
        f"Number of records: {len(data)}",
        f"Number of columns: {len(data.columns)}",
        f"Missing cells: {int(data.isna().sum().sum())}",
        f"Duplicate rows: {int(data.duplicated().sum())}",
        f"Overall churn rate: {churn_pct:.2f}%",
        "",
        "Churn rate by contract type:",
    ]
    lines.extend(
        f"- {contract}: {rate:.2f}%"
        for contract, rate in contract_rate.items()
    )
    lines.extend([
        "",
        "Average tenure and monthly charges by churn status:",
        averages.to_string(),
        "",
        "Interpretation: These results show associations in this dataset; "
        "they do not prove causation.",
    ])

    path = OUTPUT_DIR / "analysis_summary.txt"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def main():
    try:
        data = load_dataset()
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        print("=== CUSTOMER CHURN ANALYSIS ===")
        print(f"Dataset shape: {data.shape}")
        print("\nFirst five rows:")
        print(data.head().to_string(index=False))
        print("\nMissing values:")
        print(data.isna().sum().to_string())
        print(f"\nDuplicate rows: {data.duplicated().sum()}")
        print("\nNumeric summary:")
        print(data.describe(include="number").T.to_string())

        contract_rate = save_charts(data)
        summary_file = write_summary(data, contract_rate)

        print("\n" + summary_file.read_text(encoding="utf-8"))
        print(f"\nSUCCESS! Charts and summary saved in: {OUTPUT_DIR}")

    except Exception as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
