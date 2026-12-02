# this engine is only written so i could ficus on the main application rather then implenting 
# database integretion
# its cumpulsory to change it to a reliable database service like postgresql or mysql
# or mongodb or any other database service that you are comfortable with.
#------------------------------------------------------------------------------------------------------#
#----------------------------------------------imports-------------------------------------------------#
#------------------------------------------------------------------------------------------------------#

import json
from copy import deepcopy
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

API_KEY_SERVER_DATA_PATH = "temp_database/apikey_server_data.json"
with open(API_KEY_SERVER_DATA_PATH, "r") as f:
    database_server_data = json.load(f)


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




def _merge_server_data(existing: dict, updates: dict) -> dict:
    merged = deepcopy(existing)
    for key, value in updates.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _merge_server_data(merged[key], value)
        else:
            merged[key] = deepcopy(value)
    return merged


def api_key_data_service(
    action: str,
    user_id: str,
    api_key_id: str | None = None,
    data: dict | None = None
):
    if action not in {"add", "retrieve", "update"}:
        raise ValueError("action must be 'add', 'retrieve', or 'update'")
    if not isinstance(user_id, str) or not user_id:
        raise ValueError("user_id must be a non-empty string")
    if api_key_id is not None and (not isinstance(api_key_id, str) or not api_key_id):
        raise ValueError("api_key_id must be a non-empty string")

    if action == "retrieve":
        if user_id not in database_server_data:
            return {"user_id": user_id, "status": "not found"}
        if api_key_id is None:
            return {
                "user_id": user_id,
                "status": "found",
                "api_key_data": deepcopy(database_server_data[user_id])
            }
        if api_key_id not in database_server_data[user_id]:
            return {
                "user_id": user_id,
                "api_key_id": api_key_id,
                "status": "not found"
            }
        return {
            "user_id": user_id,
            "api_key_id": api_key_id,
            "status": "found",
            "api_key_data": deepcopy(database_server_data[user_id][api_key_id])
        }

    if api_key_id is None:
        raise ValueError("api_key_id is required for add and update actions")
    if not isinstance(data, dict):
        raise ValueError("data must be a dictionary for add and update actions")

    data = deepcopy(data)
    for identifier, value in (("user_id", user_id), ("api_key_id", api_key_id)):
        if identifier in data:
            if data[identifier] != value:
                raise ValueError(f"{identifier} cannot be changed")
            data.pop(identifier)

    if action == "add":
        if api_key_id in database_server_data.get(user_id, {}):
            return {
                "user_id": user_id,
                "api_key_id": api_key_id,
                "status": "already exists"
            }
        updated_server_data = deepcopy(database_server_data)
        updated_server_data.setdefault(user_id, {})[api_key_id] = data
        status = "created"
    else:
        if api_key_id not in database_server_data.get(user_id, {}):
            return {
                "user_id": user_id,
                "api_key_id": api_key_id,
                "status": "not found"
            }
        updated_server_data = deepcopy(database_server_data)
        updated_server_data[user_id][api_key_id] = _merge_server_data(
            updated_server_data[user_id][api_key_id],
            data
        )
        status = "updated"

    with open(API_KEY_SERVER_DATA_PATH, "w") as f:
        json.dump(updated_server_data, f, indent=4)

    database_server_data.clear()
    database_server_data.update(updated_server_data)
    return {
        "user_id": user_id,
        "api_key_id": api_key_id,
        "status": status,
        "api_key_data": deepcopy(database_server_data[user_id][api_key_id])
    }


#--------------------------------------------------------------------------------------------------------------------------------#
#--------------------------------------------developer message------------------------------------------------------------#
#--------------------------------------------------------------------------------------------------------------------------------#

#This manager is build for only sole purpose to imitate a database service so i could save time,
#so build your own database manager with the same tables contents above or check the installation
#guide

#This manager is most probably vulnerable to race conditions as its json based.

#--------------------------------------------------------------------------------------------------------------------------------#
#----------------------------------------------------Tests--------------------------------------------------------#
#--------------------------------------------------------------------------------------------------------------------------------#


# if __name__ == "__main__":
#     user_id = "ml_test"
#     key_id = "1"

#     # Create test profile
#     print("Create:", api_key_data_service(
#         "add", user_id, key_id, {
#             "usual_model": "nemo",
#             "usual_RPM": 6,
#             "ml_focused": {
#                 "request_count_all_time": 1000,
#                 "request_today": 100,
#                 "request_monthly": 500,
#                 "request_yesterday": 50
#             }
#         }
#     ))

#     # Update a single nested parameter
#     print("Update:", api_key_data_service(
#         "update", user_id, key_id, {
#             "ml_focused": {
#                 "request_today": 101
#             }
#         }
#     ))

#     # Verify stored data
#     result = api_key_data_service(
#         "retrieve", user_id, key_id
#     )

#     ml = result["api_key_data"]["ml_focused"]

#     assert ml["request_today"] == 101
#     assert ml["request_count_all_time"] == 1000
#     assert ml["request_monthly"] == 500
#     assert ml["request_yesterday"] == 50
#     assert result["api_key_data"]["usual_RPM"] == 6

#     print("PASS: Nested merge successful")
# print("Create: " , api_key_data_service("add", "99", "1", {
#     "usual_ip": "192.0.2.1",
#     "secondary_ip": "192.0.2.2",
#     "last_unknown_ip": None,
#     "usual_model": "nemo",
#     "secondary_model": "ministral",
#     "last_unknown_model": None,
#     "usual_RPM": 6
# }))
# print(api_key_data_service("retrieve", "99", "1"))
# print(api_key_data_service("update", "99", "1", {
#     "usual_RPM": 12,
#     "last_unknown_model": "ollama"
# }))
# if __name__ == "__main__":
#     tests = [
#         ("Second key", ("add", "99", "2", {
#             "usual_model": "ministral",
#             "usual_RPM": 30
#         })),
#         ("All profiles", ("retrieve", "99")),
#         ("Duplicate key", ("add", "99", "1", {})),
#         ("Unknown user", ("retrieve", "999")),
#         ("Unknown key", ("retrieve", "99", "999")),
#         ("Missing key update", ("update", "99", "999", {})),
#         ("Invalid action", ("banana", "99", "1", {}))
#     ]

#     for name, args in tests:
#         try:
#             print(f"{name}: {api_key_data_service(*args)}")
#         except ValueError as e:
#             print(f"{name}: {e}")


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