import json
from services.openai_service import OpenAIService


class CriticAgent:
    def __init__(self, openai_service: OpenAIService):
        self.openai = openai_service

    async def evaluate(
        self,
        topic: str,
        style: str,
        plan: dict,
        copy_result: dict,
        prompt: dict,
    ) -> dict:
        eval_prompt = f"""你是一个视觉内容评审专家。请对以下生成结果进行评分。

主题：{topic}
目标风格：{style}
策划方案：{json.dumps(plan, ensure_ascii=False)}
文案：{json.dumps(copy_result, ensure_ascii=False)}
绘图提示词：{json.dumps(prompt, ensure_ascii=False)}

从以下维度评分（1-10分）：
- 主题契合度
- 风格一致性
- 创意性
- 提示词质量

输出JSON：

{{
  "scores": {{
    "theme_fit": 8,
    "style_consistency": 7,
    "creativity": 9,
    "prompt_quality": 8
  }},
  "overall_score": 8.0,
  "feedback": "总体评审意见",
  "suggestions": "改进建议"
}}"""

        text = await self.openai.chat(eval_prompt)
        return json.loads(text)
