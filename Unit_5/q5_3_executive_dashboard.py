# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 5
# Question: Q 5.3 - Executive Business Analytics Dashboard

"""Reproducible 12-month business dataset generator and 2x2 Matplotlib OOP dashboard."""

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


ensure_dependencies(("numpy", "pandas", "matplotlib"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "business_dataset.csv"
DASHBOARD_PATH = BASE_DIR / "dashboard.png"

SEED = 42


def generate_business_dataset() -> tuple[pd.DataFrame, np.ndarray]:
    """Generate a reproducible 12-month business dataset and order-value distribution."""
    rng = np.random.default_rng(SEED)
    months = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]
    seasonal_boost = np.array([1.00, 0.96, 1.05, 1.08, 1.12, 1.10, 1.15, 1.18, 1.22, 1.32, 1.38, 1.45])

    electronics = np.round(14.5 * seasonal_boost + rng.normal(0.0, 0.6, 12), 2)
    cloud_saas = np.round(11.2 * seasonal_boost + rng.normal(0.4, 0.4, 12), 2)
    accessories = np.round(7.8 * seasonal_boost + rng.normal(0.0, 0.35, 12), 2)
    home_tech = np.round(6.5 * seasonal_boost + rng.normal(0.0, 0.30, 12), 2)
    office_gear = np.round(5.0 * seasonal_boost + rng.normal(0.0, 0.25, 12), 2)

    revenue = np.round(electronics + cloud_saas + accessories + home_tech + office_gear, 2)
    ad_spend = np.round(np.linspace(3.2, 7.8, 12) + rng.normal(0.0, 0.35, 12), 2)
    expenses = np.round(revenue * 0.64 + ad_spend * 0.85 + rng.normal(1.2, 0.5, 12), 2)
    profit = np.round(revenue - expenses, 2)

    df = pd.DataFrame(
        {
            "Month": months,
            "Revenue_Lakhs": revenue,
            "Expenses_Lakhs": expenses,
            "Profit_Lakhs": profit,
            "Ad_Spend_Lakhs": ad_spend,
            "Electronics_Lakhs": electronics,
            "Cloud_SaaS_Lakhs": cloud_saas,
            "Accessories_Lakhs": accessories,
            "Home_Tech_Lakhs": home_tech,
            "Office_Gear_Lakhs": office_gear,
        }
    )

    # Reproducible order values (in INR) across standard and premium segments
    standard_orders = rng.normal(loc=3200, scale=850, size=180)
    premium_orders = rng.normal(loc=6800, scale=1100, size=60)
    order_values = np.clip(np.concatenate([standard_orders, premium_orders]), 750, 11500)
    return df, np.round(order_values, 2)


def style_axes(ax: plt.Axes) -> None:
    """Apply clean modern styling to an Axes object."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.grid(True, linestyle="--", linewidth=0.6, alpha=0.45, color="#94A3B8")
    ax.set_axisbelow(True)


def build_dashboard(df: pd.DataFrame, order_values: np.ndarray, output_path: Path) -> None:
    """Create and save a 2x2 executive dashboard using Matplotlib's OOP API."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 9), facecolor="#FFFFFF")

    lakhs_fmt = FuncFormatter(lambda val, _: f"₹{val:.0f}L")
    inr_fmt = FuncFormatter(lambda val, _: f"₹{val:,.0f}")

    # 1. Line Plot — Monthly Revenue vs. Expenses
    ax1 = axes[0, 0]
    style_axes(ax1)
    ax1.plot(
        df["Month"],
        df["Revenue_Lakhs"],
        marker="o",
        linewidth=2.4,
        color="#1D4ED8",
        label="Revenue (₹L)",
    )
    ax1.plot(
        df["Month"],
        df["Expenses_Lakhs"],
        marker="s",
        linewidth=2.2,
        linestyle="--",
        color="#E11D48",
        label="Expenses (₹L)",
    )
    ax1.fill_between(
        df["Month"],
        df["Expenses_Lakhs"],
        df["Revenue_Lakhs"],
        color="#DBEAFE",
        alpha=0.45,
        label="Operating Margin",
    )
    ax1.set_title("Monthly Revenue vs. Expenses (FY 2026)", fontsize=12, fontweight="bold", pad=10)
    ax1.set_xlabel("Month", fontsize=10)
    ax1.set_ylabel("Amount (₹ Lakhs)", fontsize=10)
    ax1.yaxis.set_major_formatter(lakhs_fmt)
    ax1.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0", fontsize=9)

    # 2. Scatter Plot — Ad Spend vs. Profit
    ax2 = axes[0, 1]
    style_axes(ax2)
    scatter = ax2.scatter(
        df["Ad_Spend_Lakhs"],
        df["Profit_Lakhs"],
        c=df["Revenue_Lakhs"],
        cmap="viridis",
        s=95,
        edgecolors="#1E293B",
        linewidth=0.8,
        alpha=0.9,
        label="Monthly Observation",
    )
    slope, intercept = np.polyfit(df["Ad_Spend_Lakhs"], df["Profit_Lakhs"], 1)
    x_line = np.linspace(df["Ad_Spend_Lakhs"].min(), df["Ad_Spend_Lakhs"].max(), 50)
    ax2.plot(
        x_line,
        slope * x_line + intercept,
        color="#D97706",
        linewidth=2.0,
        linestyle="-.",
        label=f"Trend (slope={slope:.2f})",
    )
    cbar = fig.colorbar(scatter, ax=ax2, pad=0.02)
    cbar.set_label("Revenue (₹L)", fontsize=9)
    ax2.set_title("Advertising Spend vs. Net Profit", fontsize=12, fontweight="bold", pad=10)
    ax2.set_xlabel("Ad Spend (₹ Lakhs)", fontsize=10)
    ax2.set_ylabel("Profit (₹ Lakhs)", fontsize=10)
    ax2.xaxis.set_major_formatter(lakhs_fmt)
    ax2.yaxis.set_major_formatter(lakhs_fmt)
    ax2.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0", fontsize=9, loc="upper left")

    # 3. Bar Chart — Category-wise Sales (with value labels)
    ax3 = axes[1, 0]
    style_axes(ax3)
    category_map = {
        "Electronics": df["Electronics_Lakhs"].sum(),
        "Cloud SaaS": df["Cloud_SaaS_Lakhs"].sum(),
        "Accessories": df["Accessories_Lakhs"].sum(),
        "Home Tech": df["Home_Tech_Lakhs"].sum(),
        "Office Gear": df["Office_Gear_Lakhs"].sum(),
    }
    categories = list(category_map.keys())
    totals = list(category_map.values())
    bar_colors = ["#1D4ED8", "#0D9488", "#4F46E5", "#D97706", "#64748B"]
    bars = ax3.bar(categories, totals, color=bar_colors, width=0.58, edgecolor="#1E293B", linewidth=0.6)

    for bar in bars:
        height = bar.get_height()
        ax3.text(
            bar.get_x() + bar.get_width() / 2.0,
            height + max(totals) * 0.02,
            f"₹{height:.1f}L",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#0F172A",
        )

    ax3.set_ylim(0, max(totals) * 1.15)
    ax3.set_title("Annual Category-Wise Sales Totals", fontsize=12, fontweight="bold", pad=10)
    ax3.set_xlabel("Product Category", fontsize=10)
    ax3.set_ylabel("Annual Revenue (₹ Lakhs)", fontsize=10)
    ax3.yaxis.set_major_formatter(lakhs_fmt)

    # 4. Histogram — Order-Value Distribution
    ax4 = axes[1, 1]
    style_axes(ax4)
    ax4.hist(
        order_values,
        bins=16,
        color="#0D9488",
        edgecolor="#FFFFFF",
        linewidth=1.0,
        alpha=0.88,
    )
    mean_order = float(np.mean(order_values))
    median_order = float(np.median(order_values))
    ax4.axvline(
        mean_order,
        color="#E11D48",
        linestyle="--",
        linewidth=2.0,
        label=f"Mean: ₹{mean_order:,.0f}",
    )
    ax4.axvline(
        median_order,
        color="#1D4ED8",
        linestyle=":",
        linewidth=2.0,
        label=f"Median: ₹{median_order:,.0f}",
    )
    ax4.set_title(
        f"Customer Order-Value Distribution (n={len(order_values)})",
        fontsize=12,
        fontweight="bold",
        pad=10,
    )
    ax4.set_xlabel("Order Value (₹ INR)", fontsize=10)
    ax4.set_ylabel("Order Frequency", fontsize=10)
    ax4.xaxis.set_major_formatter(inr_fmt)
    ax4.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0", fontsize=9)

    fig.suptitle(
        "Executive Business Analytics Dashboard | Harshal (RU-25-10559)",
        fontsize=15,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    """Generate business_dataset.csv and save the 2x2 executive dashboard PNG."""
    df, order_values = generate_business_dataset()
    df.to_csv(DATASET_PATH, index=False)
    build_dashboard(df, order_values, DASHBOARD_PATH)

    print("Executive dashboard generation completed.")
    print(f"  - Dataset CSV   : {DATASET_PATH}")
    print(f"  - Dashboard PNG : {DASHBOARD_PATH}")
    print(f"  - Annual Revenue: ₹{df['Revenue_Lakhs'].sum():,.2f} Lakhs")
    print(f"  - Annual Profit : ₹{df['Profit_Lakhs'].sum():,.2f} Lakhs")


if __name__ == "__main__":
    main()
