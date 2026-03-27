# ==========================================
# BANKING FRAUD DETECTION PROJECT
# PYTHON + SQLITE (COLAB READY)
# Creates: banking_fraud.db
# Table: transactions
# ==========================================

import pandas as pd
import numpy as np
import sqlite3
import random
from datetime import datetime, timedelta

# For Colab download
try:
    from google.colab import files
    IN_COLAB = True
except:
    IN_COLAB = False

# ------------------------------
# 1. SET RANDOM SEED
# ------------------------------
random.seed(42)
np.random.seed(42)

# ------------------------------
# 2. BASIC MASTER VALUES
# ------------------------------
transaction_types = [
    "ATM Withdrawal", "POS Purchase", "Online Transfer",
    "UPI Payment", "NEFT", "IMPS", "Bill Payment"
]

locations = [
    "Chennai", "Madurai", "Coimbatore", "Salem", "Trichy",
    "Bangalore", "Hyderabad", "Mumbai", "Delhi", "Kochi"
]

# Some locations will have slightly higher fraud tendency
high_risk_locations = ["Mumbai", "Delhi", "Hyderabad"]

# ------------------------------
# 3. GENERATE TRANSACTIONS
# ------------------------------
num_transactions = 1500
start_date = datetime(2024, 1, 1)
end_date = datetime(2024, 12, 31)

rows = []

for i in range(1, num_transactions + 1):
    transaction_id = f"T{i:05d}"
    customer_id = f"C{random.randint(1, 300):04d}"   # 300 customers
    
    # Random transaction datetime
    tx_date = start_date + timedelta(days=random.randint(0, (end_date - start_date).days))
    tx_hour = random.randint(0, 23)
    tx_minute = random.randint(0, 59)
    tx_second = random.randint(0, 59)
    
    transaction_datetime = datetime(
        tx_date.year, tx_date.month, tx_date.day,
        tx_hour, tx_minute, tx_second
    )
    
    transaction_date = transaction_datetime.date()
    transaction_time = transaction_datetime.time().strftime("%H:%M:%S")
    transaction_hour = tx_hour
    
    transaction_type = random.choice(transaction_types)
    location = random.choice(locations)
    
    # ------------------------------
    # 4. FRAUD-AWARE AMOUNT GENERATION
    # ------------------------------
    # Base amount distribution
    if transaction_type in ["UPI Payment", "Bill Payment", "POS Purchase"]:
        amount = round(random.uniform(100, 15000), 2)
    elif transaction_type in ["ATM Withdrawal", "IMPS"]:
        amount = round(random.uniform(500, 30000), 2)
    else:  # Online Transfer, NEFT
        amount = round(random.uniform(1000, 120000), 2)
    
    # ------------------------------
    # 5. FRAUD PROBABILITY LOGIC
    # ------------------------------
    fraud_prob = 0.04  # base 4%
    
    # Late night transactions more risky
    if transaction_hour >= 22 or transaction_hour <= 4:
        fraud_prob += 0.08
    
    # High-value transactions more risky
    if amount > 50000:
        fraud_prob += 0.10
    
    # Online transfer types slightly riskier
    if transaction_type in ["Online Transfer", "IMPS", "NEFT"]:
        fraud_prob += 0.04
    
    # High-risk locations
    if location in high_risk_locations:
        fraud_prob += 0.05
    
    # Decide fraud
    is_fraud = 1 if random.random() < fraud_prob else 0
    
    # Fraud loss logic
    fraud_loss = amount if is_fraud == 1 else 0.0
    
    # Amount category
    if amount < 5000:
        amount_category = "Low"
    elif amount < 50000:
        amount_category = "Medium"
    else:
        amount_category = "High"
    
    rows.append({
        "transaction_id": transaction_id,
        "customer_id": customer_id,
        "transaction_date": str(transaction_date),
        "transaction_time": transaction_time,
        "transaction_hour": transaction_hour,
        "amount": amount,
        "amount_category": amount_category,
        "transaction_type": transaction_type,
        "location": location,
        "is_fraud": is_fraud,
        "fraud_loss": fraud_loss
    })

# Create DataFrame
df = pd.DataFrame(rows)

# ------------------------------
# 6. FEATURE ENGINEERING
# ------------------------------

# Customer transaction count
customer_counts = df.groupby("customer_id")["transaction_id"].count().reset_index()
customer_counts.columns = ["customer_id", "customer_transaction_count"]

df = df.merge(customer_counts, on="customer_id", how="left")

# Risk level logic
def assign_risk(row):
    score = 0
    
    if row["is_fraud"] == 1:
        score += 3
    if row["amount"] > 50000:
        score += 2
    if row["transaction_hour"] >= 22 or row["transaction_hour"] <= 4:
        score += 2
    if row["location"] in high_risk_locations:
        score += 1
    if row["customer_transaction_count"] > 8:
        score += 1
    
    if score >= 5:
        return "High"
    elif score >= 3:
        return "Medium"
    else:
        return "Low"

df["risk_level"] = df.apply(assign_risk, axis=1)

# ------------------------------
# 7. CREATE SQLITE DATABASE
# ------------------------------
db_name = "banking_fraud.db"
conn = sqlite3.connect(db_name)

# Save to SQLite table
df.to_sql("transactions", conn, if_exists="replace", index=False)

# ------------------------------
# 8. VERIFY TABLE
# ------------------------------
preview_query = """
SELECT * FROM transactions
LIMIT 10;
"""

preview_df = pd.read_sql_query(preview_query, conn)

print("✅ SQLite database created successfully!")
print(f"📁 Database file: {db_name}")
print("📊 Table created: transactions")
print(f"📈 Total Rows: {len(df)}")
print(f"👥 Unique Customers: {df['customer_id'].nunique()}")
print(f"🚨 Total Fraud Cases: {df['is_fraud'].sum()}")
print(f"💸 Total Fraud Loss: {round(df['fraud_loss'].sum(), 2)}")

print("\n🔍 Preview of transactions table:")
print(preview_df)

# ------------------------------
# 9. OPTIONAL QUICK ANALYSIS
# ------------------------------
fraud_rate = round(df["is_fraud"].mean() * 100, 2)
print(f"\n📌 Fraud Rate: {fraud_rate}%")

fraud_by_location = df.groupby("location")["is_fraud"].mean().sort_values(ascending=False) * 100
print("\n📍 Top Fraud-Prone Locations (%):")
print(fraud_by_location.head())

# ------------------------------
# 10. CLOSE CONNECTION
# ------------------------------
conn.close()

# ------------------------------
# 11. DOWNLOAD DATABASE (COLAB)
# ------------------------------
if IN_COLAB:
    files.download(db_name)
else:
    print("\nDownload the banking_fraud.db file from your current working directory.")