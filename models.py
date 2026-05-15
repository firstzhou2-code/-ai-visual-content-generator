from pydantic import BaseModel, Field
from typing import Optional


class GenerateRequest(BaseModel):
    topic: str
    style: str


class RegenerateRequest(BaseModel):
    topic: str
    style: str
    step: str = "prompt"  # "prompt" or "image"
    previous_plan: Optional[dict] = None
    previous_copy: Optional[dict] = None


class GenerateResponse(BaseModel):
    model_config = {"populate_by_name": True}

    plan: dict
    copy_text: dict = Field(serialization_alias="copy")
    prompt: dict
    image_base64: Optional[str] = None
    image_error: Optional[str] = None
    critique: dict
    status: str
