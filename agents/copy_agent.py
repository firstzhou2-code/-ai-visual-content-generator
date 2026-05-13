import json
from services.openai_service import OpenAIService


class CopyAgent:
    def __init__(self, openai_service: OpenAIService):
        self.openai = openai_service

    async def generate_copy(self, topic: str, style: str, plan: dict) -> dict:
        prompt = f"""你是一个文案专家。基于以下策划方案，为主题「{topic}」生成文案。

目标风格：{style}
策划方案：{json.dumps(plan, ensure_ascii=False)}

输出JSON：

{{
  "title": "吸引人的标题",
  "tagline": "一句标语/口号",
  "description": "50-100字的描述文案"
}}"""

        text = await self.openai.chat(prompt)
        return json.loads(text)
