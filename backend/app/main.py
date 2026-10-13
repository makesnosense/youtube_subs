import json

from fastapi import FastAPI

from app.settings import BACKEND_DIR

app = FastAPI()


@app.get("/feed")
def get_feed():
    data_file = BACKEND_DIR / "data.json"

    with data_file.open(encoding="utf-8") as file:
        return json.load(file)
