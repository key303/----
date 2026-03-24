from pathlib import Path
from config import Config

# 项目根目录
BASE_DIR = Config.BASE_DIR
PROMPT_DIR = Path(BASE_DIR) / "app" / "prompt_store"
PROMPT_LATEST_FILE = PROMPT_DIR / "doc-llm-latest.md"

def load_latest_prompt() -> str | None:
    """读取 doc-llm-latest.md 的内容"""
    try:
        with PROMPT_LATEST_FILE.open("r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"[WARN] Prompt file not found: {PROMPT_LATEST_FILE}")
        return None
    except Exception as e:
        print(f"[ERROR] Failed to read prompt: {e!r}")
        return None
