import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "Qwen2.5-7B-Instruct-Q4_K_M.gguf")
DB_PATH = os.path.join(BASE_DIR, "novel_writer.db")
PROJECTS_DIR = os.path.join(BASE_DIR, "projects")
SETTINGS_PATH = os.path.join(BASE_DIR, "settings.json")

N_CTX = 16384
N_GPU_LAYERS = 0  # CPU only, no CUDA Toolkit installed
DEFAULT_TEMPERATURE = 0.7
DEFAULT_TOP_P = 0.9
DEFAULT_MAX_TOKENS = 1024

# Remote LLM (OpenAI-compatible API)
REMOTE_API_BASE_URL = ""
REMOTE_API_KEY = ""
REMOTE_MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"
LLM_MODE = "local"

# Load settings from file if exists
_settings = {}
if os.path.exists(SETTINGS_PATH):
    try:
        with open(SETTINGS_PATH, encoding="utf-8") as f:
            _settings = json.load(f)
    except (json.JSONDecodeError, OSError):
        pass

if _settings:
    LLM_MODE = _settings.get("llm_mode", "local")
    REMOTE_API_BASE_URL = _settings.get("api_base_url", "")
    REMOTE_API_KEY = _settings.get("api_key", "")
    REMOTE_MODEL_NAME = _settings.get("model_name", "Qwen/Qwen2.5-7B-Instruct")
else:
    # Fallback to env vars
    LLM_MODE = os.environ.get("LLM_MODE", "local")
    REMOTE_API_BASE_URL = os.environ.get("LLM_API_BASE", "")
    REMOTE_API_KEY = os.environ.get("LLM_API_KEY", "")
    REMOTE_MODEL_NAME = os.environ.get("LLM_MODEL", "Qwen/Qwen2.5-7B-Instruct")


def save_settings(**kwargs):
    global LLM_MODE, REMOTE_API_BASE_URL, REMOTE_API_KEY, REMOTE_MODEL_NAME
    LLM_MODE = kwargs.get("llm_mode", LLM_MODE)
    REMOTE_API_BASE_URL = kwargs.get("api_base_url", REMOTE_API_BASE_URL)
    REMOTE_API_KEY = kwargs.get("api_key", REMOTE_API_KEY)
    REMOTE_MODEL_NAME = kwargs.get("model_name", REMOTE_MODEL_NAME)
    data = {
        "llm_mode": LLM_MODE,
        "api_base_url": REMOTE_API_BASE_URL,
        "api_key": REMOTE_API_KEY,
        "model_name": REMOTE_MODEL_NAME,
    }
    with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in data.items() if k != "api_key" or v}, f, ensure_ascii=False, indent=2)


os.makedirs(PROJECTS_DIR, exist_ok=True)
