import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.storage import db as database

router = APIRouter(prefix="/api/projects", tags=["projects"])


class CreateProjectRequest(BaseModel):
    title: str = "未命名作品"
    author: str = "佚名"
    genre: str = "玄幻"
    style: str = "正剧"


class UpdateProjectRequest(BaseModel):
    title: str | None = None
    author: str | None = None
    genre: str | None = None
    style: str | None = None
    outline: str | None = None
    plot_summary: str | None = None


@router.get("")
def list_projects():
    return database.get_all_projects()


@router.post("")
def create_project(req: CreateProjectRequest):
    project = database.create_project(req.title, req.author, req.genre, req.style)
    return project


@router.get("/{project_id}")
def get_project(project_id: int):
    project = database.get_project(project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    return project


@router.put("/{project_id}")
def update_project(project_id: int, req: UpdateProjectRequest):
    project = database.get_project(project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    return database.update_project(
        project_id,
        **req.model_dump(exclude_none=True),
    )


@router.delete("/{project_id}")
def delete_project(project_id: int):
    project = database.get_project(project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    database.delete_project(project_id)
    return {"ok": True}
