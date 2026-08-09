from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from playwright.sync_api import Locator, Page, sync_playwright


CARD_SELECTOR = (
    "section.hm-content-area:not(.boosting-product) "
    ".product--type-list ul.product__list > li.product__item"
)


@dataclass(frozen=True)
class CrawlResult:
    product_rows: list[dict[str, Any]]
    rendered_html: str
    collected_at: datetime
    scroll_count: int


def _text(locator: Locator, selector: str) -> str:
    element = locator.locator(selector)
    if element.count() == 0:
        return ""
    return element.first.inner_text().strip()


def _texts(locator: Locator, selector: str) -> list[str]:
    return [value.strip() for value in locator.locator(selector).all_inner_texts() if value.strip()]


def _parse_card(card: Locator, source_url: str, collected_at: datetime) -> dict[str, Any]:
    class_name = card.get_attribute("class") or ""
    image = card.locator(".product__thumb img")
    card_text = card.inner_text()
    delivery_tags = _texts(card, ".product__delivery-tag")
    service_badges = _texts(card, ".label__text")
    event_tags = _texts(card, ".product__tagEvent")

    return {
        "card_class": class_name,
        "brand_raw": _text(card, ".product__brand"),
        "product_name_raw": _text(card, ".product__title"),
        "display_price_raw": _text(card, ".product_info_l .product__discounted-price"),
        "benefit_price_raw": _text(card, ".product_info_l .product__benefit-price"),
        "rating_raw": _text(card, ".product__user-rate"),
        "review_count_raw": _text(card, ".product__review-num"),
        "delivery_tags_raw": "|".join(delivery_tags),
        "service_badges_raw": "|".join(service_badges),
        "event_tags_raw": "|".join(event_tags),
        "is_free_delivery": "무료배송" in delivery_tags,
        "is_smart_pick": "스마트픽" in delivery_tags,
        "is_subscription": any(
            keyword in card_text
            for keyword in ("구독가능", "온라인전용구독", "월 구독료")
        ),
        "has_insurance": "가전보험" in service_badges,
        "is_highlight_sale": "하이라이트세일" in event_tags,
        "image_url": image.first.get_attribute("src") if image.count() else "",
        "source_url": source_url,
        "collected_at": collected_at.isoformat(timespec="seconds"),
    }


def _collect_visible_cards(
    page: Page,
    products: dict[str, dict[str, Any]],
    source_url: str,
    collected_at: datetime,
) -> None:
    cards = page.locator(CARD_SELECTOR)

    for index in range(cards.count()):
        row = _parse_card(cards.nth(index), source_url, collected_at)
        class_name = str(row["card_class"])
        product_id = next(
            (part.removeprefix("data--") for part in class_name.split() if part.startswith("data--")),
            "",
        )
        site_index = next(
            (part.removeprefix("index--") for part in class_name.split() if part.startswith("index--")),
            "",
        )

        if not product_id:
            continue

        row["product_id"] = product_id
        row["site_index"] = int(site_index) if site_index.isdigit() else None
        products.setdefault(product_id, row)


def crawl_products(settings: dict[str, Any], html_output_path: Path) -> CrawlResult:
    source_url = str(settings["target_url"])
    target_count = int(settings["maximum_products"])
    collected_at = datetime.now().replace(microsecond=0)
    products: dict[str, dict[str, Any]] = {}
    scroll_count = 0
    no_new_count = 0

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=bool(settings.get("headless", True)))
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(source_url, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_selector(CARD_SELECTOR, timeout=40_000)

        for scroll_count in range(1, int(settings["maximum_scrolls"]) + 1):
            previous_count = len(products)
            _collect_visible_cards(page, products, source_url, collected_at)

            print(
                f"스크롤 {scroll_count:02d}회 | "
                f"DOM 카드 {page.locator(CARD_SELECTOR).count():3d}개 | "
                f"고유 상품 {len(products):3d}개"
            )

            if len(products) >= target_count:
                break

            no_new_count = no_new_count + 1 if len(products) == previous_count else 0
            if no_new_count >= int(settings["no_new_product_limit"]):
                break

            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(int(settings["scroll_wait_ms"]))

        _collect_visible_cards(page, products, source_url, collected_at)
        rendered_html = page.content()
        browser.close()

    rows = list(products.values())[:target_count]
    for rank, row in enumerate(rows, start=1):
        row["display_rank"] = rank
        row.pop("card_class", None)

    html_output_path.parent.mkdir(parents=True, exist_ok=True)
    html_output_path.write_text(rendered_html, encoding="utf-8")

    return CrawlResult(rows, rendered_html, collected_at, scroll_count)
