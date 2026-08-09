from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.analyzer import create_analysis_results
from src.crawler import crawl_products
from src.data_loader import load_settings
from src.quality_checker import validate_products
from src.report_builder import create_crawling_summary, save_analysis_results, save_dataframe
from src.standardizer import standardize_products


BASE_DIR = Path(__file__).resolve().parent
SETTINGS_PATH = BASE_DIR / "config" / "settings.json"
RAW_HTML_PATH = BASE_DIR / "data" / "raw" / "himart_laptop_page.html"
RAW_CSV_PATH = BASE_DIR / "data" / "raw" / "laptop_raw.csv"
STANDARDIZED_PATH = BASE_DIR / "data" / "standardized" / "laptop_standardized.csv"
VALID_PATH = BASE_DIR / "data" / "quality" / "laptop_valid.csv"
INVALID_PATH = BASE_DIR / "data" / "quality" / "laptop_invalid.csv"
ISSUE_PATH = BASE_DIR / "data" / "quality" / "quality_issue_detail.csv"
REPORT_DIR = BASE_DIR / "reports"


def print_title(title: str) -> None:
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def main() -> None:
    settings = load_settings(SETTINGS_PATH)

    print_title("1. 하이마트 노트북 추천순 상품 크롤링")
    crawl_result = crawl_products(settings, RAW_HTML_PATH)
    raw_df = pd.DataFrame(crawl_result.product_rows)
    save_dataframe(raw_df, RAW_CSV_PATH)

    print_title("2. 크롤링 DataFrame 확인")
    preview_columns = [
        "display_rank", "product_id", "brand_raw", "product_name_raw",
        "display_price_raw", "benefit_price_raw", "rating_raw", "review_count_raw",
    ]
    print(raw_df[preview_columns].head(10).to_string(index=False))
    print(f"\n수집 행: {len(raw_df)}개 / 고유 상품 ID: {raw_df['product_id'].nunique()}개")
    crawling_summary = create_crawling_summary(raw_df, int(settings["maximum_products"]))
    save_dataframe(crawling_summary, REPORT_DIR / "crawling_summary.csv")
    print(crawling_summary.to_string(index=False))

    print_title("3. 상품 데이터 표준화")
    standardized_df = standardize_products(raw_df)
    save_dataframe(standardized_df, STANDARDIZED_PATH)
    print(standardized_df[[
        "product_id", "brand", "effective_price", "calculated_discount_rate",
        "cpu", "ram_gb", "storage_gb", "screen_inch",
    ]].head(10).to_string(index=False))

    print_title("4. 데이터 품질검사")
    validation = validate_products(standardized_df)
    save_dataframe(validation.valid_df, VALID_PATH)
    save_dataframe(validation.invalid_df, INVALID_PATH)
    save_dataframe(validation.issue_detail_df, ISSUE_PATH)
    print(f"정상 {len(validation.valid_df)}개 / 오류 {len(validation.invalid_df)}개 / 품질 이슈 {len(validation.issue_detail_df)}건")

    print_title("5. 분석 결과 생성")
    results = create_analysis_results(validation.valid_df)
    save_analysis_results(results, REPORT_DIR)
    for name, dataframe in results.items():
        print(f"{name}: {len(dataframe)}행")

    print_title("완료")
    print(f"원본 데이터: {RAW_CSV_PATH}")
    print(f"정제 데이터: {STANDARDIZED_PATH}")
    print(f"분석 결과: {REPORT_DIR}")


if __name__ == "__main__":
    main()
