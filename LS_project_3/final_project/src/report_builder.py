from __future__ import annotations

from pathlib import Path

import pandas as pd


def save_dataframe(dataframe: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    dataframe.to_csv(path, index=False, encoding="utf-8-sig")


def create_crawling_summary(raw_df: pd.DataFrame, target_count: int) -> pd.DataFrame:
    metrics = {
        "target_product_count": target_count,
        "collected_row_count": len(raw_df),
        "unique_product_count": raw_df["product_id"].nunique(),
        "duplicate_product_count": int(raw_df["product_id"].duplicated().sum()),
        "missing_product_id_count": int(raw_df["product_id"].isna().sum()),
        "missing_product_name_count": int(raw_df["product_name_raw"].eq("").sum()),
        "missing_brand_count": int(raw_df["brand_raw"].eq("").sum()),
        "missing_display_price_count": int(raw_df["display_price_raw"].eq("").sum()),
        "missing_benefit_price_count": int(raw_df["benefit_price_raw"].eq("").sum()),
        "subscription_product_count": int(raw_df["is_subscription"].sum()),
    }
    return pd.DataFrame([{"metric": key, "value": value} for key, value in metrics.items()])


def save_analysis_results(results: dict[str, pd.DataFrame], report_dir: Path) -> None:
    for name, dataframe in results.items():
        save_dataframe(dataframe, report_dir / f"{name}.csv")
