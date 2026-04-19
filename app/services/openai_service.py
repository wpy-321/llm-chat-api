from app.services.llm_base import LLMServiceBase
from app.config import getSettings
from openai import AsyncOpenAI

class OpenAIService(LLMServiceBase):
    provider_name = "openai"
    default_model = "coding-glm-4.7-free"

    def _build_client(self)->AsyncOpenAI:
        settings = getSettings()
        return AsyncOpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url)

