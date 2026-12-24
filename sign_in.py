"""Sign in with Keycloak, for a Flask app: add_sign_in(app), then @sign_in_required."""

import os
from datetime import timedelta
from functools import wraps
from urllib.parse import urlencode

from authlib.integrations.flask_client import OAuth
from flask import Flask, redirect, request, session

APP_URL = os.environ["APP_URL"]

oauth = OAuth()
keycloak = oauth.register(
    "keycloak",
    client_id=os.environ["KEYCLOAK_CLIENT_ID"],
    client_secret=os.environ["KEYCLOAK_CLIENT_SECRET"],
    server_metadata_url=os.environ["KEYCLOAK_ISSUER_URL"] + "/.well-known/openid-configuration",
    client_kwargs={
        "scope": "openid email profile",
        "code_challenge_method": "S256",
        "token_endpoint_auth_method": "client_secret_basic",
    },
)


def add_sign_in(app: Flask) -> None:
    app.config.update(
        SECRET_KEY=os.environ["SESSION_SECRET"],
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_SAMESITE="Lax",
        # A working day: Flask's own month would outlast a closed account.
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
    )
    oauth.init_app(app)
    app.add_url_rule("/auth/login", view_func=login)
    app.add_url_rule("/auth/callback", view_func=callback)
    app.add_url_rule("/auth/logout", view_func=logout, methods=["POST"])


def login():
    return keycloak.authorize_redirect(APP_URL + "/auth/callback")


def callback():
    # They pressed No on the consent page.
    if request.args.get("error") == "access_denied":
        return redirect("/")
    token = keycloak.authorize_access_token()
    claims = token["userinfo"]
    wanted = session.get("wanted", "/")
    session.clear()
    # Key your own users by `sub`: names and emails change.
    session["user"] = {
        "sub": claims["sub"],
        "name": claims.get("name"),
        "email": claims.get("email"),
        "roles": claims.get("realm_access", {}).get("roles", []),
    }
    session["id_token"] = token["id_token"]
    return redirect(APP_URL + wanted)


def logout():
    id_token = session.get("id_token")
    session.clear()
    if not id_token:
        return redirect("/")
    # Signs out of Keycloak too, or the next person at this computer is let in.
    end_session = keycloak.load_server_metadata()["end_session_endpoint"]
    query = urlencode({"id_token_hint": id_token, "post_logout_redirect_uri": APP_URL + "/"})
    return redirect(f"{end_session}?{query}")


def ask_to_sign_in():
    """Off to Keycloak, and back to this page after."""
    session["wanted"] = request.full_path.rstrip("?")
    return redirect("/auth/login")


def sign_in_required(view):
    """Put this on every page that needs someone signed in."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        return view(*args, **kwargs) if "user" in session else ask_to_sign_in()

    return wrapped
