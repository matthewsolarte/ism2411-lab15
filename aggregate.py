from calendar import month_abbr, month_name
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import pandas as pd
import seaborn as sns

root = Path(__file__).resolve().parent
charts = root / "charts"
charts.mkdir(exist_ok=True)
df = pd.read_csv(root / "data" / "clean_sales.csv", parse_dates=["order_date"])
sns.set_theme(style="whitegrid")


def save_chart(fig, filename):
    fig.tight_layout()
    fig.savefig(charts / filename, dpi=160)
    plt.close(fig)


# Q1. Which region generated the most revenue?
regions = df.groupby("region")["revenue"].sum().reset_index()
regions = regions.sort_values("revenue", ascending=False)
top = regions.iloc[0]
fig, ax = plt.subplots(figsize=(8, 4.5))
# Seaborn's horizontal grid makes it easier to compare the bar heights.
sns.barplot(data=regions, x="region", y="revenue", order=regions["region"],
            color="#247c92", errorbar=None, ax=ax)
ax.set(title=f"{top['region']} leads in total revenue", xlabel="Region",
       ylabel="Total revenue (USD)")
ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
save_chart(fig, "q1_revenue_by_region.png")
# South led all regions with $575,322.98 in revenue.
print(f"{top['region']} led all regions with ${top['revenue']:,.2f} in revenue.")

# Q2. When did monthly revenue peak?
df["month"] = df["order_date"].dt.month
monthly = df.groupby("month")["revenue"].sum().reindex(range(1, 13), fill_value=0)
peak = monthly.idxmax()
above_average = (monthly.loc[peak] / monthly.mean() - 1) * 100
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(monthly.index, monthly, marker="o", color="#247c92")
ax.set_xticks(monthly.index, list(month_abbr)[1:])
ax.set(title=f"Monthly revenue peaked in {month_name[peak]}", xlabel="Month",
       ylabel="Total revenue (USD)")
ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
save_chart(fig, "q2_monthly_trend.png")
# December led at $198,798.23, 31.2% above the monthly average.
print(f"{month_name[peak]} peaked at ${monthly.loc[peak]:,.2f}, "
      f"{above_average:.1f}% above the monthly average of ${monthly.mean():,.2f}.")

# Q3. What does a typical order look like?
mean = df["revenue"].mean()
median = df["revenue"].median()
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(df["revenue"], bins=20, color="#247c92", edgecolor="white")
ax.axvline(median, color="#973c14", linestyle="--", label=f"Median ${median:,.2f}")
ax.axvline(mean, color="#20244a", linestyle=":", label=f"Mean ${mean:,.2f}")
ax.legend()
ax.set(title="Most orders are smaller, with a long right tail",
       xlabel="Revenue per order (USD)", ylabel="Number of orders")
ax.xaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
save_chart(fig, "q3_order_distribution.png")
print(f"Median order size: ${median:,.2f}. Mean order size: ${mean:,.2f}.")
# The right tail pulls the mean up, so the median better represents a typical order.
print("The distribution is right-skewed, so the median better represents a "
      "typical order because a few large orders pull the mean up.")

# Q4. Which product categories bring in the most revenue per order?
# A sorted horizontal bar chart makes category rankings easy to compare
# and leaves room for longer category names.
categories = df.groupby("product_category")["revenue"].mean().sort_values()
fig, ax = plt.subplots(figsize=(8, 5))
colors = ["#247c92"] * (len(categories) - 1) + ["#973c14"]
ax.barh(categories.index, categories.values, color=colors)
ax.set(title=f"{categories.idxmax()} has the highest average order revenue",
       xlabel="Average revenue per order (USD)", ylabel="Product category")
ax.xaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
save_chart(fig, "q4_custom.png")
print(f"{categories.idxmax()} led categories at ${categories.max():,.2f} per order.")

# Exercise 6. How do regional order volume and average order value compare?
region_summary = df.groupby("region").agg(
    total_revenue=("revenue", "sum"),
    order_count=("order_id", "count"),
)
region_summary["average_order_value"] = (
    region_summary["total_revenue"] / region_summary["order_count"]
)
print(region_summary.round(2))
print(f"Average regional revenue: ${regions['revenue'].mean():,.2f}")

# South had the most orders (1,457). North had the highest average
# order value ($423.03).

# Self-assessment 1
# The first two titles identify South and December immediately. The histogram
# shows the long right tail and labels the mean and median. The custom chart
# highlights Electronics and sorts the categories so their rank is clear.
#
# Self-assessment 2
# South generated $575,322.98, about 29.0% above the regional average.
# December generated $198,798.23, 31.2% above the monthly average.
# The median order was $143.00, while the $388.99 mean was about 2.7 times
# the median because a smaller number of high-value orders pulled it up.
#
# Self-assessment 3
# The histogram took the most interpretation. Comparing the mean and median
# with the shape of the chart helped me explain what a typical order looks
# like. For the capstone, I would label both values again.
