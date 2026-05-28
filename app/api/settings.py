from fastapi import APIRouter
from pydantic import BaseModel
from app import config

router = APIRouter(prefix="/api/settings", tags=["settings"])


class UpdateSettingsRequest(BaseModel):
    llm_mode: str = "local"
    api_base_url: str = ""
    api_key: str = ""
    model_name: str = ""


@router.get("")
def get_settings():
    return {
        "llm_mode": config.LLM_MODE,
        "api_base_url": config.REMOTE_API_BASE_URL,
        "model_name": config.REMOTE_MODEL_NAME,
    }


@router.put("")
def update_settings(req: UpdateSettingsRequest):
    config.save_settings(
        llm_mode=req.llm_mode,
        api_base_url=req.api_base_url,
        api_key=req.api_key,
        model_name=req.model_name or "Qwen/Qwen2.5-7B-Instruct",
    )
    return {"ok": True}
