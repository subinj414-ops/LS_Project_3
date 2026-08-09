from __future__ import annotations

import pandas as pd


def _price_summary(dataframe: pd.DataFrame, group_column: str) -> pd.DataFrame:
    return (
        dataframe.dropna(subset=[group_column, "effective_price"])
        .groupby(group_column, dropna=False)
        .agg(
            product_count=("product_id", "nunique"),
            average_price=("effective_price", "mean"),
            median_price=("effective_price", "median"),
            minimum_price=("effective_price", "min"),
            maximum_price=("effective_price", "max"),
        )
        .round(0)
        .reset_index()
    )


def create_analysis_results(valid_df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    analysis = valid_df.loc[valid_df["purchase_type"].eq("purchase")].copy()
    discounted = analysis.dropna(subset=["benefit_price", "discount_amount", "calculated_discount_rate"])

    discount_columns = [
        "display_rank", "product_id", "brand", "product_name", "display_price",
        "benefit_price", "discount_amount", "calculated_discount_rate",
    ]
    discount_rate_top10 = discounted.sort_values(
        ["calculated_discount_rate", "discount_amount"], ascending=[False, False]
    ).head(10)[discount_columns]
    discount_amount_top10 = discounted.sort_values(
        ["discount_amount", "calculated_discount_rate"], ascending=[False, False]
    ).head(10)[discount_columns]

    price_bins = [0, 1_000_000, 1_500_000, 2_000_000, 2_500_000, 3_000_000, float("inf")]
    price_labels = ["100만원 미만", "100~150만원", "150~200만원", "200~250만원", "250~300만원", "300만원 이상"]
    analysis["price_range"] = pd.cut(analysis["effective_price"], bins=price_bins, labels=price_labels, right=False)
    price_range = analysis.groupby("price_range", observed=False).agg(product_count=("product_id", "nunique")).reset_index()
    price_range["product_ratio"] = (price_range["product_count"] / len(analysis) * 100).round(2)

    return {
        "discount_rate_top10": discount_rate_top10,
        "discount_amount_top10": discount_amount_top10,
        "brand_price_summary": _price_summary(analysis, "brand").sort_values("average_price", ascending=False),
        "price_range_summary": price_range,
        "cpu_price_summary": _price_summary(analysis, "cpu").sort_values("average_price", ascending=False),
        "ram_price_summary": _price_summary(analysis, "ram_gb").sort_values("ram_gb"),
        "storage_price_summary": _price_summary(analysis, "storage_gb").sort_values("storage_gb"),
        "screen_size_price_summary": _price_summary(analysis, "screen_inch").sort_values("screen_inch"),
    }
