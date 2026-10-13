from pathlib import Path

from environs import Env

BACKEND_DIR = Path(__file__).resolve().parent.parent

env = Env()
env.read_env(BACKEND_DIR / ".env", recurse=False)


def get_youtube_api_key() -> str:
    return env.str("YOUTUBE_API_KEY")
