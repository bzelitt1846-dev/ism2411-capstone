# ISM2411 Capstone — Accounting Analysis
# Author: Bryan Zelitt
# Date:   12/6/26

# Business Questions:
#   1. How much did each vendor spend in every expense category?
#   2. Is there a seasonal pattern in sales? Which months are strongest, and by how much above the annual average?
#   3. Are there product categories with a disproportionately high share of returns (negative amount rows)?

# AI Disclosure: Used AI to assist writing the code for formating the graphs.


import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_accounting.csv"
df = pd.read_csv(DATA_FILE)
pd.options.display.float_format = "{:,.2f}".format
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
# ── 2. CLEAN ──────────────────────────────────────────────────
# Document every decision with a comment explaining WHY.

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Standardize category names before grouping so misspellings are combined. 
df["expense_category"] = (  # This is done to 
    df["expense_category"]
    .str.strip()
    .str.title()
    .replace({"Sofware": "Software", "Office Suplies": "Office Supplies"})
)

# Parse amounts before analytical cleaning so the amount report can use
# every source row with valid vendor, category, and amount values.
df["amount"] = df["amount"].str.replace("$", "", regex=False)
df["amount"] = df["amount"].str.replace(",", "", regex=False).astype(float)
amount_df = df[["vendor", "expense_category", "amount"]].dropna().copy()
amount_df["vendor"] = amount_df["vendor"].str.strip()

# Drop rows missing essential identifiers
# Reason: cannot attribute cost without an order date
df = df.dropna(subset=["invoice_date", "department", "days_to_pay"])

# Parse Invoice_Date — coerce bad dates to NaT
df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")

# Exclude returns (negative amount)
# Reason: question focuses on forward sales; returns analyzed separately
df_with_negatives = df.copy()
df_with_negatives['month'] = df_with_negatives['invoice_date'].dt.month
df = df[df["amount"] >= 0]

# Remove impossible values that describe() reveals
# Reason: a quantity of 9999 is a placeholder someone typed, not a real order
df = df[df["payment_terms"] != 9999]

# Fill missing payment_terms with median (low %, aggregate impact minimal)
df['payment_terms'] = df['payment_terms'].astype(str).str.replace("Net", "", case=False, regex=False).str.strip() # This code is added so I can find the median number of days to pay in a contract. 
df['payment_terms'] = pd.to_numeric(df['payment_terms'], errors='coerce') # This code is added to transform the paymnet terms column into numbers so a median can be found. 
df["payment_terms"] = df["payment_terms"].fillna(df["payment_terms"].median())

# Remove duplicates
df = df.drop_duplicates()
print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ──────────────────────────────────────── Alterned the names to fit the new data set.
df["cost"] = df["amount"] * df["payment_terms"]
df["month"] = df["invoice_date"].dt.month
df["quarter"] = df["invoice_date"].dt.quarter

print("\ncost by Category:")
print(df.groupby("expense_category")["cost"].sum().sort_values(ascending=False)) # This code is added to show the cost by category.



# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):") # This is the base cleaning code altered to include the proper variable. 
print(df.describe())
print("\ncost by Vendor:")
print(df.groupby("vendor")["cost"].sum().sort_values(ascending=False))

print("\nCosts per Month:")
monthly_costs = df.groupby("month")["cost"].sum().reset_index() # This code is used to show the costs of the business for each month of the year.
print(monthly_costs)

neg_categories = df_with_negatives[df_with_negatives['amount'] < 0]['expense_category'].unique() # This code allows me to view which categories have negative values (profit) and it will allow me to make a graph to show what categories gave us profit. 
pivot_df = (df_with_negatives.groupby(['month', 'expense_category'])['amount'].sum().unstack(fill_value=0).sort_index())


# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# How much did each vendor spend in every expense category?
# The code below shows how 
# print("\ncost by Category:")
# print(df.groupby("expense_category")["cost"].sum().sort_values(ascending=False))

plt.figure(figsize=(12, 8))
sns.barplot(
    x="expense_category",
    y="cost",
    data=df.groupby("expense_category", as_index=False)["cost"].sum(),
    palette="viridis",
)
plt.title("Costs by Expense Category")
plt.xlabel("Expense Category")
plt.ylabel("Costs")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig('charts/costs_by_category.png', dpi=300)
plt.show()

# Consulting is the highest cost to the company, by far costing 307 million dollars, next is equipment at 194 million dollars, and finally softwear at 177 million dollars. 

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Is there a seasonal pattern in sales? Which months are strongest, and by how much above the annual average?

# print("\nCosts per Month:")
# monthly_costs = df.groupby("month")["cost"].sum().reset_index()
# print(monthly_costs)

plt.figure(figsize=(10, 5))
plt.plot(
    monthly_costs.index,
    monthly_costs['cost'].values,
    marker='o',
    color = '#1f77b4',
    linewidth=2,
    markersize=6,
)

plt.title('Monthly cost Trend', fontsize=14, fontweight='bold')
plt.xlabel('Month', fontsize=12)
plt.ylabel('Total cost ($)', fontsize=12)
plt.xticks(range(0, 12), labels=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()

plt.savefig('charts/monthly_cost_trend.png')
plt.show()

# This chart shows that during Q4 costs increase significantly. During the month of may costs decreased. 

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Are there product categories with a disproportionately high share of returns (negative amount rows)?

# neg_categories = df_with_negatives[df_with_negatives['amount'] < 0]['expense_category'].unique() 
# pivot_df = (df_with_negatives.groupby(['month', 'expense_category'])['amount'].sum().unstack(fill_value=0).sort_index())

ax = pivot_df.plot(kind="bar", figsize= (11,6), width= 0.8)

plt.axhline(0, color= "black", linewidth=1)
plt.title("Monthly Net Amount for Categories with Negative Values")
plt.xlabel("Month")
plt.ylabel("Amount (Hundred Thousand $)")
plt.xticks(range(0, 12), labels=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
plt.legend(title="Expense Categories", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("charts/monthly_returns_per_category.png")
plt.show()

# This graph shows that each category gives at least a very small amount of kickback for their costs. 

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")