from game_studio_client_api.http.exceptions import PayloadError
from game_studio_client_api.json_types import JsonObject


def get_str(data: JsonObject, key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str):
        raise PayloadError(f"Expected '{key}' to be a string", payload=data)
    return value

def get_int(data: JsonObject, key: str) -> int:
    value = data.get(key)
    # bool is a subclass of int in Python, so it has to be rejected explicitly
    if isinstance(value, bool) or not isinstance(value, int):
        raise PayloadError(f"Expected '{key}' to be an integer", payload=data)
    return value
