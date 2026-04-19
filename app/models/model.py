from __future__ import annotations

import time
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

class Provider(str, Enum):
    openai = "openai"

class Role(str, Enum):
    system = "system"
    user = "user"
    assistant = "assistant"

class Message(BaseModel):
    role: Role
    content: str

class ChatRequest(BaseModel):
    """聊天请求体"""
    conversation_id: Optional[str] = Field(
        default=None, description="会话 ID，为空则自动创建"
    )
    message: str = Field(
        ..., min_length=1, max_length=32000, description="用户消息"
    )
    provider: Provider = Field(default=Provider.openai, description="模型服务商,默认openapi")
    model: Optional[str] = Field(
        default=None, description="模型名称，留空使用默认"
    )
    stream: bool = Field(default=True, description="是否流式返回")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=None, ge=1, le=128000)
    system_prompt: Optional[str] = Field(
        default=None, description="自定义 system prompt"
    )

class ChatResponse(BaseModel):
    """非流式聊天响应"""
    conversation_id: Optional[str] = None
    message: Message
    model: str
    provider: str
    usage: Optional[dict] = None
    cached: bool = False
    created_at: float = Field(default_factory=time.time)


class SSEChunk(BaseModel):
    """SSE 流式块"""
    conversation_id: Optional[str] = None
    delta: str = ""
    model: str = ""
    provider: str = ""
    finish_reason: Optional[str] = None


class ErrorResponse(BaseModel):
    """统一错误响应"""
    error: str
    detail: Optional[str] = None
    request_id: Optional[str] = None
    code: int = 500
