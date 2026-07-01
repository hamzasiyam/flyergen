"""Redis-backed rate limiting for protected API resources."""

import time
from functools import wraps

from flask import current_app, jsonify, make_response, request, session

try:
  import redis
except ImportError:  # pragma: no cover - handled at runtime for setup errors.
  redis = None


def create_redis_client(redis_url):
  """Create a Redis client when the redis package is installed."""
  if redis is None:
    return None
  return redis.Redis.from_url(redis_url, decode_responses=True)


def _client_identifier():
  user = session.get("user") or {}
  if user.get("sub"):
    return f"user:{user['sub']}"

  forwarded_for = request.headers.get("X-Forwarded-For", "")
  if forwarded_for:
    return f"ip:{forwarded_for.split(',')[0].strip()}"

  return f"ip:{request.remote_addr or 'anonymous'}"


def rate_limited():
  """Limit requests with a fixed Redis window."""
  def decorator(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
      redis_client = current_app.extensions.get("redis_client")
      limit = current_app.config["API_RATE_LIMIT_MAX"]
      window_seconds = current_app.config["API_RATE_LIMIT_WINDOW_SECONDS"]

      if redis_client is None:
        return jsonify({
          "error": "rate_limit_unavailable",
          "message": "Install redis and set REDIS_URL to protect API resources.",
        }), 503

      bucket = int(time.time() // window_seconds)
      key = (
        f"flyergen:rate:{request.endpoint}:{_client_identifier()}:{bucket}")

      try:
        count = redis_client.incr(key)
        if count == 1:
          redis_client.expire(key, window_seconds + 1)
      except Exception as exc:
        current_app.logger.warning("Redis rate limit failed: %s", exc)
        return jsonify({
          "error": "rate_limit_unavailable",
          "message": "Redis is required for protected API rate limiting.",
        }), 503

      remaining = max(limit - count, 0)
      headers = {
        "X-RateLimit-Limit": str(limit),
        "X-RateLimit-Remaining": str(remaining),
        "X-RateLimit-Window-Seconds": str(window_seconds),
      }

      if count > limit:
        response = jsonify({
          "error": "rate_limit_exceeded",
          "message": "Too many requests. Try again after the window resets.",
        })
        response.status_code = 429
        response.headers.update(headers)
        response.headers["Retry-After"] = str(window_seconds)
        return response

      response = make_response(view(*args, **kwargs))
      response.headers.update(headers)
      return response

    return wrapped
  return decorator
