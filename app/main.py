from __future__ import annotations # 让所有类型注解变成字符串，不在运行时求值.支持前向引用 

from fastapi import FastAPI 
from app.config import getSettings
from app.routers import chat 


def createAPI() -> FastAPI:
    config = getSettings()

    app = FastAPI(
        title="LLM Chat API",
        description=(
            "高性能 LLM 对话服务 — 支持 兼容OpenAI协议的大模型,"
            "SSE 流式响应，多轮对话，语义缓存，滑动窗口限流"
        ),
        version="1.0.0",
        debug=config.app_debug,
    )

    app.include_router(chat.r)

    @app.get("/health",tags=["system"])
    async def health():
        return {"status": "ok", "version": "1.0.0", "body": "welcome"}
    
    return app

app = createAPI()