import re
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.storage import db as database

router = APIRouter(prefix="/api", tags=["chapters"])


class CreateChapterRequest(BaseModel):
    title: str = "未命名章节"


class UpdateChapterRequest(BaseModel):
    title: str | None = None
    outline: str | None = None
    content: str | None = None
    summary: str | None = None
    word_count: int | None = None
    status: str | None = None
    chapter_number: int | None = None


class ReorderRequest(BaseModel):
    chapter_ids: list[int]


# ─── Chapter CRUD ──────────────────────────────────────────────

@router.get("/projects/{project_id}/chapters")
def list_chapters(project_id: int):
    project = database.get_project(project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    return database.get_chapters(project_id)


@router.post("/projects/{project_id}/chapters")
def create_chapter(project_id: int, req: CreateChapterRequest):
    project = database.get_project(project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    return database.create_chapter(project_id, req.title)


@router.get("/chapters/{chapter_id}")
def get_chapter(chapter_id: int):
    chapter = database.get_chapter(chapter_id)
    if not chapter:
        raise HTTPException(404, "章节不存在")
    return chapter


@router.put("/chapters/{chapter_id}")
def update_chapter(chapter_id: int, req: UpdateChapterRequest):
    chapter = database.get_chapter(chapter_id)
    if not chapter:
        raise HTTPException(404, "章节不存在")
    return database.update_chapter(chapter_id, **req.model_dump(exclude_none=True))


@router.delete("/chapters/{chapter_id}")
def delete_chapter(chapter_id: int):
    chapter = database.get_chapter(chapter_id)
    if not chapter:
        raise HTTPException(404, "章节不存在")
    database.delete_chapter(chapter_id)
    return {"ok": True}


@router.put("/projects/{project_id}/chapters/reorder")
def reorder_chapters(project_id: int, req: ReorderRequest):
    project = database.get_project(project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    database.reorder_chapters(project_id, req.chapter_ids)
    return {"ok": True}
