-- ==========================================
-- BANKING FRAUD DETECTION & RISK ANALYSIS
-- SQL QUERIES
-- ==========================================

-- 1. Total Transactions, Fraud Cases, Fraud Loss
SELECT 
    COUNT(DISTINCT transaction_id) AS total_transactions,
    SUM(is_fraud) AS fraud_cases,
    ROUND(SUM(fraud_loss), 2) AS total_fraud_loss
FROM transactions;

-- 2. Fraud Cases by Location
SELECT 
    location,
    SUM(is_fraud) AS fraud_cases,
    ROUND(SUM(fraud_loss), 2) AS fraud_loss
FROM transactions
GROUP BY location
ORDER BY fraud_cases DESC;

-- 3. Fraud Cases by Transaction Type
SELECT 
    transaction_type,
    SUM(is_fraud) AS fraud_cases,
    ROUND(SUM(fraud_loss), 2) AS fraud_loss
FROM transactions
GROUP BY transaction_type
ORDER BY fraud_cases DESC;

-- 4. Fraud by Transaction Hour
SELECT 
    transaction_hour,
    SUM(is_fraud) AS fraud_cases
FROM transactions
GROUP BY transaction_hour
ORDER BY transaction_hour;

-- 5. High-Value Transactions
SELECT *
FROM transactions
WHERE amount > 50000
ORDER BY amount DESC;

-- 6. High-Value Fraudulent Transactions
SELECT *
FROM transactions
WHERE amount > 50000
  AND is_fraud = 1
ORDER BY amount DESC;

-- 7. Top Customers by Transaction Volume
SELECT 
    customer_id,
    COUNT(transaction_id) AS transaction_count,
    ROUND(SUM(amount), 2) AS total_transaction_amount
FROM transactions
GROUP BY customer_id
ORDER BY transaction_count DESC
LIMIT 10;

-- 8. Risk Level Distribution
SELECT 
    risk_level,
    COUNT(transaction_id) AS transaction_count
FROM transactions
GROUP BY risk_level
ORDER BY transaction_count DESC;

-- 9. Top Fraud-Prone Locations
SELECT 
    location,
    SUM(is_fraud) AS fraud_cases
FROM transactions
GROUP BY location
ORDER BY fraud_cases DESC
LIMIT 5;

-- 10. High-Risk Transaction Monitor
SELECT 
    transaction_id,
    customer_id,
    transaction_type,
    amount,
    location,
    transaction_hour,
    is_fraud,
    risk_level
FROM transactions
WHERE risk_level = 'High'
ORDER BY amount DESC;