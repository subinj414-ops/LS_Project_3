from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "data" / "raw" / "laptop_raw.csv"
STANDARDIZED_PATH = BASE_DIR / "data" / "standardized" / "laptop_standardized.csv"
VALID_PATH = BASE_DIR / "data" / "quality" / "laptop_valid.csv"
INVALID_PATH = BASE_DIR / "data" / "quality" / "laptop_invalid.csv"
ISSUE_PATH = BASE_DIR / "data" / "quality" / "quality_issue_detail.csv"
REPORT_DIR = BASE_DIR / "reports"

NAVY = "#132A52"
BLUE = "#2563EB"
SKY = "#60A5FA"
CORAL = "#F97360"
MUTED = "#64748B"
GRID = "#E2E8F0"


st.set_page_config(
    page_title="하이마트 노트북 데이터 분석",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="auto",
)

st.markdown(
    """
    <style>
    :root {
        --navy: #132A52;
        --blue: #2563EB;
        --muted: #64748B;
        --line: #E2E8F0;
    }
    .stApp { background: #FFFFFF; color: #0F172A; }
    .block-container { max-width: 1480px; padding: 2.1rem 3rem 5rem; }
    section[data-testid="stSidebar"] { background: #F8FAFC; border-right: 1px solid #E2E8F0; width: 280px !important; min-width: 280px !important; }
    section[data-testid="stSidebar"] .block-container { padding: 2rem 1.15rem; }
    h1, h2, h3 { color: #0F172A; letter-spacing: -0.035em; }
    h1 { font-size: 2.25rem !important; font-weight: 780 !important; margin-bottom: .25rem !important; }
    h2 { font-size: 1.42rem !important; font-weight: 760 !important; margin-top: 1.8rem !important; }
    h3 { font-size: 1rem !important; font-weight: 720 !important; }
    p, li, .stCaption { color: #475569; }
    div[data-testid="stMetric"] { border-top: 3px solid #2563EB; padding: 1rem .2rem .75rem; }
    div[data-testid="stMetricLabel"] { font-size: .82rem; color: #64748B; }
    div[data-testid="stMetricValue"] { font-size: 2rem; color: #132A52; font-weight: 760; }
    div[data-testid="stDataFrame"] { border: 1px solid #E2E8F0; border-radius: 8px; overflow: hidden; }
    .section-rule { height: 1px; background: #E2E8F0; margin: 2.4rem 0 .8rem; }
    .section-no { color: #2563EB; font-weight: 800; font-size: .82rem; letter-spacing: .08em; }
    .callout { border-left: 4px solid #2563EB; background: #F8FAFC; padding: 1rem 1.2rem; margin: .8rem 0 1rem; }
    .insight { border-top: 1px solid #CBD5E1; padding: .9rem .15rem; color: #334155; }
    header[data-testid="stHeader"] { background: rgba(255,255,255,.96); }
    [data-testid="stToolbar"] { display: none; }
    @media (max-width: 900px) {
        .block-container { padding: 1.25rem 1rem 3rem; }
        h1 { font-size: 1.48rem !important; line-height: 1.25 !important; }
        section[data-testid="stSidebar"] { width: 260px !important; min-width: 260px !important; }
    }
    .transform-box { border: 1px solid #E2E8F0; border-radius: 8px; padding: 1rem 1.1rem; min-height: 220px; background: #FFFFFF; }
    .transform-title { color: #2563EB; font-weight: 750; margin-bottom: .65rem; }
    .arrow { font-size: 2rem; color: #2563EB; text-align: center; padding-top: 5rem; }
    [data-testid="stPlotlyChart"] { border-top: 1px solid #E2E8F0; padding-top: .6rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_data() -> dict[str, pd.DataFrame]:
    required = [RAW_PATH, STANDARDIZED_PATH, VALID_PATH, ISSUE_PATH]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError("먼저 main_run.py를 실행하세요. 누락 파일: " + ", ".join(missing))

    result = {
        "raw": pd.read_csv(RAW_PATH, encoding="utf-8-sig", dtype={"product_id": "string"}),
        "standardized": pd.read_csv(STANDARDIZED_PATH, encoding="utf-8-sig", dtype={"product_id": "string"}),
        "valid": pd.read_csv(VALID_PATH, encoding="utf-8-sig", dtype={"product_id": "string"}),
        "issues": pd.read_csv(ISSUE_PATH, encoding="utf-8-sig", dtype={"product_id": "string"}),
    }
    result["invalid"] = (
        pd.read_csv(INVALID_PATH, encoding="utf-8-sig", dtype={"product_id": "string"})
        if INVALID_PATH.exists() and INVALID_PATH.stat().st_size > 0
        else pd.DataFrame()
    )
    return result


def won(value: object) -> str:
    if pd.isna(value):
        return "-"
    return f"{int(float(value)):,}원"


def section(number: str, title: str, description: str = "") -> None:
    st.markdown('<div class="section-rule"></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-no">{number}</div>', unsafe_allow_html=True)
    st.header(title)
    if description:
        st.caption(description)


def style_figure(figure: go.Figure, height: int = 390) -> go.Figure:
    figure.update_layout(
        height=height,
        margin=dict(l=10, r=18, t=48, b=22),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Arial, Apple SD Gothic Neo, sans-serif", color="#334155", size=12),
        title_font=dict(color=NAVY, size=16),
        legend_title_text="",
        hoverlabel=dict(bgcolor="#FFFFFF", font_color="#0F172A"),
    )
    figure.update_xaxes(gridcolor=GRID, zeroline=False, title_font_color=MUTED)
    figure.update_yaxes(gridcolor="rgba(0,0,0,0)", zeroline=False, title_font_color=MUTED)
    return figure


try:
    data = load_data()
except FileNotFoundError as error:
    st.error(str(error))
    st.code("python3 main_run.py", language="bash")
    st.stop()

raw_df = data["raw"]
standardized_df = data["standardized"]
valid_df = data["valid"]
issue_df = data["issues"]

st.sidebar.title("LS Project 3")
st.sidebar.caption("노트북 추천 데이터 크롤링·분석")
st.sidebar.markdown(
    """
    **발표 순서**

    1. 프로젝트 개요
    2. 수집 검증
    3. 원본 데이터
    4. 누락·품질검사
    5. 표준화 과정
    6. 할인 분석
    7. 가격·사양 비교
    8. 핵심 인사이트
    """
)
st.sidebar.divider()
brand_options = sorted(standardized_df["brand"].dropna().unique())
use_all_brands = st.sidebar.checkbox("전체 브랜드", value=True)
selected_brands = (
    brand_options
    if use_all_brands
    else st.sidebar.multiselect("분석 브랜드", options=brand_options, default=brand_options[:3])
)
include_subscription = st.sidebar.toggle("구독 상품 포함", value=False)
st.sidebar.caption("기본 분석은 일반 구매 상품의 최대혜택가를 기준으로 합니다.")

filtered_df = standardized_df[standardized_df["brand"].isin(selected_brands)].copy()
if not include_subscription:
    filtered_df = filtered_df[filtered_df["purchase_type"].eq("purchase")].copy()

st.title("하이마트 노트북 추천 데이터 분석")
st.markdown(
    "추천순 검색 결과 상위 100개 상품을 수집해 **가격·할인·주요 사양의 차이**를 비교했습니다."
)
st.caption(
    f"수집 기준: 추천순(WEIGHT) · 수집 시각: {raw_df['collected_at'].iloc[0]} · "
    "분석 가격: 최대혜택가 우선, 미표시 시 화면 표시가격"
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("수집 상품", f"{len(raw_df):,}개")
col2.metric("중복 상품", f"{raw_df['product_id'].duplicated().sum():,}개")
col3.metric("최대혜택가 미표시", f"{raw_df['benefit_price_raw'].isna().sum():,}개")
col4.metric("구독 상품", f"{raw_df['is_subscription'].sum():,}개")

section("01", "프로젝트 개요", "수집·정제·검증·분석을 모듈로 분리한 Day3 방식의 파이프라인")
overview_left, overview_right = st.columns([1.2, 1])
with overview_left:
    st.markdown(
        """
        <div class="callout">
        <b>분석 질문</b><br>
        브랜드와 주요 사양에 따라 노트북 가격은 어떻게 달라지며,<br>
        표시가격 대비 최대혜택가의 할인 폭은 어느 정도인가?
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        - 일반 검색 결과의 고유 상품 ID 기준 상위 100개 수집
        - Playwright로 동적 렌더링과 무한 스크롤 처리
        - 상품명에서 CPU·RAM·저장용량·화면 크기 추출
        - 구독 상품을 일반 구매 가격 비교에서 기본 제외
        """
    )
with overview_right:
    pipeline = pd.DataFrame(
        {"단계": ["수집", "파싱", "표준화", "품질검사", "분석"], "결과": ["HTML·100개 상품", "원본 DataFrame", "가격·사양 변환", "정상·오류 분리", "8개 비교 결과"]}
    )
    st.dataframe(pipeline, hide_index=True, use_container_width=True)

section("02", "크롤링 수집 현황 및 검증", "100개 목표 달성 여부와 ID 중복·필수값 누락을 확인")
validation_left, validation_right = st.columns([1, 1.35])
with validation_left:
    progress = min(len(raw_df) / 100, 1.0)
    st.subheader("수집 완료율")
    st.progress(progress, text=f"{len(raw_df)} / 100개")
    validation_table = pd.DataFrame(
        {
            "검증 항목": ["고유 상품 ID", "중복 상품", "상품명 누락", "브랜드 누락", "표시가격 누락"],
            "결과": [raw_df["product_id"].nunique(), raw_df["product_id"].duplicated().sum(), raw_df["product_name_raw"].isna().sum(), raw_df["brand_raw"].isna().sum(), raw_df["display_price_raw"].isna().sum()],
        }
    )
    st.dataframe(validation_table, hide_index=True, use_container_width=True)
with validation_right:
    status_df = pd.DataFrame(
        {
            "상태": ["정상", "오류", "경고"],
            "건수": [len(valid_df), len(data["invalid"]), int(issue_df["severity"].eq("WARNING").sum())],
        }
    )
    fig = px.bar(status_df, x="건수", y="상태", orientation="h", color="상태", color_discrete_map={"정상": BLUE, "오류": CORAL, "경고": "#F59E0B"}, title="데이터 품질검사 결과", text="건수")
    fig.update_layout(showlegend=False)
    st.plotly_chart(style_figure(fig, 310), use_container_width=True)

section("03", "원본 데이터 미리보기", "크롤링 직후의 문자열 값을 그대로 보존한 DataFrame")
preview = raw_df[["display_rank", "product_id", "brand_raw", "product_name_raw", "display_price_raw", "benefit_price_raw", "rating_raw", "review_count_raw", "is_subscription"]].head(10).rename(
    columns={"display_rank": "순위", "product_id": "상품 ID", "brand_raw": "브랜드", "product_name_raw": "상품명", "display_price_raw": "화면 표시가격", "benefit_price_raw": "최대혜택가", "rating_raw": "별점", "review_count_raw": "상품평", "is_subscription": "구독"}
)
st.dataframe(preview, hide_index=True, use_container_width=True, height=390)
st.caption("화면에 표시된 값을 먼저 원본 형태로 저장한 뒤 별도 표준화 과정을 수행합니다.")

section("04", "데이터 누락 및 품질검사", "HTML에 값이 없거나 상품명에서 사양을 추출하지 못한 경우를 분리")
missing_columns = {
    "최대혜택가": "benefit_price",
    "별점": "rating",
    "상품평": "review_count",
    "CPU": "cpu",
    "RAM": "ram_gb",
    "저장용량": "storage_gb",
    "화면 크기": "screen_inch",
}
missing_df = pd.DataFrame(
    [{"항목": label, "누락 건수": int(standardized_df[column].isna().sum()), "보유율": round(standardized_df[column].notna().mean() * 100, 1)} for label, column in missing_columns.items()]
)
missing_left, missing_right = st.columns([1.1, 1])
with missing_left:
    fig = px.bar(missing_df.sort_values("누락 건수"), x="누락 건수", y="항목", orientation="h", text="누락 건수", title="항목별 누락 건수", color_discrete_sequence=[CORAL])
    st.plotly_chart(style_figure(fig, 350), use_container_width=True)
with missing_right:
    warning_summary = issue_df.groupby(["rule_code", "error_message"], as_index=False).size().rename(columns={"rule_code": "규칙", "error_message": "설명", "size": "건수"})
    st.subheader("품질 경고 요약")
    st.dataframe(warning_summary, hide_index=True, use_container_width=True, height=280)
    st.caption("경고는 크롤링 실패가 아니라 상품명에 사양이 명시되지 않아 추출하지 못한 경우입니다.")

section("05", "원본 데이터 → 표준화 데이터", "가격 문자열을 숫자로 바꾸고 상품명에서 주요 사양을 구조화")
example_index = standardized_df.dropna(subset=["cpu", "ram_gb", "storage_gb", "screen_inch"]).index[0]
raw_example = raw_df.loc[example_index]
std_example = standardized_df.loc[example_index]
before, arrow, after = st.columns([1, .18, 1])
with before:
    st.markdown('<div class="transform-title">원본 데이터 (Raw)</div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame({"항목": ["상품명", "표시가격", "최대혜택가", "별점", "상품평"], "값": [raw_example["product_name_raw"], raw_example["display_price_raw"], raw_example["benefit_price_raw"], raw_example["rating_raw"], raw_example["review_count_raw"]]}), hide_index=True, use_container_width=True)
with arrow:
    st.markdown('<div class="arrow">→</div>', unsafe_allow_html=True)
with after:
    st.markdown('<div class="transform-title">표준화 데이터 (Standardized)</div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame({"항목": ["브랜드", "분석가격", "할인율", "CPU", "RAM", "저장용량", "화면 크기"], "값": [std_example["brand"], won(std_example["effective_price"]), f'{std_example["calculated_discount_rate"]:.2f}%', std_example["cpu"], f'{int(std_example["ram_gb"])}GB', f'{int(std_example["storage_gb"])}GB', f'{std_example["screen_inch"]}인치']}), hide_index=True, use_container_width=True)

section("06", "할인 분석", "화면 표시가격과 최대혜택가가 모두 있는 일반 구매 상품을 비교")
discounted = filtered_df.dropna(subset=["benefit_price", "discount_amount", "calculated_discount_rate"]).copy()
rate_top = discounted.nlargest(10, "calculated_discount_rate").sort_values("calculated_discount_rate")
amount_top = discounted.nlargest(10, "discount_amount").sort_values("discount_amount")
discount_left, discount_right = st.columns(2)
with discount_left:
    fig = px.bar(rate_top, x="calculated_discount_rate", y="product_name", orientation="h", text="calculated_discount_rate", title="할인율 TOP 10", color_discrete_sequence=[BLUE], hover_data=["brand", "display_price", "benefit_price"])
    fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig.update_yaxes(title="", tickfont_size=10)
    fig.update_xaxes(title="할인율(%)")
    st.plotly_chart(style_figure(fig, 490), use_container_width=True)
with discount_right:
    fig = px.bar(amount_top, x="discount_amount", y="product_name", orientation="h", text="discount_amount", title="할인금액 TOP 10", color_discrete_sequence=[CORAL], hover_data=["brand", "display_price", "benefit_price"])
    fig.update_traces(texttemplate="%{text:,.0f}원", textposition="outside")
    fig.update_yaxes(title="", tickfont_size=10)
    fig.update_xaxes(title="할인금액(원)", tickformat=",")
    st.plotly_chart(style_figure(fig, 490), use_container_width=True)

section("07", "브랜드와 가격대 비교", "필터가 적용된 일반 구매 상품의 분석가격 기준")
brand_summary = filtered_df.dropna(subset=["brand", "effective_price"]).groupby("brand", as_index=False).agg(상품수=("product_id", "nunique"), 평균가격=("effective_price", "mean")).query("상품수 >= 2").sort_values("평균가격")
price_bins = [0, 1_000_000, 1_500_000, 2_000_000, 2_500_000, 3_000_000, float("inf")]
price_labels = ["100만원 미만", "100~150만원", "150~200만원", "200~250만원", "250~300만원", "300만원 이상"]
price_range = pd.cut(filtered_df["effective_price"], bins=price_bins, labels=price_labels, right=False).value_counts(sort=False).reset_index()
price_range.columns = ["가격대", "상품수"]
brand_col, range_col = st.columns([1.2, 1])
with brand_col:
    fig = px.bar(brand_summary, x="평균가격", y="brand", orientation="h", text="평균가격", title="브랜드별 평균 가격 (상품 2개 이상)", color_discrete_sequence=[BLUE], hover_data=["상품수"])
    fig.update_traces(texttemplate="%{text:,.0f}원", textposition="outside")
    fig.update_xaxes(title="평균가격(원)", tickformat=",")
    fig.update_yaxes(title="")
    st.plotly_chart(style_figure(fig, 420), use_container_width=True)
with range_col:
    fig = px.pie(price_range, values="상품수", names="가격대", hole=.58, title="가격대별 상품 분포", color_discrete_sequence=["#2563EB", "#60A5FA", "#93C5FD", "#F59E0B", "#F97360", "#A78BFA"])
    fig.update_traces(textposition="outside", textinfo="label+percent")
    st.plotly_chart(style_figure(fig, 420), use_container_width=True)

section("08", "주요 사양별 가격 비교", "상품명에서 추출한 CPU·RAM·저장용량·화면 크기별 평균가격")
spec_tabs = st.tabs(["CPU", "RAM", "저장용량", "화면 크기"])
specs = [
    ("cpu", "CPU", None),
    ("ram_gb", "RAM", "GB"),
    ("storage_gb", "저장용량", "GB"),
    ("screen_inch", "화면 크기", "인치"),
]
for tab, (column, label, suffix) in zip(spec_tabs, specs):
    with tab:
        summary = filtered_df.dropna(subset=[column, "effective_price"]).groupby(column, as_index=False).agg(상품수=("product_id", "nunique"), 평균가격=("effective_price", "mean"), 중앙가격=("effective_price", "median"))
        summary["구분"] = summary[column].astype(str) + (suffix or "")
        summary = summary.sort_values("평균가격")
        fig = px.bar(summary, x="평균가격", y="구분", orientation="h", text="평균가격", color="상품수", color_continuous_scale=[[0, "#BFDBFE"], [1, BLUE]], title=f"{label}별 평균 가격", hover_data=["상품수", "중앙가격"])
        fig.update_traces(texttemplate="%{text:,.0f}원", textposition="outside")
        fig.update_xaxes(title="평균가격(원)", tickformat=",")
        fig.update_yaxes(title="")
        st.plotly_chart(style_figure(fig, max(390, len(summary) * 38 + 130)), use_container_width=True)

section("09", "핵심 인사이트", "현재 수집 시점의 추천순 상위 100개를 기준으로 한 요약")
if not filtered_df.empty:
    top_rate = discounted.loc[discounted["calculated_discount_rate"].idxmax()] if not discounted.empty else None
    top_amount = discounted.loc[discounted["discount_amount"].idxmax()] if not discounted.empty else None
    leading_brand = filtered_df["brand"].value_counts().idxmax()
    median_price = filtered_df["effective_price"].median()
    insights = [
        f"선택한 범위에서 가장 많이 노출된 브랜드는 <strong>{leading_brand}</strong>입니다.",
        f"일반 구매 상품의 분석가격 중앙값은 <strong>{won(median_price)}</strong>입니다.",
        f"최고 할인율은 <strong>{top_rate['calculated_discount_rate']:.2f}%</strong> — {top_rate['product_name']}" if top_rate is not None else "할인율을 계산할 상품이 없습니다.",
        f"최대 할인금액은 <strong>{won(top_amount['discount_amount'])}</strong> — {top_amount['product_name']}" if top_amount is not None else "할인금액을 계산할 상품이 없습니다.",
        f"상품명 기반 사양 추출 보유율은 CPU <strong>{standardized_df['cpu'].notna().mean()*100:.0f}%</strong>, RAM <strong>{standardized_df['ram_gb'].notna().mean()*100:.0f}%</strong>, 저장용량 <strong>{standardized_df['storage_gb'].notna().mean()*100:.0f}%</strong>, 화면 크기 <strong>{standardized_df['screen_inch'].notna().mean()*100:.0f}%</strong>입니다.",
    ]
    for insight in insights:
        st.markdown(f'<div class="insight">{insight}</div>', unsafe_allow_html=True)

st.markdown('<div class="section-rule"></div>', unsafe_allow_html=True)
st.caption("주의: 최대혜택가는 카드·쿠폰 등 조건부 혜택이 포함될 수 있으며 실제 결제가격과 다를 수 있습니다. 본 결과는 수집 시점의 검색 노출 데이터를 설명합니다.")
