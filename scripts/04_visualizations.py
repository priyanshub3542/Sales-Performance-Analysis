"""
04_visualizations.py
====================
Creates publication-quality charts for the sales analysis.
All charts are saved as high-DPI PNGs.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

# ─── Configuration ──────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CLEAN_PATH = os.path.join(BASE_DIR, "data", "cleaned", "sales_cleaned.csv")
CHARTS_DIR = os.path.join(BASE_DIR, "outputs", "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

# ─── Style Setup ────────────────────────────────────────────────
plt.style.use("seaborn-v0_8-darkgrid")
sns.set_palette("husl")

# Custom color palette
COLORS = {
    "primary": "#2563EB",
    "secondary": "#7C3AED",
    "accent": "#F59E0B",
    "success": "#10B981",
    "danger": "#EF4444",
    "info": "#06B6D4",
    "dark": "#1E293B",
    "light": "#F8FAFC",
}

CATEGORY_COLORS = {
    "Technology": "#2563EB",
    "Furniture": "#7C3AED",
    "Office Supplies": "#F59E0B",
}

REGION_COLORS = {
    "North": "#2563EB",
    "South": "#10B981",
    "East": "#F59E0B",
    "West": "#EF4444",
}


def format_inr(x, pos=None):
    """Format numbers as INR (₹) with K/L/Cr suffixes."""
    if x >= 1e7:
        return f"₹{x/1e7:.1f}Cr"
    elif x >= 1e5:
        return f"₹{x/1e5:.1f}L"
    elif x >= 1e3:
        return f"₹{x/1e3:.0f}K"
    return f"₹{x:.0f}"


def save_chart(fig, name):
    """Save chart with consistent settings."""
    path = os.path.join(CHARTS_DIR, f"{name}.png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white", edgecolor="none")
    plt.close(fig)
    print(f"   ✓ Saved: {name}.png")


def chart_1_revenue_trend(df):
    """Monthly revenue trend line chart."""
    monthly = df.groupby(["Year", "Month"]).agg(
        Revenue=("Sales", "sum"),
        Profit=("Profit", "sum")
    ).reset_index()
    monthly["Date"] = pd.to_datetime(
        monthly["Year"].astype(str) + "-" + monthly["Month"].astype(str) + "-01"
    )
    monthly = monthly.sort_values("Date")

    fig, ax = plt.subplots(figsize=(14, 6))
    ax.fill_between(monthly["Date"], monthly["Revenue"], alpha=0.15, color=COLORS["primary"])
    ax.plot(monthly["Date"], monthly["Revenue"], color=COLORS["primary"],
            linewidth=2, label="Revenue", marker="", markersize=3)
    ax.plot(monthly["Date"], monthly["Profit"], color=COLORS["success"],
            linewidth=2, label="Profit", alpha=0.8)

    ax.set_title("Monthly Revenue & Profit Trend (2021–2025)", fontsize=16, fontweight="bold", pad=15)
    ax.set_xlabel("Date", fontsize=12)
    ax.set_ylabel("Amount (₹)", fontsize=12)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(format_inr))
    ax.legend(fontsize=11, framealpha=0.9)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    save_chart(fig, "01_revenue_trend")


def chart_2_category_pie(df):
    """Category revenue pie chart — showing Technology ~40%."""
    cat_rev = df.groupby("Category")["Sales"].sum().sort_values(ascending=False)
    colors = [CATEGORY_COLORS.get(c, "#888") for c in cat_rev.index]
    total = cat_rev.sum()

    fig, ax = plt.subplots(figsize=(8, 8))
    wedges, texts, autotexts = ax.pie(
        cat_rev, labels=cat_rev.index, autopct=lambda p: f"{p:.1f}%\n₹{total*p/100:,.0f}",
        colors=colors, startangle=90, pctdistance=0.75,
        wedgeprops=dict(width=0.5, edgecolor="white", linewidth=3),
        textprops={"fontsize": 12}
    )
    for autotext in autotexts:
        autotext.set_fontsize(10)
        autotext.set_fontweight("bold")

    ax.set_title("Revenue Distribution by Category", fontsize=16, fontweight="bold", pad=20)

    # Add center text
    ax.text(0, 0, f"Total\n₹{total:,.0f}", ha="center", va="center",
            fontsize=13, fontweight="bold", color=COLORS["dark"])

    fig.tight_layout()
    save_chart(fig, "02_category_revenue_pie")


def chart_3_regional_performance(df):
    """Regional performance grouped bar chart."""
    region = df.groupby("Region").agg(
        Revenue=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Orders=("Order_ID", "count")
    ).reset_index().sort_values("Revenue", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 6))
    y_pos = np.arange(len(region))
    bar_height = 0.35

    bars1 = ax.barh(y_pos - bar_height/2, region["Revenue"], bar_height,
                     label="Revenue", color=COLORS["primary"], alpha=0.85)
    bars2 = ax.barh(y_pos + bar_height/2, region["Profit"], bar_height,
                     label="Profit", color=COLORS["success"], alpha=0.85)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(region["Region"], fontsize=12)
    ax.set_xlabel("Amount (₹)", fontsize=12)
    ax.set_title("Regional Performance — Revenue vs Profit", fontsize=16, fontweight="bold", pad=15)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(format_inr))
    ax.legend(fontsize=11)

    # Add value labels
    for bar in bars1:
        width = bar.get_width()
        ax.text(width + width*0.01, bar.get_y() + bar.get_height()/2,
                format_inr(width), ha="left", va="center", fontsize=9)

    fig.tight_layout()
    save_chart(fig, "03_regional_performance")


def chart_4_top_products(df):
    """Top 10 products by revenue — horizontal bar chart."""
    top = df.groupby("Product_Name")["Sales"].sum().nlargest(10).sort_values()

    fig, ax = plt.subplots(figsize=(12, 7))
    colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(top)))
    bars = ax.barh(range(len(top)), top.values, color=colors, edgecolor="white", linewidth=0.5)

    ax.set_yticks(range(len(top)))
    ax.set_yticklabels(top.index, fontsize=10)
    ax.set_xlabel("Total Revenue (₹)", fontsize=12)
    ax.set_title("Top 10 Products by Revenue", fontsize=16, fontweight="bold", pad=15)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(format_inr))

    for bar in bars:
        width = bar.get_width()
        ax.text(width + width*0.01, bar.get_y() + bar.get_height()/2,
                format_inr(width), ha="left", va="center", fontsize=9, fontweight="bold")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    save_chart(fig, "04_top_products")


def chart_5_yoy_growth(df):
    """Year-over-Year revenue growth bar chart."""
    yearly = df.groupby("Year")["Sales"].sum().reset_index()
    yearly["YoY_Growth"] = yearly["Sales"].pct_change() * 100

    fig, ax1 = plt.subplots(figsize=(10, 6))

    # Revenue bars
    bar_colors = [COLORS["primary"]] * len(yearly)
    bars = ax1.bar(yearly["Year"].astype(str), yearly["Sales"],
                    color=bar_colors, alpha=0.8, width=0.6, label="Revenue")

    ax1.set_xlabel("Year", fontsize=12)
    ax1.set_ylabel("Revenue (₹)", fontsize=12, color=COLORS["primary"])
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(format_inr))
    ax1.tick_params(axis="y", labelcolor=COLORS["primary"])

    # YoY Growth line on secondary axis
    ax2 = ax1.twinx()
    growth_vals = yearly["YoY_Growth"].values
    years_str = yearly["Year"].astype(str).values
    # Only plot from second year onwards
    valid = ~np.isnan(growth_vals)
    ax2.plot(years_str[valid], growth_vals[valid], color=COLORS["danger"],
             marker="o", linewidth=2.5, markersize=8, label="YoY Growth %", zorder=5)

    for i in range(len(years_str)):
        if valid[i]:
            ax2.annotate(f"{growth_vals[i]:.1f}%",
                         (years_str[i], growth_vals[i]),
                         textcoords="offset points", xytext=(0, 12),
                         ha="center", fontsize=10, fontweight="bold", color=COLORS["danger"])

    ax2.set_ylabel("YoY Growth (%)", fontsize=12, color=COLORS["danger"])
    ax2.tick_params(axis="y", labelcolor=COLORS["danger"])

    # Add revenue labels on bars
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2, height + height*0.01,
                 format_inr(height), ha="center", va="bottom", fontsize=10, fontweight="bold")

    ax1.set_title("Annual Revenue with YoY Growth", fontsize=16, fontweight="bold", pad=15)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=11)

    fig.tight_layout()
    save_chart(fig, "05_yoy_growth")


def chart_6_profit_margin_dist(df):
    """Profit margin distribution histogram."""
    fig, ax = plt.subplots(figsize=(10, 6))

    # Filter reasonable margins for visualization
    margins = df["Profit_Margin"][(df["Profit_Margin"] > -50) & (df["Profit_Margin"] < 100)]

    ax.hist(margins, bins=50, color=COLORS["primary"], alpha=0.7, edgecolor="white", linewidth=0.5)
    ax.axvline(margins.mean(), color=COLORS["danger"], linestyle="--", linewidth=2,
               label=f"Mean: {margins.mean():.1f}%")
    ax.axvline(margins.median(), color=COLORS["accent"], linestyle="--", linewidth=2,
               label=f"Median: {margins.median():.1f}%")

    ax.set_title("Profit Margin Distribution", fontsize=16, fontweight="bold", pad=15)
    ax.set_xlabel("Profit Margin (%)", fontsize=12)
    ax.set_ylabel("Frequency", fontsize=12)
    ax.legend(fontsize=11)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    save_chart(fig, "06_profit_margin_distribution")


def chart_7_discount_vs_profit(df):
    """Discount impact on profit margin — box plot."""
    fig, ax = plt.subplots(figsize=(10, 6))

    discount_labels = sorted(df["Discount"].unique())
    data_groups = [df[df["Discount"] == d]["Profit_Margin"].values for d in discount_labels]

    bp = ax.boxplot(data_groups, patch_artist=True,
                     labels=[f"{int(d*100)}%" for d in discount_labels],
                     medianprops=dict(color=COLORS["danger"], linewidth=2))

    colors = plt.cm.RdYlGn(np.linspace(0.8, 0.2, len(discount_labels)))
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax.set_title("Discount Impact on Profit Margin", fontsize=16, fontweight="bold", pad=15)
    ax.set_xlabel("Discount Level", fontsize=12)
    ax.set_ylabel("Profit Margin (%)", fontsize=12)
    ax.axhline(0, color="gray", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    save_chart(fig, "07_discount_vs_profit")


def chart_8_monthly_seasonality(df):
    """Monthly seasonality — average revenue by month across all years."""
    monthly_avg = df.groupby("Month")["Sales"].mean().reset_index()
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    fig, ax = plt.subplots(figsize=(12, 6))
    colors = [COLORS["primary"] if v >= monthly_avg["Sales"].median()
              else COLORS["info"] for v in monthly_avg["Sales"]]

    bars = ax.bar(month_names, monthly_avg["Sales"], color=colors, alpha=0.85,
                   edgecolor="white", linewidth=0.5, width=0.7)

    # Add trend line
    z = np.polyfit(range(12), monthly_avg["Sales"].values, 3)
    p = np.poly1d(z)
    ax.plot(month_names, p(range(12)), color=COLORS["danger"],
            linestyle="--", linewidth=2, alpha=0.7, label="Trend")

    ax.set_title("Monthly Revenue Seasonality (Average)", fontsize=16, fontweight="bold", pad=15)
    ax.set_xlabel("Month", fontsize=12)
    ax.set_ylabel("Average Revenue per Order (₹)", fontsize=12)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(format_inr))
    ax.legend(fontsize=11)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    save_chart(fig, "08_monthly_seasonality")


def main():
    print("=" * 65)
    print("  VISUALIZATION ENGINE")
    print("  Creating publication-quality charts")
    print("=" * 65)

    # Load data
    print("\n📂 Loading cleaned dataset...")
    df = pd.read_csv(CLEAN_PATH)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    print(f"   ✓ Loaded {len(df)} rows")

    print(f"\n📊 Generating 8 charts...\n")

    chart_1_revenue_trend(df)
    chart_2_category_pie(df)
    chart_3_regional_performance(df)
    chart_4_top_products(df)
    chart_5_yoy_growth(df)
    chart_6_profit_margin_dist(df)
    chart_7_discount_vs_profit(df)
    chart_8_monthly_seasonality(df)

    print(f"\n{'═' * 65}")
    print(f"  ✅ All 8 charts generated successfully!")
    print(f"  📁 Charts saved to: {CHARTS_DIR}")
    print(f"{'═' * 65}")


if __name__ == "__main__":
    main()
