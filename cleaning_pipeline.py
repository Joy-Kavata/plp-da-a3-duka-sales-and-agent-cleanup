
import numpy as np
import pandas as pd


def clean_agent_data(txns: pd.DataFrame, agents: pd.DataFrame):
    """Clean raw mobile money agent transactions and merge with the agent register.

    Parameters
    ----------
    txns : pd.DataFrame
        Raw transaction records from the legacy extract.
    agents : pd.DataFrame
        Agent register containing agent_id, county, and onboarded date.

    Returns
    -------
    tuple[pd.DataFrame, list[str]]
        A tuple of (clean_df, log) where clean_df is the cleaned, merged
        DataFrame and log is a list of human-readable cleaning actions taken.
    """
    log = []
    df = txns.copy()

    # 1. Remove exact/duplicate transaction IDs (keeping first occurrence)
    initial_rows = len(df)
    dup_mask = df.duplicated(subset=["txn_id"], keep="first")
    dup_count = int(dup_mask.sum())
    df = df.loc[~dup_mask].copy()
    log.append(
        f"Deduplication: removed {dup_count} duplicate txn_id rows "
        f"({initial_rows} -> {len(df)} rows)."
    )

    # 2. Standardise txn_type to "Deposit" and "Withdrawal"
    cleaned_type = df["txn_type"].astype("string").str.strip().str.title()
    valid_types = {"Deposit", "Withdrawal"}
    invalid_type_count = int((~cleaned_type.isin(valid_types)).sum())
    df["txn_type"] = cleaned_type
    log.append(
        f"Standardised txn_type via strip + title case; "
        f"remaining non-standard/missing type rows: {invalid_type_count}."
    )

    # 3. Parse txn_date to datetime (handling mixed '/' and '-' separators)
    raw_dates = df["txn_date"].astype("string").str.strip().str.replace("/", "-", regex=False)
    parsed_dates = pd.to_datetime(raw_dates, format="%Y-%m-%d", errors="coerce")
    unparsed_dates = int(parsed_dates.isna().sum())
    df["txn_date"] = parsed_dates
    log.append(
        f"Parsed txn_date to datetime64[ns] after normalising '/' to '-'; "
        f"unparsed dates: {unparsed_dates}."
    )

    # 4. Convert amount to numeric, flag missing/invalid, and impute with median
    raw_amount_str = df["amount"].astype("string").str.strip()
    na_tokens = {"", "na", "n/a", "nan", "none", "null"}
    was_na_or_invalid = (
        df["amount"].isna()
        | raw_amount_str.isna()
        | raw_amount_str.str.lower().isin(na_tokens)
    )
    numeric_amount = pd.to_numeric(raw_amount_str, errors="coerce")
    invalid_or_missing_mask = numeric_amount.isna() | was_na_or_invalid
    imputed_count = int(invalid_or_missing_mask.sum())

    # Compute median from valid non-null amounts before imputation
    valid_median = float(numeric_amount.dropna().median())
    df["amount_imputed"] = invalid_or_missing_mask
    df["amount"] = numeric_amount.where(~invalid_or_missing_mask, valid_median).astype(float)
    log.append(
        f"Converted amount to numeric and imputed {imputed_count} missing/invalid "
        f"values using valid median ({valid_median:.2f}); flagged in 'amount_imputed'."
    )

    # 5. Flag outliers using the IQR method on numeric amount
    q1 = df["amount"].quantile(0.25)
    q3 = df["amount"].quantile(0.75)
    iqr = q3 - q1
    upper_fence = q3 + 1.5 * iqr
    lower_fence = q1 - 1.5 * iqr
    df["is_outlier"] = (df["amount"] < lower_fence) | (df["amount"] > upper_fence)
    outlier_count = int(df["is_outlier"].sum())
    log.append(
        f"Flagged {outlier_count} IQR outliers outside [{lower_fence:.2f}, {upper_fence:.2f}] "
        f"(Q1={q1:.2f}, Q3={q3:.2f}, IQR={iqr:.2f}) in 'is_outlier'."
    )

    # 6. Left-join transactions to agents register and handle unknown agents
    agents_clean = agents.drop_duplicates(subset=["agent_id"]).copy()
    merged = df.merge(
        agents_clean[["agent_id", "county", "onboarded"]],
        on="agent_id",
        how="left",
    )
    unknown_agent_mask = merged["county"].isna()
    unknown_agent_count = int(unknown_agent_mask.sum())
    merged["unknown_agent"] = unknown_agent_mask
    merged["county"] = merged["county"].fillna("Unknown")
    log.append(
        f"Left-joined with agents register: {unknown_agent_count} transactions "
        f"referenced unknown agent_ids; preserved rows with county='Unknown' "
        f"and unknown_agent=True."
    )

    # Format txn_date as ISO date string if needed while keeping clean ordering
    merged["txn_date"] = pd.to_datetime(merged["txn_date"]).dt.strftime("%Y-%m-%d")

    clean_cols = [
        "txn_id",
        "agent_id",
        "county",
        "onboarded",
        "unknown_agent",
        "txn_type",
        "amount",
        "txn_date",
        "amount_imputed",
        "is_outlier",
    ]
    clean_df = merged[clean_cols].copy()
    return clean_df, log
