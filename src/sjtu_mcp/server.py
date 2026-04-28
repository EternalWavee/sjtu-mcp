from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from .client import SjtuClient, image_path_to_data_url
from .config import load_settings

settings = load_settings()
client = SjtuClient(settings)
mcp = FastMCP("sjtu")


def _extract_text(response: dict[str, Any]) -> str:
    choices = response.get("choices", [])
    if not choices:
        return "No choices returned."
    message = choices[0].get("message", {})
    content = message.get("content", "")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        chunks: list[str] = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                chunks.append(str(item.get("text", "")))
        return "\n".join(chunk for chunk in chunks if chunk)
    return str(content)


def _build_text_messages(prompt: str, system_prompt: str | None) -> list[dict[str, Any]]:
    messages: list[dict[str, Any]] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    return messages


def _build_vision_messages(
    prompt: str,
    *,
    image_path: str | None,
    image_url: str | None,
    system_prompt: str | None,
) -> list[dict[str, Any]]:
    if not image_path and not image_url:
        raise ValueError("Provide either image_path or image_url.")

    image_source = image_url or image_path_to_data_url(image_path or "")
    user_content = [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": image_source}},
    ]

    messages: list[dict[str, Any]] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_content})
    return messages

@mcp.tool()
async def sjtu_models() -> list[dict[str, Any]]:
    """List available models from the SJTU endpoint."""
    return await client.list_models()


@mcp.tool()
async def sjtu_text(
    prompt: str,
    model: str | None = None,
    system_prompt: str | None = None,
    temperature: float = 0.2,
    max_tokens: int | None = None,
) -> str:
    """Run a plain text task against the SJTU OpenAI-compatible API."""
    response = await client.chat(
        model=model or settings.default_text_model,
        messages=_build_text_messages(prompt, system_prompt),
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return _extract_text(response)


@mcp.tool()
async def sjtu_vision(
    prompt: str,
    image_path: str | None = None,
    image_url: str | None = None,
    model: str | None = None,
    system_prompt: str | None = None,
    temperature: float = 0.2,
    max_tokens: int | None = None,
) -> str:
    """Run an image understanding task against the default vision model."""
    response = await client.chat(
        model=model or settings.default_vision_model,
        messages=_build_vision_messages(
            prompt,
            image_path=image_path,
            image_url=image_url,
            system_prompt=system_prompt,
        ),
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return _extract_text(response)


@mcp.tool()
async def sjtu_cheap_task(
    task: str,
    content: str,
    image_path: str | None = None,
    image_url: str | None = None,
    model: str | None = None,
) -> str:
    """Route common low-risk jobs like summarize, rewrite, classify, and extract."""
    task_name = task.strip().lower()
    routing_prompt = (
        "You are handling a low-risk utility task. Be concise, accurate, and structured.\n"
        f"Task: {task_name}\n"
        "Return the useful result directly."
    )

    if image_path or image_url:
        response = await client.chat(
            model=model or settings.default_vision_model,
            messages=_build_vision_messages(
                f"{routing_prompt}\n\nInput:\n{content}",
                image_path=image_path,
                image_url=image_url,
                system_prompt=None,
            ),
            temperature=0.1,
        )
        return _extract_text(response)

    selected_model = model or (
        settings.default_reasoning_model if task_name in {"reason", "analyze", "plan"} else settings.default_text_model
    )
    response = await client.chat(
        model=selected_model,
        messages=_build_text_messages(f"{routing_prompt}\n\nInput:\n{content}", None),
        temperature=0.1,
    )
    return _extract_text(response)


def main() -> None:
    mcp.run("stdio")


if __name__ == "__main__":
    main()
