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

The project includes five finalized DAX measures:

| KPI | Purpose |
|---|---|
| Total Sales | Measures overall sales revenue. |
| Total Profit | Measures net profit or loss. |
| Profit Margin % | Evaluates profitability relative to sales. |
| Orders | Counts distinct customer-level order keys. |
| Customers | Counts distinct customer names. |

## Business Questions

The analysis is structured around five key business questions:

1. How have sales, profit, and orders evolved over time?
2. Which product categories and sub-categories generate the highest sales and profit?
3. How does sales and profitability performance vary across markets, regions, and countries?
4. How do sales, profit, and customer activity differ across customer segments?
5. How do discounts, shipping costs, shipping modes, and order priorities relate to profitability and fulfillment patterns?

## Repository Structure

```text
InsightIQ-Sales-Analytics/
│
├── data/
│   └── Raw_Sales_Dataset.csv
│
├── documentation/
│   ├── Data_Dictionary.xlsx
│   ├── Project_Planning_Final.docx
│   ├── Data_Cleaning_and_Transformation_Final.docx
│   └── DAX_Measures_Final.docx
│
├── dashboard/
│   └── InsightIQ.pbix
│
├── report/
│   └── Final_Report.pdf
│
└── README.md
```

## Project Deliverables

1. Raw Sales Dataset
2. Data Dictionary
3. Project Planning Document
4. Data Cleaning & Transformation Documentation
5. DAX Measures Documentation
6. Final Project Report
7. Interactive Power BI Dashboard

## Project Status

**Currently in Development**

Completed:
- Dataset selection and initial inspection
- Data cleaning and transformation
- Data dictionary preparation
- Date table and data modelling
- DAX measures development
- Project planning and documentation

Remaining:
- Interactive Power BI dashboard development
- Final project report
- Dashboard deployment and project presentation

## Internship Information

**Organization:** ReadyNest Corp.  
**Program:** Winter Internship 2026–27  
**Domain:** Data Analytics  
**Project:** InsightIQ – Sales Analytics

---

*This project is developed for educational and internship purposes as part of practical learning in business intelligence and data analytics.*
