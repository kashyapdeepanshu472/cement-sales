from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
plt.rcParams["figure.dpi"] = 150

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "Cement_Business_Sales_Credit_Analysis_2026.xlsx"

# 1. Load cleaned dataset
df = pd.read_excel(file_path, sheet_name="Daily_Logbook_Clean")
df["Date"] = pd.to_datetime(df["Date"])

# Filter revenue-generating entries (exclude supplier payments & internal use)
sales_df = df[df["Entry_Type"].isin(["Sale", "Book Dispatch"])].copy()
sales_df["Cleared_Sales_INR"] = sales_df["Total_Amount_INR"] - sales_df["Credit_Pending_INR"]

# 2. Print summary metrics in VS Code terminal
gross_sales = sales_df["Total_Amount_INR"].sum()
credit_issued = sales_df["Credit_Pending_INR"].sum()
cleared_sales = sales_df["Cleared_Sales_INR"].sum()
credit_pct = (credit_issued / gross_sales) * 100
total_bags = sales_df.loc[sales_df["Unit"] == "Bags", "Quantity"].sum()

print(f"Total Sales Entries : {len(sales_df)}")
print(f"Gross Sales (INR)   : Rs.{gross_sales:,.0f}")
print(f"Cleared Sales (INR) : Rs.{cleared_sales:,.0f} ({100 - credit_pct:.1f}%)")
print(f"Credit Issued (INR) : Rs.{credit_issued:,.0f} ({credit_pct:.1f}%)")
print(f"Total Cement Bags   : {total_bags:,.0f} bags")

# 3. Chart 1: Monthly Cleared Sales vs Credit Issued
monthly = sales_df.groupby("Month")[["Cleared_Sales_INR", "Credit_Pending_INR"]].sum()
monthly.plot(
    kind="bar",
    stacked=True,
    figsize=(9, 5),
    color=["#2C5364", "#D9534F"]
)
plt.title("Monthly Revenue: Cleared Cash Sales vs. Credit (N.C) Issued (Apr-Sep 2026)", fontsize=12, fontweight="bold")
plt.xlabel("Month")
plt.ylabel("Amount (INR)")
plt.xticks(rotation=0)
plt.legend(["Cleared / Cash Sales (Rs.)", "Credit / N.C Issued (Rs.)"])
plt.tight_layout()
plt.savefig(BASE_DIR / "1_monthly_sales_vs_credit.png", dpi=300)
plt.close()

# 4. Chart 2: Revenue by Material Category
cat_sales = sales_df.groupby("Category")["Total_Amount_INR"].sum().sort_values(ascending=True)
plt.figure(figsize=(9, 5))
bars = plt.barh(cat_sales.index, cat_sales.values, color="#1E3A4C")
plt.title("Total Sales Revenue by Material Category (INR)", fontsize=12, fontweight="bold")
plt.xlabel("Revenue (INR)")
for bar in bars:
    plt.text(
        bar.get_width() + 5000,
        bar.get_y() + bar.get_height() / 2,
        f"Rs.{bar.get_width():,.0f}",
        va="center",
        fontsize=9
    )
plt.xlim(0, cat_sales.max() * 1.18)
plt.tight_layout()
plt.savefig(BASE_DIR / "2_sales_by_category.png", dpi=300)
plt.close()

# 5. Chart 3: Top 10 Anonymized Customers by Credit Exposure
top_credit = (
    sales_df[sales_df["Customer_ID"].str.startswith("Customer_")]
    .groupby("Customer_ID")["Credit_Pending_INR"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .sort_values(ascending=True)
)
plt.figure(figsize=(9, 5))
bars = plt.barh(top_credit.index, top_credit.values, color="#C0392B")
plt.title("Top 10 Accounts by Credit (N.C / Pending) Exposure", fontsize=12, fontweight="bold")
plt.xlabel("Credit Recorded (INR)")
for bar in bars:
    plt.text(
        bar.get_width() + 800,
        bar.get_y() + bar.get_height() / 2,
        f"Rs.{bar.get_width():,.0f}",
        va="center",
        fontsize=9
    )
plt.xlim(0, top_credit.max() * 1.18)
plt.tight_layout()
plt.savefig(BASE_DIR / "3_top_credit_customers.png", dpi=300)
plt.close()

print("Charts saved successfully in:", BASE_DIR)