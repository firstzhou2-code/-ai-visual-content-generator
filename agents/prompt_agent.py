import json
from services.openai_service import OpenAIService


class PromptAgent:
    def __init__(self, openai_service: OpenAIService):
        self.openai = openai_service

    async def generate_prompt(self, topic: str, style: str, plan: dict, copy_result: dict) -> dict:
        prompt = f"""你是一个 Stable Diffusion 提示词专家。基于以下信息生成 SDXL 绘图提示词。

主题：{topic}
风格：{style}
视觉元素：{', '.join(plan.get('visual_elements', []))}
氛围：{plan.get('mood', '')}
构图：{plan.get('composition', '')}
色调：{plan.get('color_palette', '')}
文案标题：{copy_result.get('title', '')}

输出JSON：

{{
  "positive_prompt": "详细英文正向提示词，描述画面内容、风格、光线、构图",
  "negative_prompt": "英文负向提示词",
  "steps": 30,
  "cfg_scale": 7.5,
  "width": 1024,
  "height": 1024
}}"""

        text = await self.openai.chat(prompt)
        return json.loads(text)
