"""
F.A.R.M. Step 3 — 연간 패턴 분석 & 내년도 업무 추천

사용법:
  python main.py --db FARM_database.db --output FARM_result.json
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from analyzer import run_analysis


def main() -> None:
    parser = argparse.ArgumentParser(description="FARM Step 3 - 패턴 분석 & 추천")
    parser.add_argument("--db", default="FARM_database.db", help="Step 2 출력 DB 경로")
    parser.add_argument("--output", default="FARM_result.json", help="결과 JSON 경로")
    parser.add_argument(
        "--year",
        type=int,
        default=datetime.now().year + 1,
        help="추천 대상 연도 (기본: 내년)",
    )
    args = parser.parse_args()

    if not Path(args.db).exists():
        sys.exit(f"[ERROR] DB 파일을 찾을 수 없습니다: {args.db}")

    print()
    print("  ================================================")
    print("    F.A.R.M.  Step 3  -  패턴 분석 & 추천")
    print("  ================================================")
    print(f"   입력 DB   : {args.db}")
    print(f"   추천 연도 : {args.year}년")
    print(f"   출력      : {args.output}")
    print("  ------------------------------------------------")

    result = run_analysis(db_path=args.db, target_year=args.year)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    r_count = len(result["recurring"])
    s_count = len(result["new_suggestions"])
    print()
    print("  ================================================")
    print("    Step 3 완료!")
    print("  ================================================")
    print(f"   반복 업무 추천 : {r_count}개")
    print(f"   신규 제안      : {s_count}개")
    print(f"   결과 저장      : {args.output}")
    print("  ================================================")
    print()


if __name__ == "__main__":
    main()
