import asyncio
import os
import threading

from app.config import (
    MODEL_PATH, N_CTX, N_GPU_LAYERS,
    LLM_MODE, REMOTE_API_BASE_URL, REMOTE_API_KEY, REMOTE_MODEL_NAME,
)


class LocalLLM:
    def __init__(self):
        self._llm = None
        self._lock = threading.Lock()

    def load(self):
        if not os.path.exists(MODEL_PATH):
            raise RuntimeError(f"模型文件不存在: {MODEL_PATH}")
        if self._llm is not None:
            return
        from llama_cpp import Llama
        self._llm = Llama(
            model_path=MODEL_PATH,
            n_ctx=N_CTX,
            n_gpu_layers=N_GPU_LAYERS,
            verbose=False,
        )

    @property
    def loaded(self) -> bool:
        return self._llm is not None

    def _generate_sync(self, prompt: str, max_tokens: int, temperature: float,
                       top_p: float, stop: list[str]):
        with self._lock:
            stream = self._llm(
                prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                stop=stop or [],
                stream=True,
            )
            for output in stream:
                choices = output.get("choices", [])
                if not choices:
                    continue
                token = choices[0].get("text", "")
                if token:
                    yield token

    async def generate(self, prompt: str, max_tokens: int = 1024,
                       temperature: float = 0.7, top_p: float = 0.9,
                       stop: list[str] | None = None):
        queue = asyncio.Queue()
        stop_list = stop or []

        def run():
            try:
                for token in self._generate_sync(prompt, max_tokens, temperature, top_p, stop_list):
                    queue.put_nowait(token)
            except Exception as e:
                queue.put_nowait(f"\n[ERROR: {e}]")
            finally:
                queue.put_nowait(None)

        thread = threading.Thread(target=run, daemon=True)
        thread.start()

        while True:
            token = await queue.get()
            if token is None:
                break
            yield token

    def count_tokens(self, text: str) -> int:
        if not self._llm:
            return 0
        with self._lock:
            return len(self._llm.tokenize(text.encode("utf-8")))


class RemoteLLM:
    def __init__(self):
        self._base_url = REMOTE_API_BASE_URL
        self._api_key = REMOTE_API_KEY
        self._model = REMOTE_MODEL_NAME

    def load(self):
        if not self._base_url or not self._api_key:
            raise RuntimeError("远程 API 未配置")

    @property
    def loaded(self) -> bool:
        return bool(self._base_url and self._api_key)

    async def generate(self, prompt: str, max_tokens: int = 1024,
                       temperature: float = 0.7, top_p: float = 0.9,
                       stop: list[str] | None = None):
        import httpx
        import json
        url = f"{self._base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        body = {
            "model": self._model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": top_p,
            "stream": True,
        }
        if stop:
            body["stop"] = stop

        async with httpx.AsyncClient(timeout=120) as client:
            async with client.stream("POST", url, json=body, headers=headers) as resp:
                if resp.status_code != 200:
                    error_text = await resp.aread()
                    yield f"\n[API 错误 {resp.status_code}: {error_text.decode(errors='replace')[:200]}]"
                    return
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line[6:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        choices = chunk.get("choices", [])
                        if not choices:
                            continue
                        delta = choices[0].get("delta", {})
                        token = delta.get("content") or ""
                        if token:
                            yield token
                    except (json.JSONDecodeError, KeyError, IndexError):
                        pass

    def count_tokens(self, text: str) -> int:
        return len(text)


NovelLLM = LocalLLM  # alias for backward compatibility

def create_llm():
    if LLM_MODE == "remote":
        return RemoteLLM()
    return LocalLLM()
