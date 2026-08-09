# LS_project_3

하이마트 노트북 추천순 일반 검색 결과 상위 100개를 수집하고 가격·할인·사양별로 분석하는 프로젝트입니다.

## 실행

PyCharm에 설정된 로컬 Python 인터프리터를 사용합니다.

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
python main_run.py
```

## 모듈

- `data_loader.py`: JSON 설정 및 저장된 CSV 읽기
- `crawler.py`: 동적 페이지와 무한 스크롤 수집
- `standardizer.py`: 가격 및 CPU·RAM·저장용량·화면 크기 정제
- `quality_checker.py`: 누락·중복·범위 검사
- `analyzer.py`: 8종 분석 결과 생성
- `report_builder.py`: CSV 출력
- `main_run.py`: 전체 실행 순서 관리

`reports`의 CSV는 이후 Streamlit 시각화에서 그대로 사용할 수 있습니다.

## Streamlit 발표 대시보드

먼저 `main_run.py`로 데이터를 생성한 뒤 실행합니다.

```bash
python main_run.py
python -m streamlit run streamlit_app.py
```

대시보드는 크롤링 검증, 원본 데이터, 누락·품질검사, 표준화 예시와 8개 분석 결과를 발표 순서대로 보여줍니다.
