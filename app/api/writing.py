import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.storage import db as database
from app.storage.vector_store import get_store
from app.model.llm import NovelLLM

router = APIRouter(prefix="/api", tags=["writing"])

llm: NovelLLM | None = None


def set_llm(instance: NovelLLM):
    global llm
    llm = instance


async def stream_generate(prompt: str, max_tokens: int = 1024,
                          temperature: float = 0.7, top_p: float = 0.9,
                          stop: list[str] | None = None):
    if llm is None or not llm.loaded:
        return StreamingResponse(
            iter([f"data: {json.dumps({'error': '模型未加载'})}\n\n", "data: [DONE]\n\n"]),
            media_type="text/event-stream",
        )

    async def event_stream():
        try:
            async for token in llm.generate(prompt, max_tokens, temperature, top_p, stop):
                yield f"data: {json.dumps({'token': token})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        finally:
            yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


class GenerateRequest(BaseModel):
    project_id: int
    chapter_id: int | None = None
    prompt_type: str = "continue"  # continue | polish | suggest
    text: str = ""
    max_tokens: int = 1024
    temperature: float = 0.7
    top_p: float = 0.9


@router.post("/generate")
async def generate(req: GenerateRequest):
    project = database.get_project(req.project_id)
    if not project:
        raise HTTPException(404, "项目不存在")

    chars = database.get_characters(project["id"])
    locs = database.get_locations(project["id"])
    lore_list = database.get_lore_entries(project["id"])

    # Vector search: find semantically relevant story bible entries
    if req.text.strip():
        store = get_store()
        search_entries = []
        for c in chars:
            t = f"{c['name']}。性格：{c['traits']}。背景：{c['backstory']}"
            search_entries.append({"type": "character", "id": c["id"], "text": t})
        for l in locs:
            t = f"{l['name']}：{l['description']}。{l['significance']}"
            search_entries.append({"type": "location", "id": l["id"], "text": t})
        for lr in lore_list:
            t = f"{lr['title']}（{lr['category']}）：{lr['content']}"
            search_entries.append({"type": "lore", "id": lr["id"], "text": t})

        relevant = store.search(req.text, search_entries, k=10)
        selected = {(r["type"], r["id"]) for r in relevant}
        chars = [c for c in chars if ("character", c["id"]) in selected]
        locs = [l for l in locs if ("location", l["id"]) in selected]
        lore_list = [lr for lr in lore_list if ("lore", lr["id"]) in selected]

    bible = _build_story_bible(chars, locs, lore_list)
    recent_text = req.text

    if req.prompt_type == "continue":
        prompt = f"""你是一个小说写作助手。请根据故事背景和前文，续写下一段。

小说：{project['title']}
体裁：{project['genre']}
风格：{project['style']}

故事背景：
{bible or '无'}

前文：
{recent_text[-2000:] if len(recent_text) > 2000 else recent_text}

请续写下一段，保持已有的风格、视角和语气。只输出续写内容，不要额外说明。"""

    elif req.prompt_type == "polish":
        prompt = f"""请润色以下段落，保持原意但改进表达。

小说：{project['title']}
体裁：{project['genre']}
风格：{project['style']}

故事背景：
{bible or '无'}

原文：
{req.text}

润色要求：保持风格一致，优化措辞和流畅度。
只输出润色后的文本，不要额外说明。"""

    elif req.prompt_type == "suggest":
        prompt = f"""你是一个小说写作顾问。请根据当前故事进展，给出接下来3种可能的剧情发展方向。

小说：{project['title']}
体裁：{project['genre']}
风格：{project['style']}

故事背景：
{bible or '无'}

最近内容：
{recent_text[-1500:] if len(recent_text) > 1500 else recent_text}

请给出3种不同的剧情发展方向建议，每个方向用一两句话说明。直接列出，不要额外说明。"""

    else:
        raise HTTPException(400, f"不支持的 prompt_type: {req.prompt_type}")

    return await stream_generate(
        prompt,
        max_tokens=req.max_tokens,
        temperature=req.temperature,
        top_p=req.top_p,
    )


def _build_story_bible(chars, locs, lore_list):

    bible_parts = []
    if chars:
        char_texts = []
        for c in chars:
            parts = [f"- **{c['name']}**"]
            if c['traits']: parts.append(f"  性格：{c['traits']}")
            if c['backstory']: parts.append(f"  背景：{c['backstory']}")
            if c['relationships']: parts.append(f"  关系：{c['relationships']}")
            if c['arc']: parts.append(f"  成长弧：{c['arc']}")
            char_texts.append("\n".join(parts))
        bible_parts.append("角色：\n" + "\n".join(char_texts))
    if locs:
        loc_texts = []
        for l in locs:
            parts = [f"- **{l['name']}**"]
            if l['description']: parts.append(f"  描述：{l['description']}")
            if l['significance']: parts.append(f"  意义：{l['significance']}")
            loc_texts.append("\n".join(parts))
        bible_parts.append("地点：\n" + "\n".join(loc_texts))
    if lore_list:
        lore_texts = [f"- **{lr['title']}**（{lr['category']}）：{lr['content']}" for lr in lore_list]
        bible_parts.append("设定：\n" + "\n".join(lore_texts))

    return "\n\n".join(bible_parts)
