import hmac
from functools import wraps
from flask import request, jsonify, current_app



# This function, require_api_key(), is a decorator that checks if an
#  API key is present in the request headers and validates it against
#  a list of known secret keys. If the key is missing or invalid, it 
# returns a JSON response with an error message and HTTP status code 
# 401 (Unauthorized). Otherwise, it allows the real route function to
#  be executed.

def require_api_key(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        sent = request.headers.get("X-API-Key", "")
        valid_keys = current_app.config["SECRET_KEY"]
        if isinstance(valid_keys, str):
            valid_keys = [valid_keys]

        if not sent or not any(hmac.compare_digest(sent, k) for k in valid_keys):
            return jsonify({"error": "missing or invalid API key"}), 401

        return view(*args, **kwargs)   # key is fine -> run the real route
    return wrapper