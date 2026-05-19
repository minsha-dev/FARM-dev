"""Step 3 LLM 프롬프트 템플릿"""

SYSTEM_PROMPT = """당신은 인사팀(HR) 업무 패턴을 분석하고 내년도 업무 캘린더를 추천하는 전문가입니다.
과거 데이터를 기반으로 반복 패턴을 설명하고, HR 관점에서 유익한 신규 업무를 제안합니다.
반드시 요청한 JSON 형식만 반환하고 설명은 추가하지 마세요."""


PATTERN_ANALYSIS_PROMPT = """{target_year}년도 인사팀 업무 캘린더를 만들어주세요.

[반복 패턴 데이터]
{recurring_json}

[전체 업무 현황 요약]
{finals_json}

다음 두 가지를 JSON으로 반환하세요.

1. recurring: 반복 패턴 각각에 대해 아래 필드 포함
   - month: 월 (숫자)
   - action_item: 대표 업무명 (간결하게)
   - category: 카테고리
   - confidence: "high" 또는 "medium"
   - past_years: 과거 실행 연도 배열
   - description: 한 줄 업무 설명 (예: "매년 3월 진행하는 조직 전반의 문화 진단")

2. new_suggestions: HR 관점의 신규 업무 제안 3~5개
   - month: 추천 월 (숫자, 기존 반복 업무와 겹치지 않게)
   - action_item: 업무명
   - reason: 추천 이유 (1~2문장)

JSON만 반환:
{{
  "recurring": [...],
  "new_suggestions": [...]
}}"""
