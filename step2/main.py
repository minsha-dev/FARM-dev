"""
F.A.R.M. Step 2 — LLM 파싱 & SQLite DB 구축

사용법:
  python main.py
  python main.py --input path/to/FARM_scan_result.json --db FARM_database.db

환경변수:
  ANTHROPIC_API_KEY=sk-ant-...   (사내 API 교체 시 llm_client.py 수정)
"""

import argparse
import json
import sys
from pathlib import Path

from db_manager import DBManager
from file_parser import enrich_with_llm, parse_file_basic
from grouping import apply_grouping


def load_scan_result(path: str) -> dict:
    p = Path(path)
    if not p.exists():
        sys.exit(f"[ERROR] 입력 파일을 찾을 수 없습니다: {path}")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def print_summary(db: DBManager, db_path: str) -> None:
    s = db.summary()
    print()
    print("  ================================================")
    print("    Step 2 완료!")
    print("  ================================================")
    print(f"   DB 경로      : {db_path}")
    print(f"   전체 파일    : {s['total']}개")
    print(f"   최종본       : {s['finals']}개")
    print()
    print("   [중요도 분포]")
    for level in ("high", "medium", "low"):
        cnt = s["by_importance"].get(level, 0)
        print(f"     {level:6s}: {cnt}개")
    print()
    print("   [상위 카테고리]")
    for cat, cnt in s["top_categories"]:
        label = cat or "(미분류)"
        print(f"     {label}: {cnt}개")
    print("  ================================================")
    print()


def main() -> None:
    parser = argparse.ArgumentParser(description="FARM Step 2 - LLM 파싱 & DB 구축")
    parser.add_argument(
        "--input",
        default="FARM_scan_result.json",
        help="Step 1 출력 JSON 경로 (기본: FARM_scan_result.json)",
    )
    parser.add_argument(
        "--db",
        default="FARM_database.db",
        help="출력 SQLite DB 경로 (기본: FARM_database.db)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=25,
        help="폴더당 LLM 배치 크기 (기본: 25)",
    )
    args = parser.parse_args()

    print()
    print("  ================================================")
    print("    F.A.R.M.  Step 2  -  LLM 파싱 & DB 구축")
    print("  ================================================")
    print(f"   입력 : {args.input}")
    print(f"   출력 : {args.db}")
    print("  ------------------------------------------------")

    # ── 1. JSON 로드
    print("\n  [1/5] 스캔 결과 로드 중...")
    scan_data = load_scan_result(args.input)
    files = scan_data.get("files", [])
    scan_info = scan_data.get("scan_info", {})
    print(f"        → {len(files)}개 파일 로드 완료")

    if not files:
        sys.exit("  [ERROR] 파일 목록이 비어있습니다.")

    # ── 2. 규칙 기반 파싱 (날짜·★·버전)
    print("\n  [2/5] 규칙 기반 파싱 (날짜·★·버전)...")
    parsed = [parse_file_basic(f) for f in files]
    star_count = sum(1 for f in parsed if f["is_star"])
    versioned_count = sum(1 for f in parsed if f["version_number"] > 0)
    print(f"        → ★ 파일: {star_count}개  |  버전 있는 파일: {versioned_count}개")

    # ── 3. LLM 배치 호출 (action_item·category·group_id)
    print(f"\n  [3/5] LLM 파싱 중 (배치 크기: {args.batch_size})...")
    enriched = enrich_with_llm(parsed, batch_size=args.batch_size)

    # ── 4. 그룹핑 & 최종본 판별 & 중요도
    print("\n  [4/5] 그룹핑 및 최종본 판별...")
    final_files = apply_grouping(enriched)
    finals_count = sum(1 for f in final_files if f.get("is_final"))
    print(f"        → 최종본: {finals_count}개")

    # ── 5. DB 저장
    print(f"\n  [5/5] SQLite DB 저장 중 ({args.db})...")
    db = DBManager(args.db)
    db.initialize()
    db.save_scan_meta(
        {
            **scan_info,
            "step2_processed_count": len(final_files),
        }
    )
    inserted = db.insert_files(final_files)
    print(f"        → {inserted}개 레코드 저장 완료")

    print_summary(db, args.db)
    db.close()


if __name__ == "__main__":
    main()
