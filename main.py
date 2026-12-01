from fastapi import FastAPI, HTTPException, Query
import json
from pydantic import BaseModel
import random
import string
from dotenv import load_dotenv

#test #2
app = FastAPI()

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

with open("keys.json", "r") as f:
    database = json.load(f)

class KeyCreation(BaseModel):
    user_id: str

class Keyreturn(BaseModel):
    user_id: str



@app.post("/key/new")
async def create_key(data : KeyCreation):
    return {"status": "created"}



# @app.post("/keys/see")
# async def get_keys(filters: Keyreturn):
#     user_id = str(filters.user_id)

#     if user_id in database:
#         return {
#             "user_id": user_id,
#             "status": "found",
#             "api_key": database[user_id]
#         }
#     raise HTTPException(404, "Key not found")

# @app.post("/models/see")
# async def get_models():
#     with open("models.json", "r") as f:
#         models = json.load(f)
#     return models

