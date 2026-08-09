from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class ValidationResult:
    valid_df: pd.DataFrame
    invalid_df: pd.DataFrame
    issue_detail_df: pd.DataFrame


def validate_products(dataframe: pd.DataFrame) -> ValidationResult:
    issues: list[dict[str, object]] = []

    def add(mask: pd.Series, code: str, column: str, severity: str, message: str) -> None:
        for index in dataframe.index[mask.fillna(False)]:
            issues.append({
                "row_index": int(index),
                "product_id": dataframe.at[index, "product_id"],
                "severity": severity,
                "rule_code": code,
                "column_name": column,
                "error_message": message,
            })

    add(dataframe["product_id"].isna() | dataframe["product_id"].eq(""), "P001", "product_id", "ERROR", "상품 ID가 없습니다.")
    add(dataframe["product_id"].duplicated(keep=False), "P002", "product_id", "ERROR", "상품 ID가 중복되었습니다.")
    add(dataframe["product_name"].isna() | dataframe["product_name"].eq(""), "P003", "product_name", "ERROR", "상품명이 없습니다.")
    add(dataframe["display_price"].isna() | dataframe["display_price"].le(0), "P004", "display_price", "ERROR", "유효한 표시가격이 없습니다.")
    add(dataframe["benefit_price"].gt(dataframe["display_price"]), "P005", "benefit_price", "ERROR", "최대혜택가가 표시가격보다 큽니다.")
    add(dataframe["rating"].notna() & ~dataframe["rating"].between(0, 5), "P006", "rating", "ERROR", "별점 범위가 0~5가 아닙니다.")
    add(dataframe["cpu"].isna(), "W001", "cpu", "WARNING", "상품명에서 CPU를 추출하지 못했습니다.")
    add(dataframe["ram_gb"].isna(), "W002", "ram_gb", "WARNING", "상품명에서 RAM을 추출하지 못했습니다.")
    add(dataframe["storage_gb"].isna(), "W003", "storage_gb", "WARNING", "상품명에서 저장용량을 추출하지 못했습니다.")
    add(dataframe["screen_inch"].isna(), "W004", "screen_inch", "WARNING", "상품명에서 화면 크기를 추출하지 못했습니다.")

    issue_df = pd.DataFrame(issues, columns=[
        "row_index", "product_id", "severity", "rule_code", "column_name", "error_message"
    ])
    error_indexes = set(issue_df.loc[issue_df["severity"].eq("ERROR"), "row_index"].tolist())
    invalid_mask = dataframe.index.to_series().isin(error_indexes)
    return ValidationResult(
        valid_df=dataframe.loc[~invalid_mask].copy(),
        invalid_df=dataframe.loc[invalid_mask].copy(),
        issue_detail_df=issue_df,
    )
