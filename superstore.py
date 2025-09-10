import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine

# Load Superstore dataset (CSV from Kaggle)
df = pd.read_csv("Superstore.csv", encoding="ISO-8859-1")

# Preview
print(df.head())
print(df.info())


# Drop irrelevant columns
df = df.drop(columns=["Row ID", "Postal Code"], errors='ignore')

# Convert Order Date & Ship Date
df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Ship Date"] = pd.to_datetime(df["Ship Date"])

# Create calculated fields
df["Profit Margin"] = (df["Profit"] / df["Sales"]).round(2)

# Handle missing values
df = df.dropna()

print(df.describe())


sales_trend = df.groupby("Order Date")["Sales"].sum()

plt.figure(figsize=(12,5))
plt.plot(sales_trend.index, sales_trend.values, color="blue")
plt.title("Sales Trend Over Time")
plt.xlabel("Date")
plt.ylabel("Total Sales")
plt.show()

plt.figure(figsize=(8,5))
sns.barplot(data=df, x="Category", y="Profit", estimator=sum, ci=None)
plt.title("Total Profit by Category")
plt.show()

plt.figure(figsize=(8,5))
sns.barplot(data=df, x="Region", y="Sales", estimator=sum, ci=None)
plt.title("Total Sales by Region")
plt.show()

plt.figure(figsize=(8,5))
sns.scatterplot(data=df, x="Discount", y="Profit", alpha=0.5)
plt.title("Discount Impact on Profit")
plt.show()

df.to_csv("Cleaned_Superstore.csv", index=False)


from urllib.parse import quote_plus

user = "root"
password = quote_plus("password@123")   # encodes @ into %40
host = "localhost"
port = "3306"
database = "superstore_db"

url = f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}"
print("Fixed URL:", url)

engine = create_engine(url)


import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

# --------------------------
# 1. Load your cleaned dataset
# --------------------------
df = pd.read_csv("Cleaned_Superstore.csv")

# --------------------------
# 2. Connection details
# --------------------------
user = "root"
password = quote_plus("password@123")   # Encode special chars like @
host = "localhost"
port = "3306"
database = "superstore_db"

# --------------------------
# 3. Create engine (without DB) to ensure database exists
# --------------------------
engine = create_engine(f"mysql+mysqlconnector://{user}:{password}@{host}:{port}")

with engine.connect() as conn:
    conn.execute(text("CREATE DATABASE IF NOT EXISTS superstore_db;"))
    print("✅ Database checked/created")

# --------------------------
# 4. Reconnect to the target database
# --------------------------
engine = create_engine(f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}")

# --------------------------
# 5. Push DataFrame into MySQL
# --------------------------
df.to_sql("sales", engine, if_exists="replace", index=False)
print("✅ Data loaded successfully into MySQL table 'sales'")

# --------------------------
# 6. Verify by querying back
# --------------------------
with engine.connect() as conn:
    result = conn.execute(text("SELECT COUNT(*) FROM sales;"))
    row_count = result.scalar()
    print(f"📊 Rows in 'sales' table: {row_count}")

    # Preview first 5 rows
    preview = pd.read_sql("SELECT * FROM sales LIMIT 5;", conn)
    print("\n🔍 Preview of data from MySQL:")
    print(preview)


import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

# --------------------------
# 1. Connect to MySQL
# --------------------------
user = "root"
password = quote_plus("password@123")   # encode special chars
host = "localhost"
port = "3306"
database = "superstore_db"

engine = create_engine(f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}")

# --------------------------
# 2. Example SQL Queries
# --------------------------

# Total Sales & Profit
query1 = "SELECT ROUND(SUM(Sales), 2) AS total_sales, ROUND(SUM(Profit), 2) AS total_profit FROM sales;"
total_sales_profit = pd.read_sql(query1, engine)
print("\n💰 Total Sales & Profit:")
print(total_sales_profit)

# Sales by Category
query2 = """
SELECT Category, 
       ROUND(SUM(Sales), 2) AS total_sales, 
       ROUND(SUM(Profit), 2) AS total_profit
FROM sales
GROUP BY Category
ORDER BY total_sales DESC;
"""
sales_by_category = pd.read_sql(query2, engine)
print("\n📊 Sales by Category:")
print(sales_by_category)

# Top 10 Customers
query3 = """
SELECT `Customer Name`, 
       ROUND(SUM(Sales), 2) AS total_sales
FROM sales
GROUP BY `Customer Name`
ORDER BY total_sales DESC
LIMIT 10;
"""
top_customers = pd.read_sql(query3, engine)
print("\n🏆 Top 10 Customers by Sales:")
print(top_customers)

# Region-wise Sales
query4 = """
SELECT Region, 
       ROUND(SUM(Sales), 2) AS total_sales, 
       ROUND(SUM(Profit), 2) AS total_profit
FROM sales
GROUP BY Region
ORDER BY total_sales DESC;
"""
region_sales = pd.read_sql(query4, engine)
print("\n🌍 Region-wise Sales:")
print(region_sales)

# Profit Margin by Sub-Category
query5 = """
SELECT `Sub-Category`, 
       ROUND(SUM(Profit) / NULLIF(SUM(Sales),0) * 100, 2) AS profit_margin_percent
FROM sales
GROUP BY `Sub-Category`
ORDER BY profit_margin_percent DESC;
"""
profit_margin = pd.read_sql(query5, engine)
print("\n📈 Profit Margin by Sub-Category:")
print(profit_margin)

# --------------------------
# 3. Visualizations
# --------------------------

# Sales by Category - Bar Plot
plt.figure(figsize=(8,5))
sns.barplot(x="Category", y="total_sales", data=sales_by_category, palette="Blues_d")
plt.title("Total Sales by Category")
plt.ylabel("Sales ($)")
plt.show()

# Top 10 Customers - Horizontal Bar
plt.figure(figsize=(10,6))
sns.barplot(x="total_sales", y="Customer Name", data=top_customers, palette="Greens_d")
plt.title("Top 10 Customers by Sales")
plt.xlabel("Sales ($)")
plt.show()

# Region-wise Sales - Bar Plot
plt.figure(figsize=(8,5))
sns.barplot(x="Region", y="total_sales", data=region_sales, palette="Oranges_d")
plt.title("Sales by Region")
plt.ylabel("Sales ($)")
plt.show()

# Profit Margin by Sub-Category - Bar Plot
plt.figure(figsize=(12,6))
sns.barplot(x="Sub-Category", y="profit_margin_percent", data=profit_margin, palette="Purples_d")
plt.title("Profit Margin by Sub-Category")
plt.ylabel("Profit Margin (%)")
plt.xticks(rotation=45)
plt.show()
