from flask import Flask, jsonify, request
import secrets

app = Flask(__name__)

TOKENS = {}

USERNAME = "demo"
PASSWORD = "demo123"


@app.route("/login", methods=["POST"])
def login():

    body = request.json or {}

    if (
        body.get("username") != USERNAME
        or body.get("password") != PASSWORD
    ):
        return jsonify({
            "error": "Bad credentials"
        }), 401

    token = secrets.token_hex(32)

    TOKENS[token] = 1

    return jsonify({
        "accessToken": token,
        "message": "Token generated"
    })


@app.route("/profile")
def profile():

    auth = request.headers.get("Authorization", "")

    if not auth.startswith("Bearer "):
        return jsonify({
            "error": "Missing token"
        }), 401

    token = auth.replace("Bearer ", "")

    if token not in TOKENS:
        return jsonify({
            "error": "Invalid token"
        }), 401

    if TOKENS[token] <= 0:
        return jsonify({
            "error": "Access token expired"
        }), 401

    TOKENS[token] -= 1

    return jsonify({
        "username": "demo",
        "role": "user",
        "token_remaining_uses": TOKENS[token]
    })


SECRET_CODE = "0420"

@app.route("/admin-code", methods=["POST"])
def admin_code():

    auth = request.headers.get("Authorization", "")

    if not auth.startswith("Bearer "):
        return jsonify({
            "error": "Missing token"
        }), 401

    token = auth.replace("Bearer ", "")

    if token not in TOKENS:
        return jsonify({
            "error": "Invalid token"
        }), 401

    if TOKENS[token] <= 0:
        return jsonify({
            "error": "Access token expired"
        }), 401

    TOKENS[token] -= 1

    code = request.json.get("code", "")

    if code == SECRET_CODE:
        return jsonify({
            "success": True,
            "flag": "FLAG-DEMO-ATOR"
        })

    return jsonify({
        "success": False,
        "message": "Bad code"
    }), 403

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
