"""Minimal Flask entrypoint for the public portfolio preview.

Sample only; production modules omitted.
Real auth, IDEB/FPK routers, Vision/OpenAI keys, and employer config are not included.
"""

from __future__ import annotations

from flask import Flask, jsonify

from backend.app.routers import classify, health


def create_app() -> Flask:
    app = Flask(__name__)
    app.register_blueprint(health.bp)
    app.register_blueprint(classify.bp)

    @app.get("/")
    def root():
        return jsonify(
            {
                "message": "Credit Application sample API",
                "note": "sample only; production modules omitted",
            }
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
