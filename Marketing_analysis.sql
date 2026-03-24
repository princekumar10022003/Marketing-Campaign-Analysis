CREATE DATABASE marketing_db;
USE marketing_db;

CREATE TABLE customers (
    ID INT PRIMARY KEY,
    Year_Birth INT,
    Education VARCHAR(50),
    Marital_Status VARCHAR(50),
    Income FLOAT,
    Kidhome INT,
    Teenhome INT,
    Dt_Customer DATE,
    Recency INT,
    MntWines FLOAT,
    MntFruits FLOAT,
    MntMeatProducts FLOAT,
    MntFishProducts FLOAT,
    MntSweetProducts FLOAT,
    MntGoldProds FLOAT,
    NumDealsPurchases INT,
    NumWebPurchases INT,
    NumCatalogPurchases INT,
    NumStorePurchases INT,
    NumWebVisitsMonth INT,
    Response INT,
    Complain INT,
    Country VARCHAR(50),
    
    -- Derived Columns
    Age INT,
    Total_Spend FLOAT,
    Total_Purchases INT,
    Children INT,
    Customer_Tenure INT
);

-- 1. Total Customers
SELECT COUNT(*) FROM customers;

-- 2. Response Rate
SELECT AVG(Response)*100 AS response_rate FROM customers;

-- 3. Avg Spend by Country
SELECT Country, AVG(Total_Spend) 
FROM customers
GROUP BY Country;

-- 4. High Value Customers
SELECT *
FROM customers
ORDER BY Total_Spend DESC
LIMIT 10;

-- 5. Channel Usage
SELECT 
    AVG(NumWebPurchases) AS web,
    AVG(NumStorePurchases) AS store,
    AVG(NumCatalogPurchases) AS catalog
FROM customers;