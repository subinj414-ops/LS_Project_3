from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def load_settings(path: Path) -> dict[str, Any]:
    """JSON 설정 파일을 읽습니다."""
    if not path.exists():
        raise FileNotFoundError(f"설정 파일이 없습니다: {path}")

    return json.loads(path.read_text(encoding="utf-8"))


def load_csv(path: Path) -> pd.DataFrame:
    """저장한 결과를 다시 분석할 때 사용하는 CSV 로더입니다."""
    if not path.exists():
        raise FileNotFoundError(f"CSV 파일이 없습니다: {path}")

    return pd.read_csv(path, encoding="utf-8-sig")
