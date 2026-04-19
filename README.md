# LLM Chat API

基于 **FastAPI** 构建的高性能 LLM 对话服务，支持兼容 OpenAI 协议的大模型统一接入，提供 SSE 流式响应与标准请求两种模式。

## 项目特性

- **多模型统一接入** — 通过 OpenAI 兼容协议，一套代码对接 OpenAI / DeepSeek / 通义千问等主流大模型
- **SSE 流式响应** — 基于 `sse-starlette` 实现 Server-Sent Events，首 Token 低延迟
- **非流式请求** — 同步返回完整回复，适合后端集成场景
- **Pydantic 数据校验** — 请求/响应全量 Schema 校验，参数异常即时拦截
- **配置热加载** — 基于 `pydantic-settings`，支持 `.env` 文件 + 环境变量，零代码切换模型配置
- **抽象服务层** — ABC 抽象基类设计，新增模型服务商只需继承一个类

## 技术栈

| 类别 | 技术 |
|------|------|
| Web 框架 | FastAPI + Uvicorn |
| LLM SDK | OpenAI Python SDK（AsyncOpenAI） |
| 流式协议 | SSE（sse-starlette） |
| 数据校验 | Pydantic v2 |
| 配置管理 | pydantic-settings + python-dotenv |
| HTTP 客户端 | httpx（OpenAI SDK 底层依赖） |
| Python 版本 | >= 3.9 |

## 项目结构

```
llm-chat_api/
├── .env                          # 环境变量配置（API Key、模型地址等）
├── requirements.txt              # Python 依赖
├── README.md
└── app/
    ├── main.py                   # FastAPI 入口，应用创建与路由注册
    ├── config.py                 # 配置管理（pydantic-settings 单例模式）
    ├── deps.py                   # 依赖注入，LLM 服务实例懒加载与缓存
    ├── models/
    │   └── model.py              # Pydantic 数据模型（请求/响应/枚举）
    ├── routers/
    │   └── chat.py               # 聊天路由（非流式 + SSE 流式）
    └── services/
        ├── llm_base.py           # LLM 抽象基类（chat / chat_stream / 消息构建）
        └── openai_service.py     # OpenAI 兼容服务实现
```

## 快速开始

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd llm-chat_api
```

### 2. 创建虚拟环境并安装依赖

```bash
python -m venv .venv
source .venv/bin/activate    # macOS / Linux
# .venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

### 3. 配置环境变量

编辑 `.env` 文件，填入你的 API Key：

```env
OPENAI_API_KEY=sk-your-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
```

> 如果使用 aihubmix 等代理服务，将 `OPENAI_BASE_URL` 改为对应地址即可。

### 4. 启动服务

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

启动后访问：
- 健康检查：http://localhost:8000/health
- API 文档（Swagger）：http://localhost:8000/docs
- API 文档（ReDoc）：http://localhost:8000/redoc

## API 接口

### 健康检查

```
GET /health
```

响应示例：

```json
{"status": "ok", "version": "1.0.0", "body": "welcome"}
```

## 架构设计

```
用户请求 → FastAPI Router → 依赖注入(deps.py) → LLM Service
                                                      │
                                        ┌─────────────┼─────────────┐
                                        │             │             │
                                   OpenAI Service   (DeepSeek)   (Qwen)
                                        │
                                   AsyncOpenAI SDK
                                        │
                                   LLM API (OpenAI 兼容协议)
```

**核心设计模式：**

- **抽象工厂** — `LLMServiceBase` 定义统一接口，各服务商子类实现 `_build_client()`
- **懒加载单例** — `deps.py` 中 LLM 服务实例按需创建并缓存，避免重复初始化
- **配置单例** — `@lru_cache` 装饰 `getSettings()`，全局共享同一配置实例

## 扩展指南

### 新增模型服务商

1. 在 `app/services/` 下新建文件（如 `deepseek_service.py`）：

```python
from app.services.llm_base import LLMServiceBase
from app.config import getSettings
from openai import AsyncOpenAI

class DeepSeekService(LLMServiceBase):
    provider_name = "deepseek"
    default_model = "deepseek-chat"

    def _build_client(self) -> AsyncOpenAI:
        settings = getSettings()
        return AsyncOpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )
```

2. 在 `app/models/model.py` 的 `Provider` 枚举中添加：

```python
class Provider(str, Enum):
    openai = "openai"
    deepseek = "deepseek"  # 新增
```

3. 在 `app/deps.py` 中注册：

```python
from app.services.deepseek_service import DeepSeekService

def get_llm_service(provider: Provider) -> LLMServiceBase:
    if provider.value not in _services:
        if provider == Provider.openai:
            _services[provider.value] = OpenAIService()
        elif provider == Provider.deepseek:
            _services[provider.value] = DeepSeekService()
    return _services[provider.value]
```

4. 在 `.env` 中补充配置和 `config.py` 中添加对应字段即可。


## TODO 

- **多轮对话管理** — 滑动窗口 + 历史摘要双策略
- **语义缓存 (Semantic Cache)** — 基于 Redis/内存
- **滑动窗口限流** — 支持 Redis 精确限流 / 内存限流两种模式
- **统一异常处理** — 全局 exception handler + 结构化错误响应
- **结构化日志** — JSON 格式，支持请求追踪 (request_id)

## License

MIT
