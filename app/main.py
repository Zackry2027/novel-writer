import os
import sys
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.storage import db as database
from app.model.llm import create_llm
from app.api import projects, chapters, writing, notes as notes_api
from app.api.settings import router as settings_router
from app.config import MODEL_PATH, LLM_MODE


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_db()
    llm = create_llm()
    try:
        llm.load()
        if LLM_MODE == "remote":
            print(f"Remote LLM connected: {llm._model}")
        else:
            print(f"Local model loaded: {MODEL_PATH}")
        writing.set_llm(llm)
    except Exception as e:
        print(f"LLM 加载失败: {e}")
        if LLM_MODE == "remote":
            print("请通过设置页面配置有效的 API 地址和密钥")
        else:
            print(f"Place a GGUF model file at: {MODEL_PATH}")
    yield


app = FastAPI(title="Novel Writer", lifespan=lifespan)

app.include_router(projects.router)
app.include_router(chapters.router)
app.include_router(writing.router)
app.include_router(notes_api.router)
app.include_router(settings_router)

static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/")
async def root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/static/index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
