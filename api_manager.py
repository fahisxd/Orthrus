# this engine is only written so i could ficus on the main application rather then implenting 
# database integretion
# its cumpulsory to change it to a reliable database service like postgresql or mysql
# or mongodb or any other database service that you are comfortable with.
#------------------------------------------------------------------------------------------------------#
#----------------------------------------------imports-------------------------------------------------#
#------------------------------------------------------------------------------------------------------#

import json
from datetime import datetime, timezone
import random
import string

#------------------------------------------------------------------------------------------------------#
#----------------------------------------database initialization---------------------------------------#
#------------------------------------------------------------------------------------------------------#


with open("temp_database/user.json", "r") as f:
    database_users = json.load(f)

with open("temp_database/api_keys.json", "r") as f:
    database_keys = json.load(f)

#------------------------------------------------------------------------------------------------------#
#----------------------------------------main functions------------------------------------------------#
#------------------------------------------------------------------------------------------------------#



def get_user_status(user_id: str):
    if user_id in database_users:
        return {
            "user_id": user_id,
            "status": "found",
            "api_keys": database_users[user_id]["api_keys"]
        }
    return {
        "user_id": user_id,
        "status": "not found"
    }



def get_key_details(user_id: str, api_key: str):
    if user_id in database_users:
        if user_id in database_keys and api_key in database_keys[user_id].get("api_keys", {}):
            return {
                "user_id": user_id,
                "status": "found",
                "api_key_data": database_keys[user_id]["api_keys"][api_key]
            }
    return {
        "user_id": user_id,
        "status": "Not found",
    }


def create_new_key(user_id: str, expiry: str, permitted_models: list, passphrase, request_per_minute: int, cap: int):

    if user_id in database_users:
        if expiry is None:
            expiry = "never"
        if permitted_models is None:
            permitted_models = ["all"]
        if passphrase is None:
            passphrase = "none"
        if request_per_minute is None:
            request_per_minute = 60
        if cap is None:
            cap = 10000000

        api_key = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
        if user_id not in database_keys:
            database_keys[user_id] = {"api_keys": {}}

        user_keys = database_keys[user_id]["api_keys"]

        key_number = 1
        while f"api_key_{key_number}" in user_keys:
            key_number += 1

        user_keys[f"api_key_{key_number}"] = {
            "key": api_key,
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "expiry": expiry,
            "metadata": {
                "cap": cap,
                "permitted models": permitted_models,
                "passphrase": passphrase,
                "request per minute": request_per_minute
            }
        }

        with open("temp_database/api_keys.json", "w") as f:
            json.dump(database_keys, f, indent=4)

        return {
            "user_id": user_id,
            "status": "created",
            "api_key": api_key
        }

    else:
        return {
            "user_id": user_id,
            "status": "not found"
        }




# test = create_new_key(
#     user_id="1",
#     expiry=None,
#     permitted_models=["nemo", "min"],
#     passphrase=None,
#     request_per_minute=60,
#     cap=100
# )

# print(json.dumps(test, indent=4))

# print(get_key_details("1","api_key_1" ))
# print(get_user_status("1"))