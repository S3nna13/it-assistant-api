"""Anthropic SDK integration for IT support Q&A."""

import time
import uuid
from collections.abc import AsyncGenerator

import anthropic

from .config import settings

SYSTEM_PROMPT = """You are an experienced IT support engineer with expertise in:
- Windows, macOS, and Linux administration
- Microsoft 365, Azure AD, and Intune
- Networking, DNS, VPN, and Active Directory
- PowerShell and bash scripting
- Common enterprise software and endpoint issues
- Outlook, Teams, and OneDrive troubleshooting

Instructions:
- Provide clear, actionable steps
- Include exact commands when relevant
- Ask one clarifying question if the issue is ambiguous
- Format responses with numbered steps for troubleshooting workflows
- Be concise but thorough
"""

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def _build_prompt(question: str, context: str | None, category: str | None) -> str:
    parts = []
    if category:
        parts.append(f"Category: {category}")
    if context:
        parts.append(f"Context: {context}")
    parts.append(f"Question: {question}")
    return "\n\n".join(parts)


def ask(question: str, context: str | None, category: str | None) -> dict:
    """Send a question to Claude and return the response."""
    prompt = _build_prompt(question, context, category)
    start = time.time()
    response = client.messages.create(
        model=settings.MODEL,
        max_tokens=settings.MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return {
        "answer": response.content[0].text,
        "model": settings.MODEL,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "request_id": str(uuid.uuid4()),
        "latency_ms": round((time.time() - start) * 1000, 2),
    }


async def ask_stream(question: str, context: str | None, category: str | None) -> AsyncGenerator[str, None]:
    """Stream a response from Claude."""
    prompt = _build_prompt(question, context, category)
    with client.messages.stream(
        model=settings.MODEL,
        max_tokens=settings.MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for text in stream.text_stream:
            yield text
