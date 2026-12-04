# Duka Sales Exploration and Agent Network Clean-Up

## Project Overview

This project consists of two data analysis engagements:

1. **Duka Sales Exploration:** Analysis of sales performance across branches, products, months and sales channels to identify business trends and provide actionable insights.
2. **Agent Network Clean-Up:** Assessment and cleaning of agent transaction records to improve data quality, identify inconsistencies, detect outliers and connect transactions to agent information.

## Repository Contents

- `generate_data.py` – Generates the original Duka sales, agents and agent transactions datasets.
- `duka_sales_exploration.ipynb` – Performs Duka sales exploration and analysis.
- `agent_cleanup.ipynb` – Documents the agent transaction cleaning and analysis.
- `cleaning_pipeline.py` – Contains the reusable `clean_agent_data()` cleaning function.
- `requirements.txt` – Lists the required Python libraries.
- `excel/duka_branch_summary.xlsx` – Contains the branch revenue summary, regional lookup and PivotTable.
- `outputs/premium_online_coast_capital.csv` – Contains Premium Online orders from Nairobi and Mombasa.
- `outputs/agent_transactions_clean.csv` – Contains the cleaned and merged agent transaction records.

## Requirements and Instructions

The project uses Python, pandas and NumPy.

Install the required libraries using:

```bash
pip install -r requirements.txt
```

Generate the original datasets by running:

```bash
python generate_data.py
```

This generates:
- `duka_sales.csv`
- `agents.csv`
- `agent_transactions.csv`

Open and run the notebooks in Google Colab or Jupyter Notebook:

1. `duka_sales_exploration.ipynb`
2. `agent_cleanup.ipynb`

The agent cleaning notebook imports and uses the reusable function from `cleaning_pipeline.py`.

## Duka Sales Exploration – Executive Summary

- The analysis covered **1,000 sales orders** across five branches between January and June 2026.
- Total revenue amounted to **KES 71,792,500**, with Nairobi recording the highest branch revenue of KES 26,106,100.
- Laptops generated the highest product revenue of **KES 41,535,000**, while tablets recorded the highest sales volume at 691 units.
- April was the best-performing month, generating **KES 13,518,300**, while June recorded the lowest revenue at KES 10,903,400.
- A total of **83 Premium Online orders** from Nairobi and Mombasa generated KES 10,218,000 in revenue.

## Agent Network Clean-Up – Summary

The original agent transaction dataset contained **612 records**. After removing 12 duplicate transaction IDs, **600 unique transactions** remained.

The cleaning process:
- Standardised transaction types into Deposit and Withdrawal.
- Converted transaction amounts to numeric values and transaction dates to datetime format.
- Imputed 20 missing transaction amounts using transaction-type medians.
- Identified 53 statistical outliers using the IQR method.
- Identified seven transactions associated with the unmatched agent ID AG099.
- Preserved flagged outliers and unmatched transactions for further investigation.

The reusable cleaning function returns both the cleaned dataset and a cleaning log.

## Data Privacy

Customer personal information, including phone numbers, should be handled in accordance with the Kenya Data Protection Act, 2019. Personal data should be processed lawfully, securely and only for legitimate purposes. Unnecessary personal information should be excluded or anonymised during analysis.

## Conclusion

The project demonstrates practical data analysis, data cleaning, data quality assessment, business reporting and the development of reusable Python data processing functions. 
