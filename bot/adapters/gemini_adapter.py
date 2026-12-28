"""Gemini 모델 호출 어댑터."""

import asyncio
import os

from google import genai
from google.genai import errors, types

DEFAULT_MODEL = "gemini-3.8-flash"
FALLBACK_MODEL = "gemini-3.5-flash-lite"
DEFAULT_TIMEOUT_SEC = 30.0  # 호출 1회당 제한 시간
RETRY_DELAY_SEC = 2.0
RETRY_CODES = {500, 502, 503, 504}  # 일시 장애: 같은 모델로 한 번 더 시도
FALLBACK_CODES = RETRY_CODES | {429}  # 한도 초과(429)는 재시도 없이 예비 모델로


class ModelAdapterError(Exception):
    """Gemini 호출 실패(키 누락, 타임아웃, API 오류, 빈 응답) 예외."""


async def _call_model(api_key: str, model: str, system: str, prompt: str) -> str:
    """지정한 모델을 한 번 호출한다."""
    client = genai.Client(api_key=api_key)
    async with client.aio as aclient:
        response = await aclient.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(system_instruction=system),
        )
        return (response.text or "").strip()


async def ask_gemini(
    prompt: str,
    system: str = "당신은 사령탑1 에이전트의 보조 두뇌입니다. 한국어로 명확하고 간결하게 답하세요.",
    model: str = DEFAULT_MODEL,
    timeout_sec: float = DEFAULT_TIMEOUT_SEC,
) -> str:
    """Gemini API를 비동기로 호출하고 응답 텍스트를 반환한다.

    일시 장애면 같은 모델로 한 번 더 시도하고, 그래도 안 되면 예비 모델로 넘긴다.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ModelAdapterError("GEMINI_API_KEY가 설정되어 있지 않습니다.")

    models = [model] if model == FALLBACK_MODEL else [model, FALLBACK_MODEL]
    failures: list[str] = []

    for current in models:
        for attempt in (1, 2):
            try:
                answer = await asyncio.wait_for(
                    _call_model(api_key, current, system, prompt), timeout=timeout_sec
                )
            except asyncio.TimeoutError:
                failures.append(f"{current}: 응답 시간 초과 ({timeout_sec}초)")
                break
            except errors.APIError as exc:
                failures.append(f"{current}: {exc}")
                if exc.code not in FALLBACK_CODES:
                    # 잘못된 키·요청 등은 모델을 바꿔도 같으므로 바로 알린다.
                    raise ModelAdapterError(f"Gemini API 호출 실패: {exc}") from exc
                if exc.code in RETRY_CODES and attempt == 1:
                    await asyncio.sleep(RETRY_DELAY_SEC)
                    continue
                break
            except Exception as exc:
                raise ModelAdapterError(f"Gemini API 호출 실패: {exc}") from exc

            if not answer:
                raise ModelAdapterError("Gemini로부터 빈 응답을 받았습니다.")
            if failures:
                print(f"[gemini] 실패 {len(failures)}회 후 {current} 모델로 응답했습니다.")
            return answer

    raise ModelAdapterError("Gemini API 호출 실패: " + " / ".join(failures))
