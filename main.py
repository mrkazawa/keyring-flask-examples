from flask import Flask, session

from sign_in import add_sign_in, sign_in_required

app = Flask(__name__)
add_sign_in(app)


@app.get("/")
def home():
    if "user" not in session:
        return '<a href="/auth/login">Sign in</a>'
    return '<a href="/me">Me</a> <form method="post" action="/auth/logout"><button>Sign out</button></form>'


@app.get("/me")
@sign_in_required
def me():
    return session["user"]
