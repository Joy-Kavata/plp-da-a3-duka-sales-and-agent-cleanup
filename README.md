
# Duka Sales Exploration and Agent Network Clean-Up

This repository covers half-year sales exploration for Duka Electronics (`duka_sales_exploration.ipynb`, `excel/duka_branch_summary.xlsx`, `outputs/premium_online_coast_capital.csv`) and auditing, cleaning, and summarising mobile money agent transactions (`cleaning_pipeline.py`, `agent_cleanup.ipynb`, `outputs/agent_transactions_clean.csv`).

## How to Regenerate Data and Run the Notebooks

1. Install dependencies from `requirements.txt`: `pip install -r requirements.txt`
2. Run `generate_data.py` in Google Colab or locally to create the raw CSV datasets (`duka_sales.csv`, `agents.csv`, `agent_transactions.csv`).
3. Restart and run all cells from top to bottom in `duka_sales_exploration.ipynb` and `agent_cleanup.ipynb` so all outputs remain visible.

## Duka Executive Summary

- Duka Electronics recorded **1,000** orders across five branches and three channels during January–June 2026.
- Replace the remaining bracketed figures in `duka_sales_exploration.ipynb` with your exact computed total revenue and top branch revenue after running all cells.
- Weekend vs. weekday order counts, total revenue, and average order values are calculated in Task 5 of `duka_sales_exploration.ipynb`.
- Best vs. worst month revenue and percentage difference are calculated in Task 6 of `duka_sales_exploration.ipynb`.
- Premium (`>= KES 28,000`), Online orders from Nairobi and Mombasa are exported to `outputs/premium_online_coast_capital.csv` in Task 7.

## Agent Data Before-and-After Row Count

- Before cleaning (`agent_transactions.csv`): **612** rows.
- After cleaning (`outputs/agent_transactions_clean.csv`): **600** rows (`12` duplicate `txn_id` rows removed; `8` rows with unknown agent `AG099` retained and flagged).
