import os
import httpx
from openai import AsyncOpenAI


class OpenAIService:
    def __init__(self):
        http_client = httpx.AsyncClient(
            timeout=httpx.Timeout(90.0, connect=20.0),
            limits=httpx.Limits(max_keepalive_connections=2, max_connections=5),
            http2=False,
        )
        self.client = AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            http_client=http_client,
            max_retries=3,
        )
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    async def chat(self, prompt: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "你是一个专业的创意助手。请严格按照要求输出纯净JSON，不要包含```json标记或任何其他文字。",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
        )
        content = response.choices[0].message.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            if content.endswith("```"):
                content = content[:-3]
        return content
