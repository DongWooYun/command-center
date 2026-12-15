"""모델 호출 단일 진입점 (ask_model)."""

from bot.adapters.gemini_adapter import ModelAdapterError, ask_gemini


async def ask_model(name: str, system: str, prompt: str) -> str:
    """모델 이름에 따라 어댑터를 선택해 호출한다."""
    provider = (name or "").strip().lower()
    if provider == "gemini":
        return await ask_gemini(prompt=prompt, system=system)
    raise ModelAdapterError(f"지원하지 않거나 연결되지 않은 모델입니다: {name}")