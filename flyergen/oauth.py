"""Google OAuth 2.0 session helpers."""

import json
import secrets
import urllib.error
import urllib.parse
import urllib.request
from functools import wraps

from flask import current_app, jsonify, redirect, request, session, url_for

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"


def current_user():
  """Return the signed-in Google user stored in the Flask session."""
  return session.get("user")


def login_required(view):
  """Require Google OAuth login for protected API resources."""
  @wraps(view)
  def wrapped(*args, **kwargs):
    if current_user() is None:
      return jsonify({
        "error": "authentication_required",
        "message": "Sign in with Google before using this resource.",
        "login_url": url_for("auth_login", _external=True),
      }), 401
    return view(*args, **kwargs)
  return wrapped


def _oauth_configured():
  return bool(
    current_app.config["GOOGLE_CLIENT_ID"]
    and current_app.config["GOOGLE_CLIENT_SECRET"])


def _post_json(url, data):
  encoded = urllib.parse.urlencode(data).encode("utf-8")
  request_obj = urllib.request.Request(
    url,
    data=encoded,
    headers={"Content-Type": "application/x-www-form-urlencoded"},
    method="POST",
  )
  with urllib.request.urlopen(request_obj, timeout=10) as response:
    return json.loads(response.read().decode("utf-8"))


def _get_json(url, access_token):
  request_obj = urllib.request.Request(
    url,
    headers={"Authorization": f"Bearer {access_token}"},
    method="GET",
  )
  with urllib.request.urlopen(request_obj, timeout=10) as response:
    return json.loads(response.read().decode("utf-8"))


def register_auth_routes(app):
  """Register Google OAuth routes."""

  @app.get("/auth/login")
  def auth_login():
    if not _oauth_configured():
      return jsonify({
        "error": "oauth_not_configured",
        "message": "Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET first.",
      }), 503

    state = secrets.token_urlsafe(32)
    session["oauth_state"] = state
    redirect_uri = url_for("auth_callback", _external=True)
    params = {
      "client_id": current_app.config["GOOGLE_CLIENT_ID"],
      "redirect_uri": redirect_uri,
      "response_type": "code",
      "scope": "openid email profile",
      "state": state,
      "prompt": "select_account",
    }
    return redirect(f"{GOOGLE_AUTH_URL}?{urllib.parse.urlencode(params)}")

  @app.get("/auth/callback")
  def auth_callback():
    if request.args.get("error"):
      return jsonify({
        "error": "oauth_denied",
        "message": request.args.get("error_description", "Google denied login."),
      }), 400

    expected_state = session.pop("oauth_state", None)
    if not expected_state or request.args.get("state") != expected_state:
      return jsonify({
        "error": "invalid_oauth_state",
        "message": "OAuth state did not match the current session.",
      }), 400

    code = request.args.get("code")
    if not code:
      return jsonify({
        "error": "missing_oauth_code",
        "message": "Google did not return an authorization code.",
      }), 400

    try:
      token = _post_json(GOOGLE_TOKEN_URL, {
        "code": code,
        "client_id": current_app.config["GOOGLE_CLIENT_ID"],
        "client_secret": current_app.config["GOOGLE_CLIENT_SECRET"],
        "redirect_uri": url_for("auth_callback", _external=True),
        "grant_type": "authorization_code",
      })
      userinfo = _get_json(GOOGLE_USERINFO_URL, token["access_token"])
    except (KeyError, urllib.error.URLError, urllib.error.HTTPError) as exc:
      current_app.logger.warning("Google OAuth failed: %s", exc)
      return jsonify({
        "error": "oauth_exchange_failed",
        "message": "Could not complete Google OAuth login.",
      }), 502

    session.permanent = True
    session["user"] = {
      "sub": userinfo.get("sub"),
      "email": userinfo.get("email"),
      "name": userinfo.get("name"),
      "picture": userinfo.get("picture"),
    }
    return redirect(url_for("api_console"))

  @app.get("/auth/status")
  def auth_status():
    return jsonify({
      "authenticated": current_user() is not None,
      "user": current_user(),
    })

  @app.post("/auth/logout")
  def auth_logout():
    session.clear()
    return jsonify({"authenticated": False})
