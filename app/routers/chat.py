from __future__ import annotations

import json
import logging
import time

from fastapi import APIRouter, Request
from sse_starlette.sse import EventSourceResponse
from app.config import getSettings
from app.deps import get_llm_service 
from app.models.model import (
    ChatRequest,
    ChatResponse,
    ErrorResponse,
    Message,
    Role,
    SSEChunk
    )

logger = logging.getLogger("llm_chat_api")

r = APIRouter(prefix="/api/v1", tags=["Chat"])

@r.post(
    "/chat",
    response_model=ChatResponse,
    summary="发送消息（非流式）",
    responses={429: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
)
async def chat(request: Request, body: ChatRequest):
    settings = getSettings()

    llm = get_llm_service(body.provider)
    system_prompt = body.system_prompt or getSettings().default_system_prompt

    resolved_model = llm._resolve_model(body.model)
    raw_messages = llm.get_raw_messages(system_prompt, body.message)
    logger.info("resolved_model:%s raw_messages:%s",resolved_model,raw_messages)

    try:
        content, model, usage = await llm.chat(
            system_prompt=system_prompt,
            user_message=body.message,
            model=body.model,
            temperature=body.temperature,
            max_tokens=body.max_tokens,
        )
    except Exception as e:
        logger.error("llm error err:%s",e)
        raise

    return ChatResponse(
        message=Message(role=Role.assistant, content=content),
        model=model,
        provider=body.provider.value,
        usage=usage,
    )

@r.post(
    "/chat/stream",
    summary="发送消息（SSE 流式）",
    responses={429: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
)
async def chat_stream(request: Request, body: ChatRequest):
    settings = getSettings()

    llm = get_llm_service(body.provider)
    system_prompt = body.system_prompt or getSettings().default_system_prompt

    resolved_model = llm._resolve_model(body.model)
    raw_messages = llm.get_raw_messages(system_prompt, body.message)

    async def event_generator():
        try: 
            async for chunk in llm.chat_stream(
                system_prompt=system_prompt,
                user_message=body.message,
                model=body.model,
                temperature=body.temperature,
                max_tokens=body.max_tokens,
            ):
                delta = chunk["delta"]
                sse_data = SSEChunk(
                    delta=delta,
                    model=chunk["model"],
                    provider=body.provider.value,
                    finish_reason=chunk.get("finish_reason"),
                )
                yield {"event": "message", "data": sse_data.model_dump_json()}

                if chunk.get("finish_reason"):
                    break

        except Exception as e:
            logger.error("Stream error: %s", e)
            yield {"event": "error", "data": json.dumps({"error": str(e)})}

    return EventSourceResponse(event_generator())