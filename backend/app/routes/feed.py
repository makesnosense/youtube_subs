import json

from fastapi import APIRouter

from app.settings import BACKEND_DIR

router = APIRouter()


@router.get("/feed")
def get_feed():
    data_file = BACKEND_DIR / "data.json"

    with data_file.open(encoding="utf-8") as file:
        return json.load(file)
