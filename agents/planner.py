import json
from services.openai_service import OpenAIService


class PlannerAgent:
    def __init__(self, openai_service: OpenAIService):
        self.openai = openai_service

    async def plan(self, topic: str, style: str) -> dict:
        prompt = f"""你是一个创意策划专家。用户想要生成关于「{topic}」的视觉内容，目标风格为「{style}」。

请拆解需求，输出JSON：

{{
  "visual_elements": ["核心视觉元素列表，3-5个"],
  "mood": "画面氛围描述",
  "composition": "构图建议",
  "color_palette": "色调建议"
}}"""

        text = await self.openai.chat(prompt)
        return json.loads(text)
