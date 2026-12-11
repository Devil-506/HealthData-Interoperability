# HealthData Interoperability

Local educational REST API for synthetic FHIR-style Patient and Observation resources.

**Status:** Educational engineering prototype using synthetic data only. AI-assisted implementation; review before claiming independent authorship. Not clinically validated or suitable for patient care or safety-critical deployment.

## Quick start

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -r requirements.txt
python main.py
python -m unittest -v
```

## Architecture and methods

Local HTTP API → subset validation → in-memory store. Supports POST/GET /Patient and /Observation, GET by ID and collection bundles. FHIR-inspired only, not conformant. No authentication, persistence, terminology validation or consent. Loopback only; do not expose or submit real records. Run directly on your PC; Docker is for isolated execution only. Example: POST /Patient with JSON {"resourceType":"Patient","name":[{"family":"Synthetic"}]} to http://127.0.0.1:8000.

## Validation

Automated checks in test_main.py; CI uses Python 3.11. Synthetic experiments are not evidence of clinical performance.

## Next steps

Validate on appropriately licensed real-world data or hardware, document failure modes and verify security and performance. Never commit patient data or secrets.


## Interactive dashboard — Synthetic healthcare resource explorer

Generate a synthetic Patient and a linked Observation, inspect resource JSON, verify referential validation and export a resource bundle. Uses an isolated session-local in-memory Store; never accepts real patient identifiers.

```bash
python -m pip install -r requirements-dashboard.txt
python -m streamlit run dashboard.py
```

Open the local URL printed by Streamlit (normally http://127.0.0.1:8501). Light/dark themes are available in Streamlit settings. No credentials or patient data are required. The dashboard uses the same computational functions as the CLI or a documented extension of them.

Run dashboard checks with `python -m unittest dashboard_checks -v`. CI runs both core and dashboard tests. No hosted deployment or clinical validation is claimed.

[![Tests](https://github.com/Devil-506/HealthData-Interoperability/actions/workflows/tests.yml/badge.svg)](https://github.com/Devil-506/HealthData-Interoperability/actions/workflows/tests.yml)


## V3 — Reproducible engineering evidence

Hardened the local API with a bounded in-memory store, defensive copies, JSON content-type validation, body-size limits and non-finite JSON rejection. Exercise real loopback HTTP requests for creation, retrieval, resource linkage and invalid requests. Not full FHIR conformance or production security.

Run `python validation.py` after installing the core requirements. The Tests workflow also uploads the generated JSON and installed dependency versions as the **engineering-evidence** artifact. Results are computed, not hard-coded; artifacts expire after 30 days.

### Local dashboard container

```bash
docker build -f Dockerfile.dashboard -t medtech-dashboard .
docker run --rm -p 127.0.0.1:8501:8501 medtech-dashboard
```

Open http://127.0.0.1:8501. A manually triggered container smoke-test workflow is included. No public deployment is implied. See [security notes](SECURITY.md).


## V4 — Healthcare resource explorer

Generate synthetic patient → link an observation → inspect resource bundle

```mermaid
flowchart LR
    N0["Synthetic Patient"]
    N1["Observation reference"]
    N2["Subset validation and store"]
    N3["Bundle export"]
    N0 --> N1 --> N2 --> N3
```

Project-specific accent, native light/dark mode, interactive engineering evidence and JSON export. The [Browser demonstration workflow](https://github.com/Devil-506/HealthData-Interoperability/actions/workflows/browser.yml) generates real desktop and mobile screenshots by executing the main demo. Download the application-screenshots artifact from a successful run. Browser smoke checks are not a full usability audit.


## V5 — FHIR R4B structural interoperability checks

Uses the third-party fhir.resources R4B Pydantic models to check a generated Patient, Observation and collection Bundle, test required-field rejection and JSON round-trip. Run pip install -r requirements-schema.txt then python schema_check.py. References: https://hl7.org/fhir/R4B/bundle.html and https://pypi.org/project/fhir.resources/. This is structural validation only, not full conformance, terminology or clinical validation.
