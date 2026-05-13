import os
import httpx


class SDService:
    def __init__(self):
        self.api_url = os.getenv("SD_API_URL", "http://localhost:7860")

    async def generate_image(
        self,
        positive_prompt: str,
        negative_prompt: str = "",
        steps: int = 30,
        cfg_scale: float = 7.5,
        width: int = 1024,
        height: int = 1024,
    ) -> str:
        """调用 SD WebUI API 生成图片，返回 base64 字符串"""
        payload = {
            "prompt": positive_prompt,
            "negative_prompt": negative_prompt,
            "steps": steps,
            "cfg_scale": cfg_scale,
            "width": width,
            "height": height,
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.api_url}/sdapi/v1/txt2img", json=payload
            )
            response.raise_for_status()
            data = response.json()

            if "images" in data and len(data["images"]) > 0:
                return data["images"][0]

            raise Exception("SD API 未返回图片")
