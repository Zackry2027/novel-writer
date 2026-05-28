from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.storage import db as database

router = APIRouter(prefix="/api/projects/{project_id}/notes", tags=["notes"])


# ─── Models ────────────────────────────────────────────────────

class CharacterCreate(BaseModel):
    name: str
    traits: str = ""
    backstory: str = ""
    relationships: str = ""
    arc: str = ""


class CharacterUpdate(BaseModel):
    name: str | None = None
    traits: str | None = None
    backstory: str | None = None
    relationships: str | None = None
    arc: str | None = None


class LocationCreate(BaseModel):
    name: str
    description: str = ""
    significance: str = ""


class LocationUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    significance: str | None = None


class LoreCreate(BaseModel):
    title: str
    content: str = ""
    category: str = "设定"


class LoreUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    category: str | None = None


def _check_project(project_id: int):
    project = database.get_project(project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    return project


# ─── Characters ────────────────────────────────────────────────

@router.get("/characters")
def list_characters(project_id: int):
    _check_project(project_id)
    return database.get_characters(project_id)


@router.post("/characters")
def create_character(project_id: int, req: CharacterCreate):
    _check_project(project_id)
    return database.create_character(
        project_id, req.name, req.traits, req.backstory,
        req.relationships, req.arc,
    )


@router.put("/characters/{char_id}")
def update_character(project_id: int, char_id: int, req: CharacterUpdate):
    _check_project(project_id)
    char = database.get_character(char_id)
    if not char or char["project_id"] != project_id:
        raise HTTPException(404, "角色不存在")
    return database.update_character(char_id, **req.model_dump(exclude_none=True))


@router.delete("/characters/{char_id}")
def delete_character(project_id: int, char_id: int):
    _check_project(project_id)
    char = database.get_character(char_id)
    if not char or char["project_id"] != project_id:
        raise HTTPException(404, "角色不存在")
    database.delete_character(char_id)
    return {"ok": True}


# ─── Locations ─────────────────────────────────────────────────

@router.get("/locations")
def list_locations(project_id: int):
    _check_project(project_id)
    return database.get_locations(project_id)


@router.post("/locations")
def create_location(project_id: int, req: LocationCreate):
    _check_project(project_id)
    return database.create_location(project_id, req.name, req.description, req.significance)


@router.put("/locations/{loc_id}")
def update_location(project_id: int, loc_id: int, req: LocationUpdate):
    _check_project(project_id)
    loc = database.get_location(loc_id)
    if not loc or loc["project_id"] != project_id:
        raise HTTPException(404, "地点不存在")
    return database.update_location(loc_id, **req.model_dump(exclude_none=True))


@router.delete("/locations/{loc_id}")
def delete_location(project_id: int, loc_id: int):
    _check_project(project_id)
    loc = database.get_location(loc_id)
    if not loc or loc["project_id"] != project_id:
        raise HTTPException(404, "地点不存在")
    database.delete_location(loc_id)
    return {"ok": True}


# ─── Lore ──────────────────────────────────────────────────────

@router.get("/lore")
def list_lore(project_id: int):
    _check_project(project_id)
    return database.get_lore_entries(project_id)


@router.post("/lore")
def create_lore(project_id: int, req: LoreCreate):
    _check_project(project_id)
    return database.create_lore(project_id, req.title, req.content, req.category)


@router.put("/lore/{lore_id}")
def update_lore(project_id: int, lore_id: int, req: LoreUpdate):
    _check_project(project_id)
    entry = database.get_lore_entry(lore_id)
    if not entry or entry["project_id"] != project_id:
        raise HTTPException(404, "设定条目不存在")
    return database.update_lore(lore_id, **req.model_dump(exclude_none=True))


@router.delete("/lore/{lore_id}")
def delete_lore(project_id: int, lore_id: int):
    _check_project(project_id)
    entry = database.get_lore_entry(lore_id)
    if not entry or entry["project_id"] != project_id:
        raise HTTPException(404, "设定条目不存在")
    database.delete_lore(lore_id)
    return {"ok": True}
