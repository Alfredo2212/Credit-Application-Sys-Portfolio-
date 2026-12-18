"""Tests for class-routed vehicle image pipeline (no YOLO weights).

Sample only — does not encode production OCR or storage rules.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow `backend.app...` imports when running from repo root.
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.pipelines.image_routing import (  # noqa: E402
    CLASS_LABELS,
    PipelineAction,
    describe_route,
    is_known_label,
    needs_ocr,
    route_for_label,
)
from backend.app.main import create_app  # noqa: E402


def test_six_supported_classes():
    assert CLASS_LABELS == {
        "car_exterior",
        "car_interior",
        "vin_stamp",
        "engine_stamp",
        "document",
        "other",
    }


def test_store_routes_for_vehicle_photos():
    assert route_for_label("car_exterior") is PipelineAction.STORE
    assert route_for_label("car_interior") is PipelineAction.STORE
    assert needs_ocr("car_exterior") is False


def test_crop_ocr_for_vin_and_engine():
    assert route_for_label("vin_stamp") is PipelineAction.CROP_OCR
    assert route_for_label("engine_stamp") is PipelineAction.CROP_OCR
    assert needs_ocr("vin_stamp") is True


def test_document_goes_to_doc_pipeline():
    assert route_for_label("document") is PipelineAction.DOC_PIPELINE
    assert needs_ocr("document") is True


def test_other_and_unknown_quarantine():
    assert route_for_label("other") is PipelineAction.QUARANTINE
    assert route_for_label("blurry_hand") is PipelineAction.QUARANTINE
    assert route_for_label("") is PipelineAction.QUARANTINE
    assert route_for_label(None) is PipelineAction.QUARANTINE
    assert is_known_label("blurry_hand") is False


def test_label_normalization():
    assert route_for_label("  VIN_STAMP ") is PipelineAction.CROP_OCR
    assert is_known_label("Engine_Stamp") is True


def test_describe_route_json_shape():
    summary = describe_route("document")
    assert summary["label"] == "document"
    assert summary["known"] is True
    assert summary["action"] == "doc_pipeline"
    assert summary["needs_ocr"] is True


def test_flask_route_endpoint():
    client = create_app().test_client()
    missing = client.post("/api/route", json={})
    assert missing.status_code == 400
    assert missing.get_json()["detail"]

    ok = client.post("/api/route", json={"label": "vin_stamp"})
    body = ok.get_json()
    assert ok.status_code == 200
    assert body["success"] is True
    assert body["route"]["action"] == "crop_ocr"

    classes = client.get("/api/classes")
    assert classes.status_code == 200
    assert "vin_stamp" in classes.get_json()["classes"]
