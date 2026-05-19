"""그룹별 최종본 판별 및 중요도 계산"""

from typing import Any


def _determine_finals_in_group(group: list[dict]) -> None:
    """
    최종본 판별 우선순위:
      1순위: ★ 표시
      2순위: 같은 그룹 내 최고 버전 번호
      3순위: 가장 늦은 modified_datetime
    """
    # 1순위: ★
    star_files = [f for f in group if f.get("is_star")]
    if star_files:
        for f in group:
            f["is_final"] = 1 if f in star_files else 0
            f["final_reason"] = "star" if f in star_files else None
        return

    # 2순위: 최고 버전
    max_ver = max(f.get("version_number", 0) for f in group)
    if max_ver > 0:
        for f in group:
            is_max = f.get("version_number", 0) == max_ver
            f["is_final"] = 1 if is_max else 0
            f["final_reason"] = "max_version" if is_max else None
        return

    # 3순위: 최신 수정일
    latest_dt = max(f.get("modified_datetime", "") for f in group)
    for f in group:
        is_latest = f.get("modified_datetime") == latest_dt
        f["is_final"] = 1 if is_latest else 0
        f["final_reason"] = "latest_modified" if is_latest else None


def _calculate_importance(f: dict, group_size: int) -> str:
    """
    중요도 점수:
      ★     → +3
      최종본  → +2
      버전≥3  → +2 / 버전≥1 → +1
      그룹≥3  → +1 (공들인 업무)
      1MB 이상 → +1
    """
    score = 0
    if f.get("is_star"):
        score += 3
    if f.get("is_final"):
        score += 2
    ver = f.get("version_number", 0)
    if ver >= 3:
        score += 2
    elif ver >= 1:
        score += 1
    if group_size >= 3:
        score += 1
    if f.get("size_bytes", 0) >= 1_000_000:
        score += 1

    if score >= 5:
        return "high"
    if score >= 2:
        return "medium"
    return "low"


def apply_grouping(parsed_files: list[dict]) -> list[dict]:
    """
    group_id 기준으로 그룹을 묶어 최종본 판별과 중요도를 설정합니다.
    group_id가 없는 파일(LLM 실패)은 단독 그룹으로 처리합니다.
    """
    groups: dict[str, list[dict]] = {}
    for f in parsed_files:
        key = f.get("group_id") or f"__solo_{f['id']}"
        groups.setdefault(key, []).append(f)

    for group_files in groups.values():
        _determine_finals_in_group(group_files)
        size = len(group_files)
        for f in group_files:
            f["importance"] = _calculate_importance(f, size)

    return parsed_files
