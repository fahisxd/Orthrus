#--------------------------------------------------------------------------------------------------------------------------------#
#----------------------------------------------imports--------------------------------------------------------------#
#--------------------------------------------------------------------------------------------------------------------------------#
from fastapi import FastAPI, HTTPException, Query
import json
from pydantic import BaseModel, Field
import random
import string
from api_manager import get_user_status, get_key_details, api_key_data_service, create_new_key

#--------------------------------------------------------------------------------------------------------------------------------#
#--------------------------------------------------initialization------------------------------------------------------------------------------------#
#--------------------------------------------------------------------------------------------------------------------------------#

app = FastAPI()


class KeyCreation(BaseModel):
    user_id: str
    expiry: str | None = None
    permitted_models: list[str] | None = None
    passphrase: str | None = None
    request_per_minute: int | None = Field(default=None, gt=0)
    cap: int | None = Field(default=None, ge=0)



#--------------------------------------------------------------------------------------------------------------------------------#
#-----------------------------------------main app-----------------------------------------------------------------------#
#--------------------------------------------------------------------------------------------------------------------------------#


@app.post("/key/new")
async def create_key(data : KeyCreation):
    user_status = get_user_status(data.user_id)
    if user_status["status"] == "not found":
        raise HTTPException(404, "User not found")
    create_key_response = create_new_key(data.user_id,data.expiry,data.permitted_models,data.passphrase,data.request_per_minute,data.cap)

    if create_key_response["status"] == "not found":
        raise HTTPException(404, "User not found")
    return {"status": "created", "api_key": create_key_response["api_key"]}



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

