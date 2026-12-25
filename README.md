# InsightIQ – Sales Analytics

**A Business Intelligence & Sales Analytics Project**

Developed as part of the **ReadyNest Corp. Winter Internship 2026–27 | Data Analytics**

---

## Project Overview

InsightIQ is a sales analytics and business intelligence project designed to transform raw global retail transaction data into meaningful business insights through Microsoft Power BI.

The project focuses on data quality assessment, data cleaning, transformation, data modelling, KPI development, and interactive dashboard creation. It aims to help understand sales performance, profitability, customer behaviour, regional performance, and time-based sales trends.

## Project Objectives

- Assess and prepare raw sales transaction data for analysis.
- Identify and handle data quality issues.
- Build a structured data model using Power BI.
- Develop standardized KPIs using DAX.
- Create an interactive dashboard for business performance analysis.
- Generate data-driven insights to support business understanding and decision-making.

## Dataset Overview

| Attribute | Details |
|---|---|
| Dataset | Global Superstore Sales |
| Original Source Filename | Global_Superstore2.csv |
| Repository Filename | Global_Superstore2.csv |
| Records | 51,290 |
| Original Columns | 24 |
| Order Date Range | 2011–2014 |
| File Format | CSV |
| Encoding | Windows-1252 |
| Source | [Kaggle: Global Super Store Dataset](https://www.kaggle.com/datasets/apoorvaappz/global-super-store-dataset) |

The dataset contains global retail sales transactions covering customer segments, product categories, geographical markets, order dates, shipping information, sales, discounts, and profit.

## Data Preparation & Transformation

Data preparation was performed using **Power Query in Microsoft Power BI Desktop**.

Key activities included:

- Importing the raw CSV dataset using Windows-1252 encoding.
- Promoting the first row to column headers.
- Removing the highly incomplete Postal Code column.
- Converting date and numeric columns using appropriate locales.
- Creating a composite Order Key using Order ID and Customer ID.
- Creating a dedicated Date dimension table using DAX.
- Establishing an active, single-direction, many-to-one relationship between the Sales and Date tables.

## Key Performance Indicators (KPIs)

Total Sales, Total Profit, Profit Margin %, Orders, Customers, AOV and Sales YoY %.

## Business Questions

The analysis is structured around five key business questions:

1. How have sales, profit, and orders evolved over time?
2. Which product categories and sub-categories generate the highest sales and profit?
3. How does sales and profitability performance vary across markets, regions, and countries?
4. How do sales, profit, and customer activity differ across customer segments?
5. How do discounts, shipping costs, shipping modes, and order priorities relate to profitability and fulfillment patterns?

## Dashboard

![InsightIQ dashboard](Dashboard/Dashboard%20view.png)

## Key Findings

- Sales rose from $2.26M (2011) to $4.30M (2014).
- Tables is the only loss-making sub-category.
- Order lines discounted above 20% lose about $815K in total.

## Repository Structure

```text
Dashboard/          Power BI file, PDF export and screenshot
Data/               Global_Superstore2.csv
Documentation/      Planning, data dictionary, cleaning and DAX documents
Notebooks/          Initial data check
Reports/            Data check report and final report
streamlit_app.py    Web version of the dashboard
requirements.txt
```

## Run the web app

```
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Global Superstore is a sample retail dataset, used here for learning.

**Disha Sharma** | ReadyNest Corp Winter Internship 2026-27, Data Analytics
