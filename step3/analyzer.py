"""DB 기반 반복 패턴 탐지 + LLM 추천 분석"""

import json
import re
import sqlite3
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "step2"))
from llm_client import ask_llm

from prompts import PATTERN_ANALYSIS_PROMPT, SYSTEM_PROMPT


def load_finals_from_db(db_path: str) -> list[dict]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT category, action_item, exec_year, exec_month, importance, is_star
        FROM files
        WHERE is_final = 1
          AND exec_year  IS NOT NULL
          AND exec_month IS NOT NULL
          AND category   IS NOT NULL
        ORDER BY exec_year, exec_month
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def find_recurring_patterns(finals: list[dict]) -> list[dict]:
    """같은 카테고리가 같은 월에 2년 이상 등장하면 반복 패턴으로 판단합니다."""
    groups: dict[tuple, dict[int, list]] = defaultdict(lambda: defaultdict(list))
    for f in finals:
        groups[(f["category"], f["exec_month"])][f["exec_year"]].append(f["action_item"])

    recurring = []
    for (category, month), year_map in groups.items():
        unique_years = sorted(year_map.keys())
        if len(unique_years) < 2:
            continue
        confidence = "high" if len(unique_years) >= 3 else "medium"
        all_items = [item for items in year_map.values() for item in items]
        recurring.append({
            "category": category,
            "month": month,
            "past_years": unique_years,
            "confidence": confidence,
            "sample_items": list(set(all_items))[:3],
        })

    return sorted(recurring, key=lambda x: x["month"])


def _build_finals_summary(finals: list[dict]) -> dict:
    summary: dict[str, list] = {}
    for f in finals:
        key = f"{f['category']} ({f['exec_month']}월)"
        summary.setdefault(key, []).append(f["action_item"])
    return summary


def analyze_with_llm(
    recurring: list[dict],
    finals: list[dict],
    target_year: int,
) -> dict:
    finals_summary = _build_finals_summary(finals)
    prompt = PATTERN_ANALYSIS_PROMPT.format(
        target_year=target_year,
        recurring_json=json.dumps(recurring, ensure_ascii=False, indent=2),
        finals_json=json.dumps(finals_summary, ensure_ascii=False, indent=2),
    )

    for attempt in range(3):
        try:
            raw = ask_llm(prompt, system=SYSTEM_PROMPT)
            cleaned = re.sub(r"```(?:json)?\s*", "", raw).strip()
            return json.loads(cleaned)
        except Exception as e:
            if attempt == 2:
                print(f"  [WARN] LLM 분석 실패: {e}")
    return {"recurring": [], "new_suggestions": []}


def run_analysis(db_path: str, target_year: int) -> dict:
    print("  → DB에서 최종본 로드 중...")
    finals = load_finals_from_db(db_path)
    print(f"  → {len(finals)}개 최종본 로드 완료")

    print("  → 반복 패턴 탐지 중...")
    recurring = find_recurring_patterns(finals)
    print(f"  → {len(recurring)}개 반복 패턴 발견")

    print("  → LLM 분석 및 추천 생성 중...")
    llm_result = analyze_with_llm(recurring, finals, target_year)

    return {
        "meta": {
            "analyzed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "target_year": target_year,
            "source_db": db_path,
        },
        "recurring": llm_result.get("recurring", []),
        "new_suggestions": llm_result.get("new_suggestions", []),
    }
