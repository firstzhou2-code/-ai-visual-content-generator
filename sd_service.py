import os
import time
import base64
import httpx


class SDService:
    def __init__(self):
        self.api_key = os.getenv("MODELSCOPE_API_KEY", "")
        self.base_url = os.getenv("MODELSCOPE_BASE_URL", "https://api-inference.modelscope.cn")
        self.model = os.getenv("IMAGE_MODEL", "Tongyi-MAI/Z-Image-Turbo")

    async def generate_image(
        self,
        positive_prompt: str,
        negative_prompt: str = "",
        steps: int = 9,
        cfg_scale: float = 0.0,
        width: int = 1024,
        height: int = 1024,
    ) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-ModelScope-Async-Mode": "true",
        }

        payload = {
            "model": self.model,
            "prompt": positive_prompt,
            "negative_prompt": negative_prompt,
            "height": height,
            "width": width,
            "num_inference_steps": steps,
            "guidance_scale": cfg_scale,
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            # 1. 提交生成任务
            submit_resp = await client.post(
                f"{self.base_url}/v1/images/generations",
                headers=headers,
                json=payload,
            )
            submit_resp.raise_for_status()
            task_data = submit_resp.json()
            task_id = task_data.get("task_id")
            if not task_id:
                raise Exception("未获取到 task_id: " + str(task_data))

            # 2. 轮询任务状态
            status_headers = {
                "Authorization": f"Bearer {self.api_key}",
                "X-ModelScope-Task-Type": "image_generation",
            }
            max_retries = 60
            for _ in range(max_retries):
                time.sleep(2)
                status_resp = await client.get(
                    f"{self.base_url}/v1/tasks/{task_id}",
                    headers=status_headers,
                )
                status_resp.raise_for_status()
                result = status_resp.json()

                task_status = result.get("task_status", "")
                if task_status == "SUCCEED":
                    output_images = result.get("output_images", [])
                    if not output_images:
                        raise Exception("任务成功但未返回图片")
                    # 3. 下载图片并转 base64
                    img_resp = await client.get(output_images[0])
                    img_resp.raise_for_status()
                    return base64.b64encode(img_resp.content).decode("utf-8")
                elif task_status == "FAILED":
                    raise Exception("图片生成失败: " + str(result))
                # 其他状态继续轮询

            raise Exception("图片生成超时")
