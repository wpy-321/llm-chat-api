from app.services.llm_base import LLMServiceBase
from app.services.openai_service import OpenAIService
from app.models.model import Provider



# ==================== LLM Services ====================

_services: dict[str, LLMServiceBase] = {}


def get_llm_service(provider: Provider) -> LLMServiceBase:
    """懒加载 + 缓存 LLM 服务实例"""
    if provider.value not in _services:
        if provider == Provider.openai:
            _services[provider.value] = OpenAIService()
    return _services[provider.value]