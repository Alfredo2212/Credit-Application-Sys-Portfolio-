"""Sample classify-route API — class → pipeline action.

Does not run YOLO or OCR. Production classifiers and document extractors omitted.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from backend.app.pipelines.image_routing import CLASS_LABELS, describe_route

bp = Blueprint("classify", __name__, url_prefix="/api")


@bp.get("/classes")
def list_classes() -> tuple:
    return jsonify({"success": True, "classes": sorted(CLASS_LABELS)}), 200


@bp.post("/route")
def route_image_class() -> tuple:
    """Return the downstream action for a predicted label.

    Body: ``{"label": "vin_stamp"}`` — no image upload in the sample.
    """
    data = request.get_json(silent=True) or {}
    label = data.get("label")
    if label is None or str(label).strip() == "":
        return jsonify({"success": False, "detail": "label wajib diisi."}), 400

    summary = describe_route(str(label))
    return jsonify({"success": True, "route": summary}), 200
