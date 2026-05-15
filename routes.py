from fastapi import APIRouter

from backend.models import GenerateRequest, RegenerateRequest, GenerateResponse
from agents.planner import PlannerAgent
from agents.copy_agent import CopyAgent
from agents.prompt_agent import PromptAgent
from agents.critic_agent import CriticAgent
from services.openai_service import OpenAIService
from services.sd_service import SDService

router = APIRouter()

openai_service = OpenAIService()
sd_service = SDService()

planner = PlannerAgent(openai_service)
copy_agent = CopyAgent(openai_service)
prompt_agent = PromptAgent(openai_service)
critic = CriticAgent(openai_service)


@router.post("/generate", response_model=GenerateResponse)
async def generate(req: GenerateRequest):
    try:
        return await _do_generate(req)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise


async def _do_generate(req: GenerateRequest):
    plan = await planner.plan(req.topic, req.style)
    copy_result = await copy_agent.generate_copy(req.topic, req.style, plan)
    prompt_result = await prompt_agent.generate_prompt(req.topic, req.style, plan, copy_result)

    image_base64 = None
    image_error = None
    try:
        image_base64 = await sd_service.generate_image(
            positive_prompt=prompt_result["positive_prompt"],
            negative_prompt=prompt_result.get("negative_prompt", ""),
            steps=prompt_result.get("steps", 9),
            cfg_scale=prompt_result.get("cfg_scale", 0.0),
            width=prompt_result.get("width", 1024),
            height=prompt_result.get("height", 1024),
        )
    except Exception as e:
        image_error = str(e)

    critique = await critic.evaluate(req.topic, req.style, plan, copy_result, prompt_result)

    return GenerateResponse(
        plan=plan,
        copy_text=copy_result,
        prompt=prompt_result,
        image_base64=image_base64,
        critique=critique,
        status="success" if image_base64 else "partial",
        image_error=image_error,
    )


@router.post("/regenerate", response_model=GenerateResponse)
async def regenerate(req: RegenerateRequest):
    plan = req.previous_plan or await planner.plan(req.topic, req.style)
    copy_result = req.previous_copy or await copy_agent.generate_copy(req.topic, req.style, plan)

    prompt_result = await prompt_agent.generate_prompt(req.topic, req.style, plan, copy_result)

    image_base64 = None
    image_error = None
    try:
        image_base64 = await sd_service.generate_image(
            positive_prompt=prompt_result["positive_prompt"],
            negative_prompt=prompt_result.get("negative_prompt", ""),
            steps=prompt_result.get("steps", 9),
            cfg_scale=prompt_result.get("cfg_scale", 0.0),
            width=prompt_result.get("width", 1024),
            height=prompt_result.get("height", 1024),
        )
    except Exception as e:
        image_error = str(e)

    critique = await critic.evaluate(req.topic, req.style, plan, copy_result, prompt_result)

    return GenerateResponse(
        plan=plan,
        copy_text=copy_result,
        prompt=prompt_result,
        image_base64=image_base64,
        image_error=image_error,
        critique=critique,
        status="success" if image_base64 else "partial",
    )
