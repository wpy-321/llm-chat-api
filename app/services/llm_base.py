from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import AsyncGenerator, Optional
from openai import AsyncOpenAI

logger = logging.getLogger("llm_chat_api")

class LLMServiceBase(ABC):
    provider_name: str = ""
    default_model: str = ""

    def __init__(self):
        self.client: AsyncOpenAI = self._build_client()

    @abstractmethod
    def _build_client(self)->AsyncOpenAI:
        ...
    def _resolve_model(self,model: Optional[str])->str:
        return model or self.default_model

    # todo 加上历史记忆
    @staticmethod
    def _build_message(system_prompt: str,user_message: str) -> list[dict]:
        messages:list[dict] = [{"role": "system", "content": system_prompt}]
        # for msg in history:
        #     messages.append({"role": msg.role.value, "content": msg.content})
        messages.append({"role": "user", "content": user_message})
        return messages

    # 非流式 chat
    async def chat(
            self,
            *, # * 后面的所有参数，调用时必须用关键字传，不能按位置传
            system_prompt: str,
            user_message: str,
            model: Optional[str] = None,
            temperature: float = 0.7,
            max_tokens: Optional[int] = None,
            ) -> tuple[str, str, Optional[dict]]:
        """
        非流式聊天
        Returns: (content, actual_model, usage_dict)
        """
        resolved_model = self._resolve_model(model)
        messages = self._build_message(system_prompt, user_message)
        kwargs = dict(
            model=resolved_model,
            messages=messages,
            temperature=temperature,
            stream=False,
        )
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens

        logger.info("LLM request: provider=%s, model=%s",self.provider_name, resolved_model)

        response = await self.client.chat.completions.create(**kwargs)

        content = response.choices[0].message.content or ""
        usage = None
        if response.usage:
            usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            }
        return content, resolved_model, usage

    # 流式 chat
    async def chat_stream(
        self,
        *,
        system_prompt: str,
        user_message: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> AsyncGenerator[dict, None]:
        """
        SSE 流式聊天
        Yields: {"delta": str, "model": str, "finish_reason": str|None}
        """
        resolved_model = self._resolve_model(model)
        messages = self._build_message(system_prompt,user_message)

        kwargs = dict(
            model=resolved_model,
            messages=messages,
            temperature=temperature,
            stream=True,
        )
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens

        logger.info("LLM stream request: provider=%s, model=%s",self.provider_name, resolved_model)

        stream = await self.client.chat.completions.create(**kwargs)

        async for chunk in stream:
            choice = chunk.choices[0] if chunk.choices else None

            if choice is None:
                continue

            delta_content = choice.delta.content or ""
            finish_reason = choice.finish_reason

            yield {
                "delta": delta_content,
                "model": resolved_model,
                "finish_reason": finish_reason,
            }

            if finish_reason:
                break


    def get_raw_messages(
        self,
        system_prompt: str,
        user_message: str,
    ) -> list[dict]:
        """暴露构建好的 messages，用于语义缓存 key 计算"""
        return self._build_message(system_prompt, user_message)