"""Class-routed vehicle image pipeline (portfolio sample).

A classifier label is not enough by itself — each class must map to a
different downstream action (store, crop+OCR, document pipeline, or skip).

Sample only; production YOLO weights, OCR, and storage paths omitted.
"""

from __future__ import annotations

from enum import Enum
from typing import FrozenSet


class PipelineAction(str, Enum):
    """What happens after a successful class prediction."""

    STORE = "store"
    CROP_OCR = "crop_ocr"
    DOC_PIPELINE = "doc_pipeline"
    QUARANTINE = "quarantine"


CLASS_LABELS: FrozenSet[str] = frozenset(
    {
        "car_exterior",
        "car_interior",
        "vin_stamp",
        "engine_stamp",
        "document",
        "other",
    }
)

# Explicit map — unknown / empty labels never silently enter OCR.
_ROUTES = {
    "car_exterior": PipelineAction.STORE,
    "car_interior": PipelineAction.STORE,
    "vin_stamp": PipelineAction.CROP_OCR,
    "engine_stamp": PipelineAction.CROP_OCR,
    "document": PipelineAction.DOC_PIPELINE,
    "other": PipelineAction.QUARANTINE,
}


def normalize_label(label: str | None) -> str:
    """Return a stripped lowercase label, or empty string."""
    if label is None:
        return ""
    return str(label).strip().lower()


def is_known_label(label: str | None) -> bool:
    """True only for the six supported classifier classes."""
    return normalize_label(label) in CLASS_LABELS


def route_for_label(label: str | None) -> PipelineAction:
    """Map a classifier label to the downstream pipeline action.

    Unknown or blank labels quarantine — they must not run OCR by default.
    """
    key = normalize_label(label)
    return _ROUTES.get(key, PipelineAction.QUARANTINE)


def needs_ocr(label: str | None) -> bool:
    """True when the route extracts text from a crop or document page."""
    return route_for_label(label) in {
        PipelineAction.CROP_OCR,
        PipelineAction.DOC_PIPELINE,
    }


def describe_route(label: str | None) -> dict[str, str | bool]:
    """Small JSON-friendly summary for the sample API."""
    key = normalize_label(label) or "(empty)"
    action = route_for_label(label)
    return {
        "label": key,
        "known": is_known_label(label),
        "action": action.value,
        "needs_ocr": needs_ocr(label),
    }
