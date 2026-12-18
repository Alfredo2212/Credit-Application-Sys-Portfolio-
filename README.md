# Credit Application System

**One sentence:** end-to-end **credit application automation** — vehicle image routing, SLIK/IDEB PDF reading, FPK fulfillment, and Vision + LLM field extraction — on **Flask**, **PostgreSQL**, **YOLOv8**, **Google Cloud Vision**, and **OpenAI**. I am the **sole builder**.

Scale: **multi-stage credit workflow** (application → verification → analysis → history), **~6 vehicle image classes**, automated **IDEB/SLIK → structured facilities**, **batch FPK fill** from KTP/docs, and **Vision + GPT-4o** autofill for identity/collateral documents.

> **Portfolio preview.** Full source on request. No production data or secrets.
> Sample code here is a stub; production modules omitted.

## Architecture

```mermaid
flowchart LR
    U[Analyst / uploader] --> W[Flask credit web app]
    W --> P[(PostgreSQL)]
    W --> V[YOLOv8 classifier]
    W --> I[IDEB / SLIK PDF pipeline]
    W --> F[FPK batch filler]
    W --> G[Google Cloud Vision]
    W --> O[OpenAI GPT-4o]
    V --> S[Class-routed storage / OCR]
    I --> X[Excel + credit facilities]
    F --> D[Filled FPK PDF + DB fields]
    G --> O
    O --> D
```

Upload and workflow live in the Flask app. **PostgreSQL** holds applications and analysis state. Heavy lifting is pipeline-first: classify vehicle photos, parse SLIK/IDEB PDFs, detect/fill FPK from KTP and related files, and use Vision + LLM only where OCR text must become structured form fields.

**Stack:** Python, Flask, PostgreSQL, YOLOv8-cls, PDF (pypdf / pdfplumber / PyMuPDF), openpyxl, Google Cloud Vision API, OpenAI (GPT-4o), RapidFuzz, OpenCV / Pillow.

### Flow 1 — Vehicle image pipeline

```text
image upload
    → YOLOv8-cls (6 classes)
    → route by label
        car_exterior / car_interior → store
        vin_stamp / engine_stamp    → crop → OCR → structured fields
        document                    → doc pipeline (STNK / BPKB / …)
        other                       → quarantine / skip
```

### Flow 2 — IDEB / SLIK auto-read

```text
IDEB PDF (SLIK)
    → detect SLIK section markers
    → extract active facilities (+ kartu kredit / write-off where present)
    → worst quality per bank
    → structured rows → Excel + credit workflow fields
```

### Flow 3 — FPK fulfill + Vision / OpenAI

```text
berkas folder (KTP / BPKB / …)
    → detect KTP (Vision and/or GPT vision)
    → OCR text → GPT-4o field map (name, NIK*, address*, …)
    → fuzzy match pemohon ↔ application
    → fill FPK.pdf + update application fields
    (*sample/demo only in any public walkthrough — never real PII here)
```

## What the product covers

| Area | What it does |
| --- | --- |
| Credit workflow | Multi-step path: pengajuan → draft → verifikasi → analisa → riwayat |
| Vehicle AI | YOLOv8 classification into exterior, interior, VIN, engine, document, other |
| Class routing | Downstream OCR / storage chosen by predicted class, not a single generic OCR |
| IDEB / SLIK | Upload or pull PDF → section extract → facilities / quality → Excel + app fields |
| FPK automation | Batch watch folders: KTP detect → name match → PDF form fill → markers for done/skip/fail |
| Doc autofill | BPKB/STNK-style pages: Google Vision OCR → OpenAI structured extraction |
| Print / artefacts | PDF outputs for analysis packs (scoring, BAP, collateral, etc.) where the workflow needs them |
| Ops | Scheduler, berkas pull/merge rules, audit-minded logging — without exposing internal hosts |

## Case studies

**1 — Class-routed vehicle pipeline.** One upload path is not enough: VIN stamps, engine stamps, cabin shots, and legal docs need different OCR and storage. A small YOLOv8 classifier labels the image first; routing decides crop vs store vs document pipeline. That keeps noisy “other” photos out of OCR and makes VIN/engine extraction a dedicated path instead of prompt-only guessing. Sample in this repo: `POST /api/route` maps a label → action (no weights). Run `flask --app backend.app.main run` then `pytest backend/tests/test_image_routing.py -q`.

**2 — IDEB / SLIK auto-read into credit facilities.** Analysts previously hunted PDF pages by hand. The pipeline finds SLIK headers, pulls active facility blocks (and related card / write-off sections when present), derives worst quality per bank, and writes structured rows for Excel and the application record — so analisa starts from facilities, not from raw PDF scrolling.

**3 — FPK fulfillment with Vision + GPT-4o.** Folders arrive with KTP (and often BPKB) images mixed with other files. Detection + OCR (Google Vision) produces text; OpenAI maps text into form fields; RapidFuzz ties the pemohon name to the right application; the FPK PDF is filled and folders are marked processed / skipped / failed so batch runs are idempotent. Keys and models stay in env — never in source.

## Visuals

UI is a conventional internal web shell — not the hiring signal. This preview uses the architecture diagram and the three pipeline flows above instead of screenshots. A short walkthrough video can be shared with an application package on request.

## Omitted on purpose

Secrets and `.env`; production DB / uploads / logs / models / datasets; full Flask routers and services; identifiable IDEB Excel, FPK PDFs, NIK, amounts, accounts, or addresses. Demo or NDA walkthrough on request.

The `backend/` tree is a **thin stub** (class → pipeline route + health). Copy `.env.example` → `.env` for local notes only — it is not the product.

## Contact

- **GitHub:** [Alfredo2212](https://github.com/Alfredo2212)
- **Email:** alfredo.dezbree22@gmail.com
- **LinkedIn:** [linkedin.com/in/alfredo2212](https://www.linkedin.com/in/alfredo2212/)
