"""Read orders.csv, print a short sales summary and save two charts."""
import matplotlib.pyplot as plt
import pandas as pd

# 1. Load the data
orders = pd.read_csv("orders.csv", parse_dates=["order_date"])

# 2. Check it before using it
print("Missing values:", orders.isna().sum().sum())
print("Duplicate orders:", orders["order_id"].duplicated().sum())

# 3. Work out the main figures
revenue = orders["revenue"].sum()
print(f"\nOrders: {len(orders):,}")
print(f"Revenue: £{revenue:,.2f}")
print(f"Average order: £{revenue / len(orders):,.2f}")

orders_per_customer = orders["customer_id"].value_counts()
repeat_share = (orders_per_customer > 1).mean()
print(f"Customers who ordered more than once: {repeat_share:.1%}")

# 4. Group by month and by country
monthly = orders.groupby(orders["order_date"].dt.to_period("M"))["revenue"].sum()
countries = orders.groupby("country")["revenue"].sum().nlargest(5)
print("\nTop 5 countries by revenue:")
print(countries.map("£{:,.2f}".format).to_string())

# 5. Save the charts
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(monthly.index.strftime("%b %y"), monthly / 1000, marker="o")
ax.set(title="Monthly revenue", ylabel="Revenue (£ thousands)", ylim=(0, None))
fig.tight_layout()
fig.savefig("monthly_revenue.png", dpi=120)

fig, ax = plt.subplots(figsize=(9, 4))
bars = ax.barh(countries.index[::-1], countries[::-1] / 1000)
ax.bar_label(bars, fmt="£%.0fk", padding=4)
ax.margins(x=0.1)
ax.set(title="Top 5 countries by revenue", xlabel="Revenue (£ thousands)")
fig.tight_layout()
fig.savefig("top_countries.png", dpi=120)
print("\nSaved monthly_revenue.png and top_countries.png")
