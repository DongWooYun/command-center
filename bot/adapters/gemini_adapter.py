"""Gemini 모델 호출 어댑터."""

import asyncio
import os

from google import genai
from google.genai import types

DEFAULT_MODEL = "gemini-3.8-flash"
DEFAULT_TIMEOUT_SEC = 30.0


class ModelAdapterError(Exception):
    """Gemini 호출 실패(키 누락, 타임아웃, API 오류, 빈 응답) 예외."""


async def ask_gemini(
    prompt: str,
    system: str = "당신은 사령탑1 에이전트의 보조 두뇌입니다. 한국어로 명확하고 간결하게 답하세요.",
    model: str = DEFAULT_MODEL,
    timeout_sec: float = DEFAULT_TIMEOUT_SEC,
) -> str:
    """Gemini API를 비동기로 호출하고 응답 텍스트를 반환한다."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ModelAdapterError("GEMINI_API_KEY가 설정되어 있지 않습니다.")

    client = genai.Client(api_key=api_key)

    async def _call_model() -> str:
        async with client.aio as aclient:
            response = await aclient.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                ),
            )
            return (response.text or "").strip()

    try:
        answer = await asyncio.wait_for(_call_model(), timeout=timeout_sec)
    except asyncio.TimeoutError as exc:
        raise ModelAdapterError(f"Gemini 응답 시간 초과 ({timeout_sec}초)") from exc
    except ModelAdapterError:
        raise
    except Exception as exc:
        raise ModelAdapterError(f"Gemini API 호출 실패: {exc}") from exc

    if not answer:
        raise ModelAdapterError("Gemini로부터 빈 응답을 받았습니다.")

    return answer