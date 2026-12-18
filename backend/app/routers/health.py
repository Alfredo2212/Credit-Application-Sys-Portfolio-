"""Health blueprint — portfolio sample only."""

from __future__ import annotations

from flask import Blueprint, jsonify

bp = Blueprint("health", __name__)


@bp.get("/health")
def health() -> tuple:
    return jsonify({"status": "ok", "sample": True}), 200
