"""규칙 기반 파일명 파싱 + LLM 배치 호출"""

import json
import re
from datetime import datetime
from typing import Any

from llm_client import ask_llm
from prompts import FOLDER_BATCH_PROMPT, SYSTEM_PROMPT


# ── 규칙 기반 파싱 ──────────────────────────────────────────────

def _extract_date(name: str) -> tuple[str | None, int | None, int | None]:
    match = re.search(r"(\d{6})", name)
    if match:
        raw = match.group(1)
        yy, mm, dd = int(raw[:2]), int(raw[2:4]), int(raw[4:6])
        year = 2000 + yy
        try:
            date_str = f"{year}-{mm:02d}-{dd:02d}"
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str, year, mm
        except ValueError:
            pass
    return None, None, None


def _extract_version(name: str) -> tuple[str | None, int]:
    match = re.search(r"\b(v|ed)(\d+)\b", name, re.IGNORECASE)
    if match:
        return match.group(0), int(match.group(2))
    return None, 0


def parse_file_basic(file_record: dict) -> dict:
    """날짜·★·버전을 규칙 기반으로 파싱합니다."""
    name = file_record["name_only"]
    exec_date, exec_year, exec_month = _extract_date(name)
    version_raw, version_number = _extract_version(name)

    return {
        **file_record,
        "exec_date": exec_date,
        "exec_year": exec_year,
        "exec_month": exec_month,
        "is_star": "★" in name,
        "version_raw": version_raw,
        "version_number": version_number,
        # LLM 결과로 채워질 필드 초기값
        "action_item": None,
        "category": None,
        "group_id": None,
    }


# ── LLM 배치 파싱 ───────────────────────────────────────────────

def _clean_json_text(text: str) -> str:
    """LLM 응답에서 마크다운 코드블록을 제거합니다."""
    text = re.sub(r"```(?:json)?\s*", "", text)
    return text.strip()


def _call_llm_for_folder(folder: str, folder_files: list[dict]) -> list[dict]:
    """폴더 내 파일들을 LLM에 배치로 전송해 action_item·category·group_id를 얻습니다."""
    files_payload = [
        {"id": f["id"], "name_only": f["name_only"]}
        for f in folder_files
    ]
    prompt = FOLDER_BATCH_PROMPT.format(
        folder=folder or "(루트)",
        files_json=json.dumps(files_payload, ensure_ascii=False, indent=2),
    )

    for attempt in range(3):
        try:
            raw = ask_llm(prompt, system=SYSTEM_PROMPT)
            cleaned = _clean_json_text(raw)
            return json.loads(cleaned)
        except (json.JSONDecodeError, Exception) as e:
            if attempt == 2:
                print(f"  [WARN] LLM 파싱 실패 (폴더: {folder}): {e}")
                return []
    return []


def enrich_with_llm(
    parsed_files: list[dict],
    batch_size: int = 25,
) -> list[dict]:
    """
    폴더별로 LLM 배치 호출을 수행하여 action_item·category·group_id를 채웁니다.
    같은 폴더 내 파일이 batch_size를 초과하면 분할 처리합니다.
    """
    # 파일 id → 인덱스 맵
    id_to_idx: dict[int, int] = {f["id"]: i for i, f in enumerate(parsed_files)}

    # 폴더별 그룹화
    folders: dict[str, list[dict]] = {}
    for f in parsed_files:
        folders.setdefault(f["relative_dir"], []).append(f)

    total_folders = len(folders)
    for fi, (folder, folder_files) in enumerate(folders.items(), 1):
        print(f"  [LLM] 폴더 {fi}/{total_folders}: '{folder or '(루트)'}' ({len(folder_files)}개 파일)")

        # 배치 분할
        for chunk_start in range(0, len(folder_files), batch_size):
            chunk = folder_files[chunk_start: chunk_start + batch_size]
            llm_results = _call_llm_for_folder(folder, chunk)

            for item in llm_results:
                file_id = item.get("id")
                if file_id in id_to_idx:
                    idx = id_to_idx[file_id]
                    parsed_files[idx]["action_item"] = item.get("action_item")
                    parsed_files[idx]["category"] = item.get("category")
                    # group_id는 폴더 범위 내 고유값 → 전역 고유키로 변환
                    parsed_files[idx]["group_id"] = f"{folder}|{item.get('group_id')}"

    return parsed_files
