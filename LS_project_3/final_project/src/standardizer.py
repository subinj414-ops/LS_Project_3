from __future__ import annotations

import re

import pandas as pd


def extract_integer(value: object) -> int | None:
    if value is None or pd.isna(value):
        return None
    digits = re.sub(r"[^0-9]", "", str(value))
    return int(digits) if digits else None


def extract_cpu(name: str) -> str | None:
    patterns = [
        (r"\b(?:intel\s*)?(?:core\s*)?ultra\s*9\b", "Intel Ultra 9"),
        (r"\b(?:intel\s*)?(?:core\s*)?ultra\s*7\b", "Intel Ultra 7"),
        (r"\b(?:intel\s*)?(?:core\s*)?ultra\s*5\b", "Intel Ultra 5"),
        (r"\b(?:intel\s*)?(?:core\s*)?i9\b", "Intel Core i9"),
        (r"\b(?:intel\s*)?(?:core\s*)?i7\b", "Intel Core i7"),
        (r"\b(?:intel\s*)?(?:core\s*)?i5\b", "Intel Core i5"),
        (r"\b(?:intel\s*)?(?:core\s*)?i3\b", "Intel Core i3"),
        (r"\b(?:amd\s*)?ryzen\s*(?:ai\s*)?9\b", "AMD Ryzen 9"),
        (r"\b(?:amd\s*)?ryzen\s*(?:ai\s*)?7\b", "AMD Ryzen 7"),
        (r"\b(?:amd\s*)?ryzen\s*(?:ai\s*)?5\b", "AMD Ryzen 5"),
        (r"\b(?:amd\s*)?ryzen\s*ai\b", "AMD Ryzen AI"),
        (r"\bm5\b", "Apple M5"),
        (r"\bm4\b", "Apple M4"),
        (r"\bm3\b", "Apple M3"),
        (r"\bm2\b", "Apple M2"),
        (r"\bm1\b", "Apple M1"),
    ]
    lowered = name.lower()
    return next((label for pattern, label in patterns if re.search(pattern, lowered)), None)


def extract_ram_gb(name: str) -> int | None:
    patterns = [
        r"(\d+)\s*GB\s*(?:RAM|램)",
        r"(\d+)\s*GB\s*\((?:LP)?DDR",
        r"(?:RAM|램)\s*(\d+)\s*GB",
    ]
    for pattern in patterns:
        match = re.search(pattern, name, re.IGNORECASE)
        if match:
            return int(match.group(1))

    # 예: Ultra5/16GB/256GB 또는 Ultra5 16GB/512GB
    capacity_values = [
        int(value)
        for value in re.findall(r"(?<!SSD\s)(\d+)\s*GB", name, re.IGNORECASE)
    ]
    plausible_ram = [value for value in capacity_values if value in {4, 8, 12, 16, 18, 24, 32, 36, 48, 64, 96, 128}]
    if len(capacity_values) >= 2 and plausible_ram:
        return plausible_ram[0]
    return None


def extract_storage_gb(name: str) -> int | None:
    patterns = [r"SSD\s*(\d+)\s*(GB|TB)", r"(\d+)\s*(GB|TB)\s*SSD"]
    for pattern in patterns:
        match = re.search(pattern, name, re.IGNORECASE)
        if match:
            value = int(match.group(1))
            return value * 1024 if match.group(2).upper() == "TB" else value

    # 예: Ultra5/16GB/256GB처럼 저장장치 키워드가 생략된 상품명
    capacity_values = [
        int(value)
        for value in re.findall(r"(\d+)\s*GB", name, re.IGNORECASE)
    ]
    plausible_storage = [value for value in capacity_values if value >= 128]
    if plausible_storage:
        return plausible_storage[-1]

    tb_match = re.search(r"(\d+)\s*TB", name, re.IGNORECASE)
    if tb_match:
        return int(tb_match.group(1)) * 1024
    return None


def extract_screen_inch(name: str) -> float | None:
    # 센티미터 뒤 괄호 안 실측 인치(15.6)를 단순 분류명(15인치)보다 우선한다.
    patterns = [r"\((\d{2}(?:\.\d+)?)\s*(?:인치|\")?\)", r"(\d+(?:\.\d+)?)\s*인치"]
    for pattern in patterns:
        match = re.search(pattern, name, re.IGNORECASE)
        if match:
            value = float(match.group(1))
            if 10 <= value <= 20:
                return value
    return None


def standardize_products(raw_df: pd.DataFrame) -> pd.DataFrame:
    result = raw_df.copy()
    result["brand"] = result["brand_raw"].astype("string").str.strip()
    result["product_name"] = result["product_name_raw"].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
    result["display_price"] = result["display_price_raw"].apply(extract_integer).astype("Int64")
    result["benefit_price"] = result["benefit_price_raw"].apply(extract_integer).astype("Int64")
    result["effective_price"] = result["benefit_price"].fillna(result["display_price"]).astype("Int64")
    result["rating"] = pd.to_numeric(result["rating_raw"], errors="coerce")
    result["review_count"] = result["review_count_raw"].apply(extract_integer).astype("Int64")
    result["purchase_type"] = result["is_subscription"].map({True: "subscription", False: "purchase"})
    result["discount_amount"] = (result["display_price"] - result["benefit_price"]).astype("Int64")
    result["calculated_discount_rate"] = (
        result["discount_amount"] / result["display_price"] * 100
    ).round(2)
    result["cpu"] = result["product_name"].apply(extract_cpu).astype("string")
    result["ram_gb"] = result["product_name"].apply(extract_ram_gb).astype("Int64")
    result["storage_gb"] = result["product_name"].apply(extract_storage_gb).astype("Int64")
    result["screen_inch"] = result["product_name"].apply(extract_screen_inch).astype("Float64")
    return result
