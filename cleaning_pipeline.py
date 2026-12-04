
import pandas as pd
import numpy as np


def clean_agent_data(txns, agents):
    """
    Clean agent transaction data and merge it with agent information.

    Parameters:
        txns (DataFrame): Raw agent transactions.
        agents (DataFrame): Agent master dataset.

    Returns:
        tuple: Cleaned transaction DataFrame and cleaning log.
    """

    # Work on copies to preserve the original datasets
    clean_df = txns.copy()
    agents_df = agents.copy()

    log = []

    def record(issue, dimension, column, rows_affected, action):
        log.append({
            "issue": issue,
            "dimension": dimension,
            "column": column,
            "rows_affected": rows_affected,
            "action": action
        })

    # 1. Remove duplicate transactions
    duplicates = clean_df["txn_id"].duplicated().sum()

    clean_df = clean_df.drop_duplicates(
        subset="txn_id",
        keep="first"
    ).copy()

    record(
        "Duplicate transactions",
        "Uniqueness",
        "txn_id",
        duplicates,
        "Removed duplicate transaction IDs, keeping the first occurrence"
    )

    # 2. Standardise transaction types
    original_types = clean_df["txn_type"].copy()

    clean_df["txn_type"] = (
        clean_df["txn_type"]
        .str.strip()
        .str.capitalize()
    )

    changed_types = (
        original_types.fillna("").astype(str)
        != clean_df["txn_type"].fillna("").astype(str)
    ).sum()

    record(
        "Inconsistent transaction type formatting",
        "Consistency",
        "txn_type",
        changed_types,
        "Removed extra spaces and standardised capitalisation"
    )

    # 3. Convert amount to numeric
    original_amount = clean_df["amount"].copy()

    clean_df["amount"] = pd.to_numeric(
        clean_df["amount"],
        errors="coerce"
    )

    invalid_amounts = (
        original_amount.notna() & clean_df["amount"].isna()
    ).sum()

    record(
        "Non-numeric transaction amounts",
        "Validity",
        "amount",
        invalid_amounts,
        "Converted amounts to numeric; invalid values became missing"
    )

    # 4. Convert transaction dates to datetime
    original_dates = clean_df["txn_date"].copy()

    clean_df["txn_date"] = pd.to_datetime(
        clean_df["txn_date"],
        format="mixed",
        errors="coerce"
    )

    invalid_dates = (
        original_dates.notna() & clean_df["txn_date"].isna()
    ).sum()

    record(
        "Invalid transaction dates",
        "Validity",
        "txn_date",
        invalid_dates,
        "Converted dates to datetime format"
    )

    # 5. Impute missing amounts using transaction-type medians
    clean_df["amount_imputed"] = clean_df["amount"].isna()

    missing_amounts = clean_df["amount_imputed"].sum()

    type_medians = clean_df.groupby("txn_type")["amount"].transform("median")

    clean_df["amount"] = clean_df["amount"].fillna(type_medians)

    # Fallback to the overall median if a transaction type has no median
    clean_df["amount"] = clean_df["amount"].fillna(
        clean_df["amount"].median()
    )

    record(
        "Missing transaction amounts",
        "Completeness",
        "amount",
        missing_amounts,
        "Imputed missing values using transaction-type medians"
    )

    # 6. Detect outliers using the IQR method
    Q1 = clean_df["amount"].quantile(0.25)
    Q3 = clean_df["amount"].quantile(0.75)
    IQR = Q3 - Q1

    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    clean_df["is_outlier"] = (
        (clean_df["amount"] < lower_bound) |
        (clean_df["amount"] > upper_bound)
    )

    outlier_count = clean_df["is_outlier"].sum()

    record(
        "Statistical outliers",
        "Accuracy",
        "amount",
        outlier_count,
        "Flagged IQR outliers for investigation; did not delete them"
    )

    # 7. Merge with the agents dataset
    clean_df = clean_df.merge(
        agents_df[["agent_id", "county"]],
        on="agent_id",
        how="left",
        indicator=True
    )

    unknown_agents = (clean_df["_merge"] == "left_only").sum()

    record(
        "Unknown agent IDs",
        "Referential integrity",
        "agent_id",
        unknown_agents,
        "Retained unmatched transactions; county remains missing"
    )

    clean_df = clean_df.drop(columns=["_merge"])

    # Return cleaned data and cleaning log
    return clean_df, log
