import json
from pathlib import Path

from fastapi import FastAPI


app = FastAPI()


@app.get("/feed")
def get_feed():
    data_file = Path(__file__).parent / "data.json"

    with data_file.open(encoding="utf-8") as file:
        return json.load(file)
