from flask import Flask, request, jsonify, render_template_string
import secrets

app = Flask(__name__)

TOKENS = {}

USERNAME = "demo"
PASSWORD = "demo123"

SECRET_CODE = "0420"

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Administration</title>

<style>

body{
    font-family: Arial, sans-serif;
    background:#f5f5f5;
    margin:0;
}

.container{
    width:500px;
    margin:50px auto;
    background:white;
    padding:25px;
    border-radius:10px;
    box-shadow:0 0 15px rgba(0,0,0,.1);
}

input{
    width:100%;
    padding:10px;
    margin-top:5px;
    margin-bottom:15px;
    box-sizing:border-box;
}

button{
    width:100%;
    padding:10px;
    background:#0066cc;
    color:white;
    border:none;
    cursor:pointer;
}

button:hover{
    background:#004fa3;
}

#dashboard{
    display:none;
}

.result{
    margin-top:15px;
    padding:10px;
    border-radius:5px;
}

.success{
    background:#d4edda;
}

.error{
    background:#f8d7da;
}

.token{
    word-break:break-all;
    background:#f1f1f1;
    padding:10px;
    margin-top:15px;
}

</style>

</head>
<body>

<div class="container">

<div id="login">

<h2>Connexion</h2>

<label>Utilisateur</label>
<input id="username" value="demo">

<label>Mot de passe</label>
<input
    id="password"
    type="password"
    value="demo123">

<button onclick="login()">
Se connecter
</button>

<div id="loginResult"></div>

</div>


<div id="dashboard">

<h2>Espace Administrateur</h2>

<p>
Cette application utilise un token
valable pour une seule requête.
</p>

<div class="token">
<b>Token actuel :</b>
<br>
<span id="token"></span>
</div>

<br>

<label>Code administrateur</label>

<input
    id="code"
    placeholder="0000">

<button onclick="checkCode()">
Valider
</button>

<div id="codeResult"></div>

</div>

</div>

<script>

let token = null;

async function login(){

    const response = await fetch(
        "/login",
        {
            method:"POST",
            headers:{
                "Content-Type":"application/json"
            },
            body:JSON.stringify({
                username:
                    document.getElementById('username').value,
                password:
                    document.getElementById('password').value
            })
        }
    );

    const data = await response.json();

    if(response.status !== 200){

        document.getElementById(
            "loginResult"
        ).innerHTML =
            "<div class='result error'>"
            + data.error +
            "</div>";

        return;
    }

    token = data.accessToken;

    document.getElementById(
        "login"
    ).style.display = "none";

    document.getElementById(
        "dashboard"
    ).style.display = "block";

    document.getElementById(
        "token"
    ).innerText = token;
}


async function checkCode(){

    const response = await fetch(
        "/admin-code",
        {
            method:"POST",
            headers:{
                "Content-Type":"application/json",
                "Authorization":"Bearer " + token
            },
            body:JSON.stringify({
                code:
                document.getElementById("code").value
            })
        }
    );

    const data = await response.json();

    if(response.status === 401){

        document.getElementById(
            "codeResult"
        ).innerHTML =
        "<div class='result error'>"
        + "Token expiré"
        + "</div>";

        return;
    }

    if(data.success){

        document.getElementById(
            "codeResult"
        ).innerHTML =
        "<div class='result success'>"
        + "<b>FLAG :</b> "
        + data.flag
        + "</div>";
    }
    else{

        document.getElementById(
            "codeResult"
        ).innerHTML =
        "<div class='result error'>"
        + data.message
        + "</div>";
    }
}

</script>

</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML)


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

    TOKENS[token] = True

    return jsonify({
        "accessToken": token
    })


@app.route("/admin-code", methods=["POST"])
def admin_code():

    auth = request.headers.get(
        "Authorization",
        ""
    )

    if not auth.startswith("Bearer "):
        return jsonify({
            "error": "Missing token"
        }), 401

    token = auth.replace(
        "Bearer ",
        ""
    )

    if token not in TOKENS:
        return jsonify({
            "error": "Access token expired"
        }), 401

    # Token valable UNE SEULE FOIS
    TOKENS.pop(token)

    body = request.json or {}

    code = body.get("code", "")

    if code == SECRET_CODE:

        return jsonify({
            "success": True,
            "flag": "FLAG-DEMO-ATOR"
        })

    return jsonify({
        "success": False,
        "message": "Code incorrect"
    }), 403


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000
    )
