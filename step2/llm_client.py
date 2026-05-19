"""
LLM 호출 모듈 — 사내 API로 교체 시 이 파일만 수정하면 됩니다.

현재: Claude API (개발/테스트용)
교체: 사내 AI API로 바꿀 때 ask_llm() 구현부만 변경
"""

import os
import anthropic

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.\n"
                "  Windows: set ANTHROPIC_API_KEY=sk-ant-...\n"
                "  사내 API 교체 시: llm_client.py 의 ask_llm() 수정"
            )
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


def ask_llm(prompt: str, system: str = "") -> str:
    """
    LLM에 단일 프롬프트를 전송하고 텍스트 응답을 반환합니다.

    사내 API로 교체 시 이 함수의 구현부만 수정하세요.
    함수 시그니처(prompt, system -> str)는 유지해야 합니다.
    """
    client = _get_client()

    messages = [{"role": "user", "content": prompt}]
    kwargs: dict = {
        "model": "claude-sonnet-4-6",
        "max_tokens": 4096,
        "messages": messages,
    }

    if system:
        kwargs["system"] = [
            {
                "type": "text",
                "text": system,
                "cache_control": {"type": "ephemeral"},
            }
        ]

    response = client.messages.create(**kwargs)
    return response.content[0].text
