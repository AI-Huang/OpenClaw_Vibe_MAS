"""LLM service — calls OpenAI-compatible API using the agent's own api_base_url/api_key."""
import asyncio
from typing import AsyncIterator, List, Dict, Any, Optional
from openai import AsyncOpenAI


async def chat_completion(
    model: str,
    messages: List[Dict[str, Any]],
    api_base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    stream: bool = False,
) -> str:
    """Call LLM and return the assistant reply as a string."""
    client = AsyncOpenAI(
        api_key=api_key or "sk-placeholder",
        base_url=api_base_url or "https://api.openai.com/v1",
    )
    if stream:
        full = ""
        async with client.chat.completions.stream(
            model=model,
            messages=messages,
        ) as s:
            async for chunk in s:
                delta = chunk.choices[0].delta.content or ""
                full += delta
        return full
    else:
        resp = await client.chat.completions.create(
            model=model,
            messages=messages,
        )
        return resp.choices[0].message.content or ""
